package main

import (
 "context"
 "database/sql"
 "errors"
 "log"
 "time"
)

// A reply cannot alert beyond the lifetime of the thread it opens. The
// parent join and predicate are identical at enqueue and dispatch.
const nativePushThreadRootJoin = " LEFT JOIN messages parent ON parent.id=m.native_parent_id AND parent.room_id=m.room_id AND parent.native_parent_id IS NULL "
const nativePushThreadRootVisible = "(m.native_parent_id IS NULL OR (parent.id IS NOT NULL AND parent.deleted_at IS NULL AND (parent.expires_at IS NULL OR parent.expires_at>clock_timestamp())))"

// The saved message and its delivery requests commit together. No work is
// enqueued when neither provider is configured, and no replay queues twice.
// A reveal is an in-app event, never permission to alert about the original
// masked send on a lock screen, even if a legacy job is already queued.
func (s *server) queueNativeMessagePush(ctx context.Context,tx *sql.Tx,id,room string)error{
 if s.push==nil{return nil}
 _,err:=tx.ExecContext(ctx,`INSERT INTO native_push_outbox(message_id,device_id,device_revision,expires_at)
 SELECT m.id,d.id,d.revision,least(m.expires_at,parent.expires_at,now()+interval '5 minutes')
 FROM messages m JOIN rooms r ON r.id=m.room_id
 `+nativePushThreadRootJoin+`
 JOIN LATERAL (
  SELECT r.low_id AS account_id WHERE r.group_name IS NULL
  UNION ALL SELECT r.high_id WHERE r.group_name IS NULL
  UNION ALL SELECT member.account_id FROM native_group_members member WHERE member.room_id=r.id AND member.left_at IS NULL AND r.group_name IS NOT NULL
 ) recipient ON recipient.account_id<>m.sender_id
 JOIN native_push_devices d ON d.account_id=recipient.account_id
 JOIN sessions se ON se.token_hash=d.session_hash AND se.account_id=d.account_id
 JOIN accounts a ON a.id=d.account_id
 WHERE m.id=$1 AND r.id=$2 AND se.revoked_at IS NULL AND se.expires_at>now() AND a.presence<>'dnd'
 AND `+nativePushThreadRootVisible+`
 AND NOT EXISTS(SELECT 1 FROM native_mask_messages b WHERE b.message_id=m.id)
 AND (($3 AND d.platform='android') OR ($4 AND d.platform='ios' AND d.apns_environment IS NOT NULL))
 AND `+nativeRoomVisible("d.account_id")+`
 AND NOT EXISTS(SELECT 1 FROM native_room_mutes u WHERE u.room_id=r.id AND u.account_id=d.account_id AND u.muted_until>now())
 ON CONFLICT DO NOTHING`,id,room,s.push.firebase!=nil,s.push.apple!=nil)
 return err
}

type nativePushJob struct{
 message,device string
 attempt int
}

func (s *server) claimNativePush(ctx context.Context)(nativePushJob,error){
 var job nativePushJob
 err:=s.db.QueryRowContext(ctx,`WITH next AS (
  SELECT q.message_id,q.device_id FROM native_push_outbox q
  JOIN native_push_devices d ON d.id=q.device_id
  WHERE q.next_attempt_at<=now() AND q.expires_at>now() AND q.attempts<5
  AND (($1 AND d.platform='android') OR ($2 AND d.platform='ios'))
  ORDER BY q.next_attempt_at,q.message_id,q.device_id LIMIT 1 FOR UPDATE OF q SKIP LOCKED
 ) UPDATE native_push_outbox q SET attempts=q.attempts+1,next_attempt_at=now()+interval '45 seconds'
 FROM next WHERE q.message_id=next.message_id AND q.device_id=next.device_id
 RETURNING q.message_id,q.device_id,q.attempts`,s.push.firebase!=nil,s.push.apple!=nil).Scan(&job.message,&job.device,&job.attempt)
 return job,err
}

func (s *server) authorizedNativeMessagePush(ctx context.Context,job nativePushJob)(nativePushMessage,int64,bool,error){
 var notice nativePushMessage
 var digest string
 var ciphertext []byte
 var revision int64
 var start,end *int
 var zone *string
 // Reauthorize after claiming, not from the state at enqueue time. Jobs
 // contain identifiers only. A rebound device never inherits the old job.
 err:=s.db.QueryRowContext(ctx,`SELECT d.platform,coalesce(d.apns_environment,''),d.token_id,d.token_ciphertext,
  d.revision,d.updated_at,m.room_id,m.id,d.account_id,least(q.expires_at,m.expires_at,parent.expires_at),
  coalesce((p.extras->>'notifSound')::boolean,true) AND
   (d.platform<>'ios' OR coalesce(to_jsonb(d)->>'message_sound_enabled','true')='true'),
  coalesce((p.extras->>'notifVibrate')::boolean,false),
  CASE WHEN d.platform='ios' THEN coalesce(to_jsonb(d)->>'message_sound_pack','system') ELSE 'system' END,
  d.quiet_start,d.quiet_end,d.quiet_timezone,
  r.group_name IS NULL AND EXISTS(
   SELECT 1 FROM native_priority_contacts pc JOIN connections c
    ON ((c.low_id=pc.account_id AND c.high_id=pc.peer_id) OR (c.high_id=pc.account_id AND c.low_id=pc.peer_id))
    AND c.state='accepted' AND c.revision=pc.connection_revision
   WHERE pc.account_id=d.account_id AND pc.peer_id=m.sender_id AND pc.enabled
   AND (to_jsonb(pc)->>'enabled_since')::timestamptz <= m.created_at
   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE
    (b.blocker=d.account_id AND b.blocked=m.sender_id) OR
    (b.blocker=m.sender_id AND b.blocked=d.account_id))
  )
 FROM native_push_outbox q JOIN native_push_devices d ON d.id=q.device_id AND d.revision=q.device_revision
 JOIN messages m ON m.id=q.message_id JOIN rooms r ON r.id=m.room_id
 `+nativePushThreadRootJoin+`
 JOIN accounts a ON a.id=d.account_id
 JOIN sessions se ON se.token_hash=d.session_hash AND se.account_id=d.account_id
 LEFT JOIN native_settings p ON p.account_id=d.account_id
 WHERE q.message_id=$1 AND q.device_id=$2 AND q.attempts=$3 AND q.expires_at>now()
 AND a.presence<>'dnd' AND se.revoked_at IS NULL AND se.expires_at>now()
 AND `+nativePushThreadRootVisible+`
 AND NOT EXISTS(SELECT 1 FROM native_mask_messages b WHERE b.message_id=m.id)
 AND `+liveMessage+" AND "+nativeRoomVisible("d.account_id")+`
 AND NOT EXISTS(SELECT 1 FROM native_room_mutes u WHERE u.room_id=r.id AND u.account_id=d.account_id AND u.muted_until>now())
 AND NOT EXISTS(SELECT 1 FROM message_observations o WHERE o.message_id=m.id AND o.account_id=d.account_id)`,job.message,job.device,job.attempt).
 Scan(&notice.platform,&notice.environment,&digest,&ciphertext,&revision,&notice.registrationUpdatedAt,&notice.room,&notice.message,&notice.recipient,&notice.expiresAt,&notice.sound,&notice.vibrate,&notice.soundPack,&start,&end,&zone,&notice.priority)
 if errors.Is(err,sql.ErrNoRows){return notice,0,false,nil}
 if err!=nil{return notice,0,false,err}
 token,ok:=s.openNativePushToken(ciphertext,digest)
 if !ok{return notice,0,false,nil}
 notice.token=token
 if start!=nil&&end!=nil&&zone!=nil{
  hours:=nativeDeviceQuietHours{StartMinute:*start,EndMinute:*end,TimeZone:*zone}
  notice.quiet=hours.active(time.Now())
 }
 return notice,revision,true,nil
}

func (s *server) deliverNativePush(ctx context.Context,job nativePushJob)error{
 notice,revision,ready,err:=s.authorizedNativeMessagePush(ctx,job)
 if err!=nil{return err}
 if !ready{return s.finishNativePush(ctx,job,nativePushResult{})}
 platform,environment:=notice.platform,notice.environment
 // Provider token acquisition can wait on a network call or a shared cache
 // lock. Recheck every ordinary and priority message after that wait, with
 // the same claimed attempt, device binding and provider environment.
 notice.refreshDeliveryPolicy=func(ctx context.Context)(nativePushMessage,bool,error){
  latest,rev,ok,err:=s.authorizedNativeMessagePush(ctx,job)
  return latest,ok&&rev==revision&&latest.platform==platform&&latest.environment==environment,err
 }
 result:=s.push.sendMessage(ctx,notice)
 if result.unregistered{
  if err:=s.pruneNativePushToken(ctx,job.device,revision,notice.registrationUpdatedAt,result.invalidatedAt);err!=nil{return err}
 }
 return s.finishNativePush(ctx,job,result)
}

func (s *server) finishNativePush(ctx context.Context,job nativePushJob,result nativePushResult)error{
 if result.retry&&job.attempt<5{
  seconds:=nativePushRetrySeconds(result,5*(1<<(job.attempt-1)))
  _,err:=s.db.ExecContext(ctx,`UPDATE native_push_outbox SET next_attempt_at=least(expires_at,clock_timestamp()+make_interval(secs=>$4))
   WHERE message_id=$1 AND device_id=$2 AND attempts=$3`,job.message,job.device,job.attempt,seconds)
  return err
 }
 _,err:=s.db.ExecContext(ctx,`DELETE FROM native_push_outbox WHERE message_id=$1 AND device_id=$2 AND attempts=$3`,
  job.message,job.device,job.attempt)
 return err
}

func (s *server) runNativePushWorker(ctx context.Context){
 for ctx.Err()==nil{
  c,cancel:=context.WithTimeout(ctx,22*time.Second)
  job,err:=s.claimNativePush(c)
  if err==nil{err=s.deliverNativePush(c,job)}
  cancel()
  if err==nil{continue}
  delay:=time.Second
  if !errors.Is(err,sql.ErrNoRows)&&ctx.Err()==nil{
   log.Print("native push queue temporarily unavailable")
   delay=5*time.Second
  }
  select{case <-ctx.Done():return;case <-time.After(delay):}
 }
}


func(s *server) openNativePushToken(ciphertext []byte,digest string)(string,bool){
 box,err:=s.nativePushTokenCipher()
 if err!=nil||len(ciphertext)<box.NonceSize(){return "",false}
 token,err:=box.Open(nil,ciphertext[:box.NonceSize()],ciphertext[box.NonceSize():],[]byte(digest))
 return string(token),err==nil
}

func(s *server) pruneNativePushToken(ctx context.Context,device string,revision int64,registeredAt,invalidatedAt time.Time)error{
 // A provider rejection is evidence about the registration used to send,
 // never about any later confirmation of that device's token.
 var invalid any
 if !invalidatedAt.IsZero(){invalid=invalidatedAt}
 _,err:=s.db.ExecContext(ctx,`DELETE FROM native_push_devices WHERE id=$1 AND revision=$2 AND updated_at=$3
   AND ($4::timestamptz IS NULL OR updated_at<=$4)`,device,revision,registeredAt,invalid)
 return err
}
