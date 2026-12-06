package main

import (
 "context"
 "database/sql"
 "encoding/json"
 "errors"
 "net/http"
 "strings"
 "time"
)

type nativeForwardReview struct {
 RoomID string `json:"roomId"`
 MessageID string `json:"messageId"`
 UpdatedAt string `json:"updatedAt"`
 ParentID *string `json:"parentId,omitempty"`
 TopicID *string `json:"topicId,omitempty"`
}

func(s *server) nativeReviewedForward(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 var b nativeSendInput
 if err=decode(w,r,&b);err!=nil{return err}
 f:=b.ForwardReview
 if f==nil||!nativeHistoryID(f.RoomID)||!nativeHistoryID(f.MessageID)||
  f.ParentID!=nil&&!nativeHistoryID(*f.ParentID)||f.TopicID!=nil&&!nativeHistoryID(*f.TopicID)||
  !nativeHistoryID(r.PathValue("room"))||len(f.UpdatedAt)>40||
  b.MaskSessionID!=nil||b.Anon||b.ViewOnce||b.ParentID!=nil||b.ReplyToID!=nil||b.TopicID!=nil||
  !oneOf(b.Kind,"text","image","audio","file","sticker","location"){
  return fail(400,"Review the original message and destination before forwarding.")
 }
 if at,e:=time.Parse(time.RFC3339Nano,f.UpdatedAt);e!=nil||at.IsZero(){
  return fail(400,"Review the original message version before forwarding.")
 }
 return s.nativeSendOwned(w,r,owner,b)
}

// Called only for a new destination write after the immutable request digest
// check. An already committed client ID can settle without re-reading the source.
func verifyNativeForwardReview(ctx context.Context,tx *sql.Tx,r *http.Request,owner,room string,b nativeSendInput,mediaPath *string)(message,error){
 f:=b.ForwardReview
 unavailable:=fail(409,"The original message changed or is no longer available.")
 if f.RoomID!=room{
  if err:=lockRoom(ctx,tx,r,owner,f.RoomID,false);err!=nil{return message{},err}
 }
 m,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+` FROM messages m WHERE id=$1 AND room_id=$2
  AND NOT native_view_once AND `+liveMessage+` AND NOT EXISTS(SELECT 1 FROM native_mask_messages WHERE message_id=m.id)
  AND NOT EXISTS(SELECT 1 FROM blocks WHERE (blocker=$3 AND blocked=m.sender_id) OR (blocker=m.sender_id AND blocked=$3)) FOR SHARE`,f.MessageID,f.RoomID,owner))
 if errors.Is(err,sql.ErrNoRows){return message{},unavailable};if err!=nil{return message{},err}
 stamp:=m.CreatedAt;if m.EditedAt!=nil{stamp=*m.EditedAt}
 expected,err:=time.Parse(time.RFC3339Nano,f.UpdatedAt)
 if err!=nil||!stamp.Equal(expected)||m.Effect==whisperlineEffect{return message{},unavailable}
 wire,err:=nativeMessage(ctx,tx,f.RoomID,owner,m);if err!=nil{return message{},err}
 parent,_:=wire["parentId"].(*string);topic,_:=wire["topicId"].(*string)
 if !sameForwardID(parent,f.ParentID)||!sameForwardID(topic,f.TopicID){return message{},unavailable}
 if parent!=nil{if _,err=availableThreadRoot(ctx,tx,f.RoomID,*parent);err!=nil{return message{},err}}
 text,_:=wire["content"].(string)
 if wire["kind"]!=b.Kind||strings.TrimSpace(text)!=b.Content{return message{},unavailable}
 var payload map[string]any
 if encoded,ok:=wire["payload"].(string);ok&&encoded!=""{
  if json.Unmarshal([]byte(encoded),&payload)!=nil{return message{},unavailable}
 }
 left,e:=json.Marshal(payload);if e!=nil{return message{},e}
 right,e:=json.Marshal(b.Payload);if e!=nil{return message{},e}
 if len(payload)!=0||len(b.Payload)!=0{
  if string(left)!=string(right){return message{},unavailable}
 }
 if mediaPath!=nil{
  if m.FileName==nil||m.MediaType==nil||m.MediaSize==nil{return message{},unavailable}
  key:=map[string]string{"image":"imagePath","audio":"audioPath","file":"filePath"}[b.Kind]
  canonical,_:=wire[key].(string)
  clean:=func(s string)string{return strings.TrimPrefix(s,"/api/uploads/")}
  if canonical==""||clean(canonical)!=clean(*mediaPath){return message{},unavailable}
  if b.Kind=="file"&&(*m.FileName!=*b.FileName||*m.MediaSize!=*b.FileSize){return message{},unavailable}
  if b.Kind=="audio"{
   duration,_:=wire["durationMs"].(*int64)
   if duration==nil||float64(*duration)!=*b.DurationMS{return message{},unavailable}
  }
 }
 if f.ParentID==nil&&f.TopicID!=nil{
  if err:=requireNativeTopic(ctx,tx,f.RoomID,*f.TopicID);err!=nil{return message{},err}
 }
 return m,nil
}

func sameForwardID(a,b *string)bool{
 if a==nil||b==nil{return a==nil&&b==nil}
 return *a==*b
}
