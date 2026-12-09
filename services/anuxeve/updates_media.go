package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"errors"
	"image"
	"image/jpeg"
	"image/png"
	"io"
	"mime"
	"net/http"
	"time"
)

func updatesCleanMedia(kind string, raw []byte, signature bool) ([]byte, []byte, error) {
	if !validNativeMedia(kind, raw) {
		return nil, nil, fail(415, "Invalid media.")
	}
	cfg, _, err := image.DecodeConfig(bytes.NewReader(raw))
	if err != nil || cfg.Width < 1 || cfg.Height < 1 || cfg.Width > 6000 || cfg.Height > 6000 || int64(cfg.Width)*int64(cfg.Height) > 16000000 {
		return nil, nil, fail(415, "Unsupported photo dimensions.")
	}
	img, _, err := image.Decode(bytes.NewReader(raw))
	if err != nil {
		return nil, nil, fail(415, "Invalid photo.")
	}
	var encoded bytes.Buffer
	if kind == "image/jpeg" {
		img = updatesOrientPhoto(img, updatesJPEGOrientation(raw))
		err = jpeg.Encode(&encoded, img, &jpeg.Options{Quality: 94})
	} else {
		err = png.Encode(&encoded, img)
	}
	if err != nil {
		return nil, nil, err
	}
	if encoded.Len() > perFileLimit {
		return nil, nil, fail(413, "Processed photo exceeds the attachment limit.")
	}
	var photo []byte
	if signature {
		photo = makeUpdatesPhotoSignature(img)
	}
	return encoded.Bytes(), photo, nil
}
func (s *server) updatesUpload(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	kind, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if err != nil || !oneOf(kind, "image/jpeg", "image/png", "video/mp4") {
		return fail(415, "Use JPEG, PNG, or MP4.")
	}
	client := r.Header.Get("Idempotency-Key")
	if !clientIDRE.MatchString(client) {
		return fail(400, "Supply an upload identity.")
	}
	ctx := r.Context()
	if err = s.throttle(ctx, "updates-media", owner, 20, time.Minute); err != nil {
		return err
	}
	select {
	case s.uploads <- struct{}{}:
		defer func() { <-s.uploads }()
	default:
		return fail(429, "Upload capacity busy.")
	}
	raw, err := io.ReadAll(http.MaxBytesReader(w, r.Body, perFileLimit))
	if err != nil || len(raw) == 0 {
		return fail(413, "Empty upload or attachment limit exceeded.")
	}
	h := sha256.Sum256(raw)
	digest := hex.EncodeToString(h[:])
	// Exact retries should not need a decoder or video slot. A new
	// upload still rechecks under the write transaction before inserting.
	prior, err := s.lookupUpdatesUploadReplay(r, owner, client, kind, digest)
	if err != nil {
		return err
	}
	if prior != "" {
		writeUpdatesUpload(w, r, owner, client, kind, prior, digest, true)
		return nil
	}
	var clean, poster, photo []byte
	var durationMS int
	if kind == "video/mp4" {
		clean, poster, durationMS, err = s.processUpdatesVideoUpload(ctx, raw)
	} else {
		clean, photo, err = updatesCleanMedia(kind, raw, s.updatesPhotoSimilarity)
	}
	if err != nil {
		return err
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	prior, err = updatesUploadReplay(ctx, tx, owner, client, kind, digest)
	if err != nil {
		return err
	}
	if prior != "" {
		if err = tx.Commit(); err != nil {
			return err
		}
		writeUpdatesUpload(w, r, owner, client, kind, prior, digest, true)
		return nil
	}
	if _, err = tx.ExecContext(ctx, `DELETE FROM update_media WHERE id IN (
  SELECT id FROM update_media WHERE owner_id=$1 AND post_id IS NULL AND created_at<=now()-interval '1 day'
  ORDER BY created_at,id LIMIT 32 FOR UPDATE SKIP LOCKED)`, owner); err != nil {
		return err
	}
	var full bool
	if err = tx.QueryRowContext(ctx, `SELECT count(*)>=24 FROM update_media WHERE owner_id=$1 AND post_id IS NULL
  AND created_at>now()-interval '1 day'`, owner).Scan(&full); err != nil {
		return err
	}
	if full {
		return fail(429, "Too many unpublished attachments.")
	}
	now := time.Now().UTC()
	q, err := quotaAt(ctx, tx, owner, now)
	if err != nil {
		return err
	}
	if q.RemainingBytes != nil && int64(len(clean)+len(poster)) > *q.RemainingBytes {
		return fail(429, "Daily upload allowance exhausted.")
	}
	id, err := randomHex(18)
	if err != nil {
		return err
	}
	insert := "INSERT INTO update_media(id,owner_id,client_id,input_digest,mime,data,poster,duration_ms) VALUES($1,$2,$3,$4,$5,$6,$7,nullif($8,0))"
	params := []any{id, owner, client, digest, kind, clean, poster, durationMS}
	if len(photo) != 0 {
		insert = "INSERT INTO update_media(id,owner_id,client_id,input_digest,mime,data,poster,duration_ms,photo_signature_v3) VALUES($1,$2,$3,$4,$5,$6,$7,nullif($8,0),$9)"
		params = append(params, photo)
	}
	if _, err = tx.ExecContext(ctx, insert, params...); err != nil {
		return err
	}
	if _, err = tx.ExecContext(ctx, `INSERT INTO upload_accounting(account_id,day_utc,bytes) VALUES($1,$2::date,$3)
  ON CONFLICT(account_id,day_utc) DO UPDATE SET bytes=upload_accounting.bytes+excluded.bytes`,
		owner, now.Format("2006-01-02"), len(clean)+len(poster)); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	writeUpdatesUpload(w, r, owner, client, kind, id, digest, false)
	return nil
}
func writeUpdatesUpload(w http.ResponseWriter, r *http.Request, owner, client, kind, id, digest string, replayed bool) {
	value := map[string]any{"id": id, "mime": kind, "replayed": replayed}
	if r.URL.Query().Get("receipt") == "1" {
		value["viewerId"] = owner
		value["clientId"] = client
		value["inputSha256"] = digest
	}
	status := http.StatusCreated
	if replayed {
		status = http.StatusOK
	}
	respond(w, status, value)
}

// The video slot protects ffmpeg, not time spent waiting on the database.
func (s *server) processUpdatesVideoUpload(ctx context.Context, raw []byte) ([]byte, []byte, int, error) {
	select {
	case s.updatesVideoSlots <- struct{}{}:
		defer func() { <-s.updatesVideoSlots }()
		return processUpdatesVideo(ctx, raw)
	default:
		return nil, nil, 0, fail(429, "Video processing capacity busy.")
	}
}

func (s *server) lookupUpdatesUploadReplay(r *http.Request, owner, client, kind, digest string) (string, error) {
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return "", err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return "", err
	}
	id, err := updatesUploadReplay(ctx, tx, owner, client, kind, digest)
	if err != nil {
		return "", err
	}
	return id, tx.Commit()
}

func updatesUploadReplay(ctx context.Context, tx *sql.Tx, owner, client, kind, digest string) (string, error) {
	var id, savedKind, savedDigest string
	var active bool
	err := tx.QueryRowContext(ctx, `SELECT id,mime,input_digest,(post_id IS NOT NULL OR created_at>now()-interval '1 day')
 FROM update_media WHERE owner_id=$1 AND client_id=$2`, owner, client).Scan(&id, &savedKind, &savedDigest, &active)
	if errors.Is(err, sql.ErrNoRows) {
		return "", nil
	}
	if err != nil {
		return "", err
	}
	if savedKind != kind || savedDigest != digest {
		return "", fail(409, "Upload identity already used.")
	}
	if !active {
		return "", fail(410, "Upload expired. Use a new upload identity.")
	}
	return id, nil
}

func (s *server) updatesReadMedia(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id := r.PathValue("media")
	if !nativeCursorID.MatchString(id) {
		return fail(404, "Attachment unavailable.")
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
	var data []byte
	var size int64
	var kind string
	preview := r.URL.Query().Get("variant") == "poster"
	const mediaReadable = ` FROM update_media m WHERE m.id=$2 AND (NOT $3 OR m.poster IS NOT NULL) AND ` + updatesMediaReadable
	const mediaKind = `SELECT CASE WHEN $3 THEN 'image/jpeg' ELSE mime END, `
	if r.Method == http.MethodHead {
		err = tx.QueryRowContext(ctx, mediaKind+`CASE WHEN $3 THEN octet_length(poster) ELSE octet_length(data) END`+mediaReadable,
			owner, id, preview).Scan(&kind, &size)
	} else {
		err = tx.QueryRowContext(ctx, mediaKind+`CASE WHEN $3 THEN poster ELSE data END`+mediaReadable,
			owner, id, preview).Scan(&kind, &data)
	}
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Attachment unavailable.")
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.Header().Set("X-Anuxeve-Update-Media", id)
	w.Header().Set("X-Anuxeve-Update-Viewer", owner)
	if preview {
		w.Header().Set("X-Anuxeve-Update-Variant", "poster")
	} else {
		w.Header().Set("X-Anuxeve-Update-Variant", "original")
	}
	w.Header().Set("X-Content-Type-Options", "nosniff")
	w.Header().Set("Content-Security-Policy", "default-src 'none'; sandbox")
	w.Header().Set("Content-Type", kind)
	name := "update." + nativeMediaExt(kind)
	if r.Method == http.MethodHead {
		// HEAD needs length and the normal response headers but no body.
		// Range is defined for GET, not for a metadata request.
		meta := r.Clone(ctx)
		meta.Header.Del("Range")
		http.ServeContent(w, meta, name, time.Time{}, io.NewSectionReader(bytes.NewReader(nil), 0, size))
		return nil
	}
	http.ServeContent(w, r, name, time.Time{}, bytes.NewReader(data))
	return nil
}
