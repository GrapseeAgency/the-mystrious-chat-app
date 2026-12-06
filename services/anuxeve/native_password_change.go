package main

import (
	"database/sql"
	"errors"
	"net/http"
	"strconv"
	"time"
)

type nativePasswordReceipt struct {
	Version     int        `json:"passwordChangeVersion"`
	Owner       string     `json:"ownerId"`
	Operation   *string    `json:"operationId,omitempty"`
	State       string     `json:"state"`
	ChangedAt   *time.Time `json:"changedAt,omitempty"`
	OtherClosed *int64     `json:"revokedOtherSessions,omitempty"`
}

func nativePasswordChangeAvailable(q scanner) (bool, error) {
	var available bool
	err := q.Scan(&available)
	return available, err
}

const nativePasswordTablePresent = "SELECT to_regclass('native_password_change_receipts') IS NOT NULL"

func (s *server) nativeObservePasswordChange(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	ctx := r.Context()
	operations := r.URL.Query()["operationId"]
	if len(operations) > 1 || (len(operations) == 1 && !clientIDRE.MatchString(operations[0])) {
		return fail(http.StatusBadRequest, "Invalid password change receipt.")
	}
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	available, err := nativePasswordChangeAvailable(tx.QueryRowContext(ctx, nativePasswordTablePresent))
	if err != nil {
		return err
	}
	out := nativePasswordReceipt{Version: 1, Owner: owner, State: "available"}
	if len(operations) == 1 {
		out.Operation = &operations[0]
	}
	if !available {
		out.State = "unavailable"
	} else if out.Operation != nil {
		var at time.Time
		var count int64
		err = tx.QueryRowContext(ctx, `SELECT changed_at,revoked_other_sessions
 FROM native_password_change_receipts WHERE owner_id=$1 AND session_hash=$2 AND operation_id=$3`,
			owner, hashToken(bearer(r)), *out.Operation).Scan(&at, &count)
		switch {
		case err == nil:
			out.State, out.ChangedAt, out.OtherClosed = "changed", &at, &count
		case errors.Is(err, sql.ErrNoRows):
			out.State = "unconfirmed"
		default:
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, out)
	return nil
}

func (s *server) nativeChangePassword(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	var input struct {
		Current   string `json:"currentPassword"`
		Next      string `json:"newPassword"`
		Operation string `json:"operationId"`
	}
	if err = decode(w, r, &input); err != nil {
		return err
	}
	if !clientIDRE.MatchString(input.Operation) || input.Current == input.Next ||
		!validPassword(input.Current) || !validPassword(input.Next) {
		return fail(http.StatusBadRequest, "Enter your current password and a different password of at least 15 characters.")
	}
	ctx := r.Context()
	available, err := nativePasswordChangeAvailable(s.db.QueryRowContext(ctx, nativePasswordTablePresent))
	if err != nil {
		return err
	}
	if !available {
		return fail(http.StatusServiceUnavailable, "Password changes are temporarily unavailable.")
	}
	token := hashToken(bearer(r))
	wait, err := s.throttleRemaining(ctx, "native-password-change", owner, 5, time.Hour)
	if err != nil {
		return err
	}
	if wait > 0 {
		w.Header().Set("Retry-After", strconv.FormatInt(wait, 10))
		return fail(http.StatusTooManyRequests, "Too many password change attempts. Try again later.")
	}

	// Keep expensive password work outside the account lock, then compare
	// the observed hash under lock so another rotation cannot be overwritten.
	var observed string
	if err = s.db.QueryRowContext(ctx, "SELECT password_hash FROM accounts WHERE id=$1", owner).Scan(&observed); err != nil {
		return err
	}
	matches, err := s.verify(ctx, input.Current, observed)
	if err != nil {
		return err
	}
	if !matches {
		return fail(http.StatusForbidden, "The current password is incorrect.")
	}
	next, err := s.passwordHash(ctx, input.Next)
	if err != nil {
		return err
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
	err = tx.QueryRowContext(ctx, `SELECT token_hash FROM sessions WHERE account_id=$1 AND token_hash=$2
 AND revoked_at IS NULL AND expires_at>clock_timestamp() FOR UPDATE`, owner, token).Scan(&current)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(http.StatusUnauthorized, "Sign in again.")
	}
	if err != nil {
		return err
	}
	var used bool
	if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM native_password_change_receipts
 WHERE owner_id=$1 AND session_hash=$2 AND operation_id=$3)`, owner, token, input.Operation).Scan(&used); err != nil {
		return err
	}
	if used {
		return fail(http.StatusConflict, "This request was already accepted. Check its confirmation.")
	}
	result, err := tx.ExecContext(ctx, "UPDATE accounts SET password_hash=$3 WHERE id=$1 AND password_hash=$2", owner, observed, next)
	if err != nil {
		return err
	}
	if count, e := result.RowsAffected(); e != nil {
		return e
	} else if count != 1 {
		return fail(http.StatusConflict, "The password changed. Review before trying again.")
	}
	var revoked int64
	if err = tx.QueryRowContext(ctx, `WITH closed AS (
 UPDATE sessions SET revoked_at=clock_timestamp() WHERE account_id=$1 AND token_hash<>$2 AND revoked_at IS NULL AND expires_at>clock_timestamp() RETURNING 1
 ) SELECT count(*) FROM closed`, owner, token).Scan(&revoked); err != nil {
		return err
	}
	if revoked > 0 {
		if _, err = tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner); err != nil {
			return err
		}
	}
	var at time.Time
	if err = tx.QueryRowContext(ctx, `INSERT INTO native_password_change_receipts
 (owner_id,session_hash,operation_id,revoked_other_sessions) VALUES($1,$2,$3,$4) RETURNING changed_at`,
		owner, token, input.Operation, revoked).Scan(&at); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, nativePasswordReceipt{Version: 1, Owner: owner, Operation: &input.Operation,
		State: "changed", ChangedAt: &at, OtherClosed: &revoked})
	return nil
}
