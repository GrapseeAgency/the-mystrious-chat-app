package main

import (
	"context"
	"database/sql"
	"errors"
)

const updatesFallbackVersion = "fallback-v3"

const updatesFallbackRows = `
WITH network AS (
 SELECT sub.id,sub.seq,1 AS network FROM update_follows f CROSS JOIN LATERAL (
  SELECT p.id,p.seq FROM update_posts p WHERE p.author_id=f.author_id AND p.kind<>'reply'
  AND p.deleted_at IS NULL AND p.held_at IS NULL AND ` + updatesFeedEligible + ` ORDER BY p.seq DESC LIMIT 4
 ) sub WHERE f.viewer_id=$1 ORDER BY sub.seq DESC LIMIT 60
), recent AS (
 SELECT p.id,p.seq,0 AS network FROM update_posts p JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
 WHERE p.audience='public' AND p.kind='post' AND p.deleted_at IS NULL AND p.held_at IS NULL
 AND p.created_at>now()-interval '14 days' AND ` + updatesDiscoveryEligible + ` ORDER BY p.seq DESC LIMIT 100
), picked AS (
 SELECT id,max(network) AS network FROM (SELECT * FROM network UNION ALL SELECT * FROM recent) x GROUP BY id
) SELECT p.id,p.author_id,coalesce(o.author_id,p.author_id),p.seq,
 CASE WHEN p.kind='repost' THEN p.original_id ELSE p.id END,
 CASE WHEN char_length(coalesce(o.body,p.body))>=60 THEN md5(trim(regexp_replace(lower(coalesce(o.body,p.body)),'[[:space:]]+',' ','g'))) ELSE '' END,
 '[]'::jsonb,false,
 ((5+picked.network*2)*exp(-greatest(0,extract(epoch FROM (now()-p.created_at)))/259200.0))::double precision,'[]'::jsonb
 FROM picked JOIN update_posts p ON p.id=picked.id LEFT JOIN update_posts o ON o.id=p.original_id AND p.kind='repost'
 WHERE ` + updatesSnapshotEligible

func updatesSQLTimeout(err error) bool {
	var pg interface{ SQLState() string }
	return errors.As(err, &pg) && pg.SQLState() == "57014"
}

func updatesCandidateBudget(ctx context.Context, tx *sql.Tx, prior string) (bool, error) {
	// Respect a stricter operator budget rather than silently overriding it.
	var current float64
	if err := tx.QueryRowContext(ctx, `SELECT extract(epoch FROM $1::interval)*1000`, prior).Scan(&current); err != nil {
		return false, err
	}
	return current == 0 || current > 850, nil
}
func loadUpdatesCandidatesAvailable(ctx context.Context, tx *sql.Tx, owner, semantic string, graph bool) ([]updatesCandidate, string, error) {
	var previous string
	if err := tx.QueryRowContext(ctx, "SELECT current_setting('statement_timeout')").Scan(&previous); err != nil {
		return nil, "", err
	}
	set, err := updatesCandidateBudget(ctx, tx, previous)
	if err != nil {
		return nil, "", err
	}
	if _, err = tx.ExecContext(ctx, "SAVEPOINT updates_rank_budget"); err != nil {
		return nil, "", err
	}
	if set {
		if _, err = tx.ExecContext(ctx, "SET LOCAL statement_timeout='850ms'"); err != nil {
			return nil, "", err
		}
	}
	rows, err := loadUpdatesCandidates(ctx, tx, owner, semantic, graph)
	if err == nil {
		if _, err = tx.ExecContext(ctx, "RELEASE SAVEPOINT updates_rank_budget"); err != nil {
			return nil, "", err
		}
		if set {
			if _, err = tx.ExecContext(ctx, "SELECT set_config('statement_timeout',$1,true)", previous); err != nil {
				return nil, "", err
			}
		}
		return rows, updatesRankVersion, nil
	}
	if ctx.Err() != nil || !updatesSQLTimeout(err) {
		return nil, "", err
	}
	if _, err = tx.ExecContext(ctx, "ROLLBACK TO SAVEPOINT updates_rank_budget"); err != nil {
		return nil, "", err
	}
	if _, err = tx.ExecContext(ctx, "RELEASE SAVEPOINT updates_rank_budget"); err != nil {
		return nil, "", err
	}
	if _, err = tx.ExecContext(ctx, "SAVEPOINT updates_rank_fallback"); err != nil {
		return nil, "", err
	}
	if set {
		if _, err = tx.ExecContext(ctx, "SET LOCAL statement_timeout='300ms'"); err != nil {
			return nil, "", err
		}
	}
	dbRows, err := tx.QueryContext(ctx, updatesFallbackRows, owner)
	if err != nil {
		return nil, "", err
	}
	rows, err = scanUpdatesCandidates(dbRows)
	if err != nil {
		return nil, "", err
	}
	if _, err = tx.ExecContext(ctx, "RELEASE SAVEPOINT updates_rank_fallback"); err != nil {
		return nil, "", err
	}
	if set {
		if _, err = tx.ExecContext(ctx, "SELECT set_config('statement_timeout',$1,true)", previous); err != nil {
			return nil, "", err
		}
	}
	return rows, updatesFallbackVersion, nil
}
