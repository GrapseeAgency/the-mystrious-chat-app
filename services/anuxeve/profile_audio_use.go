package main

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"net/http"
	"strconv"
	"time"
)

// A receipt binds one exact asset publication to the viewer's device session.
func (s *server) profileAudioVisibilityReceipt(r *http.Request, viewer, subject, kind, asset, visibility string, revision int64) string {
	if viewer==subject{return ""}
	return s.digest(kind+"-visibility-v1",viewer,hashToken(bearer(r)),subject,asset,strconv.FormatInt(revision,10),visibility)
}

// Bound playback authorization to both the source membership and the exact
// caller session. Return a local monotonic deadline conservative to query delay.
func nativeProfileAudioDeadline(ctx context.Context, tx *sql.Tx, viewer, tokenHash, subject string, eliteOnly bool) (time.Time,error) {
	paid,err:=nativePaidBenefitUntil(ctx,tx,subject,eliteOnly)
	if err!=nil||!paid.After(time.Now()){return time.Time{},err}
	session,err:=nativeAudioSessionDeadline(ctx,tx,viewer,tokenHash)
	if err!=nil||!session.After(time.Now()){return time.Time{},err}
	if session.Before(paid){return session,nil}
	return paid,nil
}

func nativeAudioSessionDeadline(ctx context.Context, tx *sql.Tx, viewer, tokenHash string)(time.Time,error){
	var millis int64
	started:=time.Now()
	err:=tx.QueryRowContext(ctx,`SELECT FLOOR(EXTRACT(EPOCH FROM
 (LEAST(expires_at,statement_timestamp()+interval '6 seconds')-statement_timestamp()))*1000)::bigint
 FROM sessions WHERE token_hash=$1 AND account_id=$2 AND revoked_at IS NULL
 AND expires_at>statement_timestamp()`,tokenHash,viewer).Scan(&millis)
	if err==sql.ErrNoRows{return time.Time{},nil}
	if err!=nil||millis<=0{return time.Time{},err}
	return started.Add(time.Duration(millis)*time.Millisecond),nil
}

func respondProfileAudioLease(w http.ResponseWriter,r *http.Request,viewer,subject,asset,kind string,wav []byte,validForMS int64,visibilityReceipt string){
	w.Header().Set("Cache-Control","private, no-store")
	w.Header().Set("Vary","Authorization")
	w.Header().Set("X-Content-Type-Options","nosniff")
	w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox")
	if r.URL.Query().Get("audioProof")=="1"{
		sum:=sha256.Sum256(wav)
		proof:=map[string]any{"version":1,"viewerId":viewer,"subjectId":subject,"assetId":asset,
			"kind":kind,"bytes":len(wav),"sha256":hex.EncodeToString(sum[:]),"validForMs":validForMS}
		if visibilityReceipt!=""{proof["visibilityReceipt"]=visibilityReceipt}
		respond(w,http.StatusOK,proof)
		return
	}
	w.Header().Set("Content-Type","audio/wav")
	w.WriteHeader(http.StatusOK)
	_,_=w.Write(wav)
}
