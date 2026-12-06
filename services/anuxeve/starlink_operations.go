package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"regexp"
)

const starlinkMarkerKey = "starlink-graph.v1:latest"

var starlinkOperationID = regexp.MustCompile(`^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$`)
var starlinkReviewRevision = regexp.MustCompile(`^(0|[a-f0-9]{32})$`)

type starlinkReview struct {
	Revision  string `json:"revision"`
	Operation string `json:"operationId,omitempty"`
	Reviewed  string `json:"reviewedRevision,omitempty"`
	Root      string `json:"rootId,omitempty"`
	Target    string `json:"targetId,omitempty"`
	Expected  bool   `json:"expectedLinked"`
	Linked    bool   `json:"linked"`
}

func readStarlinkReview(ctx context.Context, tx *sql.Tx, owner string) (starlinkReview,error) {
	current:=starlinkReview{Revision:"0"}
	var raw []byte
	err:=tx.QueryRowContext(ctx,`SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,owner,starlinkMarkerKey).Scan(&raw)
	if errors.Is(err,sql.ErrNoRows){return current,nil}
	if err!=nil{return current,err}
	if err=json.Unmarshal(raw,&current);err!=nil{return current,err}
	if !starlinkReviewRevision.MatchString(current.Revision)||current.Revision=="0" ||
		(current.Operation!="" && (!starlinkOperationID.MatchString(current.Operation)||!starlinkReviewRevision.MatchString(current.Reviewed)||
			current.Reviewed==current.Revision||!nativeCursorID.MatchString(current.Root)||!nativeCursorID.MatchString(current.Target)||current.Root==current.Target)){
		return current,errors.New("invalid Starlink review marker")
	}
	return current,nil
}

func writeStarlinkReview(ctx context.Context, tx *sql.Tx, owner string, current starlinkReview) (starlinkReview,error) {
	revision,err:=randomHex(16)
	if err!=nil{return current,err}
	current.Revision=revision
	raw,err:=json.Marshal(current)
	if err!=nil{return current,err}
	_,err=tx.ExecContext(ctx,`
		INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
		ON CONFLICT(account_id,client_id) DO UPDATE SET digest=EXCLUDED.digest,receipt=EXCLUDED.receipt
	`,owner,starlinkMarkerKey,current.Revision,string(raw))
	return current,err
}

func starlinkReviewPayload(payload map[string]any,review starlinkReview,root string) {
	payload["editRevision"]=review.Revision
	if review.Operation!=""&&review.Root==root {payload["editReceipt"]=review}
}
