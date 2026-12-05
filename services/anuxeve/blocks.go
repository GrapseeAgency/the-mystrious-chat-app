package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strconv"
 "strings"
 "time"
)
func (s *server) nativeBlock(w http.ResponseWriter,r *http.Request)error{
 if r.Method=="GET"{return s.applyBlock(w,r,nil,true)}
 v:=r.Method=="POST";return s.applyBlock(w,r,&v,true)
}
func blockState(ctx context.Context,tx *sql.Tx,owner,peer string)(bool,error){
 var b bool;err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM blocks WHERE blocker=$1 AND blocked=$2)",owner,peer).Scan(&b);return b,err
}
const unblockRetiringConnection = `WITH removed AS (
 DELETE FROM blocks WHERE blocker=$1 AND blocked=$2 RETURNING 1
)
UPDATE connections SET state='none', requester=NULL, signal_kind='spark', revision=revision+1
WHERE low_id=$3 AND high_id=$4 AND state<>'none' AND EXISTS (SELECT 1 FROM removed)`

func (s *server) applyBlock(w http.ResponseWriter,r *http.Request,desired *bool,native bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};peer:=r.PathValue("peer");ctx:=r.Context()
 low,high,err:=pair(owner,peer);if err!=nil{return err}
 var b struct{UserID string `json:"userId,omitempty"`;ClientID string `json:"clientId,omitempty"`;IntentAt string `json:"intentAt,omitempty"`}
 if native{
  if desired!=nil&&r.ContentLength!=0{if err=decode(w,r,&b);err!=nil{return err}}
  named:=b.UserID;if named==""{named=r.URL.Query().Get("userId")}
  if named!=owner{return fail(403,"Account mismatch.")}
  if other:=r.URL.Query().Get("userId");other!=""&&other!=owner{return fail(403,"Account mismatch.")}
 }
 if (b.ClientID=="")!=(b.IntentAt=="")||b.ClientID!=""&&!clientIDRE.MatchString(b.ClientID){return fail(400,"Invalid durable block intent.")}
 now:=time.Now().UTC();at:=now
 if b.IntentAt!=""{at,err=time.Parse(time.RFC3339Nano,b.IntentAt);if err!=nil||at.After(now.Add(5*time.Minute)){return fail(400,"Invalid intent timestamp.")}}
 // Preserve original client timestamp for identity, but don't grant an
 // offline device a future watermark that prevents subsequent online changes.
 effective:=at;if effective.After(now){effective=now}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,low,high);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 stale,replayed:=false,false
 if desired!=nil{
  var watermark time.Time
  err=tx.QueryRowContext(ctx,"SELECT intent_at FROM block_watermarks WHERE blocker=$1 AND blocked=$2",owner,peer).Scan(&watermark)
  if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
  if err==nil&&watermark.After(effective){stale=true}
  if b.ClientID!=""{
   var prior bool;var priorAt time.Time
   err=tx.QueryRowContext(ctx,"SELECT desired,intent_at FROM block_operations WHERE blocker=$1 AND blocked=$2 AND client_id=$3",owner,peer,b.ClientID).Scan(&prior,&priorAt)
   if err==nil{if prior!=*desired||!priorAt.Equal(at.Truncate(time.Microsecond)){return fail(409,"Block operation identity already used.")};replayed=true}else{
    if !errors.Is(err,sql.ErrNoRows){return err}
    if _,err=tx.ExecContext(ctx,"INSERT INTO block_operations(blocker,blocked,client_id,desired,intent_at) VALUES($1,$2,$3,$4,$5)",owner,peer,b.ClientID,*desired,at.Truncate(time.Microsecond));err!=nil{return err}
   }
  }
  if !stale&&!replayed{
   if *desired{
    if _,err=tx.ExecContext(ctx,"INSERT INTO blocks(blocker,blocked) VALUES($1,$2) ON CONFLICT DO NOTHING",owner,peer);err!=nil{return err}
    if _,err=tx.ExecContext(ctx,"UPDATE connections SET state='none',requester=NULL,signal_kind='spark',revision=revision+1 WHERE low_id=$1 AND high_id=$2 AND state<>'none'",low,high);err!=nil{return err}
    if err=blockConnectionRules(ctx,tx,low,high);err!=nil{return err}
    if _,err=tx.ExecContext(ctx,"DELETE FROM close_friends WHERE (owner_id=$1 AND peer_id=$2) OR (owner_id=$2 AND peer_id=$1)",owner,peer);err!=nil{return err}
    if _,err=tx.ExecContext(ctx,"DELETE FROM room_typing WHERE room_id IN (SELECT id FROM rooms WHERE low_id=$1 AND high_id=$2)",low,high);err!=nil{return err}
   }else{
    // A historical or imported block may not have retired its connection.
    // Only a real unblock retires that leftover pair; an already-unblocked
    // replay must never remove a request created after the previous unblock.
    if _,err=tx.ExecContext(ctx,unblockRetiringConnection,owner,peer,low,high);err!=nil{return err}
   }
   if _,err=tx.ExecContext(ctx,"INSERT INTO block_watermarks(blocker,blocked,intent_at) VALUES($1,$2,$3) ON CONFLICT(blocker,blocked) DO UPDATE SET intent_at=excluded.intent_at",owner,peer,effective);err!=nil{return err}
  }
 }
 blocked,err:=blockState(ctx,tx,owner,peer);if err!=nil{return err}
 var blockedAt any
 if native&&blocked{
  var stamp time.Time
  if err=tx.QueryRowContext(ctx,"SELECT created_at FROM blocks WHERE blocker=$1 AND blocked=$2",owner,peer).Scan(&stamp);err!=nil{return err}
  blockedAt=nativeStamp(stamp)
 }
 if err=tx.Commit();err!=nil{return err}
 if !native{respond(w,200,map[string]any{"ownerId":owner,"peerId":peer,"blocked":blocked});return nil}
 result:=map[string]any{"ok":true,"blockReceiptVersion":1,"actorId":owner,"targetId":peer,"blocked":blocked,"blockedAt":blockedAt}
 if b.ClientID!=""{result["stale"]=stale;result["replayed"]=replayed;result["intentAt"]=at;result["clientId"]=b.ClientID}
 respond(w,200,result);return nil
}
// A reviewed unblock can never clear a replacement block set on another device.
func(s *server) nativeReviewedUnblock(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 peer,ctx:=r.PathValue("peer"),r.Context()
 low,high,err:=pair(owner,peer);if err!=nil{return err}
 var b struct{UserID string `json:"userId"`;Expected string `json:"blockedAt"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if b.UserID!=owner{return fail(403,"Account mismatch.")}
 expected,err:=time.Parse(time.RFC3339Nano,b.Expected);if err!=nil{return fail(400,"Refresh the blocked list before unblocking.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,low,high);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var actual time.Time
 err=tx.QueryRowContext(ctx,"SELECT created_at FROM blocks WHERE blocker=$1 AND blocked=$2",owner,peer).Scan(&actual)
 if err==nil{
  if !actual.Equal(expected){return fail(409,"The block changed. Refresh the list before unblocking.")}
  if _,err=tx.ExecContext(ctx,unblockRetiringConnection,owner,peer,low,high);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO block_watermarks(blocker,blocked,intent_at) VALUES($1,$2,clock_timestamp())
   ON CONFLICT(blocker,blocked) DO UPDATE SET intent_at=GREATEST(block_watermarks.intent_at,excluded.intent_at)`,owner,peer);err!=nil{return err}
 }else if !errors.Is(err,sql.ErrNoRows){return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,200,map[string]any{"ok":true,"blockReceiptVersion":1,"actorId":owner,"targetId":peer,"blocked":false,"reviewedBlockedAt":b.Expected})
 return nil
}

func (s *server) nativeBlocks(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 if r.PathValue("peer")!=owner||r.URL.Query().Get("userId")!=owner{return fail(403,"Block lists are self-service only.")}
 limit:=100;if raw:=r.URL.Query().Get("limit");raw!=""{n,e:=strconv.Atoi(raw);if e!=nil||n<1||n>500{return fail(400,"Invalid page size.")};limit=n}
 var at time.Time;var key string
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 cursor:=r.URL.Query().Get("cursor")
 if cursor!=""{
  parts:=strings.SplitN(cursor,"|",2);if len(parts)!=2||parts[1]==""||len(parts[1])>128{return fail(400,"Invalid block cursor.")};key=parts[1];at,err=time.Parse(time.RFC3339Nano,parts[0]);if err!=nil{return fail(400,"Invalid block cursor.")}
  var found bool;if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM blocks WHERE blocker=$1 AND blocked=$2 AND created_at=$3)",owner,key,at).Scan(&found);err!=nil{return err};if !found{return fail(400,"Unknown cursor.")}
 }
 rows,err:=tx.QueryContext(ctx,"SELECT a.id,a.name,a.username,a.color,b.created_at FROM blocks b JOIN accounts a ON a.id=b.blocked WHERE b.blocker=$1 AND ($2='' OR (b.created_at,b.blocked)<($3,$2)) ORDER BY b.created_at DESC,b.blocked DESC LIMIT $4",owner,key,at,limit+1)
 if err!=nil{return err};items:=[]map[string]any{}
 for rows.Next(){var id,name,username,color string;var created time.Time;if err=rows.Scan(&id,&name,&username,&color,&created);err!=nil{rows.Close();return err};items=append(items,map[string]any{"id":id,"name":name,"username":username,"color":color,"avatar":nil,"blockedAt":nativeStamp(created)})}
 err=rows.Err();rows.Close();if err!=nil{return err};var next any
 if len(items)>limit{items=items[:limit];last:=items[limit-1];next=last["blockedAt"].(string)+"|"+last["id"].(string)}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 respond(w,200,map[string]any{"blockListVersion":1,"userId":owner,"blocks":items,"pageCursor":cursor,"nextCursor":next,"hasMore":next!=nil});return nil
}
