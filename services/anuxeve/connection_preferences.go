package main

import (
	"context"
	"database/sql"
	"math"
	"net/http"
)

type connectionPreferences struct {
	OwnerID      string `json:"ownerId"`
	Preferred    string `json:"preferredSignal"`
	Revision     int64  `json:"revision"`
	AcceptsSpark bool   `json:"acceptsSpark"`
	AcceptsFlare bool   `json:"acceptsFlare"`
	Limit        int32  `json:"connectionLimit"`
}

func readConnectionPreferences(ctx context.Context, tx *sql.Tx, owner string) (connectionPreferences, error) {
	value := connectionPreferences{OwnerID: owner}
	err := tx.QueryRowContext(ctx, "SELECT preferred_connection_signal,connection_signal_revision,accepts_spark_requests,accepts_flare_requests,connection_limit FROM accounts WHERE id=$1", owner).Scan(&value.Preferred, &value.Revision, &value.AcceptsSpark, &value.AcceptsFlare, &value.Limit)
	return value, err
}

type connectionPreferencePatch struct {
	Preferred    *string `json:"preferredSignal"`
	AcceptsSpark *bool   `json:"acceptsSpark"`
	AcceptsFlare *bool   `json:"acceptsFlare"`
	Limit        *int32  `json:"connectionLimit"`
	Revision     *int64  `json:"revision"`
	Operation string `json:"operationId,omitempty"`
}

func changeConnectionPreference(current connectionPreferences, preferred string, prior int64) (connectionPreferences, bool, error) {
	return applyConnectionPreferencePatch(current, connectionPreferencePatch{Preferred: &preferred, Revision: &prior})
}

// Matching retries do not advance the revision. A stale write with different
// values must not override a newer choice from another signed-in device.
func applyConnectionPreferencePatch(current connectionPreferences, patch connectionPreferencePatch) (connectionPreferences, bool, error) {
	if patch.Revision == nil || *patch.Revision < 0 ||
		patch.Preferred == nil && patch.AcceptsSpark == nil && patch.AcceptsFlare == nil && patch.Limit == nil ||
		patch.Limit != nil && *patch.Limit < 0 ||
		patch.Preferred != nil && !oneOf(*patch.Preferred, "spark", "flare") {
		return current, false, fail(400, "Choose a valid connection preference.")
	}
	prior := *patch.Revision
	if prior > current.Revision {
		return current, false, fail(409, "Connection preferences changed. Refresh and retry.")
	}
	next := current
	if patch.Preferred != nil {
		next.Preferred = *patch.Preferred
	}
	if patch.AcceptsSpark != nil {
		next.AcceptsSpark = *patch.AcceptsSpark
	}
	if patch.AcceptsFlare != nil {
		next.AcceptsFlare = *patch.AcceptsFlare
	}
	if patch.Limit != nil {
		next.Limit = *patch.Limit
	}
	if next == current {
		return current, false, nil
	}
	if prior != current.Revision || current.Revision == math.MaxInt64 {
		return current, false, fail(409, "Connection preferences changed. Refresh and retry.")
	}
	next.Revision++
	return next, true, nil
}

func (p connectionPreferences) allowsNewRequest(action string) bool {
	switch action {
	case "spark":
		return p.AcceptsSpark
	case "flare":
		return p.AcceptsFlare
	default:
		return true
	}
}

func (s *server) getConnectionPreferences(w http.ResponseWriter, r *http.Request) error {
	return s.connectionPreferences(w, r, false)
}
func (s *server) setConnectionPreferences(w http.ResponseWriter, r *http.Request) error {
	return s.connectionPreferences(w, r, true)
}
func (s *server) connectionPreferences(w http.ResponseWriter, r *http.Request, write bool) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if err = connectionOwner(r, owner); err != nil { return err }
	var input connectionPreferencePatch
	if write {
		if err = decode(w, r, &input); err != nil {
			return err
		}
	}

	ctx := r.Context()
	var options *sql.TxOptions
	if !write {
		options = &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead}
	}
	tx, err := s.db.BeginTx(ctx, options)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if write {
		if err = lockAccounts(ctx, tx, owner); err != nil {
			return err
		}
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	value, err := readConnectionPreferences(ctx, tx, owner)
	if err != nil {
		return err
	}
	op,err:=readConnectionPreferenceOperation(ctx,tx,owner,value);if err!=nil{return err}
	if write {
		if input.Operation!=""&&!connectionOperationID.MatchString(input.Operation){return fail(400,"Invalid preference operation.")}
		replay:=input.Operation!=""&&op!=nil&&op.Operation==input.Operation
		next,changed:=value,false
		if replay {
			if !op.matches(input){return fail(409,"This preference operation has different instructions.")}
		}else{
			if input.Operation!=""&&(input.Revision==nil||*input.Revision!=value.Revision){
				return fail(409,"Connection preferences changed. Review the current settings.")
			}
			next,changed,err=applyConnectionPreferencePatch(value,input)
			if err!=nil{return err}
		}
		if changed {
			if _, err = tx.ExecContext(ctx, "UPDATE accounts SET preferred_connection_signal=$2,connection_signal_revision=$3,accepts_spark_requests=$4,accepts_flare_requests=$5,connection_limit=$6 WHERE id=$1", owner, next.Preferred, next.Revision, next.AcceptsSpark, next.AcceptsFlare, next.Limit); err != nil {
				return err
			}
			if _, err = tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner); err != nil {
				return err
			}
		}
		if changed{op=nil}
		if input.Operation!=""&&!replay{
			id:=input.Operation;input.Operation=""
			op=&connectionPreferenceOperation{Operation:id,Requested:input,Revision:next.Revision}
			if err=writeConnectionPreferenceOperation(ctx,tx,owner,*op);err!=nil{return err}
		}
		value = next
	}

	count, err := countActiveConnections(ctx, tx, owner)
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.Header().Set("Cache-Control", "private, no-store")
	respond(w, 200, struct {
		connectionPreferences
		ActiveConnections int64 `json:"activeConnections"`
		OperationVersion int `json:"operationVersion"`
		Operation *connectionPreferenceOperation `json:"operation,omitempty"`
	}{connectionPreferences:value,ActiveConnections:count,OperationVersion:1,Operation:op})
	return nil
}
