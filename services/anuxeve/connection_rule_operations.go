package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
)

type connectionRuleOperation struct {
	Operation string `json:"operationId"`
	Reviewed int64 `json:"reviewedRevision"`
	Revision int64 `json:"revision"`
	Signal string `json:"signal"`
}

func connectionRuleOperationKey(peer string) string { return "connection-rule-operation.v1:" + hashToken(peer) }

func readConnectionRuleOperation(ctx context.Context,tx *sql.Tx,owner,peer string,current connectionRule)(*connectionRuleOperation,error){
	var raw []byte
	err:=tx.QueryRowContext(ctx,`SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,
		owner,connectionRuleOperationKey(peer)).Scan(&raw)
	if errors.Is(err,sql.ErrNoRows){return nil,nil}
	if err!=nil{return nil,err}
	var receipt connectionRuleOperation
	if err=json.Unmarshal(raw,&receipt);err!=nil{return nil,err}
	if !connectionOperationID.MatchString(receipt.Operation)||receipt.Reviewed<0||
		receipt.Revision<receipt.Reviewed||receipt.Revision-receipt.Reviewed>1||!oneOf(receipt.Signal,"off","spark","flare"){
		return nil,errors.New("invalid auto-accept operation receipt")
	}
	if receipt.Revision!=current.Revision||receipt.Signal!=current.Signal{return nil,nil}
	return &receipt,nil
}

func writeConnectionRuleOperation(ctx context.Context,tx *sql.Tx,owner,peer string,receipt connectionRuleOperation)error{
	raw,err:=json.Marshal(receipt);if err!=nil{return err}
	_,err=tx.ExecContext(ctx,`INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt`,
		owner,connectionRuleOperationKey(peer),receipt.Operation,string(raw))
	return err
}

func connectionRulePayload(rule connectionRule,receipt *connectionRuleOperation)map[string]any{
	result:=map[string]any{"signal":rule.Signal,"revision":rule.Revision,"operationVersion":1}
	if receipt!=nil{result["operation"]=receipt}
	return result
}
