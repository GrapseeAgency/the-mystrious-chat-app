package main

import (
	"database/sql"
	"errors"
	"net/http"
	"time"
)

// A notification is a hint, not permission to open a call. This fresh read
// confirms only an exact current ring belonging to the signed-in recipient.
// It never accepts the ring or returns media credentials, SDP, or caller data.
func (s *server) nativeCallAlert(w http.ResponseWriter, r *http.Request) error {
	w.Header().Set("Cache-Control", "private, no-store")
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	ctx := r.Context()
	call := r.PathValue("call")
	room, kind := r.URL.Query().Get("roomId"), r.URL.Query().Get("kind")
	if !clientIDRE.MatchString(call) || !nativeCursorID.MatchString(room) ||
		(kind != "call" && kind != "gcall") || (kind == "gcall") != groupCallRoom(room) ||
		(kind == "call" && (len(call) > 64 || nativeGroupID(room))) {
		return fail(404, "Call alert unavailable.")
	}

	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}

	var expires time.Time
	if kind == "call" {
		err = tx.QueryRowContext(ctx, `SELECT c.expires_at
 FROM direct_calls c JOIN rooms r ON r.id=c.room_id JOIN accounts viewer ON viewer.id=$1
 JOIN sessions caller ON caller.token_hash=c.native_caller_session AND caller.account_id=c.caller_id
 WHERE c.callee_id=$1 AND c.room_id=$2 AND c.id=$3 AND c.state='ringing' AND c.expires_at>now()
 AND c.offer IS NOT NULL AND (c.native_callee_session IS NULL OR c.native_callee_session=$4)
 AND caller.revoked_at IS NULL AND caller.expires_at>now() AND viewer.presence NOT IN ('dnd','invisible')
 AND EXISTS(SELECT 1 FROM connections k WHERE k.low_id=r.low_id AND k.high_id=r.high_id AND k.state='accepted')
 AND `+nativeRoomVisible("$1")+` AND NOT EXISTS(
  SELECT 1 FROM native_room_mutes m WHERE m.room_id=r.id AND m.account_id=$1 AND m.muted_until>now())`, owner, room, call, hashToken(bearer(r))).Scan(&expires)
	} else {
		err = tx.QueryRowContext(ctx, `SELECT least(c.ring_until,c.expires_at)
 FROM native_group_calls c JOIN rooms r ON r.id=c.room_id
 JOIN native_group_call_members g ON g.call_id=c.id AND g.account_id=c.ring_by AND g.attempt_id=c.ring_version
 JOIN accounts viewer ON viewer.id=$1
 WHERE c.room_id=$2 AND c.id=$3 AND c.ring_by<>$1 AND c.ring_until>now() AND c.expires_at>now() AND viewer.presence<>'dnd'
 AND `+nativeGroupCallMemberLive+" AND "+nativeRoomVisible("g.account_id")+" AND "+nativeRoomVisible("$1")+`
 AND NOT EXISTS(SELECT 1 FROM native_room_mutes m WHERE m.room_id=r.id AND m.account_id=$1 AND m.muted_until>now())
 AND NOT EXISTS(SELECT 1 FROM native_group_call_members x WHERE x.call_id=c.id AND x.account_id=$1
  AND x.seen_at>now()-interval '45 seconds' AND EXISTS(SELECT 1 FROM sessions ss WHERE ss.token_hash=x.session_hash AND ss.account_id=$1 AND ss.revoked_at IS NULL AND ss.expires_at>now()))`, owner, room, call).Scan(&expires)
	}
	// Absence after a valid session is a scoped "do not surface" verdict.
	// It does not establish whether this call ever existed or who placed it.
	if err != nil && !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	ringing := expires.After(time.Now())
	proof := map[string]any{
		"version": 1, "ownerId": owner, "conversationId": room, "callId": call, "kind": kind, "ringing": ringing,
	}
	if ringing {
		proof["expiresAt"] = nativeStamp(expires)
	}
	respond(w, 200, proof)
	return nil
}
