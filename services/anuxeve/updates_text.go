package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"strings"
	"time"
)

func updatesTextReady(ctx context.Context, db *sql.DB) bool {
	var ready bool
	return db.QueryRowContext(ctx, `SELECT count(*)=2 FROM pg_attribute
 WHERE attrelid=to_regclass('update_posts') AND attname IN ('edit_revision','edited_at') AND NOT attisdropped`).Scan(&ready) == nil && ready
}

type updatesAttachmentDescriptionPatch struct {
	ID          string  `json:"id"`
	Description *string `json:"description"`
}

// A single statement reads the owner's caption, description order and their shared revision.
// It never traverses another author's original, even for a quote.
const updatesOwnerEditor = `SELECT jsonb_build_object('viewerId',$1::text,'postId',p.id,'body',p.body,
 'revision',p.edit_revision,'media',coalesce((SELECT jsonb_agg(jsonb_build_object('id',m.id,'description',m.description)
 ORDER BY m.ordinal,m.id) FROM update_media m WHERE m.post_id=p.id AND m.owner_id=$1),'[]'::jsonb))
 FROM update_posts p WHERE p.id=$2 AND p.author_id=$1 AND p.kind<>'repost' AND ` + updatesReadable

func (s *server) updatesPostText(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	post := r.PathValue("post")
	if !nativeCursorID.MatchString(post) {
		return fail(404, "Update unavailable.")
	}
	editor := r.URL.Query().Get("editor") == "1"
	if r.Method == http.MethodGet {
		if editor {
			return s.updatesTimedSurface(w, r, owner, updatesOwnerEditor, post)
		}
		return s.updatesTimedSurface(w, r, owner, `SELECT jsonb_build_object(
 'postId',p.id,'body',p.body,'revision',p.edit_revision,'editedAt',p.edited_at,
 'owned',p.author_id=$1) FROM update_posts p WHERE p.id=$2 AND `+updatesReadable, post)
	}
	var in struct {
		ExpectedRevision  *int64                              `json:"expectedRevision"`
		Body              *string                             `json:"body"`
		MediaDescriptions []updatesAttachmentDescriptionPatch `json:"mediaDescriptions"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.ExpectedRevision == nil || *in.ExpectedRevision < 0 ||
		in.Body == nil && len(in.MediaDescriptions) == 0 {
		return fail(400, "Supply the current revision and text or attachment descriptions.")
	}
	if len(in.MediaDescriptions) > 8 {
		return fail(400, "Provide at most eight attachment descriptions.")
	}
	var body string
	if in.Body != nil {
		body = strings.TrimSpace(*in.Body)
		if !updatesTextWithin(body, 5000) {
			return fail(400, "Invalid update text.")
		}
	}
	byID := make(map[string]string, len(in.MediaDescriptions))
	for _, patch := range in.MediaDescriptions {
		_, duplicate := byID[patch.ID]
		if duplicate || !nativeCursorID.MatchString(patch.ID) || patch.Description == nil ||
			!updatesTextWithin(*patch.Description, 1000) {
			return fail(400, "Invalid attachment description.")
		}
		byID[patch.ID] = *patch.Description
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
	if in.Body == nil {
		body = current
	}
	if body == "" && !media {
		return fail(400, "An update needs text or an attachment.")
	}
	descriptionsChanged, err := updateUpdatesAttachmentDescriptions(ctx, tx, owner, post, byID)
	if err != nil {
		return err
	}
	if body != current || descriptionsChanged {
		err = tx.QueryRowContext(ctx, `UPDATE update_posts SET body=$2,edit_revision=edit_revision+1,edited_at=clock_timestamp()
 WHERE id=$1 RETURNING edit_revision,edited_at`, post, body).Scan(&revision, &editedAt)
		if err != nil {
			return err
		}
	}
	var proof json.RawMessage
	if editor {
		if err = tx.QueryRowContext(ctx, updatesOwnerEditor, owner, post).Scan(&proof); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	if editor {
		respond(w, 200, proof)
		return nil
	}
	respond(w, 200, map[string]any{"postId": post, "body": body, "revision": revision, "editedAt": editedAt, "owned": true})
	return nil
}

func updateUpdatesAttachmentDescriptions(ctx context.Context, tx *sql.Tx, owner, post string, byID map[string]string) (bool, error) {
	if len(byID) == 0 {
		return false, nil
	}
	raw, err := json.Marshal(byID)
	if err != nil {
		return false, err
	}
	var matches, changed int
	err = tx.QueryRowContext(ctx, `WITH patch AS MATERIALIZED (
 SELECT key AS id,value AS description FROM jsonb_each_text($2::jsonb)
 ), matching AS MATERIALIZED (
 SELECT m.id,p.description FROM patch p JOIN update_media m ON m.id=p.id WHERE m.post_id=$1 AND m.owner_id=$3
 ), updated AS (
 UPDATE update_media m SET description=p.description FROM matching p
 WHERE m.id=p.id AND m.post_id=$1 AND m.owner_id=$3 AND m.description IS DISTINCT FROM p.description
  AND (SELECT count(*) FROM matching)=(SELECT count(*) FROM patch) RETURNING 1
 ) SELECT (SELECT count(*) FROM matching),(SELECT count(*) FROM updated)`, post, string(raw), owner).Scan(&matches, &changed)
	if err != nil {
		return false, err
	}
	if matches != len(byID) {
		return false, fail(409, "An attachment is unavailable on this update.")
	}
	return changed > 0, nil
}
