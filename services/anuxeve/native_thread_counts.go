package main

import (
 "context"
 "database/sql"
 "encoding/json"
 "net/http"
 "time"
)

const nativeThreadCountLimit = 48

type nativeThreadCount struct{
 ID string `json:"rootId"`
 Available bool `json:"available"`
 Count sql.NullInt64 `json:"-"`
 Expiry *time.Time `json:"-"`
}

// Return current live reply totals without fetching or caching their bodies.
// Every requested root is represented, even when it has become unavailable.
func(s *server) nativeThreadCounts(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 room:=r.PathValue("room")
 var b struct{RootIDs []string `json:"rootIds"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if !nativeHistoryID(room)||len(b.RootIDs)==0||len(b.RootIDs)>nativeThreadCountLimit{return fail(400,"Choose a bounded set of thread roots.")}
 seen:=map[string]bool{}
 for _,id:=range b.RootIDs{
  if !nativeHistoryID(id)||seen[id]{return fail(400,"Choose distinct, valid thread roots.")}
  seen[id]=true
 }
 scope,err:=json.Marshal(b.RootIDs);if err!=nil{return err}
 ctx,cancel:=context.WithTimeout(r.Context(),5*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var permitted bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&permitted);err!=nil{return err}
 if !permitted{return fail(404,"Conversation unavailable.")}
 rows,err:=tx.QueryContext(ctx,`SELECT asked.id,p.id IS NOT NULL,matched.reply_count,least(p.expires_at,matched.next_expiry)
 FROM jsonb_array_elements_text($1::jsonb) WITH ORDINALITY AS asked(id,pos)
 LEFT JOIN messages p ON p.id=asked.id AND p.room_id=$2 AND p.native_parent_id IS NULL
  AND (p.expires_at IS NULL OR p.expires_at>now())
  AND (p.deleted_at IS NULL OR ($3 AND `+nativeRetainedThreadPredicate+`))
 LEFT JOIN LATERAL (
  SELECT count(*) AS reply_count,min(child.expires_at) AS next_expiry FROM messages child
  WHERE child.room_id=$2 AND child.native_parent_id=p.id AND child.deleted_at IS NULL
  AND (child.expires_at IS NULL OR child.expires_at>now())
 ) matched ON p.id IS NOT NULL
 ORDER BY asked.pos`,string(scope),room,wantsRetainedThread(r))
 if err!=nil{return err}
 defer rows.Close()
 results:=make([]map[string]any,0,len(b.RootIDs))
 cutoff:=time.Now().Add(25*time.Second)
 for rows.Next(){
  var entry nativeThreadCount
  if err=rows.Scan(&entry.ID,&entry.Available,&entry.Count,&entry.Expiry);err!=nil{return err}
  var count any
  if entry.Available&&entry.Count.Valid{
   count=entry.Count.Int64
   if entry.Expiry!=nil&&entry.Expiry.Before(cutoff){cutoff=*entry.Expiry}
  }
  results=append(results,map[string]any{"rootId":entry.ID,"available":entry.Available,"replyCount":count})
 }
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 if len(results)!=len(b.RootIDs){return fail(409,"Thread totals could not be confirmed.")}
 if err=tx.Commit();err!=nil{return err}
 remaining:=max(int64(0),cutoff.Sub(time.Now()).Milliseconds())
 respond(w,200,map[string]any{"threadCountVersion":1,"ownerId":owner,"roomId":room,"items":results,"validForMs":remaining})
 return nil
}
