package main

import (
 "context"
 "database/sql"
 "encoding/json"
 "errors"
 "net/http"
 "sort"
 "strings"
 "time"
)

type nativeForwardPrivacyRefusal struct{clientID string}

func(nativeForwardPrivacyRefusal) Error()string{return "Disappearing messages stay in their original chat."}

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

// Acquire all account locks before any room lock. Lock both rooms in the
// same order for A→B and B→A; ordinary sends, blocks and room retirement
// already acquire accounts before rooms. Discovery is not authorization:
// lockRoom still rechecks membership, retirement, blocks and the session.
func lockNativeForwardRooms(ctx context.Context,tx *sql.Tx,r *http.Request,owner,target,source string)(bool,error){
 if source==target{
  err:=lockRoom(ctx,tx,r,owner,target,false)
  return err==nil,err
 }
 accounts:=map[string]bool{owner:true}
 rows,err:=tx.QueryContext(ctx,`SELECT low_id,high_id FROM rooms
  WHERE id IN ($1,$2) AND group_name IS NULL AND $3 IN (low_id,high_id)`,target,source,owner)
 if err!=nil{return false,err}
 for rows.Next(){
  var low,high string
  if err=rows.Scan(&low,&high);err!=nil{rows.Close();return false,err}
  accounts[low],accounts[high]=true,true
 }
 if err=rows.Err();err!=nil{rows.Close();return false,err}
 if err=rows.Close();err!=nil{return false,err}
 ids:=make([]string,0,len(accounts));for id:=range accounts{ids=append(ids,id)}
 sort.Strings(ids)
 if err=lockAccounts(ctx,tx,ids...);err!=nil{return false,err}
 rooms:=[]string{target,source};sort.Strings(rooms)
 sourceAvailable:=true
 for _,room:=range rooms{
  if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{
   var denial apiError
   // A receipt already committed to the destination remains recoverable
   // after the original chat is deleted, blocked or left.
   if room==source&&errors.As(err,&denial)&&denial.Status==http.StatusNotFound{
    sourceAvailable=false
    continue
   }
   return false,err
  }
 }
 return sourceAvailable,nil
}

// Called only on a new write, after canonical account and room acquisition.
// An already committed client ID can settle without re-reading the source.
func verifyNativeForwardReview(ctx context.Context,tx *sql.Tx,owner string,b nativeSendInput,mediaPath *string)(message,error){
 f:=b.ForwardReview
 unavailable:=fail(409,"The original message changed or is no longer available.")
 // An app-created durable copy cannot extend the life of timed content.
 // Inspect only the timer after current room authorization, and before
 // loading its body or attachment into the destination transaction.
 var timed bool
 err:=tx.QueryRowContext(ctx,`SELECT m.expires_at IS NOT NULL OR EXISTS(SELECT 1 FROM messages root
  WHERE root.id=m.native_parent_id AND root.room_id=m.room_id AND root.expires_at IS NOT NULL)
  FROM messages m WHERE m.id=$1 AND m.room_id=$2 AND NOT m.native_view_once
  AND NOT EXISTS(SELECT 1 FROM native_mask_messages WHERE message_id=m.id)
  AND NOT EXISTS(SELECT 1 FROM blocks WHERE (blocker=$3 AND blocked=m.sender_id) OR (blocker=m.sender_id AND blocked=$3))`,
  f.MessageID,f.RoomID,owner).Scan(&timed)
 if errors.Is(err,sql.ErrNoRows){return message{},unavailable};if err!=nil{return message{},err}
 if timed{return message{},nativeForwardPrivacyRefusal{clientID:b.ClientID}}
 m,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+` FROM messages m WHERE id=$1 AND room_id=$2
  AND NOT native_view_once AND `+liveMessage+` AND NOT EXISTS(SELECT 1 FROM native_mask_messages WHERE message_id=m.id)
  AND NOT EXISTS(SELECT 1 FROM blocks WHERE (blocker=$3 AND blocked=m.sender_id) OR (blocker=m.sender_id AND blocked=$3)) FOR SHARE`,f.MessageID,f.RoomID,owner))
 if errors.Is(err,sql.ErrNoRows){return message{},unavailable};if err!=nil{return message{},err}
 stamp:=m.CreatedAt;if m.EditedAt!=nil{stamp=*m.EditedAt}
 expected,err:=time.Parse(time.RFC3339Nano,f.UpdatedAt)
 if err!=nil||!stamp.Equal(expected)||!nativeThreadRootAlive(m,time.Now())||m.Effect==whisperlineEffect{return message{},unavailable}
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
