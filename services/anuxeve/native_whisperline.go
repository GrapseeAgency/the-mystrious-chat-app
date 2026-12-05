package main

import (
	"context"
	"database/sql"
	"errors"
)

const whisperlineEffect = "whisperline"

// A new Whisperline send is permitted only between the two people in an
// active direct room. The caller already holds the room and account-pair locks
// via lockRoom, so an incoming preference change cannot race this decision.
// The default applies only when no preference was set, not for malformed
// stored values. Do not reapply a later preference to an acknowledged retry.
func allowWhisperlineSend(ctx context.Context, tx *sql.Tx, room, owner string) error {
	var allowed bool
	err := tx.QueryRowContext(ctx, `
		SELECT coalesce(
			(SELECT CASE
			  WHEN NOT (extras ? 'allowWhisperline') THEN true
			  WHEN jsonb_typeof(extras->'allowWhisperline') = 'boolean'
			    THEN (extras->>'allowWhisperline')::boolean
			  ELSE false END
			 FROM native_settings WHERE account_id=CASE
			   WHEN r.low_id=$2 THEN r.high_id ELSE r.low_id END), true)
		FROM rooms r
		WHERE r.id=$1 AND r.group_name IS NULL AND r.retired_at IS NULL
		  AND ($2=r.low_id OR $2=r.high_id)`, room, owner).Scan(&allowed)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(400, "Whisperline is for private chats only.")
	}
	if err != nil {
		return err
	}
	if !allowed {
		return fail(403, "Whisperline is unavailable in this conversation.")
	}
	return nil
}
