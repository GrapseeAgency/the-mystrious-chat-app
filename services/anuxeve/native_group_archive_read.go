package main

import (
	"crypto/hmac"
	"database/sql"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"
)

const nativeGroupArchivePageSize = 24
const nativeGroupArchiveCursorLifetime = 10 * time.Minute

type nativeGroupArchiveRow struct {
	ID        string `json:"id"`
	Sender    string `json:"senderId"`
	Body      string `json:"content"`
	CreatedAt string `json:"createdAt"`
	order     int
}

func (s *server) nativeGroupArchiveCursorMAC(room, owner, session, digest string, seal time.Time, order, deadline string) string {
	return s.digest("native-group-archive-cursor-v1", room, owner, session, digest, nativeStamp(seal), order, deadline)
}

func (s *server) parseNativeGroupArchiveCursor(raw, room, owner, session, digest string, seal, now time.Time) (int, int64, error) {
	if raw == "" {
		return 0, now.Add(nativeGroupArchiveCursorLifetime).Unix(), nil
	}
	if len(raw) > 128 {
		return 0, 0, fail(400, "Invalid archive cursor.")
	}
	parts := strings.Split(raw, ".")
	if len(parts) != 3 {
		return 0, 0, fail(400, "Invalid archive cursor.")
	}
	order, orderErr := strconv.Atoi(parts[0])
	deadline, deadlineErr := strconv.ParseInt(parts[1], 10, 64)
	if orderErr != nil || order < 1 || order > 100000 || deadlineErr != nil ||
		deadline > now.Add(nativeGroupArchiveCursorLifetime).Unix() ||
		!hmac.Equal([]byte(parts[2]), []byte(s.nativeGroupArchiveCursorMAC(room, owner, session, digest, seal, parts[0], parts[1]))) {
		return 0, 0, fail(400, "Invalid archive cursor.")
	}
	if deadline <= now.Unix() {
		return 0, 0, fail(410, "Archive cursor expired. Reopen the archive.")
	}
	return order, deadline, nil
}

// Intentionally not registered. Keep this reader separate from normal chat
// until the archive writer, retention/erasure policy, and client UI are ready.
func (s *server) nativeGroupArchivePage(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	room := r.PathValue("room")
	if !historyMigratedGroupID.MatchString(room) {
		return fail(404, "Group archive unavailable.")
	}
	if err := nativeUser(r, owner); err != nil {
		return err
	}
	q := r.URL.Query()
	if len(q["cursor"]) > 1 || q.Has("cursor") && q.Get("cursor") == "" {
		return fail(400, "Invalid archive cursor.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err := validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	session := hashToken(bearer(r))
	var digest string
	var sealed time.Time
	err = tx.QueryRowContext(ctx, `SELECT s.roster_digest,s.sealed_at FROM native_group_archive_scope s
 WHERE s.room_id=$1 AND s.sealed_at IS NOT NULL AND anuxeve_group_archive_admission_visible($1,$2)`,
		room, owner).Scan(&digest, &sealed)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Group archive unavailable.")
	}
	if err != nil {
		return err
	}
	order, deadline, err := s.parseNativeGroupArchiveCursor(q.Get("cursor"), room, owner, session, digest, sealed, time.Now())
	if err != nil {
		return err
	}
	rows, err := tx.QueryContext(ctx, `SELECT a.message_id,a.sender_id,a.body,a.created_at,a.source_order
 FROM native_group_archive_text a WHERE a.room_id=$1 AND a.source_order>$3 AND a.retained_until>statement_timestamp()
 AND anuxeve_group_archive_admission_visible($1,$2)
 AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests d
  WHERE d.owner_id=a.sender_id AND d.processing_started_at IS NOT NULL)
 ORDER BY a.source_order LIMIT $4`, room, owner, order, nativeGroupArchivePageSize+1)
	if err != nil {
		return err
	}
	defer rows.Close()
	items := make([]nativeGroupArchiveRow, 0, nativeGroupArchivePageSize+1)
	for rows.Next() {
		var item nativeGroupArchiveRow
		var created time.Time
		if err := rows.Scan(&item.ID, &item.Sender, &item.Body, &created, &item.order); err != nil {
			return err
		}
		item.CreatedAt = nativeStamp(created)
		items = append(items, item)
	}
	if err := rows.Err(); err != nil {
		return err
	}
	if err := rows.Close(); err != nil {
		return err
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	var next *string
	if len(items) > nativeGroupArchivePageSize {
		items = items[:nativeGroupArchivePageSize]
		p, until := strconv.Itoa(items[len(items)-1].order), strconv.FormatInt(deadline, 10)
		token := p + "." + until + "." + s.nativeGroupArchiveCursorMAC(room, owner, session, digest, sealed, p, until)
		next = &token
	}
	respond(w, 200, map[string]any{"version": 1, "ownerId": owner, "conversationId": room, "items": items, "nextCursor": next})
	return nil
}
