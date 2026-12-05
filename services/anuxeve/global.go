package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode/utf8"
)
const globalRules="global-v1"
type globalMessage struct{ID string `json:"id"`;AuthorID string `json:"authorId"`;Name string `json:"name"`;Username string `json:"username"`;Content string `json:"content"`;CreatedAt time.Time `json:"createdAt"`}
const globalColumns="m.id,m.author_id,a.name,a.username,m.body,m.created_at"
const globalVisible="m.hidden_at IS NULL AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=m.author_id) OR (b.blocked=$1 AND b.blocker=m.author_id))"
func scanGlobal(row scanner)(globalMessage,error){var m globalMessage;err:=row.Scan(&m.ID,&m.AuthorID,&m.Name,&m.Username,&m.Content,&m.CreatedAt);return m,err}
func globalState(ctx context.Context,tx *sql.Tx,owner string)(bool,bool,error){
 var joined,suspended bool
 err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM global_members WHERE account_id=$1 AND rules_version=$2),EXISTS(SELECT 1 FROM global_suspensions WHERE account_id=$1 AND until_at>now())",owner,globalRules).Scan(&joined,&suspended)
 return joined,suspended,err
}
func (s *server) globalAction(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var b struct{Action string `json:"action"`;RulesVersion string `json:"rulesVersion,omitempty"`;Content string `json:"content,omitempty"`;ClientID string `json:"clientId,omitempty"`;MessageID string `json:"messageId,omitempty"`;Reason string `json:"reason,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 joined,suspended,err:=globalState(ctx,tx,owner);if err!=nil{return err}
 reply:=map[string]any{"viewerId":owner};status:=200
 switch b.Action{
 case "join":
  if suspended{return fail(403,"Global Chat access suspended.")}
  if b.RulesVersion!=globalRules{return fail(409,"Read and accept the current rules.")}
  if _,err=tx.ExecContext(ctx,"INSERT INTO global_members(account_id,rules_version) VALUES($1,$2) ON CONFLICT(account_id) DO UPDATE SET rules_version=excluded.rules_version,joined_at=now() WHERE global_members.rules_version<>excluded.rules_version",owner,globalRules);err!=nil{return err}
  reply["joined"]=true;reply["suspended"]=false;reply["rulesVersion"]=globalRules
 case "leave":
  if _,err=tx.ExecContext(ctx,"DELETE FROM global_members WHERE account_id=$1",owner);err!=nil{return err}
  reply["joined"]=false;reply["suspended"]=suspended;reply["rulesVersion"]=globalRules
 case "send":
  if !joined||suspended{return fail(403,"Join Global Chat to send.")}
  b.Content=strings.TrimSpace(b.Content)
  if !clientIDRE.MatchString(b.ClientID)||utf8.RuneCountInString(b.Content)<1||utf8.RuneCountInString(b.Content)>1000{return fail(400,"Enter 1–1000 characters.")}
  prior,err:=scanGlobal(tx.QueryRowContext(ctx,"SELECT "+globalColumns+" FROM global_messages m JOIN accounts a ON a.id=m.author_id WHERE m.author_id=$1 AND m.client_id=$2 AND m.hidden_at IS NULL",owner,b.ClientID))
  if err==nil{if prior.Content!=b.Content{return fail(409,"Send identity already used.")};reply["message"]=prior;reply["clientId"]=b.ClientID;break}
  if !errors.Is(err,sql.ErrNoRows){return err}
  var exists bool
  if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM global_messages WHERE author_id=$1 AND client_id=$2)",owner,b.ClientID).Scan(&exists);err!=nil{return err}
  if exists{return fail(410,"Message no longer available.")}
  var count int
  if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM global_messages WHERE author_id=$1 AND created_at>now()-interval '1 minute'",owner).Scan(&count);err!=nil{return err}
  if count>=8{return fail(429,"Slow down. Try again in a minute.")}
  id,e:=randomUUID();if e!=nil{return e}
  if _,err=tx.ExecContext(ctx,"INSERT INTO global_messages(id,author_id,client_id,body) VALUES($1,$2,$3,$4)",id,owner,b.ClientID,b.Content);err!=nil{return err}
  m,err:=scanGlobal(tx.QueryRowContext(ctx,"SELECT "+globalColumns+" FROM global_messages m JOIN accounts a ON a.id=m.author_id WHERE m.id=$1",id));if err!=nil{return err};reply["message"]=m;reply["clientId"]=b.ClientID;status=201
 case "remove":
  if !uuidRE.MatchString(b.MessageID){return fail(400,"Choose a message.")}
  // Keep an immutable report target and idempotency key. Removing from the
  // public feed must not erase evidence or revive the original send on a retry.
  result,e:=tx.ExecContext(ctx,"UPDATE global_messages SET hidden_at=now() WHERE id=$1 AND author_id=$2 AND hidden_at IS NULL",b.MessageID,owner)
  if e!=nil{return e}
  count,e:=result.RowsAffected();if e!=nil{return e}
  if count==0{
   var owned bool
   if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM global_messages WHERE id=$1 AND author_id=$2)",b.MessageID,owner).Scan(&owned);err!=nil{return err}
   if !owned{return fail(404,"Message unavailable.")}
  }
  reply["removedId"]=b.MessageID
 case "report":
  if !joined||suspended{return fail(403,"Global Chat access required.")}
  if !oneOf(b.Reason,"spam","harassment","unsafe","other")||!uuidRE.MatchString(b.MessageID){return fail(400,"Choose a report reason.")}
  var priorReason string
  err=tx.QueryRowContext(ctx,"SELECT reason FROM global_reports WHERE reporter_id=$1 AND message_id=$2",owner,b.MessageID).Scan(&priorReason)
  if err==nil{
   if priorReason!=b.Reason{return fail(409,"A report was already submitted for this message.")}
   reply["reportedId"]=b.MessageID
   reply["reportReason"]=priorReason
   break
  }
  if !errors.Is(err,sql.ErrNoRows){return err}
  // Establish that the message was visible while recording the report. A
  // concurrent removal either happens afterward or gets rechecked here.
  var visibleID string
  err=tx.QueryRowContext(ctx,"SELECT m.id FROM global_messages m WHERE m.id=$2 AND m.author_id<>$1 AND "+
   globalVisible+" FOR SHARE OF m",owner,b.MessageID).Scan(&visibleID)
  if errors.Is(err,sql.ErrNoRows){return fail(404,"Message unavailable.")}
  if err!=nil{return err}
  var count int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM global_reports WHERE reporter_id=$1 AND created_at>now()-interval '1 hour'",owner).Scan(&count);err!=nil{return err};if count>=20{return fail(429,"Report limit reached.")}
  if _,err=tx.ExecContext(ctx,"INSERT INTO global_reports(message_id,reporter_id,reason) VALUES($1,$2,$3)",b.MessageID,owner,b.Reason);err!=nil{return err}
  reply["reportedId"]=b.MessageID
  reply["reportReason"]=b.Reason
 default:return fail(400,"Unsupported action.")
 }
 if err=tx.Commit();err!=nil{return err};respond(w,status,reply);return nil
}


// globalSendReceipt only observes this account's public send. The opaque key
// stays out of the URL and no message text is read or returned. Not observed
// is deliberately not a guarantee that an earlier request cannot arrive.
func (s *server) globalSendReceipt(w http.ResponseWriter, r *http.Request) error {
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var input struct{ClientID string `json:"clientId"`}
 if err=decode(w,r,&input);err!=nil{return err}
 if !clientIDRE.MatchString(input.ClientID){return fail(400,"Invalid Global Chat receipt query.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 out:=map[string]any{"version":1,"viewerId":owner,"clientId":input.ClientID,"state":"notObserved"}
 var message string
 var removed bool
 err=tx.QueryRowContext(ctx,`SELECT id,hidden_at IS NOT NULL FROM global_messages
   WHERE author_id=$1 AND client_id=$2`, owner,input.ClientID).Scan(&message,&removed)
 if err==nil{
  out["messageId"]=message
  if removed{out["state"]="removed"}else{out["state"]="published"}
 }else if !errors.Is(err,sql.ErrNoRows){return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,out)
 return nil
}
