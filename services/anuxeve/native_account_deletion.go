package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"strconv"
	"time"
)

type nativeDeletionReceipt struct {
	Version     int        `json:"deletionRequestVersion"`
	Owner       string     `json:"ownerId"`
	State       string     `json:"state"`
	Operation   *string    `json:"operationId,omitempty"`
	RequestedAt *time.Time `json:"requestedAt,omitempty"`
}

const deletionTablePresent = "SELECT to_regclass('native_account_deletion_requests') IS NOT NULL"

func loadDeletionReceipt(q scanner, out *nativeDeletionReceipt) error {
	var operation string
	var at time.Time
	err := q.Scan(&operation, &at)
	if err == nil {
		out.State, out.Operation, out.RequestedAt = "pending", &operation, &at
	}
	if errors.Is(err, sql.ErrNoRows) {
		return nil
	}
	return err
}

func (s *server) nativeObserveAccountDeletion(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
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
	var table bool
	if err = tx.QueryRowContext(ctx, deletionTablePresent).Scan(&table); err != nil {
		return err
	}
	out := nativeDeletionReceipt{Version: 1, Owner: owner, State: "unavailable"}
	if table {
		if s.accountDeletionIntake {
			out.State = "available"
		}
		err = loadDeletionReceipt(tx.QueryRowContext(ctx, `SELECT operation_id, requested_at
 FROM native_account_deletion_requests WHERE owner_id=$1`, owner), &out)
		if err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, out)
	return nil
}

func (s *server) nativeRequestAccountDeletion(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if !s.accountDeletionIntake {
		return fail(http.StatusServiceUnavailable, "Deletion requests are unavailable.")
	}
	var input struct {
		Password  string `json:"currentPassword"`
		Operation string `json:"operationId"`
		Confirm   string `json:"confirmation"`
	}
	if err = decode(w, r, &input); err != nil {
		return err
	}
	if input.Confirm != "request-account-deletion-v1" || !clientIDRE.MatchString(input.Operation) || !validPassword(input.Password) {
		return fail(http.StatusBadRequest, "Confirm the deletion request and enter your current password.")
	}
	ctx := r.Context()
	var table bool
	if err = s.db.QueryRowContext(ctx, deletionTablePresent).Scan(&table); err != nil {
		return err
	}
	if !table {
		return fail(http.StatusServiceUnavailable, "Deletion requests are unavailable.")
	}
	wait, err := s.throttleRemaining(ctx, "native-account-deletion", owner, 5, time.Hour)
	if err != nil {
		return err
	}
	if wait > 0 {
		w.Header().Set("Retry-After", strconv.FormatInt(wait, 10))
		return fail(http.StatusTooManyRequests, "Too many attempts. Try again later.")
	}
	var observed string
	if err = s.db.QueryRowContext(ctx, "SELECT password_hash FROM accounts WHERE id=$1", owner).Scan(&observed); err != nil {
		return err
	}
	matches, err := s.verify(ctx, input.Password, observed)
	if err != nil {
		return err
	}
	if !matches {
		return fail(http.StatusForbidden, "The current password is incorrect.")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return err
	}
	var current string
	if err = tx.QueryRowContext(ctx, "SELECT password_hash FROM accounts WHERE id=$1", owner).Scan(&current); err != nil {
		return err
	}
	if current != observed {
		return fail(http.StatusConflict, "Your password changed. Review the request again.")
	}
	var token string
	err = tx.QueryRowContext(ctx, `SELECT token_hash FROM sessions WHERE token_hash=$1 AND account_id=$2
 AND revoked_at IS NULL AND expires_at>clock_timestamp() FOR UPDATE`, hashToken(bearer(r)), owner).Scan(&token)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(http.StatusUnauthorized, "Sign in again.")
	}
	if err != nil {
		return err
	}
	if err = enqueueDeletionRequest(ctx, tx, owner, input.Operation); err != nil {
		return err
	}
	out := nativeDeletionReceipt{Version: 1, Owner: owner}
	if err = loadDeletionReceipt(tx.QueryRowContext(ctx, `SELECT operation_id,requested_at
 FROM native_account_deletion_requests WHERE owner_id=$1`, owner), &out); err != nil {
		return err
	}
	if out.Operation == nil || *out.Operation != input.Operation {
		return fail(http.StatusConflict, "Check your existing account deletion request.")
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, out)
	return nil
}

func enqueueDeletionRequest(ctx context.Context, tx *sql.Tx, owner, operation string) error {
	_, err := tx.ExecContext(ctx, `INSERT INTO native_account_deletion_requests(owner_id,operation_id)
 VALUES($1,$2) ON CONFLICT(owner_id) DO NOTHING`, owner, operation)
	return err
}
