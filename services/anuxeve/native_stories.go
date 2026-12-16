package main

import(
 "bytes"
 "context"
 "crypto/hmac"
 "crypto/sha256"
 "database/sql"
 "encoding/base64"
 "encoding/hex"
 "encoding/json"
 "errors"
 "io"
 "net/http"
 "regexp"
 "sort"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
)
var nativePhotoRE=regexp.MustCompile("^[a-f0-9]{32}\\.(jpg|png|webp)$")
var nativeStoryVideoRE=regexp.MustCompile("^[a-f0-9]{32}\\.mp4$")
var nativeCursorID=regexp.MustCompile("^[a-zA-Z0-9_-]{1,128}$")
func nativeIdentity(r *http.Request,owner,requester string)error{
 if requester==""{requester=r.URL.Query().Get("requesterId")}
 if requester!=owner{return fail(403,"Account mismatch.")}
 return nil
}
func nativePage(r *http.Request,maximum int)(int,time.Time,string,error){
 limit:=maximum;var at time.Time;key:=""
 if raw:=r.URL.Query().Get("limit");raw!=""{n,e:=strconv.Atoi(raw);if e!=nil||n<1||n>maximum{return 0,at,key,fail(400,"Invalid limit.")};limit=n}
 if raw:=r.URL.Query().Get("cursor");raw!=""{
  parts:=strings.SplitN(raw,".",2);if len(parts)!=2||!nativeCursorID.MatchString(parts[1]){return 0,at,key,fail(400,"Invalid cursor.")}
  n,e:=strconv.ParseInt(parts[0],10,64);if e!=nil||n<0||n>time.Now().AddDate(1,0,0).UnixMilli(){return 0,at,key,fail(400,"Invalid cursor.")};at=time.UnixMilli(n);key=parts[1]
 }
 return limit,at,key,nil
}
func nativeCursor(at time.Time,id string)string{return strconv.FormatInt(at.UnixMilli(),10)+"."+id}
func nativeBackground(s string)string{
 switch s{case "dawn":return "amber";case "forest":return "emerald";case "ocean":return "teal";case "night":return "violet"}
 if oneOf(s,"emerald","rose","amber","violet","teal","orange","pink","cyan"){return s};return "emerald"
}
// Always keep videoSticker compatible with older viewers. A placement is
// carried separately in reads, and supplied through the validated sticker key
// on publication: an older server will reject, rather than silently drop, it.
func videoStoryStickerParts(value string)(string,string,bool){
 if value==""{return "none","",true}
 kind,anchor,hasPlacement:=strings.Cut(value,":")
 if !oneOf(kind,"none","star","heart","moon"){return "","",false}
 if hasPlacement&&(kind=="none"||!oneOf(anchor,"top-left","center","bottom-left","bottom-right")){return "","",false}
 return kind,anchor,true
}

func nativeStoryStickerPlacementReady(ctx context.Context,tx *sql.Tx)(bool,error){
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM pg_attribute
   WHERE attrelid=to_regclass('stories') AND attname='video_sticker_anchor'
     AND atttypid='text'::regtype AND NOT attisdropped)`).Scan(&ready)
 return ready,err
}
func nativeStoryItem(v story,count int64,mine bool)map[string]any{
 var image,video,videoSticker,videoFilter,videoStickerAnchor any;kind:="text";background:=nativeBackground(v.Background)
 if v.MediaType!=nil{
  path:="/api/v2/stories/"+v.ID+"/media"
  if strings.HasPrefix(*v.MediaType,"image/"){image=path;kind="image";background="emerald"}
  if *v.MediaType=="video/mp4"{video=path;videoSticker=v.Sticker;videoFilter=v.Filter;videoStickerAnchor=v.StickerAnchor;kind="video";background="emerald"}
 }
 return map[string]any{"id":v.ID,"kind":kind,"imagePath":image,"videoPath":video,"videoSticker":videoSticker,"videoFilter":videoFilter,"videoStickerAnchor":videoStickerAnchor,"caption":strings.TrimSpace(v.Caption),"background":background,"createdAt":v.CreatedAt,"expiresAt":v.ExpiresAt,"viewCount":count,"viewedByMe":mine,"music":v.Music}
}
const receiptAudience=`u.story_receipts AND s.visibility IN ('connections','close') AND EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND ((c.low_id=s.author_id AND c.high_id=v.viewer_id) OR (c.high_id=s.author_id AND c.low_id=v.viewer_id))) AND (s.visibility='connections' OR EXISTS(SELECT 1 FROM close_friends f WHERE f.owner_id=s.author_id AND f.peer_id=v.viewer_id)) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=s.author_id AND b.blocked=v.viewer_id) OR (b.blocked=s.author_id AND b.blocker=v.viewer_id))`
func nativeCount(ctx context.Context,tx *sql.Tx,storyID,viewer string)(int64,bool,error){
 var count int64;var mine bool
 err:=tx.QueryRowContext(ctx,"SELECT count(*) FILTER(WHERE "+receiptAudience+"),coalesce(bool_or(v.viewer_id=$2),false) FROM story_views v JOIN stories s ON s.id=v.story_id JOIN accounts u ON u.id=v.viewer_id WHERE v.story_id=$1",storyID,viewer).Scan(&count,&mine)
 if err!=nil||mine{return count,mine,err}
 ready,err:=nativeStoryPersonalSeenReady(ctx,tx)
 if err!=nil||!ready{return count,mine,err}
 err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_story_personal_seen
  WHERE story_id=$1 AND viewer_id=$2)`,storyID,viewer).Scan(&mine)
 return count,mine,err
}
func (s *server) nativeStories(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeIdentity(r,owner,"");err!=nil{return err}
 ctx:=r.Context()
 q:=r.URL.Query()
 if q.Has("feedProtocol")&&q.Get("feedProtocol")!="1"{return fail(400,"Unsupported Story feed protocol.")}
 signed:=q.Get("feedProtocol")=="1"
 input:=q.Get("cursor")
 includeVideo:=q.Get("includeVideo")=="1"
 var scope nativeStoryFeedScope
 if signed{
  if len(q["cursor"])>1||len(q["limit"])>1||len(q["feedProtocol"])!=1||len(q["includeVideo"])>1{
   return fail(400,"Invalid Story feed scope.")
  }
  scope=nativeStoryFeedScope{Version:1,Owner:owner,Video:includeVideo,Expires:time.Now().UTC().Add(2*time.Minute)}
  if input!=""{
   scope,err=s.readStoryFeedCursor(input,owner,includeVideo)
   if err!=nil{return err}
  }
  r=r.Clone(ctx)
  q.Set("cursor",scope.After)
  r.URL.RawQuery=q.Encode()
 }
 limit,at,key,err:=nativePage(r,60);if err!=nil{return err}
 if signed{
  if input!=""&&scope.Limit!=limit{return fail(400,"Story feed scope changed.")}
  scope.Limit=limit
 }
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 // Older viewers opt out automatically and will never render video as text.
 rows,err:=tx.QueryContext(ctx,"SELECT "+storyColumns+" FROM stories s JOIN accounts a ON a.id=s.author_id WHERE "+storyAllowed+" AND (s.media_type IS NULL OR s.media_type LIKE 'image/%' OR ($5 AND s.media_type='video/mp4')) AND ($2='' OR (date_trunc('milliseconds',s.created_at),s.id)<($3,$2)) ORDER BY date_trunc('milliseconds',s.created_at) DESC,s.id DESC LIMIT $4",owner,key,at,limit+1,includeVideo)
 if err!=nil{return err};items:=[]story{}
 for rows.Next(){v,e:=scanStory(rows);if e!=nil{rows.Close();return e};items=append(items,v)}
 err=rows.Err();rows.Close();if err!=nil{return err}
 hasMore:=len(items)>limit;var next any
 if hasMore{
  items=items[:limit];last:=items[len(items)-1]
  after:=nativeCursor(last.CreatedAt,last.ID)
  if signed{
   scope.After=after
   raw,e:=json.Marshal(scope);if e!=nil{return e}
   body:=base64.RawURLEncoding.EncodeToString(raw)
   next=body+"."+s.digest("native-story-feed-v1",body)
  }else{next=after}
 }
 type group struct{User user `json:"user"`;Mine bool `json:"mine"`;AllSeen bool `json:"allSeen"`;Stories []map[string]any `json:"stories"`}
 groups:=[]*group{}
 if len(items)>0{
  authors:=[]string{};ids:=make([]string,0,len(items));seenAuthors:=map[string]bool{}
  for _,item:=range items{
   ids=append(ids,item.ID)
   if !seenAuthors[item.AuthorID]{seenAuthors[item.AuthorID]=true;authors=append(authors,item.AuthorID)}
  }
  people,views,e:=nativeStoryPageProjection(ctx,tx,owner,authors,ids)
  if e!=nil{return e}
  by:=map[string]*group{};order:=[]string{}
  for _,v:=range items{
   g:=by[v.AuthorID]
   if g==nil{
    u,ok:=people[v.AuthorID];if !ok{return sql.ErrNoRows}
    g=&group{User:u,Mine:v.AuthorID==owner,AllSeen:true,Stories:[]map[string]any{}}
    by[v.AuthorID]=g;order=append(order,v.AuthorID)
   }
   mark:=views[v.ID]
   g.Stories=append(g.Stories,nativeStoryItem(v,mark.count,mark.seen));g.AllSeen=g.AllSeen&&mark.seen
  }
  for _,id:=range order{g:=by[id];sort.SliceStable(g.Stories,func(i,j int)bool{a,b:=g.Stories[i]["createdAt"].(time.Time),g.Stories[j]["createdAt"].(time.Time);if a.Equal(b){return g.Stories[i]["id"].(string)<g.Stories[j]["id"].(string)};return a.Before(b)});if g.Mine{groups=append([]*group{g},groups...)}else{groups=append(groups,g)}}
 }
 if err=tx.Commit();err!=nil{return err}
 response:=map[string]any{"groups":groups,"nextCursor":next,"hasMore":hasMore}
 if signed{response["scope"]=map[string]any{"version":1,"ownerId":owner,"requestCursor":input,"limit":limit,"includeVideo":includeVideo}}
 respond(w,200,response);return nil
}

type nativeStoryPageView struct{count int64;seen bool}

// Both lookups consume only IDs already scoped by the repeatable-read feed
// page, and reuse the exact visibility rules used by a single Story receipt.
func nativeStoryPageProjection(ctx context.Context,tx *sql.Tx,viewer string,authors,ids []string)(map[string]user,map[string]nativeStoryPageView,error){
 people:=make(map[string]user,len(authors))
 views:=make(map[string]nativeStoryPageView,len(ids))
 rows,err:=tx.QueryContext(ctx,"SELECT "+userColumns+" FROM accounts WHERE id=ANY($1::text[])",authors)
 if err!=nil{return nil,nil,err}
 for rows.Next(){
  u,e:=scanUser(rows);if e!=nil{rows.Close();return nil,nil,e}
  u.About="";u.Bio="";people[u.ID]=u
 }
 if err=rows.Err();err!=nil{rows.Close();return nil,nil,err}
 if err=rows.Close();err!=nil{return nil,nil,err}
 rows,err=tx.QueryContext(ctx,"SELECT v.story_id,count(*) FILTER(WHERE "+receiptAudience+
  "),coalesce(bool_or(v.viewer_id=$2),false) FROM story_views v JOIN stories s ON s.id=v.story_id JOIN accounts u ON u.id=v.viewer_id WHERE v.story_id=ANY($1::text[]) GROUP BY v.story_id",ids,viewer)
 if err!=nil{return nil,nil,err}
 for rows.Next(){
  var id string;var view nativeStoryPageView
  if err=rows.Scan(&id,&view.count,&view.seen);err!=nil{rows.Close();return nil,nil,err}
  views[id]=view
 }
 if err=rows.Err();err!=nil{rows.Close();return nil,nil,err}
 if err=rows.Close();err!=nil{return nil,nil,err}
 ready,err:=nativeStoryPersonalSeenReady(ctx,tx)
 if err!=nil{return nil,nil,err}
 if ready{
  rows,err=tx.QueryContext(ctx,`SELECT story_id FROM native_story_personal_seen
   WHERE viewer_id=$1 AND story_id=ANY($2::text[])`,viewer,ids)
  if err!=nil{return nil,nil,err}
  for rows.Next(){
   var id string
   if err=rows.Scan(&id);err!=nil{rows.Close();return nil,nil,err}
   v:=views[id];v.seen=true;views[id]=v
  }
  if err=rows.Err();err!=nil{rows.Close();return nil,nil,err}
  if err=rows.Close();err!=nil{return nil,nil,err}
 }
 return people,views,nil
}

type nativeStoryFeedScope struct{
 Version int `json:"v"`
 Owner string `json:"owner"`
 Video bool `json:"video"`
 Limit int `json:"limit"`
 After string `json:"after"`
 Expires time.Time `json:"expires"`
}

func(s *server) readStoryFeedCursor(raw,owner string,video bool)(nativeStoryFeedScope,error){
 var scope nativeStoryFeedScope
 invalid:=fail(400,"Invalid Story feed cursor.")
 if len(raw)>2048{return scope,invalid}
 body,signature,ok:=strings.Cut(raw,".")
 if !ok||!hmac.Equal([]byte(signature),[]byte(s.digest("native-story-feed-v1",body))){return scope,invalid}
 data,err:=base64.RawURLEncoding.DecodeString(body)
 if err!=nil||json.Unmarshal(data,&scope)!=nil||scope.Version!=1||scope.Owner!=owner||scope.Video!=video||
  scope.After==""||scope.Limit<1||scope.Limit>60{return scope,invalid}
 if !scope.Expires.After(time.Now()){return scope,fail(410,"Story feed cursor expired. Refresh Stories.")}
 return scope,nil
}
// A constellation can include a link beyond the viewer's loaded feed page.
// Resolve exactly that link in a fresh authorization snapshot. This is a
// metadata read; opening it does not create a view or disclose media bytes.
func (s *server) nativeLinkedStoryOpen(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store")
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeIdentity(r,owner,"");err!=nil{return err}
 root,target:=r.PathValue("story"),r.PathValue("target")
 if root==target||!nativeCursorID.MatchString(root)||!nativeCursorID.MatchString(target){return fail(404,"Story unavailable.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var author string
 err=tx.QueryRowContext(ctx,"SELECT s.author_id FROM stories s WHERE s.id=$2 AND "+storyAllowed,owner,root).Scan(&author)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Story unavailable.")};if err!=nil{return err}
 low,high:=root,target
 if low>high{low,high=high,low}
 v,err:=scanStory(tx.QueryRowContext(ctx,"SELECT "+storyColumns+` FROM stories s JOIN accounts a ON a.id=s.author_id
  WHERE s.id=$2 AND s.author_id=$3 AND `+storyAllowed+`
  AND (s.media_type IS NULL OR s.media_type IN ('image/jpeg','image/png','image/webp','video/mp4'))
  AND EXISTS(SELECT 1 FROM story_links l WHERE l.low_id=$4 AND l.high_id=$5)`,owner,target,author,low,high))
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Story unavailable.")};if err!=nil{return err}
 count,seen,err:=nativeCount(ctx,tx,target,owner);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"openVersion":1,"viewerId":owner,"rootId":root,"authorId":author,"story":nativeStoryItem(v,count,seen)})
 return nil
}

// This is not an acknowledgement. It authorizes recovery only for the exact
// expired, unclaimed upload (or the exact publication that could not use it).
type nativeStoryUploadExpired struct{
 owner,path,uploadKey,digest,mediaType,publicationID string
}
func (nativeStoryUploadExpired) Error() string {return "The unpublished story upload expired."}
// All callers hold the same owner lock used to attach or publish this upload.
const nativeUnusedExpiredStoryUpload = `u.expires_at<=now() AND u.story_id IS NULL AND u.message_id IS NULL
 AND NOT EXISTS(SELECT 1 FROM profile_media p WHERE p.id=u.id)
 AND NOT EXISTS(SELECT 1 FROM native_group_photos p WHERE p.id=u.id)`

type nativeProfileAudioExpired struct{ owner,asset,key,digest string }
func (nativeProfileAudioExpired) Error() string {return "The unused audio upload expired."}

// Expiry and all claimers compete for the same row. A claim clears the
// payload in its transaction; the sweep cannot mark that row afterward even
// if linked media is later removed. Legacy ambiguous NULLs stay ambiguous.
func (s *server) expireNativeUploads(ctx context.Context) error {
 var marked bool
 if err:=s.db.QueryRowContext(ctx,`SELECT EXISTS (SELECT 1 FROM pg_attribute
   WHERE attrelid=to_regclass('native_story_uploads') AND attname='wav_expired_unused' AND NOT attisdropped)`).Scan(&marked);err!=nil{return err}
 set:="payload=NULL"
 if marked{set+=",wav_expired_unused=(media_type='audio/wav' AND message_id IS NULL)"}
 _,err:=s.db.ExecContext(ctx,"UPDATE native_story_uploads SET "+set+" WHERE story_id IS NULL AND expires_at<=now() AND payload IS NOT NULL")
 return err
}

// Called only from authenticated upload replay or an eligible/revision-checked
// profile change, under the owner's lock. No raw media is returned or encoded.
func profileAudioExpiry(ctx context.Context,tx *sql.Tx,owner,asset string)error{
 var key,digest string
 err:=tx.QueryRowContext(ctx,`SELECT u.client_key,u.digest FROM native_story_uploads u
  WHERE u.owner_id=$1 AND u.id=$2 AND u.media_type='audio/wav' AND u.payload IS NULL
    AND u.expires_at<=now() AND u.story_id IS NULL AND u.message_id IS NULL
    AND to_jsonb(u)->>'wav_expired_unused'='true' FOR UPDATE`,owner,asset).Scan(&key,&digest)
 if errors.Is(err,sql.ErrNoRows){return nil}
 if err!=nil{return err}
 return nativeProfileAudioExpired{owner:owner,asset:asset,key:key,digest:digest}
}

func nativeUploadReceipt(owner,key,kind,digest,path string)map[string]any{
 return map[string]any{"filePath":path,"imagePath":path,"receipt":map[string]any{
  "version":1,"ownerId":owner,"clientKey":key,"mediaType":kind,"digest":digest,
 }}
}
// The caller already holds the owner's lock and compared the key, MIME and digest.
// A claimed WAV no longer has staging bytes, but an exact still-owned attachment
// can replay the upload receipt. This never returns media or changes visibility.
func nativeCurrentProfileAudioUpload(ctx context.Context, tx *sql.Tx, owner, asset string) (bool, error) {
 var voice, soundtrack, current bool
 err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_voice_bios') IS NOT NULL,
   to_regclass('native_profile_soundtracks') IS NOT NULL`).Scan(&voice,&soundtrack)
 if err!=nil{return false,err}
 if voice{
  err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_voice_bios
    WHERE account_id=$1 AND asset_id=$2 AND payload IS NOT NULL)`,owner,asset).Scan(&current)
  if err!=nil||current{return current,err}
 }
 if soundtrack{
  err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_profile_soundtracks
    WHERE account_id=$1 AND asset_id=$2 AND payload IS NOT NULL)`,owner,asset).Scan(&current)
 }
 return current,err
}

func (s *server) nativeStoryUpload(w http.ResponseWriter,r *http.Request)error{return s.nativeUploadMedia(w,r,false)}
func (s *server) nativeStoryVideoUpload(w http.ResponseWriter,r *http.Request)error{return s.nativeUploadMedia(w,r,true)}
func (s *server) nativeUploadMedia(w http.ResponseWriter,r *http.Request,storyVideo bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 if err=s.throttle(ctx,"native-story-upload",owner,20,time.Minute);err!=nil{return err}
 select{case s.uploads<-struct{}{}:defer func(){<-s.uploads}();default:return fail(429,"Upload capacity busy.")}
 r.Body=http.MaxBytesReader(w,r.Body,14*1024*1024+65536)
 var b struct{DataURL string `json:"dataUrl"`;ClientKey string `json:"clientKey,omitempty"`}
 d:=json.NewDecoder(r.Body);d.DisallowUnknownFields()
 if err=d.Decode(&b);err!=nil||d.Decode(new(any))!=io.EOF{return fail(400,"Invalid upload request.")}
 parts:=strings.SplitN(b.DataURL,",",2);if len(parts)!=2||!strings.HasPrefix(parts[0],"data:")||!strings.HasSuffix(parts[0],";base64"){return fail(415,"Supported base64 attachment required.")}
 data,err:=base64.StdEncoding.DecodeString(parts[1]);if err!=nil||len(data)==0||len(data)>perFileLimit{return fail(413,"Photo must be at most 10 MiB.")}
 kind:=strings.TrimSuffix(strings.TrimPrefix(parts[0],"data:"),";base64")
 if storyVideo&&kind!="video/mp4"||!storyVideo&&kind=="video/mp4"||!validNativeMedia(kind,data){return fail(415,"Unsupported or invalid attachment format.")}
 if b.ClientKey==""{b.ClientKey,err=randomHex(16);if err!=nil{return err}}
 if !clientIDRE.MatchString(b.ClientKey){return fail(400,"Invalid upload identity.")}
 hash:=sha256.Sum256(data);digest:=hex.EncodeToString(hash[:]);ext:=nativeMediaExt(kind)
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var prior,oldDigest,oldKind string;var usable,unusedExpired bool
 err=tx.QueryRowContext(ctx,"SELECT id,digest,media_type,((expires_at>now() AND (payload IS NOT NULL OR story_id IS NOT NULL)) OR EXISTS(SELECT 1 FROM profile_media p WHERE p.id=u.id AND p.owner_id=$1) OR EXISTS(SELECT 1 FROM native_group_photos p JOIN rooms r ON r.id=p.room_id WHERE p.id=u.id AND p.owner_id=$1 AND r.retired_at IS NULL) OR EXISTS(SELECT 1 FROM messages m JOIN rooms r ON r.id=m.room_id WHERE m.id=u.message_id AND r.retired_at IS NULL AND m.deleted_at IS NULL AND (m.expires_at IS NULL OR m.expires_at>now())))," + nativeUnusedExpiredStoryUpload + " FROM native_story_uploads u WHERE owner_id=$1 AND client_key=$2",owner,b.ClientKey).Scan(&prior,&oldDigest,&oldKind,&usable,&unusedExpired)
 if err==nil{
  if oldDigest!=digest||oldKind!=kind{return fail(409,"Upload identity already used.")}
  if !usable&&kind=="audio/wav"{
   usable,err=nativeCurrentProfileAudioUpload(ctx,tx,owner,prior)
   if err!=nil{return err}
  }
  if !usable{
   if kind=="audio/wav"{
    if err=profileAudioExpiry(ctx,tx,owner,prior);err!=nil{return err}
   }else if unusedExpired{return nativeStoryUploadExpired{owner:owner,path:prior+"."+ext,uploadKey:b.ClientKey,digest:digest,mediaType:kind}}
   return fail(410,"Attachment expired.")
  }
  if err=tx.Commit();err!=nil{return err}
  p:=prior+"."+ext
  w.Header().Set("Cache-Control","private, no-store")
  respond(w,200,nativeUploadReceipt(owner,b.ClientKey,kind,digest,p))
  return nil
 }
 if !errors.Is(err,sql.ErrNoRows){return err}
 // Preserve exact submitted-byte receipts; store a same-size sanitized copy.
 if storyVideo{data,err=stripStoryMP4UserMetadata(data);if err!=nil{return fail(415,"Choose a playable MP4 Story video.")}}
 now:=time.Now().UTC();q,err:=quotaAt(ctx,tx,owner,now);if err!=nil{return err};if q.RemainingBytes!=nil&&int64(len(data))>*q.RemainingBytes{return fail(429,"Daily upload allowance exhausted.")}
 id,err:=randomHex(16);if err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO native_story_uploads(id,owner_id,client_key,digest,media_type,payload,size_bytes) VALUES($1,$2,$3,$4,$5,$6,$7)",id,owner,b.ClientKey,digest,kind,data,len(data));err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO upload_accounting(account_id,day_utc,bytes) VALUES($1,$2::date,$3) ON CONFLICT(account_id,day_utc) DO UPDATE SET bytes=upload_accounting.bytes+excluded.bytes",owner,now.Format("2006-01-02"),len(data));err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};p:=id+"."+ext;w.Header().Set("Cache-Control","private, no-store");respond(w,201,nativeUploadReceipt(owner,b.ClientKey,kind,digest,p));return nil
}
func nativeUploadID(path string)(string,bool){
 raw:=strings.TrimPrefix(path,"/api/uploads/");if !nativePhotoRE.MatchString(raw){return "",false};return strings.SplitN(raw,".",2)[0],true
}
func (s *server) nativeStoryUploadRead(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 raw:=r.PathValue("file");if !nativeMediaRE.MatchString(raw){return fail(404,"Attachment unavailable.")}
 id:=strings.SplitN(raw,".",2)[0]
 // Keep the session and each media visibility check in one read snapshot.
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var kind string;var data []byte
 err=tx.QueryRowContext(ctx,"SELECT media_type,payload FROM native_story_uploads WHERE id=$2 AND owner_id=$1 AND story_id IS NULL AND message_id IS NULL AND expires_at>clock_timestamp() AND payload IS NOT NULL",owner,id).Scan(&kind,&data)
 if errors.Is(err,sql.ErrNoRows){err=tx.QueryRowContext(ctx,"SELECT m.media_type,m.payload FROM native_story_uploads n JOIN stories s ON s.id=n.story_id JOIN story_media m ON m.story_id=s.id WHERE n.id=$2 AND "+storyAllowed,owner,id).Scan(&kind,&data)}
 if errors.Is(err,sql.ErrNoRows){kind,data,err=profileMediaRead(ctx,tx,owner,id,raw)}
 if errors.Is(err,sql.ErrNoRows){err=tx.QueryRowContext(ctx,"SELECT p.media_type,p.payload FROM native_group_photos p JOIN rooms r ON r.id=p.room_id WHERE p.id=$2 AND r.group_name IS NOT NULL AND "+nativeRoomVisible("$1"),owner,id).Scan(&kind,&data)}
 if errors.Is(err,sql.ErrNoRows){err=tx.QueryRowContext(ctx,"SELECT m.media_type,a.payload FROM native_story_uploads n JOIN messages m ON m.id=n.message_id JOIN message_media a ON a.message_id=m.id JOIN rooms r ON r.id=m.room_id WHERE n.id=$2 AND "+nativeRoomVisible("$1")+" AND "+nativeLiveOrdinaryAttachment,owner,id).Scan(&kind,&data)}
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Photo unavailable.")};if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization");w.Header().Set("X-Content-Type-Options","nosniff");if raw!=id+"."+nativeMediaExt(kind){return fail(404,"Attachment unavailable.")};w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox");if strings.HasPrefix(kind,"application/")||strings.HasPrefix(kind,"text/"){w.Header().Set("Content-Disposition","attachment")};w.Header().Set("Content-Type",kind)
 if kind=="video/mp4"{
  data,err=stripStoryMP4UserMetadata(data)
  if err!=nil{return fail(404,"Story video unavailable.")}
  http.ServeContent(w,r,"story.mp4",time.Time{},bytes.NewReader(data));return nil
 }
 w.WriteHeader(200);_,_=w.Write(data);return nil
}
func expandedNativeStoryMusic(track string)bool{return oneOf(track,"rainlight","emberwood")}

func nativeStoryMusicCatalogReady(ctx context.Context,tx *sql.Tx)(bool,error){
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM pg_constraint WHERE conrelid=to_regclass('stories')
  AND conname='stories_music_catalog_v2' AND convalidated)`).Scan(&ready)
 return ready,err
}

type nativeStoryAudience struct {
 Mode string `json:"mode"`
 Revision int64 `json:"revision"`
}

func readNativeStoryAudience(ctx context.Context,tx *sql.Tx,owner string)(nativeStoryAudience,error){
 var state nativeStoryAudience
 err:=tx.QueryRowContext(ctx,`SELECT story_default_visibility,
  coalesce((SELECT revision FROM circle_revisions WHERE owner_id=$1),0) FROM accounts WHERE id=$1`,owner).
  Scan(&state.Mode,&state.Revision)
 return state,err
}

func(s *server) nativeStoryPublicationAudience(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 state,err:=readNativeStoryAudience(ctx,tx,owner);if err!=nil{return err}
 expanded,err:=nativeStoryMusicCatalogReady(ctx,tx);if err!=nil{return err}
 catalog:=1;if expanded{catalog=2}
 stickerPlacement,err:=nativeStoryStickerPlacementReady(ctx,tx);if err!=nil{return err}
 stickerPlacementVersion:=0;if stickerPlacement{stickerPlacementVersion=1}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 respond(w,200,map[string]any{"reviewVersion":1,"ownerId":owner,"mode":state.Mode,"revision":state.Revision,"musicCatalogVersion":catalog,"videoStickerPlacementVersion":stickerPlacementVersion})
 return nil
}

func nativeStoryPublication(owner,clientID,uploadPath string,v story,count int64,mine,replay bool)map[string]any{
 return map[string]any{"story":nativeStoryItem(v,count,mine),"replayed":replay,"publication":map[string]any{
  "version":1,"ownerId":owner,"clientId":clientID,"storyId":v.ID,"uploadPath":uploadPath,"visibility":v.Visibility,
 }}
}
func storyStickerAnchor(v story)string {
 if v.StickerAnchor==nil{return ""}
 return *v.StickerAnchor
}
func (s *server) nativePublishStory(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var b struct{RequesterID string `json:"requesterId"`;Caption string `json:"caption,omitempty"`;Background string `json:"background,omitempty"`;ImagePath string `json:"imagePath,omitempty"`;VideoPath string `json:"videoPath,omitempty"`;VideoSticker string `json:"videoSticker,omitempty"`;VideoFilter string `json:"videoFilter,omitempty"`;ClientID string `json:"clientId,omitempty"`;Music string `json:"music,omitempty"`;Audience *nativeStoryAudience `json:"audience,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err};if err=nativeIdentity(r,owner,b.RequesterID);err!=nil{return err}
 if b.Audience!=nil&&(b.Audience.Revision<0||!oneOf(b.Audience.Mode,"connections","close","private")){return fail(400,"Invalid story audience review.")}
 b.Caption=strings.TrimSpace(b.Caption);if b.Music==""{b.Music="none"};if b.Background==""{b.Background="emerald"}
 if utf8.RuneCountInString(b.Caption)>280||(!oneOf(b.Music,"none","dawn","tide","starlight")&&!expandedNativeStoryMusic(b.Music))||!oneOf(b.Background,"emerald","rose","amber","violet","teal","orange","pink","cyan"){return fail(400,"Invalid story.")}
 if b.ImagePath!=""&&b.VideoPath!=""{return fail(400,"Choose either a photo or a video.")}
 uploadID,mediaPath:="",""
 video:=b.VideoPath!=""
 sticker,anchor,validSticker:=videoStoryStickerParts(b.VideoSticker)
 if b.VideoFilter==""{b.VideoFilter="original"}
 if !oneOf(b.VideoFilter,"original","warm","cool","mono")||(!video&&b.VideoFilter!="original"){return fail(400,"Choose a valid video filter.")}
 if !validSticker||(!video&&sticker!="none"){return fail(400,"Choose a valid video sticker.")}
 if video{
  mediaPath=strings.TrimPrefix(b.VideoPath,"/api/uploads/")
  if !nativeStoryVideoRE.MatchString(mediaPath){return fail(400,"Choose an MP4 uploaded by this account.")}
  uploadID=strings.SplitN(mediaPath,".",2)[0];b.Background="emerald"
 }else if b.ImagePath!=""{
  var ok bool;uploadID,ok=nativeUploadID(b.ImagePath)
  if !ok{return fail(400,"Choose a photo uploaded by this account.")}
  mediaPath=strings.TrimPrefix(b.ImagePath,"/api/uploads/");b.Background="emerald"
 }
 if uploadID==""&&b.Caption==""{return fail(400,"Write a caption or choose media.")}
 if b.ClientID==""{b.ClientID,err=randomHex(16);if err!=nil{return err}}
 if !clientIDRE.MatchString(b.ClientID){return fail(400,"Invalid publication identity.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 lookup:="SELECT "+storyColumns+" FROM stories s JOIN accounts a ON a.id=s.author_id WHERE s.author_id=$1 AND s.client_id=$2"
 old,err:=scanStory(tx.QueryRowContext(ctx,lookup,owner,b.ClientID))
 if err==nil{
  if !old.ExpiresAt.After(time.Now()){return fail(410,"Story expired.")}
  if b.Audience!=nil&&old.Visibility!=b.Audience.Mode{return fail(409,"The existing publication has a different audience.")}
  var linked string;if err=tx.QueryRowContext(ctx,"SELECT coalesce((SELECT id FROM native_story_uploads WHERE story_id=$1),'')",old.ID).Scan(&linked);err!=nil{return err}
  if linked!=uploadID||strings.TrimSpace(old.Caption)!=b.Caption||old.Background!=b.Background||old.Music!=b.Music||(video&&(old.Sticker!=sticker||storyStickerAnchor(old)!=anchor||old.Filter!=b.VideoFilter)){return fail(409,"Publication identity already used.")}
  if uploadID!=""&&(old.MediaType==nil||video!=(*old.MediaType=="video/mp4")||mediaPath!=uploadID+"."+nativeMediaExt(*old.MediaType)){
   return fail(409,"Publication identity already used for different media.")
  }
  count,mine,e:=nativeCount(ctx,tx,old.ID,owner);if e!=nil{return e}
  if err=tx.Commit();err!=nil{return err};w.Header().Set("Cache-Control","private, no-store")
  respond(w,200,nativeStoryPublication(owner,b.ClientID,mediaPath,old,count,mine,true));return nil
 }
 if !errors.Is(err,sql.ErrNoRows){return err}
 audience,err:=readNativeStoryAudience(ctx,tx,owner);if err!=nil{return err}
 if b.Audience!=nil&&*b.Audience!=audience{return fail(409,"Your story audience changed. Review it before publishing.")}
 if expandedNativeStoryMusic(b.Music){
  ready,err:=nativeStoryMusicCatalogReady(ctx,tx);if err!=nil{return err}
  if !ready||b.Audience==nil{return fail(409,"This soundtrack is unavailable. Refresh and review your Story before publishing.")}
 }
 visibility:=audience.Mode
 var kind *string;var bytes []byte;var digest string;var size *int64
 if uploadID!=""{
  err=tx.QueryRowContext(ctx,"SELECT media_type,payload,digest,size_bytes FROM native_story_uploads WHERE id=$1 AND owner_id=$2 AND story_id IS NULL AND message_id IS NULL AND expires_at>now() AND payload IS NOT NULL FOR UPDATE",uploadID,owner).Scan(&kind,&bytes,&digest,&size)
  if errors.Is(err,sql.ErrNoRows){
   // An absent or already claimed asset cannot prove this attempt is safe to
   // replace. The publication lookup above deliberately runs first.
   var expiredKind string
   e:=tx.QueryRowContext(ctx,"SELECT u.media_type FROM native_story_uploads u WHERE u.id=$1 AND u.owner_id=$2 AND "+nativeUnusedExpiredStoryUpload+" FOR UPDATE",uploadID,owner).Scan(&expiredKind)
   if e!=nil&&!errors.Is(e,sql.ErrNoRows){return e}
   if e==nil && mediaPath==uploadID+"."+nativeMediaExt(expiredKind) &&
    ((video&&expiredKind=="video/mp4")||(!video&&oneOf(expiredKind,"image/jpeg","image/png","image/webp"))){
    return nativeStoryUploadExpired{owner:owner,path:mediaPath,mediaType:expiredKind,publicationID:b.ClientID}
   }
   return fail(404,"Story media unavailable.")
  };if err!=nil{return err}
  if kind==nil||video&&*kind!="video/mp4"||!video&&!oneOf(*kind,"image/jpeg","image/png","image/webp"){return fail(415,"Story media type mismatch.")}
  if mediaPath!=uploadID+"."+nativeMediaExt(*kind){return fail(400,"Story upload path mismatch.")}
  // A draft accepted before container sanitization may still be staged.
  if video{bytes,err=stripStoryMP4UserMetadata(bytes);if err!=nil{return fail(415,"Choose a playable MP4 Story video.")}}
 }
 id,err:=randomHex(16);if err!=nil{return err};caption:=b.Caption;if caption==""{caption=" "}
 if _,err=tx.ExecContext(ctx,"INSERT INTO stories(id,author_id,client_id,caption,background,music,visibility,media_type,media_size,sticker,visual_filter) VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)",id,owner,b.ClientID,caption,b.Background,b.Music,visibility,kind,size,sticker,b.VideoFilter);err!=nil{return err}
 if anchor!=""{
  ready,e:=nativeStoryStickerPlacementReady(ctx,tx);if e!=nil{return e}
  if !ready{return fail(409,"Sticker placement isn't available here.")}
  if _,err=tx.ExecContext(ctx,"UPDATE stories SET video_sticker_anchor=$2 WHERE id=$1",id,anchor);err!=nil{return err}
 }
 if uploadID!=""{
  if _,err=tx.ExecContext(ctx,"INSERT INTO story_media(story_id,media_type,payload,digest) VALUES($1,$2,$3,$4)",id,kind,bytes,digest);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"UPDATE native_story_uploads SET story_id=$2,payload=NULL WHERE id=$1",uploadID,id);err!=nil{return err}
 }
 v,err:=scanStory(tx.QueryRowContext(ctx,lookup,owner,b.ClientID));if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};w.Header().Set("Cache-Control","private, no-store")
 respond(w,201,nativeStoryPublication(owner,b.ClientID,mediaPath,v,0,false,false));return nil
}
func (s *server) nativeDeleteStory(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeIdentity(r,owner,"");err!=nil{return err};ctx:=r.Context();id:=r.PathValue("story")
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 res,err:=tx.ExecContext(ctx,"UPDATE stories SET expires_at=least(expires_at,now()) WHERE id=$1 AND author_id=$2",id,owner);if err!=nil{return err};n,err:=res.RowsAffected();if err!=nil{return err};if n==0{return fail(404,"Story unavailable.")}
 if _,err=tx.ExecContext(ctx,"DELETE FROM story_media WHERE story_id=$1",id);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"DELETE FROM story_views WHERE story_id=$1",id);err!=nil{return err}
 ready,err:=nativeStoryPersonalSeenReady(ctx,tx);if err!=nil{return err}
 if ready{
  if _,err=tx.ExecContext(ctx,"DELETE FROM native_story_personal_seen WHERE story_id=$1",id);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,200,map[string]any{"ok":true,"deleteReceiptVersion":1,"ownerId":owner,"storyId":id})
 return nil
}
func (s *server) nativeStoryViewed(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("story")
 if !nativeCursorID.MatchString(id){return fail(400,"Invalid Story identity.")}
 var b struct{RequesterID string `json:"requesterId"`;ReceiptPolicy string `json:"receiptPolicy,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err};if err=nativeIdentity(r,owner,b.RequesterID);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 author,err:=authorizeStoryView(ctx,tx,r,owner,id);if err!=nil{return err}
 mayShare,err:=s.nativeStoryMayShare(ctx,tx,b.ReceiptPolicy,owner,id,author);if err!=nil{return err}
 if err=recordNativeStoryPersonalSeen(ctx,tx,owner,id,author);err!=nil{return err}
 receipts:=false
 if mayShare{receipts,err=recordSharedStoryView(ctx,tx,id,owner,author);if err!=nil{return err}}
 count,_,err:=nativeCount(ctx,tx,id,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,200,map[string]any{"viewReceiptVersion":1,"viewerId":owner,"storyId":id,"viewCount":count,"receiptVisible":receipts,"owner":author==owner});return nil
}
func (s *server) nativeStoryViewers(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeIdentity(r,owner,"");err!=nil{return err}
 ctx:=r.Context();id:=r.PathValue("story");limit,at,key,err:=nativePage(r,100);if err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var expires time.Time
 err=tx.QueryRowContext(ctx,"SELECT expires_at FROM stories WHERE id=$1 AND author_id=$2 AND expires_at>now()",id,owner).Scan(&expires)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Story unavailable.")};if err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT u.id,u.name,u.username,u.color,v.viewed_at FROM story_views v JOIN stories s ON s.id=v.story_id JOIN accounts u ON u.id=v.viewer_id WHERE v.story_id=$1 AND "+receiptAudience+" AND ($2='' OR (date_trunc('milliseconds',v.viewed_at),u.id)>($3,$2)) ORDER BY date_trunc('milliseconds',v.viewed_at),u.id LIMIT $4",id,key,at,limit+1)
 if err!=nil{return err};items:=[]map[string]any{}
 for rows.Next(){var uid,name,username,color string;var viewed time.Time;if err=rows.Scan(&uid,&name,&username,&color,&viewed);err!=nil{rows.Close();return err};items=append(items,map[string]any{"userId":uid,"name":name,"username":username,"color":color,"viewedAt":viewed})}
 err=rows.Err();rows.Close();if err!=nil{return err}
 more:=len(items)>limit;var next any;if more{items=items[:limit];v:=items[len(items)-1];next=nativeCursor(v["viewedAt"].(time.Time),v["userId"].(string))}
 if err=tx.Commit();err!=nil{return err}
 validFor:=time.Until(expires).Milliseconds()
 if validFor<=0{return fail(404,"Story unavailable.")}
 if validFor>6000{validFor=6000}
 scope:=map[string]any{"version":1,"ownerId":owner,"storyId":id,"cursor":r.URL.Query().Get("cursor"),"limit":limit,"validForMs":validFor}
 respond(w,200,map[string]any{"viewers":items,"hasMore":more,"nextCursor":next,"scope":scope});return nil
}
