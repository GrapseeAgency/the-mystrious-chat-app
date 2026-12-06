package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"path"
	"regexp"
	"time"
)

// Only previews with an in-app renderer are included. Standard routes,
// including downloads for archived and binary files, are unchanged.
const nativeRetainedDocumentVoice = `octet_length(a.payload) BETWEEN 1 AND 10485760 AND (
 (coalesce(m.native_kind,'file')='file' AND
  ((m.media_type IN ('text/plain','text/csv') AND octet_length(a.payload)<=524288)
   OR (m.media_type='application/pdf' AND octet_length(a.payload) BETWEEN 5 AND 4194304
    AND substring(a.payload FROM 1 FOR 5)=convert_to('%PDF-','UTF8'))))
 OR (m.native_kind='audio' AND m.media_type IN ('audio/mp4','audio/x-m4a','audio/aac','audio/webm','audio/mpeg','audio/ogg','audio/wav','audio/x-wav'))
)`

var nativeAttachmentDigest = regexp.MustCompile(`^[a-f0-9]{64}$`)

func nativeAttachmentSessionExpiry(ctx context.Context, tx *sql.Tx, r *http.Request, owner string) (time.Time, error) {
	var expiry time.Time
	err := tx.QueryRowContext(ctx, `SELECT expires_at FROM sessions
		WHERE token_hash=$1 AND account_id=$2 AND revoked_at IS NULL AND expires_at>now()`,
		hashToken(bearer(r)), owner).Scan(&expiry)
	if errors.Is(err, sql.ErrNoRows) {
		return time.Time{}, fail(http.StatusUnauthorized, "Sign in again.")
	}
	return expiry, err
}

// Downloaded bytes are not a renewed permission to open or play a file. Use
// the stored digest and the live room/thread/expiry predicates, without reading
// the content into the application again.
func (s *server) nativeAttachmentUseProof(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	room, message := r.PathValue("room"), r.PathValue("message")
	root, valid := retainedAttachmentRoot(r)
	if !valid || !nativeCursorID.MatchString(room) || !nativeCursorID.MatchString(message) {
		return fail(http.StatusNotFound, "Attachment unavailable.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	sessionExpiry, err := nativeAttachmentSessionExpiry(ctx, tx, r, owner)
	if err != nil {
		return err
	}
	predicate := nativeLiveOrdinaryAttachment
	args := []any{room, owner, message}
	if root != "" {
		predicate = nativeRetainedReplyAttachment + " AND m.native_parent_id=$4 AND " + nativeRetainedDocumentVoice
		args = append(args, root)
	}
	var media, digest string
	var size int64
	var expiresAt *time.Time
	err = tx.QueryRowContext(ctx, `
		SELECT m.media_type,a.digest,octet_length(a.payload),least(m.expires_at,p.expires_at)
		FROM messages m JOIN rooms r ON r.id=m.room_id JOIN message_media a ON a.message_id=m.id
		LEFT JOIN messages p ON p.id=m.native_parent_id AND p.room_id=r.id
		WHERE r.id=$1 AND m.id=$3
			AND m.media_type IN ('application/pdf','application/zip','application/octet-stream','text/plain','text/csv',
                'audio/mp4','audio/x-m4a','audio/aac','audio/webm','audio/mpeg','audio/ogg','audio/wav','audio/x-wav','image/gif')
			AND (m.media_type<>'image/gif' OR (coalesce(m.native_kind,'image')='image' AND octet_length(a.payload)<=8388608))
			AND `+nativeRoomVisible("$2")+`
			AND (r.id !~ '^s_[0-9a-f]{32}$' OR EXISTS(
				SELECT 1 FROM native_notebooks n WHERE n.room_id=r.id AND n.owner_id=$2
			))
			AND `+predicate, args...).Scan(&media, &digest, &size, &expiresAt)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(http.StatusNotFound, "Attachment unavailable.")
	}
	if err != nil {
		return err
	}
	if size < 1 || size > perFileLimit || !nativeAttachmentDigest.MatchString(digest) {
		return fail(http.StatusNotFound, "Attachment unavailable.")
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	if expiresAt == nil || sessionExpiry.Before(*expiresAt) {
		expiresAt = &sessionExpiry
	}
	if !expiresAt.After(time.Now()) {
		return fail(http.StatusNotFound, "Attachment unavailable.")
	}
	respond(w, http.StatusOK, map[string]any{"attachmentProofVersion": 1, "userId": owner,
		"conversationId": room, "messageId": message, "mediaType": media, "byteLength": size, "sha256": digest,
		"retainedRootId": root, "expiresAt": expiresAt})
	return nil
}

// Renew presentation of a previously authorized ordinary photo. No payload
// leaves PostgreSQL or this endpoint, and the recipient cannot claim it as a
// view-once grant. A different displayed file or thread must be reviewed anew.
func (s *server) nativeRoomPhotoProof(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	viewer, err := s.actor(r)
	if err != nil {
		return err
	}
	room, message := r.PathValue("room"), r.PathValue("message")
	query := r.URL.Query()
	expected := query.Get("asset")
	retainedRoot, valid := retainedAttachmentRoot(r)
	unavailable := fail(http.StatusNotFound, "Photo unavailable.")
	if !valid || !nativeHistoryID(room) || !nativeHistoryID(message) ||
		len(query["asset"]) > 1 || (query.Has("asset") &&
		(!nativeMediaRE.MatchString(expected) || !oneOf(path.Ext(expected), ".jpg", ".png", ".webp"))) {
		return unavailable
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	sessionExpiry, err := nativeAttachmentSessionExpiry(ctx, tx, r, viewer)
	if err != nil {
		return err
	}
	predicate := nativeLiveOrdinaryAttachment
	args := []any{room, viewer, message}
	if retainedRoot != "" {
		predicate = nativeRetainedReplyAttachment + " AND m.native_parent_id=$4"
		args = append(args, retainedRoot)
	}
	var media, digest, upload, root string
	var size int64
	var expiry *time.Time
	err = tx.QueryRowContext(ctx, `
		SELECT m.media_type,a.digest,octet_length(a.payload),
			coalesce((SELECT u.id FROM native_story_uploads u WHERE u.message_id=m.id),''),
			coalesce(m.native_parent_id,''),least(m.expires_at,p.expires_at)
		FROM messages m JOIN rooms r ON r.id=m.room_id JOIN message_media a ON a.message_id=m.id
		LEFT JOIN messages p ON p.id=m.native_parent_id AND p.room_id=r.id
		WHERE r.id=$1 AND m.id=$3 AND coalesce(m.native_kind,'image')='image'
			AND m.media_type IN ('image/jpeg','image/png','image/webp')
			AND octet_length(a.payload) BETWEEN 1 AND 10485760
			AND `+nativeRoomVisible("$2")+`
			AND (r.id !~ '^s_[0-9a-f]{32}$' OR EXISTS(
				SELECT 1 FROM native_notebooks n WHERE n.room_id=r.id AND n.owner_id=$2
			))
			AND `+predicate, args...).Scan(&media, &digest, &size, &upload, &root, &expiry)
	if errors.Is(err, sql.ErrNoRows) {
		return unavailable
	}
	if err != nil {
		return err
	}
	asset := ""
	if upload != "" {
		asset = upload + "." + nativeMediaExt(media)
	}
	if !nativeAttachmentDigest.MatchString(digest) || (expected != "" && asset != expected) {
		return unavailable
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	if expiry == nil || sessionExpiry.Before(*expiry) {
		expiry = &sessionExpiry
	}
	if !expiry.After(time.Now()) {
		return unavailable
	}
	respond(w, http.StatusOK, map[string]any{
		"photoProofVersion": 1, "viewerId": viewer, "roomId": room, "messageId": message,
		"threadRootId": root, "retainedRootId": retainedRoot, "asset": asset, "mediaType": media, "byteLength": size, "sha256": digest, "expiresAt": expiry,
	})
	return nil
}
