package main

import (
 "database/sql"
 "net/http"
)

// Read-only recovery for an uncertain moderation acknowledgement. It never
// sends another report, removes another post, or exposes another account's
// message existence or moderation records.
func(s *server) globalModerationReceipt(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b struct{
  Action string `json:"action"`
  MessageID string `json:"messageId"`
  Reason string `json:"reason,omitempty"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if !uuidRE.MatchString(b.MessageID)||!oneOf(b.Action,"remove","report")||
  (b.Action=="remove"&&b.Reason!="")||(b.Action=="report"&&!oneOf(b.Reason,"spam","harassment","unsafe","other")){
  return fail(400,"Invalid Global Chat action receipt query.")
 }
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var confirmed bool
 if b.Action=="remove"{
  err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM global_messages
   WHERE id=$1 AND author_id=$2 AND hidden_at IS NOT NULL)`,b.MessageID,owner).Scan(&confirmed)
 }else{
  err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM global_reports
   WHERE message_id=$1 AND reporter_id=$2 AND reason=$3)`,b.MessageID,owner,b.Reason).Scan(&confirmed)
 }
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"version":1,"viewerId":owner,"action":b.Action,
  "messageId":b.MessageID,"reason":b.Reason,"confirmed":confirmed})
 return nil
}
