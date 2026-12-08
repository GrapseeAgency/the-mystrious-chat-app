package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"time"
)

const updatesPreferenceRevision = `SELECT coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)`

func (s *server) reuseUpdatesFeedSnapshot(w http.ResponseWriter, r *http.Request, owner string) (string, error) {
	select {
	case s.updatesReuseSlots <- struct{}{}:
		defer func() { <-s.updatesReuseSlots }()
	default:
		w.Header().Set("Retry-After", "2")
		return "", fail(http.StatusServiceUnavailable, "Feed is busy. Try again in a moment.")
	}
	ctx, cancel := context.WithTimeout(r.Context(), 250*time.Millisecond)
	defer cancel()
	var id string
	err := s.db.QueryRowContext(ctx, `SELECT id FROM update_feed_pages p
  WHERE viewer_id=$1 AND p.expires_at>now()
   AND p.preference_revision=coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)
  ORDER BY p.expires_at DESC,id LIMIT 1`, owner).Scan(&id)
	if errors.Is(err, sql.ErrNoRows) || errors.Is(err, context.DeadlineExceeded) || updatesSQLTimeout(err) {
		w.Header().Set("Retry-After", "2")
		return "", fail(http.StatusServiceUnavailable, "Feed is busy. Try again in a moment.")
	}
	if err != nil {
		return "", err
	}
	// Serving still uses the normal bearer/session and post-by-post visibility checks.
	w.Header().Set("X-Anuxeve-Feed-Snapshot", "reused")
	return id, nil
}

func (s *server) newUpdatesFeedSnapshot(w http.ResponseWriter, r *http.Request, owner string) (string, error) {
	select {
	case s.updatesRankSlots <- struct{}{}:
		defer func() { <-s.updatesRankSlots }()
	default:
		return s.reuseUpdatesFeedSnapshot(w, r, owner)
	}
	if err := s.throttle(r.Context(), "updates-feed-refresh", owner, 12, time.Minute); err != nil {
		return "", err
	}
	ctx, cancel := context.WithTimeout(r.Context(), 2*time.Second)
	defer cancel()
	// Read the epoch before optional retrieval, then check it inside the consistent
	// ranking snapshot. No account row lock is held by ranking or inference.
	var epoch int64
	if err := s.db.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		return "", err
	}
	semantic := "{}"
	if s.updatesEmbedder != nil {
		started := time.Now()
		semantic = s.updatesSemanticIDs(ctx, owner)
		if s.updatesTelemetry != nil {
			s.updatesTelemetry.semantic.record(time.Since(started))
		}
	}
	read, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return "", err
	}
	defer read.Rollback()
	if err = validSession(ctx, read, r, owner); err != nil {
		return "", err
	}
	var rankedEpoch int64
	if err = read.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&rankedEpoch); err != nil {
		return "", err
	}
	if rankedEpoch != epoch {
		semantic = "{}"
	}
	rankedAt := time.Now()
	candidates, version, err := loadUpdatesCandidatesAvailable(ctx, read, owner, semantic, s.updatesGraphEnabled)
	if err != nil {
		if updatesSQLTimeout(err) || errors.Is(err, context.DeadlineExceeded) || errors.Is(ctx.Err(), context.DeadlineExceeded) {
			_ = read.Rollback()
			return s.reuseUpdatesFeedSnapshot(w, r, owner)
		}
		return "", err
	}
	if t := s.updatesTelemetry; t != nil {
		t.ranking.record(time.Since(rankedAt))
		if version == updatesFallbackVersion {
			t.fallbackRank.Add(1)
		}
	}
	if model := s.updatesRankModelFor(owner); version == updatesRankVersion && model != nil {
		version = model.apply(candidates)
	}
	if version != updatesFallbackVersion && semantic != "{}" && s.updatesEmbedder != nil {
		// A bounded optional refinement must not throw away an otherwise safe slate.
		if _, err = read.ExecContext(ctx, "SAVEPOINT updates_diversity_optional"); err != nil {
			return "", err
		}
		err = attachUpdatesDiversityVectors(ctx, read, owner, s.updatesEmbedder.model, candidates)
		if err != nil {
			if _, err = read.ExecContext(ctx, "ROLLBACK TO SAVEPOINT updates_diversity_optional"); err != nil {
				_ = read.Rollback()
				return s.reuseUpdatesFeedSnapshot(w, r, owner)
			}
			for i := range candidates {
				candidates[i].vector = nil
			}
		}
		if _, err = read.ExecContext(ctx, "RELEASE SAVEPOINT updates_diversity_optional"); err != nil {
			return "", err
		}
	}
	if err = read.Commit(); err != nil {
		return "", err
	}
	payload, err := json.Marshal(selectUpdatesSlate(candidates, 300))
	if err != nil {
		return "", err
	}
	id, err := randomHex(18)
	if err != nil {
		return "", err
	}
	// Serialize only the small persistence window and require the same preferences.
	persistAt := time.Now()
	write, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return "", err
	}
	defer write.Rollback()
	if err = lockAccounts(ctx, write, owner); err != nil {
		return "", err
	}
	if err = validSession(ctx, write, r, owner); err != nil {
		return "", err
	}
	var current int64
	if err = write.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&current); err != nil {
		return "", err
	}
	if current != rankedEpoch {
		return "", fail(http.StatusConflict, "Feed settings changed. Refresh the feed.")
	}
	if _, err = write.ExecContext(ctx, `DELETE FROM update_feed_pages WHERE viewer_id=$1 AND (
  expires_at<=now() OR id IN (SELECT id FROM update_feed_pages WHERE viewer_id=$1 ORDER BY expires_at DESC,id OFFSET 4))`, owner); err != nil {
		return "", err
	}
	if _, err = write.ExecContext(ctx, `INSERT INTO update_feed_pages(viewer_id,id,ids,expires_at,rank_version,preference_revision)
  SELECT $1,$2,ARRAY(SELECT jsonb_array_elements_text($3::jsonb)),now()+interval '20 minutes',$4,$5`,
		owner, id, string(payload), version, rankedEpoch); err != nil {
		return "", err
	}
	if err = write.Commit(); err != nil {
		return "", err
	}
	if t := s.updatesTelemetry; t != nil {
		t.materialize.record(time.Since(persistAt))
		t.newSnapshot.Add(1)
	}
	return id, nil
}

func (s *server) runUpdatesPageJanitor(ctx context.Context) {
	ticker := time.NewTicker(30 * time.Second)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
			turn, cancel := context.WithTimeout(ctx, 2*time.Second)
			_, _ = s.db.ExecContext(turn, `DELETE FROM update_feed_pages WHERE id IN (
    SELECT id FROM update_feed_pages WHERE expires_at<=now() ORDER BY expires_at LIMIT 1000 FOR UPDATE SKIP LOCKED)`)
			cancel()
		}
	}
}
