package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"net/http"
	"sort"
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
 AND EXISTS (SELECT 1 FROM update_posts e JOIN update_posts subject ON subject.id=a.subject_post_id
 WHERE e.id=a.event_post_id AND e.kind=a.kind AND subject.author_id=$1 AND e.author_id<>$1
 AND ((e.kind='reply' AND e.parent_id=subject.id) OR (e.kind IN ('quote','repost') AND e.original_id=subject.id))
 AND NOT EXISTS(SELECT 1 FROM update_mutes m WHERE m.viewer_id=$1 AND
  (m.author_id=e.author_id OR m.author_id IN (SELECT ref.author_id FROM update_posts ref WHERE ref.id IN (e.original_id,subject.original_id))))
 AND NOT EXISTS(SELECT 1 FROM update_signals x WHERE x.viewer_id=$1 AND x.kind='hide'
  AND x.post_id IN (e.id,subject.id,e.original_id,subject.original_id))
 AND update_visible($1,subject.id) AND update_visible($1,e.id))`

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
  'nextBefore',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT min(seq)::text FROM shown) END)
 || CASE WHEN $3::boolean THEN jsonb_build_object('viewerId',$1::text,'unreadOnly',$4::boolean,
 'requestedBefore',nullif($5::text,'')) ELSE '{}'::jsonb END`, before, r.URL.Query().Get("receipt") == "1", filter != "", r.URL.Query().Get("before"))
}

// An event link rechecks the signed recipient, the actual event/subject relationship,
// filters and audience in one fresh snapshot. Opening is read-only.
func (s *server) updatesActivityDetail(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id := r.PathValue("event")
	if !nativeCursorID.MatchString(id) {
		return fail(404, "Updates activity unavailable.")
	}
	return s.updatesTimedSurface(w, r, owner, `WITH chosen AS MATERIALIZED (
 SELECT a.event_post_id,a.subject_post_id FROM update_account_activity a WHERE a.event_post_id=$2 AND `+updatesActivityVisible+`
 ) SELECT jsonb_build_object('viewerId',$1::text,'eventId',c.event_post_id,'subjectId',c.subject_post_id,'event',e.item,'subject',s.item)
 FROM chosen c CROSS JOIN LATERAL (SELECT `+updatesProjection+` AS item FROM update_posts p JOIN accounts a ON a.id=p.author_id
 WHERE p.id=c.event_post_id AND `+updatesReadable+`) e
 CROSS JOIN LATERAL (SELECT `+updatesProjection+` AS item FROM update_posts p JOIN accounts a ON a.id=p.author_id
 WHERE p.id=c.subject_post_id AND `+updatesReadable+`) s`, id)
}

// Use the same live eligibility predicate as the page and acknowledgement.
// Count only to the display cap plus one; never include hidden activity.
func (s *server) updatesActivityUnread(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	return s.updatesTimedSurface(w, r, owner, `SELECT jsonb_build_object(
 'count',least(total,99),'hasMore',total>99) FROM (
 SELECT count(*) AS total FROM (
  SELECT 1 FROM update_account_activity a WHERE a.read_at IS NULL AND `+updatesActivityVisible+`
  ORDER BY a.seq DESC LIMIT 100
 ) capped
 ) unread`)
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
	read, err := s.acknowledgeUpdatesActivity(r, owner, []string{event})
	if err != nil {
		return err
	}
	if len(read) != 1 {
		return fail(404, "Updates activity unavailable.")
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}

func (s *server) updatesReadActivityBatch(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var in struct {
		Events []string `json:"eventIds"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if len(in.Events) == 0 || len(in.Events) > 30 {
		return fail(400, "Provide one to 30 activity IDs.")
	}
	seen := make(map[string]struct{}, len(in.Events))
	for _, id := range in.Events {
		if _, duplicate := seen[id]; duplicate || !nativeCursorID.MatchString(id) {
			return fail(400, "Provide distinct valid activity IDs.")
		}
		seen[id] = struct{}{}
	}
	read, err := s.acknowledgeUpdatesActivity(r, owner, in.Events)
	if err != nil {
		return err
	}
	if r.URL.Query().Get("receipt") == "1" {
		sort.Strings(in.Events)
		respond(w, http.StatusOK, map[string]any{"viewerId": owner, "requestedEventIds": in.Events, "readEventIds": read})
		return nil
	}
	respond(w, http.StatusOK, map[string]any{"readEventIds": read})
	return nil
}

// An older client can acknowledge the exact events it saw without marking
// activity that arrived later or activity it can no longer read.
func (s *server) acknowledgeUpdatesActivity(r *http.Request, owner string, events []string) ([]string, error) {
	requested, err := json.Marshal(events)
	if err != nil {
		return nil, err
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return nil, err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return nil, err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return nil, err
	}
	var raw []byte
	err = tx.QueryRowContext(ctx, `WITH marked AS (
 UPDATE update_account_activity a SET read_at=coalesce(a.read_at,clock_timestamp())
 WHERE a.event_post_id IN (SELECT jsonb_array_elements_text($2::jsonb))
   AND `+updatesActivityVisible+` RETURNING a.event_post_id
 )
 SELECT coalesce(jsonb_agg(event_post_id ORDER BY event_post_id COLLATE "C"),'[]'::jsonb) FROM marked`,
		owner, string(requested)).Scan(&raw)
	if err != nil {
		return nil, err
	}
	var read []string
	if err = json.Unmarshal(raw, &read); err != nil {
		return nil, err
	}
	if err = tx.Commit(); err != nil {
		return nil, err
	}
	return read, nil
}
