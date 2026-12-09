package main

import (
	"context"
	"encoding/json"
	"net/http"
	"sort"
	"strconv"
	"time"
)

const updatesCueDocumentLimit = 96

type updatesCueInput struct {
	Terms        []string          `json:"terms"`
	UnicodeTerms []string          `json:"unicodeTerms"`
	Documents    map[string]string `json:"documents"`
}

func (s *server) configureUpdatesCueShadow(basis, variant string) {
	s.updatesCueShadow, s.updatesCueShadowVariant = nil, ""
	if variant != "" && variant != updatesCueSpecificityV1 && variant != updatesCueUnicodeV3 && variant != updatesColdStartV1 && variant != updatesRepeatExposureV1 && variant != updatesCombinedV1 {
		return
	}
	s.updatesCueShadow = newUpdatesRankShadow(basis)
	if s.updatesCueShadow != nil {
		s.updatesCueShadowVariant = variant
	}
}

func (s *server) cueShadowVariant() string {
	switch s.updatesCueShadowVariant {
	case updatesCueUnicodeV3, updatesColdStartV1, updatesRepeatExposureV1, updatesCombinedV1:
		return s.updatesCueShadowVariant
	}
	return updatesCueSpecificityV1
}

// A single consistent read rechecks session, preference epoch, measurement
// opt-in, and current access. Only public originals supply bounded text.
func (s *server) loadUpdatesCueInput(ctx context.Context, owner, sessionHash string, epoch int64, ids []string) (updatesCueInput, error) {
	return readUpdatesCueInput(ctx, s.db, owner, sessionHash, epoch, ids, s.cueShadowVariant() == updatesCueUnicodeV3)
}

func readUpdatesCueInput(ctx context.Context, read updatesShadowReader, owner, sessionHash string, epoch int64, ids []string, unicodeCues bool) (updatesCueInput, error) {
	var out updatesCueInput
	if len(ids) == 0 || len(ids) > updatesCueDocumentLimit {
		return out, nil
	}
	b, err := json.Marshal(ids)
	if err != nil {
		return out, err
	}
	var raw []byte
	err = read.QueryRowContext(ctx, `WITH viewer AS MATERIALIZED (
 SELECT f.viewer_id FROM update_feed_preferences f
 WHERE f.viewer_id=$1 AND f.rank_revision=$3 AND f.learn_from_activity AND f.record_feed_impressions
 AND EXISTS(SELECT 1 FROM sessions WHERE account_id=$1 AND token_hash=$2
  AND revoked_at IS NULL AND expires_at>now())
 ), cues AS MATERIALIZED (
 SELECT DISTINCT a.term FROM viewer v JOIN update_interests i ON i.viewer_id=v.viewer_id
 JOIN update_topics t ON t.slug=i.topic AND t.enabled
 JOIN update_topic_aliases a ON a.topic=i.topic
 WHERE a.term ~ '^[a-z][a-z0-9]{3,31}$' ORDER BY a.term LIMIT 3
 ), unicode_cues AS MATERIALIZED (
 SELECT DISTINCT ON (bucket.term) bucket.term,i.topic,bucket.n
 FROM viewer v JOIN update_interests i ON i.viewer_id=v.viewer_id
 JOIN update_topics t ON t.slug=i.topic AND t.enabled
 CROSS JOIN LATERAL (
  SELECT pre.term,row_number() OVER (ORDER BY pre.term COLLATE "C") AS n FROM
   (SELECT candidate.term FROM update_topic_aliases candidate WHERE candidate.topic=t.slug
     AND octet_length(candidate.term)>char_length(candidate.term) AND char_length(candidate.term)<=48
     ORDER BY candidate.term COLLATE "C" LIMIT 4) pre
 ) bucket
 WHERE $5::boolean ORDER BY bucket.term,bucket.n,i.topic
 ), bounded_unicode AS MATERIALIZED (
 SELECT term,n,topic FROM unicode_cues ORDER BY n,topic,term COLLATE "C" LIMIT $6
 ), docs AS (
 SELECT p.id,left(p.body,1500) AS body
 FROM viewer v JOIN update_posts p ON p.id IN (SELECT jsonb_array_elements_text($4::jsonb))
 JOIN accounts a ON a.id=p.author_id
 WHERE (EXISTS(SELECT 1 FROM cues) OR EXISTS(SELECT 1 FROM bounded_unicode)) AND p.kind='post' AND p.audience='public' AND NOT a.private_account
 AND `+updatesDiscoveryEligible+`
 ) SELECT jsonb_build_object(
  'terms',coalesce((SELECT jsonb_agg(term ORDER BY term) FROM cues),'[]'::jsonb),
  'unicodeTerms',coalesce((SELECT jsonb_agg(term ORDER BY n,topic,term COLLATE "C") FROM bounded_unicode),'[]'::jsonb),
  'documents',coalesce((SELECT jsonb_object_agg(id,body) FROM docs),'{}'::jsonb))`,
		owner, sessionHash, epoch, string(b), unicodeCues, updatesUnicodeAliasRead).Scan(&raw)
	if err != nil {
		return out, err
	}
	err = json.Unmarshal(raw, &out)
	return out, err
}

// Only post-commit baseline snapshots can be sampled. No candidate writes,
// client results, or new ranking fetch are issued by the shadow.
func (s *server) tryUpdatesCueShadow(r *http.Request, owner string, epoch int64, snapshot, version string, rows []updatesCandidate, baseline []string) {
	shadow := s.updatesCueShadow
	if shadow == nil || s.updatesRankShadow != nil || s.updatesPhotoSimilarity || s.updatesModelRollout.basis != 0 ||
		(s.cueShadowVariant() == updatesCombinedV1 && (s.updatesCombinedDB == nil || s.updatesCombinedDB == s.db)) ||
		version != updatesRichVersion(false) || len(snapshot) < 16 || len(rows) == 0 || len(baseline) == 0 {
		return
	}
	sample, err := strconv.ParseUint(snapshot[:16], 16, 64)
	if err != nil || sample%10000 >= shadow.basis {
		return
	}
	combined := s.cueShadowVariant() == updatesCombinedV1
	select {
	case shadow.slot <- struct{}{}:
	default:
		shadow.mu.Lock()
		shadow.stats.Saturated++
		if combined {
			shadow.combined.Saturated++
		}
		shadow.mu.Unlock()
		return
	}
	sessionHash := hashToken(bearer(r))
	asOf := time.Now() // capture before the worker can observe a newer receipt
	candidates := append([]updatesCandidate(nil), rows...)
	first := append([]string(nil), baseline[:min(len(baseline), updatesRankShadowDepth)]...)
	go func() {
		defer func() { <-shadow.slot }()
		ctx, cancel := context.WithTimeout(context.Background(), 90*time.Millisecond)
		defer cancel()
		if s.cueShadowVariant() == updatesColdStartV1 {
			allowed, err := s.allowUpdatesColdStart(ctx, owner, sessionHash, epoch, first)
			if err != nil {
				shadow.unfinished()
				return
			}
			if allowed {
				order, before, after := updatesColdStartSlate(first, candidates)
				shadow.recordWithColdTopics(first, order, candidates, before, after)
			}
			return
		}
		sort.SliceStable(candidates, func(i, j int) bool {
			if candidates[i].score != candidates[j].score {
				return candidates[i].score > candidates[j].score
			}
			return candidates[i].seq > candidates[j].seq
		})
		if combined {
			pool := updatesExposurePool(first, candidates)
			input, err := s.loadUpdatesCombined(ctx, owner, sessionHash, epoch, snapshot, asOf, first, pool)
			if err != nil {
				shadow.unfinished()
				shadow.recordCombinedError(ctx, err)
				return
			}
			verified := input.verifiedRows(first, candidates)
			if len(verified) == 0 || (!input.Cold && !input.hasCues() && len(input.Exposure) == 0) {
				shadow.mu.Lock()
				shadow.combined.NoInput++
				shadow.mu.Unlock()
				return
			}
			out, err := updatesCombinedSlate(ctx, first, verified, input)
			if err != nil {
				shadow.unfinished()
				shadow.recordCombinedError(ctx, err)
				return
			}
			shadow.recordComparison(first, out.ids, verified, out.topicsBefore, out.topicsAfter,
				updatesExposureCount(first, input.Exposure), updatesExposureCount(out.ids, input.Exposure))
			shadow.recordCombinedCompletion(time.Since(asOf), out.decision)
			return
		}
		if s.cueShadowVariant() == updatesRepeatExposureV1 {
			pool := updatesExposurePool(first, candidates)
			units, err := s.loadUpdatesExposure(ctx, owner, sessionHash, epoch, snapshot, asOf, pool)
			if err != nil {
				shadow.unfinished()
				return
			}
			if len(units) == 0 {
				return
			}
			result, err := updatesSelectExposureSlate(ctx, first, candidates, units)
			if err != nil {
				shadow.unfinished()
				return
			}
			shadow.recordWithExposure(first, result, candidates, updatesExposureCount(first, units), updatesExposureCount(result, units))
			return
		}
		count := min(len(candidates), updatesCueDocumentLimit)
		ids := make([]string, 0, count)
		for _, row := range candidates[:count] {
			ids = append(ids, row.id)
		}
		input, err := s.loadUpdatesCueInput(ctx, owner, sessionHash, epoch, ids)
		if err != nil {
			shadow.unfinished()
			return
		}
		if (len(input.Terms) == 0 && len(input.UnicodeTerms) == 0) || len(input.Documents) == 0 {
			return
		}
		var ranked []updatesCandidate
		if s.cueShadowVariant() == updatesCueUnicodeV3 {
			ranked = updatesRankWithUnicodeCues(candidates, input)
		} else {
			ranked = updatesRankWithSpecificity(candidates, input.Documents, input.Terms)
		}
		result, err := selectUpdatesSlate(ctx, ranked, updatesRankShadowDepth)
		if err != nil {
			shadow.unfinished()
			return
		}
		shadow.record(first, result, ranked)
	}()
}
