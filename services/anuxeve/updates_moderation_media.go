package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"os"
	"strconv"
	"strings"
	"unicode/utf8"
)

// Destination must be in the reviewer's private directory. Never send attachment
// bytes to stdout or share their location with a product user.
func exportUpdatesCaseMedia(ctx context.Context, db *sql.DB, args []string, out io.Writer) error {
	if len(args) != 8 || !oneOf(args[1], "report", "appeal") ||
		!nativeCursorID.MatchString(args[2]) || !nativeCursorID.MatchString(args[4]) ||
		!oneOf(args[5], "original", "poster") || strings.TrimSpace(args[6]) == "" {
		return errors.New("provide export-media report|appeal POST CASE_VERSION MEDIA original|poster OUTPUT REASON")
	}
	version, err := strconv.ParseInt(args[3], 10, 64)
	reason := strings.TrimSpace(args[7])
	if err != nil || version < 1 || reason == "" || utf8.RuneCountInString(reason) > 500 || strings.ContainsRune(reason, 0) {
		return errors.New("provide an exact case version and bounded access reason")
	}

	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		return errors.New("could not open case media review")
	}
	defer tx.Rollback()
	if _, err = tx.ExecContext(ctx, "SET LOCAL synchronous_commit TO on"); err != nil {
		return errors.New("could not configure durable case media review")
	}
	var mime string
	var payload []byte
	var receipt int64
	err = tx.QueryRowContext(ctx, `SELECT receipt_id
 FROM public.anuxeve_updates_review_media($1,$2,$3,$4,$5,$6,NULL)`,
		args[2], args[4], args[1], version, args[5], reason).Scan(&receipt)
	if err != nil {
		return errors.New("case media unavailable or review access not configured")
	}
	if err = tx.Commit(); err != nil {
		return errors.New("could not record access to case media")
	}
	err = db.QueryRowContext(ctx, `SELECT mime,payload
 FROM public.anuxeve_updates_review_media($1,$2,$3,$4,$5,NULL,$6)`,
		args[2], args[4], args[1], version, args[5], receipt).Scan(&mime, &payload)
	if err != nil || len(payload) == 0 || len(payload) > 12582912 ||
		!oneOf(mime, "image/png", "image/jpeg", "video/mp4") {
		return errors.New("case media unavailable")
	}

	dst, err := os.OpenFile(args[6], os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
	if err != nil {
		return errors.New("could not create private case media output")
	}
	n, writeErr := dst.Write(payload)
	closeErr := dst.Close()
	if writeErr != nil || closeErr != nil || n != len(payload) {
		_ = os.Remove(args[6])
		return errors.New("could not write complete case media output")
	}
	return json.NewEncoder(out).Encode(map[string]any{"exported": true, "mime": mime})
}

func listUpdatesCaseMedia(ctx context.Context, db *sql.DB, args []string, out io.Writer) error {
	if len(args) != 4 || !oneOf(args[1], "report", "appeal") || !nativeCursorID.MatchString(args[2]) {
		return errors.New("provide list-media report|appeal POST CASE_VERSION")
	}
	version, err := strconv.ParseInt(args[3], 10, 64)
	if err != nil || version < 1 {
		return errors.New("provide an exact case version")
	}
	rows, err := db.QueryContext(ctx, `SELECT attachment_id,mime
 FROM public.anuxeve_updates_review_media($1,NULL,$2,$3,NULL,NULL,NULL)`, args[2], args[1], version)
	if err != nil {
		return errors.New("case media unavailable or review access not configured")
	}
	defer rows.Close()
	type attachment struct {
		ID   string `json:"id"`
		MIME string `json:"mime"`
	}
	items := make([]attachment, 0, 8)
	for rows.Next() {
		var item attachment
		if err = rows.Scan(&item.ID, &item.MIME); err != nil {
			return errors.New("could not read case media list")
		}
		items = append(items, item)
	}
	if rows.Err() != nil {
		return errors.New("could not finish reading case media list")
	}
	return json.NewEncoder(out).Encode(map[string]any{"items": items})
}
