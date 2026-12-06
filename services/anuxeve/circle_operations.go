package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"slices"
)

const circleOperationKey = "native-circle-edit.v1:latest"

type circleOperationReceipt struct {
	Operation string   `json:"operationId"`
	Reviewed  int64    `json:"reviewedRevision"`
	Revision  int64    `json:"revision"`
	Mode      string   `json:"mode"`
	Selected  []string `json:"peerIds"`
}

func normalizedCirclePeers(ids []string) []string {
	result:=append(make([]string,0,len(ids)),ids...)
	slices.Sort(result)
	return result
}

func readCircleOperation(ctx context.Context,tx *sql.Tx,c circleState)(*circleOperationReceipt,error){
	var raw []byte
	err:=tx.QueryRowContext(ctx,`SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,
		c.OwnerID,circleOperationKey).Scan(&raw)
	if errors.Is(err,sql.ErrNoRows){return nil,nil}
	if err!=nil{return nil,err}
	var receipt circleOperationReceipt
	if err=json.Unmarshal(raw,&receipt);err!=nil{return nil,err}
	if !connectionOperationID.MatchString(receipt.Operation)||receipt.Reviewed<0||receipt.Revision<=receipt.Reviewed||
		receipt.Revision-receipt.Reviewed!=1||!oneOf(receipt.Mode,"peers","close","private")||len(receipt.Selected)>100{
		return nil,errors.New("invalid circle edit receipt")
	}
	if receipt.Revision!=c.Revision||receipt.Mode!=nativeCircleMode(c.DefaultVisibility)||
		!slices.Equal(receipt.Selected,normalizedCirclePeers(c.Selected)){return nil,nil}
	return &receipt,nil
}

func writeCircleOperation(ctx context.Context,tx *sql.Tx,owner string,receipt circleOperationReceipt)error{
	raw,err:=json.Marshal(receipt);if err!=nil{return err}
	_,err=tx.ExecContext(ctx,`INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt`,
		owner,circleOperationKey,receipt.Operation,string(raw))
	return err
}

func nativeCircleMode(mode string)string{
	if mode=="connections"{return "peers"}
	return mode
}
