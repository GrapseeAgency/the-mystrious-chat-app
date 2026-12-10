package main

import (
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"time"
)

type updatesTrendReviewRequest struct {
	Request  string `json:"requestId"`
	Language string `json:"language"`
	Topic    string `json:"topic"`
	Cursor   string `json:"cursor"`
	Open     string `json:"openId"`
}

// Recheck the live qualifying public authors of the selected topic, not just its
// catalog name. The source membership and detail both use the very same bounded,
// visibility-filtered pool as the directory, not a text search for a label.
const updatesTrendPosts = updatesRisingTopicScope + `, wanted AS MATERIALIZED (
 SELECT slug,label FROM picked WHERE slug=$3
), page AS MATERIALIZED (
 SELECT d.id,d.seq FROM wanted t JOIN update_post_topics pt ON pt.topic=t.slug JOIN recent_docs d ON d.id=pt.post_id
 WHERE d.created_at>now()-interval '6 hours' AND d.created_at<=$4 AND d.seq<$5 AND ($6::text='' OR d.id=$6)
 ORDER BY d.seq DESC LIMIT 31
), shown AS (
 SELECT q.seq,` + updatesProjection + ` AS item FROM (SELECT * FROM page ORDER BY seq DESC LIMIT 30) q
 JOIN update_posts p ON p.id=q.id JOIN accounts a ON a.id=p.author_id
) SELECT jsonb_build_object('topics',jsonb_build_array(jsonb_build_object('topic',w.slug,'label',w.label)),
 'items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM shown),'[]'::jsonb),
 'last',CASE WHEN (SELECT count(*) FROM page)>30 THEN (SELECT min(seq) FROM shown) END) FROM wanted w`

func (s *server) updatesReviewRisingTopics(w http.ResponseWriter, r *http.Request) error {
	viewer, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var q updatesTrendReviewRequest
	if err = decode(w, r, &q); err != nil {
		return err
	}
	if r.URL.RawQuery != "" || !updatesPublicationUUID.MatchString(q.Request) ||
		(q.Language != "" && !updatesLanguageRE.MatchString(q.Language)) ||
		(q.Topic != "" && !updatesTopicRE.MatchString(q.Topic)) || len(q.Cursor) > 160 ||
		(q.Topic == "" && (q.Cursor != "" || q.Open != "")) || (q.Open != "" && (q.Cursor != "" || !nativeCursorID.MatchString(q.Open))) {
		return fail(400, "Choose a valid public topic or language.")
	}
	return s.withUpdatesDiscovery(w, r, viewer, func(r *http.Request) error {
		ctx := r.Context()
		// Shared with the legacy route, never keyed on a topic or language.
		if e := s.throttle(ctx, "updates-trends", viewer, 12, time.Minute); e != nil {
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
		var now time.Time
		if e = tx.QueryRowContext(ctx, "SELECT transaction_timestamp()").Scan(&now); e != nil {
			return e
		}
		binding := []string{"updates-rising-topic-v1", viewer, q.Request, q.Language, q.Topic}
		point, e := s.updatesWindowPoint("rt1", binding, q.Cursor, 0, now)
		if e != nil {
			return e
		}
		var raw []byte
		if q.Topic == "" {
			e = tx.QueryRowContext(ctx, updatesRisingTopicScope+` SELECT jsonb_build_object('topics',(`+updatesRisingTopicList+`),'items','[]'::jsonb,'last',null)`, viewer, q.Language).Scan(&raw)
		} else {
			e = tx.QueryRowContext(ctx, updatesTrendPosts, viewer, q.Language, q.Topic, time.UnixMicro(point.created).UTC(), point.seq, q.Open).Scan(&raw)
		}
		if errors.Is(e, sql.ErrNoRows) {
			return fail(404, "This topic or update is no longer available here.")
		} else if e != nil {
			return e
		}
		var p struct {
			Topics json.RawMessage   `json:"topics"`
			Items  []json.RawMessage `json:"items"`
			Last   *int64            `json:"last"`
		}
		if e = json.Unmarshal(raw, &p); e != nil {
			return e
		}
		if q.Open != "" && len(p.Items) != 1 {
			return fail(404, "This topic or update is no longer available here.")
		}
		var next *string
		if p.Last != nil {
			if q.Topic == "" || q.Open != "" || *p.Last < 1 || *p.Last >= point.seq || len(p.Items) != 30 {
				return fail(503, "Topic results are unavailable.")
			}
			value := s.updatesWindowToken("rt1", binding, updatesReadPoint{point.created, 0, *p.Last})
			next = &value
		}
		if e = tx.Commit(); e != nil {
			return e
		}
		respond(w, 200, map[string]any{"viewerId": viewer, "requestId": q.Request, "language": q.Language, "topic": q.Topic, "requestedCursor": q.Cursor,
			"openId": q.Open, "topics": p.Topics, "items": p.Items, "next": next})
		return nil
	})
}
