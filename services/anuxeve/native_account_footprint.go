package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"time"
)

// Account footprint summarizes current social data, not lifetime telemetry.
// Do not reuse it as a public profile projection: even counts expose activity
// in private rooms. Read the account, settings, membership and activity in
// one snapshot without touching the session's public presence.
func (s *server) nativeAccountFootprint(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if r.PathValue("peer") != owner {
		return fail(http.StatusNotFound, "Account activity unavailable.")
	}
	ctx, cancel := context.WithTimeout(r.Context(), 5*time.Second)
	defer cancel()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}

	var joined time.Time
	var lastSeen *time.Time
	var days, rooms, groups, sent, photos, voice, reactions int64
	err = tx.QueryRowContext(ctx, `
WITH visible_rooms AS MATERIALIZED (
	SELECT r.id, r.group_name IS NOT NULL AS is_group, g.joined_at
	FROM rooms r
	LEFT JOIN native_group_members g ON g.room_id=r.id AND g.account_id=$1 AND g.left_at IS NULL
	WHERE `+nativeRoomVisible("$1")+`
	  AND r.id !~ '^s_[0-9a-f]{32}$'
), room_counts AS (
	SELECT count(*) AS rooms, count(*) FILTER (WHERE is_group) AS groups
	FROM visible_rooms
), sent_counts AS (
	SELECT count(*) AS sent,
		count(*) FILTER (WHERE m.media_type LIKE 'image/%' AND mm.message_id IS NOT NULL AND (m.native_kind IS NULL OR m.native_kind='image')) AS photos,
		count(*) FILTER (WHERE m.media_type LIKE 'audio/%' AND mm.message_id IS NOT NULL AND m.native_kind='audio') AS voice
	FROM visible_rooms v JOIN messages m ON m.room_id=v.id AND m.sender_id=$1
	LEFT JOIN message_media mm ON mm.message_id=m.id
	WHERE `+nativeFootprintMessageVisible+`
), reaction_counts AS (
	SELECT count(*) AS reactions
	FROM visible_rooms v JOIN messages m ON m.room_id=v.id
	JOIN native_message_reactions n ON n.message_id=m.id AND n.account_id=$1
	WHERE `+nativeFootprintMessageVisible+`
)
SELECT a.created_at,
	CASE WHEN a.presence<>'invisible' AND s.extras->'lastSeenVisible' IS DISTINCT FROM 'false'::jsonb THEN a.last_active_at END,
	greatest(0, floor(extract(epoch FROM (now()-a.created_at))/86400))::bigint,
	room_counts.rooms, room_counts.groups, sent_counts.sent, sent_counts.photos, sent_counts.voice, reaction_counts.reactions
FROM accounts a LEFT JOIN native_settings s ON s.account_id=a.id
CROSS JOIN room_counts CROSS JOIN sent_counts CROSS JOIN reaction_counts
WHERE a.id=$1`, owner).Scan(&joined, &lastSeen, &days, &rooms, &groups, &sent, &photos, &voice, &reactions)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(http.StatusNotFound, "Account activity unavailable.")
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, map[string]any{
		"footprintScope": map[string]any{"version": 1, "viewerId": owner, "subjectId": owner},
		"stats": map[string]any{
			"messages": sent, "reactions": reactions, "photos": photos, "voiceNotes": voice,
			"chats": rooms, "groups": groups, "days": days, "joinedAt": joined, "lastSeenAt": lastSeen,
		},
	})
	return nil
}

// Never count ephemeral content, masked rows or history from a previous
// group tenure; the same projection applies to sent messages and reactions.
const nativeFootprintMessageVisible = `m.deleted_at IS NULL AND NOT m.native_view_once
	AND (m.expires_at IS NULL OR m.expires_at>now())
	AND (v.joined_at IS NULL OR m.created_at>=v.joined_at)
	AND NOT EXISTS (SELECT 1 FROM native_mask_messages b WHERE b.message_id=m.id)`
