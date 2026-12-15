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
var nativeMediaRE=regexp.MustCompile("^[a-f0-9]{32}\\.(jpg|png|webp|gif|mp4|m4a|aac|webm|mp3|ogg|wav|pdf|zip|txt|csv)$")
func nativeMediaExt(m string)string{return map[string]string{"image/jpeg":"jpg","image/png":"png","image/webp":"webp","image/gif":"gif","video/mp4":"mp4","audio/mp4":"m4a","audio/aac":"aac","audio/webm":"webm","audio/mpeg":"mp3","audio/ogg":"ogg","audio/wav":"wav","application/pdf":"pdf","application/zip":"zip","text/plain":"txt","text/csv":"csv"}[m]}
func validNativeMedia(m string,b []byte)bool{
 if nativeMediaExt(m)==""||len(b)==0{return false};k:=http.DetectContentType(b)
 switch m{
 case "image/gif":return k==m&&validAttachmentGIF(b)
 case "text/plain","text/csv":return utf8.Valid(b)&&!strings.ContainsRune(string(b),0)
 case "audio/mp4":return k=="video/mp4"||k=="audio/mp4"
 case "audio/mpeg":
  // http.DetectContentType recognizes ID3; also accept a plausible
  // non-ID3 MPEG frame header from the native audio-only importer.
  return k==m||len(b)>=12&&b[0]==0xff&&b[1]&0xe0==0xe0&&b[1]&0x18!=0x08&&b[1]&0x06!=0&&b[2]&0xf0!=0&&b[2]&0xf0!=0xf0
 case "audio/webm":return k=="video/webm"
 case "audio/ogg":return k=="application/ogg"||k=="audio/ogg"
 case "audio/wav":return k=="audio/wave"||k=="audio/wav"
 case "audio/aac":return len(b)>7&&b[0]==0xff&&b[1]&0xf6==0xf0
 default:return k==m
 }
}
func nativeReply(ctx context.Context,tx *sql.Tx,room,id,viewer string)(any,error){
 var body,name string;var deleted,expires,edited *time.Time;var maskSession,rootID *string;var magicCovered,viewOnce bool
 err:=tx.QueryRowContext(ctx,`SELECT CASE
   WHEN m.native_view_once THEN 'View-once photo'
   WHEN m.effect='magic' AND coalesce(m.native_kind,'text')='text' THEN 'Magic message'
   WHEN m.effect='explosive' AND coalesce(m.native_kind,'text')='text' THEN 'Explosive letters'
   WHEN m.effect='whisperline' THEN 'Whisperline note'
   ELSE m.body END,
  coalesce(s.alias,a.name),m.deleted_at,least(m.expires_at,parent.expires_at),s.id,
  m.effect='magic' AND coalesce(m.native_kind,'text')='text',
  m.native_view_once,m.edited_at,m.native_parent_id
  FROM messages m JOIN accounts a ON a.id=m.sender_id
  LEFT JOIN messages parent ON parent.id=m.native_parent_id AND parent.room_id=m.room_id
  LEFT JOIN native_mask_messages b ON b.message_id=m.id LEFT JOIN native_mask_sessions s ON s.id=b.session_id
  WHERE m.id=$1 AND m.room_id=$2
    AND (m.native_parent_id IS NULL OR (parent.id IS NOT NULL AND parent.native_parent_id IS NULL AND parent.deleted_at IS NULL))
    AND NOT EXISTS(SELECT 1 FROM blocks b2 WHERE
       (b2.blocker=$3 AND b2.blocked IN (m.sender_id,parent.sender_id)) OR
       (b2.blocked=$3 AND b2.blocker IN (m.sender_id,parent.sender_id)))`,id,room,viewer).
   Scan(&body,&name,&deleted,&expires,&maskSession,&magicCovered,&viewOnce,&edited,&rootID)
 if errors.Is(err,sql.ErrNoRows){
  // This exact reply-to pointer already belongs to a readable message. A
  // certified unavailable snippet retracts any cached quote; omission would
  // preserve the old author and text. Don't distinguish missing from blocked.
  return map[string]any{"id":id,"content":"","senderName":"","deleted":true,
   "quoteVersion":1,"expiresAt":nil,"viewOnce":false},nil
 }
 if err!=nil{return nil,err}
 gone:=deleted!=nil||expires!=nil&&!expires.After(time.Now())
 if gone{body="";name="";maskSession=nil;rootID=nil;edited=nil}
 runes:=[]rune(body);if len(runes)>160{body=string(runes[:160])}
 return map[string]any{"id":id,"content":body,"senderName":name,"deleted":gone,"quoteVersion":1,
  "expiresAt":expires,"viewOnce":viewOnce,"maskSessionId":maskSession,"magicCovered":magicCovered&&!gone,
  "sourceRootId":rootID,"sourceEditedAt":edited},nil
}
type nativeSendInput struct{
 SenderID string `json:"senderId"`;ClientID string `json:"clientId"`;Content string `json:"content"`;Kind string `json:"kind,omitempty"`;Payload map[string]any `json:"payload,omitempty"`;ReplyToID *string `json:"replyToId,omitempty"`;ParentID *string `json:"parentId,omitempty"`;TopicID *string `json:"topicId,omitempty"`;ImagePath *string `json:"imagePath,omitempty"`;AudioPath *string `json:"audioPath,omitempty"`;DurationMS *float64 `json:"durationMs,omitempty"`;FilePath *string `json:"filePath,omitempty"`;FileName *string `json:"fileName,omitempty"`;FileSize *int64 `json:"fileSize,omitempty"`;ViewOnce bool `json:"viewOnce,omitempty"`;Anon bool `json:"anon,omitempty"`;MaskSessionID *string `json:"maskSessionId,omitempty"`; ForwardReview *nativeForwardReview `json:"forwardReview,omitempty"`
}
func(s *server) nativeSend(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 var b nativeSendInput;if err=decode(w,r,&b);err!=nil{return err}
 if b.MaskSessionID!=nil{return fail(400,"Use the dedicated mask transport; nothing was sent.")}
 if b.ForwardReview!=nil{return fail(400,"Use the reviewed forwarding route; nothing was sent.")}
 return s.nativeSendOwned(w,r,owner,b)
}
func(s *server) nativeMaskedSend(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 if !s.maskTransportEnabled||r.URL.Query().Get("maskVersion")!=nativeMaskClientVersion{return fail(404,"Masked sending is unavailable.")}
 owner,err:=s.actor(r);if err!=nil{return err}
 var b nativeSendInput;if err=decode(w,r,&b);err!=nil{return err}
 if b.MaskSessionID==nil||b.ForwardReview!=nil{return fail(400,"Choose an active mask; nothing was sent.")}
 return s.nativeSendOwned(w,r,owner,b)
}
func(s *server) nativeSendOwned(w http.ResponseWriter,r *http.Request,owner string,b nativeSendInput)error{
 ctx:=r.Context();room:=r.PathValue("room")
 if b.SenderID!=owner{return fail(403,"Account mismatch.")}
 if b.Kind==""{b.Kind="text"};if b.Anon||!oneOf(b.Kind,"text","image","audio","file","poll","sticker","location"){return fail(409,"This message mode is unavailable on the migration target.")}
 if b.ViewOnce&&b.Kind!="image"{return fail(400,"One-time access requires a photo.")}
 if b.MaskSessionID!=nil{
  if !nativeGroupID(room)||!nativeMaskRevealSessionID.MatchString(*b.MaskSessionID)||b.Kind!="text"||b.ParentID!=nil||b.TopicID!=nil||b.ReplyToID!=nil||len(b.Payload)!=0{
   return fail(400,"A mask requires an ordinary top-level group text.")
  }
 }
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
 }else if len(b.Payload)>0{v,ok:=b.Payload["effect"].(string);if b.Kind!="text"||len(b.Payload)!=1||!ok||!oneOf(v,"explosive","magic",emojiBurstEffect,whisperlineEffect,"soundword",emojiPopEffect,"confetti","lasers","echo","sparkles"){return fail(400,"Unsupported message effect.")};if v==emojiBurstEffect&&!validBurstEmoji(b.Content){return fail(400,"Choose a reaction object from the gallery.")};if v==emojiPopEffect&&!validPopEmoji(b.Content){return fail(400,"Choose one explosive emoji from the palette.")};effect=v}
 var mediaPath *string;var ms *int64
 switch b.Kind{
 case "text","poll","sticker","location":if b.Content==""||b.ImagePath!=nil||b.AudioPath!=nil||b.FilePath!=nil||b.DurationMS!=nil||b.FileName!=nil||b.FileSize!=nil{return fail(400,"Invalid message content.")}
 case "image":mediaPath=b.ImagePath;if mediaPath==nil||b.AudioPath!=nil||b.FilePath!=nil||b.DurationMS!=nil||b.FileName!=nil||b.FileSize!=nil{return fail(400,"Invalid photo message.")}
 case "audio":mediaPath=b.AudioPath;if mediaPath==nil||b.ImagePath!=nil||b.FilePath!=nil||b.FileName!=nil||b.FileSize!=nil||b.DurationMS==nil||math.IsNaN(*b.DurationMS)||math.IsInf(*b.DurationMS,0)||*b.DurationMS<1||*b.DurationMS>600000{return fail(400,"Invalid voice note.")};v:=int64(math.Round(*b.DurationMS));ms=&v
 case "file":mediaPath=b.FilePath;if mediaPath==nil||b.ImagePath!=nil||b.AudioPath!=nil||b.DurationMS!=nil||b.FileName==nil||b.FileSize==nil||*b.FileSize<1||*b.FileSize>perFileLimit{return fail(400,"Invalid document.")};n:=cleanFilename(*b.FileName);if n==""||n!=*b.FileName||utf8.RuneCountInString(n)>120{return fail(400,"Invalid document name.")}
 }
 uploadID:="";rawPath:="";if mediaPath!=nil&&b.ForwardReview==nil{rawPath=strings.TrimPrefix(*mediaPath,"/api/uploads/");if !nativeMediaRE.MatchString(rawPath){return fail(400,"Choose an owned staged attachment.")};uploadID=strings.SplitN(rawPath,".",2)[0];*mediaPath=rawPath}
 raw,err:=json.Marshal(b);if err!=nil{return err};h:=sha256.Sum256(raw);digest:=hex.EncodeToString(h[:])
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 sourceAvailable:=false
 if b.ForwardReview!=nil{
  var committed bool
  // This is only a lock-path hint. The destination is subsequently locked,
  // authorized, and the exact digest and non-retired message checked again.
  if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM messages
   WHERE room_id=$1 AND sender_id=$2 AND client_id=$3 AND native_request_digest=$4)`,
   room,owner,b.ClientID,digest).Scan(&committed);err!=nil{return err}
  if committed{err=lockRoom(ctx,tx,r,owner,room,false)}else{
   sourceAvailable,err=lockNativeForwardRooms(ctx,tx,r,owner,room,b.ForwardReview.RoomID)
  }
 }else{err=lockRoom(ctx,tx,r,owner,room,false)}
 if err!=nil{return err}
 if b.ParentID!=nil{if _,err=availableThreadRoot(ctx,tx,room,*b.ParentID);err!=nil{return err}}
 old,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND sender_id=$2 AND client_id=$3",room,owner,b.ClientID));status:=200
 if err==nil{
  if old.DeletedAt!=nil||old.ExpiresAt!=nil&&!old.ExpiresAt.After(time.Now()){return fail(410,"Message no longer available.")}
  // A matching legacy body or digest never establishes masked delivery.
  // Confirm the actual binding before using the existing operation as a receipt.
  if err=checkNativeSendMask(ctx,tx,old.ID,b.MaskSessionID);err!=nil{return err}
  var stored,legacy *string;var expiry int;if err=tx.QueryRowContext(ctx,"SELECT native_request_digest,request_digest,coalesce(requested_expiry_seconds,expiry_seconds) FROM messages WHERE id=$1",old.ID).Scan(&stored,&legacy,&expiry);err!=nil{return err}
  if stored!=nil{if *stored!=digest{return fail(409,"Send identity already used.")}}else if b.ForwardReview!=nil||b.Kind!="text"||b.ReplyToID!=nil||b.ParentID!=nil||old.FileName!=nil||(legacy!=nil&&*legacy!=messageDigest(b.Content,effect,expiry))||(legacy==nil&&(old.Body!=b.Content||old.Effect!=effect)){return fail(409,"Send identity already used.")}
 }else if errors.Is(err,sql.ErrNoRows){
  if b.MaskSessionID!=nil&&!s.maskTransportEnabled{return fail(409,"Masked sending is unavailable; nothing was sent.")}
  if b.MaskSessionID==nil{if err=requireNamedDelivery(ctx,tx,room,owner);err!=nil{return err}}
  if effect==whisperlineEffect{
   if nativeNotebookID(room){return fail(400,"Whisperline is for conversations with another person.")}
   if b.TopicID!=nil{return fail(400,"Whisperline is for private chats only.")}
   if err=allowWhisperlineSend(ctx,tx,room,owner);err!=nil{return err}
  }
  if b.TopicID!=nil{if err=requireNativeTopic(ctx,tx,room,*b.TopicID);err!=nil{return err}}
  if err=reserveNativeGroupSend(ctx,tx,room,owner);err!=nil{return err}
  if b.ReplyToID!=nil{
   if !nativeHistoryID(*b.ReplyToID){return fail(400,"Choose a valid quoted message.")}
   snippet,e:=nativeReply(ctx,tx,room,*b.ReplyToID,owner);if e!=nil{return e}
   quote,ok:=snippet.(map[string]any)
   if !ok||quote["deleted"]!=false{return fail(409,"Quoted message unavailable.")}
  }
  p,e:=readChatPrefs(ctx,tx,owner);if e!=nil{return e};id,e:=randomHex(16);if e!=nil{return e}
  var filename,kind *string;var size *int64;var bytes []byte;var mediaDigest string
  var forwardMediaID string
  if b.ForwardReview!=nil{
   if !sourceAvailable{return fail(409,"The original message changed or is no longer available.")}
   source,e:=verifyNativeForwardReview(ctx,tx,owner,b,mediaPath)
   if e!=nil{return e}
   if mediaPath!=nil{filename,kind,size=source.FileName,source.MediaType,source.MediaSize;forwardMediaID=source.ID}
  }
  if uploadID!=""{
   err=tx.QueryRowContext(ctx,"SELECT media_type,payload,digest,size_bytes FROM native_story_uploads WHERE id=$1 AND owner_id=$2 AND story_id IS NULL AND message_id IS NULL AND expires_at>now() AND payload IS NOT NULL FOR UPDATE",uploadID,owner).Scan(&kind,&bytes,&mediaDigest,&size)
   if errors.Is(err,sql.ErrNoRows){return fail(404,"Staged attachment unavailable.")};if err!=nil{return err}
   if kind==nil||size==nil||rawPath!=uploadID+"."+nativeMediaExt(*kind){return fail(400,"Attachment mismatch.")}
   if b.Kind=="image"&&!strings.HasPrefix(*kind,"image/")||b.Kind=="audio"&&!strings.HasPrefix(*kind,"audio/")||b.Kind=="file"&&!(strings.HasPrefix(*kind,"application/")||strings.HasPrefix(*kind,"text/")){return fail(415,"Attachment type mismatch.")}
   if b.ViewOnce&&*kind=="image/gif"{return fail(415,"One-time access requires a still photo.")}
   filename=&rawPath;if b.Kind=="file"{if *size!=*b.FileSize{return fail(400,"Attachment size mismatch.")};filename=b.FileName}
  }
  body:=b.Content;if body==""{body=" "}
  // Mask audience time is measured after acquiring the room lock, not at
  // transaction start; a member admitted just before this send belongs to it.
  old,err=scanMessage(tx.QueryRowContext(ctx,"WITH sent AS (SELECT CASE WHEN $19::boolean THEN clock_timestamp() ELSE now() END AS at) INSERT INTO messages(id,room_id,sender_id,client_id,body,effect,expiry_seconds,expires_at,native_kind,native_request_digest,file_name,media_type,media_size,duration_ms,reply_to_id,native_rich_payload,native_topic_id,native_parent_id,native_view_once,created_at) SELECT $1,$2,$3,$4,$5,$6,$7,CASE WHEN $7=0 THEN NULL ELSE sent.at+make_interval(secs=>$7) END,$8,$9,$10,$11,$12,$13,$14,$15::jsonb,$16,$17,$18,sent.at FROM sent RETURNING "+messageColumns,id,room,owner,b.ClientID,body,effect,p.ExpirySeconds,b.Kind,digest,filename,kind,size,ms,b.ReplyToID,rich,b.TopicID,b.ParentID,b.ViewOnce,b.MaskSessionID!=nil));if err!=nil{return err}
  if b.MaskSessionID!=nil{if err=bindNativeMaskMessage(ctx,tx,room,owner,*b.MaskSessionID,id);err!=nil{return err}}
  if b.Kind=="poll"{if err=insertNativePoll(ctx,tx,id,options);err!=nil{return err}}
  if forwardMediaID!=""{
   if size==nil||*size<1||*size>perFileLimit{return fail(409,"The reviewed attachment is unavailable.")}
   copied,e:=tx.ExecContext(ctx,`INSERT INTO message_media(message_id,payload,digest)
    SELECT $1,payload,digest FROM message_media WHERE message_id=$2 AND payload IS NOT NULL AND octet_length(payload)=$3`,id,forwardMediaID,*size)
   if e!=nil{return e};count,e:=copied.RowsAffected();if e!=nil{return e}
   if count!=1{return fail(409,"The reviewed attachment is unavailable.")}
  }
  if uploadID!=""{
   if _,err=tx.ExecContext(ctx,"INSERT INTO message_media(message_id,payload,digest) VALUES($1,$2,$3)",id,bytes,mediaDigest);err!=nil{return err}
   if _,err=tx.ExecContext(ctx,"UPDATE native_story_uploads SET message_id=$2,payload=NULL WHERE id=$1",uploadID,id);err!=nil{return err}
  }
  // Mentions in another author's forwarded text are not new explicit mentions.
  if b.Kind=="text"&&b.MaskSessionID==nil&&!b.ViewOnce&&b.TopicID==nil&&b.ForwardReview==nil{
   if err=captureNativeMentions(ctx,tx,owner,room,old);err!=nil{return err}
  }
  if err=nativeRestoreArchivedRecipients(ctx,tx,room,owner);err!=nil{return err}
  if err=s.queueNativeMessagePush(ctx,tx,id,room);err!=nil{return err};status=201
 }else{return err}
 v,err:=nativeMessage(ctx,tx,room,owner,old);if err!=nil{return err}
 if b.ForwardReview!=nil{
  v["forwardedSourceMessageId"]=b.ForwardReview.MessageID
 }
 if b.MaskSessionID!=nil{
  // Binding is verified on replay and inserted transactionally on a new send.
  v["sendMaskSessionId"]=*b.MaskSessionID
  w.Header().Set("Cache-Control","no-store")
 }
 if err=tx.Commit();err!=nil{return err};respond(w,status,map[string]any{"message":v});return nil
}

func checkNativeSendMask(ctx context.Context,tx *sql.Tx,messageID string,expected *string)error{
 var actual string
 err:=tx.QueryRowContext(ctx,"SELECT session_id FROM native_mask_messages WHERE message_id=$1",messageID).Scan(&actual)
 if errors.Is(err,sql.ErrNoRows){
  if expected==nil{return nil}
  return fail(409,"This send identity belongs to a named message.")
 }
 if err!=nil{return err}
 if expected==nil||*expected!=actual{return fail(409,"This send identity belongs to a different mask operation.")}
 return nil
}
