package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"regexp"
)

var personalPrivacyRevision = regexp.MustCompile(`^(0|[a-f0-9]{32})$`)

type personalPrivacyReceipt struct {
	Version        int    `json:"privacyVersion"`
	Owner          string `json:"userId"`
	Room           string `json:"conversationId"`
	On             bool   `json:"screenPrivacy"`
	Revision       string `json:"revision"`
	LastOperation  string `json:"operationId,omitempty"`
	Previous       string `json:"previousRevision,omitempty"`
}

// This key has a colon, outside the settings API's clientID pattern. Keep a
// single owner-private marker per room. A later intent supersedes its receipt.
func personalPrivacyKey(room string) string {
	return "room-privacy.v2:" + hashToken(room)
}

func readPersonalPrivacyState(ctx context.Context, tx *sql.Tx, room, owner string) (personalPrivacyReceipt, error) {
	result := personalPrivacyReceipt{Version: 2, Owner: owner, Room: room, On: true, Revision: "0"}
	var marker []byte
	err := tx.QueryRowContext(ctx, `
		SELECT COALESCE((SELECT enabled FROM native_room_screen_privacy WHERE room_id=$1 AND account_id=$2),true),
		       COALESCE((SELECT receipt FROM native_settings_operations WHERE account_id=$2 AND client_id=$3),'{}'::jsonb)
	`, room, owner, personalPrivacyKey(room)).Scan(&result.On, &marker)
	if err != nil {
		return result, err
	}
	var stamped personalPrivacyReceipt
	if err := json.Unmarshal(marker, &stamped); err != nil {
		return result, err
	}
	if stamped.Version == 0 {
		if string(marker) != "{}" {
			return result, errors.New("invalid room privacy revision marker")
		}
		return result, nil
	}
	if stamped.Version != 2 || stamped.Owner != owner || stamped.Room != room ||
		!personalPrivacyRevision.MatchString(stamped.Revision) || stamped.Revision == "0" || stamped.On != result.On {
		return result, errors.New("inconsistent room privacy revision")
	}
	return stamped, nil
}

func writePersonalPrivacyValue(ctx context.Context, tx *sql.Tx, room, owner string, enabled bool) (bool, error) {
	var changed bool
	err := tx.QueryRowContext(ctx, `
		WITH changed AS (
			INSERT INTO native_room_screen_privacy(room_id,account_id,enabled) VALUES ($1,$2,$3)
			ON CONFLICT(room_id,account_id) DO UPDATE SET enabled=EXCLUDED.enabled
			WHERE native_room_screen_privacy.enabled IS DISTINCT FROM EXCLUDED.enabled RETURNING account_id
		), emitted AS (
			INSERT INTO account_events(account_id) SELECT account_id FROM changed RETURNING account_id
		) SELECT EXISTS(SELECT 1 FROM emitted)
	`, room, owner, enabled).Scan(&changed)
	return changed, err
}

func replacePersonalPrivacyStamp(ctx context.Context, tx *sql.Tx, room, owner string, enabled bool, operation, previous string) (personalPrivacyReceipt, error) {
	rev, err := randomHex(16)
	if err != nil {
		return personalPrivacyReceipt{}, err
	}
	result := personalPrivacyReceipt{Version: 2, Owner: owner, Room: room, On: enabled,
		Revision: rev, LastOperation: operation, Previous: previous}
	data, err := json.Marshal(result)
	if err != nil {
		return result, err
	}
	_, err = tx.ExecContext(ctx, `
		INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES ($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt
	`, owner, personalPrivacyKey(room), rev, string(data))
	return result, err
}

func (s *server) nativeReadPersonalScreenPrivacy(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if err := nativeUser(r, owner); err != nil {
		return err
	}
	ctx, room := r.Context(), r.PathValue("room")
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err := validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var visible bool
	if err := tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND `+nativeRoomVisible("$2")+`)`, room, owner).Scan(&visible); err != nil {
		return err
	}
	if !visible {
		return fail(http.StatusNotFound, "Conversation unavailable.")
	}
	if nativeNotebookID(room) {
		if err := nativeNotebookOwner(ctx, tx, owner, room); err != nil {
			return err
		}
	}
	state, err := readPersonalPrivacyState(ctx, tx, room, owner)
	if err != nil {
		return err
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, state)
	return nil
}

func (s *server) nativeWritePersonalScreenPrivacy(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	var input struct {
		Owner     string `json:"userId"`
		On        *bool  `json:"on"`
		Revision  string `json:"reviewedRevision"`
		Operation string `json:"operationId"`
	}
	if err := decode(w, r, &input); err != nil {
		return err
	}
	if input.Owner != owner {
		return fail(http.StatusForbidden, "Account mismatch.")
	}
	if input.On == nil || !personalPrivacyRevision.MatchString(input.Revision) || !clientIDRE.MatchString(input.Operation) {
		return fail(http.StatusBadRequest, "Choose a reviewed screen privacy setting.")
	}
	ctx, room := r.Context(), r.PathValue("room")
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err := lockRoom(ctx, tx, r, owner, room, false); err != nil {
		return err
	}
	current, err := readPersonalPrivacyState(ctx, tx, room, owner)
	if err != nil {
		return err
	}
	if current.LastOperation == input.Operation {
		if current.Previous != input.Revision || current.On != *input.On {
			return fail(http.StatusConflict, "This screen privacy operation changed.")
		}
	} else {
		if current.Revision != input.Revision {
			return fail(http.StatusConflict, "Screen privacy changed on another device. Review the server setting before applying your local choice.")
		}
		if _, err := writePersonalPrivacyValue(ctx, tx, room, owner, *input.On); err != nil {
			return err
		}
		current, err = replacePersonalPrivacyStamp(ctx, tx, room, owner, *input.On, input.Operation, input.Revision)
		if err != nil {
			return err
		}
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, current)
	return nil
}
