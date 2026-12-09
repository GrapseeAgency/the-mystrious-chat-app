package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"sync"
	"time"
)

const updatesPreferenceRevision = `SELECT coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)`

// Rank ownership is local to a server instance. The map cannot grow beyond
// the global slot count; failed admissions never create an entry.
type updatesRankOwners struct {
	mu     sync.Mutex
	active map[string]struct{}
}

func (g *updatesRankOwners) try(slots chan struct{}, owner string) bool {
	g.mu.Lock()
	defer g.mu.Unlock()
	if _, exists := g.active[owner]; exists {
		return false
	}
	select {
	case slots <- struct{}{}:
		if g.active == nil {
			g.active = make(map[string]struct{}, cap(slots))
		}
		g.active[owner] = struct{}{}
		return true
	default:
		return false
	}
}

func (g *updatesRankOwners) release(slots chan struct{}, owner string) {
	g.mu.Lock()
	defer g.mu.Unlock()
	delete(g.active, owner)
	<-slots
}

func updatesFeedBusy(w http.ResponseWriter) error {
	w.Header().Set("Retry-After", "2")
	return fail(http.StatusServiceUnavailable, "Feed is busy. Try again in a moment.")
}

// A successful outcome transfers the reuse slot to the caller, which holds
// it through page projection rather than merely through the cheap ID lookup.
func (s *server) reuseUpdatesFeedSnapshot(w http.ResponseWriter, r *http.Request, owner string) (string, func(), error) {
	select {
	case s.updatesReuseSlots <- struct{}{}:
	default:
		return "", nil, updatesFeedBusy(w)
	}
	release := func() { <-s.updatesReuseSlots }
	ctx, cancel := context.WithTimeout(r.Context(), 250*time.Millisecond)
	defer cancel()
	var id string
	err := s.db.QueryRowContext(ctx, `SELECT id FROM update_feed_pages p
  WHERE viewer_id=$1 AND p.expires_at>now()
   AND p.preference_revision=coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)
   AND ($2::text IS NULL OR rank_version NOT LIKE 'learned-%' OR rank_version=$2)
  ORDER BY p.expires_at DESC,id LIMIT 1`, owner, s.updatesPermittedVersion(owner)).Scan(&id)
	if err != nil {
		release()
		if errors.Is(err, sql.ErrNoRows) || errors.Is(err, context.DeadlineExceeded) || updatesSQLTimeout(err) {
			return "", nil, updatesFeedBusy(w)
		}
		return "", nil, err
	}
	w.Header().Set("X-Anuxeve-Feed-Snapshot", "reused")
	return id, release, nil
}

func (s *server) newUpdatesFeedSnapshot(w http.ResponseWriter, r *http.Request, owner string) (string, func(), error) {
	if !s.updatesRankOwners.try(s.updatesRankSlots, owner) {
		return s.reuseUpdatesFeedSnapshot(w, r, owner)
	}
	// Release both the slot and any open transaction before trying the cheaper lane.
	id, err := func() (string, error) {
		defer s.updatesRankOwners.release(s.updatesRankSlots, owner)
		ctx, cancel := context.WithTimeout(r.Context(), 2*time.Second)
		defer cancel()
		id, err := s.rankAndStoreUpdatesSnapshot(ctx, r, owner)
		if err != nil && r.Context().Err() == nil && errors.Is(ctx.Err(), context.DeadlineExceeded) {
			// database/sql may report ErrTxDone after context-driven rollback.
			// Explicit policy or client errors still take precedence.
			var api apiError
			if !errors.As(err, &api) {
				return "", context.DeadlineExceeded
			}
		}
		return id, err
	}()
	if err != nil && r.Context().Err() == nil && (errors.Is(err, context.DeadlineExceeded) || updatesSQLTimeout(err)) {
		return s.reuseUpdatesFeedSnapshot(w, r, owner)
	}
	return id, nil, err
}

func (s *server) rankAndStoreUpdatesSnapshot(ctx context.Context, r *http.Request, owner string) (string, error) {
	if err := s.throttle(ctx, "updates-feed-refresh", owner, 12, time.Minute); err != nil {
		return "", err
	}
	// Read the epoch before optional retrieval, then check it inside the consistent
	// ranking snapshot. No account row lock is held by ranking or inference.
	var epoch int64
	if err := s.db.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		return "", err
	}
	semantic, semanticModel := "{}", ""
	if s.updatesEmbedder != nil {
		started := time.Now()
		semanticModel = s.updatesEmbedder.model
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
	candidates, version, err := loadUpdatesCandidatesAvailable(ctx, read, owner, semantic, semanticModel, s.updatesGraphEnabled, s.updatesPhotoSimilarity)
	if err != nil {
		return "", err
	}
	if t := s.updatesTelemetry; t != nil {
		t.ranking.record(time.Since(rankedAt))
		if version == updatesFallbackVersion {
			t.fallbackRank.Add(1)
		}
	}
	if model := s.updatesRankModelFor(owner); version != updatesFallbackVersion && model != nil {
		version = model.apply(candidates, version)
	}
	if version != updatesFallbackVersion && semantic != "{}" && semanticModel != "" {
		// A bounded optional refinement must not throw away an otherwise safe slate.
		if _, err = read.ExecContext(ctx, "SAVEPOINT updates_diversity_optional"); err != nil {
			return "", err
		}
		previous, err := limitUpdatesStatement(ctx, read, 120)
		if err != nil {
			return "", err
		}
		err = attachUpdatesDiversityVectors(ctx, read, owner, semanticModel, candidates)
		if err != nil {
			if _, err = read.ExecContext(ctx, "ROLLBACK TO SAVEPOINT updates_diversity_optional"); err != nil {
				return "", err
			}
			for i := range candidates {
				candidates[i].vector = nil
			}
		} else if err = restoreUpdatesStatement(ctx, read, previous); err != nil {
			return "", err
		}
		if _, err = read.ExecContext(ctx, "RELEASE SAVEPOINT updates_diversity_optional"); err != nil {
			return "", err
		}
	}
	if err = read.Commit(); err != nil {
		return "", err
	}
	slate, err := selectUpdatesSlate(ctx, candidates, 300)
	if err != nil {
		return "", err
	}
	payload, err := json.Marshal(slate)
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
	if s.updatesRankPermit != nil && s.updatesRankModel != nil &&
		version == s.updatesRankModel.payloadID && !s.updatesRankPermit.allowed() {
		return "", fail(http.StatusConflict, "Feed ranking changed. Refresh the feed.")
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
		t.funnel.record(candidates, slate, version == updatesFallbackVersion)
	}
	s.tryUpdatesRankShadow(id, version, candidates, slate)
	s.tryUpdatesCueShadow(r, owner, rankedEpoch, id, version, candidates, slate)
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
