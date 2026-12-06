package main

import(
 "context"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "encoding/json"
 "errors"
 "net/http"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
 "github.com/jackc/pgx/v5/pgconn"
)
func nativeProfileView(ctx context.Context,tx *sql.Tx,viewer,subject string)(map[string]any,int64,error){
 var id,name,username,color,about,presence string
 var avatar,cover,icon,status *string
 var created time.Time;var active *time.Time;var private,showSeen bool;var rev int64
 err:=tx.QueryRowContext(ctx,"SELECT a.id,a.name,a.username,a.color,a.about,a.presence,a.avatar_path,a.cover_path,a.status_icon,a.status_text,a.created_at,a.last_active_at,a.private_account,coalesce((n.extras->>'lastSeenVisible')::boolean,true),a.revision FROM accounts a LEFT JOIN native_settings n ON n.account_id=a.id WHERE a.id=$1",subject).Scan(&id,&name,&username,&color,&about,&presence,&avatar,&cover,&icon,&status,&created,&active,&private,&showSeen,&rev)
 if errors.Is(err,sql.ErrNoRows){return nil,0,fail(404,"Profile unavailable.")};if err!=nil{return nil,0,err}
 full:=viewer==subject||!private
 presenceAudience:=viewer==subject
 if viewer!=subject{
  low,high,e:=pair(viewer,subject);if e!=nil{return nil,0,e}
  b,e:=blocked(ctx,tx,viewer,subject);if e!=nil{return nil,0,e};if b{return nil,0,fail(404,"Profile unavailable.")}
  c,e:=getConnection(ctx,tx,low,high);if e!=nil{return nil,0,e};presenceAudience=c.State=="accepted";full=full||presenceAudience
 }
 if !full{about="";cover=nil;icon=nil;status=nil;active=nil;showSeen=false}
 var availability any
 online:=false
 switch {
 case !presenceAudience:
  active=nil
 case viewer==subject && (!showSeen || presence=="invisible"):
  // The owner manages visibility in their own settings.
  active=nil
 default:
  availability,online,active=projectNativePresence(presence,active,showSeen)
 }
 m,err:=membershipAt(ctx,tx,subject);if err!=nil{return nil,0,err}
 return map[string]any{"id":id,"name":name,"username":username,"color":color,"avatar":avatar,"coverImage":cover,"about":about,"bio":about,"createdAt":created,"lastSeenAt":active,"lastSeen":active,"availability":availability,"statusEmoji":icon,"statusText":status,"verified":m.Badge!="none","badge":m.Badge,"online":online},rev,nil
}
func (s *server) nativeProfileRead(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 viewer,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();peer:=r.PathValue("peer")
 if !nativeHistoryID(peer){return fail(404,"Profile unavailable.")}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
 u,rev,err:=nativeProfileView(ctx,tx,viewer,peer);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"user":u,"revision":rev,"profileScope":map[string]any{
  "version":1,"viewerId":viewer,"subjectId":peer,"revision":rev,
 }})
 return nil
}
func profileColor(v string)string{
 colors:=map[string]string{"emerald":"#2f9c78","rose":"#d46c85","amber":"#c88f43","violet":"#9277c9","teal":"#408e8c","orange":"#d37b4b","pink":"#d581b3","cyan":"#4e9da9"}
 if c,ok:=colors[v];ok{return c};if colorRE.MatchString(v){return v};return ""
}
func claimProfilePhoto(ctx context.Context,tx *sql.Tx,owner,path string)error{
 id,ok:=nativeUploadID(path);if !ok{return fail(400,"Choose an uploaded photo.")}
 var kind string
 err:=tx.QueryRowContext(ctx,"SELECT media_type FROM profile_media WHERE id=$1 AND owner_id=$2",id,owner).Scan(&kind)
 if errors.Is(err,sql.ErrNoRows){
  var data []byte
  err=tx.QueryRowContext(ctx,"SELECT media_type,payload FROM native_story_uploads WHERE id=$1 AND owner_id=$2 AND story_id IS NULL AND expires_at>now() AND payload IS NOT NULL FOR UPDATE",id,owner).Scan(&kind,&data)
  if errors.Is(err,sql.ErrNoRows){return fail(404,"Photo unavailable.")};if err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"INSERT INTO profile_media(id,owner_id,media_type,payload) VALUES($1,$2,$3,$4)",id,owner,kind,data);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"UPDATE native_story_uploads SET payload=NULL WHERE id=$1",id);err!=nil{return err}
 }else if err!=nil{return err}
 ext:=map[string]string{"image/jpeg":"jpg","image/png":"png","image/webp":"webp"}[kind]
 if path!="/api/uploads/"+id+"."+ext{return fail(400,"Photo path mismatch.")}
 return nil
}
func profileMediaRead(ctx context.Context,tx *sql.Tx,viewer,id,raw string)(string,[]byte,error){
 var kind string;var data []byte
 // Only current profile references authorize access; retired photos are not
 // public URLs. Cover visibility and blocks are checked in the same query.
 err:=tx.QueryRowContext(ctx,`SELECT p.media_type,p.payload FROM profile_media p JOIN accounts a ON a.id=p.owner_id
 WHERE p.id=$2 AND (a.avatar_path=$3 OR (a.cover_path=$3 AND (NOT a.private_account OR a.id=$1 OR EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND ((c.low_id=$1 AND c.high_id=a.id) OR (c.high_id=$1 AND c.low_id=a.id))))))
 AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id))`,viewer,id,"/api/uploads/"+raw).Scan(&kind,&data)
 return kind,data,err
}
// Read only the exact current cover of the reviewed profile, never fall
// through to the avatar, general upload, story, or chat-media grants.
func (s *server) nativeProfileCover(w http.ResponseWriter,r *http.Request)error{
 viewer,err:=s.actor(r);if err!=nil{return err}
 subject,file:=r.PathValue("subject"),r.PathValue("file")
 if !nativeCursorID.MatchString(subject)||!nativeMediaRE.MatchString(file){return fail(404,"Profile cover unavailable.")}
 id,ext,_:=strings.Cut(file,".")
 kind:=map[string]string{"jpg":"image/jpeg","png":"image/png","webp":"image/webp"}[ext]
 if kind==""{return fail(404,"Profile cover unavailable.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
 var data []byte
 err=tx.QueryRowContext(ctx,`SELECT p.payload FROM profile_media p JOIN accounts a ON a.id=p.owner_id
 WHERE a.id=$2 AND p.id=$3 AND a.cover_path=$4 AND p.media_type=$5
 AND octet_length(p.payload) BETWEEN 1 AND 10485760
 AND (a.id=$1 OR NOT a.private_account OR EXISTS(SELECT 1 FROM connections c
 WHERE c.state='accepted' AND ((c.low_id=$1 AND c.high_id=a.id) OR (c.high_id=$1 AND c.low_id=a.id))))
 AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id))`,
 viewer,subject,id,"/api/uploads/"+file,kind).Scan(&data)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Profile cover unavailable.")};if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Content-Type",kind)
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Set("Vary","Authorization")
 w.Header().Set("X-Content-Type-Options","nosniff")
 w.Header().Set("X-Anuxeve-Cover-Subject",subject)
 w.Header().Set("X-Anuxeve-Cover-File",file)
 w.Header().Set("Content-Length",strconv.Itoa(len(data)))
 _,_=w.Write(data);return nil
}
func (s *server) nativeProfilePatch(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if r.PathValue("peer")!=owner{return fail(403,"Account mismatch.")};ctx:=r.Context()
 var body map[string]any;if err=decode(w,r,&body);err!=nil{return err};if body==nil{return fail(400,"Invalid profile.")}
 client:="";if v,ok:=body["clientId"];ok{client,ok=v.(string);if !ok||!clientIDRE.MatchString(client){return fail(400,"Invalid profile operation identity.")};delete(body,"clientId")}
 delete(body,"intentAt")
 if len(body)==0{return fail(400,"No profile changes.")}
 var expected *int64
 if r.URL.Query().Has("profileRevision") {
  revision,e:=strconv.ParseInt(r.URL.Query().Get("profileRevision"),10,64)
  if e!=nil||revision<0||revision==1<<63-1||client==""{return fail(400,"Review your current profile before saving.")}
  expected=&revision
 }
 raw,err:=json.Marshal(body);if err!=nil{return err}
 if expected!=nil{raw=append(raw,[]byte("|reviewed:"+strconv.FormatInt(*expected,10))...)}
 hash:=sha256.Sum256(raw);digest:=hex.EncodeToString(hash[:])
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var current int64
 if expected!=nil {
  if err=tx.QueryRowContext(ctx,"SELECT revision FROM accounts WHERE id=$1",owner).Scan(&current);err!=nil{return err}
 }
 proof:=func(actual int64) map[string]any {
  return map[string]any{"version":1,"viewerId":owner,"clientId":client,"expectedRevision":*expected,"currentRevision":actual}
 }
 if client!=""{
  var d string;var prior []byte
  err=tx.QueryRowContext(ctx,"SELECT digest,receipt FROM native_profile_operations WHERE account_id=$1 AND client_id=$2",owner,client).Scan(&d,&prior)
  if err==nil{
   if d!=digest{return fail(409,"Profile operation identity already used.")}
   var result map[string]json.RawMessage;if err=json.Unmarshal(prior,&result);err!=nil{return err}
   result["replayed"]=json.RawMessage("true")
   if expected!=nil{
    scoped,e:=json.Marshal(proof(current));if e!=nil{return e}
    result["profileWriteScope"]=scoped
   }
   if err=tx.Commit();err!=nil{return err}
   respond(w,200,result);return nil
  }
  if !errors.Is(err,sql.ErrNoRows){return err}
 }
 if expected!=nil&&current!=*expected{
  respond(w,409,map[string]any{"code":"profile_review_changed","error":"Your profile changed. Review the current version before saving."})
  return nil
 }
 for k,raw:=range body{
  v,ok:=raw.(string);if !ok&&raw!=nil{return fail(400,"Invalid profile field: "+k)};v=strings.TrimSpace(v)
  column:="";var value any=v
  switch k{
  case "name":if !ok||utf8.RuneCountInString(v)<1||utf8.RuneCountInString(v)>60{return fail(400,"Invalid name.")};column="name"
  case "username":v=strings.ToLower(strings.TrimPrefix(v,"@"));if !usernameRE.MatchString(v){return fail(400,"Invalid username.")};value=v;column="username"
  case "about":if !ok||utf8.RuneCountInString(v)>280{return fail(400,"Invalid bio.")};column="about"
  case "color":v=profileColor(v);if v==""{return fail(400,"Invalid avatar color.")};value=v;column="color"
  case "avatar","coverImage":column="avatar_path";if k=="coverImage"{column="cover_path"};if v==""{value=nil}else{if !strings.HasPrefix(v,"/api/uploads/"){v="/api/uploads/"+v};if err=claimProfilePhoto(ctx,tx,owner,v);err!=nil{return err};value=v}
  case "statusEmoji":column="status_icon";if v==""{value=nil}else if !oneOf(v,"flame","sparkles","target","coffee","headphones","moon","bulb","rocket","sleep","food","vacation"){return fail(400,"Invalid status icon.")}
  case "statusText":column="status_text";if utf8.RuneCountInString(v)>48{return fail(400,"Status is limited to 48 characters.")};if v==""{value=nil}
  default:return fail(400,"Unsupported profile field.")
  }
  if _,err=tx.ExecContext(ctx,"UPDATE accounts SET "+column+"=$2 WHERE id=$1",owner,value);err!=nil{var pe *pgconn.PgError;if errors.As(err,&pe)&&pe.Code=="23505"{return fail(409,"Username already taken.")};return err}
 }
 if _,err=tx.ExecContext(ctx,"UPDATE accounts SET revision=revision+1 WHERE id=$1",owner);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"DELETE FROM profile_media p USING accounts a WHERE p.owner_id=$1 AND a.id=$1 AND coalesce(a.avatar_path,'') NOT LIKE '/api/uploads/'||p.id||'.%' AND coalesce(a.cover_path,'') NOT LIKE '/api/uploads/'||p.id||'.%'",owner);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
 u,rev,err:=nativeProfileView(ctx,tx,owner,owner);if err!=nil{return err};result:=map[string]any{"user":u,"revision":rev}
 if expected!=nil{result["replayed"]=false;result["profileWriteScope"]=proof(rev)}
 if client!=""{data,e:=json.Marshal(result);if e!=nil{return e};if _,err=tx.ExecContext(ctx,"INSERT INTO native_profile_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)",owner,client,digest,string(data));err!=nil{return err}}
 if err=tx.Commit();err!=nil{return err};respond(w,200,result);return nil
}
func (s *server) checkUsername(w http.ResponseWriter,r *http.Request)error{
 handle:=strings.ToLower(strings.TrimPrefix(strings.TrimSpace(r.URL.Query().Get("username")),"@"))
 if !usernameRE.MatchString(handle){return fail(400,"Invalid username.")}
 if err:=s.throttle(r.Context(),"handle-check","all",120,time.Minute);err!=nil{return err}
 var taken bool;if err:=s.db.QueryRowContext(r.Context(),"SELECT EXISTS(SELECT 1 FROM accounts WHERE username=$1)",handle).Scan(&taken);err!=nil{return err}
 respond(w,200,map[string]any{"available":!taken,"suggestion":nil});return nil
}
func (s *server) nativeDirectory(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();q:=r.URL.Query()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 if handle:=strings.ToLower(strings.TrimPrefix(strings.TrimSpace(q.Get("username")),"@"));handle!=""{
  if !usernameRE.MatchString(handle){return fail(400,"Invalid username.")}
  var id string;err=tx.QueryRowContext(ctx,"SELECT id FROM accounts WHERE username=$1",handle).Scan(&id);if errors.Is(err,sql.ErrNoRows){return fail(404,"Account unavailable.")};if err!=nil{return err}
  u,_,err:=nativeProfileView(ctx,tx,owner,id);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"user":u});return nil
 }
 // Name lookup is restricted to the same discoverable/connected set as
 // directory browsing. Exact handles are the deliberate contact exception.
 visible:=`(a.id=$1 OR (NOT a.private_account AND a.discovery<>'off') OR EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND ((c.low_id=$1 AND c.high_id=a.id) OR (c.high_id=$1 AND c.low_id=a.id)))) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id))`
 if name:=strings.TrimSpace(q.Get("name"));name!=""{
  var id string;err=tx.QueryRowContext(ctx,"SELECT a.id FROM accounts a WHERE "+visible+" AND lower(a.name)=lower($2) ORDER BY a.id LIMIT 1",owner,name).Scan(&id);if errors.Is(err,sql.ErrNoRows){return fail(404,"Account unavailable.")};if err!=nil{return err}
  u,_,err:=nativeProfileView(ctx,tx,owner,id);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"user":u});return nil
 }
 limit:=100;if raw:=q.Get("limit");raw!=""{n,e:=strconv.Atoi(raw);if e!=nil||n<1||n>500{return fail(400,"Invalid directory limit.")};limit=n}
 after:=q.Get("after");if len(after)>128{return fail(400,"Invalid cursor.")}
 rawQuery:=q.Get("q")
 if len(rawQuery)>256{return fail(400,"Use a shorter name or username.")}
 rawQuery=strings.TrimSpace(rawQuery)
 handlesOnly:=strings.HasPrefix(rawQuery,"@")
 term:=strings.ToLower(strings.TrimSpace(strings.TrimPrefix(rawQuery,"@")))
 if len(term)>256{return fail(400,"Use a shorter name or username.")}
 for _,c:=range term{if c<32||c==127{return fail(400,"Invalid directory search.")}}
 rows,err:=tx.QueryContext(ctx,"SELECT a.id FROM accounts a WHERE "+visible+` AND a.id COLLATE "C">$2
  AND ($4='' OR ($5 AND strpos(a.username,$4)=1) OR (NOT $5 AND (strpos(lower(a.name),$4)>0 OR strpos(a.username,$4)>0)))
  ORDER BY a.id COLLATE "C" LIMIT $3`,owner,after,limit+1,term,handlesOnly);if err!=nil{return err}
 ids:=[]string{};for rows.Next(){var id string;if err=rows.Scan(&id);err!=nil{rows.Close();return err};ids=append(ids,id)};err=rows.Err();rows.Close();if err!=nil{return err}
 var next any;if len(ids)>limit{ids=ids[:limit];next=ids[len(ids)-1]}
 users:=[]map[string]any{};for _,id:=range ids{u,_,e:=nativeProfileView(ctx,tx,owner,id);if e!=nil{return e};users=append(users,u)}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"users":users,"nextCursor":next,"hasMore":next!=nil,"directoryScope":map[string]any{
  "version":1,"viewerId":owner,"query":q.Get("q"),"after":after,"limit":limit,
 }})
 return nil
}
func (s *server) presenceHeartbeat(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var signal struct{
  ProfileAudio bool `json:"profileAudio"`
  ActivityRevision int64 `json:"activityRevision"`
 }
 if r.ContentLength!=0{if err=decode(w,r,&signal);err!=nil{return err}}
 kind:="anuxeve";if signal.ProfileAudio{kind="profile-audio"}
 // Serialize with privacy changes so an in-flight heartbeat cannot republish
 // the timestamp from a settings snapshot taken before sharing was disabled.
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 _,err=tx.ExecContext(ctx,"UPDATE accounts SET last_active_at=now() WHERE id=$1 AND presence<>'invisible' AND (SELECT extras->'lastSeenVisible' FROM native_settings WHERE account_id=$1) IS DISTINCT FROM 'false'::jsonb AND (last_active_at IS NULL OR last_active_at<now()-interval '8 seconds')",owner);if err!=nil{return err}
 revision,err:=renewNativeForegroundActivity(ctx,tx,owner,hashToken(bearer(r)),kind,signal.ActivityRevision);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,200,map[string]any{"ok":true,"ownerId":owner,"activityRevision":revision});return nil
}

// Room headers need only the exact DM peer's presence, not a profile or a
// directory read. An old room is not a grant to follow a former connection.
func(s *server) nativeRoomPresence(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 room:=r.PathValue("room");if len(room)==0||len(room)>128||nativeGroupID(room)||nativeNotebookID(room){return fail(404,"Presence unavailable.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var peer,mode string
 var active *time.Time
 var showSeen bool
 err=tx.QueryRowContext(ctx,`SELECT a.id,a.presence,a.last_active_at,
  n.extras->'lastSeenVisible' IS DISTINCT FROM 'false'::jsonb FROM rooms r
  JOIN accounts a ON a.id=CASE WHEN r.low_id=$1 THEN r.high_id ELSE r.low_id END
  LEFT JOIN native_settings n ON n.account_id=a.id
  WHERE r.id=$2 AND r.retired_at IS NULL AND r.group_name IS NULL AND $1 IN(r.low_id,r.high_id)
   AND EXISTS(SELECT 1 FROM connections c WHERE c.low_id=r.low_id AND c.high_id=r.high_id AND c.state='accepted')
   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocker=a.id AND b.blocked=$1))`,owner,room).Scan(&peer,&mode,&active,&showSeen)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
 var visible *string
 var availability any
 if err==nil{
  visible=&peer
  availability,_,active=projectNativePresence(mode,active,showSeen)
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"peerId":visible,"availability":availability,"lastSeenAt":active});return nil
}

// Only call after establishing a presence grant. Hidden accounts should look
// offline to that audience, without the last-seen timestamp from an older mode.
func projectNativePresence(mode string,active *time.Time,showSeen bool)(string,bool,*time.Time){
 if !showSeen||mode=="invisible"{return "offline",false,nil}
 availability,online:=nativeAvailability(mode,active)
 return availability,online,active
}

func nativeAvailability(mode string,active *time.Time)(string,bool){
 if active==nil{return "offline",false}
 age:=time.Since(*active)
 if age<0||age>=5*time.Minute{return "offline",false}
 online:=mode!="away"&&age<45*time.Second
 switch{
 case mode=="dnd":return "dnd",online
 case !online:return "away",false
 default:return "available",true
 }
}
