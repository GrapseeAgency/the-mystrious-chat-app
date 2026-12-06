package main

import (
	"database/sql"
	"encoding/json"
	"net/http"
)

const nativeNotificationProofLimit = 32

type notificationProofTarget struct {
	Room    string `json:"conversationId"`
	Message string `json:"messageId"`
}

type notificationMessageProof struct {
	notificationProofTarget
	Unread bool `json:"messageUnread"`
}

// A notification proof never records a read or acquires a room/account write lock.
func (s *server) nativeNotificationMessageState(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	var request struct {
		Owner   string                    `json:"userId"`
		Targets []notificationProofTarget `json:"targets"`
	}
	if err := decode(w, r, &request); err != nil {
		return err
	}
	if request.Owner != owner {
		return fail(http.StatusForbidden, "Account mismatch.")
	}
	if len(request.Targets) == 0 || len(request.Targets) > nativeNotificationProofLimit {
		return fail(http.StatusBadRequest, "Choose between 1 and 32 notifications.")
	}
	seen := make(map[notificationProofTarget]struct{}, len(request.Targets))
	for _, target := range request.Targets {
		if !nativeHistoryID(target.Room) || !nativeHistoryID(target.Message) || len(target.Room) > 128 || len(target.Message) > 128 {
			return fail(http.StatusBadRequest, "Invalid notification identity.")
		}
		if _, duplicate := seen[target]; duplicate {
			return fail(http.StatusBadRequest, "Duplicate notification identity.")
		}
		seen[target] = struct{}{}
	}

	targets, err := json.Marshal(request.Targets)
	if err != nil {
		return err
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err := validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	rows, err := tx.QueryContext(ctx, `
		SELECT input.item->>'conversationId', input.item->>'messageId',
			EXISTS(
				SELECT 1 FROM messages m JOIN rooms r ON r.id=m.room_id
				WHERE r.id=input.item->>'conversationId' AND m.id=input.item->>'messageId'
				AND `+nativeRoomVisible("$2")+`
				AND (r.id !~ '^s_[0-9a-f]{32}$' OR EXISTS(
					SELECT 1 FROM native_notebooks n WHERE n.room_id=r.id AND n.owner_id=$2
				))
				AND `+unreadMessage+`
			)
		FROM jsonb_array_elements($1::jsonb) WITH ORDINALITY AS input(item, position)
		ORDER BY input.position
	`, string(targets), owner)
	if err != nil {
		return err
	}
	defer rows.Close()
	proofs := make([]notificationMessageProof, 0, len(request.Targets))
	for rows.Next() {
		var proof notificationMessageProof
		if err := rows.Scan(&proof.Room, &proof.Message, &proof.Unread); err != nil {
			return err
		}
		proofs = append(proofs, proof)
	}
	if err := rows.Err(); err != nil {
		return err
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, map[string]any{
		"notificationBatchVersion": 1, "userId": owner, "proofs": proofs,
	})
	return nil
}
