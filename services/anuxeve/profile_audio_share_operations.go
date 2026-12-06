package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
)

type profileAudioShareOperation struct {
	Operation string `json:"operationId"`
	Asset string `json:"assetId"`
	Reviewed int64 `json:"reviewedRevision"`
	Revision int64 `json:"revision"`
	Visibility string `json:"visibility"`
}

func profileAudioShareKey(lane string) string {return "profile-audio-sharing.v1:"+lane}

func readProfileAudioShareOperation(ctx context.Context,tx *sql.Tx,owner,lane string,asset *string,revision int64,visibility string)(*profileAudioShareOperation,error){
	if asset==nil{return nil,nil}
	var raw []byte
	err:=tx.QueryRowContext(ctx,`SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,
		owner,profileAudioShareKey(lane)).Scan(&raw)
	if errors.Is(err,sql.ErrNoRows){return nil,nil}
	if err!=nil{return nil,err}
	var op profileAudioShareOperation
	if err=json.Unmarshal(raw,&op);err!=nil{return nil,err}
	if !connectionOperationID.MatchString(op.Operation)||!profileAudioStageAsset.MatchString(op.Asset)||
		op.Reviewed<0||op.Revision<op.Reviewed||op.Revision-op.Reviewed>1||!oneOf(op.Visibility,"private","connections"){
		return nil,errors.New("invalid profile audio sharing receipt")
	}
	if op.Asset!=*asset||op.Revision!=revision||op.Visibility!=visibility{return nil,nil}
	return &op,nil
}

func writeProfileAudioShareOperation(ctx context.Context,tx *sql.Tx,owner,lane string,op profileAudioShareOperation)error{
	raw,err:=json.Marshal(op);if err!=nil{return err}
	_,err=tx.ExecContext(ctx,`INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt`,
		owner,profileAudioShareKey(lane),op.Operation,string(raw))
	return err
}

func profileAudioSharePayload(payload map[string]any,asset *string,op *profileAudioShareOperation) {
	settings,ok:=payload["settings"].(map[string]any)
	if !ok{return}
	settings["sharingVersion"]=1
	if asset!=nil{settings["assetId"]=*asset}
	if op!=nil{settings["sharingOperation"]=op}
}
