package main

import (
 "context"
 "database/sql"
 "errors"
 "log"
 "time"
)

// Controls are coalesced per device and room; a new mark-read or deletion
// arriving while a worker is sending keeps its own generation and retry lease.
// Former direct participants can receive a deletion-control wake about their
// own old room. This never reopens that room or allows access to its content.
const nativeRetiredPushScope = "r.retired_at IS NOT NULL AND r.group_name IS NULL AND d.account_id IN (r.low_id,r.high_id)"

func(s *server) queueNativeReadPush(ctx context.Context,tx *sql.Tx,room,owner string)error{
 return s.queueNativeReadPushScoped(ctx,tx,room,owner,false)
}

func(s *server) queueNativeRoomRetirementPush(ctx context.Context,tx *sql.Tx,room string)error{
 return s.queueNativeReadPushScoped(ctx,tx,room,"",true)
}

func(s *server) queueNativeReadPushScoped(ctx context.Context,tx *sql.Tx,room,owner string,retirement bool)error{
 if s.push==nil{return nil}
 scope:=nativeRoomVisible("d.account_id")
 if retirement{scope=nativeRetiredPushScope}
 generation,err:=randomHex(16)
 if err!=nil{return err}
 _,err=tx.ExecContext(ctx,`INSERT INTO native_push_read_outbox(room_id,device_id,device_revision,generation,expires_at)
 SELECT r.id,d.id,d.revision,$3,now()+interval '2 minutes'
 FROM rooms r
 JOIN LATERAL(
  SELECT r.low_id AS id WHERE r.group_name IS NULL
  UNION ALL SELECT r.high_id WHERE r.group_name IS NULL
  UNION ALL SELECT m.account_id FROM native_group_members m WHERE m.room_id=r.id AND m.left_at IS NULL AND r.group_name IS NOT NULL
 ) member ON ($2='' OR member.id=$2)
 JOIN native_push_devices d ON d.account_id=member.id
 JOIN sessions se ON se.token_hash=d.session_hash AND se.account_id=d.account_id
 WHERE r.id=$1 AND d.read_state_hints=1 AND se.revoked_at IS NULL AND se.expires_at>now()
 AND (($4 AND d.platform='android') OR ($5 AND d.platform='ios' AND d.apns_environment IS NOT NULL))
 AND `+scope+`
 ON CONFLICT(room_id,device_id) DO UPDATE SET device_revision=excluded.device_revision,
   generation=excluded.generation,expires_at=excluded.expires_at,attempts=0,
   next_attempt_at=least(native_push_read_outbox.next_attempt_at,excluded.next_attempt_at)`,
   room,owner,generation,s.push.firebase!=nil,s.push.apple!=nil)
 return err
}

type nativeReadPushJob struct {
 room,device,generation string
 attempt int
}

func(s *server) claimNativeReadPush(ctx context.Context)(nativeReadPushJob,error){
 var job nativeReadPushJob
 err:=s.db.QueryRowContext(ctx,`WITH next AS(
  SELECT q.room_id,q.device_id FROM native_push_read_outbox q
  JOIN native_push_devices d ON d.id=q.device_id
  WHERE q.next_attempt_at<=now() AND q.expires_at>now() AND q.attempts<4
   AND (($1 AND d.platform='android') OR ($2 AND d.platform='ios'))
  ORDER BY q.next_attempt_at,q.room_id,q.device_id LIMIT 1 FOR UPDATE OF q SKIP LOCKED
 ) UPDATE native_push_read_outbox q SET attempts=q.attempts+1,next_attempt_at=now()+interval '45 seconds'
 FROM next WHERE q.room_id=next.room_id AND q.device_id=next.device_id
 RETURNING q.room_id,q.device_id,q.generation,q.attempts`,s.push.firebase!=nil,s.push.apple!=nil).
 Scan(&job.room,&job.device,&job.generation,&job.attempt)
 return job,err
}

func(s *server) authorizedNativeReadPush(ctx context.Context,job nativeReadPushJob)(nativePushMessage,int64,bool,error){
 var notice nativePushMessage
 var tokenID string
 var encrypted []byte
 var revision int64
 err:=s.db.QueryRowContext(ctx,`SELECT d.platform,coalesce(d.apns_environment,''),d.token_id,d.token_ciphertext,
  d.revision,d.updated_at,r.id,d.account_id,q.expires_at
  FROM native_push_read_outbox q JOIN native_push_devices d ON d.id=q.device_id AND d.revision=q.device_revision
  JOIN rooms r ON r.id=q.room_id JOIN sessions se ON se.token_hash=d.session_hash AND se.account_id=d.account_id
  WHERE q.room_id=$1 AND q.device_id=$2 AND q.generation=$3 AND q.attempts=$4 AND q.expires_at>now()
    AND d.read_state_hints=1 AND se.revoked_at IS NULL AND se.expires_at>now()
    AND (`+nativeRoomVisible("d.account_id")+" OR ("+nativeRetiredPushScope+"))",job.room,job.device,job.generation,job.attempt).
  Scan(&notice.platform,&notice.environment,&tokenID,&encrypted,&revision,&notice.registrationUpdatedAt,&notice.room,&notice.recipient,&notice.expiresAt)
 if errors.Is(err,sql.ErrNoRows){return notice,0,false,nil}
 if err!=nil{return notice,0,false,err}
 token,ok:=s.openNativePushToken(encrypted,tokenID)
 if !ok{return notice,0,false,nil}
 notice.token,notice.kind=token,"read-state"
 return notice,revision,true,nil
}

func(s *server) sendNativeReadPush(ctx context.Context,job nativeReadPushJob)error{
 notice,revision,ready,err:=s.authorizedNativeReadPush(ctx,job)
 if err!=nil{return err}
 if !ready{return s.finishNativeReadPush(ctx,job,nativePushResult{})}
 bound:=notice
 notice.refreshDeliveryPolicy=func(ctx context.Context)(nativePushMessage,bool,error){
  latest,rev,eligible,err:=s.authorizedNativeReadPush(ctx,job)
  return latest,eligible&&rev==revision&&latest.platform==bound.platform&&
   latest.environment==bound.environment&&latest.recipient==bound.recipient&&latest.room==bound.room,err
 }
 result:=s.push.sendMessage(ctx,notice)
 if result.unregistered{
  if err:=s.pruneNativePushToken(ctx,job.device,revision,notice.registrationUpdatedAt,result.invalidatedAt);err!=nil{return err}
 }
 return s.finishNativeReadPush(ctx,job,result)
}

func(s *server) finishNativeReadPush(ctx context.Context,job nativeReadPushJob,result nativePushResult)error{
 const identity=` WHERE room_id=$1 AND device_id=$2 AND generation=$3 AND attempts=$4`
 if result.retry&&job.attempt<4{
  seconds:=nativePushRetrySeconds(result,5*(1<<(job.attempt-1)))
  _,err:=s.db.ExecContext(ctx,`UPDATE native_push_read_outbox SET next_attempt_at=least(expires_at,clock_timestamp()+make_interval(secs=>$5))`+identity,
   job.room,job.device,job.generation,job.attempt,seconds)
  return err
 }
 _,err:=s.db.ExecContext(ctx,`DELETE FROM native_push_read_outbox`+identity,job.room,job.device,job.generation,job.attempt)
 return err
}

func(s *server) runNativeReadPushWorker(ctx context.Context){
 for ctx.Err()==nil{
  c,cancel:=context.WithTimeout(ctx,22*time.Second)
  job,err:=s.claimNativeReadPush(c)
  if err==nil{err=s.sendNativeReadPush(c,job)}
  cancel()
  if err==nil{continue}
  delay:=time.Second
  if !errors.Is(err,sql.ErrNoRows)&&ctx.Err()==nil{
   log.Print("native read-state push queue temporarily unavailable")
   delay=5*time.Second
  }
  select{case <-ctx.Done():return;case <-time.After(delay):}
 }
}
