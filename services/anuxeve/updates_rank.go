package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"math"
	"strings"
)

const updatesRankVersion = "hybrid-v5"
const updatesPhotoRankVersion = "hybrid-v8"

func updatesRichVersion(photo bool) string {
	if photo {
		return updatesPhotoRankVersion
	}
	return updatesRankVersion
}


const updatesCandidateRows = `
WITH explicit_topics AS (
  SELECT i.topic FROM update_interests i JOIN update_topics active ON active.slug=i.topic AND active.enabled
  WHERE i.viewer_id=$1
 ),
 signals AS MATERIALIZED (
  SELECT x.kind,x.post_id,exp(-extract(epoch FROM (now()-x.changed_at))/864000.0) AS age_weight
  FROM update_signals x WHERE x.viewer_id=$1 AND x.kind IN ('nod','save','not-interested') AND x.learning_eligible
   AND x.changed_at>greatest(now()-interval '30 days',
    coalesce((SELECT learning_reset_at FROM update_feed_preferences WHERE viewer_id=$1),'-infinity'))
   AND coalesce((SELECT learn_from_activity FROM update_feed_preferences WHERE viewer_id=$1),true)
   AND update_visible($1,x.post_id)
  ORDER BY x.changed_at DESC,x.post_id,x.kind LIMIT 400
 ), affinities AS (
  SELECT t.topic, greatest(-4,least(4,sum(s.age_weight * CASE s.kind WHEN 'not-interested' THEN -1.7 WHEN 'save' THEN 1.3 ELSE 0.8 END))) AS affinity
  FROM signals s JOIN update_post_topics t ON t.post_id=s.post_id
  JOIN update_topics active ON active.slug=t.topic AND active.enabled GROUP BY t.topic
 ), preferred AS (
  SELECT topic,max(priority) AS priority FROM (
   SELECT topic,5::double precision AS priority FROM explicit_topics
   UNION ALL SELECT topic,affinity FROM affinities WHERE affinity>0.5
  ) p GROUP BY topic ORDER BY priority DESC,topic LIMIT 25
 ), followed AS (
  SELECT sub.id,sub.seq,'following' AS origin,0::double precision AS strength FROM update_follows f
  CROSS JOIN LATERAL (SELECT p.id,p.seq FROM update_posts p WHERE p.author_id=f.author_id
   AND p.kind<>'reply' AND p.deleted_at IS NULL AND p.held_at IS NULL
   AND ` + updatesFeedEligible + `
   ORDER BY p.seq DESC LIMIT 10) sub
  WHERE f.viewer_id=$1 ORDER BY sub.seq DESC LIMIT 160
 ), topic_pool AS (
  SELECT t.id,t.seq,i.topic FROM preferred i CROSS JOIN LATERAL (
   SELECT p.id,p.seq FROM update_post_topics x JOIN update_posts p ON p.id=x.post_id
   JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
   WHERE x.topic=i.topic AND p.audience='public' AND p.kind IN ('post','quote')
    AND p.deleted_at IS NULL AND p.held_at IS NULL AND p.created_at>now()-interval '30 days'
    AND ` + updatesDiscoveryEligible + ` ORDER BY p.seq DESC LIMIT 18
  ) t
 ), topical AS (
  SELECT id,max(seq) AS seq,'topic' AS origin,count(*)::double precision AS strength FROM topic_pool GROUP BY id ORDER BY max(seq) DESC LIMIT 200
 ), fresh AS (
  SELECT p.id,p.seq,'new-author' AS origin,0::double precision AS strength FROM update_posts p JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
  WHERE p.audience='public' AND p.kind='post' AND p.deleted_at IS NULL AND p.held_at IS NULL
   AND p.created_at>now()-interval '7 days' AND p.author_id<>$1 AND NOT EXISTS(
    SELECT 1 FROM update_follows reach WHERE reach.author_id=p.author_id OFFSET 19 LIMIT 1)
   AND ` + updatesDiscoveryEligible + ` ORDER BY p.seq DESC LIMIT 75
 ), recent AS (
  SELECT p.id,p.seq,'public' AS origin,0::double precision AS strength FROM update_posts p JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
  WHERE p.audience='public' AND p.kind IN ('post','quote') AND p.deleted_at IS NULL AND p.held_at IS NULL
   AND p.created_at>now()-interval '30 days' AND ` + updatesDiscoveryEligible + ` ORDER BY p.seq DESC LIMIT 220
 ), lexical AS (
  SELECT d.post_id AS id,max(d.seq) AS seq,'lexical' AS origin,count(*)::double precision AS strength
  FROM preferred i JOIN update_topic_aliases alias ON alias.topic=i.topic
   CROSS JOIN LATERAL (
    SELECT d.post_id,d.seq FROM update_discovery_docs d JOIN update_posts p ON p.id=d.post_id
     JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
    WHERE d.terms @@ phraseto_tsquery('simple',alias.term) AND p.audience='public'
     AND d.published_at>now()-interval '30 days' AND ` + updatesDiscoveryEligible + `
    ORDER BY d.seq DESC LIMIT 9
   ) d
  GROUP BY d.post_id ORDER BY max(d.seq) DESC LIMIT 100
 ), ` + updatesGraphSource + `
 sources AS (
  SELECT * FROM followed UNION ALL SELECT * FROM topical UNION ALL SELECT * FROM fresh UNION ALL SELECT * FROM recent UNION ALL SELECT * FROM lexical
  UNION ALL SELECT id,seq,'graph' AS origin,weight AS strength FROM graph_posts
  UNION ALL SELECT p.id,p.seq,'meaning' AS origin,-semantic.pos::double precision AS strength
    FROM unnest($2::text[]) WITH ORDINALITY AS semantic(id,pos)
    JOIN update_posts p ON p.id=semantic.id JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
    WHERE p.audience='public' AND p.kind IN ('post','quote')
     AND EXISTS(SELECT 1 FROM update_embedding_runtime WHERE singleton AND model=$4)
     AND ` + updatesDiscoveryEligible + `
 ), source_rank AS (
  SELECT id,origin,row_number() OVER (PARTITION BY origin ORDER BY strength DESC,seq DESC,id) AS place
   FROM sources
 ), candidates AS (
  SELECT id,bool_or(origin='following') AS in_network,bool_or(origin='new-author') AS emerging,
   bool_or(origin='meaning') AS semantic,bool_or(origin='lexical') AS term_match,
   bit_or(CASE origin WHEN 'following' THEN 1 WHEN 'topic' THEN 2 WHEN 'new-author' THEN 4
    WHEN 'public' THEN 8 WHEN 'lexical' THEN 16 WHEN 'graph' THEN 32 WHEN 'meaning' THEN 64 ELSE 0 END) AS origin_mask,
   least(3.0,sum((CASE origin WHEN 'meaning' THEN 65.0 WHEN 'graph' THEN 52.0
    WHEN 'topic' THEN 48.0 WHEN 'following' THEN 48.0 WHEN 'lexical' THEN 40.0
    WHEN 'new-author' THEN 28.0 ELSE 14.0 END)/(32+place))) AS fusion
  FROM source_rank GROUP BY id
 )
 SELECT p.id,p.author_id,coalesce(o.author_id,p.author_id),p.seq,
  CASE WHEN p.kind='repost' THEN p.original_id ELSE p.id END,
  CASE WHEN char_length(coalesce(o.body,p.body))>=60 THEN md5(trim(regexp_replace(lower(coalesce(o.body,p.body)),'[[:space:]]+',' ','g'))) ELSE '' END,
  coalesce((SELECT jsonb_agg(pt.topic ORDER BY pt.topic) FROM update_post_topics pt
   WHERE pt.post_id=coalesce(o.id,p.id) AND EXISTS(SELECT 1 FROM update_topics active WHERE active.slug=pt.topic AND active.enabled)),'[]'::jsonb),
  c.emerging,
  (f.freshness*6+f.network*2.5+f.meaning*1.1+f.lexical*0.8+f.language_match*1.4+f.topic_affinity+c.fusion)::double precision,
  jsonb_build_array(f.freshness,f.network,f.meaning,f.lexical,f.language_match,(f.topic_affinity+5)/12.0,c.emerging::int),c.origin_mask,
  ` + updatesMediaExactRankSQL + `
 FROM candidates c JOIN update_posts p ON p.id=c.id JOIN accounts rank_author ON rank_author.id=p.author_id
 ` + updatesOriginalRankJoinSQL + `
 CROSS JOIN LATERAL (
 SELECT exp(-greatest(0,extract(epoch FROM (now()-p.created_at)))/259200.0) AS freshness,
  c.in_network::int AS network,c.semantic::int AS meaning,c.term_match::int AS lexical,
  (EXISTS(SELECT 1 FROM update_feed_preferences pf,unnest(pf.languages) lg(tag)
    WHERE pf.viewer_id=$1 AND split_part(coalesce(o.language,p.language),'-',1)=split_part(lg.tag,'-',1)))::int AS language_match,
  coalesce((SELECT greatest(-5,least(7,sum(coalesce(af.affinity,0)
      + CASE WHEN et.topic IS NOT NULL THEN 2.5 ELSE 0 END))) FROM update_post_topics pt
     LEFT JOIN affinities af ON af.topic=pt.topic LEFT JOIN explicit_topics et ON et.topic=pt.topic
     WHERE pt.post_id=coalesce(o.id,p.id)),0)::double precision AS topic_affinity
 ) f
 WHERE ` + updatesFeedEligible


const updatesMediaExactRankSQL = `CASE WHEN p.kind='post' AND p.audience='public' AND NOT rank_author.private_account THEN
   coalesce((SELECT CASE WHEN count(*)=1 THEN min(input_digest) FILTER(
     WHERE mime IN ('image/jpeg','image/png','video/mp4') AND input_digest ~ '^[0-9a-f]{64}$') END
    FROM (SELECT m.mime,m.input_digest FROM update_media m WHERE m.post_id=p.id ORDER BY m.ordinal LIMIT 2) attached),'')
   ELSE '' END,
  NULL::bytea`

const updatesOriginalRankJoinSQL = `LEFT JOIN update_posts o ON o.id=p.original_id AND p.kind='repost'`
const updatesMediaPhotoRankSQL = `coalesce(photo_meta.exact_digest,''),photo_meta.photo_signature`

const updatesMediaPhotoJoinSQL = `CROSS JOIN LATERAL (
  SELECT CASE WHEN count(*)=1 THEN min(input_digest) FILTER(
     WHERE mime IN ('image/jpeg','image/png','video/mp4') AND input_digest ~ '^[0-9a-f]{64}$') END AS exact_digest,
   CASE WHEN count(*)=1 THEN decode(min(encode(photo_signature_v3,'hex')) FILTER(
     WHERE mime IN ('image/jpeg','image/png') AND octet_length(photo_signature_v3)=37),'hex') END AS photo_signature
  FROM (
   SELECT m.mime,m.input_digest,
    CASE WHEN m.photo_signature_epoch=rank_author.updates_photo_epoch
     THEN m.photo_signature_v3 END AS photo_signature_v3
   FROM update_media m
   WHERE m.post_id=p.id AND p.kind='post' AND p.audience='public' AND NOT rank_author.private_account
   ORDER BY m.ordinal LIMIT 2
  ) attached
 ) photo_meta`

var updatesPhotoCandidateRows = strings.Replace(
	strings.Replace(updatesCandidateRows, updatesMediaExactRankSQL, updatesMediaPhotoRankSQL, 1),
	updatesOriginalRankJoinSQL, updatesMediaPhotoJoinSQL+"\n "+updatesOriginalRankJoinSQL, 1,
)

type updatesCandidate struct {
	id, actor, author, canonical, fingerprint string
	seq                                       int64
	topics                                    []string
	emerging                                  bool
	originMask                                uint8
	mediaKey                                  string
	photo                                     updatesPhotoSignature
	features                                  []float64
	vector                                    []float64
	score                                     float64
}

func loadUpdatesCandidates(ctx context.Context, tx *sql.Tx, owner, semanticArray, semanticModel string, graph, photo bool) ([]updatesCandidate, error) {
	query := updatesCandidateRows
	if photo {
		query = updatesPhotoCandidateRows
	}
	rows, err := tx.QueryContext(ctx, query, owner, semanticArray, graph, semanticModel)
	if err != nil {
		return nil, err
	}
	return scanUpdatesCandidates(rows)
}

func scanUpdatesCandidates(rows *sql.Rows) ([]updatesCandidate, error) {
	defer rows.Close()
	out := make([]updatesCandidate, 0, 320)
	for rows.Next() {
		var c updatesCandidate
		var topics, features, photo []byte
		var originMask int32
		if err := rows.Scan(&c.id, &c.actor, &c.author, &c.seq, &c.canonical, &c.fingerprint, &topics, &c.emerging, &c.score, &features, &originMask, &c.mediaKey, &photo); err != nil {
			return nil, err
		}
		if err := json.Unmarshal(topics, &c.topics); err != nil {
			return nil, err
		}
		if err := json.Unmarshal(features, &c.features); err != nil {
			return nil, err
		}
		c.originMask = uint8(originMask)
		c.photo = parseUpdatesPhotoSignature(photo)
		out = append(out, c)
	}
	return out, rows.Err()
}

// Page selection is deterministic, limits repeats from both the reposter and
// original author, and never uses diversity as a replacement for eligibility.
func selectUpdatesSlate(ctx context.Context, candidates []updatesCandidate, limit int) ([]string, error) {
	if limit > 300 {
		limit = 300
	}
	result := make([]string, 0, limit)
	seenItem := map[string]bool{}
	seenText := map[string]bool{}
	seenMedia := map[string]bool{}
	seenPhotoPenalty := make([]float64, len(candidates))
	authorTotal := map[string]int{}
	authors, topics := map[string]int{}, map[string]int{}
	maxSimilarity := make([]float64, len(candidates))
	previousAuthor := ""
	for len(result) < limit {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		pageSlot := len(result) % 30
		if pageSlot == 0 {
			clear(authors)
			clear(topics)
			clear(maxSimilarity)
		}
		pick := -1
		pickScore := math.Inf(-1)
		explore := -1
		exploreScore := math.Inf(-1)
		for i, c := range candidates {
			if seenItem[c.canonical] || c.fingerprint != "" && seenText[c.fingerprint] || math.IsNaN(c.score) || math.IsInf(c.score, 0) {
				continue
			}
			// Penalize repetition instead of dropping every remaining candidate when inventory is thin.
			penalty := float64(authors[c.author])*1.25 + float64(authorTotal[c.author])*0.13
			if c.actor != c.author {
				penalty += float64(authors[c.actor]) * 0.55
			}
			if c.author == previousAuthor {
				penalty += 1.35
			}
			maxTopic := 0
			for _, t := range c.topics {
				if topics[t] > maxTopic {
					maxTopic = topics[t]
				}
			}
			if len(result) < 60 && maxSimilarity[i] > 0.82 {
				penalty += math.Min(2.0, 9.0*(maxSimilarity[i]-0.82))
			}
			if c.mediaKey != "" && seenMedia[c.mediaKey] {
				penalty += 5
			} else {
				penalty += seenPhotoPenalty[i]
			}
			adjusted := c.score - penalty - 0.42*float64(maxTopic)
			if pick < 0 || adjusted > pickScore || adjusted == pickScore && c.seq > candidates[pick].seq {
				pick, pickScore = i, adjusted
			}
			if c.emerging && authors[c.author] == 0 && (explore < 0 || adjusted > exploreScore || adjusted == exploreScore && c.seq > candidates[explore].seq) {
				explore, exploreScore = i, adjusted
			}
		}
		if pick < 0 {
			break
		}
		// A limited fresh-creator slot is only used if its best candidate remains competitive.
		if (pageSlot == 6 || pageSlot == 17) && explore >= 0 && exploreScore >= pickScore-1.6 {
			pick = explore
		}
		c := candidates[pick]
		alreadyRepeated := seenPhotoPenalty[pick] > 0 || (c.mediaKey != "" && seenMedia[c.mediaKey])
		seenItem[c.canonical] = true
		if c.fingerprint != "" {
			seenText[c.fingerprint] = true
		}
		if c.mediaKey != "" {
			seenMedia[c.mediaKey] = true
		}
		// Only the first representative penalizes close photos; do not chain weak matches.
		if c.photo.aspect != 0 && !alreadyRepeated {
			for i, next := range candidates {
				if seenPhotoPenalty[i] < 2 && !seenItem[next.canonical] && c.photo.closeTo(next.photo) {
					weight := 2.0
					if c.photo.horizontal == 0 || next.photo.horizontal == 0 {
						weight = 1.0
					}
					seenPhotoPenalty[i] = max(seenPhotoPenalty[i], weight)
				}
			}
		}
		authors[c.author]++
		authorTotal[c.author]++
		if c.actor != c.author {
			authors[c.actor]++
		}
		for _, t := range c.topics {
			topics[t]++
		}
		if len(result) < 60 {
			updatesMaxSimilarity(c.vector, candidates, maxSimilarity)
		}
		previousAuthor = c.author
		result = append(result, c.id)
	}
	return result, ctx.Err()
}
