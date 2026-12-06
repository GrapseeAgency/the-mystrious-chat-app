package main

import (
	"context"
	"database/sql"
	"errors"
	"time"
)

const nativeGroupArchiveCleanupLimit = 32

func nativeGroupArchiveStoreReady(ctx context.Context, tx *sql.Tx) (bool, error) {
	var text, audience bool
	err := tx.QueryRowContext(ctx, `SELECT to_regclass('native_group_archive_text') IS NOT NULL,
 to_regclass('native_group_archive_audience') IS NOT NULL`).Scan(&text, &audience)
	if err != nil {
		return false, err
	}
	if text != audience {
		return false, errors.New("archive cleanup schema incomplete")
	}
	return text, nil
}

// The caller holds the author's account lock, which also serializes report
// intake. An absent cutoff is only used by the reviewed account erasure.
func deleteNativeGroupArchiveTextBatch(ctx context.Context, tx *sql.Tx, owner string, cutoff *time.Time) (int64, error) {
	out, err := tx.ExecContext(ctx, `WITH selected AS (
 SELECT room_id,source_order FROM native_group_archive_text WHERE sender_id=$1
 AND ($2::timestamptz IS NULL OR retained_until<=least($2::timestamptz,statement_timestamp()))
 ORDER BY retained_until,room_id,source_order LIMIT $3 FOR UPDATE
 )
 DELETE FROM native_group_archive_text a USING selected x
 WHERE a.sender_id=$1 AND a.room_id=x.room_id AND a.source_order=x.source_order
 AND ($2::timestamptz IS NULL OR a.retained_until<=least($2::timestamptz,statement_timestamp()))`,
		owner, cutoff, nativeGroupArchiveCleanupLimit)
	if err != nil {
		return 0, err
	}
	return out.RowsAffected()
}

// Only the existing reviewed, isolated chat-erasure phase may invoke this
// helper, with the account lock and request lock held. A moderation hold
// preserves the author's evidence and keeps the phase pending.
func drainNativeGroupArchiveForErasure(ctx context.Context, tx *sql.Tx, owner string) (int64, bool, error) {
	ready, err := nativeGroupArchiveStoreReady(ctx, tx)
	if err != nil || !ready {
		return 0, false, err
	}
	hold, err := nativeProfileUnderModerationReview(ctx, tx, owner)
	if err != nil {
		return 0, false, err
	}
	var removed int64
	if !hold {
		removed, err = deleteNativeGroupArchiveTextBatch(ctx, tx, owner, nil)
		if err != nil {
			return 0, false, err
		}
		// Do not let the foreign key cascade more than the bounded text
		// batch. Remove a seat only after all of its authored rows are gone.
		result, err := tx.ExecContext(ctx, `WITH selected AS (
 SELECT a.room_id FROM native_group_archive_audience a WHERE a.account_id=$1
 AND NOT EXISTS(SELECT 1 FROM native_group_archive_text t WHERE t.room_id=a.room_id AND t.sender_id=$1)
 ORDER BY a.room_id LIMIT $2 FOR UPDATE OF a
 )
 DELETE FROM native_group_archive_audience a USING selected x WHERE a.room_id=x.room_id AND a.account_id=$1
 AND NOT EXISTS(SELECT 1 FROM native_group_archive_text t WHERE t.room_id=a.room_id AND t.sender_id=$1)`,
			owner, nativeGroupArchiveCleanupLimit)
		if err != nil {
			return 0, false, err
		}
		seats, err := result.RowsAffected()
		if err != nil {
			return 0, false, err
		}
		removed += seats
	}
	var remaining bool
	err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM native_group_archive_text WHERE sender_id=$1)
 OR EXISTS(SELECT 1 FROM native_group_archive_audience WHERE account_id=$1)`, owner).Scan(&remaining)
	return removed, remaining, err
}

// Dormant retention primitive; not a scheduled worker or public operation.
// A future reviewed caller can drain one author's expired rows at a time.
func (s *server) purgeExpiredNativeGroupArchiveBatch(ctx context.Context, owner string, cutoff time.Time) (int64, error) {
	if !nativeCursorID.MatchString(owner) || cutoff.IsZero() || cutoff.After(time.Now()) {
		return 0, errors.New("invalid archive retention scope")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return 0, err
	}
	defer tx.Rollback()
	if err := lockAccounts(ctx, tx, owner); err != nil {
		return 0, err
	}
	ready, err := nativeGroupArchiveStoreReady(ctx, tx)
	if err != nil || !ready {
		return 0, err
	}
	hold, err := nativeProfileUnderModerationReview(ctx, tx, owner)
	if err != nil || hold {
		return 0, err
	}
	removed, err := deleteNativeGroupArchiveTextBatch(ctx, tx, owner, &cutoff)
	if err != nil {
		return 0, err
	}
	if err := tx.Commit(); err != nil {
		return 0, err
	}
	return removed, nil
}
