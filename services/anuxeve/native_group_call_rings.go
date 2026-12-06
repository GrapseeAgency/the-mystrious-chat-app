package main

import (
	"database/sql"
	"errors"
	"net/http"
	"time"
)

// Every ring path binds the same call, host admission, room, and recipient.
const nativeGroupRingHostJoin = ` JOIN native_group_call_members g
 ON g.call_id=c.id AND g.account_id=c.ring_by AND g.attempt_id=c.ring_version`

func nativeGroupRingEligible() string {
	return `c.ring_by<>viewer.id AND c.ring_until>statement_timestamp()
 AND c.expires_at>statement_timestamp() AND viewer.presence<>'dnd'
 AND ` + nativeGroupCallMemberLive + " AND " + nativeRoomVisible("g.account_id") +
		" AND " + nativeRoomVisible("viewer.id") + `
 AND NOT EXISTS(SELECT 1 FROM native_room_mutes m WHERE m.room_id=r.id
   AND m.account_id=viewer.id AND m.muted_until>statement_timestamp())
 AND NOT EXISTS(SELECT 1 FROM native_group_call_members joined
   WHERE joined.call_id=c.id AND joined.account_id=viewer.id AND ` +
		nativeGroupCallAdmissionLive("joined") + ")"
}

func (s *server) nativeGroupCallRing(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	room := r.PathValue("room")
	if !groupCallRoom(room) {
		return fail(404, "Group unavailable.")
	}
	if urls, _ := turnConfig(); len(urls) == 0 {
		return fail(503, "Call infrastructure not configured.")
	}
	var b struct {
		CallID  string `json:"callId"`
		Attempt string `json:"joinAttemptId"`
	}
	if err = decode(w, r, &b); err != nil {
		return err
	}
	if !clientIDRE.MatchString(b.CallID) || !clientIDRE.MatchString(b.Attempt) {
		return fail(400, "Invalid group call ring scope.")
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
	if state.ID != b.CallID || state.Host != owner {
		return fail(409, "Only the current group call host can ring.")
	}
	ok, err := renewNativeGroupCall(ctx, tx, b.CallID, owner, hashToken(bearer(r)), b.Attempt)
	if err != nil {
		return err
	}
	if !ok {
		return fail(410, "Group call admission ended.")
	}
	var deadline time.Time
	created := true
	err = tx.QueryRowContext(ctx, `UPDATE native_group_calls SET ring_by=$3,ring_version=$4,
 ring_until=least(expires_at,now()+interval '40 seconds')
 WHERE id=$1 AND room_id=$2 AND ring_until IS NULL RETURNING ring_until`, b.CallID, room, owner, b.Attempt).Scan(&deadline)
	if errors.Is(err, sql.ErrNoRows) {
		created = false
		err = tx.QueryRowContext(ctx, `SELECT ring_until FROM native_group_calls
 WHERE id=$1 AND room_id=$2 AND ring_by=$3 AND ring_version=$4`, b.CallID, room, owner, b.Attempt).Scan(&deadline)
		if errors.Is(err, sql.ErrNoRows) {
			return fail(409, "This group call was already rung by another admission.")
		}
	}
	if err != nil {
		return err
	}
	if created {
		// Contents are fetched through the authorized rings feed, not SSE.
		if _, err = tx.ExecContext(ctx, `INSERT INTO account_events(account_id)
 SELECT viewer.id FROM native_group_calls c JOIN rooms r ON r.id=c.room_id`+nativeGroupRingHostJoin+`
 JOIN native_group_members gm ON gm.room_id=r.id AND gm.left_at IS NULL
 JOIN accounts viewer ON viewer.id=gm.account_id
 WHERE c.id=$1 AND `+nativeGroupRingEligible(), b.CallID); err != nil {
			return err
		}
		if err = s.queueNativeGroupRingPush(ctx, tx, b.CallID); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"ownerId": owner, "version": 1, "conversationId": room,
		"callId": b.CallID, "joinAttemptId": b.Attempt, "expiresAt": nativeStamp(deadline), "accepted": true})
	return nil
}

type nativeGroupCallRing struct {
	ID      string                `json:"callId"`
	Room    string                `json:"conversationId"`
	Kind    string                `json:"kind"`
	Title   string                `json:"title"`
	Expires string                `json:"expiresAt"`
	Caller  nativeGroupRingCaller `json:"caller"`
}

type nativeGroupRingCaller struct {
	ID     string  `json:"id"`
	Name   string  `json:"name"`
	Color  string  `json:"color"`
	Avatar *string `json:"avatar"`
}

func (s *server) nativeGroupCallRings(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if urls, _ := turnConfig(); len(urls) == 0 {
		return fail(503, "Call infrastructure not configured.")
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

	rows, err := tx.QueryContext(ctx, `SELECT c.id,r.id,c.kind,r.group_name,least(c.ring_until,c.expires_at),a.id,a.name,a.color,a.avatar_path
 FROM native_group_calls c JOIN rooms r ON r.id=c.room_id`+nativeGroupRingHostJoin+`
 JOIN accounts a ON a.id=g.account_id JOIN accounts viewer ON viewer.id=$1
 WHERE `+nativeGroupRingEligible()+` ORDER BY c.ring_until DESC,c.id LIMIT 21`, owner)
	if err != nil {
		return err
	}
	defer rows.Close()
	rings := make([]nativeGroupCallRing, 0, 20)
	scanned := 0
	for rows.Next() {
		scanned++
		var item nativeGroupCallRing
		var until time.Time
		if err = rows.Scan(&item.ID, &item.Room, &item.Kind, &item.Title, &until,
			&item.Caller.ID, &item.Caller.Name, &item.Caller.Color, &item.Caller.Avatar); err != nil {
			return err
		}
		if scanned <= 20 && until.After(time.Now()) {
			item.Expires = nativeStamp(until)
			rings = append(rings, item)
		}
	}
	if err = rows.Err(); err != nil {
		return err
	}
	if err = rows.Close(); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"ownerId": owner, "version": 1, "rings": rings, "complete": scanned <= 20})
	return nil
}
