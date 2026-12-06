package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"regexp"
)

var connectionOperationID = regexp.MustCompile(`^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$`)

var connectionFenceRE=regexp.MustCompile(`^(0|[a-f0-9]{32})$`)

type connectionOperationReceipt struct {
	Operation  string `json:"operationId"`
	Action     string `json:"action"`
	Reviewed   int64  `json:"reviewedRevision"`
	Revision   int64  `json:"revision"`
	AutoAccept bool   `json:"autoAcceptSupported"`
	State      string `json:"state"`
	Signal     string `json:"signalKind,omitempty"`
 Fence string `json:"fence,omitempty"`
 ReviewedFence string `json:"reviewedFence,omitempty"`
 Cancelled bool `json:"cancelled,omitempty"`
}

func connectionOperationKey(peer string) string { return "connection-operation.v1:" + hashToken(peer) }

func connectionSignal(c connectionRow) string {
	if c.State == "none" {
		return ""
	}
	return c.SignalKind
}

func readConnectionOperation(ctx context.Context, tx *sql.Tx, owner, peer string, pair connectionRow) (*connectionOperationReceipt,error) {
	var raw []byte
	err := tx.QueryRowContext(ctx, `SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,
		owner, connectionOperationKey(peer)).Scan(&raw)
	if errors.Is(err,sql.ErrNoRows) { return nil,nil }
	if err != nil { return nil,err }
	var receipt connectionOperationReceipt
	if err := json.Unmarshal(raw,&receipt); err != nil { return nil,err }
	if !connectionOperationID.MatchString(receipt.Operation) || !oneOf(receipt.Action,"spark","flare","accept","decline","cancel","remove") ||
		receipt.Reviewed < 0 || receipt.Revision < receipt.Reviewed ||
		(receipt.Cancelled && (receipt.Revision != receipt.Reviewed || receipt.Fence=="")) ||
		(!receipt.Cancelled && receipt.Revision-receipt.Reviewed != 1) ||
		(receipt.Fence!=""&&(!connectionFenceRE.MatchString(receipt.Fence)||receipt.Fence=="0"||
			!connectionFenceRE.MatchString(receipt.ReviewedFence)||receipt.Fence==receipt.ReviewedFence)) {
		return nil,errors.New("invalid connection operation receipt")
	}
	if receipt.Revision != pair.Revision || receipt.State != pair.view(owner) || receipt.Signal != connectionSignal(pair) {
		return nil,nil
	}
	return &receipt,nil
}

func writeConnectionOperation(ctx context.Context, tx *sql.Tx, owner, peer string, receipt connectionOperationReceipt) error {
	raw,err := json.Marshal(receipt)
	if err != nil { return err }
	_,err = tx.ExecContext(ctx,`
		INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt
	`,owner,connectionOperationKey(peer),receipt.Operation,string(raw))
	return err
}
