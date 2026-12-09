package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"time"
)

const updatesCombinedV1 = "combined-guarded-v1"

// Combined comparison has its own single-connection budget. An optional
// post-commit read must not hold a checkout needed by authenticated serving.
func newUpdatesCombinedPool(dsn string) (*sql.DB, error) {
	pool, err := sql.Open("pgx", dsn)
	if err != nil {
		return nil, err
	}
	pool.SetMaxOpenConns(1)
	pool.SetMaxIdleConns(1)
	pool.SetConnMaxIdleTime(time.Minute)
	pool.SetConnMaxLifetime(15 * time.Minute)
	return pool, nil
}

type updatesShadowReader interface {
	QueryRowContext(context.Context, string, ...any) *sql.Row
}

type updatesCombinedInput struct {
	Cold     bool
	Cues     updatesCueInput
	Exposure map[string]int
	Eligible map[string]bool
}

func (in updatesCombinedInput) hasCues() bool {
	return (len(in.Cues.Terms) > 0 || len(in.Cues.UnicodeTerms) > 0) && len(in.Cues.Documents) > 0
}

// Keep the scoring universe inside the bounded transaction view. A stale
// served baseline invalidates the comparison rather than changing its arm.
func (in updatesCombinedInput) verifiedRows(first []string, rows []updatesCandidate) []updatesCandidate {
	for _, id := range first {
		if !in.Eligible[id] {
			return nil
		}
	}
	verified := make([]updatesCandidate, 0, len(in.Eligible))
	for _, row := range rows {
		if in.Eligible[row.id] {
			verified = append(verified, row)
		}
	}
	return verified
}

func readUpdatesCombinedEligibility(ctx context.Context, read updatesShadowReader, owner, sessionHash string,
	epoch int64, pool []string) (map[string]bool, error) {
	if len(pool) == 0 || len(pool) > updatesExposureReadCap {
		return nil, nil
	}
	ids, err := json.Marshal(pool)
	if err != nil {
		return nil, err
	}
	var raw []byte
	err = read.QueryRowContext(ctx, `WITH viewer AS MATERIALIZED (
 SELECT f.viewer_id FROM update_feed_preferences f
 WHERE f.viewer_id=$1 AND f.rank_revision=$3 AND f.learn_from_activity AND f.record_feed_impressions
   AND EXISTS(SELECT 1 FROM sessions WHERE account_id=$1 AND token_hash=$2
         AND revoked_at IS NULL AND expires_at>now())
 )
 SELECT coalesce(jsonb_object_agg(p.id,true),'{}'::jsonb)
 FROM viewer v JOIN update_posts p ON p.id IN (SELECT jsonb_array_elements_text($4::jsonb))
 WHERE `+updatesSnapshotEligible, owner, sessionHash, epoch, string(ids)).Scan(&raw)
	if err != nil {
		return nil, err
	}
	var eligible map[string]bool
	err = json.Unmarshal(raw, &eligible)
	return eligible, err
}

// Reuse the variant readers under one database snapshot. They all recheck
// consent, owner and visibility rather than trusting rank-time metadata.
// The worker's original deadline covers all reads and bounded scoring.
func (s *server) loadUpdatesCombined(ctx context.Context, owner, sessionHash string, epoch int64, snapshot string,
	asOf time.Time, first, pool []string) (updatesCombinedInput, error) {
	var in updatesCombinedInput
	if s.updatesCombinedDB == nil || s.updatesCombinedDB == s.db {
		return in, errors.New("combined shadow requires an isolated connection pool")
	}
	read, err := s.updatesCombinedDB.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return in, err
	}
	defer read.Rollback()
	in.Eligible, err = readUpdatesCombinedEligibility(ctx, read, owner, sessionHash, epoch, pool)
	if err != nil {
		return updatesCombinedInput{}, err
	}
	for _, id := range first {
		if !in.Eligible[id] {
			return updatesCombinedInput{}, nil
		}
	}
	in.Cold, err = readUpdatesColdStart(ctx, read, owner, sessionHash, epoch, first)
	if err != nil {
		return updatesCombinedInput{}, err
	}
	in.Exposure, err = readUpdatesExposure(ctx, read, owner, sessionHash, epoch, snapshot, asOf, pool)
	if err != nil {
		return updatesCombinedInput{}, err
	}
	if !in.Cold {
		in.Cues, err = readUpdatesCueInput(ctx, read, owner, sessionHash, epoch, pool, true)
		if err != nil {
			return updatesCombinedInput{}, err
		}
	}
	if err = read.Commit(); err != nil {
		return updatesCombinedInput{}, err
	}
	return in, nil
}

type updatesCombinedPage struct {
	ids                       []string
	topicsBefore, topicsAfter int
}

func updatesCombinedKeepsQuality(first, next []string, rows []updatesCandidate, recent map[string]int) bool {
	if len(first) != len(next) || updatesExposureCount(next, recent) > updatesExposureCount(first, recent) {
		return false
	}
	early := min(len(first), 5)
	if updatesExposureCount(next[:early], recent) > updatesExposureCount(first[:early], recent) {
		return false
	}
	old, ok := updatesExposureQuality(first, rows)
	newer, complete := updatesExposureQuality(next, rows)
	return ok && complete && newer.earlyLanguage >= old.earlyLanguage && newer.language >= old.language && newer.authors >= old.authors
}

func updatesCombinedTopicCount(first []string, rows []updatesCandidate) int {
	lookup := make(map[string]string, len(rows))
	for _, row := range rows {
		lookup[row.id] = coldStartTopic(row)
	}
	seen := make(map[string]bool)
	for _, id := range first[:min(len(first), updatesColdStartViewport)] {
		if topic := lookup[id]; topic != "" {
			seen[topic] = true
		}
	}
	return len(seen)
}

// Explicit topic cues and recent exposure compete in the same candidate
// scores. Do not accept a rerank that loses language or creator coverage,
// or pushes additional seen posts into the first five or first ten.
func updatesCombinedSlate(ctx context.Context, first []string, rows []updatesCandidate, in updatesCombinedInput) (updatesCombinedPage, error) {
	out := updatesCombinedPage{ids: first}
	if !in.Cold && in.hasCues() {
		ranked := updatesRankWithExposure(updatesRankWithUnicodeCues(rows, in.Cues), in.Exposure)
		next, err := selectUpdatesSlate(ctx, ranked, updatesRankShadowDepth)
		if err != nil {
			return out, err
		}
		if updatesCombinedKeepsQuality(first, next, rows, in.Exposure) {
			out.ids = next
			return out, nil
		}
	}
	// If the contextual arm regresses, try the narrow repeat-only adjustment.
	if len(in.Exposure) > 0 {
		next, err := updatesSelectExposureSlate(ctx, first, rows, in.Exposure)
		if err != nil {
			return out, err
		}
		if updatesCombinedKeepsQuality(first, next, rows, in.Exposure) &&
			(!in.Cold || updatesCombinedTopicCount(next, rows) >= updatesCombinedTopicCount(first, rows)) {
			out.ids = next
		}
	}
	if in.Cold {
		out.topicsBefore = updatesCombinedTopicCount(first, rows)
		next, _, _ := updatesColdStartSlate(out.ids, rows)
		if updatesCombinedKeepsQuality(out.ids, next, rows, in.Exposure) {
			out.ids = next
		}
		out.topicsAfter = updatesCombinedTopicCount(out.ids, rows)
	}
	return out, nil
}
