package main

import (
	"database/sql"
	"errors"
	"net/http"
)

// A report targets the exact visible masked message, never a guessed account.
// Keep this queue separate from named report history: querying every friend's
// history must not identify a hidden author by a new report or timestamp.
func (s *server) nativeMaskReport(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	viewer, err := s.actor(r)
	if err != nil {
		return err
	}
	ctx, room := r.Context(), r.PathValue("room")
	if !nativeGroupID(room) || !nativeCursorID.MatchString(room) {
		return fail(404, "Message unavailable.")
	}
	var input struct {
		MessageID string `json:"messageId"`
		SessionID string `json:"sessionId"`
		Content   string `json:"content"`
		Reason    string `json:"reason"`
	}
	if err = decode(w, r, &input); err != nil {
		return err
	}
	if !nativeHistoryID(input.MessageID) || !nativeMaskRevealSessionID.MatchString(input.SessionID) ||
		!oneOf(input.Reason, "spam", "harassment", "unsafe", "other") || input.Content == "" {
		return fail(400, "Choose a masked message and a reporting reason.")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockNativeGroup(ctx, tx, r, viewer, room, false); err != nil {
		return err
	}
	var installed bool
	if err = tx.QueryRowContext(ctx, "SELECT to_regclass('native_mask_reports') IS NOT NULL").Scan(&installed); err != nil {
		return err
	}
	if !installed {
		return fail(503, "Mask reporting is temporarily unavailable.")
	}
	var author string
	err = tx.QueryRowContext(ctx, `SELECT m.sender_id FROM messages m
        JOIN native_mask_messages b ON b.message_id=m.id
        JOIN native_mask_sessions s ON s.id=b.session_id AND s.owner_id=m.sender_id AND s.room_id=m.room_id
        WHERE m.room_id=$1 AND m.id=$2 AND b.session_id=$3 AND m.body=$4 AND m.sender_id<>$5
        AND m.deleted_at IS NULL AND (m.expires_at IS NULL OR m.expires_at>clock_timestamp())
        FOR SHARE OF m`, room, input.MessageID, input.SessionID, input.Content, viewer).Scan(&author)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Message changed or unavailable.")
	}
	if err != nil {
		return err
	}
	var prior, recent int
	if err = tx.QueryRowContext(ctx, `SELECT count(*) FILTER(WHERE message_id=$2 AND session_id=$3 AND reason=$4 AND evidence=$5),
        count(*) FILTER(WHERE reported_at>now()-interval '1 hour')
        FROM native_mask_reports WHERE reporter_id=$1`, viewer, input.MessageID, input.SessionID, input.Reason, input.Content).Scan(&prior, &recent); err != nil {
		return err
	}
	if prior == 0 {
		if recent >= 20 {
			return fail(429, "Too many reports. Please try later.")
		}
		// Author attribution is available only to existing trusted moderation operators.
		if _, err = tx.ExecContext(ctx, `INSERT INTO native_mask_reports(reporter_id,reported_id,room_id,message_id,session_id,reason,evidence)
            VALUES($1,$2,$3,$4,$5,$6,$7)
            ON CONFLICT(reporter_id,message_id) DO UPDATE
            SET reason=excluded.reason,evidence=excluded.evidence,reported_at=clock_timestamp()`, viewer, author, room, input.MessageID, input.SessionID, input.Reason, input.Content); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]string{"viewerId": viewer, "roomId": room, "sessionId": input.SessionID, "messageId": input.MessageID, "reason": input.Reason, "state": "accepted"})
	return nil
}
