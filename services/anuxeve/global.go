package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "strconv"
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
 err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM global_members WHERE account_id=$1),EXISTS(SELECT 1 FROM global_suspensions WHERE account_id=$1 AND until_at>now())",owner).Scan(&joined,&suspended)
 return joined,suspended,err
}
func (s *server) globalRead(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store")
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var at time.Time;var key string
 if before:=r.URL.Query().Get("before");before!=""{parts:=strings.SplitN(before,".",2);if len(parts)!=2||!uuidRE.MatchString(parts[1]){return fail(400,"Invalid cursor.")};ms,e:=strconv.ParseInt(parts[0],10,64);if e!=nil||ms<0||ms>time.Now().AddDate(1,0,0).UnixMilli(){return fail(400,"Invalid cursor.")};at=time.UnixMilli(ms);key=parts[1]}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 joined,suspended,err:=globalState(ctx,tx,owner);if err!=nil{return err}
 items:=[]globalMessage{};var next any
 if joined&&!suspended{
  rows,e:=tx.QueryContext(ctx,"SELECT "+globalColumns+" FROM global_messages m JOIN accounts a ON a.id=m.author_id WHERE "+globalVisible+" AND ($2='' OR (date_trunc('milliseconds',m.created_at),m.id)<($3,$2)) ORDER BY date_trunc('milliseconds',m.created_at) DESC,m.id DESC LIMIT 41",owner,key,at);if e!=nil{return e}
  for rows.Next(){m,e:=scanGlobal(rows);if e!=nil{rows.Close();return e};items=append(items,m)}
  err=rows.Err();rows.Close();if err!=nil{return err}
  if len(items)>40{items=items[:40];m:=items[39];next=strconv.FormatInt(m.CreatedAt.UnixMilli(),10)+"."+m.ID}
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"viewerId":owner,"joined":joined,"suspended":suspended,"rulesVersion":globalRules,"messages":items,"nextCursor":next,"canRemoveOwnMessages":true});return nil
}
func (s *server) globalAction(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store")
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
  if _,err=tx.ExecContext(ctx,"INSERT INTO global_members(account_id) VALUES($1) ON CONFLICT DO NOTHING",owner);err!=nil{return err}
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
   break
  }
  if !errors.Is(err,sql.ErrNoRows){return err}
  var visible bool
  if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM global_messages m WHERE m.id=$2 AND m.author_id<>$1 AND "+globalVisible+")",owner,b.MessageID).Scan(&visible);err!=nil{return err}
  if !visible{return fail(404,"Message unavailable.")}
  var count int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM global_reports WHERE reporter_id=$1 AND created_at>now()-interval '1 hour'",owner).Scan(&count);err!=nil{return err};if count>=20{return fail(429,"Report limit reached.")}
  if _,err=tx.ExecContext(ctx,"INSERT INTO global_reports(message_id,reporter_id,reason) VALUES($1,$2,$3)",b.MessageID,owner,b.Reason);err!=nil{return err}
  reply["reportedId"]=b.MessageID
 default:return fail(400,"Unsupported action.")
 }
 if err=tx.Commit();err!=nil{return err};respond(w,status,reply);return nil
}
