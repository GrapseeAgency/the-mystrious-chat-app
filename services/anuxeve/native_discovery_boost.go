package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"time"
)

const discoverBoostDuration = 30 * time.Minute
const discoverBoostCooldown = 24 * time.Hour

type discoveryBoostState struct {
	ActiveUntil   *time.Time
	CooldownUntil *time.Time
	Revision      int64
	ClientID      *string
	Desired       *bool
}

func loadDiscoveryBoost(ctx context.Context, tx *sql.Tx, owner string) (discoveryBoostState, error) {
	var state discoveryBoostState
	err := tx.QueryRowContext(ctx, `SELECT active_until,cooldown_until,revision,client_id,desired
	 FROM native_discovery_boosts WHERE account_id=$1`, owner).
		Scan(&state.ActiveUntil, &state.CooldownUntil, &state.Revision, &state.ClientID, &state.Desired)
	if errors.Is(err, sql.ErrNoRows) {
		err = nil
	}
	return state, err
}

// The caller holds the same account lock used by boost admission.
func retireDiscoveryBoost(ctx context.Context, tx *sql.Tx, owner string, wasIneligible bool) error {
 var installed bool
 if err:=tx.QueryRowContext(ctx,"SELECT to_regclass('native_discovery_boosts') IS NOT NULL").Scan(&installed);err!=nil{return err}
 if !installed{return nil}
 _,err:=tx.ExecContext(ctx,`UPDATE native_discovery_boosts AS boost
  SET active_until=NULL, revision=revision+1, client_id=NULL, desired=NULL
  WHERE boost.account_id=$1 AND active_until>clock_timestamp() AND ($2 OR EXISTS(
   SELECT 1 FROM accounts a WHERE a.id=$1 AND (a.discovery<>'global' OR a.private_account)
  ))`,owner,wasIneligible)
 return err
}

func (s *server) nativeDiscoveryBoost(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.actor(r)
	if err != nil { return err }
	ctx := r.Context()
	write := r.Method == http.MethodPatch
	var options *sql.TxOptions
	if !write { options = &sql.TxOptions{ReadOnly:true, Isolation:sql.LevelRepeatableRead} }
	tx, err := s.db.BeginTx(ctx, options)
	if err != nil { return err }
	defer tx.Rollback()
	if write {
		if err = lockAccounts(ctx, tx, owner); err != nil { return err }
	}
	if err = validSession(ctx, tx, r, owner); err != nil { return err }
	var eligible, storageAvailable bool
	var discoveryRevision int64
	var now time.Time
	if err = tx.QueryRowContext(ctx, `SELECT discovery='global' AND NOT private_account,
	  to_regclass('native_discovery_boosts') IS NOT NULL, clock_timestamp(), discovery_revision FROM accounts WHERE id=$1`, owner).
		Scan(&eligible, &storageAvailable, &now, &discoveryRevision); err != nil { return err }
	if !storageAvailable { return fail(404, "Worldwide boost unavailable.") }
	state, err := loadDiscoveryBoost(ctx, tx, owner)
	if err != nil { return err }
	var operation any
	if write {
		var input struct {
			Owner string `json:"userId"`
			ClientID string `json:"clientId"`
			Revision *int64 `json:"expectedRevision"`
			DiscoveryRevision *int64 `json:"expectedDiscoveryRevision"`
			Active *bool `json:"active"`
		}
		if err = decode(w, r, &input); err != nil { return err }
		if input.Owner != owner { return fail(403, "Account mismatch.") }
		if !clientIDRE.MatchString(input.ClientID) || input.Revision == nil || *input.Revision < 0 || input.Active == nil {
			return fail(400, "A boost choice and its current revision are required.")
		}
		if input.DiscoveryRevision != nil && *input.DiscoveryRevision != discoveryRevision {
			return fail(409, "Discovery settings changed. Review Worldwide boost again.")
		}
		if *input.Active && !eligible { return fail(403, "Enable Worldwide discovery to start a boost.") }
		if state.ClientID != nil && *state.ClientID == input.ClientID {
			if state.Desired == nil || *state.Desired != *input.Active { return fail(409, "This boost operation has different instructions.") }
		} else {
			if *input.Revision != state.Revision { return fail(409, "The boost changed. Refresh and try again.") }
			active := state.ActiveUntil != nil && state.ActiveUntil.After(now)
			if *input.Active && !active {
				if state.CooldownUntil != nil && state.CooldownUntil.After(now) { return fail(409, "Your next free boost isn’t available yet.") }
				until, next := now.Add(discoverBoostDuration), now.Add(discoverBoostCooldown)
				state.ActiveUntil, state.CooldownUntil = &until, &next
			} else if !*input.Active && active {
				state.ActiveUntil = &now
			}
			state.Revision++
			if _, err = tx.ExecContext(ctx, `INSERT INTO native_discovery_boosts(account_id,active_until,cooldown_until,revision,client_id,desired)
			 VALUES($1,$2,$3,$4,$5,$6) ON CONFLICT(account_id) DO UPDATE SET active_until=excluded.active_until,
			 cooldown_until=excluded.cooldown_until,revision=excluded.revision,client_id=excluded.client_id,desired=excluded.desired`,
				owner, state.ActiveUntil, state.CooldownUntil, state.Revision, input.ClientID, *input.Active); err != nil { return err }
		}
		operation = input.ClientID
	}
	active := eligible && state.ActiveUntil != nil && state.ActiveUntil.After(now)
	var until any
	if active { until = state.ActiveUntil }
	if err = tx.Commit(); err != nil { return err }
	w.Header().Set("Cache-Control", "private, no-store")
	respond(w, 200, map[string]any{"boostVersion":1,"ownerId":owner,"eligible":eligible,"active":active,"revision":state.Revision,
		"discoveryRevision":discoveryRevision,"activeUntil":until,"nextAvailableAt":state.CooldownUntil,"serverTime":now,"clientId":operation})
	return nil
}

// Keep this list separate from directory keysets. Expiry never moves a
// normal page cursor and no account is retained after leaving Worldwide.
type discoverySpotlight struct {
	person      user
	remainingMs int64
}

func discoverSpotlights(ctx context.Context, tx *sql.Tx, owner string) ([]discoverySpotlight, error) {
	out := []discoverySpotlight{}
	var available bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_discovery_boosts') IS NOT NULL").Scan(&available); err != nil {
		return nil, err
	}
	if !available { return out, nil }
	rows, err := tx.QueryContext(ctx, "SELECT "+userColumns+`, floor(EXTRACT(EPOCH FROM (d.active_until-clock_timestamp()))*1000)::bigint
	 FROM native_discovery_boosts d JOIN accounts a ON a.id=d.account_id
	 WHERE a.discovery='global' AND NOT a.private_account AND a.id<>$1 AND d.active_until>clock_timestamp()
	   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id))
	 ORDER BY d.active_until DESC,a.id COLLATE "C" LIMIT 6`, owner)
	if err != nil { return nil, err }
	defer rows.Close()
	for rows.Next() {
		var item discoverySpotlight
		if e := rows.Scan(append(userScanDest(&item.person), &item.remainingMs)...); e != nil { return nil, e }
		item.person.Bio = item.person.About
		out = append(out, item)
	}
	return out, rows.Err()
}
