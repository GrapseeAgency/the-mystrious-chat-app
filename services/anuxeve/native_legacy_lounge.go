package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"os"
	"strings"
	"time"
)

const legacyCommunitySQL = "coalesce((to_jsonb(c)->>'legacy_only')::boolean,false)"

func legacyLoungeConfiguredID() string {
	id := strings.TrimSpace(os.Getenv("ANUXEVE_LEGACY_LOUNGE_ID"))
	if !validCommunityID(id) {
		return ""
	}
	return id
}

type nativeLegacyLounge struct {
	ID              string `json:"id"`
	Name            string `json:"name"`
	Joined          bool   `json:"joined"`
	ReviewForMillis int64  `json:"reviewForMillis"`
}

func currentLegacyGrantDeadline(ctx context.Context, tx *sql.Tx, owner string) (time.Time, error) {
	started := time.Now()
	var millis int64
	err := tx.QueryRowContext(ctx, `SELECT COALESCE(GREATEST(0,FLOOR(EXTRACT(EPOCH FROM
 (LEAST(MAX(COALESCE(revoked_at,'infinity'::timestamptz)),statement_timestamp()+interval '25 seconds')
 -statement_timestamp()))*1000)::bigint),0)
 FROM membership_grants WHERE account_id=$1 AND kind='legacy' AND source='invitation'
 AND issued_at<=statement_timestamp() AND (revoked_at IS NULL OR revoked_at>statement_timestamp())
 HAVING count(*)>0`, owner).Scan(&millis)
	if errors.Is(err, sql.ErrNoRows) {
		return time.Time{}, nil
	}
	if err != nil || millis <= 0 {
		return time.Time{}, err
	}
	return started.Add(time.Duration(millis)*time.Millisecond), nil
}

func legacyLoungeAccessUntil(ctx context.Context, tx *sql.Tx, actor string, c community) (time.Time, error) {
	if !c.LegacyOnly || c.Premium || c.ID != legacyLoungeConfiguredID() || inStoreReviewContext(ctx) {
		return time.Time{}, nil
	}
	var ready bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_legacy_lounge_exclusions') IS NOT NULL").Scan(&ready); err != nil || !ready {
		return time.Time{}, err
	}
	deadline, err := currentLegacyGrantDeadline(ctx, tx, actor)
	if err != nil || !deadline.After(time.Now()) {
		return time.Time{}, err
	}
	if actor != c.CreatorID {
		curator, err := currentLegacyGrantDeadline(ctx, tx, c.CreatorID)
		if err != nil || !curator.After(time.Now()) {
			return time.Time{}, err
		}
		if curator.Before(deadline) {
			deadline = curator
		}
		deny, err := blocked(ctx, tx, actor, c.CreatorID)
		if err != nil || deny {
			return time.Time{}, err
		}
	}
	var excluded bool
	err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM native_legacy_lounge_exclusions WHERE community_id=$1 AND account_id=$2)", c.ID, actor).Scan(&excluded)
	if err != nil || excluded {
		return time.Time{}, err
	}
	return deadline, nil
}

func legacyLoungeCheck(ctx context.Context, tx *sql.Tx, actor string, c community) (bool, error) {
	deadline, err := legacyLoungeAccessUntil(ctx, tx, actor, c)
	return err == nil && deadline.After(time.Now()), err
}

func scanLegacyLounge(ctx context.Context, tx *sql.Tx, id, actor string, write bool) (community, error) {
	var c community
	q := "SELECT c.id,c.name,c.creator_id,c.premium," + legacyCommunitySQL +
		",COALESCE(m.state,''),COALESCE(m.role,''),COALESCE(m.revision,0) FROM communities c " +
		"LEFT JOIN community_members m ON m.community_id=c.id AND m.account_id=$2 " +
		"WHERE c.id=$1 AND c.closed_at IS NULL AND " + legacyCommunitySQL + " AND NOT c.premium"
	if write {
		q += " FOR UPDATE OF c"
	}
	err := tx.QueryRowContext(ctx, q, id, actor).Scan(&c.ID, &c.Name, &c.CreatorID, &c.Premium, &c.LegacyOnly, &c.State, &c.Role, &c.Revision)
	return c, err
}

func legacyLoungeOffer(ctx context.Context, tx *sql.Tx, actor string, m membershipView) (*nativeLegacyLounge, error) {
	id := legacyLoungeConfiguredID()
	if id == "" || m.Tier != "legacy" || inStoreReviewContext(ctx) {
		return nil, nil
	}
	c, err := scanLegacyLounge(ctx, tx, id, actor, false)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	deadline, err := legacyLoungeAccessUntil(ctx, tx, actor, c)
	millis := time.Until(deadline).Milliseconds()
	if err != nil || millis <= 0 {
		return nil, err
	}
	return &nativeLegacyLounge{ID: id, Name: c.Name, Joined: c.State == "joined", ReviewForMillis: millis}, nil
}

func (s *server) joinNativeLegacyLounge(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	actor, err := s.actor(r)
	if err != nil {
		return err
	}
	id := r.PathValue("community")
	if !validCommunityID(id) || id != legacyLoungeConfiguredID() {
		return fail(404, "Legacy Lounge unavailable.")
	}
	var body struct {
		Nonce string `json:"nonce"`
	}
	if err = decode(w, r, &body); err != nil {
		return err
	}
	if !connectionOperationID.MatchString(body.Nonce) {
		return fail(400, "Invalid join request.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, actor); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, actor); err != nil {
		return err
	}
	c, err := scanLegacyLounge(ctx, tx, id, actor, true)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Legacy Lounge unavailable.")
	}
	if err != nil {
		return err
	}
	allowed, err := legacyLoungeCheck(ctx, tx, actor, c)
	if err != nil {
		return err
	}
	if !allowed || (actor == c.CreatorID && (c.Role != "owner" || c.State != "joined")) || (actor != c.CreatorID && c.Role == "owner") {
		return fail(404, "Legacy Lounge unavailable.")
	}
	if c.State != "joined" {
		var count int
		if err = tx.QueryRowContext(ctx, "SELECT count(*) FROM community_members WHERE community_id=$1 AND state='joined'", id).Scan(&count); err != nil {
			return err
		}
		if count >= 250 {
			return fail(409, "Legacy Lounge is full.")
		}
		changed, e := tx.ExecContext(ctx, `INSERT INTO community_members(community_id,account_id,role,state,joined_at)
			VALUES($1,$2,'member','joined',now())
			ON CONFLICT(community_id,account_id) DO UPDATE SET state='joined',revision=community_members.revision+1,joined_at=now()
			WHERE community_members.role='member' AND community_members.state<>'joined'`, id, actor)
		if e != nil { return e }
		if n, e := changed.RowsAffected(); e != nil || n != 1 {
			if e != nil { return e }
			return fail(409, "Lounge membership changed. Refresh and retry.")
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"version": 1, "ownerId": actor, "communityId": id, "joined": true, "nonce": body.Nonce})
	return nil
}

func recordLegacyLoungeRemoval(ctx context.Context, tx *sql.Tx, room, account string) error {
	_, err := tx.ExecContext(ctx, `INSERT INTO native_legacy_lounge_exclusions(community_id,account_id) VALUES($1,$2)
		ON CONFLICT(community_id,account_id) DO NOTHING`, room, account)
	return err
}
