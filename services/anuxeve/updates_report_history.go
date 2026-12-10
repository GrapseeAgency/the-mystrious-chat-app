package main

import (
	"context"
	"database/sql"
	"net/http"
	"time"
)

type updatesReportReviewRequest struct {
	Cursor string `json:"cursor"`
	After  string `json:"afterPostId"`
}

type updatesPrivateReceipt struct {
	Post      string     `json:"postId"`
	State     string     `json:"status"`
	Submitted time.Time  `json:"submittedAt"`
	Reviewed  *time.Time `json:"reviewedAt"`
}

// Read only the caller's retained receipts. The continuation is bound to the
// last displayed receipt and its timestamp; it never reveals the global report
// sequence or requires a fresh grant to the reported content.
func (s *server) updatesReportHistory(w http.ResponseWriter, r *http.Request) (result error) {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var req updatesReportReviewRequest
	if err = decode(w, r, &req); err != nil {
		return err
	}
	if r.URL.RawQuery != "" || (req.Cursor == "") != (req.After == "") || len(req.Cursor) > 160 ||
		(req.After != "" && !nativeCursorID.MatchString(req.After)) {
		return fail(400, "Invalid report page.")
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
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var now time.Time
	var indexed bool
	if err = tx.QueryRowContext(ctx, `SELECT transaction_timestamp(),EXISTS(SELECT 1 FROM pg_index WHERE indrelid='update_reports'::regclass AND indexrelid=to_regclass('update_reports_owner_history') AND indisready AND indisvalid)`).Scan(&now, &indexed); err != nil {
		return err
	}
	if !indexed {
		return updatesFeedBusy(w)
	}
	binding := func(last string) []string { return []string{"updates-reporter-history-v1", owner, last} }
	pt, err := s.updatesWindowPoint("rr1", binding(req.After), req.Cursor, 0, now)
	if err != nil {
		return err
	}
	query := `SELECT post_id,submitted_at,reviewed_at FROM update_reports WHERE reporter_id=$1 AND submitted_at<=$2`
	args := []any{owner, time.UnixMicro(pt.created).UTC()}
	if req.After != "" {
		query += ` AND (submitted_at,post_id COLLATE "C") < ($3::timestamptz,$4::text COLLATE "C")`
		args = append(args, time.UnixMicro(pt.seq).UTC(), req.After)
	}
	rows, err := tx.QueryContext(ctx, query+` ORDER BY submitted_at DESC,post_id COLLATE "C" DESC LIMIT 31`, args...)
	if err != nil {
		return err
	}
	defer rows.Close()
	items := make([]updatesPrivateReceipt, 0, 30)
	var next *string
	for rows.Next() {
		if len(items) == 30 {
			last := items[len(items)-1]
			token := s.updatesWindowToken("rr1", binding(last.Post), updatesReadPoint{created: pt.created, rank: 0, seq: last.Submitted.UnixMicro()})
			next = &token
			break
		}
		var item updatesPrivateReceipt
		if err = rows.Scan(&item.Post, &item.Submitted, &item.Reviewed); err != nil {
			return err
		}
		item.Submitted = item.Submitted.UTC()
		item.State = "received"
		if item.Reviewed != nil {
			utc := item.Reviewed.UTC()
			item.Reviewed = &utc
			item.State = "reviewed"
		}
		items = append(items, item)
	}
	if err = rows.Err(); err != nil {
		return err
	}
	if err = rows.Close(); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"viewerId": owner, "requestedCursor": req.Cursor, "requestedAfter": req.After, "items": items, "next": next})
	return nil
}
