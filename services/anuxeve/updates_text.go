package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"strings"
	"time"
	"unicode/utf8"
)

func updatesTextReady(ctx context.Context, db *sql.DB) bool {
	var ready bool
	return db.QueryRowContext(ctx, `SELECT count(*)=2 FROM pg_attribute
 WHERE attrelid=to_regclass('update_posts') AND attname IN ('edit_revision','edited_at') AND NOT attisdropped`).Scan(&ready) == nil && ready
}

func (s *server) updatesPostText(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	post := r.PathValue("post")
	if !nativeCursorID.MatchString(post) {
		return fail(404, "Update unavailable.")
	}
	if r.Method == http.MethodGet {
		return s.updatesTimedSurface(w, r, owner, `SELECT jsonb_build_object(
 'postId',p.id,'body',p.body,'revision',p.edit_revision,'editedAt',p.edited_at,
 'owned',p.author_id=$1) FROM update_posts p WHERE p.id=$2 AND `+updatesReadable, post)
	}
	var in struct {
		ExpectedRevision *int64  `json:"expectedRevision"`
		Body             *string `json:"body"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.ExpectedRevision == nil || *in.ExpectedRevision < 0 || in.Body == nil {
		return fail(400, "Supply the current revision and new text.")
	}
	body := strings.TrimSpace(*in.Body)
	if utf8.RuneCountInString(body) > 5000 || strings.ContainsRune(body, 0) {
		return fail(400, "Invalid update text.")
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
	var current string
	var revision int64
	var editedAt *time.Time
	var held, media, reported bool
	var kind string
	err = tx.QueryRowContext(ctx, `SELECT p.body,p.edit_revision,p.edited_at,p.kind,p.held_at IS NOT NULL,
 EXISTS(SELECT 1 FROM update_media m WHERE m.post_id=p.id)
 FROM update_posts p WHERE p.id=$1 AND p.author_id=$2 AND p.deleted_at IS NULL FOR UPDATE OF p`, post, owner).
		Scan(&current, &revision, &editedAt, &kind, &held, &media)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Update unavailable.")
	}
	if err != nil {
		return err
	}
	// A report can commit while waiting for the post lock. Recheck after it.
	if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_reports
 WHERE post_id=$1 AND reviewed_at IS NULL)`, post).Scan(&reported); err != nil {
		return err
	}
	var visible bool
	if err = tx.QueryRowContext(ctx, "SELECT update_visible($1,$2)", owner, post).Scan(&visible); err != nil {
		return err
	}
	if held || reported || kind == "repost" {
		return fail(409, "This update cannot be edited.")
	}
	if !visible {
		return fail(404, "Update unavailable.")
	}
	if *in.ExpectedRevision != revision {
		return fail(409, "Update text changed. Refresh before editing.")
	}
	if body == "" && !media {
		return fail(400, "An update needs text or an attachment.")
	}
	if body != current {
		err = tx.QueryRowContext(ctx, `UPDATE update_posts SET body=$2,edit_revision=edit_revision+1,edited_at=clock_timestamp()
 WHERE id=$1 RETURNING edit_revision,edited_at`, post, body).Scan(&revision, &editedAt)
		if err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"postId": post, "body": body, "revision": revision, "editedAt": editedAt, "owned": true})
	return nil
}
