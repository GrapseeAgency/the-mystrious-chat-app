package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode/utf16"
)

type nativeScheduleError struct{status int;code,client,message string}
func (e nativeScheduleError) Error()string{return e.message}

type nativeScheduledRow struct{
 ID string `json:"id"`
 Room string `json:"conversationId"`
 Body string `json:"content"`
 When time.Time `json:"scheduledAt"`
 Sent *time.Time `json:"sentAt"`
 Cancelled *time.Time `json:"cancelledAt"`
 Reason *string `json:"cancelledReason"`
}

const nativeScheduledColumns="id,room_id,body,scheduled_at,sent_at,cancelled_at,cancelled_reason"

func scanNativeSchedule(row scanner)(nativeScheduledRow,error){
 var s nativeScheduledRow
 err:=row.Scan(&s.ID,&s.Room,&s.Body,&s.When,&s.Sent,&s.Cancelled,&s.Reason)
 return s,err
}

func(s *server) nativeScheduleList(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 if r.URL.Query().Get("userId")!=owner{return fail(403,"Account mismatch.")}
 room,ctx:=r.PathValue("room"),r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var visible bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&visible);err!=nil{return err}
 if !visible{return fail(404,"Conversation unavailable.")}
 var at time.Time
 var tail string
 if r.URL.Query().Has("cursor"){
  cursor,err:=s.decodeNativeSync(r.URL.Query().Get("cursor"))
  if err!=nil{return err}
  if cursor.Room!=room||cursor.Owner!=owner||cursor.Topic!="scheduled"||!nativeCursorID.MatchString(cursor.AfterID)||cursor.AfterAt.IsZero(){return fail(400,"Invalid scheduled cursor.")}
  at,tail=cursor.AfterAt,cursor.AfterID
 }
 rows,err:=tx.QueryContext(ctx,"SELECT "+nativeScheduledColumns+" FROM native_scheduled_messages WHERE room_id=$1 AND owner_id=$2"+
  " AND sent_at IS NULL AND body<>'' AND ($3='' OR (scheduled_at,id)>($4,$3)) ORDER BY scheduled_at,id LIMIT 51",room,owner,tail,at)
 if err!=nil{return err}
 items:=make([]nativeScheduledRow,0,51)
 for rows.Next(){row,e:=scanNativeSchedule(rows);if e!=nil{rows.Close();return e};items=append(items,row)}
 err=rows.Err()
 rows.Close()
 if err!=nil{return err}
 more:=len(items)>50
 var next any
 if more{items=items[:50];last:=items[49];next=s.encodeNativeSync(nativeSyncCursor{Owner:owner,Room:room,Topic:"scheduled",AfterAt:last.When,AfterID:last.ID})}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"scheduleVersion":1,"userId":owner,"conversationId":room,"items":items,"hasMore":more,"nextCursor":next})
 return nil
}

func(s *server) nativeScheduleCreate(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b struct{Sender string `json:"senderId"`;Content string `json:"content"`;When string `json:"scheduledAt"`;Client string `json:"clientId"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Sender!=owner{return fail(403,"Account mismatch.")}
 if !clientIDRE.MatchString(b.Client)||strings.HasPrefix(b.Client,"legacy_schedule_"){return fail(400,"Use a valid scheduled-send identity.")}
 content:=strings.TrimSpace(b.Content)
 at,err:=time.Parse(time.RFC3339Nano,b.When)
 if err!=nil||content==""||len(utf16.Encode([]rune(content)))>8000||strings.ContainsRune(content,0){return fail(400,"Invalid scheduled message.")}
 at=at.UTC().Truncate(time.Millisecond)
 room,ctx:=r.PathValue("room"),r.Context()
 hash:=s.composerDigest("schedule",owner,room,content,at)
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 var stored string
 err=tx.QueryRowContext(ctx,`SELECT request_digest FROM native_scheduled_messages WHERE owner_id=$1 AND client_id=$2`,owner,b.Client).Scan(&stored)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
 replay:=err==nil
 var row nativeScheduledRow
 if replay{
  if stored!=hash{return fail(409,"This schedule identity was used for different instructions.")}
  row,err=scanNativeSchedule(tx.QueryRowContext(ctx,"SELECT "+nativeScheduledColumns+" FROM native_scheduled_messages WHERE owner_id=$1 AND client_id=$2",owner,b.Client))
  if err!=nil{return err}
  if row.Cancelled!=nil||row.Sent!=nil{return nativeScheduleError{410,"schedule_finished",b.Client,"The original schedule has already finished."}}
 }else{
  var previous bool
  err=tx.QueryRowContext(ctx,`SELECT (sent_at IS NOT NULL OR cancelled_at IS NOT NULL)
   FROM native_scheduled_messages WHERE owner_id=$1 AND request_digest=$2`,owner,hash).Scan(&previous)
  if err==nil{
   if previous{return nativeScheduleError{410,"schedule_finished",b.Client,"This exact schedule has already finished."}}
   return nativeScheduleError{409,"schedule_duplicate",b.Client,"An identical message is already scheduled."}
  }
  if !errors.Is(err,sql.ErrNoRows){return err}
  now:=time.Now()
  if at.Before(now.Add(30*time.Second))||at.After(now.Add(30*24*time.Hour)){return fail(400,"Choose a time between 30 seconds and 30 days away.")}
  if err=requireNamedDelivery(ctx,tx,room,owner);err!=nil{return err}
  if ok,err:=nativeScheduleCanPost(ctx,tx,room,owner);err!=nil{return err}else if !ok{return fail(403,"Only admins can schedule messages in this group.")}
  var count int
  if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_scheduled_messages WHERE owner_id=$1 AND sent_at IS NULL AND cancelled_at IS NULL",owner).Scan(&count);err!=nil{return err}
  if count>=100{return fail(429,"Too many messages are already scheduled.")}
  joined,err:=composerMembership(ctx,tx,room,owner)
  if err!=nil{return err}
  id,err:=randomHex(16)
  if err!=nil{return err}
  row,err=scanNativeSchedule(tx.QueryRowContext(ctx,`INSERT INTO native_scheduled_messages
   (id,room_id,owner_id,client_id,request_digest,joined_at,body,scheduled_at,next_attempt_at)
   VALUES($1,$2,$3,$4,$5,$6,$7,$8,$8) RETURNING `+nativeScheduledColumns,id,room,owner,b.Client,hash,joined,content,at))
  if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 status:=201
 if replay{status=200}
 respond(w,status,map[string]any{"scheduleVersion":1,"userId":owner,"conversationId":room,"clientId":b.Client,"replayed":replay,"item":row})
 return nil
}

func(s *server) nativeScheduleCancel(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b struct{Requester string `json:"requesterId"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Requester!=owner{return fail(403,"Account mismatch.")}
 id,ctx:=r.PathValue("schedule"),r.Context()
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 row,err:=scanNativeSchedule(tx.QueryRowContext(ctx,"SELECT "+nativeScheduledColumns+" FROM native_scheduled_messages WHERE id=$1 AND owner_id=$2 FOR UPDATE",id,owner))
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Scheduled message unavailable.")}
 if err!=nil{return err}
 if row.Sent!=nil{return nativeScheduleError{409,"schedule_already_sent",id,"This message was already sent."}}
 if err=cancelNativeSchedule(ctx,tx,id,"user-cancelled",false);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"scheduleVersion":1,"userId":owner,"conversationId":row.Room,"scheduledId":id,"ok":true,"cancelled":true})
 return nil
}

func nativeScheduleCanPost(ctx context.Context,tx *sql.Tx,room,owner string)(bool,error){
 if !nativeGroupID(room){return true,nil}
 var ok bool
 err:=tx.QueryRowContext(ctx,`SELECT NOT r.group_broadcast OR g.role='admin'
  FROM rooms r JOIN native_group_members g ON g.room_id=r.id AND g.account_id=$2 AND g.left_at IS NULL
  WHERE r.id=$1`,room,owner).Scan(&ok)
 return ok,err
}

func cancelNativeSchedule(ctx context.Context,tx *sql.Tx,id,why string,retain bool)error{
 _,err:=tx.ExecContext(ctx,`UPDATE native_scheduled_messages SET cancelled_at=coalesce(cancelled_at,clock_timestamp()),cancelled_reason=$2,
  body=CASE WHEN $3 THEN body ELSE '' END WHERE id=$1 AND sent_at IS NULL`,id,why,retain)
 return err
}
