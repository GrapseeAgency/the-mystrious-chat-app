package main

import (
	"context"
	"database/sql"
)

// Check after the pair transition is validated, but before writing it. Both
// accounts are locked by the caller, so parallel accepts, removals and limit
// edits involving either account cannot race this check.
func checkConnectionCapacity(ctx context.Context, tx *sql.Tx, actor, peer string) error {
	for _, id := range []string{actor, peer} {
		ok, err := hasConnectionCapacity(ctx, tx, id)
		if err != nil {
			return err
		}
		if !ok && id == actor {
			return fail(409, "Your connection limit has been reached. Change it in Settings or remove a connection.")
		}
		if !ok {
			return fail(409, "This connection cannot be accepted right now.")
		}
	}
	return nil
}

func hasConnectionCapacity(ctx context.Context, tx *sql.Tx, id string) (bool, error) {
	var limit int32
	if err := tx.QueryRowContext(ctx, "SELECT connection_limit FROM accounts WHERE id=$1", id).Scan(&limit); err != nil {
		return false, err
	}
	if limit == 0 {
		return true, nil
	}
	var full bool
	err := tx.QueryRowContext(ctx, connectionCapacityQuery, id, limit-1).Scan(&full)
	return !full, err
}

const connectionCapacityQuery = `SELECT EXISTS(
 SELECT 1 FROM (
  SELECT high_id AS peer FROM connections WHERE low_id=$1 AND state='accepted'
  UNION ALL
  SELECT low_id AS peer FROM connections WHERE high_id=$1 AND state='accepted'
 ) active WHERE NOT EXISTS(
  SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=active.peer) OR (b.blocker=active.peer AND b.blocked=$1)
 ) LIMIT 1 OFFSET $2
)`
