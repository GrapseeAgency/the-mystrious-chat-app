package main

import(
 "bytes"
 "context"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "encoding/json"
 "errors"
 "io"
 "net/http"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
)

type storyMediaRequest struct{
 Caption string `json:"caption"`
 Background string `json:"background"`
 Music string `json:"music"`
 Visibility string `json:"visibility"`
 ClientID string `json:"clientId"`
 Filter string `json:"filter"`
 Sticker string `json:"sticker"`
}
func storyMediaKind(data []byte)string{
 k:=http.DetectContentType(data)
 if oneOf(k,"image/jpeg","image/png","image/webp","video/mp4","video/webm"){return k}
 return ""
}
func (s *server) publishStoryMedia(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 if err=s.throttle(ctx,"story-media",owner,15,time.Minute);err!=nil{return err}
 select{case s.uploads<-struct{}{}:defer func(){<-s.uploads}();default:return fail(429,"Upload capacity busy.")}
 r.Body=http.MaxBytesReader(w,r.Body,perFileLimit+65536)
 reader,err:=r.MultipartReader();if err!=nil{return fail(400,"Multipart story required.")}
 part,err:=reader.NextPart();if err!=nil{return fail(400,"Story metadata required.")}
 if part.FormName()!="metadata"{part.Close();return fail(400,"Story metadata required.")}
 raw,err:=io.ReadAll(io.LimitReader(part,8193));part.Close()
 if err!=nil||len(raw)>8192{return fail(400,"Invalid metadata.")}
 var b storyMediaRequest;d:=json.NewDecoder(strings.NewReader(string(raw)));d.DisallowUnknownFields()
 if err=d.Decode(&b);err!=nil{return fail(400,"Invalid story metadata.")};if d.Decode(new(any))!=io.EOF{return fail(400,"Invalid story metadata.")}
 b.Caption=strings.TrimSpace(b.Caption)
 if utf8.RuneCountInString(b.Caption)>280||!oneOf(b.Background,"dawn","forest","ocean","night")||!oneOf(b.Music,"none","dawn","tide","starlight")||!oneOf(b.Visibility,"private","connections","close")||!clientIDRE.MatchString(b.ClientID)||!oneOf(b.Filter,"original","warm","cool","mono")||!oneOf(b.Sticker,"none","star","heart","moon"){return fail(400,"Invalid story.")}
 part,err=reader.NextPart();if err!=nil{return fail(400,"Story file required.")}
 if part.FormName()!="file"{part.Close();return fail(400,"Story file required.")}
 data,err:=io.ReadAll(io.LimitReader(part,perFileLimit+1));part.Close()
 if err!=nil||len(data)==0||len(data)>perFileLimit{return fail(413,"Story media must be at most 10 MiB.")}
 extra,err:=reader.NextPart();if extra!=nil{extra.Close()};if err!=io.EOF{return fail(400,"Exactly one story file required.")}
 kind:=storyMediaKind(data);if kind==""{return fail(415,"Choose JPEG, PNG, WebP, MP4 or WebM.")}
 hash:=sha256.Sum256(data);digest:=hex.EncodeToString(hash[:])
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 lookup:="SELECT "+storyColumns+" FROM stories s JOIN accounts a ON a.id=s.author_id WHERE s.author_id=$1 AND s.client_id=$2"
 old,err:=scanStory(tx.QueryRowContext(ctx,lookup,owner,b.ClientID))
 if err==nil{
  if !old.ExpiresAt.After(time.Now()){return fail(410,"Story expired.")}
  if old.MediaType==nil||*old.MediaType!=kind||strings.TrimSpace(old.Caption)!=b.Caption||old.Background!=b.Background||old.Music!=b.Music||old.Visibility!=b.Visibility||old.Filter!=b.Filter||old.Sticker!=b.Sticker{return fail(409,"Publication identity already used.")}
  var stored string;if err=tx.QueryRowContext(ctx,"SELECT digest FROM story_media WHERE story_id=$1",old.ID).Scan(&stored);err!=nil{return err};if stored!=digest{return fail(409,"Publication identity already used for different media.")}
  if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"story":old});return nil
 }
 if !errors.Is(err,sql.ErrNoRows){return err}
 // Preserve exact submitted-byte receipts; store a same-size sanitized copy.
 if kind=="video/mp4"{data,err=stripStoryMP4UserMetadata(data);if err!=nil{return fail(415,"Choose a playable MP4 Story video.")}}
 now:=time.Now().UTC();q,err:=quotaAt(ctx,tx,owner,now);if err!=nil{return err}
 if q.RemainingBytes!=nil&&int64(len(data))>*q.RemainingBytes{return fail(429,"Daily upload allowance exhausted.")}
 id,err:=randomHex(16);if err!=nil{return err}
 // Existing text stories require at least one caption character. Store a
 // single space for a media-only story and expose a trimmed caption.
 storedCaption:=b.Caption;if storedCaption==""{storedCaption=" "}
 if _,err=tx.ExecContext(ctx,"INSERT INTO stories(id,author_id,client_id,caption,background,music,visibility,media_type,media_size,visual_filter,sticker) VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)",id,owner,b.ClientID,storedCaption,b.Background,b.Music,b.Visibility,kind,len(data),b.Filter,b.Sticker);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO story_media(story_id,media_type,payload,digest) VALUES($1,$2,$3,$4)",id,kind,data,digest);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO upload_accounting(account_id,day_utc,bytes) VALUES($1,$2::date,$3) ON CONFLICT(account_id,day_utc) DO UPDATE SET bytes=upload_accounting.bytes+excluded.bytes",owner,now.Format("2006-01-02"),len(data));err!=nil{return err}
 v,err:=scanStory(tx.QueryRowContext(ctx,lookup,owner,b.ClientID));if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,201,map[string]any{"ownerId":owner,"story":v});return nil
}
func (s *server) readStoryMedia(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var kind string;var data []byte
 err=tx.QueryRowContext(ctx,"SELECT m.media_type,m.payload FROM story_media m JOIN stories s ON s.id=m.story_id WHERE s.id=$2 AND "+storyAllowed,owner,r.PathValue("story")).Scan(&kind,&data)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Story media unavailable.")};if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 if kind=="video/mp4"{
  data,err=stripStoryMP4UserMetadata(data)
  if err!=nil{return fail(404,"Story video unavailable.")}
  // Bind native playback to the exact scrubbed representation, not the
  // submitted digest used to identify and replay the publication.
  if r.Header.Get("X-Anuxeve-Story-Video-Receipt")=="1"{
   digest:=sha256.Sum256(data)
   w.Header().Set("X-Anuxeve-Story-Video-Version","1")
   w.Header().Set("X-Anuxeve-Story-Video-Viewer",owner)
   w.Header().Set("X-Anuxeve-Story-Video-Id",r.PathValue("story"))
   w.Header().Set("X-Anuxeve-Story-Video-Bytes",strconv.Itoa(len(data)))
   w.Header().Set("X-Anuxeve-Story-Video-Sha256",hex.EncodeToString(digest[:]))
  }
 }
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 w.Header().Set("X-Content-Type-Options","nosniff");w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox")
 w.Header().Set("Content-Type",kind)
 // A video player's range requests are separately authorized and carry
 // the same private cache policy as the full-file request.
 if strings.HasPrefix(kind,"video/"){http.ServeContent(w,r,"story",time.Time{},bytes.NewReader(data));return nil}
 w.WriteHeader(200);_,_=w.Write(data);return nil
}
func (s *server) viewStory(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("story")
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 author,err:=authorizeStoryView(ctx,tx,r,owner,id);if err!=nil{return err}
 share,err:=recordSharedStoryView(ctx,tx,id,owner,author);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,200,map[string]any{"ownerId":owner,"storyId":id,"recorded":share&&owner!=author});return nil
}

// Bind the author, lock both sides in account order, then check visibility
// again. A deletion, audience change or block that won the lock cannot be
// followed by a receipt admitted from the old snapshot.
func authorizeStoryView(ctx context.Context,tx *sql.Tx,r *http.Request,viewer,id string)(string,error){
 var author string
 err:=tx.QueryRowContext(ctx,"SELECT s.author_id FROM stories s WHERE s.id=$2 AND "+storyAllowed,viewer,id).Scan(&author)
 if errors.Is(err,sql.ErrNoRows){return "",fail(404,"Story unavailable.")};if err!=nil{return "",err}
 accounts:=[]string{viewer}
 if author!=viewer{accounts=append(accounts,author)}
 if err=lockAccounts(ctx,tx,accounts...);err!=nil{return "",err}
 if err=validSession(ctx,tx,r,viewer);err!=nil{return "",err}
 var exact string
 err=tx.QueryRowContext(ctx,`SELECT s.author_id FROM stories s WHERE s.id=$2 AND s.author_id=$3
   AND s.expires_at>clock_timestamp() AND `+storyAllowed+` FOR SHARE OF s`,viewer,id,author).Scan(&exact)
 if errors.Is(err,sql.ErrNoRows){return "",fail(404,"Story unavailable.")};if err!=nil{return "",err}
 return exact,nil
}

// The caller holds both account locks and shared story row access.
// Never create a receipt while sharing is off: a later opt-in must
// not expose a view made without consent. The existing read predicate still
// hides previously shared receipts while sharing is off or access is gone.
func recordSharedStoryView(ctx context.Context, tx *sql.Tx, storyID, viewer, author string) (bool, error) {
 var share bool
 if err := tx.QueryRowContext(ctx, "SELECT story_receipts FROM accounts WHERE id=$1", viewer).Scan(&share); err != nil {
  return false, err
 }
 if !share || viewer == author {
  return false, nil
 }
 _, err := tx.ExecContext(ctx, "INSERT INTO story_views(story_id,viewer_id) VALUES($1,$2) ON CONFLICT DO NOTHING", storyID, viewer)
 return share, err
}
func (s *server) storyViewers(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("story")
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var exists bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM stories WHERE id=$1 AND author_id=$2 AND expires_at>now())",id,owner).Scan(&exists);err!=nil{return err}
 if !exists{return fail(404,"Story unavailable.")}
 rows,err:=tx.QueryContext(ctx,"SELECT u.id,u.name,v.viewed_at FROM story_views v JOIN accounts u ON u.id=v.viewer_id JOIN stories s ON s.id=v.story_id WHERE v.story_id=$1 AND s.author_id=$2 AND s.expires_at>now() AND "+receiptAudience+" ORDER BY v.viewed_at DESC,v.viewer_id LIMIT 100",id,owner)
 if err!=nil{return err};defer rows.Close();items:=[]map[string]any{}
 for rows.Next(){var id,name string;var at time.Time;if err=rows.Scan(&id,&name,&at);err!=nil{return err};items=append(items,map[string]any{"id":id,"name":name,"viewedAt":at})}
 if err=rows.Err();err!=nil{return err};if err=rows.Close();err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"storyId":id,"viewers":items});return nil
}
