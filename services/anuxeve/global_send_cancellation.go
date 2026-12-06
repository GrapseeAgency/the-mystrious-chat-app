package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "regexp"
)

var globalPublicSendUUID=regexp.MustCompile("^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$")

type globalSendProof struct {
 Version int `json:"version"`
 ViewerID string `json:"viewerId"`
 ClientID string `json:"clientId"`
 State string `json:"state"`
 MessageID string `json:"messageId,omitempty"`
}

func globalSendCancellationReady(ctx context.Context,tx *sql.Tx)(bool,error){
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT to_regclass('global_send_operations') IS NOT NULL
  AND EXISTS(SELECT 1 FROM pg_trigger WHERE tgrelid=to_regclass('global_messages')
   AND tgname='anuxeve_guard_cancelled_global_send' AND tgenabled IN ('O','A'))`).Scan(&ready)
 return ready,err
}

func observeGlobalSend(ctx context.Context,tx *sql.Tx,owner,key string,includeCancellation bool)(globalSendProof,error){
 proof:=globalSendProof{Version:1,ViewerID:owner,ClientID:key,State:"notObserved"}
 var hidden bool
 err:=tx.QueryRowContext(ctx,`SELECT id,hidden_at IS NOT NULL FROM global_messages
  WHERE author_id=$1 AND client_id=$2`,owner,key).Scan(&proof.MessageID,&hidden)
 if err==nil{
  proof.State="published"
  if hidden{proof.State="removed"}
  return proof,nil
 }
 if !errors.Is(err,sql.ErrNoRows){return proof,err}
 if !includeCancellation{return proof,nil}
 ready,err:=globalSendCancellationReady(ctx,tx)
 if err!=nil||!ready{return proof,err}
 var cancelled bool
 err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM global_send_operations
  WHERE author_id=$1 AND client_id=$2 AND state='cancelled')`,owner,key).Scan(&cancelled)
 if err==nil&&cancelled{proof.State="cancelled"}
 return proof,err
}

// Cancel only this owner's exact not-yet-published send. The same account
// lock is used by send; if publication already won this returns its proof
// without hiding the published message.
func(s *server) globalCancelSend(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 var input struct{ClientID string `json:"clientId"`}
 if err=decode(w,r,&input);err!=nil{return err}
 if !globalPublicSendUUID.MatchString(input.ClientID){return fail(http.StatusBadRequest,"Invalid Global Chat send identity.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{Isolation:sql.LevelReadCommitted});if err!=nil{return err}
 defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 proof,err:=observeGlobalSend(ctx,tx,owner,input.ClientID,true);if err!=nil{return err}
 if proof.State=="notObserved"{
  ready,err:=globalSendCancellationReady(ctx,tx)
  if err!=nil{return err}
  if !ready{return fail(http.StatusServiceUnavailable,"Public send cancellation is unavailable on this gateway.")}
  var recent int
  if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM global_send_operations
   WHERE author_id=$1 AND state='cancelled' AND settled_at>clock_timestamp()-interval '1 hour'`,owner).Scan(&recent);err!=nil{return err}
  if recent>=20{return fail(http.StatusTooManyRequests,"Too many public send cancellations. Try again later.")}
  result,err:=tx.ExecContext(ctx,`INSERT INTO global_send_operations(author_id,client_id,state)
   VALUES($1,$2,'cancelled') ON CONFLICT(author_id,client_id) DO NOTHING`,owner,input.ClientID)
  if err!=nil{return err}
  count,err:=result.RowsAffected()
  if err!=nil{return err}
  if count==1{proof.State="cancelled"}else{
   proof,err=observeGlobalSend(ctx,tx,owner,input.ClientID,true)
   if err!=nil{return err}
   if proof.State=="notObserved"{return fail(http.StatusConflict,"Public send resolution was not confirmed.")}
  }
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,http.StatusOK,proof)
 return nil
}
