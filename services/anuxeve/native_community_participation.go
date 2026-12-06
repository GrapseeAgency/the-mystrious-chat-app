package main

import (
	"context"
	"database/sql"
	"unicode/utf8"
)

const maxCommunityParticipationAwardsPerDay = 8

func communityParticipationMultiplier(m membershipView) int {
	if oneOf(m.Tier, "elite", "legacy") {
		return 2
	}
	return 1
}

func communityParticipationReady(ctx context.Context, tx *sql.Tx) (bool, error) {
	if inStoreReviewContext(ctx) {
		return false, nil
	}
	var ready bool
	err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_community_participation') IS NOT NULL").Scan(&ready)
	return ready, err
}

// The caller owns the original signed send and account/community locks.
// A fresh meaningful message can earn the day's participation credit in one
// inhabited community. No wallet balance, spendable credit or leaderboard is
// touched, and duplicate API sends never re-award it.
func recordCommunityParticipation(ctx context.Context, tx *sql.Tx, owner, room, message, body string) error {
	if utf8.RuneCountInString(body) < 12 {
		return nil
	}
	ready, err := communityParticipationReady(ctx, tx)
	if err != nil || !ready {
		return err
	}
	var enough bool
	if err := tx.QueryRowContext(ctx, `SELECT EXISTS(
		SELECT 1 FROM community_members m WHERE m.community_id=$1 AND m.account_id<>$2 AND m.state='joined'
		AND NOT EXISTS(SELECT 1 FROM blocks b WHERE
			(b.blocker=$2 AND b.blocked=m.account_id) OR (b.blocker=m.account_id AND b.blocked=$2))
	)`, room, owner).Scan(&enough); err != nil || !enough {
		return err
	}
	membership, err := membershipAt(ctx, tx, owner)
	if err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `
		WITH current_day AS (SELECT (clock_timestamp() AT TIME ZONE 'UTC')::date AS day)
		INSERT INTO native_community_participation(account_id,community_id,earning_day,message_id,units)
		SELECT $1,$2,d.day,$3,$4 FROM current_day d
		WHERE (SELECT COUNT(*) FROM native_community_participation a
			WHERE a.account_id=$1 AND a.earning_day=d.day)<$5
		ON CONFLICT DO NOTHING`, owner, room, message, communityParticipationMultiplier(membership),
		maxCommunityParticipationAwardsPerDay)
	return err
}

func ownCommunityParticipation(ctx context.Context, tx *sql.Tx, owner string, membership membershipView) (any, error) {
	ready, err := communityParticipationReady(ctx, tx)
	if err != nil || !ready {
		return nil, err
	}
	var total, today int64
	err = tx.QueryRowContext(ctx, `SELECT COALESCE(SUM(units),0),
		COALESCE(SUM(units) FILTER (WHERE earning_day=(clock_timestamp() AT TIME ZONE 'UTC')::date),0)
		FROM native_community_participation WHERE account_id=$1`, owner).Scan(&total, &today)
	if err != nil {
		return nil, err
	}
	return map[string]any{
		"total": total, "today": today, "multiplier": communityParticipationMultiplier(membership),
		"dailyAwardLimit": maxCommunityParticipationAwardsPerDay,
	}, nil
}
