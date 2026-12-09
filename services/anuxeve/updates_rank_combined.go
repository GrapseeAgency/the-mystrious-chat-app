package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"slices"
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
	Eligible map[string]string // eligible ID -> preferred base language, or empty
}

func (in updatesCombinedInput) hasCues() bool {
	return (len(in.Cues.Terms) > 0 || len(in.Cues.UnicodeTerms) > 0) && len(in.Cues.Documents) > 0
}

// Keep the scoring universe inside the bounded transaction view. A stale
// served baseline invalidates the comparison rather than changing its arm.
func (in updatesCombinedInput) verifiedRows(first []string, rows []updatesCandidate) []updatesCandidate {
	for _, id := range first {
		if _, ok := in.Eligible[id]; !ok {
			return nil
		}
	}
	verified := make([]updatesCandidate, 0, len(in.Eligible))
	for _, row := range rows {
		if _, ok := in.Eligible[row.id]; ok {
			verified = append(verified, row)
		}
	}
	return verified
}

func readUpdatesCombinedEligibility(ctx context.Context, read updatesShadowReader, owner, sessionHash string,
	epoch int64, pool []string) (map[string]string, error) {
	if len(pool) == 0 || len(pool) > updatesExposureReadCap {
		return nil, nil
	}
	ids, err := json.Marshal(pool)
	if err != nil {
		return nil, err
	}
	var raw []byte
	err = read.QueryRowContext(ctx, `WITH viewer AS MATERIALIZED (
 SELECT f.viewer_id,f.languages FROM update_feed_preferences f
 WHERE f.viewer_id=$1 AND f.rank_revision=$3 AND f.learn_from_activity AND f.record_feed_impressions
   AND EXISTS(SELECT 1 FROM sessions WHERE account_id=$1 AND token_hash=$2
         AND revoked_at IS NULL AND expires_at>now())
 )
 SELECT coalesce(jsonb_object_agg(p.id,CASE WHEN EXISTS (
   SELECT 1 FROM unnest(v.languages) AS preferred(tag)
    WHERE lang.base=split_part(preferred.tag,'-',1)
 ) THEN lang.base ELSE '' END),'{}'::jsonb)
 FROM viewer v JOIN update_posts p ON p.id IN (SELECT jsonb_array_elements_text($4::jsonb))
 LEFT JOIN update_posts o ON o.id=p.original_id AND p.kind='repost'
 CROSS JOIN LATERAL (SELECT split_part(coalesce(o.language,p.language),'-',1) AS base) lang
 WHERE `+updatesSnapshotEligible, owner, sessionHash, epoch, string(ids)).Scan(&raw)
	if err != nil {
		return nil, err
	}
	var eligible map[string]string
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
		if _, ok := in.Eligible[id]; !ok {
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

type updatesCombinedPath uint8

const (
	combinedBaseline updatesCombinedPath = iota
	combinedContextual
	combinedExposure
	combinedCueFallback
	combinedColdDiversity
	combinedLocalCue
	combinedTailCue
)

var combinedPathNames = [...]string{"baseline", "blended", "exposureOnly", "cueOnly", "coldDiversity", "localCue", "tailCue"}

type updatesCombinedGuard uint8

const (
	combinedGuardOK updatesCombinedGuard = iota
	combinedGuardInventory
	combinedGuardRepeat
	combinedGuardLanguage
	combinedGuardCreator
	combinedGuardTopic
	combinedGuardFollows
)

var combinedGuardNames = [...]string{"", "inventory", "repeat", "language", "creator", "topic", "following"}

type updatesCombinedDecision struct {
	path     updatesCombinedPath
	rejected uint16
}

func (d *updatesCombinedDecision) allow(reason updatesCombinedGuard) bool {
	if reason == combinedGuardOK {
		return true
	}
	d.rejected |= 1 << reason
	return false
}

type updatesCombinedPage struct {
	ids                       []string
	topicsBefore, topicsAfter int
	decision                  updatesCombinedDecision
}

// An equal number of preferred-language posts can still erase one of
// a multilingual reader's languages. Keep every represented preferred
// base language in each viewport; never invent one from body text.
func updatesCombinedKeepsLanguages(first, next []string, preferred map[string]string) bool {
	needed := make(map[string]struct{})
	for _, id := range first {
		if lang := preferred[id]; lang != "" {
			needed[lang] = struct{}{}
		}
	}
	for _, id := range next {
		delete(needed, preferred[id])
	}
	return len(needed) == 0
}

func updatesCombinedKeepsQuality(first, next []string, rows []updatesCandidate, recent map[string]int, preferred map[string]string) bool {
	return updatesCombinedQualityGuard(first, next, rows, recent, preferred) == combinedGuardOK
}

func updatesCombinedQualityGuard(first, next []string, rows []updatesCandidate, recent map[string]int,
	preferred map[string]string) updatesCombinedGuard {
	if len(first) != len(next) {
		return combinedGuardInventory
	}
	early := min(len(first), updatesColdStartViewport)
	if updatesExposureCount(next, recent) > updatesExposureCount(first, recent) ||
		updatesExposureCount(next[:early], recent) > updatesExposureCount(first[:early], recent) {
		return combinedGuardRepeat
	}
	if !updatesCombinedKeepsLanguages(first[:early], next[:early], preferred) ||
		!updatesCombinedKeepsLanguages(first, next, preferred) {
		return combinedGuardLanguage
	}
	old, ok := updatesExposureQuality(first, rows)
	newer, complete := updatesExposureQuality(next, rows)
	if !ok || !complete {
		return combinedGuardInventory
	}
	if newer.earlyLanguage < old.earlyLanguage || newer.language < old.language {
		return combinedGuardLanguage
	}
	if newer.earlyAuthors < old.earlyAuthors || newer.authors < old.authors ||
		newer.earlyAuthorPeak > old.earlyAuthorPeak || newer.authorPeak > old.authorPeak ||
		newer.earlyActorPeak > old.earlyActorPeak || newer.actorPeak > old.actorPeak {
		return combinedGuardCreator
	}
	if newer.earlyTopicPeak > old.earlyTopicPeak || newer.topicPeak > old.topicPeak {
		return combinedGuardTopic
	}
	if old.earlyFollowing && !newer.earlyFollowing || old.following && !newer.following {
		return combinedGuardFollows
	}
	return combinedGuardOK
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

// Require measurable cue coverage before accepting a cue-only fallback.
// A reordered slate caused merely by narrowing the shared pool is not a win.
func updatesCombinedCueImproves(first, next []string, original, lifted []updatesCandidate) bool {
	if len(first) != len(next) || len(original) != len(lifted) {
		return false
	}
	improved := make(map[string]bool)
	for i, row := range original {
		if row.id == lifted[i].id && lifted[i].score > row.score {
			improved[row.id] = true
		}
	}
	count := func(order []string) int {
		n := 0
		for _, id := range order {
			if improved[id] {
				n++
			}
		}
		return n
	}
	depth := min(len(first), updatesColdStartViewport)
	early, total := count(next[:depth])-count(first[:depth]), count(next)-count(first)
	return early >= 0 && total >= 0 && (early > 0 || total > 0)
}

// When every broader ordering is rejected, preserve the baseline inventory
// and try one competitive cue match across the first-viewport boundary.
// Use at most three swaps, with nearest moves first and positions 1–2 fixed.
func updatesCombinedLocalCue(ctx context.Context, first []string, rows, lifted []updatesCandidate,
	guard func([]string) bool) ([]string, error) {
	if len(first) <= updatesColdStartViewport || len(rows) != len(lifted) {
		return first, nil
	}
	original, boosts := make(map[string]float64), make(map[string]float64)
	for i, row := range rows {
		if row.id != lifted[i].id {
			return first, nil
		}
		original[row.id] = row.score
		if lifted[i].score > row.score {
			boosts[row.id] = lifted[i].score
		}
	}
	for distance := 1; distance <= 2; distance++ {
		for i := updatesColdStartViewport - 1; i+distance >= updatesColdStartViewport; i-- {
			if err := ctx.Err(); err != nil {
				return first, err
			}
			j := i + distance
			if j >= len(first) {
				continue
			}
			promoted, matched := boosts[first[j]]
			floor, known := original[first[i]]
			if _, displacingCue := boosts[first[i]]; !matched || !known || displacingCue || promoted < floor {
				continue
			}
			alternative := slices.Clone(first)
			alternative[i], alternative[j] = alternative[j], alternative[i]
			if guard(alternative) {
				return alternative, nil
			}
		}
	}
	return first, nil
}

// Try a single competitive discovery in the last three positions after
// larger alternatives fail. The first seven results and their order
// stay fixed. Existing deduplication remains a hard eligibility check.
func updatesCombinedTailCue(ctx context.Context, first []string, rows, lifted []updatesCandidate,
	guard func([]string) bool) ([]string, error) {
	if len(first) < updatesRankShadowDepth || len(rows) != len(lifted) {
		return first, nil
	}
	inPage := make(map[string]bool, len(first))
	for _, id := range first {
		inPage[id] = true
	}
	lookup := make(map[string]updatesCandidate, len(rows))
	probe := make([]updatesCandidate, 0, len(rows))
	for i, row := range rows {
		if row.id != lifted[i].id {
			return first, nil
		}
		lookup[row.id] = row
		if row.canonical != "" && !inPage[row.id] && lifted[i].score > row.score {
			probe = append(probe, lifted[i])
		}
	}
	slices.SortStableFunc(probe, func(a, b updatesCandidate) int {
		if a.score > b.score {
			return -1
		}
		if a.score < b.score {
			return 1
		}
		if a.seq > b.seq {
			return -1
		}
		if a.seq < b.seq {
			return 1
		}
		return 0
	})
	for _, candidate := range probe[:min(len(probe), 3)] {
		for slot := len(first) - 1; slot >= len(first)-3; slot-- {
			if err := ctx.Err(); err != nil {
				return first, err
			}
			old, valid := lookup[first[slot]]
			if !valid || candidate.score < old.score {
				continue
			}
			duplicate := false
			for i, id := range first {
				if i == slot {
					continue
				}
				row := lookup[id]
				if row.canonical == candidate.canonical ||
					candidate.fingerprint != "" && row.fingerprint == candidate.fingerprint {
					duplicate = true
					break
				}
			}
			if duplicate {
				continue
			}
			order := slices.Clone(first)
			order[slot] = candidate.id
			if updatesCombinedCueImproves(first, order, rows, lifted) && guard(order) {
				return order, nil
			}
		}
	}
	return first, nil
}

// Explicit topic cues and recent exposure compete in the same candidate
// scores. Do not accept a rerank that loses language or creator coverage,
// or pushes additional seen posts into the first five or first ten.
func updatesCombinedSlate(ctx context.Context, first []string, rows []updatesCandidate, in updatesCombinedInput) (updatesCombinedPage, error) {
	out := updatesCombinedPage{ids: first}
	guard := func(order []string) bool {
		return out.decision.allow(updatesCombinedQualityGuard(first, order, rows, in.Exposure, in.Eligible))
	}
	use := func(order []string, path updatesCombinedPath) {
		if !slices.Equal(out.ids, order) {
			out.ids, out.decision.path = order, path
		}
	}
	var lifted []updatesCandidate
	if !in.Cold && in.hasCues() {
		lifted = updatesRankWithUnicodeCues(rows, in.Cues)
		ranked := updatesRankWithExposure(lifted, in.Exposure)
		next, err := selectUpdatesSlate(ctx, ranked, updatesRankShadowDepth)
		if err != nil {
			return out, err
		}
		if guard(next) && !slices.Equal(first, next) {
			path := combinedContextual
			if len(in.Exposure) == 0 {
				path = combinedCueFallback
			}
			use(next, path)
			return out, nil
		}
	}
	// If the contextual arm regresses, try the narrow repeat-only adjustment.
	if len(in.Exposure) > 0 {
		next, err := updatesSelectExposureSlate(ctx, first, rows, in.Exposure)
		if err != nil {
			return out, err
		}
		if guard(next) {
			if in.Cold && updatesCombinedTopicCount(next, rows) < updatesCombinedTopicCount(first, rows) {
				out.decision.allow(combinedGuardTopic)
			} else {
				use(next, combinedExposure)
			}
		}
	}
	if len(lifted) > 0 && len(in.Exposure) > 0 && slices.Equal(first, out.ids) {
		next, err := selectUpdatesSlate(ctx, lifted, updatesRankShadowDepth)
		if err != nil {
			return out, err
		}
		if updatesCombinedCueImproves(first, next, rows, lifted) &&
			guard(next) {
			use(next, combinedCueFallback)
		}
	}
	if len(lifted) > 0 && slices.Equal(first, out.ids) {
		next, err := updatesCombinedLocalCue(ctx, first, rows, lifted, guard)
		if err != nil {
			return out, err
		}
		use(next, combinedLocalCue)
	}
	if len(lifted) > 0 && slices.Equal(first, out.ids) {
		next, err := updatesCombinedTailCue(ctx, first, rows, lifted, guard)
		if err != nil {
			return out, err
		}
		use(next, combinedTailCue)
	}
	if in.Cold {
		out.topicsBefore = updatesCombinedTopicCount(first, rows)
		next, err := updatesColdStartGuarded(ctx, out.ids, rows, guard)
		if err != nil {
			return out, err
		}
		use(next, combinedColdDiversity)
		out.topicsAfter = updatesCombinedTopicCount(out.ids, rows)
	}
	return out, nil
}
