package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"strconv"
	"time"
)

const updatesDiscussionPriority = `CASE WHEN p.author_id=root.author_id THEN 3 WHEN EXISTS(
    SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=p.author_id) THEN 2
    WHEN p.author_id=$1 THEN 1 ELSE 0 END`

const updatesDiscussionHeader = `jsonb_build_object('id',p.id,'kind',p.kind,'body',left(p.body,360),'hasMore',char_length(p.body)>360,'audience',p.audience,'author',` + updatesAuthorProjection + `)`

// Re-authorize the thread root and each child together. A known root ID is not
// permission to browse its discussion after a block, mute, hide or withdrawal.
func (s *server) updatesNativeDiscussion(w http.ResponseWriter, r *http.Request) error {
	viewer, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	root := r.PathValue("post")
	order := r.URL.Query().Get("order")
	if order == "" {
		order = "latest"
	}
	cursor := r.URL.Query().Get("cursor")
	if !nativeCursorID.MatchString(root) {
		return fail(404, "This discussion is unavailable.")
	}
	if !oneOf(order, "latest", "relevant") || len(cursor) > 160 {
		return fail(400, "Choose a valid reply order and page.")
	}
	read := func(r *http.Request) error {
		ctx := r.Context()
		if e := s.throttle(ctx, "updates-discussion-read", viewer, 60, time.Minute); e != nil {
			return e
		}
		tx, e := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
		if e != nil {
			return e
		}
		defer tx.Rollback()
		if e = validSession(ctx, tx, r, viewer); e != nil {
			return e
		}
		// Only the relevance order depends on this viewer's follow graph. Subsequent
		// pages must not quietly skip/duplicate replies when that graph is revised.
		var version, clockMicros int64
		tier := "0::int"
		if order == "relevant" {
			tier = updatesDiscussionPriority
		}
		// Posts are timestamped by PostgreSQL. Use its transaction clock, not
		// a potentially different app host's wall clock, for both cutoff and TTL.
		if e = tx.QueryRowContext(ctx, "SELECT CASE WHEN $2::boolean THEN coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0) ELSE 0 END, (extract(epoch FROM transaction_timestamp())*1000000)::bigint", viewer, order == "relevant").Scan(&version, &clockMicros); e != nil {
			return e
		}
		scope := []string{"updates-discussion-window-v1", viewer, root, order, strconv.FormatInt(version, 10)}
		point, e := s.updatesWindowPoint("r1", scope, cursor, 3, time.UnixMicro(clockMicros))
		if e != nil {
			return e
		}
		keyset := "p.seq<$4 AND $3::int>=0"
		if order == "relevant" {
			keyset = "(" + tier + ",p.seq)<($3,$4)"
		}
		var raw []byte
		e = tx.QueryRowContext(ctx, `WITH root AS MATERIALIZED (
      SELECT p.id,p.author_id,`+updatesDiscussionHeader+` AS header FROM update_posts p JOIN accounts a ON a.id=p.author_id
      WHERE p.id=$2 AND p.kind IN ('post','quote') AND `+updatesFeedEligible+`
    ), chosen AS MATERIALIZED (
      SELECT p.id,p.seq,`+tier+` AS priority FROM root JOIN update_posts p ON p.parent_id=root.id
      WHERE p.kind='reply' AND p.created_at<=to_timestamp($5::bigint/1000000)+($5::bigint%1000000)*interval '1 microsecond'
       AND `+keyset+` AND `+updatesFeedEligible+` ORDER BY priority DESC,p.seq DESC LIMIT 31
    ), shown AS MATERIALIZED (
      SELECT c.seq,c.priority,`+updatesProjection+` AS item FROM
       (SELECT * FROM chosen ORDER BY priority DESC,seq DESC LIMIT 30)c JOIN update_posts p ON p.id=c.id JOIN accounts a ON a.id=p.author_id
    ) SELECT jsonb_build_object('parent',root.header,'items',coalesce((SELECT jsonb_agg(item ORDER BY priority DESC,seq DESC) FROM shown),'[]'::jsonb),
      'tier',CASE WHEN (SELECT count(*) FROM chosen)>30 THEN (SELECT priority FROM shown ORDER BY priority,seq LIMIT 1) END,
      'seq',CASE WHEN (SELECT count(*) FROM chosen)>30 THEN (SELECT seq FROM shown ORDER BY priority,seq LIMIT 1) END)
       FROM root`, viewer, root, point.rank, point.seq, point.created).Scan(&raw)
		if errors.Is(e, sql.ErrNoRows) {
			return fail(404, "This discussion is unavailable.")
		}
		if e != nil {
			return e
		}
		var page struct {
			Parent json.RawMessage   `json:"parent"`
			Items  []json.RawMessage `json:"items"`
			Tier   *int              `json:"tier"`
			Seq    *int64            `json:"seq"`
		}
		if e = json.Unmarshal(raw, &page); e != nil {
			return e
		}
		var next *string
		if page.Tier != nil || page.Seq != nil {
			if page.Tier == nil || page.Seq == nil || *page.Tier < 0 || *page.Tier > 3 || *page.Seq <= 0 {
				return fail(503, "Replies are unavailable.")
			}
			token := s.updatesWindowToken("r1", scope, updatesReadPoint{point.created, *page.Tier, *page.Seq})
			next = &token
		}
		if e = tx.Commit(); e != nil {
			return e
		}
		respond(w, 200, map[string]any{"viewerId": viewer, "rootId": root, "order": order, "requestedCursor": cursor, "parent": page.Parent, "items": page.Items, "next": next})
		return nil
	}
	if order == "relevant" {
		return s.withUpdatesDiscovery(w, r, viewer, read)
	}
	// Chronological reading uses its existing indexed-page latency budget. It
	// must not consume or wait for the search/relevance concurrency slots.
	ctx, cancel := context.WithTimeout(r.Context(), 850*time.Millisecond)
	defer cancel()
	err = read(r.WithContext(ctx))
	if updatesProjectionTimedOut(r.Context(), ctx, err) {
		return updatesFeedBusy(w)
	}
	return err
}
