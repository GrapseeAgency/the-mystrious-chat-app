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
	return "(" + session + ".revealed_at IS NULL OR " + message + ".deleted_at IS NOT NULL OR (" +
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

// The owner may reveal the public author of a cached message without disclosing
// the private client operation identity carried by legacy history.
func nativeMaskHistoryBinding(ctx context.Context, tx *sql.Tx, messageID, viewer string) (bool, *nativePublicMask, error) {
	var mask nativePublicMask
	var hidden bool
	err := tx.QueryRowContext(ctx, `
		SELECT s.id,s.alias,s.avatar,`+nativeMaskIdentityHidden("s", "$2", "m")+`
		FROM native_mask_messages b JOIN native_mask_sessions s ON s.id=b.session_id
		JOIN messages m ON m.id=b.message_id
		WHERE b.message_id=$1`, messageID, viewer).Scan(&mask.ID, &mask.Alias, &mask.Avatar, &hidden)
	if errors.Is(err, sql.ErrNoRows) {
		return false, nil, nil
	}
	if err != nil {
		return false, nil, err
	}
	if !hidden {
		return true, nil, nil
	}
	return true, &mask, nil
}
