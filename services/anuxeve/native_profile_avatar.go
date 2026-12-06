package main

import (
	"database/sql"
	"errors"
	"net/http"
	"strconv"
	"strings"
)

// Read only the current personal avatar in the originally reviewed slot.
// Optional subject binding serves profile/contact screens that know the
// account. A compact row may have only the opaque, server-issued asset.
func (s *server) nativeProfileAvatar(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	viewer, err := s.actor(r)
	if err != nil {
		return err
	}
	file := r.PathValue("file")
	subject := r.URL.Query().Get("subject")
	if !nativeMediaRE.MatchString(file) || (subject != "" && !nativeCursorID.MatchString(subject)) {
		return fail(http.StatusNotFound, "Profile avatar unavailable.")
	}
	id, extension, _ := strings.Cut(file, ".")
	kind := map[string]string{"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}[extension]
	if kind == "" {
		return fail(http.StatusNotFound, "Profile avatar unavailable.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, viewer); err != nil {
		return err
	}
	var actual string
	var bytes []byte
	err = tx.QueryRowContext(ctx, `
SELECT a.id, p.payload
FROM profile_media p JOIN accounts a ON a.id=p.owner_id
WHERE p.id=$2 AND a.avatar_path=$3 AND p.media_type=$4 AND ($5='' OR a.id=$5)
  AND octet_length(p.payload) BETWEEN 1 AND 10485760
  AND NOT EXISTS (SELECT 1 FROM blocks b WHERE
     (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id))`,
		viewer, id, "/api/uploads/"+file, kind, subject).Scan(&actual, &bytes)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(http.StatusNotFound, "Profile avatar unavailable.")
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.Header().Set("Content-Type", kind)
	w.Header().Set("Content-Length", strconv.Itoa(len(bytes)))
	w.Header().Set("X-Content-Type-Options", "nosniff")
	w.Header().Set("Content-Security-Policy", "default-src 'none'; sandbox")
	w.Header().Set("X-Anuxeve-Avatar-Viewer", viewer)
	w.Header().Set("X-Anuxeve-Avatar-Subject", actual)
	w.Header().Set("X-Anuxeve-Avatar-File", file)
	_, _ = w.Write(bytes)
	return nil
}
