package main
import(
 "context"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "errors"
 "io"
 "mime"
 "net/http"
 "path"
 "strings"
 "strconv"
 "time"
 "unicode"
 "unicode/utf8"
)

const perFileLimit=10*1024*1024
const basicDailyBytes int64=100000000
type quota struct{
 OwnerID string `json:"ownerId"`
 Tier string `json:"tier"`
 UTCDay string `json:"utcDay"`
 UsedBytes int64 `json:"usedBytes"`
 LimitBytes *int64 `json:"limitBytes"`
 RemainingBytes *int64 `json:"remainingBytes"`
 ResetsAt time.Time `json:"resetsAt"`
}
func quotaAt(ctx context.Context,tx *sql.Tx,owner string,now time.Time)(quota,error){
 q:=quota{OwnerID:owner}
 m,err:=membershipAt(ctx,tx,owner);if err!=nil{return q,err};q.Tier=m.Tier
 day:=now.UTC().Format("2006-01-02");q.UTCDay=day
 start,_:=time.Parse("2006-01-02",day);q.ResetsAt=start.AddDate(0,0,1)
 err=tx.QueryRowContext(ctx,"SELECT coalesce((SELECT bytes FROM upload_accounting WHERE account_id=$1 AND day_utc=$2::date),0)",owner,day).Scan(&q.UsedBytes)
 if err!=nil{return q,err}
 if !m.Premium{limit:=basicDailyBytes;remaining:=max(int64(0),limit-q.UsedBytes);q.LimitBytes=&limit;q.RemainingBytes=&remaining}
 return q,nil
}
func (s *server) uploadQuota(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 q,err:=quotaAt(ctx,tx,owner,time.Now());if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,q);return nil
}
func cleanFilename(raw string)string{
 name:=strings.TrimSpace(path.Base(strings.ReplaceAll(raw,"\\","/")))
 if name=="."||name=="/"||name==""||!utf8.ValidString(name)||utf8.RuneCountInString(name)>160{return ""}
 for _,r:=range name{if unicode.IsControl(r)||r=='\u202e'||r=='\u202d'||r=='\u2066'||r=='\u2067'||r=='\u2068'||r=='\u2069'{return ""}}
 return name
}
func mediaKind(data []byte)string{
 detected:=http.DetectContentType(data)
 // Only recognized raster image types may be previewed. Everything else
 // is downloaded as an attachment; no executable SVG/HTML is served inline.
 switch detected{case "image/png","image/jpeg","image/gif","image/webp","application/pdf":return detected}
 return "application/octet-stream"
}
func (s *server) sendAttachment(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 if err=s.throttle(ctx,"attachment",owner,20,time.Minute);err!=nil{return err}
 select{case s.uploads<-struct{}{}:defer func(){<-s.uploads}();case <-ctx.Done():return ctx.Err();default:return fail(429,"Upload capacity busy. Retry shortly.")}
 r.Body=http.MaxBytesReader(w,r.Body,perFileLimit+65536)
 reader,err:=r.MultipartReader();if err!=nil{return fail(400,"Multipart file required.")}
 expiry:=0
 if raw:=r.Header.Get("X-Expiry-Seconds");raw!=""{n,e:=strconv.Atoi(raw);if e!=nil||!validExpiry(n){return fail(400,"Invalid expiration.")};expiry=n}
 clientID:=r.Header.Get("X-Client-Id");if !clientIDRE.MatchString(clientID){return fail(400,"Upload identity required.")}
 part,err:=reader.NextPart();if err!=nil{return fail(400,"File required.")}
 name:=cleanFilename(part.FileName())
 if part.FormName()!="file"||name==""{part.Close();return fail(400,"Choose a valid filename.")}
 data,err:=io.ReadAll(io.LimitReader(part,perFileLimit+1));part.Close()
 if err!=nil||len(data)==0||len(data)>perFileLimit{return fail(413,"File must be between 1 byte and 10 MiB.")}
 extra,err:=reader.NextPart();if extra!=nil{extra.Close()};if err!=io.EOF{return fail(400,"Exactly one file is required.")}
 kind:=mediaKind(data)
 if kind=="image/gif"&&!validAttachmentGIF(data){return fail(415,"Choose a valid GIF within the size and frame limits.")}
 hash:=sha256.Sum256(data);digest:=hex.EncodeToString(hash[:])
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 old,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND sender_id=$2 AND client_id=$3",room,owner,clientID))
 if err==nil{
  if old.DeletedAt!=nil||(old.ExpiresAt!=nil&&!old.ExpiresAt.After(time.Now())){return fail(410,"Attachment no longer available.")}
  var oldExpiry int;if err=tx.QueryRowContext(ctx,"SELECT coalesce(requested_expiry_seconds,expiry_seconds) FROM messages WHERE id=$1",old.ID).Scan(&oldExpiry);err!=nil{return err}
  if oldExpiry!=expiry||old.FileName==nil||*old.FileName!=name{return fail(409,"Upload identity already used.")}
  var stored string;if err=tx.QueryRowContext(ctx,"SELECT digest FROM message_media WHERE message_id=$1",old.ID).Scan(&stored);err!=nil{return err};if stored!=digest{return fail(409,"Upload identity already used for different bytes.")}
  if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"roomId":room,"message":old});return nil
 }
 if !errors.Is(err,sql.ErrNoRows){return err}
 if err=requireNamedDelivery(ctx,tx,room,owner);err!=nil{return err}
 if err=reserveNativeGroupSend(ctx,tx,room,owner);err!=nil{return err}
 now:=time.Now().UTC();q,err:=quotaAt(ctx,tx,owner,now);if err!=nil{return err}
 if q.RemainingBytes!=nil&&int64(len(data))>*q.RemainingBytes{return fail(429,"Daily upload allowance exhausted. Resets at midnight UTC.")}
 id,err:=randomHex(16);if err!=nil{return err}
 m,err:=scanMessage(tx.QueryRowContext(ctx,"INSERT INTO messages(id,room_id,sender_id,client_id,body,effect,file_name,media_type,media_size,expiry_seconds,expires_at) VALUES($1,$2,$3,$4,$5,'none',$5,$6,$7,$8,CASE WHEN $8=0 THEN NULL ELSE now()+make_interval(secs=>$8) END) RETURNING "+messageColumns,id,room,owner,clientID,name,kind,len(data),expiry));if err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO message_media(message_id,payload,digest) VALUES($1,$2,$3)",id,data,digest);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO upload_accounting(account_id,day_utc,bytes) VALUES($1,$2::date,$3) ON CONFLICT(account_id,day_utc) DO UPDATE SET bytes=upload_accounting.bytes+excluded.bytes",owner,now.Format("2006-01-02"),len(data));err!=nil{return err}
 if err=nativeRestoreArchivedRecipients(ctx,tx,room,owner);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,201,map[string]any{"roomId":room,"message":m});return nil
}
// Ordinary attachment grants follow the same live thread-root boundary as
// thread history, including receipts issued through an old upload filename.
// Evaluate expiry at the authorization statement, not transaction start.
const nativeLiveOrdinaryAttachment = `NOT m.native_view_once AND m.deleted_at IS NULL
 AND (m.expires_at IS NULL OR m.expires_at>clock_timestamp())
 AND (m.native_parent_id IS NULL OR EXISTS(SELECT 1 FROM messages p
  WHERE p.id=m.native_parent_id AND p.room_id=m.room_id AND p.native_parent_id IS NULL
  AND p.deleted_at IS NULL AND (p.expires_at IS NULL OR p.expires_at>clock_timestamp())))`

// An explicit retained attachment request uses only its exact scrubbed root.
// Unqualified routes keep the original live-root predicate.
const nativeRetainedReplyAttachment = `NOT m.native_view_once AND m.deleted_at IS NULL
 AND (m.expires_at IS NULL OR m.expires_at>clock_timestamp())
 AND EXISTS(SELECT 1 FROM messages p
  WHERE p.id=m.native_parent_id AND p.room_id=m.room_id AND p.native_parent_id IS NULL
  AND p.sender_id<>m.sender_id AND (p.expires_at IS NULL OR p.expires_at>clock_timestamp())
  AND `+nativeRetainedThreadPredicate+`)`

func retainedAttachmentRoot(r *http.Request) (string, bool) {
 q:=r.URL.Query()
 if !q.Has("retainedRoot"){return "",true}
 root:=q.Get("retainedRoot")
 return root,len(q["retainedRoot"])==1&&nativeCursorID.MatchString(root)
}

// Restrict the native photo lane to the exact ordinary photo displayed in
// its room or still-accessible thread. Do not authorize a generic upload URL.
func (s *server) readReviewedRoomPhoto(w http.ResponseWriter,r *http.Request,tx *sql.Tx,room,id string)error{
 q:=r.URL.Query();expected:=q.Get("asset"); root,valid:=retainedAttachmentRoot(r)
 if !valid||!nativeHistoryID(room)||!nativeHistoryID(id)||len(q["photo"])!=1||q.Get("photo")!="1"||
  len(q["asset"])>1||(expected!=""&&(!nativeMediaRE.MatchString(expected)||!oneOf(path.Ext(expected),".jpg",".png",".webp"))){
  return fail(404,"Photo unavailable.")
 }
 predicate:=nativeLiveOrdinaryAttachment
 args:=[]any{room,id}
 if root!=""{predicate=nativeRetainedReplyAttachment+" AND m.native_parent_id=$3";args=append(args,root)}
 var media,upload string;var bytes []byte
 err:=tx.QueryRowContext(r.Context(),`SELECT m.media_type,coalesce((SELECT u.id FROM native_story_uploads u WHERE u.message_id=m.id),''),
  a.payload FROM messages m JOIN message_media a ON a.message_id=m.id
  WHERE m.room_id=$1 AND m.id=$2 AND coalesce(m.native_kind,'image')='image'
  AND m.media_type IN ('image/jpeg','image/png','image/webp') AND octet_length(a.payload) BETWEEN 1 AND 10485760
  AND `+predicate,args...).Scan(&media,&upload,&bytes)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Photo unavailable.")};if err!=nil{return err}
 asset:="";if upload!=""{asset=upload+"."+nativeMediaExt(media)}
 if expected!=""&&expected!=asset{return fail(404,"Photo unavailable.")}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Set("Vary","Authorization")
 w.Header().Set("X-Content-Type-Options","nosniff")
 w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox")
 w.Header().Set("X-Anuxeve-Photo-Room",room)
 w.Header().Set("X-Anuxeve-Photo-Message",id)
 if root!=""{w.Header().Set("X-Anuxeve-Retained-Root",root)}
 if asset!=""{w.Header().Set("X-Anuxeve-Photo-Asset",asset)}
 w.Header().Set("Content-Type",media)
 w.Header().Set("Content-Length",strconv.Itoa(len(bytes)))
 _,_=w.Write(bytes);return nil
}
func (s *server) readAttachment(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 if r.URL.Query().Has("photo"){return s.readReviewedRoomPhoto(w,r,tx,room,r.PathValue("message"))}
 root,valid:=retainedAttachmentRoot(r)
 if !valid{return fail(404,"Attachment unavailable.")}
 predicate:=nativeLiveOrdinaryAttachment
 args:=[]any{room,r.PathValue("message")}
 if root!=""{
  if !nativeCursorID.MatchString(room)||!nativeCursorID.MatchString(r.PathValue("message")){return fail(404,"Attachment unavailable.")}
  predicate=nativeRetainedReplyAttachment+" AND m.native_parent_id=$3 AND "+nativeRetainedDocumentVoice
  args=append(args,root)
 }
 var name,kind string;var data []byte
 err=tx.QueryRowContext(ctx,"SELECT m.file_name,m.media_type,a.payload FROM messages m JOIN message_media a ON a.message_id=m.id WHERE m.room_id=$1 AND m.id=$2 AND "+predicate,args...).Scan(&name,&kind,&data)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Attachment unavailable.")};if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Set("Vary","Authorization")
 w.Header().Set("X-Content-Type-Options","nosniff")
 w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox")
 if root!=""{
  w.Header().Set("X-Anuxeve-Retained-Root",root)
  w.Header().Set("X-Anuxeve-Attachment-Room",room)
  w.Header().Set("X-Anuxeve-Attachment-Message",r.PathValue("message"))
  w.Header().Set("Content-Length",strconv.Itoa(len(data)))
 }
 w.Header().Set("Content-Type",kind)
 w.Header().Set("Content-Disposition",mime.FormatMediaType("attachment",map[string]string{"filename":name}))
 w.WriteHeader(200);_,_=w.Write(data);return nil
}
