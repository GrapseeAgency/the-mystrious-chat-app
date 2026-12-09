package main

import (
	"context"
	"encoding/json"
	"math"
	"slices"
)

const (
	updatesColdStartV1         = "cold-start-slate-v1"
	updatesColdStartViewport   = 5
	updatesColdStartShiftLimit = 2
	updatesColdStartScoreGap   = 1.5
)

// Only a reader without explicit topics, follows or saved feed signals is
// eligible. Recheck the exact page IDs in the same read. No body, account
// history, or topic inference is fetched. Unsupported/restricted pages are
// skipped rather than compared on a narrowed pool.
func (s *server) allowUpdatesColdStart(ctx context.Context, owner, sessionHash string, epoch int64, first []string) (bool, error) {
	return readUpdatesColdStart(ctx, s.db, owner, sessionHash, epoch, first)
}

func readUpdatesColdStart(ctx context.Context, read updatesShadowReader, owner, sessionHash string, epoch int64, first []string) (bool, error) {
	if len(first) < updatesColdStartViewport || len(first) > updatesRankShadowDepth {
		return false, nil
	}
	packed, err := json.Marshal(first)
	if err != nil {
		return false, err
	}
	var allowed bool
	err = read.QueryRowContext(ctx, `WITH viewer AS MATERIALIZED (
 SELECT f.viewer_id FROM update_feed_preferences f
 WHERE f.viewer_id=$1 AND f.rank_revision=$3 AND f.learn_from_activity AND f.record_feed_impressions
 AND EXISTS(SELECT 1 FROM sessions WHERE account_id=$1 AND token_hash=$2
    AND revoked_at IS NULL AND expires_at>now())
 AND NOT EXISTS(SELECT 1 FROM update_interests WHERE viewer_id=$1)
 AND NOT EXISTS(SELECT 1 FROM update_follows WHERE viewer_id=$1)
 AND NOT EXISTS(SELECT 1 FROM update_signals WHERE viewer_id=$1)
 ), pool AS MATERIALIZED (
 SELECT DISTINCT value AS id FROM jsonb_array_elements_text($4::jsonb)
 )
 SELECT EXISTS(SELECT 1 FROM viewer) AND (
  SELECT count(*) FROM viewer v JOIN pool ON true JOIN update_posts p ON p.id=pool.id
  JOIN accounts a ON a.id=p.author_id
  WHERE p.kind='post' AND p.audience='public' AND NOT a.private_account
   AND `+updatesDiscoveryEligible+`
 ) = $5`, owner, sessionHash, epoch, string(packed), len(first)).Scan(&allowed)
	return allowed, err
}

func coldStartLanguage(c updatesCandidate) bool {
	// The rich rank SQL emits an exact base-language match as feature four.
	return len(c.features) > 4 && c.features[4] == 1
}

func coldStartTopic(c updatesCandidate) string {
	if len(c.topics) == 0 {
		return ""
	}
	// Stable, server-classified primary topic. Multiple tags cannot add
	// multiple credits to a single post.
	return c.topics[0]
}

func coldStartAdjacentRepeats(cards []updatesCandidate) int {
	repeat := 0
	for i := 1; i < len(cards); i++ {
		if cards[i].author == cards[i-1].author {
			repeat++
		}
	}
	return repeat
}

func coldStartDistinctTopics(cards []updatesCandidate) int {
	seen := make(map[string]bool, len(cards))
	for _, c := range cards[:min(len(cards), updatesColdStartViewport)] {
		if topic := coldStartTopic(c); topic != "" {
			seen[topic] = true
		}
	}
	return len(seen)
}

// Rerank only the existing first ten, never fetch or insert a candidate.
// Keep the first two unchanged; at most two swaps within the next two
// positions improve early diversity without bumping any language match down
// for a non-match or increasing adjacent author repetition.
func updatesColdStartSlate(first []string, rows []updatesCandidate) (ids []string, before, after int) {
	ids = slices.Clone(first)
	if len(ids) < updatesColdStartViewport || len(ids) > updatesRankShadowDepth {
		return ids, 0, 0
	}
	lookup := make(map[string]updatesCandidate, len(rows))
	for _, r := range rows {
		lookup[r.id] = r
	}
	seenIDs := make(map[string]bool, len(ids))
	cards := make([]updatesCandidate, 0, len(ids))
	for _, id := range ids {
		r, ok := lookup[id]
		if !ok || seenIDs[id] || r.author == "" || math.IsNaN(r.score) || math.IsInf(r.score, 0) {
			return ids, 0, 0
		}
		seenIDs[id] = true
		cards = append(cards, r)
	}
	before = coldStartDistinctTopics(cards)
	seenTopics := map[string]bool{}
	remaining := updatesColdStartShiftLimit
	for i := 0; i < updatesColdStartViewport; i++ {
		topic := coldStartTopic(cards[i])
		if i >= 2 && remaining > 0 && (topic == "" || seenTopics[topic]) {
			for j := i + 1; j < len(cards) && j <= i+updatesColdStartShiftLimit; j++ {
				p := cards[j]
				newTopic := coldStartTopic(p)
				if newTopic == "" || seenTopics[newTopic] {
					continue
				}
				// Require actual first-viewport gain. A swap confined to the
				// first five cannot improve its category count.
				if j < updatesColdStartViewport {
					continue
				}
				if cards[i].score-p.score > updatesColdStartScoreGap {
					continue
				}
				if !coldStartLanguage(p) && slices.ContainsFunc(cards[i:j], coldStartLanguage) {
					continue
				}
				repeat, distinct := coldStartAdjacentRepeats(cards), coldStartDistinctTopics(cards)
				cards[i], cards[j] = p, cards[i]
				if coldStartAdjacentRepeats(cards) > repeat || coldStartDistinctTopics(cards) <= distinct {
					cards[i], cards[j] = cards[j], cards[i]
					continue
				}
				remaining--
				topic = newTopic
				break
			}
		}
		if topic != "" {
			seenTopics[topic] = true
		}
	}
	for i, r := range cards {
		ids[i] = r.id
	}
	return ids, before, coldStartDistinctTopics(cards)
}
