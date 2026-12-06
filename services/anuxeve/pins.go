package main

import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "time"
)
// A live child is not independently accessible after its thread root is gone.
const livePinnedThreadRoot = `(m.native_parent_id IS NULL OR EXISTS (
 SELECT 1 FROM messages parent WHERE parent.id=m.native_parent_id AND parent.room_id=m.room_id
  AND parent.native_parent_id IS NULL AND parent.deleted_at IS NULL
  AND (parent.expires_at IS NULL OR parent.expires_at>now())
))`

func pinLimits(m membershipView)(int,int){
 if m.Tier=="elite"||m.Tier=="legacy"{return 30,20};return 5,3
}
func(s *server) pinConversation(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 var b struct{UserID string `json:"userId"`;Pinned *bool `json:"pinned"`}
 if err=decode(w,r,&b);err!=nil{return err};if b.UserID!=owner{return fail(403,"Account mismatch.")};if b.Pinned==nil{return fail(400,"Choose a pin state.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 var pinned *time.Time
 if err=tx.QueryRowContext(ctx,"SELECT (SELECT pinned_at FROM room_pins WHERE account_id=$1 AND room_id=$2)",owner,room).Scan(&pinned);err!=nil{return err}
 if *b.Pinned&&pinned==nil{
  m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err};limit,_:=pinLimits(m)
  var count int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM room_pins p JOIN rooms r ON r.id=p.room_id WHERE p.account_id=$1 AND "+nativeRoomVisible("$1"),owner).Scan(&count);err!=nil{return err}
  if count>=limit{return fail(409,"Conversation pin limit reached.")}
  var at time.Time;if err=tx.QueryRowContext(ctx,"INSERT INTO room_pins(account_id,room_id) VALUES($1,$2) RETURNING pinned_at",owner,room).Scan(&at);err!=nil{return err};pinned=&at
 }else if !*b.Pinned&&pinned!=nil{
  if _,err=tx.ExecContext(ctx,"DELETE FROM room_pins WHERE account_id=$1 AND room_id=$2",owner,room);err!=nil{return err};pinned=nil
 }
 if err=s.emitNativePersonalRoomUpdate(ctx,tx,room,owner);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ok":true,"conversationPreferenceVersion":1,"conversationId":room,"userId":owner,"pinned":pinned!=nil,"pinnedAt":pinned});return nil
}
func(s *server) pinnedMessages(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeUser(r,owner);err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT "+messageColumns+" FROM messages m WHERE room_id=$1 AND pinned_at IS NOT NULL AND NOT m.native_view_once AND "+liveMessage+" AND "+livePinnedThreadRoot+" ORDER BY pinned_at,id LIMIT 101",room)
 if err!=nil{return err};items:=[]message{}
 for rows.Next(){m,e:=scanMessage(rows);if e!=nil{rows.Close();return e};items=append(items,m)};err=rows.Err();rows.Close();if err!=nil{return err}
 complete:=len(items)<=100
 if !complete{items=items[:100]}
 out:=[]map[string]any{};for _,m:=range items{v,e:=nativeMessage(ctx,tx,room,owner,m);if e!=nil{return e};out=append(out,v)}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"messages":out,"ownerId":owner,"roomId":room,"pinSnapshotVersion":1,"complete":complete});return nil
}
func(s *server) pinMessageState(w http.ResponseWriter,r *http.Request)error{
 return s.changeMessagePinState(w,r,false)
}
func(s *server) reviewedUnpinMessage(w http.ResponseWriter,r *http.Request)error{
 return s.changeMessagePinState(w,r,true)
}
func(s *server) changeMessagePinState(w http.ResponseWriter,r *http.Request,reviewed bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("message")
 var b struct{UserID string `json:"userId"`;Pinned *bool `json:"pinned,omitempty"`;ExpectedPinnedAt string `json:"expectedPinnedAt,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err};if b.UserID!=owner{return fail(403,"Account mismatch.")}
 var expectedAt time.Time
 if reviewed{
  if b.Pinned!=nil||!nativeHistoryID(id)||!nativeHistoryID(r.URL.Query().Get("conversationId"))||len(b.ExpectedPinnedAt)>40{
   return fail(400,"Review the room and exact pin before removal.")
  }
  expectedAt,err=time.Parse(time.RFC3339Nano,b.ExpectedPinnedAt)
  if err!=nil||expectedAt.IsZero(){return fail(400,"Review the current pin before removal.")}
 }
 if reviewed||r.Method=="DELETE"{v:=false;b.Pinned=&v};if b.Pinned==nil{return fail(400,"Choose a pin state.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 var room string
 err=tx.QueryRowContext(ctx,"SELECT room_id FROM messages WHERE id=$1",id).Scan(&room);if errors.Is(err,sql.ErrNoRows){return fail(404,"Message unavailable.")};if err!=nil{return err}
 if expected,provided:=r.URL.Query()["conversationId"];provided&&(len(expected)!=1||expected[0]!=room){return fail(404,"Message unavailable.")}
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 if err=requireUnmaskedGroupAction(ctx,tx,room,owner);err!=nil{return err}
 m,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages m WHERE id=$1 AND room_id=$2 AND NOT m.native_view_once AND "+liveMessage+" AND "+livePinnedThreadRoot+" FOR UPDATE",id,room));if errors.Is(err,sql.ErrNoRows){return fail(404,"Message unavailable.")};if err!=nil{return err}
 if reviewed&&m.PinnedAt!=nil&&!m.PinnedAt.Equal(expectedAt){return fail(409,"The pin changed. Review the current pin before removing it.")}
 removed:=false
 if *b.Pinned&&m.PinnedAt==nil{
  tier,err:=membershipAt(ctx,tx,owner);if err!=nil{return err};_,limit:=pinLimits(tier)
  var count int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM messages m WHERE room_id=$1 AND pinned_at IS NOT NULL AND "+liveMessage+" AND "+livePinnedThreadRoot,room).Scan(&count);err!=nil{return err};if count>=limit{return fail(409,"Pinned message limit reached.")}
  m,err=scanMessage(tx.QueryRowContext(ctx,"UPDATE messages SET pinned_at=clock_timestamp(),pinned_by=$2,revision=revision+1 WHERE id=$1 RETURNING "+messageColumns,id,owner));if err!=nil{return err}
 }else if !*b.Pinned&&m.PinnedAt!=nil{
  m,err=scanMessage(tx.QueryRowContext(ctx,"UPDATE messages SET pinned_at=NULL,pinned_by=NULL,revision=revision+1 WHERE id=$1 RETURNING "+messageColumns,id));if err!=nil{return err}
  removed=true
 }
 v,err:=nativeMessage(ctx,tx,room,owner,m);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 pin:=map[string]any{"scopeVersion":1,"ownerId":owner,"roomId":room,"messageId":id,"pinned":*b.Pinned}
 if reviewed{pin["unpinReviewVersion"]=1;pin["expectedPinnedAt"]=b.ExpectedPinnedAt;pin["removed"]=removed}
 respond(w,200,map[string]any{"message":v,"pin":pin,"unpinned":!*b.Pinned});return nil
}
func analyticsAt(ctx context.Context,tx *sql.Tx,owner string,days int)(map[string]any,error){
 // Only aggregate currently retained records. Read counts exclude inferred
 // observations and viewers who currently opt out of receipts.
 var sent,received,observed,stories,views,connections int64
 err:=tx.QueryRowContext(ctx,`WITH visible_messages AS (
  SELECT m.id,m.room_id,m.sender_id FROM messages m JOIN rooms r ON r.id=m.room_id
  WHERE `+nativeRoomVisible("$1")+` AND `+liveMessage+`
   AND m.created_at>=now()-make_interval(days=>$2) AND NOT m.native_view_once
   AND NOT EXISTS(SELECT 1 FROM native_mask_messages masked WHERE masked.message_id=m.id)
 )
 SELECT
 (SELECT count(*) FROM visible_messages m WHERE m.sender_id=$1),
 (SELECT count(*) FROM visible_messages m WHERE m.sender_id<>$1),
 (SELECT count(*) FROM visible_messages m JOIN rooms r ON r.id=m.room_id WHERE m.sender_id=$1
  AND coalesce((SELECT read_receipts FROM chat_preferences WHERE account_id=$1),true)
  AND EXISTS(SELECT 1 FROM message_observations o WHERE o.message_id=m.id AND o.account_id<>$1 AND o.source IN ('visible','all') AND o.receipt_shared IS DISTINCT FROM false
   AND ((r.group_name IS NULL AND o.account_id IN (r.low_id,r.high_id))
    OR EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=o.account_id AND g.left_at IS NULL))
   AND coalesce((SELECT read_receipts FROM chat_preferences WHERE account_id=o.account_id),true)
   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=o.account_id) OR (b.blocked=$1 AND b.blocker=o.account_id)))),
 (SELECT count(*) FROM stories WHERE author_id=$1 AND expires_at>now() AND created_at>=now()-make_interval(days=>$2)),
 (SELECT count(*) FROM stories s JOIN story_views v ON v.story_id=s.id JOIN accounts u ON u.id=v.viewer_id
  WHERE s.author_id=$1 AND s.expires_at>now() AND s.created_at>=now()-make_interval(days=>$2)
   AND v.viewer_id<>$1 AND `+receiptAudience+`),
 (SELECT count(*) FROM connections c WHERE c.state='accepted' AND $1 IN (c.low_id,c.high_id)
  AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=c.low_id AND b.blocked=c.high_id) OR (b.blocked=c.low_id AND b.blocker=c.high_id)))`,owner,days).Scan(&sent,&received,&observed,&stories,&views,&connections)
 if err!=nil{return nil,err}
 return map[string]any{"sent":sent,"received":received,"confirmedReads":observed,"activeStories":stories,"visibleStoryReceipts":views,"connections":connections},nil
}
func(s *server) analytics(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 days:=7;switch r.URL.Query().Get("days"){case "","7":case "30":days=30;default:return fail(400,"Choose 7 or 30 days.")}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err}
 if !oneOf(m.Tier,"elite","legacy"){return fail(403,"Elite or Legacy membership required.")}
 result,err:=analyticsAt(ctx,tx,owner,days);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 respond(w,200,map[string]any{"ownerId":owner,"days":days,"tier":m.Tier,"metrics":result,"asOf":time.Now().UTC()});return nil
}
