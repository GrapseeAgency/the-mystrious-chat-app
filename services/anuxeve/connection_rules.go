package main

import (
	"context"
	"database/sql"
	"errors"
	"math"
	"net/http"
)

type connectionRule struct {
	Signal   string `json:"signal"`
	Revision int64  `json:"revision"`
}

func readConnectionRule(ctx context.Context, tx *sql.Tx, owner, peer string) (connectionRule, error) {
	var rule connectionRule
	err := tx.QueryRowContext(ctx, `SELECT signal,revision FROM connection_accept_rules WHERE owner_id=$1 AND peer_id=$2`,
		owner, peer).Scan(&rule.Signal, &rule.Revision)
	if errors.Is(err, sql.ErrNoRows) {
		return connectionRule{Signal: "off"}, nil
	}
	return rule, err
}

func (rule connectionRule) accepts(signal string) bool {
	return oneOf(signal, "spark", "flare") && rule.Signal == signal
}

func updateConnectionRule(current connectionRule, signal string, prior int64, relation string) (connectionRule, bool, error) {
	if prior < 0 || !oneOf(signal, "off", "spark", "flare") {
		return current, false, fail(400, "Choose a valid auto-accept rule.")
	}
	if prior <= current.Revision && current.Signal == signal {
		return current, false, nil
	}
	if prior != current.Revision || prior == math.MaxInt64 {
		return current, false, fail(409, "Auto-accept changed. Refresh and retry.")
	}
	if signal != "off" && relation != "none" {
		return current, false, fail(409, "Auto-accept can only be set for a future request.")
	}
	return connectionRule{Signal: signal, Revision: prior + 1}, true, nil
}

func (s *server) setConnectionRule(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if err = connectionOwner(r, owner); err != nil { return err }
	peer := r.PathValue("peer")
	low, high, err := pair(owner, peer)
	if err != nil {
		return err
	}
	var input struct {
		Signal   string `json:"signal"`
		Revision *int64 `json:"revision"`
		Operation string `json:"operationId,omitempty"`
	}
	if err = decode(w, r, &input); err != nil {
		return err
	}
	if input.Revision == nil || (input.Operation!="" && !connectionOperationID.MatchString(input.Operation)) {
		return fail(400, "Choose a valid auto-accept rule.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, low, high); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	denied, err := blocked(ctx, tx, owner, peer)
	if err != nil {
		return err
	}
	if denied {
		return fail(404, "Connection unavailable.")
	}
	relation, err := getConnection(ctx, tx, low, high)
	if err != nil {
		return err
	}
	current, err := readConnectionRule(ctx, tx, owner, peer)
	if err != nil {
		return err
	}
	op,err:=readConnectionRuleOperation(ctx,tx,owner,peer,current);if err!=nil{return err}
	replay:=input.Operation!=""&&op!=nil&&op.Operation==input.Operation
	next,changed:=current,false
	if replay{
		if op.Reviewed!=*input.Revision||op.Signal!=input.Signal{return fail(409,"This auto-accept operation has different instructions.")}
	}else{
		if input.Operation!=""&&*input.Revision!=current.Revision{return fail(409,"Auto-accept changed. Review the current rule.")}
		next,changed,err=updateConnectionRule(current,input.Signal,*input.Revision,relation.State)
		if err!=nil{return err}
	}
	if changed {
		if _, err = tx.ExecContext(ctx, `INSERT INTO connection_accept_rules(owner_id,peer_id,signal,revision)
			VALUES($1,$2,$3,$4) ON CONFLICT(owner_id,peer_id) DO UPDATE SET signal=excluded.signal,revision=excluded.revision`,
			owner, peer, next.Signal, next.Revision); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO account_events(account_id) VALUES($1)`, owner); err != nil {
			return err
		}
	}
	if changed{op=nil}
	if input.Operation!=""&&!replay{
		op=&connectionRuleOperation{Operation:input.Operation,Reviewed:*input.Revision,Revision:next.Revision,Signal:next.Signal}
		if err=writeConnectionRuleOperation(ctx,tx,owner,peer,*op);err!=nil{return err}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.Header().Set("Cache-Control", "private, no-store")
	respond(w, http.StatusOK, map[string]any{"ownerId": owner, "peerId": peer, "rule": connectionRulePayload(next,op)})
	return nil
}

func mayAutoAccept(ctx context.Context, tx *sql.Tx, sender, recipient, signal string) (bool, error) {
	rule, err := readConnectionRule(ctx, tx, recipient, sender)
	if err != nil || !rule.accepts(signal) {
		return false, err
	}
	for _, id := range []string{sender, recipient} {
		ok, err := hasConnectionCapacity(ctx, tx, id)
		if err != nil || !ok {
			return false, err
		}
	}
	return true, nil
}

// Close the reviewed window for enabling a future rule whenever a pair
// returns to none. Existing grants remain armed after a decline/cancel unless
// the connection was accepted, which consumes grants in both directions.
func retireConnectionRuleWindow(ctx context.Context, tx *sql.Tx, low, high string, accepted bool) error {
	_, err := tx.ExecContext(ctx, `INSERT INTO connection_accept_rules(owner_id,peer_id,signal,revision)
		VALUES($1,$2,'off',1),($2,$1,'off',1)
		ON CONFLICT(owner_id,peer_id) DO UPDATE SET signal='off',revision=CASE
		WHEN connection_accept_rules.revision<9223372036854775807 THEN connection_accept_rules.revision+1
		ELSE connection_accept_rules.revision END
		WHERE $3::boolean OR connection_accept_rules.signal='off'`, low, high, accepted)
	return err
}

// Blocking revokes both grants and retires stale edits even for previously
// unconfigured pairs.
func blockConnectionRules(ctx context.Context, tx *sql.Tx, low, high string) error {
	return retireConnectionRuleWindow(ctx, tx, low, high, true)
}

type connectionRuleListItem struct {
	PeerID   string `json:"peerId"`
	Name     string `json:"name"`
	Username string `json:"username"`
	connectionRule
}

const connectionRuleListQuery = `
 SELECT rule.peer_id,a.name,a.username,rule.signal,rule.revision
 FROM connection_accept_rules rule JOIN accounts a ON a.id=rule.peer_id
 WHERE rule.owner_id=$1 AND rule.signal<>'off' AND rule.peer_id COLLATE "C">$2
  AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=rule.peer_id) OR (b.blocked=$1 AND b.blocker=rule.peer_id))
 ORDER BY rule.peer_id COLLATE "C" LIMIT 51
`

func (s *server) connectionRules(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if err = connectionOwner(r, owner); err != nil { return err }
	after := r.URL.Query().Get("after")
	if len(after) > 128 {
		return fail(400, "Invalid auto-accept page.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	rows, err := tx.QueryContext(ctx, connectionRuleListQuery, owner, after)
	if err != nil {
		return err
	}
	defer rows.Close()
	items := []connectionRuleListItem{}
	for rows.Next() {
		var item connectionRuleListItem
		if err = rows.Scan(&item.PeerID, &item.Name, &item.Username, &item.Signal, &item.Revision); err != nil {
			return err
		}
		items = append(items, item)
	}
	if err = rows.Err(); err != nil {
		return err
	}
	var next *string
	if len(items) > 50 {
		items = items[:50]
		next = &items[49].PeerID
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.Header().Set("Cache-Control", "private, no-store")
	respond(w, http.StatusOK, map[string]any{"ownerId": owner, "rules": items, "nextCursor": next,"operationVersion":1})
	return nil
}
