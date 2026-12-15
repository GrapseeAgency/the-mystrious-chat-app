package main

import (
	"context"
	"database/sql"
	"errors"
	"strings"
)

const nativeWorkspaceErasureRowsPerCategory = 32

// Table and key names are fixed source constants. Every part of a delete,
// including selection, rechecks the same owner. None of the referenced
// messages, rooms, other members' state, or shared tasks are selected.
var nativeErasureWorkspaceSets = [...]struct {
	table string
	owner string
	keys  string
}{
	{"native_composer_drafts", "account_id", "room_id,root_id"},
	{"native_composer_operations", "account_id", "client_id"},
	{"native_saved_state", "account_id", "message_id"},
	{"native_saved_operations", "account_id", "client_id"},
	{"native_reminders", "account_id", "id"},
	{"native_reminder_operations", "account_id", "client_id"},
	{"native_personal_tasks", "owner_id", "id"},
	{"native_personal_task_create_ops", "owner_id", "client_id"},
}

type nativeWorkspaceErasureBatch struct {
	RowsCleared    int64
	Remaining      bool
	ModerationHold bool
}

// Owner-only workspace data is a separately reviewed phase. It never
// closes rooms or unpublishes, rewrites, or removes referenced messages.
func (s *server) eraseNativeWorkspaceBatch(ctx context.Context, owner, operation string) (nativeWorkspaceErasureBatch, error) {
	var out nativeWorkspaceErasureBatch
	if !nativeCursorID.MatchString(owner) || !clientIDRE.MatchString(operation) {
		return out, errors.New("invalid workspace erasure scope")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return out, err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return out, err
	}
	var receipt string
	err = tx.QueryRowContext(ctx, `SELECT operation_id FROM native_account_deletion_requests
 WHERE owner_id=$1 AND operation_id=$2 AND processing_started_at<=clock_timestamp()
 AND processing_reviewed_at<=processing_started_at AND workspace_cleanup_reviewed_at<=clock_timestamp()
 FOR UPDATE`, owner, operation).Scan(&receipt)
	if errors.Is(err, sql.ErrNoRows) {
		return out, errors.New("workspace erasure not authorized")
	}
	if err != nil {
		return out, err
	}

	var quiet bool
	err = tx.QueryRowContext(ctx, `SELECT NOT EXISTS(SELECT 1 FROM sessions WHERE account_id=$1
 AND revoked_at IS NULL AND expires_at>clock_timestamp()) AND NOT EXISTS(SELECT 1 FROM native_scheduled_messages
 WHERE owner_id=$1 AND sent_at IS NULL AND cancelled_at IS NULL),
 (EXISTS(SELECT 1 FROM native_account_reports WHERE reported_id=$1) OR EXISTS(SELECT 1 FROM native_mask_reports WHERE reported_id=$1))`, owner).Scan(&quiet, &out.ModerationHold)
	if err != nil {
		return nativeWorkspaceErasureBatch{}, err
	}
	if !quiet {
		return nativeWorkspaceErasureBatch{}, errors.New("workspace erasure requires an isolated account")
	}

	var presence []string
	for _, set := range nativeErasureWorkspaceSets {
		presence = append(presence, "EXISTS(SELECT 1 FROM "+set.table+" WHERE "+set.owner+"=$1)")
		// A report about the account does not identify which private rows
		// might be evidence. Do not delete them until disposition is known.
		if out.ModerationHold {
			continue
		}
		q := "WITH selected AS (SELECT "+set.keys+" FROM "+set.table+" WHERE "+set.owner+
			"=$1 ORDER BY "+set.keys+" LIMIT $2 FOR UPDATE) DELETE FROM "+set.table+
			" WHERE "+set.owner+"=$1 AND ("+set.keys+") IN (SELECT "+set.keys+" FROM selected)"
		result, err := tx.ExecContext(ctx, q, owner, nativeWorkspaceErasureRowsPerCategory)
		if err != nil {
			return nativeWorkspaceErasureBatch{}, err
		}
		n, err := result.RowsAffected()
		if err != nil {
			return nativeWorkspaceErasureBatch{}, err
		}
		out.RowsCleared += n
	}
	if err = tx.QueryRowContext(ctx, "SELECT "+strings.Join(presence, " OR "), owner).Scan(&out.Remaining); err != nil {
		return nativeWorkspaceErasureBatch{}, err
	}
	if out.RowsCleared > 0 {
		if _, err = tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner); err != nil {
			return nativeWorkspaceErasureBatch{}, err
		}
	}
	if err = tx.Commit(); err != nil {
		return nativeWorkspaceErasureBatch{}, err
	}
	return out, nil
}
