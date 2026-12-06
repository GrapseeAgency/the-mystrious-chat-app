package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/json"
	"errors"
)

const connectionPreferenceOperationKey = "connection-preferences.v1:latest"

type connectionPreferenceOperation struct {
	Operation string                    `json:"operationId"`
	Requested connectionPreferencePatch `json:"requested"`
	Revision  int64                     `json:"revision"`
}

func (op connectionPreferenceOperation) matches(patch connectionPreferencePatch) bool {
	patch.Operation=""
	want,_:=json.Marshal(patch)
	have,_:=json.Marshal(op.Requested)
	return bytes.Equal(want,have)
}

func readConnectionPreferenceOperation(ctx context.Context,tx *sql.Tx,owner string,value connectionPreferences)(*connectionPreferenceOperation,error){
	var raw []byte
	err:=tx.QueryRowContext(ctx,`SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,
		owner,connectionPreferenceOperationKey).Scan(&raw)
	if errors.Is(err,sql.ErrNoRows){return nil,nil}
	if err!=nil{return nil,err}
	var op connectionPreferenceOperation
	if err=json.Unmarshal(raw,&op);err!=nil{return nil,err}
	if !connectionOperationID.MatchString(op.Operation)||op.Requested.Revision==nil||*op.Requested.Revision<0||
		op.Revision<*op.Requested.Revision||op.Revision-*op.Requested.Revision>1||op.Requested.Operation!=""{
		return nil,errors.New("invalid connection preferences operation")
	}
	if op.Revision!=value.Revision{return nil,nil}
	request:=op.Requested
	if (request.Preferred!=nil&&*request.Preferred!=value.Preferred)||(request.AcceptsSpark!=nil&&*request.AcceptsSpark!=value.AcceptsSpark)||
		(request.AcceptsFlare!=nil&&*request.AcceptsFlare!=value.AcceptsFlare)||(request.Limit!=nil&&*request.Limit!=value.Limit){return nil,nil}
	return &op,nil
}

func writeConnectionPreferenceOperation(ctx context.Context,tx *sql.Tx,owner string,op connectionPreferenceOperation)error{
	raw,err:=json.Marshal(op);if err!=nil{return err}
	_,err=tx.ExecContext(ctx,`INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt`,
		owner,connectionPreferenceOperationKey,op.Operation,string(raw))
	return err
}
