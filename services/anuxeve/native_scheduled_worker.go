package main

import(
 "context"
 "database/sql"
 "errors"
 "log"
 "time"
)

// Use the same account → room lock order as interactive sends. Delivery
// follows a committed intent, so no fabricated session token is involved.
func lockScheduledRoom(ctx context.Context,tx *sql.Tx,room,owner string)error{
 if nativeNotebookID(room){
  if err:=lockAccounts(ctx,tx,owner);err!=nil{return err}
  if err:=lockNativeGroupRow(ctx,tx,owner,room,false);err!=nil{return err}
  return nativeNotebookOwner(ctx,tx,owner,room)
 }
 if nativeGroupID(room){
  if err:=lockAccounts(ctx,tx,owner);err!=nil{return err}
  return lockNativeGroupRow(ctx,tx,owner,room,false)
 }
 var low,high string
 err:=tx.QueryRowContext(ctx,"SELECT low_id,high_id FROM rooms WHERE id=$1 AND retired_at IS NULL AND ($2=low_id OR $2=high_id)",room,owner).Scan(&low,&high)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Conversation unavailable.")}
 if err!=nil{return err}
 if err=lockAccounts(ctx,tx,low,high);err!=nil{return err}
 var visible bool
 err=tx.QueryRowContext(ctx,"SELECT r.retired_at IS NULL AND "+nativeRoomVisible("$2")+" FROM rooms r WHERE r.id=$1 FOR UPDATE",room,owner).Scan(&visible)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Conversation unavailable.")}
 if err!=nil{return err}
 if !visible{return fail(404,"Conversation unavailable.")}
 return nil
}

func(s *server) deliverNativeSchedule(ctx context.Context,id,room,owner string)error{
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()
 roomErr:=lockScheduledRoom(ctx,tx,room,owner)
 var scopeErr apiError
 if roomErr!=nil&&(!errors.As(roomErr,&scopeErr)||scopeErr.Status!=404){return roomErr}
 var body string
 var at,joined time.Time
 err=tx.QueryRowContext(ctx,`SELECT body,scheduled_at,joined_at FROM native_scheduled_messages
  WHERE id=$1 AND room_id=$2 AND owner_id=$3 AND sent_at IS NULL AND cancelled_at IS NULL
    AND next_attempt_at<=clock_timestamp() FOR UPDATE`,id,room,owner).Scan(&body,&at,&joined)
 if errors.Is(err,sql.ErrNoRows){return nil}
 if err!=nil{return err}
 reject:=func(reason string,retain bool)error{
  if err:=cancelNativeSchedule(ctx,tx,id,reason,retain);err!=nil{return err}
  if retain{
   if _,err:=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
  }
  return tx.Commit()
 }
 if roomErr!=nil{return reject("conversation-unavailable",false)}
 // The owner is locked by lockScheduledRoom. A stale due-list item
 // cannot deliver after the erasure boundary has committed.
 if processing,e:=nativeAccountProcessing(ctx,tx,owner);e!=nil{return e}else if processing{return reject("account-unavailable",false)}
 current,err:=composerMembership(ctx,tx,room,owner)
 if err!=nil{return err}
 if !current.Equal(joined){return reject("membership-changed",false)}
 if time.Since(at)>24*time.Hour{return reject("delivery-window-expired",true)}
 if ok,err:=nativeScheduleCanPost(ctx,tx,room,owner);err!=nil{return err}else if !ok{return reject("group-admin-required",true)}
 if masked,e:=activeNativeDeliveryMask(ctx,tx,room,owner);e!=nil{return e}else if masked{
  // This send was scheduled as named, not under an implicit mask. Let it
  // resume after end; the normal delivery-window check still expires it.
  if _,err=tx.ExecContext(ctx,`UPDATE native_scheduled_messages SET next_attempt_at=clock_timestamp()+interval '45 seconds'
    WHERE id=$1`,id);err!=nil{return err};return tx.Commit()
 }
 if err=reserveNativeGroupSend(ctx,tx,room,owner);err!=nil{
  var slow nativeSlowModeError
  if !errors.As(err,&slow){return err}
  if _,err=tx.ExecContext(ctx,`UPDATE native_scheduled_messages SET next_attempt_at=clock_timestamp()+make_interval(secs=>$2)
    WHERE id=$1`,id,float64(max(1,slow.seconds)));err!=nil{return err}
  return tx.Commit()
 }
 prefs,err:=readChatPrefs(ctx,tx,owner)
 if err!=nil{return err}
 messageID,err:=randomHex(16)
 if err!=nil{return err}
 // Internal idempotency key cannot collide with a caller-chosen operation.
 client:="scheduled_"+s.composerDigest("dispatch",id)
 msg,err:=scanMessage(tx.QueryRowContext(ctx,`INSERT INTO messages(id,room_id,sender_id,client_id,body,effect,expiry_seconds,expires_at,native_kind)
  VALUES($1,$2,$3,$4,$5,'none',$6,CASE WHEN $6=0 THEN NULL ELSE now()+make_interval(secs=>$6) END,'text') RETURNING `+messageColumns,
  messageID,room,owner,client,body,prefs.ExpirySeconds))
 if err!=nil{return err}
 if err=captureNativeMentions(ctx,tx,owner,room,msg);err!=nil{return err}
 if err=nativeRestoreArchivedRecipients(ctx,tx,room,owner);err!=nil{return err}
 if err=s.queueNativeMessagePush(ctx,tx,messageID,room);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,`UPDATE native_scheduled_messages SET sent_at=clock_timestamp(),body='' WHERE id=$1`,id);err!=nil{return err}
 return tx.Commit()
}

func(s *server) runNativeScheduleWorker(ctx context.Context){
 ticker:=time.NewTicker(3*time.Second)
 defer ticker.Stop()
 for{
  select{case <-ctx.Done():return;case <-ticker.C:}
  c,cancel:=context.WithTimeout(ctx,20*time.Second)
  rows,err:=s.db.QueryContext(c,`SELECT id,room_id,owner_id FROM native_scheduled_messages
    WHERE sent_at IS NULL AND cancelled_at IS NULL AND next_attempt_at<=clock_timestamp()
    ORDER BY next_attempt_at,id LIMIT 30`)
  if err!=nil{cancel();if ctx.Err()==nil{log.Print("native scheduled-message queue temporarily unavailable")};continue}
  type due struct{id,room,owner string}
  jobs:=make([]due,0,30)
  for rows.Next(){
   var job due
   if err=rows.Scan(&job.id,&job.room,&job.owner);err!=nil{break}
   jobs=append(jobs,job)
  }
  if err==nil{err=rows.Err()}
  rows.Close()
  if err==nil{
   for _,job:=range jobs{
    if c.Err()!=nil{break}
    if err:=s.deliverNativeSchedule(c,job.id,job.room,job.owner);err!=nil&&c.Err()==nil{
     // One bad or temporarily unavailable row must not pin the due scan.
     _,_=s.db.ExecContext(c,`UPDATE native_scheduled_messages SET next_attempt_at=clock_timestamp()+interval '30 seconds'
      WHERE id=$1 AND sent_at IS NULL AND cancelled_at IS NULL AND next_attempt_at<=clock_timestamp()`,job.id)
     log.Print("native scheduled-message delivery will retry")
    }
   }
  }
  cancel()
 }
}
