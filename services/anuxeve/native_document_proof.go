package main

import (
	"database/sql"
	"errors"
	"net/http"
	"regexp"
)

var nativeDocumentDigest = regexp.MustCompile(`^[a-f0-9]{64}$`)

// A downloaded document is not a new authorization to hand it off. Use the
// existing media digest and repeat the current room/thread/expiry predicates
// immediately before handing the local copy to a viewer, without reading its bytes.
func (s *server) nativeDocumentHandoffProof(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	room, message := r.PathValue("room"), r.PathValue("message")
	if !nativeCursorID.MatchString(room) || !nativeCursorID.MatchString(message) {
		return fail(http.StatusNotFound, "Document unavailable.")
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
	var media, digest string
	var size int64
	err = tx.QueryRowContext(ctx, `
		SELECT m.media_type,a.digest,octet_length(a.payload)
		FROM messages m JOIN rooms r ON r.id=m.room_id JOIN message_media a ON a.message_id=m.id
		WHERE r.id=$1 AND m.id=$3
			AND m.media_type IN ('application/pdf','application/zip','application/octet-stream','text/plain','text/csv')
			AND `+nativeRoomVisible("$2")+`
			AND (r.id !~ '^s_[0-9a-f]{32}$' OR EXISTS(
				SELECT 1 FROM native_notebooks n WHERE n.room_id=r.id AND n.owner_id=$2
			))
			AND `+nativeLiveOrdinaryAttachment, room, owner, message).Scan(&media, &digest, &size)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(http.StatusNotFound, "Document unavailable.")
	}
	if err != nil {
		return err
	}
	if size < 1 || size > perFileLimit || !nativeDocumentDigest.MatchString(digest) {
		return fail(http.StatusNotFound, "Document unavailable.")
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, map[string]any{"attachmentProofVersion": 1, "userId": owner,
		"conversationId": room, "messageId": message, "mediaType": media, "byteLength": size, "sha256": digest})
	return nil
}
