package main

import (
	"context"
	"database/sql"
	"errors"
	"sort"
)

type nativeAccountContentBatch struct {
	AvatarRemoved    bool
	MessagesRedacted int
	ThreadsRetained  int
	MessagesRemain   bool
	ArchiveRemoved   int64
	ArchiveRemains   bool
	UpdatesRedacted  int64
	UpdatesRemain    bool
}

// The row lock on the root fences new replies via anuxeve_guard_thread_reply.
// Own replies, including previously soft-deleted replies, must be scrubbed
// first. Ordinary-deleted roots are never resurrected as retained threads.
const nativeCanRetainErasedRoot = `m.native_parent_id IS NULL AND m.deleted_at IS NULL
 AND (m.expires_at IS NULL OR m.expires_at>clock_timestamp())
 AND NOT EXISTS(SELECT 1 FROM messages child WHERE child.native_parent_id=m.id
  AND (child.room_id<>m.room_id OR (child.sender_id=m.sender_id AND child.native_account_erased_at IS NULL)))
 AND EXISTS(SELECT 1 FROM messages child WHERE child.native_parent_id=m.id AND child.room_id=m.room_id
  AND child.sender_id<>m.sender_id AND child.deleted_at IS NULL
  AND (child.expires_at IS NULL OR child.expires_at>clock_timestamp()))`

// A normally expired root never fires the live delete cascade. Its
// physically remaining expired children must not stall the erasure batch.
// A child with a contradictory live expiry still requires separate review.
const nativeCanScrubWithoutRetainedRoot = `(NOT EXISTS(
 SELECT 1 FROM messages child WHERE child.native_parent_id=m.id AND child.deleted_at IS NULL
) OR (m.deleted_at IS NULL AND m.expires_at IS NOT NULL AND m.expires_at<=clock_timestamp() AND NOT EXISTS(
 SELECT 1 FROM messages child WHERE child.native_parent_id=m.id AND child.deleted_at IS NULL
  AND (child.expires_at IS NULL OR child.expires_at>clock_timestamp())
)))`

// This is a processing primitive, not an account-deletion endpoint. Intake
// never approves processing. The future coordinator must fence sign-in,
// account writes and deferred sends for the duration of all erasure phases.
func (s *server) eraseNativeAccountContentBatch(ctx context.Context, owner, operation string) (nativeAccountContentBatch, error) {
	var out nativeAccountContentBatch
	if owner == "" || !clientIDRE.MatchString(operation) {
		return nativeAccountContentBatch{}, errors.New("invalid account erasure scope")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return nativeAccountContentBatch{}, err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return nativeAccountContentBatch{}, err
	}
	// No action can be authorized simply by writing a pending receipt.
	var preservationReviewed bool
	err = tx.QueryRowContext(ctx, `SELECT coalesce(thread_preservation_reviewed_at<=clock_timestamp(),false) FROM native_account_deletion_requests
 WHERE owner_id=$1 AND operation_id=$2 AND processing_started_at<=clock_timestamp() FOR UPDATE`, owner, operation).Scan(&preservationReviewed)
	if errors.Is(err, sql.ErrNoRows) {
		return nativeAccountContentBatch{}, errors.New("account content erasure not authorized")
	}
	if err != nil {
		return nativeAccountContentBatch{}, err
	}
	var authorized bool
	err = tx.QueryRowContext(ctx, `SELECT NOT EXISTS(SELECT 1 FROM sessions WHERE account_id=$1
   AND revoked_at IS NULL AND expires_at>clock_timestamp())
 AND NOT EXISTS(SELECT 1 FROM native_scheduled_messages WHERE owner_id=$1
   AND sent_at IS NULL AND cancelled_at IS NULL)`, owner).Scan(&authorized)
	if err != nil {
		return nativeAccountContentBatch{}, err
	}
	if !authorized {
		return nativeAccountContentBatch{}, errors.New("account content erasure not authorized")
	}

	avatar, err := clearNativeErasedAvatar(ctx, tx, owner)
	if err != nil {
		return nativeAccountContentBatch{}, err
	}
	out.AvatarRemoved = avatar
	rows, err := tx.QueryContext(ctx, `SELECT m.id,m.room_id FROM messages m
 WHERE m.sender_id=$1 AND m.native_account_erased_at IS NULL
 AND (`+nativeCanScrubWithoutRetainedRoot+` OR ($2 AND `+nativeCanRetainErasedRoot+`))
 ORDER BY m.id LIMIT 64`, owner, preservationReviewed)
	if err != nil {
		return nativeAccountContentBatch{}, err
	}
	type messageTarget struct{ id, room string }
	var targets []messageTarget
	for rows.Next() {
		var target messageTarget
		if err = rows.Scan(&target.id, &target.room); err != nil {
			rows.Close()
			return nativeAccountContentBatch{}, err
		}
		targets = append(targets, target)
	}
	iterErr := rows.Err()
	rows.Close()
	if iterErr != nil {
		return nativeAccountContentBatch{}, iterErr
	}
	// Normal message writers lock the room before its rows, and message
	// triggers update the room revision. Follow the same order. A deleted
	// or moved row discovered after selection must not change the scope.
	rooms := make(map[string]bool)
	for _, target := range targets {
		rooms[target.room] = false
	}
	order := make([]string, 0, len(rooms))
	for room := range rooms {
		order = append(order, room)
	}
	sort.Strings(order)
	for _, room := range order {
		var locked string
		if err = tx.QueryRowContext(ctx, `SELECT id FROM rooms WHERE id=$1 FOR UPDATE`, room).Scan(&locked); err != nil {
			if errors.Is(err, sql.ErrNoRows) {
				delete(rooms, room)
				continue
			}
			return nativeAccountContentBatch{}, err
		}
	}
	for _, target := range targets {
		if _, exists := rooms[target.room]; !exists {
			continue
		}
		var locked string
		err = tx.QueryRowContext(ctx, `SELECT id FROM messages
 WHERE id=$1 AND sender_id=$2 AND room_id=$3 AND native_account_erased_at IS NULL FOR UPDATE`,
			target.id, owner, target.room).Scan(&locked)
		if errors.Is(err, sql.ErrNoRows) {
			continue
		}
		if err != nil {
			return nativeAccountContentBatch{}, err
		}
		var canScrubNormally, canPreserve bool
		err = tx.QueryRowContext(ctx, `SELECT `+nativeCanScrubWithoutRetainedRoot+`,($2 AND `+nativeCanRetainErasedRoot+`)
 FROM messages m WHERE m.id=$1`, target.id, preservationReviewed).Scan(&canScrubNormally, &canPreserve)
		if err != nil {
			return nativeAccountContentBatch{}, err
		}

		var proof *string
		if !canScrubNormally {
			if !canPreserve {
				continue
			}
			proof = &operation
		}
		if err = scrubNativeErasedMessage(ctx, tx, owner, target.id, proof); err != nil {
			return nativeAccountContentBatch{}, err
		}
		if proof != nil {
			out.ThreadsRetained++
		}
		rooms[target.room] = true
		out.MessagesRedacted++
	}
	for _, room := range order {
		if rooms[room] {
			if err = s.queueNativeReadPush(ctx, tx, room, ""); err != nil {
				return nativeAccountContentBatch{}, err
			}
		}
	}
	if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM messages
 WHERE sender_id=$1 AND native_account_erased_at IS NULL)`, owner).Scan(&out.MessagesRemain); err != nil {
		return nativeAccountContentBatch{}, err
	}
	out.UpdatesRedacted, out.UpdatesRemain, err = eraseAccountUpdatesBatch(ctx, tx, owner)
	if err != nil {
		return nativeAccountContentBatch{}, err
	}
	out.ArchiveRemoved, out.ArchiveRemains, err = drainNativeGroupArchiveForErasure(ctx, tx, owner)
	if err != nil {
		return nativeAccountContentBatch{}, err
	}
	if err = tx.Commit(); err != nil {
		return nativeAccountContentBatch{}, err
	}
	return out, nil
}

func clearNativeErasedAvatar(ctx context.Context, tx *sql.Tx, owner string) (bool, error) {
	hold, err := nativeProfileUnderModerationReview(ctx, tx, owner)
	if err != nil || hold {
		return false, err
	}
	result, err := tx.ExecContext(ctx, `UPDATE accounts SET
 cover_path=CASE WHEN cover_path=avatar_path THEN NULL ELSE cover_path END,
 avatar_path=NULL,revision=revision+1 WHERE id=$1 AND avatar_path IS NOT NULL`, owner)
	if err != nil {
		return false, err
	}
	n, err := result.RowsAffected()
	if err != nil {
		return false, err
	}
	// Keep a distinct cover and shared group photos outside the avatar
	// phase, but remove obsolete personal assets and cached write receipts.
	for _, query := range []string{
		`DELETE FROM profile_media p USING accounts a WHERE a.id=$1 AND p.owner_id=a.id
 AND coalesce(a.cover_path,'') NOT LIKE '/api/uploads/'||p.id||'.%'`,
		"DELETE FROM native_profile_operations WHERE account_id=$1",
	} {
		if _, err = tx.ExecContext(ctx, query, owner); err != nil {
			return false, err
		}
	}
	if n > 0 {
		if _, err = tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner); err != nil {
			return false, err
		}
	}
	return n > 0, nil
}

func scrubNativeErasedMessage(ctx context.Context, tx *sql.Tx, owner, id string, retainedOperation *string) error {
	result, err := tx.ExecContext(ctx, `UPDATE messages SET body='Deleted message',effect='none',
 deleted_at=coalesce(deleted_at,clock_timestamp()),native_account_erased_at=clock_timestamp(),
 edited_at=clock_timestamp(),revision=revision+1,file_name=NULL,media_type=NULL,media_size=NULL,
 pinned_at=NULL,pinned_by=NULL,native_kind=NULL,native_rich_payload=NULL,duration_ms=NULL,
 reply_to_id=NULL,native_view_once=false,native_viewed_at=NULL,native_viewed_by=NULL,
 native_view_grant_hash=NULL,native_view_session_hash=NULL,native_view_grant_until=NULL,
 request_digest=NULL,native_request_digest=NULL,native_retained_thread_operation=$3
 WHERE id=$1 AND sender_id=$2 AND native_account_erased_at IS NULL`, id, owner, retainedOperation)
	if err != nil {
		return err
	}
	n, err := result.RowsAffected()
	if err != nil {
		return err
	}
	if n != 1 {
		return errors.New("account erasure message changed")
	}
	// Keep Mask binding: removing it would reveal the sender's real
	// profile on a marker even though the original was anonymous.
	for _, query := range []string{
		"DELETE FROM message_media WHERE message_id=$1",
		"DELETE FROM native_push_outbox WHERE message_id=$1",
		"DELETE FROM native_message_polls WHERE message_id=$1",
		"DELETE FROM native_message_reactions WHERE message_id=$1",
		"DELETE FROM native_message_mentions WHERE message_id=$1",
	} {
		if _, err = tx.ExecContext(ctx, query, id); err != nil {
			return err
		}
	}
	// Consumed chat uploads can retain an independent payload. A
	// separate Story reference is outside this phase.
	_, err = tx.ExecContext(ctx, `UPDATE native_story_uploads SET payload=NULL
 WHERE message_id=$1 AND owner_id=$2 AND story_id IS NULL`, id, owner)
	return err
}
