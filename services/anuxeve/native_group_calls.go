package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"
)

const nativeGroupCallLimit = 8
var nativeGroupCallMemberLive = nativeGroupCallAdmissionLive("g")

// alias is an internal SQL identifier, never derived from a request.
func nativeGroupCallAdmissionLive(alias string) string {
	return alias + `.seen_at > statement_timestamp()-interval '45 seconds'
 AND EXISTS (SELECT 1 FROM sessions se WHERE se.token_hash=` + alias + `.session_hash
   AND se.account_id=` + alias + `.account_id AND se.revoked_at IS NULL AND se.expires_at>statement_timestamp())`
}

type nativeGroupCallInput struct {
	Event          string  `json:"event"`
	Kind           string  `json:"kind"`
	CallID         string  `json:"callId,omitempty"`
	ExpectedCallID string  `json:"expectedCallId,omitempty"`
	Attempt        string  `json:"joinAttemptId,omitempty"`
	To             string  `json:"to,omitempty"`
	TargetVersion  string  `json:"recipientVersion,omitempty"`
	SDP            string  `json:"sdp,omitempty"`
	Candidate      string  `json:"candidate,omitempty"`
	Mid            *string `json:"sdpMid,omitempty"`
	Line           *int    `json:"sdpMLineIndex,omitempty"`
}

type nativeGroupCallMember struct {
	ID     string  `json:"id"`
	Name   string  `json:"name"`
	Color  string  `json:"color"`
	Avatar *string `json:"avatar"`
	Version string `json:"participantVersion"`
}
type nativeGroupCallState struct {
	Room      string                  `json:"conversationId"`
	ID        string                  `json:"callId"`
	Kind      string                  `json:"kind"`
	Host      string                  `json:"hostId,omitempty"`
	StartedAt *int64                  `json:"startedAt,omitempty"`
	Members   []nativeGroupCallMember `json:"members"`
}

func groupCallRoom(room string) bool {
	return nativeGroupID(room) && nativeHistoryID(room) && len(room) <= 128
}

func activeNativeGroupCall(ctx context.Context, tx *sql.Tx, owner string) (bool, error) {
	var busy bool
	err := tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM native_group_call_members g
 JOIN native_group_calls c ON c.id=g.call_id JOIN rooms r ON r.id=c.room_id
 WHERE g.account_id=$1 AND c.expires_at>now() AND `+nativeGroupCallMemberLive+
		" AND "+nativeRoomVisible("g.account_id")+")", owner).Scan(&busy)
	return busy, err
}

// The group room lock serializes admission, feed delivery and journal writes.
func pruneNativeGroupCall(ctx context.Context, tx *sql.Tx, room string) error {
	return pruneNativeGroupCallRooms(ctx, tx, []string{room})
}

// Each selected room must already be locked. Two statements let the empty
// call check see membership deletions from the same transaction.
func pruneNativeGroupCallRooms(ctx context.Context, tx *sql.Tx, rooms []string) error {
	if _, err := tx.ExecContext(ctx, `DELETE FROM native_group_call_members g
 USING native_group_calls c,rooms r WHERE c.id=g.call_id AND r.id=c.room_id AND r.id=ANY($1::text[])
 AND (c.expires_at<=now() OR NOT (`+nativeGroupCallMemberLive+" AND "+nativeRoomVisible("g.account_id")+"))", rooms); err != nil {
		return err
	}
	_, err := tx.ExecContext(ctx, `DELETE FROM native_group_calls c WHERE c.room_id=ANY($1::text[])
 AND (c.expires_at<=now() OR NOT EXISTS(SELECT 1 FROM native_group_call_members g WHERE g.call_id=c.id))`, rooms)
	return err
}

func readNativeGroupCall(ctx context.Context, tx *sql.Tx, room string) (nativeGroupCallState, error) {
	state := nativeGroupCallState{Room: room, Kind: "voice", Members: []nativeGroupCallMember{}}
	rows, err := tx.QueryContext(ctx, `SELECT c.id,c.kind,c.started_at,a.id,a.name,a.color,a.avatar_path,g.attempt_id
 FROM native_group_calls c JOIN native_group_call_members g ON g.call_id=c.id
 JOIN rooms r ON r.id=c.room_id JOIN accounts a ON a.id=g.account_id
 WHERE c.room_id=$1 AND c.expires_at>now() AND `+nativeGroupCallMemberLive+" AND "+
		nativeRoomVisible("g.account_id")+" ORDER BY g.joined_at,a.id LIMIT 8", room)
	if err != nil {
		return state, err
	}
	defer rows.Close()
	for rows.Next() {
		var member nativeGroupCallMember
		var at time.Time
		if err := rows.Scan(&state.ID, &state.Kind, &at, &member.ID, &member.Name, &member.Color, &member.Avatar, &member.Version); err != nil {
			return state, err
		}
		if state.StartedAt == nil {
			ms := at.UnixMilli()
			state.StartedAt, state.Host = &ms, member.ID
		}
		state.Members = append(state.Members, member)
	}
	return state, rows.Err()
}

func (s *server) nativeGroupCallProbe(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	room := r.PathValue("room")
	if !groupCallRoom(room) {
		return fail(404, "Group unavailable.")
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
	var allowed bool
	if err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")", room, owner).Scan(&allowed); err != nil {
		return err
	}
	if !allowed {
		return fail(404, "Group unavailable.")
	}
	state, err := readNativeGroupCall(ctx, tx, room)
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"ownerId": owner, "version": 1, "state": state})
	return nil
}

func (s *server) nativeGroupCallSignal(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	room := r.PathValue("room")
	if !groupCallRoom(room) {
		return fail(404, "Group unavailable.")
	}
	var b nativeGroupCallInput
	if err = decode(w, r, &b); err != nil {
		return err
	}
	if !oneOf(b.Kind, "voice", "video") || !clientIDRE.MatchString(b.Attempt) ||
		(b.CallID != "" && !clientIDRE.MatchString(b.CallID)) ||
		(b.ExpectedCallID != "" && !clientIDRE.MatchString(b.ExpectedCallID)) {
		return fail(400, "Invalid group call scope.")
	}
	switch b.Event {
	case "gcall:join", "gcall:leave":
		if b.To != "" || b.TargetVersion != "" || b.SDP != "" || b.Candidate != "" || b.Mid != nil || b.Line != nil {
			return fail(400, "Unexpected group call payload.")
		}
		if b.Event == "gcall:join" && b.CallID != "" || b.Event == "gcall:leave" && b.ExpectedCallID != "" {
			return fail(400, "Unexpected call identity.")
		}
	case "gcall:offer", "gcall:answer", "gcall:ice":
		if b.CallID == "" || b.To == owner || !nativeHistoryID(b.To) || !clientIDRE.MatchString(b.TargetVersion) || b.ExpectedCallID != "" {
			return fail(400, "Invalid group call recipient.")
		}
		if b.Event == "gcall:ice" {
			if b.SDP != "" || len(b.Candidate) > 4096 || !strings.HasPrefix(b.Candidate, "candidate:") ||
				strings.ContainsAny(b.Candidate, "\x00\r\n") || (b.Mid != nil && len(*b.Mid) > 128) ||
				(b.Line != nil && (*b.Line < 0 || *b.Line > 65535)) {
				return fail(400, "Invalid ICE candidate.")
			}
		} else if !validSDP(b.SDP) || b.Candidate != "" || b.Mid != nil || b.Line != nil {
			return fail(400, "Invalid session description.")
		}
	default:
		return fail(400, "Unsupported group call signal.")
	}
	ctx := r.Context()
	if b.Event != "gcall:leave" {
		if urls, _ := turnConfig(); len(urls) == 0 {
			return fail(503, "Call infrastructure not configured.")
		}
	}
	if b.Event == "gcall:join" {
		if err = s.throttle(ctx, "native-group-call-join", owner, 20, time.Minute); err != nil {
			return err
		}
	}
	token := hashToken(bearer(r))
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockNativeGroup(ctx, tx, r, owner, room, b.Event == "gcall:leave"); err != nil {
		return err
	}
	if err = pruneNativeGroupCall(ctx, tx, room); err != nil {
		return err
	}
	var state *nativeGroupCallState
	switch b.Event {
	case "gcall:join":
		joined, err := s.joinNativeGroupCall(ctx, tx, room, owner, token, b)
		if err != nil {
			return err
		}
		state = &joined
	case "gcall:leave":
		if err = leaveNativeGroupCall(ctx, tx, room, owner, token, b); err != nil {
			return err
		}
	default:
		if err = s.relayNativeGroupCall(ctx, tx, room, owner, token, b); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	callID := b.CallID
	if state != nil {
		callID = state.ID
	}
	respond(w, 200, map[string]any{"ownerId": owner, "version": 1, "conversationId": room,
		"joinAttemptId": b.Attempt, "event": b.Event, "callId": callID, "accepted": true, "state": state})
	return nil
}

func (s *server) joinNativeGroupCall(ctx context.Context, tx *sql.Tx, room, owner, token string, b nativeGroupCallInput) (nativeGroupCallState, error) {
	empty := nativeGroupCallState{}
	var receiptRoom, callID, expected, kind string
	var canceled bool
	err := tx.QueryRowContext(ctx, `SELECT room_id,call_id,expected_call_id,kind,canceled FROM native_group_call_attempts
 WHERE account_id=$1 AND session_hash=$2 AND attempt_id=$3`, owner, token, b.Attempt).
		Scan(&receiptRoom, &callID, &expected, &kind, &canceled)
	if err == nil {
		if canceled || receiptRoom != room || expected != b.ExpectedCallID || kind != b.Kind {
			return empty, fail(409, "Group call attempt is no longer available.")
		}
		ok, err := renewNativeGroupCall(ctx, tx, callID, owner, token, b.Attempt)
		if err != nil {
			return empty, err
		}
		if !ok {
			return empty, fail(410, "Group call admission ended.")
		}
		return readNativeGroupCall(ctx, tx, room)
	}
	if !errors.Is(err, sql.ErrNoRows) {
		return empty, err
	}
	busy, err := activeNativeGroupCall(ctx, tx, owner)
	if err != nil {
		return empty, err
	}
	if !busy {
		err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM direct_calls c
 WHERE (c.caller_id=$1 OR c.callee_id=$1) AND c.expires_at>now() AND c.state IN ('ringing','active')
 AND (c.state='ringing' OR (c.caller_seen_at>now()-interval '90 seconds' AND c.callee_seen_at>now()-interval '90 seconds'))
 AND (c.native_caller_session IS NULL OR (`+nativeDirectCallSessionsLive+`)))`, owner).Scan(&busy)
		if err != nil {
			return empty, err
		}
	}
	if busy {
		return empty, fail(409, "Leave the current call before joining another one.")
	}
	state, err := readNativeGroupCall(ctx, tx, room)
	if err != nil {
		return empty, err
	}
	if b.ExpectedCallID != "" && b.ExpectedCallID != state.ID {
		return empty, fail(410, "The invited group call ended.")
	}
	if state.ID != "" && state.Kind != b.Kind {
		return empty, fail(409, "The active call uses a different mode.")
	}
	if len(state.Members) >= nativeGroupCallLimit {
		return empty, fail(409, "The group call is full.")
	}
	if state.ID == "" {
		key, err := randomHex(16)
		if err != nil {
			return empty, err
		}
		state.ID = "gcall_" + key
		if _, err = tx.ExecContext(ctx, `INSERT INTO native_group_calls(id,room_id,kind,started_at,expires_at)
 VALUES($1,$2,$3,clock_timestamp(),now()+interval '4 hours')`, state.ID, room, b.Kind); err != nil {
			return empty, err
		}
	}
	if _, err = tx.ExecContext(ctx, `INSERT INTO native_group_call_members(call_id,account_id,session_hash,attempt_id,joined_at,seen_at)
 VALUES($1,$2,$3,$4,clock_timestamp(),clock_timestamp())`, state.ID, owner, token, b.Attempt); err != nil {
		return empty, err
	}
	if _, err = tx.ExecContext(ctx, `INSERT INTO native_group_call_attempts(account_id,session_hash,attempt_id,room_id,call_id,expected_call_id,kind,expires_at)
 VALUES($1,$2,$3,$4,$5,$6,$7,now()+interval '5 hours')`, owner, token, b.Attempt, room, state.ID, b.ExpectedCallID, b.Kind); err != nil {
		return empty, err
	}
	return readNativeGroupCall(ctx, tx, room)
}

func leaveNativeGroupCall(ctx context.Context, tx *sql.Tx, room, owner, token string, b nativeGroupCallInput) error {
	changed, err := tx.ExecContext(ctx, `INSERT INTO native_group_call_attempts(account_id,session_hash,attempt_id,room_id,call_id,kind,canceled,expires_at)
 VALUES($1,$2,$3,$4,$5,$6,true,now()+interval '5 hours')
 ON CONFLICT(account_id,session_hash,attempt_id) DO UPDATE SET canceled=true
 WHERE native_group_call_attempts.room_id=excluded.room_id
 AND (excluded.call_id='' OR native_group_call_attempts.call_id=excluded.call_id)`, owner, token, b.Attempt, room, b.CallID, b.Kind)
	if err != nil {
		return err
	}
	n, err := changed.RowsAffected()
	if err != nil {
		return err
	}
	if n != 1 {
		return fail(409, "Group call attempt did not match.")
	}
	if _, err = tx.ExecContext(ctx, `DELETE FROM native_group_call_members g USING native_group_calls c
 WHERE c.id=g.call_id AND c.room_id=$1 AND g.account_id=$2 AND g.session_hash=$3 AND g.attempt_id=$4
 AND ($5='' OR g.call_id=$5)`, room, owner, token, b.Attempt, b.CallID); err != nil {
		return err
	}
	return pruneNativeGroupCall(ctx, tx, room)
}

func renewNativeGroupCall(ctx context.Context, tx *sql.Tx, call, owner, token, attempt string) (bool, error) {
	updated, err := tx.ExecContext(ctx, `UPDATE native_group_call_members g SET seen_at=greatest(g.seen_at,statement_timestamp())
 FROM native_group_calls c JOIN rooms r ON r.id=c.room_id
 WHERE c.id=g.call_id AND c.expires_at>statement_timestamp() AND c.id=$1 AND g.account_id=$2 AND g.session_hash=$3 AND g.attempt_id=$4
 AND `+nativeGroupCallMemberLive+" AND "+nativeRoomVisible("g.account_id"), call, owner, token, attempt)
	if err != nil {
		return false, err
	}
	count, err := updated.RowsAffected()
	return count == 1, err
}

func (s *server) relayNativeGroupCall(ctx context.Context, tx *sql.Tx, room, owner, token string, b nativeGroupCallInput) error {
	// Reuse the exact pair scope at the final insert, not just at initial lookup.
	pairScope := ` FROM native_group_calls c JOIN rooms r ON r.id=c.room_id
 JOIN native_group_call_members own ON own.call_id=c.id AND own.account_id=$3 AND own.session_hash=$4 AND own.attempt_id=$5
 JOIN native_group_call_members peer ON peer.call_id=c.id AND peer.account_id=$6 AND peer.attempt_id=$8
 WHERE c.room_id=$1 AND c.id=$2 AND c.kind=$7 AND c.expires_at>statement_timestamp()
 AND `+nativeGroupCallAdmissionLive("own")+" AND "+nativeRoomVisible("own.account_id")+
		" AND "+nativeGroupCallAdmissionLive("peer")+" AND "+nativeRoomVisible("peer.account_id")
	scope := []any{room, b.CallID, owner, token, b.Attempt, b.To, b.Kind, b.TargetVersion}
	var targetAttempt string
	err := tx.QueryRowContext(ctx, "SELECT peer.attempt_id"+pairScope, scope...).Scan(&targetAttempt)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(410, "Group call participant unavailable.")
	}
	if err != nil {
		return err
	}
	payload := map[string]any{"conversationId": room, "callId": b.CallID, "kind": b.Kind, "from": owner, "to": b.To,
		"senderVersion": b.Attempt, "recipientVersion": targetAttempt}
	if b.Event == "gcall:ice" {
		payload["candidate"], payload["sdpMid"], payload["sdpMLineIndex"] = b.Candidate, b.Mid, b.Line
	} else {
		payload["sdp"] = b.SDP
	}
	body, err := json.Marshal(payload)
	if err != nil {
		return err
	}
	digest := s.digest("native-group-call-v1", b.Event, string(body))
	var exists bool
	var count int
	if err = tx.QueryRowContext(ctx, `SELECT coalesce(bool_or(digest=$6),false),count(*) FROM native_group_call_signals
 WHERE call_id=$1 AND sender_id=$2 AND sender_attempt=$3 AND recipient_id=$4 AND recipient_attempt=$5`,
		b.CallID, owner, b.Attempt, b.To, targetAttempt, digest).Scan(&exists, &count); err != nil {
		return err
	}
	if exists {
		return nil
	}
	if count >= 256 {
		return fail(429, "Group call signal limit reached.")
	}
	result, err := tx.ExecContext(ctx, `INSERT INTO native_group_call_signals(call_id,sender_id,sender_attempt,recipient_id,recipient_attempt,event,digest,payload,expires_at)
 SELECT c.id,own.account_id,own.attempt_id,peer.account_id,peer.attempt_id,$9,$10,$11::jsonb,
  least(c.expires_at,statement_timestamp()+interval '90 seconds')`+pairScope,
		append(scope, b.Event, digest, string(body))...)
	if err != nil {
		return err
	}
	counted, err := result.RowsAffected()
	if err != nil {
		return err
	}
	if counted != 1 {
		return fail(410, "Group call participant unavailable.")
	}
	return nil
}

func (s *server) nativeGroupCallFeed(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	room := r.PathValue("room")
	q := r.URL.Query()
	call, attempt := q.Get("callId"), q.Get("joinAttemptId")
	if !groupCallRoom(room) || !clientIDRE.MatchString(call) || !clientIDRE.MatchString(attempt) {
		return fail(400, "Invalid group call feed scope.")
	}
	var after int64
	if raw := q.Get("after"); raw != "" {
		after, err = strconv.ParseInt(raw, 10, 64)
		if err != nil || after < 0 {
			return fail(400, "Invalid group call cursor.")
		}
	}
	if urls, _ := turnConfig(); len(urls) == 0 {
		return fail(503, "Call infrastructure not configured.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockNativeGroup(ctx, tx, r, owner, room, false); err != nil {
		return err
	}
	if err = pruneNativeGroupCall(ctx, tx, room); err != nil {
		return err
	}
	state, err := readNativeGroupCall(ctx, tx, room)
	if err != nil {
		return err
	}
	retire := func(reason, message string) error {
		if err := tx.Commit(); err != nil {
			return err
		}
		respond(w, http.StatusGone, map[string]any{"error": message, "code": "group_call_admission_retired",
			"retirement": map[string]any{"version": 1, "ownerId": owner, "conversationId": room,
				"callId": call, "joinAttemptId": attempt, "requestedAfter": after, "reason": reason}})
		return nil
	}
	if state.ID != call {
		return retire("call_ended", "Group call ended.")
	}
	ok, err := renewNativeGroupCall(ctx, tx, call, owner, hashToken(bearer(r)), attempt)
	if err != nil {
		return err
	}
	if !ok {
		return retire("admission_ended", "Group call admission ended.")
	}
	rows, err := tx.QueryContext(ctx, `SELECT sig.seq,sig.event,sig.payload FROM native_group_call_signals sig
 JOIN native_group_calls c ON c.id=sig.call_id JOIN rooms r ON r.id=c.room_id
 JOIN native_group_call_members g ON g.call_id=sig.call_id AND g.account_id=sig.sender_id AND g.attempt_id=sig.sender_attempt
 JOIN native_group_call_members recipient ON recipient.call_id=sig.call_id AND recipient.account_id=$2
  AND recipient.attempt_id=$3 AND recipient.session_hash=$5
 WHERE sig.call_id=$1 AND sig.recipient_id=$2 AND sig.recipient_attempt=$3 AND sig.seq>$4
 AND sig.expires_at>statement_timestamp() AND c.expires_at>statement_timestamp()
 AND `+nativeGroupCallMemberLive+" AND "+nativeRoomVisible("g.account_id")+
		" AND "+nativeGroupCallAdmissionLive("recipient")+" AND "+nativeRoomVisible("recipient.account_id")+
		" ORDER BY sig.seq LIMIT 65", call, owner, attempt, after, hashToken(bearer(r)))
	if err != nil {
		return err
	}
	defer rows.Close()
	events := make([]nativeCallEvent, 0, 65)
	for rows.Next() {
		var item nativeCallEvent
		if err = rows.Scan(&item.Seq, &item.Event, &item.Payload); err != nil {
			return err
		}
		events = append(events, item)
	}
	if err = rows.Err(); err != nil {
		return err
	}
	if err = rows.Close(); err != nil {
		return err
	}
	more := len(events) > 64
	if more {
		events = events[:64]
	}
	next := after
	if len(events) > 0 {
		next = events[len(events)-1].Seq
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"ownerId": owner, "version": 1, "joinAttemptId": attempt,
		"state": state, "signals": events, "requestedAfter": after, "nextCursor": next, "hasMore": more})
	return nil
}
