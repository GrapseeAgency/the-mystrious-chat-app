package main

import (
 "context"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "encoding/json"
 "errors"
 "math"
 "net/http"
 "regexp"
 "strings"
 "time"
 "unicode/utf8"
)
var nativeMediaRE=regexp.MustCompile("^[a-f0-9]{32}\\.(jpg|png|webp|mp4|m4a|aac|webm|mp3|ogg|wav|pdf|zip|txt|csv)$")
func nativeMediaExt(m string)string{return map[string]string{"image/jpeg":"jpg","image/png":"png","image/webp":"webp","video/mp4":"mp4","audio/mp4":"m4a","audio/aac":"aac","audio/webm":"webm","audio/mpeg":"mp3","audio/ogg":"ogg","audio/wav":"wav","application/pdf":"pdf","application/zip":"zip","text/plain":"txt","text/csv":"csv"}[m]}
func validNativeMedia(m string,b []byte)bool{
 if nativeMediaExt(m)==""||len(b)==0{return false};k:=http.DetectContentType(b)
 switch m{
 case "text/plain","text/csv":return utf8.Valid(b)&&!strings.ContainsRune(string(b),0)
 case "audio/mp4":return k=="video/mp4"||k=="audio/mp4"
 case "audio/webm":return k=="video/webm"
 case "audio/ogg":return k=="application/ogg"||k=="audio/ogg"
 case "audio/wav":return k=="audio/wave"||k=="audio/wav"
 case "audio/aac":return len(b)>7&&b[0]==0xff&&b[1]&0xf6==0xf0
 default:return k==m
 }
}
func nativeReply(ctx context.Context,tx *sql.Tx,room,id string)(any,error){
 var body,name string;var deleted,expires *time.Time
 err:=tx.QueryRowContext(ctx,"SELECT CASE WHEN m.native_view_once THEN 'View-once photo' ELSE m.body END,a.name,m.deleted_at,m.expires_at FROM messages m JOIN accounts a ON a.id=m.sender_id WHERE m.id=$1 AND m.room_id=$2",id,room).Scan(&body,&name,&deleted,&expires)
 if errors.Is(err,sql.ErrNoRows){return nil,nil};if err!=nil{return nil,err}
 gone:=deleted!=nil||expires!=nil&&!expires.After(time.Now());if gone{body="Deleted message"}
 runes:=[]rune(body);if len(runes)>160{body=string(runes[:160])}
 return map[string]any{"id":id,"content":body,"senderName":name,"deleted":gone,"quoteVersion":1,"expiresAt":expires,"viewOnce":false},nil
}
type nativeSendInput struct{
 SenderID string `json:"senderId"`;ClientID string `json:"clientId"`;Content string `json:"content"`;Kind string `json:"kind,omitempty"`;Payload map[string]any `json:"payload,omitempty"`;ReplyToID *string `json:"replyToId,omitempty"`;ParentID *string `json:"parentId,omitempty"`;TopicID *string `json:"topicId,omitempty"`;ImagePath *string `json:"imagePath,omitempty"`;AudioPath *string `json:"audioPath,omitempty"`;DurationMS *float64 `json:"durationMs,omitempty"`;FilePath *string `json:"filePath,omitempty"`;FileName *string `json:"fileName,omitempty"`;FileSize *int64 `json:"fileSize,omitempty"`;ViewOnce bool `json:"viewOnce,omitempty"`;Anon bool `json:"anon,omitempty"`
}
func(s *server) nativeSend(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 var b nativeSendInput;if err=decode(w,r,&b);err!=nil{return err}
 return s.nativeSendOwned(w,r,owner,b)
}
func(s *server) nativeSendOwned(w http.ResponseWriter,r *http.Request,owner string,b nativeSendInput)error{
 ctx:=r.Context();room:=r.PathValue("room")
 if b.SenderID!=owner{return fail(403,"Account mismatch.")}
 if b.Kind==""{b.Kind="text"};if b.Anon||!oneOf(b.Kind,"text","image","audio","file","poll","sticker","location"){return fail(409,"This message mode is unavailable on the migration target.")}
 if b.ViewOnce&&b.Kind!="image"{return fail(400,"One-time access requires a photo.")}
 if b.ParentID!=nil&&(!nativeCursorID.MatchString(*b.ParentID)||b.TopicID!=nil){return fail(400,"Choose a valid thread without a separate topic.")}
 if b.TopicID!=nil&&!nativeCursorID.MatchString(*b.TopicID){return fail(400,"Invalid topic identity.")}
 b.Content=strings.TrimSpace(b.Content);if !clientIDRE.MatchString(b.ClientID)||utf8.RuneCountInString(b.Content)>8000{return fail(400,"Invalid message.")}
 var options []string
 var rich *string
 effect:="none"
 if b.Kind=="poll"{
  var err error
  options,err=normalizeNativePoll(b.Content,b.Payload);if err!=nil{return err}
  b.Payload=map[string]any{"question":b.Content,"options":options}
 }else if oneOf(b.Kind,"sticker","location"){
  payload,content,err:=normalizeNativeObject(b.Kind,b.Content,b.Payload);if err!=nil{return err}
  encoded,err:=json.Marshal(payload);if err!=nil{return err}
  rawPayload:=string(encoded)
  b.Payload,b.Content,rich=payload,content,&rawPayload
 }else if len(b.Payload)>0{v,ok:=b.Payload["effect"].(string);if b.Kind!="text"||len(b.Payload)!=1||!ok||!oneOf(v,"explosive","magic"){return fail(400,"Unsupported message effect.")};effect=v}
 var mediaPath *string;var ms *int64
 switch b.Kind{
 case "text","poll","sticker","location":if b.Content==""||b.ImagePath!=nil||b.AudioPath!=nil||b.FilePath!=nil||b.DurationMS!=nil||b.FileName!=nil||b.FileSize!=nil{return fail(400,"Invalid message content.")}
 case "image":mediaPath=b.ImagePath;if mediaPath==nil||b.AudioPath!=nil||b.FilePath!=nil||b.DurationMS!=nil||b.FileName!=nil||b.FileSize!=nil{return fail(400,"Invalid photo message.")}
 case "audio":mediaPath=b.AudioPath;if mediaPath==nil||b.ImagePath!=nil||b.FilePath!=nil||b.FileName!=nil||b.FileSize!=nil||b.DurationMS==nil||math.IsNaN(*b.DurationMS)||math.IsInf(*b.DurationMS,0)||*b.DurationMS<1||*b.DurationMS>600000{return fail(400,"Invalid voice note.")};v:=int64(math.Round(*b.DurationMS));ms=&v
 case "file":mediaPath=b.FilePath;if mediaPath==nil||b.ImagePath!=nil||b.AudioPath!=nil||b.DurationMS!=nil||b.FileName==nil||b.FileSize==nil||*b.FileSize<1||*b.FileSize>perFileLimit{return fail(400,"Invalid document.")};n:=cleanFilename(*b.FileName);if n==""||n!=*b.FileName||utf8.RuneCountInString(n)>120{return fail(400,"Invalid document name.")}
 }
 uploadID:="";rawPath:="";if mediaPath!=nil{rawPath=strings.TrimPrefix(*mediaPath,"/api/uploads/");if !nativeMediaRE.MatchString(rawPath){return fail(400,"Choose an owned staged attachment.")};uploadID=strings.SplitN(rawPath,".",2)[0];*mediaPath=rawPath}
 raw,err:=json.Marshal(b);if err!=nil{return err};h:=sha256.Sum256(raw);digest:=hex.EncodeToString(h[:])
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback();if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 if b.ParentID!=nil{if _,err=availableThreadRoot(ctx,tx,room,*b.ParentID);err!=nil{return err}}
 old,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND sender_id=$2 AND client_id=$3",room,owner,b.ClientID));status:=200
 if err==nil{
  if old.DeletedAt!=nil||old.ExpiresAt!=nil&&!old.ExpiresAt.After(time.Now()){return fail(410,"Message no longer available.")}
  var stored,legacy *string;var expiry int;if err=tx.QueryRowContext(ctx,"SELECT native_request_digest,request_digest,coalesce(requested_expiry_seconds,expiry_seconds) FROM messages WHERE id=$1",old.ID).Scan(&stored,&legacy,&expiry);err!=nil{return err}
  if stored!=nil{if *stored!=digest{return fail(409,"Send identity already used.")}}else if b.Kind!="text"||b.ReplyToID!=nil||b.ParentID!=nil||old.FileName!=nil||(legacy!=nil&&*legacy!=messageDigest(b.Content,effect,expiry))||(legacy==nil&&(old.Body!=b.Content||old.Effect!=effect)){return fail(409,"Send identity already used.")}
 }else if errors.Is(err,sql.ErrNoRows){
  if b.TopicID!=nil{if err=requireNativeTopic(ctx,tx,room,*b.TopicID);err!=nil{return err}}
  if err=reserveNativeGroupSend(ctx,tx,room,owner);err!=nil{return err}
  if b.ReplyToID!=nil{var yes bool;if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM messages m WHERE room_id=$1 AND id=$2 AND "+liveMessage+")",room,*b.ReplyToID).Scan(&yes);err!=nil{return err};if !yes{return fail(409,"Quoted message unavailable.")}}
  p,e:=readChatPrefs(ctx,tx,owner);if e!=nil{return e};id,e:=randomHex(16);if e!=nil{return e}
  var filename,kind *string;var size *int64;var bytes []byte;var mediaDigest string
  if uploadID!=""{
   err=tx.QueryRowContext(ctx,"SELECT media_type,payload,digest,size_bytes FROM native_story_uploads WHERE id=$1 AND owner_id=$2 AND story_id IS NULL AND message_id IS NULL AND expires_at>now() AND payload IS NOT NULL FOR UPDATE",uploadID,owner).Scan(&kind,&bytes,&mediaDigest,&size)
   if errors.Is(err,sql.ErrNoRows){return fail(404,"Staged attachment unavailable.")};if err!=nil{return err}
   if kind==nil||size==nil||rawPath!=uploadID+"."+nativeMediaExt(*kind){return fail(400,"Attachment mismatch.")}
   if b.Kind=="image"&&!strings.HasPrefix(*kind,"image/")||b.Kind=="audio"&&!strings.HasPrefix(*kind,"audio/")||b.Kind=="file"&&!(strings.HasPrefix(*kind,"application/")||strings.HasPrefix(*kind,"text/")){return fail(415,"Attachment type mismatch.")}
   filename=&rawPath;if b.Kind=="file"{if *size!=*b.FileSize{return fail(400,"Attachment size mismatch.")};filename=b.FileName}
  }
  body:=b.Content;if body==""{body=" "}
  old,err=scanMessage(tx.QueryRowContext(ctx,"INSERT INTO messages(id,room_id,sender_id,client_id,body,effect,expiry_seconds,expires_at,native_kind,native_request_digest,file_name,media_type,media_size,duration_ms,reply_to_id,native_rich_payload,native_topic_id,native_parent_id,native_view_once) VALUES($1,$2,$3,$4,$5,$6,$7,CASE WHEN $7=0 THEN NULL ELSE now()+make_interval(secs=>$7) END,$8,$9,$10,$11,$12,$13,$14,$15::jsonb,$16,$17,$18) RETURNING "+messageColumns,id,room,owner,b.ClientID,body,effect,p.ExpirySeconds,b.Kind,digest,filename,kind,size,ms,b.ReplyToID,rich,b.TopicID,b.ParentID,b.ViewOnce));if err!=nil{return err}
  if b.Kind=="poll"{if err=insertNativePoll(ctx,tx,id,options);err!=nil{return err}}
  if uploadID!=""{
   if _,err=tx.ExecContext(ctx,"INSERT INTO message_media(message_id,payload,digest) VALUES($1,$2,$3)",id,bytes,mediaDigest);err!=nil{return err}
   if _,err=tx.ExecContext(ctx,"UPDATE native_story_uploads SET message_id=$2,payload=NULL WHERE id=$1",uploadID,id);err!=nil{return err}
  }
  if err=nativeRestoreArchivedRecipients(ctx,tx,room,owner);err!=nil{return err}
  if err=s.queueNativeMessagePush(ctx,tx,id,room);err!=nil{return err};status=201
 }else{return err}
 v,err:=nativeMessage(ctx,tx,room,owner,old);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,status,map[string]any{"message":v});return nil
}
