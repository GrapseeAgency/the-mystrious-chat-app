package main

import (
	"database/sql"
	"net/http"
	"regexp"
	"time"
)

const nativeMaskRevealBatchLimit = 64

var nativeMaskRevealSessionID = regexp.MustCompile(`^[a-f0-9]{32}$`)

type nativeMaskRevealReference struct {
	MessageID string `json:"messageId"`
	SessionID string `json:"sessionId"`
}

type nativeMaskRevealProof struct {
	MessageID  string    `json:"messageId"`
	SessionID  string    `json:"sessionId"`
	RevealedAt time.Time `json:"revealedAt"`
	AuthorName string    `json:"authorName"`
}

// Reconcile specific cached masked messages independently of creation-time
// history cursors. Pass only requested message/session pairs. A missing proof
// never distinguishes a still-masked row from a missing or inaccessible one.
// Version 2 only returns the authorized label, not the author's account ID.
// It is for bounded foreground rendering, not a durable message mutation.
func (s *server) nativeMaskRevealProofs(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	if !nativeMaskTransportReady {
		return fail(404, "Mask reconciliation unavailable.")
	}
	viewer, err := s.actor(r)
	if err != nil {
		return err
	}
	room := r.PathValue("room")
	if !nativeGroupID(room) || !nativeCursorID.MatchString(room) {
		return fail(404, "Mask reconciliation unavailable.")
	}
	var input struct {
		Version    int                         `json:"version"`
		References []nativeMaskRevealReference `json:"references"`
	}
	if err = decode(w, r, &input); err != nil {
		return err
	}
	if input.Version != 2 {
		return fail(409, "Update the native app to display a live Mask attribution.")
	}
	if len(input.References) == 0 || len(input.References) > nativeMaskRevealBatchLimit {
		return fail(400, "Choose a bounded set of cached mask references.")
	}
	messages := make([]string, 0, len(input.References))
	sessions := make([]string, 0, len(input.References))
	seen := make(map[string]bool, len(input.References))
	for _, ref := range input.References {
		if !nativeHistoryID(ref.MessageID) || !nativeMaskRevealSessionID.MatchString(ref.SessionID) ||
			seen[ref.MessageID] {
			return fail(400, "Invalid cached mask reference.")
		}
		seen[ref.MessageID] = true
		messages = append(messages, ref.MessageID)
		sessions = append(sessions, ref.SessionID)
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
	var allowed bool
	if err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND r.group_name IS NOT NULL AND "+nativeRoomVisible("$2")+")", room, viewer).Scan(&allowed); err != nil {
		return err
	}
	if !allowed {
		return fail(404, "Mask reconciliation unavailable.")
	}
	rows, err := tx.QueryContext(ctx, `
		SELECT m.id, s.id, s.revealed_at, a.name
		FROM unnest($3::text[], $4::text[]) AS requested(message_id,session_id)
		JOIN messages m ON m.id=requested.message_id AND m.room_id=$1
		JOIN native_mask_messages b ON b.message_id=m.id AND b.session_id=requested.session_id
		JOIN native_mask_sessions s ON s.id=b.session_id AND s.room_id=m.room_id AND s.owner_id=m.sender_id
		JOIN accounts a ON a.id=m.sender_id
		WHERE s.revealed_at IS NOT NULL AND s.ended_at IS NOT NULL
		  AND m.native_parent_id IS NULL AND m.native_topic_id IS NULL
		  AND `+liveMessage+`
		  AND NOT `+nativeMaskIdentityHidden("s","$2","m")+`
		ORDER BY m.id`, room, viewer, messages, sessions)
	if err != nil {
		return err
	}
	defer rows.Close()
	proofs := make([]nativeMaskRevealProof, 0, len(input.References))
	for rows.Next() {
		var proof nativeMaskRevealProof
		if err = rows.Scan(&proof.MessageID, &proof.SessionID, &proof.RevealedAt, &proof.AuthorName); err != nil {
			return err
		}
		proofs = append(proofs, proof)
	}
	if err = rows.Err(); err != nil {
		return err
	}
	rows.Close()
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, map[string]any{"version": 2, "viewerId": viewer, "roomId": room, "proofs": proofs})
	return nil
}
