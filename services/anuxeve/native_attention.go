package main

import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
)

func attentionRevision(ctx context.Context,tx *sql.Tx,room,owner string)(string,error){
 rev,err:=randomHex(16);if err!=nil{return "",err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO room_attention(room_id,account_id,revision) VALUES($1,$2,$3) ON CONFLICT DO NOTHING",room,owner,rev);err!=nil{return "",err}
 err=tx.QueryRowContext(ctx,"SELECT revision FROM room_attention WHERE room_id=$1 AND account_id=$2",room,owner).Scan(&rev);return rev,err
}
func rotateAttention(ctx context.Context,tx *sql.Tx,room,owner string,manual bool)error{
 rev,err:=randomHex(16);if err!=nil{return err}
 _,err=tx.ExecContext(ctx,"INSERT INTO room_attention(room_id,account_id,revision,manual_unread) VALUES($1,$2,$3,$4) ON CONFLICT(room_id,account_id) DO UPDATE SET revision=excluded.revision,manual_unread=excluded.manual_unread",room,owner,rev,manual);return err
}
func recordReadBoundary(ctx context.Context,tx *sql.Tx,room,owner string,at time.Time)(time.Time,error){
 err:=tx.QueryRowContext(ctx,"INSERT INTO room_reads(room_id,account_id,read_at) VALUES($1,$2,$3) ON CONFLICT(room_id,account_id) DO UPDATE SET read_at=greatest(room_reads.read_at,excluded.read_at) RETURNING read_at",room,owner,at).Scan(&at);return at,err
}
// Local unread reconciliation is independent of publication. A real read
// performed with sharing off stays private even if the user re-enables it.
// A migrated watermark is not an explicit read: a later real read may replace
// it once, while repeats cannot promote a private observation into a receipt.
// Callers hold the room lock, so Mask changes and receipt admission serialize.
// Keep reads private for both the masked reader and the masked message itself.
func recordExactObservations(ctx context.Context, tx *sql.Tx, room, owner, source string, messageID any, through *time.Time, private bool) (bool, error) {
 var publicChanged bool
 err := tx.QueryRowContext(ctx, `WITH changed AS (
  INSERT INTO message_observations(message_id,account_id,source,receipt_shared)
  SELECT m.id,$2,$3, NOT $6::boolean AND m.sender_id<>$2
   AND coalesce((SELECT read_receipts FROM chat_preferences WHERE account_id=$2),true)
   AND NOT EXISTS(SELECT 1 FROM native_mask_sessions s WHERE s.room_id=$1 AND s.owner_id=$2 AND s.ended_at IS NULL)
   AND NOT EXISTS(SELECT 1 FROM native_mask_messages b WHERE b.message_id=m.id)
  FROM messages m WHERE m.room_id=$1 AND `+liveMessage+`
   AND CASE WHEN $5::timestamptz IS NOT NULL THEN (m.created_at,m.id)<=($5::timestamptz,$4::text)
            WHEN $4::text IS NOT NULL THEN m.id=$4::text ELSE true END
  ON CONFLICT(message_id,account_id) DO UPDATE
   SET source=excluded.source,receipt_shared=excluded.receipt_shared,observed_at=now()
   WHERE message_observations.source='migrated'
  RETURNING message_id,receipt_shared
 )
 SELECT EXISTS(SELECT 1 FROM changed c WHERE c.receipt_shared
  AND NOT EXISTS(SELECT 1 FROM native_mask_messages mm WHERE mm.message_id=c.message_id))`,
  room,owner,source,messageID,through,private).Scan(&publicChanged)
 return publicChanged,err
}

func emitAttention(ctx context.Context,tx *sql.Tx,room,owner string,receipt bool)error{
 if _,err:=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
 if !receipt{return nil}
 // A generic inbox event can still disclose that activity happened.
 // Deliver it only to members allowed to see ordinary read receipts.
 _,err:=tx.ExecContext(ctx,`INSERT INTO account_events(account_id)
  SELECT p.account_id FROM rooms r CROSS JOIN LATERAL (
   SELECT r.low_id AS account_id WHERE r.group_name IS NULL
   UNION SELECT r.high_id WHERE r.group_name IS NULL
   UNION SELECT g.account_id FROM native_group_members g WHERE g.room_id=r.id AND g.left_at IS NULL
  ) p WHERE r.id=$1 AND p.account_id IS NOT NULL AND p.account_id<>$2
   AND `+nativeRoomVisible("p.account_id")+`
   AND NOT EXISTS (SELECT 1 FROM blocks b WHERE (b.blocker=p.account_id AND b.blocked=$2)
    OR (b.blocked=p.account_id AND b.blocker=$2))
   AND coalesce((SELECT read_receipts FROM chat_preferences WHERE account_id=p.account_id),true)`,room,owner)
 return err
}
func(s *server) nativeReadIntent(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeUser(r,owner);err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback();if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 rev,err:=attentionRevision(ctx,tx,room,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"readIntentVersion":2,"conversationId":room,"userId":owner,"readIntent":rev+"."+membershipID(room,owner)});return nil
}
func(s *server) nativeReadState(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeUser(r,owner);err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room");q:=r.URL.Query()
 thread:=q.Get("threadId")
 if q.Has("threadId")&&(!nativeCursorID.MatchString(thread)||q.Has("topicId")||q.Has("messageId")){return fail(400,"Choose a valid thread read scope.")}
 topic:=q.Get("topicId")
 if q.Has("topicId")&&(!nativeCursorID.MatchString(topic)||q.Has("messageId")){return fail(400,"Choose a valid topic read scope.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 err=lockRoom(ctx,tx,r,owner,room,false)
 if q.Has("messageId"){
  id:=q.Get("messageId");if id==""||len(id)>128{return fail(400,"Invalid message identity.")};unread:=false
  if err==nil{err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM messages m WHERE m.room_id=$1 AND m.id=$3 AND "+unreadMessage+")",room,owner,id).Scan(&unread);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}}else{var ae apiError;if !errors.As(err,&ae)||ae.Status!=404{return err}}
  respond(w,200,map[string]any{"notificationStateVersion":1,"conversationId":room,"userId":owner,"messageId":id,"messageUnread":unread});return nil
 }
 if err!=nil{return err}
 var topicID,threadID any
 if thread!=""{if _,err=availableThreadRoot(ctx,tx,room,thread);err!=nil{return err};threadID=thread}
 if topic!=""{if err=requireNativeTopic(ctx,tx,room,topic);err!=nil{return err};topicID=topic}
 p,err:=unreadForScope(ctx,tx,room,owner,topic,thread);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"readStateVersion":1,"conversationId":room,"userId":owner,"threadId":threadID,"topicId":topicID,"unreadCount":p.Count,"firstUnreadMessageId":p.First,"unreadExpirations":p.Expirations,"manualUnread":p.Manual});return nil
}
// nativeMessageReadState returns exactly the proof the native Info surfaces
// request. Missing, expired, revoked and foreign messages are indistinguishable.
func (s *server) nativeMessageReadState(w http.ResponseWriter, r *http.Request) error {
 privateNativeMessageResponse(w)
 owner, err := s.actor(r)
 if err != nil { return err }
 q := r.URL.Query()
 room, id := q.Get("conversationId"), r.PathValue("message")
 if q.Get("userId") == "" || !nativeHistoryID(room) || !nativeHistoryID(id) {
  return fail(http.StatusBadRequest, "Specify a message, conversation and viewer.")
 }
 if err := nativeUser(r, owner); err != nil { return err }
 ctx := r.Context()
 tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly:true, Isolation:sql.LevelRepeatableRead})
 if err != nil { return err }
 defer tx.Rollback()
 if err := validSession(ctx, tx, r, owner); err != nil { return err }
 var available bool
 if err := tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM messages m JOIN rooms r ON r.id=m.room_id WHERE r.id=$1 AND m.id=$3 AND "+nativeRoomVisible("$2")+" AND "+liveMessage+")", room, owner, id).Scan(&available); err != nil {
  return err
 }
 receipts := []string{}
 if available {
  receipts, err = nativeMessageReceipts(ctx, tx, room, owner, id)
  if err != nil { return err }
 }
 if err := tx.Commit(); err != nil { return err }
 respond(w, http.StatusOK, map[string]any{
  "messageReadStateVersion":1,"conversationId":room,"userId":owner,"messageId":id,
  "messageAvailable":available,"readByMembershipIds":receipts,
 })
 return nil
}

func(s *server) nativeMarkRead(w http.ResponseWriter,r *http.Request)error{
 return s.nativeMarkReadWithPrivacy(w,r,false)
}
func(s *server) nativeMarkReadPrivately(w http.ResponseWriter,r *http.Request)error{
 return s.nativeMarkReadWithPrivacy(w,r,true)
}
func(s *server) nativeMarkReadWithPrivacy(w http.ResponseWriter,r *http.Request,private bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 var b struct{UserID string `json:"userId"`;Mode string `json:"mode"`;MessageID *string `json:"messageId,omitempty"`;ReadIntent string `json:"readIntent"`}
 if err=decode(w,r,&b);err!=nil{return err};if b.UserID!=owner{return fail(403,"Account mismatch.")}
 if !oneOf(b.Mode,"visible","all")||len(b.ReadIntent)>128||b.Mode=="visible"&&(b.MessageID==nil||*b.MessageID=="")||b.Mode=="all"&&b.MessageID!=nil{return fail(400,"Invalid read action.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback();if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 rev,err:=attentionRevision(ctx,tx,room,owner);if err!=nil{return err};parts:=strings.Split(b.ReadIntent,".");if len(parts)!=2||len(parts[0])!=32||parts[1]!=membershipID(room,owner){return fail(410,"Read intent belongs to another membership.")}
 fresh:=parts[0]==rev
 var at time.Time
 if b.Mode=="visible"{
  err=tx.QueryRowContext(ctx,"SELECT created_at FROM messages m WHERE room_id=$1 AND id=$2 AND "+liveMessage,room,*b.MessageID).Scan(&at)
  if errors.Is(err,sql.ErrNoRows){respond(w,404,map[string]any{"error":"Message unavailable.","readRetirement":map[string]any{"version":1,"userId":owner,"conversationId":room,"messageId":b.MessageID,"readIntent":b.ReadIntent}});return nil};if err!=nil{return err}
 }else{
  if !fresh{return fail(409,"A newer read action has superseded this intent.")}
  if err=tx.QueryRowContext(ctx,"SELECT coalesce(max(m.created_at),now()) FROM messages m WHERE room_id=$1 AND "+liveMessage,room).Scan(&at);err!=nil{return err}
 }
 var focus any
 if b.MessageID!=nil{focus=*b.MessageID}
 privateObservation:=private
 if !privateObservation&&!fresh&&nativeGroupID(room){
  // A queued visible read can cross a Mask change. Keep its unread progress,
  // but do not turn a stale Mask-era intent into a newly public receipt.
  if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM native_mask_sessions WHERE room_id=$1 AND owner_id=$2)",room,owner).Scan(&privateObservation);err!=nil{return err}
 }
 publicChanged,err:=recordExactObservations(ctx,tx,room,owner,b.Mode,focus,nil,privateObservation);if err!=nil{return err}
 at,err=recordReadBoundary(ctx,tx,room,owner,at);if err!=nil{return err}
 if fresh{if b.Mode=="all"{err=rotateAttention(ctx,tx,room,owner,false)}else{_,err=tx.ExecContext(ctx,"UPDATE room_attention SET manual_unread=false WHERE room_id=$1 AND account_id=$2",room,owner)};if err!=nil{return err}}
 if err=emitAttention(ctx,tx,room,owner,publicChanged);err!=nil{return err}
 if err=s.queueNativeReadPush(ctx,tx,room,owner);err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 result:=map[string]any{"ok":true,"readReceiptVersion":3,"conversationId":room,"userId":owner,"mode":b.Mode,"messageId":b.MessageID,"readIntent":b.ReadIntent,"lastReadAt":at}
 if private{result["privateReadVersion"]=1}
 respond(w,200,result);return nil
}
func(s *server) nativeMarkUnread(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 var b struct{UserID string `json:"userId"`;On *bool `json:"on"`;ReadIntent string `json:"readIntent"`}
 if err=decode(w,r,&b);err!=nil{return err};if b.UserID!=owner{return fail(403,"Account mismatch.")};if b.On==nil{return fail(400,"Choose unread state.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback();if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 rev,err:=attentionRevision(ctx,tx,room,owner);if err!=nil{return err};if b.ReadIntent!=rev+"."+membershipID(room,owner){return fail(409,"A newer read action has superseded this intent.")}
 if err=rotateAttention(ctx,tx,room,owner,*b.On);err!=nil{return err};if err=emitAttention(ctx,tx,room,owner,false);err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"ok":true,"unreadReceiptVersion":2,"conversationId":room,"userId":owner,"manualUnread":*b.On,"readIntent":b.ReadIntent});return nil
}
