package main

import (
	"context"
	"encoding/json"
	"slices"
	"time"
)

const (
	updatesRepeatExposureV1 = "repeat-exposure-v1"
	updatesExposureReadCap  = 96
	updatesExposureMaxUnits = 9 // quarter points; never take off more than 2.25
)

// Prefer the served first-page IDs when planning the bounded read: existing
// diversity rules can put some of them outside the highest 96 raw scores.
func updatesExposurePool(first []string, rows []updatesCandidate) []string {
	ids := make([]string, 0, min(len(rows), updatesExposureReadCap))
	seen := make(map[string]bool, cap(ids))
	add := func(id string) {
		if id != "" && !seen[id] && len(ids) < updatesExposureReadCap {
			seen[id] = true

			ids = append(ids, id)
		}
	}
	for _, id := range first {
		add(id)
	}
	for _, row := range rows {
		if len(ids) >= updatesExposureReadCap {
			break
		}
		add(row.id)
	}
	return ids
}

// Read only bounded, previously acknowledged impressions for this viewer;
// never read bodies or raw receipts, and never count the new snapshot.
// Return only a capped penalty, not timestamps or snapshot identifiers.
func (s *server) loadUpdatesExposure(ctx context.Context, owner, sessionHash string, epoch int64, snapshot string, asOf time.Time, ids []string) (map[string]int, error) {
	return readUpdatesExposure(ctx, s.db, owner, sessionHash, epoch, snapshot, asOf, ids)
}

func readUpdatesExposure(ctx context.Context, read updatesShadowReader, owner, sessionHash string, epoch int64, snapshot string, asOf time.Time, ids []string) (map[string]int, error) {
	if len(ids) == 0 || len(ids) > updatesExposureReadCap || len(snapshot) != 36 || asOf.IsZero() {
		return nil, nil
	}
	pool, err := json.Marshal(ids)
	if err != nil {
		return nil, err
	}
	var raw []byte
	err = read.QueryRowContext(ctx, `WITH viewer AS MATERIALIZED (
 SELECT f.viewer_id,f.learning_reset_at FROM update_feed_preferences f
 WHERE f.viewer_id=$1 AND f.rank_revision=$3 AND f.learn_from_activity AND f.record_feed_impressions
   AND EXISTS(SELECT 1 FROM sessions WHERE account_id=$1 AND token_hash=$2
         AND revoked_at IS NULL AND expires_at>now())
 ), work AS (
 SELECT p.id, least($7::int,coalesce(prior.units,0)) AS units
 FROM viewer v JOIN update_posts p ON p.id IN (SELECT jsonb_array_elements_text($6::jsonb))
 JOIN accounts a ON a.id=p.author_id
 CROSS JOIN LATERAL (
   SELECT sum(CASE WHEN dedup.last_seen > $5::timestamptz - interval '18 hours' THEN 4 ELSE 1 END)::int AS units
   FROM (
     SELECT newest.snapshot_id,max(newest.shown_at) AS last_seen
     FROM (
       SELECT x.snapshot_id,x.shown_at FROM update_feed_impressions x
       WHERE x.viewer_id=v.viewer_id AND x.post_id=p.id AND x.snapshot_id<>$4
         AND x.shown_at<least($5::timestamptz,now())
         AND x.shown_at>greatest($5::timestamptz - interval '48 hours',v.learning_reset_at)
       ORDER BY x.shown_at DESC
       LIMIT 12
     ) newest GROUP BY newest.snapshot_id
     ORDER BY max(newest.shown_at) DESC,newest.snapshot_id LIMIT 3
   ) dedup
 ) prior
 WHERE p.kind='post' AND p.audience='public' AND NOT a.private_account
   AND `+updatesDiscoveryEligible+`
   AND NOT EXISTS(SELECT 1 FROM update_signals sig
    WHERE sig.viewer_id=$1 AND sig.post_id=p.id AND sig.kind IN ('nod','save'))
 )
 SELECT coalesce(jsonb_object_agg(id,units) FILTER (WHERE units>0),'{}'::jsonb) FROM work`,
		owner, sessionHash, epoch, snapshot, asOf, string(pool), updatesExposureMaxUnits).Scan(&raw)
	if err != nil {
		return nil, err
	}
	var result map[string]int
	if err := json.Unmarshal(raw, &result); err != nil {
		return nil, err
	}
	return result, nil
}

// Exposure is a small, bounded tiebreak signal. It cannot add posts, alter
// the original candidates, or override the page's hard eligibility checks.
func updatesRankWithExposure(rows []updatesCandidate, units map[string]int) []updatesCandidate {
	ranked := slices.Clone(rows)
	for i := range ranked {
		penalty := max(0, min(units[ranked[i].id], updatesExposureMaxUnits))
		ranked[i].score -= float64(penalty) / 4
	}
	return ranked
}

func updatesExposureCount(order []string, units map[string]int) int {
	count := 0
	for _, id := range order {
		if units[id] > 0 {
			count++
		}
	}
	return count
}

type updatesExposureSlateQuality struct {
	following, earlyFollowing   bool
	language, earlyLanguage     int
	authors, earlyAuthors       int
	authorPeak, earlyAuthorPeak int
	actorPeak, earlyActorPeak   int
	topicPeak, earlyTopicPeak   int
}

func updatesExposureQuality(order []string, rows []updatesCandidate) (updatesExposureSlateQuality, bool) {
	var quality updatesExposureSlateQuality
	lookup := make(map[string]updatesCandidate, len(rows))
	for _, row := range rows {
		lookup[row.id] = row
	}
	authors, actors := make(map[string]int, len(order)), make(map[string]int, len(order))
	topics := make(map[string]int, len(order))
	seen := make(map[string]bool, len(order))
	for i, id := range order {
		row, ok := lookup[id]
		if !ok || seen[id] || row.author == "" {
			return quality, false
		}
		seen[id] = true
		if row.originMask&updatesFollowingOriginMask != 0 {
			quality.following = true
			if i < updatesColdStartViewport {
				quality.earlyFollowing = true
			}
		}
		if len(row.features) > 4 && row.features[4] == 1 {
			quality.language++
			if i < 5 {
				quality.earlyLanguage++
			}
		}
		actor := row.actor
		if actor == "" {
			actor = row.author
		}
		authors[row.author]++
		actors[actor]++
		quality.authorPeak = max(quality.authorPeak, authors[row.author])
		quality.actorPeak = max(quality.actorPeak, actors[actor])
		if topic := coldStartTopic(row); topic != "" {
			topics[topic]++
			quality.topicPeak = max(quality.topicPeak, topics[topic])
		}
		if i < updatesColdStartViewport {
			quality.earlyAuthors = len(authors)
			quality.earlyAuthorPeak = quality.authorPeak
			quality.earlyActorPeak = quality.actorPeak
			quality.earlyTopicPeak = quality.topicPeak
		}
	}
	quality.authors = len(authors)
	return quality, true
}

func updatesSelectExposureSlate(ctx context.Context, first []string, rows []updatesCandidate, units map[string]int) ([]string, error) {
	ranked, err := selectUpdatesSlate(ctx, updatesRankWithExposure(rows, units), updatesRankShadowDepth)
	if err != nil {
		return nil, err
	}
	if len(ranked) != len(first) || updatesExposureCount(ranked, units) >= updatesExposureCount(first, units) {
		return first, nil
	}
	original, ok := updatesExposureQuality(first, rows)
	candidate, complete := updatesExposureQuality(ranked, rows)
	if !ok || !complete || candidate.earlyLanguage < original.earlyLanguage || candidate.language < original.language || candidate.authors < original.authors {
		return first, nil
	}
	return ranked, nil
}
