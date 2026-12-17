package main

import (
	"context"
	"database/sql"
	"errors"
)

type nativeErasureQueryer interface {
	QueryRowContext(context.Context, string, ...any) *sql.Row
}

// Allow an older schema to serve sign-ins before rollout. SQL errors other
// than absence of the marker function are not treated as authorization.
func nativeAccountProcessing(ctx context.Context, q nativeErasureQueryer, owner string) (bool, error) {
	var installed bool
	err := q.QueryRowContext(ctx, `SELECT to_regprocedure('anuxeve_account_erasure_in_progress(text)') IS NOT NULL`).Scan(&installed)
	if err != nil || !installed {
		return false, err
	}
	var processing bool
	err = q.QueryRowContext(ctx, `SELECT anuxeve_account_erasure_in_progress($1)`, owner).Scan(&processing)
	return processing, err
}

type nativeErasureIsolation struct {
	AlreadyStarted      bool
	SessionsRevoked     int64
	SchedulesCancelled  int64
}

// An internal lifecycle primitive only. Nothing calls it from the intake
// routes or a worker. A future authorized coordinator must first persist a
// separate approval for the exact operation, not just a user's intake receipt.
func (s *server) beginNativeErasureIsolation(ctx context.Context, owner, operation string) (nativeErasureIsolation, error) {
	var out nativeErasureIsolation
	if owner == "" || !clientIDRE.MatchString(operation) {
		return out, errors.New("invalid erasure isolation scope")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return out, err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return out, err
	}
	err = tx.QueryRowContext(ctx, `SELECT processing_started_at IS NOT NULL FROM native_account_deletion_requests
 WHERE owner_id=$1 AND operation_id=$2 AND processing_reviewed_at<=clock_timestamp()
 FOR UPDATE`, owner, operation).Scan(&out.AlreadyStarted)
	if errors.Is(err, sql.ErrNoRows) {
		return nativeErasureIsolation{}, errors.New("erasure isolation not authorized")
	}
	if err != nil {
		return nativeErasureIsolation{}, err
	}
	sessions, err := tx.ExecContext(ctx, `UPDATE sessions SET revoked_at=clock_timestamp()
 WHERE account_id=$1 AND revoked_at IS NULL`, owner)
	if err != nil {
		return nativeErasureIsolation{}, err
	}
	out.SessionsRevoked, err = sessions.RowsAffected()
	if err != nil {
		return nativeErasureIsolation{}, err
	}
	schedules, err := tx.ExecContext(ctx, `UPDATE native_scheduled_messages SET
 cancelled_at=coalesce(cancelled_at,clock_timestamp()), cancelled_reason=coalesce(cancelled_reason,'account-unavailable'), body=''
 WHERE owner_id=$1 AND sent_at IS NULL AND (cancelled_at IS NULL OR body<>'')`, owner)
	if err != nil {
		return nativeErasureIsolation{}, err
	}
	out.SchedulesCancelled, err = schedules.RowsAffected()
	if err != nil {
		return nativeErasureIsolation{}, err
	}
	if _, err = tx.ExecContext(ctx, `DELETE FROM auth_challenges c USING accounts a
 WHERE a.id=$1 AND c.email=a.email AND c.purpose='reset'`, owner); err != nil {
		return nativeErasureIsolation{}, err
	}
	if !out.AlreadyStarted {
		if _, err = tx.ExecContext(ctx, `UPDATE native_account_deletion_requests SET processing_started_at=clock_timestamp()
 WHERE owner_id=$1 AND operation_id=$2 AND processing_started_at IS NULL`, owner, operation); err != nil {
			return nativeErasureIsolation{}, err
		}
	}
	if !out.AlreadyStarted || out.SessionsRevoked > 0 {
		if _, err = tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner); err != nil {
			return nativeErasureIsolation{}, err
		}
	}
	if err = eraseNativeNearby(ctx, tx, owner); err != nil {
		return nativeErasureIsolation{}, err
	}
	if err = tx.Commit(); err != nil {
		return nativeErasureIsolation{}, err
	}
	return out, nil
}
