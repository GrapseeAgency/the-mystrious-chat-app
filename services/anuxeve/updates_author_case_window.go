package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"net/http"
	"time"
)

// These are private, content-free author views. They do not inspect or expose
// another person's report, a staff identity, or the author's earlier statement.
func (s *server) updatesAuthorCaseWindow(w http.ResponseWriter, r *http.Request, viewer string) (result error) {
	scopeName, cursor := r.URL.Query().Get("scope"), r.URL.Query().Get("cursor")
	if !oneOf(scopeName, "active", "submitted") || len(cursor) > 160 || r.URL.Query().Has("before") {
		return fail(400, "Choose a case list and valid page.")
	}
	ctx, cancel := context.WithTimeout(r.Context(), 850*time.Millisecond)
	defer cancel()
	defer func() {
		if updatesProjectionTimedOut(r.Context(), ctx, result) {
			result = updatesFeedBusy(w)
		}
	}()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, viewer); err != nil {
		return err
	}
	var micros int64
	if err = tx.QueryRowContext(ctx, "SELECT (extract(epoch FROM transaction_timestamp())*1000000)::bigint").Scan(&micros); err != nil {
		return err
	}
	scope := []string{"updates-author-cases-v1", viewer, scopeName}
	point, err := s.updatesWindowPoint("ac1", scope, cursor, 0, time.UnixMicro(micros))
	if err != nil {
		return err
	}
	const cutoff = `to_timestamp($3::bigint/1000000)+($3::bigint%1000000)*interval '1 microsecond'`
	chosen := `SELECT p.seq AS pos,p.id AS post_id,h.id AS hold_id FROM update_posts p
          JOIN update_review_audit h ON h.id=` + updatesActiveHold + `
          WHERE p.author_id=$1 AND p.deleted_at IS NULL AND p.held_at IS NOT NULL AND p.seq<$2
           AND h.reviewed_at<=` + cutoff + ` ORDER BY p.seq DESC LIMIT 31`
	if scopeName == "submitted" {
		chosen = `SELECT ap.hold_id AS pos,p.id AS post_id,ap.hold_id FROM update_posts p
          JOIN update_moderation_appeals ap ON ap.post_id=p.id
          WHERE p.author_id=$1 AND p.deleted_at IS NULL AND ap.hold_id<$2 AND ap.submitted_at<=` + cutoff + `
          ORDER BY ap.hold_id DESC LIMIT 31`
	}
	var wire []byte
	err = tx.QueryRowContext(ctx, `WITH chosen AS MATERIALIZED (`+chosen+`),
      shown AS MATERIALIZED (SELECT c.pos,`+updatesAppealProjection+` AS item FROM
       (SELECT * FROM chosen ORDER BY pos DESC LIMIT 30)c JOIN update_posts p ON p.id=c.post_id AND p.author_id=$1
       JOIN update_review_audit h ON h.id=c.hold_id AND h.post_id=p.id AND h.decision='hold'
       LEFT JOIN update_moderation_appeals a ON a.hold_id=h.id AND a.post_id=p.id)
       SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY pos DESC) FROM shown),'[]'::jsonb),
        'last',CASE WHEN (SELECT count(*) FROM chosen)>30 THEN (SELECT min(pos) FROM shown) END)`, viewer, point.seq, point.created).Scan(&wire)
	if err != nil {
		return err
	}
	var page struct {
		Items []json.RawMessage `json:"items"`
		Last  *int64            `json:"last"`
	}
	if err = json.Unmarshal(wire, &page); err != nil {
		return err
	}
	var next *string
	if page.Last != nil {
		if *page.Last < 1 || *page.Last >= point.seq || len(page.Items) != 30 {
			return fail(503, "Case page unavailable.")
		}
		n := s.updatesWindowToken("ac1", scope, updatesReadPoint{point.created, 0, *page.Last})
		next = &n
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"viewerId": viewer, "scope": scopeName, "requestedCursor": cursor, "items": page.Items, "next": next})
	return nil
}
