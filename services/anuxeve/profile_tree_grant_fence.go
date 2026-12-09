package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"sort"
)

// A resident is the currently accepted unblocked relationship, never an outgoing request,
// follow or membership tier. Only the owner-side projection may enumerate this bounded set.
const profileTreeCurrentResidents = `SELECT peer FROM
 (SELECT high_id AS peer FROM connections WHERE low_id=$1 AND state='accepted'
  UNION ALL SELECT low_id AS peer FROM connections WHERE high_id=$1 AND state='accepted') own
 WHERE NOT EXISTS(SELECT 1 FROM blocks WHERE (blocker=$1 AND blocked=peer) OR (blocker=peer AND blocked=$1))
 AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests WHERE owner_id=peer AND processing_started_at IS NOT NULL)
 ORDER BY peer COLLATE "C" LIMIT 32`

func treeGrantSet(ids []string) string {
	v := append([]string{}, ids...)
	sort.Strings(v)
	b, _ := json.Marshal(v) // strings only; never returned to the client
	return string(b)
}

// Projection can take longer than a connection removal or privacy change. A second, fresh
// snapshot rejects the WHOLE stale frame, not just its disappearing marks. No departure
// event, identifying detail, previous perch or cached shape is returned on access loss.
func profileTreeConfirmGrants(ctx context.Context, db *sql.DB, viewer, subject, session string, nonce []byte, stories, peers []string) error {
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	query := `SELECT EXISTS(SELECT 1 FROM sessions se,profile_tree_v1.display_grant g,profile_tree_v1.clock c
 WHERE se.account_id=$1 AND se.token_hash=$3 AND se.revoked_at IS NULL AND se.expires_at>clock_timestamp()
 AND g.owner=$2 AND g.render_nonce=$4 AND c.singleton AND c.enabled
 AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests WHERE owner_id IN($1,$2) AND processing_started_at IS NOT NULL))
 AND (SELECT coalesce(jsonb_agg(v.id ORDER BY v.id COLLATE "C"),'[]'::jsonb) FROM
 (SELECT s.id FROM stories s WHERE s.author_id=$2 AND ` + storyAllowed + ` ORDER BY s.created_at DESC,s.id COLLATE "C" LIMIT 32) v)=$5::jsonb`
	args := []any{viewer, subject, session, nonce, treeGrantSet(stories)}
	if viewer != subject {
		if err = profileTreeEnterVisitor(ctx, tx); err != nil {
			return err
		}
		query += ` AND EXISTS(SELECT 1 FROM profile_expression WHERE account_id=$2 AND coalesce(scene_visibility,visibility)='connections')
 AND EXISTS(SELECT 1 FROM connections WHERE state='accepted' AND ((low_id=$1 AND high_id=$2) OR (low_id=$2 AND high_id=$1)))
 AND NOT EXISTS(SELECT 1 FROM blocks WHERE (blocker=$1 AND blocked=$2) OR (blocker=$2 AND blocked=$1))`
	} else {
		query += ` AND (SELECT coalesce(jsonb_agg(r.peer ORDER BY r.peer COLLATE "C"),'[]'::jsonb) FROM (` + profileTreeCurrentResidents + `) r)=$6::jsonb`
		args = append(args, treeGrantSet(peers))
	}
	var valid bool
	if err = tx.QueryRowContext(ctx, query, args...).Scan(&valid); err != nil {
		return err
	}
	if !valid {
		return fail(404, "Tree unavailable.")
	}
	return tx.Commit()
}
