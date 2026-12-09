package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"time"
)

// Give Updates its own maintenance clock so slow social cleanup cannot
// exhaust the shared account, chat, or call maintenance deadline.
func (s *server) runUpdatesRetention(ctx context.Context) {
	ticker := time.NewTicker(time.Hour)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
			s.pruneUpdates(ctx)
		}
	}
}

func (s *server) pruneUpdates(ctx context.Context) {
	tasks := []struct {
		name  string
		query string
	}{
		{"discovery", `DELETE FROM update_discovery_docs WHERE post_id IN(
   SELECT d.post_id FROM update_discovery_docs d WHERE d.published_at<=now()-interval '90 days'
    ORDER BY d.published_at LIMIT 1000 FOR UPDATE SKIP LOCKED)`},
		{"document-jobs", `DELETE FROM update_document_jobs WHERE post_id IN(
   SELECT j.post_id FROM update_document_jobs j JOIN update_posts p ON p.id=j.post_id
    WHERE p.created_at<=now()-interval '90 days' ORDER BY p.seq LIMIT 1000 FOR UPDATE OF j SKIP LOCKED)`},
		{"embedding-jobs", `DELETE FROM update_embedding_jobs WHERE post_id IN(
   SELECT j.post_id FROM update_embedding_jobs j JOIN update_discovery_docs d ON d.post_id=j.post_id
   WHERE d.published_at<=now()-interval '30 days' ORDER BY d.published_at LIMIT 1000 FOR UPDATE OF j SKIP LOCKED)`},
		{"impressions", `DELETE FROM update_feed_impressions WHERE (viewer_id,snapshot_id,position) IN(SELECT viewer_id,snapshot_id,position FROM update_feed_impressions
    WHERE shown_at<now()-interval '30 days' ORDER BY shown_at LIMIT 2500 FOR UPDATE SKIP LOCKED)`},
		{"unpublished-media", `DELETE FROM update_media WHERE id IN (SELECT id FROM update_media WHERE post_id IS NULL AND created_at<now()-interval '1 day'
   ORDER BY created_at LIMIT 1000 FOR UPDATE SKIP LOCKED)`},
	}
	for _, task := range tasks {
		s.runUpdatesRetentionStep(ctx, task.name, func(work context.Context) error {
			_, err := s.db.ExecContext(work, task.query)
			return err
		})
	}
	s.runUpdatesRetentionStep(ctx, "withdrawn-photo-signatures", s.pruneUpdatesPhotoSignatures)
	s.runUpdatesRetentionStep(ctx, "private-activity", s.pruneUpdatesActivity)
}

func (s *server) runUpdatesRetentionStep(ctx context.Context, name string, prune func(context.Context) error) {
	if ctx.Err() != nil {
		return
	}
	work, cancel := context.WithTimeout(ctx, time.Second)
	defer cancel()
	if err := prune(work); err != nil && ctx.Err() == nil {
		// Only static task names; DB errors could include private detail.
		log.Printf("Updates retention step %s did not finish", name)
	}
}

func (s *server) updatesDraft(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if r.Method == "GET" {
		return s.updatesResponse(w, r, owner, `SELECT jsonb_build_object('viewerId',$1::text) || coalesce((
  SELECT jsonb_build_object('revision',d.revision,'draft',d.payload,
   'unavailableMediaIds',coalesce((
    SELECT jsonb_agg(missing.id ORDER BY missing.first_pos) FROM (
     SELECT item.value->>'id' AS id,min(item.pos) AS first_pos
     FROM jsonb_array_elements(CASE WHEN jsonb_typeof(d.payload->'media')='array'
      THEN d.payload->'media' ELSE '[]'::jsonb END) WITH ORDINALITY item(value,pos)
     WHERE item.value->>'id' IS NOT NULL
      AND NOT EXISTS(SELECT 1 FROM update_media m WHERE m.id=item.value->>'id'
       AND m.owner_id=$1 AND m.post_id IS NULL AND m.created_at>now()-interval '1 day')
     GROUP BY item.value->>'id'
    ) missing
   ),'[]'::jsonb))
  FROM update_drafts d WHERE d.owner_id=$1
 ),'{"revision":0,"draft":null,"unavailableMediaIds":[]}'::jsonb)`)
	}
	var in struct {
		ExpectedRevision *int64 `json:"expectedRevision"`
		Draft            *struct {
			Body     string              `json:"body"`
			Audience string              `json:"audience"`
			Language string              `json:"language,omitempty"`
			Media    []updatesMediaInput `json:"media"`
			Topics   []string            `json:"topics"`
		} `json:"draft"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.ExpectedRevision == nil || *in.ExpectedRevision < 0 {
		return fail(400, "Draft revision required.")
	}
	if d := in.Draft; d != nil {
		if d.Language != "" && !updatesLanguageRE.MatchString(d.Language) {
			return fail(400, "Use a valid language tag.")
		}
		if !updatesTextWithin(d.Body, 5000) || !oneOf(d.Audience, "", "public", "connections") || len(d.Media) > 8 || len(d.Topics) > 5 ||
			!validUpdatesAttachmentList(d.Media) || !validUpdatesTopicList(d.Topics) {
			return fail(400, "Invalid draft.")
		}
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var revision int64
	err = tx.QueryRowContext(ctx, "SELECT revision FROM update_drafts WHERE owner_id=$1", owner).Scan(&revision)
	if err != nil && !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	if revision != *in.ExpectedRevision {
		return fail(409, "Draft changed on another device. Refresh before editing.")
	}
	var payload any
	if in.Draft != nil {
		for _, topic := range in.Draft.Topics {
			if err = updatesTopicCheck(ctx, tx, topic); err != nil {
				return err
			}
		}
		for _, m := range in.Draft.Media {
			var owned bool
			if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_media WHERE id=$1 AND owner_id=$2
     AND post_id IS NULL AND created_at>now()-interval '1 day')`, m.ID, owner).Scan(&owned); err != nil {
				return err
			}
			if !owned {
				return fail(409, "A draft attachment expired or is unavailable.")
			}
		}
		raw, err := json.Marshal(in.Draft)
		if err != nil {
			return err
		}
		payload = string(raw)
	}
	_, err = tx.ExecContext(ctx, `INSERT INTO update_drafts(owner_id,revision,payload) VALUES($1,$2,$3::jsonb)
  ON CONFLICT(owner_id) DO UPDATE SET revision=excluded.revision,payload=excluded.payload,changed_at=now()`, owner, revision+1, payload)
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"viewerId": owner, "revision": revision + 1, "draft": in.Draft, "unavailableMediaIds": []string{}})
	return nil
}

func (s *server) updatesRestrict(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id := r.PathValue("post")
	if !nativeCursorID.MatchString(id) {
		return fail(404, "Update unavailable.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var found string
	err = tx.QueryRowContext(ctx, `UPDATE update_posts SET audience='connections' WHERE id=$1 AND author_id=$2
  AND deleted_at IS NULL RETURNING id`, id, owner).Scan(&found)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Update unavailable.")
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	updatesOwnerActionResponse(w, r, owner, found, "restrict")
	return nil
}

// The receipt is opt-in and issued only after a successful ownership-checked commit.
func updatesOwnerActionResponse(w http.ResponseWriter, r *http.Request, owner, post, action string) {
	if r.URL.Query().Get("receipt") == "1" {
		respond(w, http.StatusOK, map[string]any{"viewerId": owner, "postId": post, "action": action})
		return
	}
	w.WriteHeader(http.StatusNoContent)
}

// Called only from the existing authorized, session-fenced erasure primitive.
// A pre-Updates schema has nothing to erase. Preserve other authors' rows:
// readers see an unavailable original, and never an erased parent payload.
func eraseAccountUpdatesBatch(ctx context.Context, tx *sql.Tx, owner string) (int64, bool, error) {
	var exists bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('update_posts') IS NOT NULL").Scan(&exists); err != nil || !exists {
		return 0, false, err
	}
	const needsScrub = `(p.deleted_at IS NULL OR p.body<>'' OR p.language IS NOT NULL
  OR EXISTS(SELECT 1 FROM update_post_topics t WHERE t.post_id=p.id))`
	var n int64
	err := tx.QueryRowContext(ctx, `WITH scrubbed AS (
  UPDATE update_posts SET body='',language=NULL,deleted_at=coalesce(deleted_at,clock_timestamp())
  WHERE id IN (SELECT p.id FROM update_posts p WHERE p.author_id=$1 AND `+needsScrub+`
    ORDER BY p.seq LIMIT 64 FOR UPDATE) RETURNING id
 ), removed_topics AS (
  DELETE FROM update_post_topics t USING scrubbed s WHERE t.post_id=s.id
 ) SELECT count(*) FROM scrubbed`, owner).Scan(&n)
	if err != nil {
		return 0, false, err
	}
	var remain bool
	if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_posts p WHERE p.author_id=$1 AND `+needsScrub+`)`, owner).Scan(&remain); err != nil {
		return 0, false, err
	}
	for _, q := range []string{
		"DELETE FROM update_drafts WHERE owner_id=$1",
		"DELETE FROM update_feed_pages WHERE viewer_id=$1",
		"DELETE FROM update_feed_impressions WHERE viewer_id=$1 OR post_id IN(SELECT id FROM update_posts WHERE author_id=$1)",
		"DELETE FROM update_discovery_docs WHERE author_id=$1",
		"DELETE FROM update_interests WHERE viewer_id=$1",
		"DELETE FROM update_feed_preferences WHERE viewer_id=$1",
		"DELETE FROM update_follows WHERE viewer_id=$1 OR author_id=$1",
		"DELETE FROM update_mutes WHERE viewer_id=$1 OR author_id=$1",
		"DELETE FROM update_signals WHERE viewer_id=$1",
		"DELETE FROM update_reports WHERE reporter_id=$1",
	} {
		if _, err = tx.ExecContext(ctx, q, owner); err != nil {
			return 0, false, err
		}
	}
	mediaRemaining, err := eraseUpdatesMediaBatch(ctx, tx, owner)
	if err != nil {
		return 0, false, err
	}
	activityRemaining, err := eraseUpdatesActivityBatch(ctx, tx, owner)
	if err != nil {
		return 0, false, err
	}
	appealsRemaining, err := eraseUpdatesAppealsBatch(ctx, tx, owner)
	if err != nil {
		return 0, false, err
	}
	receiptsRemaining, err := eraseUpdatesPublicationDecisions(ctx, tx, owner)
	if err != nil { return 0, false, err }
	return n, remain || mediaRemaining || activityRemaining || appealsRemaining || receiptsRemaining, nil
}

// Sweep by immutable attachment owner, not by the rows that changed this
// turn. Older retained tombstones can already have empty bodies while their
// original media (and derived poster) is still on disk.
func eraseUpdatesMediaBatch(ctx context.Context, tx *sql.Tx, owner string) (bool, error) {
	if _, err := tx.ExecContext(ctx, `WITH picked AS (
 SELECT id FROM update_media WHERE owner_id=$1 ORDER BY client_id
 LIMIT 64 FOR UPDATE SKIP LOCKED
 ) DELETE FROM update_media m USING picked p WHERE m.id=p.id`, owner); err != nil {
		return false, err
	}
	var remain bool
	// An attachment skipped due to another transaction still counts as
	// outstanding. The erasure caller must keep new writes fenced.
	err := tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_media WHERE owner_id=$1)`, owner).Scan(&remain)
	return remain, err
}

// Post-deletion triggers clean up new tombstones. This separate bounded sweep
// also removes authored statements left on older tombstones, regardless of
// whether appeals are enabled. Staff decisions and other authors' records are
// not removed by this sweep.
func eraseUpdatesAppealsBatch(ctx context.Context, tx *sql.Tx, owner string) (bool, error) {
	var exists bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('update_moderation_appeals') IS NOT NULL").Scan(&exists); err != nil || !exists {
		return false, err
	}
	if _, err := tx.ExecContext(ctx, `WITH picked AS (
 SELECT a.hold_id FROM update_posts p JOIN update_moderation_appeals a ON a.post_id=p.id
 WHERE p.author_id=$1 ORDER BY p.seq,a.hold_id LIMIT 64 FOR UPDATE OF a SKIP LOCKED
 ) DELETE FROM update_moderation_appeals a USING picked p WHERE a.hold_id=p.hold_id`, owner); err != nil {
		return false, err
	}
	var more bool
	err := tx.QueryRowContext(ctx, `SELECT EXISTS(
 SELECT 1 FROM update_posts p JOIN update_moderation_appeals a ON a.post_id=p.id WHERE p.author_id=$1
 )`, owner).Scan(&more)
	return more, err
}

// An account's retained activity must be removed even when the activity
// feature is disabled. Soft-deleted post rows can remain as tombstones.
func eraseUpdatesActivityBatch(ctx context.Context, tx *sql.Tx, owner string) (bool, error) {
	var exists bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('update_account_activity') IS NOT NULL").Scan(&exists); err != nil || !exists {
		return false, err
	}
	for _, q := range []string{
		`WITH picked AS (
 SELECT a.event_post_id FROM update_account_activity a WHERE a.recipient_id=$1
 ORDER BY a.seq LIMIT 128 FOR UPDATE OF a SKIP LOCKED
 ) DELETE FROM update_account_activity a USING picked p WHERE a.event_post_id=p.event_post_id`,
		`WITH picked AS (
 SELECT a.event_post_id FROM update_posts p JOIN update_account_activity a ON a.event_post_id=p.id
 WHERE p.author_id=$1 ORDER BY p.created_at DESC,p.id LIMIT 128 FOR UPDATE OF a SKIP LOCKED
 ) DELETE FROM update_account_activity a USING picked p WHERE a.event_post_id=p.event_post_id`,
	} {
		if _, err := tx.ExecContext(ctx, q, owner); err != nil {
			return false, err
		}
	}
	// Skipping locked rows avoids cross-account deadlocks but is not
	// evidence of completion. Confirm both sides before ending this phase.
	var more bool
	err := tx.QueryRowContext(ctx, `SELECT
 EXISTS(SELECT 1 FROM update_account_activity WHERE recipient_id=$1) OR
 EXISTS(SELECT 1 FROM update_posts p JOIN update_account_activity a ON a.event_post_id=p.id WHERE p.author_id=$1)`, owner).Scan(&more)
	return more, err
}

func (s *server) pruneUpdatesActivity(ctx context.Context) error {
	if !s.updatesActivitySchema {
		return nil
	}
	work, cancel := context.WithTimeout(ctx, 500*time.Millisecond)
	defer cancel()
	_, err := s.db.ExecContext(work, `WITH expired AS (
 SELECT event_post_id FROM update_account_activity WHERE created_at<=now()-interval '30 days'
 ORDER BY created_at,event_post_id LIMIT 512 FOR UPDATE SKIP LOCKED
 ) DELETE FROM update_account_activity a USING expired e WHERE a.event_post_id=e.event_post_id`)
	return err
}
