package main

import (
	"context"
	"database/sql"
	"errors"
)

// An unrevealed public identity has no account identifiers, username, image,
// verification, receipt membership or other profile fields.
type nativePublicMask struct {
	ID     string `json:"id"`
	Alias  string `json:"alias"`
	Avatar string `json:"avatar"`
}

// Query fragments use only static internal SQL expressions. A reveal is for
// the audience of the original message, not for members joining or rejoining
// later. A recipient must still be an accepted friend and unblocked. Ordinary
// history visibility is separate: newer members may see the public alias.
// Retirement ends the grant. A tombstone must not carry a previously
// revealed author profile or a named reaction/receipt derived from that grant.
func nativeMaskIdentityHidden(session, viewer, message string) string {
	owner := session + ".owner_id"
	// Recheck the mask-binding contract at projection time too. An incompatible
	// replica, restored row, or later type migration must not inherit a real name.
	return "(" + session + ".revealed_at IS NULL OR " + session + ".ended_at IS NULL OR " +
		message + ".native_kind IS DISTINCT FROM 'text' OR " + message + ".effect IS DISTINCT FROM 'none' OR " +
		message + ".native_view_once IS DISTINCT FROM false OR " + message + ".native_parent_id IS NOT NULL OR " +
		message + ".native_topic_id IS NOT NULL OR " + message + ".reply_to_id IS NOT NULL OR " +
		message + ".file_name IS NOT NULL OR " + message + ".deleted_at IS NOT NULL OR (" +
		message + ".expires_at IS NOT NULL AND " + message + ".expires_at<=clock_timestamp()) OR (" +
		viewer + "<>" + owner + " AND (" +
		"NOT EXISTS(SELECT 1 FROM native_group_members audience WHERE audience.room_id=" + session + ".room_id" +
		" AND audience.account_id=" + viewer + " AND audience.left_at IS NULL AND audience.joined_at<=" + message + ".created_at)" +
		" OR NOT EXISTS(SELECT 1 FROM connections friend WHERE friend.state='accepted' AND " +
		"friend.revision::text=(to_jsonb(" + session + ")->'reveal_audience'->>(" + viewer + ")::text) AND " +
		"((friend.low_id=" + viewer + " AND friend.high_id=" + owner + ") OR " +
		"(friend.high_id=" + viewer + " AND friend.low_id=" + owner + ")))" +
		" OR EXISTS(SELECT 1 FROM blocks bm WHERE " +
		"(bm.blocker=" + viewer + " AND bm.blocked=" + owner + ") OR " +
		"(bm.blocked=" + viewer + " AND bm.blocker=" + owner + ")))))"
}

func (m *nativePublicMask) senderID() string { return "mask_" + m.ID }

func (m *nativePublicMask) sender() map[string]any {
	return map[string]any{"id": m.senderID(), "name": m.Alias, "displayName": m.Alias, "username": "", "color": "slate", "avatar": nil}
}

// Native timeline payloads and previews are durable cache inputs. A Mask
// binding always projects the public persona there, even when the current
// viewer could separately obtain a live, exact reveal proof.
func nativeMaskCachePresentation(ctx context.Context, tx *sql.Tx, room, messageID string) (*nativePublicMask, error) {
	var mask nativePublicMask
	var exact bool
	err := tx.QueryRowContext(ctx, `
		SELECT s.id,s.alias,s.avatar,s.room_id=m.room_id AND s.owner_id=m.sender_id
		FROM native_mask_messages b JOIN native_mask_sessions s ON s.id=b.session_id
		JOIN messages m ON m.id=b.message_id
		WHERE m.id=$1 AND m.room_id=$2`,
		messageID, room).Scan(&mask.ID, &mask.Alias, &mask.Avatar, &exact)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	if !exact {
		return nil, errors.New("invalid Mask message binding")
	}
	return &mask, nil
}
