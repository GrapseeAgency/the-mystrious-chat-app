package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"time"
)

// Deliberately not configurable until Android and iOS support explicit mask
// selection, durable sends, and convergence after an affirmative reveal.
const nativeMaskTransportReady = false

const nativeMaskClientVersion = "2"

// Must pass before registering send/reveal routes. Recovery remains useful
// on the base schema: it does not depend on the reveal-audience column.
func nativeMaskSchemaReady(ctx context.Context, db *sql.DB) (bool, error) {
	var ready bool
	err := db.QueryRowContext(ctx, `SELECT
		EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('native_mask_sessions')
		  AND attname='reveal_audience' AND atttypid='jsonb'::regtype AND attnotnull AND NOT attisdropped)
		AND EXISTS (SELECT 1 FROM pg_trigger t WHERE t.tgrelid=to_regclass('native_mask_messages')
		  AND t.tgname='anuxeve_mask_binding_guard' AND t.tgenabled IN ('O','A') AND NOT t.tgisinternal
		  AND t.tgfoid=to_regprocedure('anuxeve_check_mask_binding()')
		  AND t.tgtype = (1 | 2 | 4 | 16) -- row, before insert/update
		  AND t.tgqual IS NULL AND t.tgnargs=0 AND cardinality(t.tgattr::smallint[])=0)
		AND EXISTS (SELECT 1 FROM pg_trigger t WHERE t.tgrelid=to_regclass('native_group_members')
		  AND t.tgname='anuxeve_mask_membership_end' AND t.tgenabled IN ('O','A') AND NOT t.tgisinternal
		  AND t.tgfoid=to_regprocedure('anuxeve_end_mask_on_group_membership_change()')
		  AND t.tgtype = (1 | 8 | 16) -- row, after delete/update
		  AND t.tgqual IS NULL AND t.tgnargs=0
		  AND ARRAY(SELECT a.attname::text FROM pg_attribute a
		    WHERE a.attrelid=t.tgrelid AND NOT a.attisdropped AND a.attnum=ANY(t.tgattr::smallint[])
		    ORDER BY a.attname::text)=ARRAY['joined_at','left_at']::text[])
		AND EXISTS (SELECT 1 FROM pg_constraint c JOIN pg_attribute a
		  ON a.attrelid=c.conrelid AND a.attname='message_id' AND NOT a.attisdropped
		  WHERE c.conrelid=to_regclass('native_mask_messages') AND c.contype='p'
		  AND c.convalidated AND c.conkey=ARRAY[a.attnum])
		AND NOT EXISTS (
		  SELECT 1 FROM (VALUES ('message_id','messages','c'), ('session_id','native_mask_sessions','r'))
		    AS expected(local_column,target_name,delete_action)
		  WHERE NOT EXISTS (SELECT 1 FROM pg_constraint c
		    JOIN pg_attribute a ON a.attrelid=c.conrelid AND a.attname::text=expected.local_column AND NOT a.attisdropped
		    JOIN pg_attribute b ON b.attrelid=c.confrelid AND b.attname='id' AND NOT b.attisdropped
		    WHERE c.conrelid=to_regclass('native_mask_messages') AND c.contype='f'
		      AND c.confrelid=to_regclass(expected.target_name)
		      AND c.confdeltype::text=expected.delete_action AND c.convalidated AND NOT c.condeferrable
		      AND c.conkey=ARRAY[a.attnum] AND c.confkey=ARRAY[b.attnum]))
		AND EXISTS (SELECT 1 FROM pg_index WHERE indrelid=to_regclass('native_mask_sessions')
		  AND indexrelid=to_regclass('native_mask_one_active') AND indisunique AND indimmediate AND indisvalid AND indisready
		  AND indnatts=2 AND indnkeyatts=2 AND pg_get_indexdef(indexrelid,1,true)='room_id'
		  AND pg_get_indexdef(indexrelid,2,true)='owner_id'
		  AND trim(both '()' from pg_get_expr(indpred,indrelid))='ended_at IS NULL')`).Scan(&ready)
	return ready, err
}

type nativeMaskSession struct {
	ID         string     `json:"id"`
	Avatar     string     `json:"avatar"`
	Alias      string     `json:"alias"`
	StartedAt  time.Time  `json:"startedAt"`
	EndedAt    *time.Time `json:"endedAt"`
	RevealedAt *time.Time `json:"revealedAt"`
}

const nativeMaskColumns = "id, avatar, alias, started_at, ended_at, revealed_at"

func readNativeMask(row interface{ Scan(...any) error }) (nativeMaskSession, error) {
	var v nativeMaskSession
	err := row.Scan(&v.ID, &v.Avatar, &v.Alias, &v.StartedAt, &v.EndedAt, &v.RevealedAt)
	return v, err
}

func nativeMaskChoice(avatar string) bool {
	return oneOf(avatar, "hare", "heron", "moth", "fox")
}

type nativeMaskAudienceError struct {
	status  int
	message string
}

func (e nativeMaskAudienceError) Error() string { return e.message }

var errNativeMaskStartConflict = errors.New("A mask is already active. Refresh before changing it.")

func requireMaskAudience(ctx context.Context, tx *sql.Tx, room, owner string) error {
	// Do not treat an admin-created group as a list of the sender's friends.
	// Match the current roster and connections while the sender and room locks
	// are held; a newly added non-friend or an ended connection stops masked
	// writes without turning an existing masked outbox item into named text.
	var others, nonFriends int
	var broadcast bool
	err := tx.QueryRowContext(ctx, `
		SELECT count(*), count(*) FILTER (WHERE EXISTS (
			SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=g.account_id) OR (b.blocked=$2 AND b.blocker=g.account_id)
		) OR NOT EXISTS (
			SELECT 1 FROM connections c WHERE c.state='accepted'
			  AND ((c.low_id=$2 AND c.high_id=g.account_id) OR (c.high_id=$2 AND c.low_id=g.account_id))
		)),(SELECT group_broadcast FROM rooms WHERE id=$1)
		FROM native_group_members g
		WHERE g.room_id=$1 AND g.left_at IS NULL AND g.account_id<>$2`, room, owner).Scan(&others, &nonFriends, &broadcast)
	if err != nil {
		return err
	}
	if broadcast {
		return nativeMaskAudienceError{409, "Mask Mode is unavailable in broadcast groups."}
	}
	if others < 2 {
		return nativeMaskAudienceError{409, "Mask Mode requires a group with at least three current members."}
	}
	if nonFriends != 0 {
		return nativeMaskAudienceError{403, "Mask Mode is only available in groups of your accepted friends."}
	}
	return nil
}

// Call while holding the group room mutex. Mask start/end and all message
// insertions use that same lock, so a named send cannot race mask activation.
func activeNativeDeliveryMask(ctx context.Context, tx *sql.Tx, room, owner string) (bool, error) {
	// Transport can be turned off while an active mask still exists. Its
	// privacy fence survives the switch until the owner explicitly ends it.
	if !nativeGroupID(room) {
		return false, nil
	}
	var active bool
	err := tx.QueryRowContext(ctx, `SELECT EXISTS(
		SELECT 1 FROM native_mask_sessions WHERE room_id=$1 AND owner_id=$2 AND ended_at IS NULL
	)`, room, owner).Scan(&active)
	return active, err
}

func requireNamedDelivery(ctx context.Context, tx *sql.Tx, room, owner string) error {
	active, err := activeNativeDeliveryMask(ctx, tx, room, owner)
	if err != nil {
		return err
	}
	if active {
		return fail(409, "Your group mask is active. End it before sending under your name.")
	}
	return nil
}

// This room operation would expose the real account (or a public action on
// its behalf). Do not use a temporary persona as a named actor.
func requireUnmaskedGroupAction(ctx context.Context, tx *sql.Tx, room, owner string) error {
	active, err := activeNativeDeliveryMask(ctx, tx, room, owner)
	if err != nil {
		return err
	}
	if active {
		return fail(409, "End your mask before reacting, changing pins, or updating a poll.")
	}
	return nil
}

// Save the mask independently of a send. Never derive the public identity
// from the real account, and never reopen a session on a lost-response retry.
func startNativeMask(ctx context.Context, tx *sql.Tx, room, owner, avatar, clientID string) (nativeMaskSession, bool, error) {
	prior, err := readNativeMask(tx.QueryRowContext(ctx, "SELECT "+nativeMaskColumns+
		" FROM native_mask_sessions WHERE room_id=$1 AND owner_id=$2 AND client_id=$3", room, owner, clientID))
	if err == nil {
		if prior.Avatar != avatar {
			return prior, false, fail(409, "Mask request identity already used.")
		}
		return prior, true, nil
	}
	if !errors.Is(err, sql.ErrNoRows) {
		return prior, false, err
	}
	active, err := activeNativeDeliveryMask(ctx, tx, room, owner)
	if err != nil {
		return prior, false, err
	}
	if active {
		return prior, false, errNativeMaskStartConflict
	}
	if err = requireMaskAudience(ctx, tx, room, owner); err != nil {
		return prior, false, err
	}
	var count int
	if err = tx.QueryRowContext(ctx, `SELECT count(*) FROM native_mask_sessions
		WHERE room_id=$1 AND owner_id=$2 AND started_at>clock_timestamp()-interval '1 hour'`, room, owner).Scan(&count); err != nil {
		return prior, false, err
	}
	if count >= 8 {
		return prior, false, fail(429, "Too many mask changes. Try again later.")
	}
	id, err := randomHex(16)
	if err != nil {
		return prior, false, err
	}
	// Independent public reference: no reversible account/room identifier.
	display, err := randomHex(8)
	if err != nil {
		return prior, false, err
	}
	// Do not leave a named typing indicator visible when the mask starts.
	if _, err = tx.ExecContext(ctx, "DELETE FROM room_typing WHERE room_id=$1 AND account_id=$2", room, owner); err != nil {
		return prior, false, err
	}
	mask, err := readNativeMask(tx.QueryRowContext(ctx, `
		INSERT INTO native_mask_sessions(id,room_id,owner_id,client_id,avatar,alias,started_at)
		VALUES($1,$2,$3,$4,$5,$6,clock_timestamp()) RETURNING `+nativeMaskColumns, id, room, owner, clientID, avatar, "Mask "+display))
	return mask, false, err
}

// These are owner-only controls. When transport is disabled, the current
// client can inspect and end an existing active mask, never start or reveal.
func (s *server) nativeMaskSessionControl(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	q := r.URL.Query()
	recoveryOnly := !s.maskTransportEnabled
	if q.Get("maskVersion") != nativeMaskClientVersion {
		return fail(404, "Mask session unavailable.")
	}
	if recoveryOnly && q.Has("before") {
		return fail(404, "Mask history unavailable.")
	}
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	ctx, room := r.Context(), r.PathValue("room")
	if !nativeGroupID(room) {
		return fail(404, "Mask session unavailable.")
	}
	var input struct {
		Action   string `json:"action"`
		ID       string `json:"id"`
		Avatar   string `json:"avatar"`
		ClientID string `json:"clientId"`
	}
	pending := ""
	snapshot := r.Method == http.MethodGet
	if r.Method == http.MethodPost {
		if err = decode(w, r, &input); err != nil {
			return err
		}
		if input.Action == "inspect" {
			if q.Has("before") || input.ID != "" || input.Avatar != "" ||
				!clientIDRE.MatchString(input.ClientID) {
				return fail(400, "Invalid pending Mask operation.")
			}
			pending, snapshot = input.ClientID, true
		} else if recoveryOnly && input.Action != "end" {
			return fail(409, "Mask Mode is unavailable. An existing mask can only be ended.")
		} else if input.Action == "start" {
			if input.ID != "" || !nativeMaskChoice(input.Avatar) || !clientIDRE.MatchString(input.ClientID) {
				return fail(400, "Choose a mask and a valid request identity.")
			}
		} else if !oneOf(input.Action, "end", "reveal") || !nativeMaskRevealSessionID.MatchString(input.ID) || input.Avatar != "" || input.ClientID != "" {
			return fail(400, "Choose a mask session and an explicit action.")
		}
	} else if r.Method != http.MethodGet {
		return fail(405, "Unsupported mask operation.")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	// A current group member may identify and end their own active mask even
	// when a block hides the conversation. Never expose history, audience
	// eligibility, or any action that starts or reveals a mask through recovery.
	allowBlocked := (snapshot && !q.Has("before")) || (!snapshot && input.Action == "end")
	if err = lockNativeGroup(ctx, tx, r, owner, room, allowBlocked); err != nil {
		return err
	}
	var broadcast, visible bool
	if err = tx.QueryRowContext(ctx, "SELECT r.group_broadcast, "+nativeRoomVisible("$2")+
		" FROM rooms r WHERE r.id=$1", room, owner).Scan(&broadcast, &visible); err != nil {
		return err
	}
	if broadcast || !visible {
		recoveryOnly = true
		if !snapshot && input.Action != "end" {
			return fail(409, "Mask Mode is unavailable.")
		}
		if q.Has("before") {
			return fail(404, "Mask history unavailable.")
		}
	}
	out := map[string]any{"maskVersion": nativeMaskClientVersion, "roomId": room, "ownerId": owner, "transportAvailable": !recoveryOnly}
	if snapshot && recoveryOnly {
		entry, e := readNativeMask(tx.QueryRowContext(ctx, "SELECT "+nativeMaskColumns+
			" FROM native_mask_sessions WHERE room_id=$1 AND owner_id=$2 AND ended_at IS NULL", room, owner))
		switch {
		case errors.Is(e, sql.ErrNoRows):
			out["sessions"] = []nativeMaskSession{}
		case e != nil:
			return e
		default:
			out["sessions"] = []nativeMaskSession{entry}
		}
		// No queued start can execute through a disabled gateway. The exact
		// request echo retires only that local intent, not any confirmed mask
		// in the same locked snapshot or any queued message.
		if pending != "" { out["retiredStartClientId"] = pending }
	} else if snapshot {
		if !q.Has("before") {
			admission := requireMaskAudience(ctx, tx, room, owner)
			var refusal nativeMaskAudienceError
			if admission != nil && !errors.As(admission, &refusal) {
				return admission
			}
			out["audienceEligible"] = admission == nil
		}
		const pageSize = 30
		before := r.URL.Query().Get("before")
		var started time.Time
		if r.URL.Query().Has("before") {
			if !nativeMaskRevealSessionID.MatchString(before) {
				return fail(400, "Invalid mask history position.")
			}
			e := tx.QueryRowContext(ctx, "SELECT started_at FROM native_mask_sessions WHERE room_id=$1 AND owner_id=$2 AND id=$3", room, owner, before).Scan(&started)
			if errors.Is(e, sql.ErrNoRows) {
				return fail(404, "Mask history position unavailable.")
			}
			if e != nil {
				return e
			}
		}
		query := "SELECT " + nativeMaskColumns + " FROM native_mask_sessions WHERE room_id=$1 AND owner_id=$2"
		args := []any{room, owner, pageSize + 1}
		if before != "" {
			query += " AND (started_at,id)<($4,$5)"
			args = append(args, started, before)
		}
		rows, e := tx.QueryContext(ctx, query+" ORDER BY started_at DESC, id DESC LIMIT $3", args...)
		if e != nil {
			return e
		}
		masks := []nativeMaskSession{}
		for rows.Next() {
			entry, e := readNativeMask(rows)
			if e != nil {
				rows.Close()
				return e
			}
			masks = append(masks, entry)
		}
		e = rows.Err()
		rows.Close()
		if e != nil {
			return e
		}
		if len(masks) > pageSize {
			masks = masks[:pageSize]
			out["nextBefore"] = masks[pageSize-1].ID
		}
		out["sessions"] = masks
	} else if input.Action == "start" {
		entry, replay, e := startNativeMask(ctx, tx, room, owner, input.Avatar, input.ClientID)
		if e != nil {
			return e
		}
		if !replay {
			if e = noteNativeMaskChange(ctx, tx, room, owner, entry.ID, false); e != nil {
				return e
			}
		}
		out["session"], out["replayed"], out["startClientId"] = entry, replay, input.ClientID
	} else {
		// Ending never reveals past messages. Revealing is explicit and final,
		// and also ends the session so later sends cannot be linked by mistake.
		audienceSQL := ""
		if input.Action == "reveal" {
			var ready bool
			if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM pg_attribute WHERE
			 attrelid=to_regclass('native_mask_sessions') AND attname='reveal_audience' AND NOT attisdropped)`).Scan(&ready); err != nil {
				return err
			}
			if !ready {
				return fail(409, "Mask reveal is unavailable.")
			}
			audienceSQL = `, reveal_audience=CASE WHEN revealed_at IS NOT NULL THEN reveal_audience ELSE coalesce((
			 SELECT jsonb_object_agg(g.account_id,c.revision)
			 FROM native_group_members g JOIN connections c ON c.state='accepted'
			  AND ((c.low_id=$2 AND c.high_id=g.account_id) OR (c.high_id=$2 AND c.low_id=g.account_id))
			 WHERE g.room_id=$1 AND g.left_at IS NULL AND g.account_id<>$2
			  AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=g.account_id)
			   OR (b.blocked=$2 AND b.blocker=g.account_id))
			),'{}'::jsonb) END`
		}
		entry, e := readNativeMask(tx.QueryRowContext(ctx, `WITH instant AS (SELECT clock_timestamp() AS at)
			UPDATE native_mask_sessions
			SET ended_at=coalesce(ended_at,greatest(started_at,instant.at)),
			    revealed_at=CASE WHEN $4='reveal'
			      THEN coalesce(revealed_at,greatest(started_at,ended_at,instant.at)) ELSE revealed_at END`+audienceSQL+`
			FROM instant
			WHERE room_id=$1 AND owner_id=$2 AND id=$3
			  AND (ended_at IS NULL OR ($4='reveal' AND revealed_at IS NULL))
			RETURNING `+nativeMaskColumns, room, owner, input.ID, input.Action))
		if errors.Is(e, sql.ErrNoRows) {
			// An exact retry returns the original timestamps and emits no new hint.
			entry, e = readNativeMask(tx.QueryRowContext(ctx, "SELECT "+nativeMaskColumns+
				" FROM native_mask_sessions WHERE room_id=$1 AND owner_id=$2 AND id=$3", room, owner, input.ID))
			if errors.Is(e, sql.ErrNoRows) {
				return fail(404, "Mask session unavailable.")
			}
		} else if e == nil {
			e = noteNativeMaskChange(ctx, tx, room, owner, entry.ID, input.Action == "reveal")
		}
		if e != nil {
			return e
		}
		out["session"] = entry
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, out)
	return nil
}


// Hints never carry the room, alias, or identity transition. A start or end
// refreshes the owner's own devices only; only a new reveal of existing visible
// content invalidates another member's snapshot. Reads remain authoritative.
func noteNativeMaskChange(ctx context.Context, tx *sql.Tx, room, owner, mask string, reveal bool) error {
	// Retire queued receipt authority at both ends of the Mask interval,
	// without clearing the member's explicit unread state.
	revision, err := randomHex(16)
	if err != nil {
		return err
	}
	if _, err = tx.ExecContext(ctx, "UPDATE room_attention SET revision=$3 WHERE room_id=$1 AND account_id=$2", room, owner, revision); err != nil {
		return err
	}
	if !reveal {
		_, err := tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner)
		return err
	}
	_, err = tx.ExecContext(ctx, `INSERT INTO account_events(account_id)
		SELECT $2::text
		UNION ALL
		SELECT g.account_id FROM native_group_members g JOIN rooms r ON r.id=g.room_id
		WHERE r.id=$1 AND g.account_id<>$2 AND g.left_at IS NULL AND `+nativeRoomVisible("g.account_id")+`
		  AND EXISTS (SELECT 1 FROM native_mask_messages b JOIN messages m ON m.id=b.message_id
		    JOIN native_mask_sessions s ON s.id=b.session_id
		    WHERE b.session_id=$3 AND m.room_id=r.id AND `+liveMessage+`
		    AND NOT `+nativeMaskIdentityHidden("s","g.account_id","m")+`)`, room, owner, mask)
	return err
}

func bindNativeMaskMessage(ctx context.Context, tx *sql.Tx, room, owner, session, message string) error {
	if err := requireMaskAudience(ctx, tx, room, owner); err != nil {
		return err
	}
	// Fetch only an active owned room/session from the already locked group.
	// An ended/revealed mask cannot be selected on delayed offline delivery.
	result, err := tx.ExecContext(ctx, `
		INSERT INTO native_mask_messages(message_id,session_id)
		SELECT $4, id FROM native_mask_sessions
		WHERE id=$1 AND room_id=$2 AND owner_id=$3 AND ended_at IS NULL AND revealed_at IS NULL`,
		session, room, owner, message)
	if err != nil {
		return err
	}
	n, err := result.RowsAffected()
	if err != nil {
		return err
	}
	if n != 1 {
		return fail(409, "This mask session has ended. Nothing was sent.")
	}
	return nil
}
