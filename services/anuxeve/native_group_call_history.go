package main

import (
	"context"
	"database/sql"
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"time"
)

const nativeGroupCallHistoryPageSize = 25
const nativeGroupCallHistoryWindow = "interval '90 days'"

var nativeGroupCallHistoryID = regexp.MustCompile(`^gcall_[a-f0-9]{32}$`)

type nativeGroupCallHistoryEntry struct {
	ID       string `json:"id"`
	RoomID   string `json:"roomId"`
	Name     string `json:"name"`
	Kind     string `json:"kind"`
	JoinedAt time.Time `json:"joinedAt"`
}

func (s *server) nativeGroupCallHistory(w http.ResponseWriter, r *http.Request) error {
	w.Header().Set("Cache-Control", "private, no-store")
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if r.URL.Query().Get("userId") != owner {
		return fail(403, "Call history owner mismatch.")
	}
	var edgeTime any
	edgeID := ""
	if edge := r.URL.Query().Get("before"); edge != "" {
		micros, id, ok := strings.Cut(edge, ".")
		n, parseErr := strconv.ParseInt(micros, 10, 64)
		if !ok || parseErr != nil || n <= 0 || n > time.Now().Add(time.Minute).UnixMicro() ||
			!nativeGroupCallHistoryID.MatchString(id) {
			return fail(400, "Invalid group call history cursor.")
		}
		edgeTime, edgeID = time.UnixMicro(n).UTC(), id
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var ready bool
	if err = tx.QueryRowContext(ctx, "SELECT to_regclass('native_group_call_history') IS NOT NULL").Scan(&ready); err != nil {
		return err
	}
	if !ready {
		return fail(503, "Group call history is not available yet.")
	}
	rows, err := tx.QueryContext(ctx, `SELECT h.call_id,h.room_id,r.group_name,h.kind,h.joined_at
 FROM native_group_call_history h JOIN rooms r ON r.id=h.room_id
 WHERE h.account_id=$1 AND r.group_name IS NOT NULL AND `+nativeRoomVisible("$1")+`
 AND h.joined_at>=now()-`+nativeGroupCallHistoryWindow+`
 AND ($2::timestamptz IS NULL OR (h.joined_at,h.call_id)<($2::timestamptz,$3::text))
 ORDER BY h.joined_at DESC,h.call_id DESC LIMIT $4`, owner, edgeTime, edgeID, nativeGroupCallHistoryPageSize+1)
	if err != nil {
		return err
	}
	defer rows.Close()
	items := make([]nativeGroupCallHistoryEntry, 0, nativeGroupCallHistoryPageSize+1)
	for rows.Next() {
		var item nativeGroupCallHistoryEntry
		if err = rows.Scan(&item.ID, &item.RoomID, &item.Name, &item.Kind, &item.JoinedAt); err != nil {
			return err
		}
		items = append(items, item)
	}
	if err = rows.Err(); err != nil {
		return err
	}
	rows.Close()
	var next *string
	if len(items) > nativeGroupCallHistoryPageSize {
		items = items[:nativeGroupCallHistoryPageSize]
		last := items[len(items)-1]
		cursor := strconv.FormatInt(last.JoinedAt.UnixMicro(), 10) + "." + last.ID
		next = &cursor
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"ownerId": owner, "version": 1, "items": items, "nextCursor": next})
	return nil
}

func (s *server) pruneNativeGroupCallHistory(ctx context.Context) error {
	var available bool
	if err := s.db.QueryRowContext(ctx, "SELECT to_regclass('native_group_call_history') IS NOT NULL").Scan(&available); err != nil || !available {
		return err
	}
	// Cap each sweep, including when recovering from extended downtime.
	_, err := s.db.ExecContext(ctx, `WITH gone AS (
 SELECT account_id,call_id FROM native_group_call_history WHERE joined_at<now()-`+nativeGroupCallHistoryWindow+`
 ORDER BY joined_at,account_id,call_id LIMIT 1000
 ) DELETE FROM native_group_call_history h USING gone g
 WHERE h.account_id=g.account_id AND h.call_id=g.call_id`)
	return err
}
