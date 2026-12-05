package main
import(
 "database/sql"
 "net/http"
 "time"
)
func (s *server) roomActivity(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 if nativeNotebookID(room){
  if err=tx.Commit();err!=nil{return err}
  respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"peerReadAt":nil,"peerReadIds":[]string{},"peerTyping":false})
  return nil
 }
 var peer string
 if err=tx.QueryRowContext(ctx,"SELECT CASE WHEN low_id=$1 THEN high_id ELSE low_id END FROM rooms WHERE id=$2",owner,room).Scan(&peer);err!=nil{return err}
 own,err:=readChatPrefs(ctx,tx,owner);if err!=nil{return err};other,err:=readChatPrefs(ctx,tx,peer);if err!=nil{return err}
 var seen *time.Time;seenIDs:=[]string{}
 if own.ReadReceipts&&other.ReadReceipts{
  // Never expose the private unread watermark: derive both legacy fields
  // from the same exact, still-visible public observations.
  rows,e:=tx.QueryContext(ctx,`SELECT m.id,m.created_at FROM messages m JOIN message_observations o ON o.message_id=m.id
   WHERE m.room_id=$1 AND m.sender_id=$2 AND o.account_id=$3 AND o.source IN ('visible','all')
    AND o.receipt_shared IS DISTINCT FROM false AND `+liveMessage+`
    AND NOT EXISTS(SELECT 1 FROM native_mask_messages masked WHERE masked.message_id=m.id)
   ORDER BY m.created_at DESC,m.id DESC LIMIT 200`,room,owner,peer);if e!=nil{return e}
  for rows.Next(){var id string;var created time.Time;if e=rows.Scan(&id,&created);e!=nil{rows.Close();return e};if len(seenIDs)==0{seen=&created};seenIDs=append(seenIDs,id)};e=rows.Err();rows.Close();if e!=nil{return e}
 }
 var typing bool
 if other.TypingVisible{
  if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM room_typing WHERE room_id=$1 AND account_id=$2 AND expires_at>now()) AND EXISTS(SELECT 1 FROM accounts WHERE id=$2 AND presence<>'invisible')",room,peer).Scan(&typing);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"peerReadAt":seen,"peerReadIds":seenIDs,"peerTyping":typing});return nil
}
func (s *server) typing(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 var b struct{Active bool `json:"active"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if err=s.throttle(ctx,"typing",owner,40,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{});if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 p,err:=readChatPrefs(ctx,tx,owner);if err!=nil{return err}
 var visible bool
 if err=tx.QueryRowContext(ctx,"SELECT presence<>'invisible' FROM accounts WHERE id=$1",owner).Scan(&visible);err!=nil{return err}
 active:=b.Active&&p.TypingVisible&&visible&&!nativeNotebookID(room)
 if active&&nativeGroupID(room){
  var masked bool
  if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM native_mask_sessions WHERE room_id=$1 AND owner_id=$2 AND ended_at IS NULL)",room,owner).Scan(&masked);err!=nil{return err}
  active=!masked
 }
 if active{
  if _,err=tx.ExecContext(ctx,"INSERT INTO room_typing(room_id,account_id,expires_at) VALUES($1,$2,now()+interval '5 seconds') ON CONFLICT(room_id,account_id) DO UPDATE SET expires_at=excluded.expires_at",room,owner);err!=nil{return err}
 }else{
  if _,err=tx.ExecContext(ctx,"DELETE FROM room_typing WHERE room_id=$1 AND account_id=$2",room,owner);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"active":active});return nil
}
