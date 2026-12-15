package main

import (
	"context"
	"database/sql"
	"errors"
)

const nativePublicErasureBatchLimit = 32

type nativePublicErasureBatch struct {
	PublicPostsScrubbed int64
	PublicPostsHidden   int64
	StoriesScrubbed     int64
	DraftUploadsCleared int64
	PublicPostsRemain   bool
	StoriesRemain       bool
	ModerationHold      bool
}

// Deliberately not called by intake or any worker. Explicit publication
// review belongs to the exact processing request and must take the retention
// policy into account, in addition to the original request approval.
func (s *server) eraseNativePublicContentBatch(ctx context.Context, owner, operation string) (nativePublicErasureBatch, error) {
	var out nativePublicErasureBatch
	if !nativeCursorID.MatchString(owner) || !clientIDRE.MatchString(operation) {
		return out, errors.New("invalid publication erasure scope")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return out, err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return out, err
	}
	var reviewed string
	err = tx.QueryRowContext(ctx, `SELECT operation_id FROM native_account_deletion_requests
 WHERE owner_id=$1 AND operation_id=$2 AND processing_started_at<=clock_timestamp()
 AND processing_reviewed_at<=processing_started_at AND publication_cleanup_reviewed_at<=clock_timestamp()
 FOR UPDATE`, owner, operation).Scan(&reviewed)
	if errors.Is(err, sql.ErrNoRows) {
		return out, errors.New("publication erasure not authorized")
	}
	if err != nil {
		return out, err
	}
	var quiet bool
	err = tx.QueryRowContext(ctx, `SELECT NOT EXISTS(
 SELECT 1 FROM sessions WHERE account_id=$1 AND revoked_at IS NULL AND expires_at>clock_timestamp()
 ) AND NOT EXISTS(
 SELECT 1 FROM native_scheduled_messages WHERE owner_id=$1 AND sent_at IS NULL AND cancelled_at IS NULL
 ), (EXISTS(SELECT 1 FROM native_account_reports WHERE reported_id=$1) OR EXISTS(SELECT 1 FROM native_mask_reports WHERE reported_id=$1))`,
		owner).Scan(&quiet, &out.ModerationHold)
	if err != nil {
		return nativePublicErasureBatch{}, err
	}
	if !quiet {
		return nativePublicErasureBatch{}, errors.New("publication erasure requires an isolated account")
	}

	if err = scrubNativeOwnedGlobalPosts(ctx, tx, owner, &out); err != nil {
		return nativePublicErasureBatch{}, err
	}

	// Account-level reports may cite a Story or a draft without a reliable
	// per-asset binding. Don't expire those rows here: the normal expiry
	// sweeper would remove the evidence along with public access.
	if !out.ModerationHold {
		if err = scrubNativeOwnedStories(ctx, tx, owner, &out); err != nil {
			return nativePublicErasureBatch{}, err
		}
	}
	err = tx.QueryRowContext(ctx, `SELECT EXISTS(
 SELECT 1 FROM global_messages WHERE author_id=$1 AND
  (native_account_erased_at IS NULL OR hidden_at IS NULL OR body IS DISTINCT FROM 'Deleted message')
 ), EXISTS(
 SELECT 1 FROM stories s WHERE s.author_id=$1 AND
  (s.native_account_erased_at IS NULL OR s.expires_at>clock_timestamp() OR s.caption<>' ' OR
   EXISTS(SELECT 1 FROM story_media m WHERE m.story_id=s.id))
 ) OR EXISTS(
 SELECT 1 FROM native_story_uploads WHERE owner_id=$1 AND message_id IS NULL AND payload IS NOT NULL
 )`, owner).Scan(&out.PublicPostsRemain, &out.StoriesRemain)
	if err != nil {
		return nativePublicErasureBatch{}, err
	}
	if err := tx.Commit(); err != nil {
		return nativePublicErasureBatch{}, err
	}
	return out, nil
}

func scrubNativeOwnedGlobalPosts(ctx context.Context, tx *sql.Tx, owner string, out *nativePublicErasureBatch) error {
	rows, err := tx.QueryContext(ctx, `SELECT m.id FROM global_messages m
 WHERE m.author_id=$1 AND m.native_account_erased_at IS NULL AND
 (m.hidden_at IS NULL OR (NOT $2 AND NOT EXISTS(SELECT 1 FROM global_reports r WHERE r.message_id=m.id)))
 ORDER BY m.id LIMIT $3 FOR UPDATE OF m`, owner, out.ModerationHold, nativePublicErasureBatchLimit)
	if err != nil {
		return err
	}
	posts, err := readNativeErasureIDs(rows)
	if err != nil {
		return err
	}
	for _, id := range posts {
		// Global reporting takes a share lock on a visible target. Check
		// evidence *after* acquiring the conflicting row lock, using a
		// fresh statement snapshot.
		var hasReport bool
		err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM global_reports WHERE message_id=$1)`, id).Scan(&hasReport)
		if err != nil {
			return err
		}
		var res sql.Result
		if hasReport || out.ModerationHold {
			res, err = tx.ExecContext(ctx, `UPDATE global_messages SET hidden_at=clock_timestamp()
 WHERE id=$1 AND author_id=$2 AND hidden_at IS NULL AND native_account_erased_at IS NULL`, id, owner)
		} else {
			res, err = tx.ExecContext(ctx, `UPDATE global_messages SET
 hidden_at=coalesce(hidden_at,clock_timestamp()), body='Deleted message', native_account_erased_at=clock_timestamp()
 WHERE id=$1 AND author_id=$2 AND native_account_erased_at IS NULL
 AND NOT EXISTS(SELECT 1 FROM global_reports WHERE message_id=$1)`, id, owner)
		}
		if err != nil {
			return err
		}
		n, err := res.RowsAffected()
		if err != nil {
			return err
		}
		if hasReport || out.ModerationHold {
			out.PublicPostsHidden += n
		} else {
			out.PublicPostsScrubbed += n
		}
	}
	return nil
}

func scrubNativeOwnedStories(ctx context.Context, tx *sql.Tx, owner string, out *nativePublicErasureBatch) error {
	rows, err := tx.QueryContext(ctx, `WITH selected AS (
 SELECT id FROM stories WHERE author_id=$1 AND native_account_erased_at IS NULL
 ORDER BY id LIMIT $2 FOR UPDATE
 ) UPDATE stories s SET expires_at=least(s.expires_at,statement_timestamp()), visibility='private',
 caption=' ', background='dawn', music='none', sticker='none', visual_filter='original',
 media_type=NULL, media_size=NULL, native_account_erased_at=statement_timestamp()
 FROM selected WHERE s.id=selected.id AND s.author_id=$1
 RETURNING s.id`, owner, nativePublicErasureBatchLimit)
	if err != nil {
		return err
	}
	stories, err := readNativeErasureIDs(rows)
	if err != nil {
		return err
	}
	for _, id := range stories {
		if _, err = tx.ExecContext(ctx, `DELETE FROM story_media m USING stories s
 WHERE m.story_id=s.id AND s.id=$1 AND s.author_id=$2 AND s.native_account_erased_at IS NOT NULL`, id, owner); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, `UPDATE native_story_uploads SET payload=NULL
 WHERE story_id=$1 AND owner_id=$2 AND message_id IS NULL AND payload IS NOT NULL`, id, owner); err != nil {
			return err
		}
	}
	out.StoriesScrubbed = int64(len(stories))
	res, err := tx.ExecContext(ctx, `WITH selected AS (
 SELECT id FROM native_story_uploads WHERE owner_id=$1 AND story_id IS NULL
 AND message_id IS NULL AND payload IS NOT NULL ORDER BY id LIMIT $2 FOR UPDATE
 ) UPDATE native_story_uploads u SET payload=NULL FROM selected
 WHERE u.id=selected.id AND u.owner_id=$1 AND u.story_id IS NULL AND u.message_id IS NULL`,
		owner, nativePublicErasureBatchLimit)
	if err != nil {
		return err
	}
	out.DraftUploadsCleared, err = res.RowsAffected()
	return err
}

func readNativeErasureIDs(rows *sql.Rows) ([]string, error) {
	defer rows.Close()
	var ids []string
	for rows.Next() {
		var id string
		if err := rows.Scan(&id); err != nil {
			return nil, err
		}
		ids = append(ids, id)
	}
	return ids, rows.Err()
}
