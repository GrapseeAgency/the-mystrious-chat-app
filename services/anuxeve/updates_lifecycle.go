package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"unicode/utf8"
)

func (s *server) pruneUpdates(ctx context.Context) {
	for _, q := range []string{
		`DELETE FROM update_feed_pages WHERE id IN (SELECT id FROM update_feed_pages WHERE expires_at<now()
   ORDER BY expires_at LIMIT 1000 FOR UPDATE SKIP LOCKED)`,
		`DELETE FROM update_media WHERE id IN (SELECT id FROM update_media WHERE post_id IS NULL AND created_at<now()-interval '1 day'
   ORDER BY created_at LIMIT 1000 FOR UPDATE SKIP LOCKED)`,
	} {
		if _, err := s.db.ExecContext(ctx, q); err != nil {
			return
		}
	}
}

func (s *server) updatesDraft(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if r.Method == "GET" {
		return s.updatesResponse(w, r, owner, `SELECT coalesce(
  (SELECT jsonb_build_object('revision',revision,'draft',payload) FROM update_drafts WHERE owner_id=$1),
  '{"revision":0,"draft":null}'::jsonb)`)
	}
	var in struct {
		ExpectedRevision *int64 `json:"expectedRevision"`
		Draft            *struct {
			Body     string              `json:"body"`
			Audience string              `json:"audience"`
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
		if utf8.RuneCountInString(d.Body) > 5000 || !oneOf(d.Audience, "", "public", "connections") || len(d.Media) > 8 || len(d.Topics) > 5 {
			return fail(400, "Invalid draft.")
		}
		for _, m := range d.Media {
			if !nativeCursorID.MatchString(m.ID) || utf8.RuneCountInString(m.Description) > 1000 {
				return fail(400, "Invalid draft attachment.")
			}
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
	respond(w, 200, map[string]any{"revision": revision + 1, "draft": in.Draft})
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
	w.WriteHeader(204)
	return nil
}
