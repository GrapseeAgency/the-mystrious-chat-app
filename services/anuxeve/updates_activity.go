package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
)

func updatesActivityReady(ctx context.Context, db *sql.DB) bool {
	var ready bool
	return db.QueryRowContext(ctx, "SELECT to_regclass('update_account_activity') IS NOT NULL").Scan(&ready) == nil && ready
}

// The interaction exists only when its post commits. Store references rather
// than duplicated content, actor names, or user settings.
func enqueueUpdatesActivity(ctx context.Context, tx *sql.Tx, action, subject string) error {
	_, err := tx.ExecContext(ctx, `INSERT INTO update_account_activity(recipient_id,event_post_id,subject_post_id,kind)
 SELECT target.author_id,event.id,target.id,event.kind
 FROM update_posts target JOIN update_posts event ON event.id=$1
 WHERE target.id=$2 AND target.author_id<>event.author_id AND
  ((event.kind='reply' AND event.parent_id=target.id)
   OR (event.kind IN ('quote','repost') AND event.original_id=target.id))
  AND update_visible(target.author_id,target.id) AND update_visible(target.author_id,event.id)
 ON CONFLICT(event_post_id) DO NOTHING`, action, subject)
	return err
}

const updatesActivityVisible = `a.recipient_id=$1 AND a.created_at>now()-interval '30 days'
 AND EXISTS (SELECT 1 FROM update_posts subject WHERE subject.id=a.subject_post_id AND subject.author_id=$1)
 AND update_visible($1,a.subject_post_id) AND update_visible($1,a.event_post_id)`

func (s *server) updatesAccountActivity(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	before, err := updatesBefore(r)
	if err != nil {
		return err
	}
	filter := ""
	switch r.URL.Query().Get("unread") {
	case "", "false":
	case "true":
		filter = " AND a.read_at IS NULL"
	default:
		return fail(400, "Choose whether to show only unread activity.")
	}
	return s.updatesTimedSurface(w, r, owner, `WITH pg AS (
 SELECT a.seq,jsonb_build_object('eventId',a.event_post_id,'subjectId',a.subject_post_id,
  'kind',a.kind,'createdAt',a.created_at,'readAt',a.read_at,
  'actor',jsonb_build_object('id',u.id,'name',u.name,'username',u.username)) AS item
 FROM update_account_activity a JOIN update_posts p ON p.id=a.event_post_id JOIN accounts u ON u.id=p.author_id
 WHERE a.seq<$2 AND `+updatesActivityVisible+filter+` ORDER BY a.seq DESC LIMIT 31
 ), shown AS (SELECT * FROM pg ORDER BY seq DESC LIMIT 30)
 SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM shown),'[]'::jsonb),
  'nextBefore',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT min(seq)::text FROM shown) END)`, before)
}

func (s *server) updatesReadActivity(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	event := r.PathValue("event")
	if !nativeCursorID.MatchString(event) {
		return fail(404, "Updates activity unavailable.")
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
	err = tx.QueryRowContext(ctx, `UPDATE update_account_activity a SET read_at=coalesce(a.read_at,clock_timestamp())
 WHERE a.event_post_id=$2 AND `+updatesActivityVisible+` RETURNING a.event_post_id`, owner, event).Scan(&found)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Updates activity unavailable.")
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}
