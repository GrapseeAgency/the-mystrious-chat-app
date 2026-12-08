package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/json"
	"image"
	"net/http"
	"time"
)

// Both metadata and binary reads use the same owner/expiry/audience check.
// An attachment reference alone never grants access to the stored file.
const updatesMediaReadable = `(
 (m.post_id IS NULL AND m.owner_id=$1 AND m.created_at>now()-interval '1 day')
 OR update_visible($1,m.post_id)
)`

type updatesMediaMetadataItem struct {
	ID           string `json:"id"`
	MIME         string `json:"mime"`
	ByteLength   int64  `json:"byteLength"`
	HasPoster    bool   `json:"hasPoster"`
	DurationMS   *int64 `json:"durationMs,omitempty"`
	Width        int    `json:"width,omitempty"`
	Height       int    `json:"height,omitempty"`
	DimensionsOf string `json:"dimensionsOf,omitempty"`
}

func (s *server) updatesMediaMetadata(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var in struct {
		MediaIDs []string `json:"mediaIds"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if len(in.MediaIDs) < 1 || len(in.MediaIDs) > 24 {
		return fail(400, "Provide one to 24 attachment IDs.")
	}
	seen := make(map[string]bool, len(in.MediaIDs))
	for _, id := range in.MediaIDs {
		if !nativeCursorID.MatchString(id) || seen[id] {
			return fail(400, "Provide distinct valid attachment IDs.")
		}
		seen[id] = true
	}
	requested, err := json.Marshal(in.MediaIDs)
	if err != nil {
		return err
	}
	ctx, cancel := context.WithTimeout(r.Context(), 850*time.Millisecond)
	defer cancel()
	if err = s.throttle(ctx, "updates-media-metadata", owner, 120, time.Minute); err != nil {
		if updatesProjectionTimedOut(r.Context(), ctx, err) {
			return updatesFeedBusy(w)
		}
		return err
	}
	items, err := s.readUpdatesMediaMetadata(ctx, r, owner, string(requested))
	if updatesProjectionTimedOut(r.Context(), ctx, err) {
		return updatesFeedBusy(w)
	}
	if err != nil {
		return err
	}
	respond(w, http.StatusOK, map[string]any{"items": items})
	return nil
}

func (s *server) readUpdatesMediaMetadata(ctx context.Context, r *http.Request, owner, requested string) ([]updatesMediaMetadataItem, error) {
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return nil, err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return nil, err
	}
	const headerLimit = 16 << 10
	rows, err := tx.QueryContext(ctx, `SELECT m.id,m.mime,octet_length(m.data),m.poster IS NOT NULL,m.duration_ms,
 substring(CASE WHEN m.mime='video/mp4' THEN m.poster ELSE m.data END FROM 1 FOR $3::int)
 FROM jsonb_array_elements_text($2::jsonb) WITH ORDINALITY req(id,pos)
 JOIN update_media m ON m.id=req.id WHERE `+updatesMediaReadable+`
 ORDER BY req.pos`, owner, requested, headerLimit)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	items := make([]updatesMediaMetadataItem, 0, 24)
	for rows.Next() {
		var item updatesMediaMetadataItem
		var duration sql.NullInt64
		var header []byte
		if err = rows.Scan(&item.ID, &item.MIME, &item.ByteLength, &item.HasPoster, &duration, &header); err != nil {
			return nil, err
		}
		if duration.Valid {
			item.DurationMS = &duration.Int64
		}
		setUpdatesMediaDimensions(&item, header)
		items = append(items, item)
	}
	if err = rows.Err(); err != nil {
		return nil, err
	}
	if err = tx.Commit(); err != nil {
		return nil, err
	}
	return items, nil
}

func setUpdatesMediaDimensions(item *updatesMediaMetadataItem, header []byte) {
	cfg, format, err := image.DecodeConfig(bytes.NewReader(header))
	if err != nil || cfg.Width < 1 || cfg.Height < 1 || cfg.Width > 6000 || cfg.Height > 6000 {
		return
	}
	switch {
	case item.MIME == "image/jpeg" && format == "jpeg", item.MIME == "image/png" && format == "png":
		item.DimensionsOf = "image"
	case item.MIME == "video/mp4" && item.HasPoster && format == "jpeg":
		item.DimensionsOf = "poster"
	default:
		return
	}
	item.Width, item.Height = cfg.Width, cfg.Height
}
