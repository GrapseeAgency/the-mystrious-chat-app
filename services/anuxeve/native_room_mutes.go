package main

import (
 "encoding/json"
 "net/http"
 "time"
)

// A verified receipt and the same timestamp in room summaries make mutes
// account-scoped across devices. The queue also drops pre-mute alerts on recheck.
func(s *server) nativeRoomMute(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b struct{
  UserID string `json:"userId"`
  Until json.RawMessage `json:"until"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if b.UserID!=owner{return fail(403,"Account mismatch.")}
 var preset *string
 if len(b.Until)==0||json.Unmarshal(b.Until,&preset)!=nil{return fail(400,"Choose a mute duration or null.")}
 if preset!=nil&&!oneOf(*preset,"8h","1w","always"){return fail(400,"Invalid mute duration.")}
 room,ctx:=r.PathValue("room"),r.Context()
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 var until *time.Time
 if preset==nil{
  _,err=tx.ExecContext(ctx,"DELETE FROM native_room_mutes WHERE room_id=$1 AND account_id=$2",room,owner)
 }else{
  var stamp time.Time
  err=tx.QueryRowContext(ctx,`INSERT INTO native_room_mutes(room_id,account_id,muted_until)
   VALUES($1,$2,CASE $3 WHEN '8h' THEN now()+interval '8 hours' WHEN '1w' THEN now()+interval '7 days' ELSE '9999-12-31T00:00:00Z'::timestamptz END)
   ON CONFLICT(room_id,account_id) DO UPDATE SET muted_until=excluded.muted_until RETURNING muted_until`,room,owner,*preset).Scan(&stamp)
  if err==nil{until=&stamp}
 }
 if err!=nil{return err}
 if preset!=nil{
  if _,err=tx.ExecContext(ctx,`DELETE FROM native_push_outbox q USING messages m,native_push_devices d
   WHERE q.message_id=m.id AND q.device_id=d.id AND m.room_id=$1 AND d.account_id=$2`,room,owner);err!=nil{return err}
 }
 if err=s.emitNativePersonalRoomUpdate(ctx,tx,room,owner);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 var stamp any
 if until!=nil{stamp=nativeStamp(*until)}
 respond(w,200,map[string]any{"ok":true,"conversationPreferenceVersion":1,"conversationId":room,"userId":owner,"mutePreset":preset,"mutedUntil":stamp})
 return nil
}
