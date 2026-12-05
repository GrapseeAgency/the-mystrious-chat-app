package main

import (
 "net/http"
 "time"
)

// The Go call journal is the single writer: a client cannot manufacture a
// completed/missed row or write the same call twice. Duration is the server's
// accepted signaling interval, not a claim of measured media connectivity.
func(s *server) nativeCallHistory(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 if r.URL.Query().Get("userId")!=owner{return fail(403,"Call history owner mismatch.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=expireCalls(ctx,tx,owner,owner);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,`SELECT c.id,c.room_id,c.caller_id,c.callee_id,c.mode,
 CASE WHEN c.state='declined' THEN 'declined' WHEN c.answered_at IS NOT NULL THEN 'completed' ELSE 'missed' END,
 CASE WHEN c.answered_at IS NULL THEN 0 ELSE greatest(0,least(14400,floor(extract(epoch FROM c.ended_at-c.answered_at))))::bigint END,
 c.created_at,a.id,a.name,a.username,a.color,a.avatar_path
 FROM direct_calls c JOIN accounts a ON a.id=CASE WHEN c.caller_id=$1 THEN c.callee_id ELSE c.caller_id END
 JOIN rooms r ON r.id=c.room_id
 WHERE $1 IN(c.caller_id,c.callee_id) AND c.state IN ('ended','declined','expired') AND c.ended_at IS NOT NULL
 AND r.retired_at IS NULL AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=c.caller_id AND b.blocked=c.callee_id) OR (b.blocker=c.callee_id AND b.blocked=c.caller_id))
 ORDER BY c.created_at DESC,c.id DESC LIMIT 50`,owner);if err!=nil{return err};defer rows.Close()
 items:=[]map[string]any{}
 for rows.Next(){
  var id,room,caller,callee,kind,status,peer,name string;var username,color,avatar *string;var duration int64;var started time.Time
  if err=rows.Scan(&id,&room,&caller,&callee,&kind,&status,&duration,&started,&peer,&name,&username,&color,&avatar);err!=nil{return err}
  items=append(items,map[string]any{"id":id,"conversationId":room,"callerId":caller,"calleeId":callee,"kind":kind,"status":status,"durationSec":duration,"startedAt":started,"outgoing":caller==owner,"peer":map[string]any{"id":peer,"name":name,"username":username,"color":color,"avatar":avatar}})
 }
 if err=rows.Err();err!=nil{return err};rows.Close()
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"callHistoryVersion":1,"ownerId":owner,"completeWindow":true,"items":items});return nil
}
