package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"regexp"
)

var priorityOperationID = regexp.MustCompile(`^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$`)

// Only the latest effective decision is exposed and it belongs to the
// receiving account. The marker shares the preference transaction.
type priorityOperationReceipt struct {
	Operation          string `json:"operationId"`
	Expected           int64  `json:"reviewedRevision"`
	Revision           int64  `json:"revision"`
	ConnectionRevision int64  `json:"connectionRevision"`
	Enabled            bool   `json:"enabled"`
	Requested          *bool  `json:"requestedEnabled,omitempty"`
	Cancelled          bool   `json:"cancelled,omitempty"`
}

func (r priorityOperationReceipt) desire() bool {
	if r.Requested != nil { return *r.Requested }
	return r.Enabled
}

func priorityOperationKey(peer string) string { return "priority-operation.v1:" + hashToken(peer) }

func readPriorityOperation(ctx context.Context, tx *sql.Tx, owner, peer string, eligible, enabled bool, revision, connection int64) (*priorityOperationReceipt, error) {
	if !eligible || connection <= 0 {
		return nil, nil
	}
	var raw []byte
	err := tx.QueryRowContext(ctx, `SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,
		owner, priorityOperationKey(peer)).Scan(&raw)
	if errors.Is(err, sql.ErrNoRows) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var receipt priorityOperationReceipt
	if err := json.Unmarshal(raw, &receipt); err != nil {
		return nil, err
	}
	if !priorityOperationID.MatchString(receipt.Operation) || receipt.Expected < 0 ||
		receipt.Revision < receipt.Expected || receipt.Revision-receipt.Expected > 1 || receipt.ConnectionRevision <= 0 || (receipt.Cancelled && receipt.Requested == nil) ||
		(!receipt.Cancelled && receipt.desire() != receipt.Enabled) {
		return nil, errors.New("invalid Priority Contacts operation receipt")
	}
	if receipt.Revision != revision || receipt.ConnectionRevision != connection || receipt.Enabled != enabled {
		return nil, nil
	}
	return &receipt, nil
}

func writePriorityOperation(ctx context.Context, tx *sql.Tx, owner, peer string, receipt priorityOperationReceipt) error {
	raw, err := json.Marshal(receipt)
	if err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `
		INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt
	`, owner, priorityOperationKey(peer), receipt.Operation, string(raw))
	return err
}
