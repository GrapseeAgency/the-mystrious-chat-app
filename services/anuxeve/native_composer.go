package main

import(
 "context"
 "crypto/hmac"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "encoding/json"
 "errors"
 "math"
 "net/http"
 "regexp"
 "strconv"
 "strings"
 "time"
 "unicode/utf16"
)

var nativeComposerRevision=regexp.MustCompile(`^[A-Za-z0-9_.:-]{1,256}$`)

type nativeComposerInput struct{
 UserID string `json:"userId"`
 Kind string `json:"kind"`
 TargetID string `json:"targetId"`
 RootID string `json:"rootId,omitempty"`
 Text *string `json:"text"`
 ClientID string `json:"clientId"`
 Expected *string `json:"expectedRevision,omitempty"`
 Predecessor *string `json:"predecessorClientId,omitempty"`
}

type nativeComposerProjection struct{
 Text,Revision string
 EditedAt *time.Time
 Counter int64
}

func(s *server) composerDigest(label string,values ...any)string{
 raw,_:=json.Marshal(values)
 mac:=hmac.New(sha256.New,s.secret)
 mac.Write([]byte("anuxeve/composer/v1:"+label+":"))
 mac.Write(raw)
 return hex.EncodeToString(mac.Sum(nil))
}

// A departed member's baseline cannot mutate a new membership, even if the
// room and user identifiers are reused.
func composerMembership(ctx context.Context,tx *sql.Tx,room,owner string)(time.Time,error){
 var at time.Time
 err:=tx.QueryRowContext(ctx,`SELECT CASE WHEN r.group_name IS NULL THEN r.created_at ELSE g.joined_at END
 FROM rooms r LEFT JOIN native_group_members g ON g.room_id=r.id AND g.account_id=$2 AND g.left_at IS NULL
 WHERE r.id=$1 AND r.retired_at IS NULL AND (r.group_name IS NULL OR g.account_id IS NOT NULL)`,room,owner).Scan(&at)
 return at,err
}

func(s *server) composerDraft(ctx context.Context,tx *sql.Tx,room,owner,root string,joined time.Time)(nativeComposerProjection,error){
 var out nativeComposerProjection
 err:=tx.QueryRowContext(ctx,`SELECT draft,revision FROM native_composer_drafts WHERE room_id=$1 AND account_id=$2
 AND root_id=$3 AND joined_at=$4`,room,owner,root,joined).Scan(&out.Text,&out.Counter)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return out,err}
 out.Revision=s.composerDigest("membership",room,owner,root,joined.UTC())+":"+strconv.FormatInt(out.Counter,10)
 return out,nil
}

func(s *server) composerEdit(ctx context.Context,tx *sql.Tx,room,owner,id string,joined time.Time)(nativeComposerProjection,error){
 var out nativeComposerProjection
 var root *string
 m,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND sender_id=$2 AND id=$3 AND NOT native_view_once",room,owner,id))
 if errors.Is(err,sql.ErrNoRows){return out,fail(404,"Message unavailable.")}
 if err!=nil{return out,err}
 if !nativeThreadRootAlive(m,time.Now()){return out,fail(410,"Message no longer available.")}
 if err=tx.QueryRowContext(ctx,"SELECT native_parent_id FROM messages WHERE id=$1",id).Scan(&root);err!=nil{return out,err}
 if root!=nil{if _,err=availableThreadRoot(ctx,tx,room,*root);err!=nil{return out,err}}
 if m.FileName!=nil||len(utf16.Encode([]rune(m.Body)))>2000{return out,fail(409,"This message cannot use synchronized editing.")}
 if err=rejectNativeObjectTextEdit(ctx,tx,id);err!=nil{return out,err}
 out.Text,out.EditedAt=m.Body,m.EditedAt
 var stamp any
 if m.EditedAt!=nil{stamp=nativeStamp(*m.EditedAt)}
 out.Revision=s.composerDigest("edit",room,owner,id,joined.UTC(),m.Body,stamp)
 return out,nil
}

func(s *server) nativeComposerState(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 q:=r.URL.Query()
 var b nativeComposerInput
 write:=r.Method==http.MethodPatch
 if write{
  if err=decode(w,r,&b);err!=nil{return err}
  if !nativeCursorID.MatchString(b.ClientID)||b.Text==nil||len(utf16.Encode([]rune(*b.Text)))>2000||
   strings.ContainsRune(*b.Text,0)||(b.Expected==nil)==(b.Predecessor==nil)||
   b.Expected!=nil&&!nativeComposerRevision.MatchString(*b.Expected)||
   b.Predecessor!=nil&&(!nativeCursorID.MatchString(*b.Predecessor)||*b.Predecessor==b.ClientID){
   return fail(400,"A valid immutable composer operation is required.")
  }
 }else{b.UserID,b.Kind,b.TargetID,b.RootID=q.Get("userId"),q.Get("kind"),q.Get("targetId"),q.Get("rootId")}
 if b.UserID!=owner{return fail(403,"Account mismatch.")}
 if !oneOf(b.Kind,"draft","edit")||!nativeCursorID.MatchString(b.TargetID)||
  b.RootID!=""&&(!nativeCursorID.MatchString(b.RootID)||b.Kind=="edit"){
  return fail(400,"Invalid composer scope.")
 }
 if write&&b.Kind=="edit"&&strings.TrimSpace(*b.Text)==""{return fail(400,"Enter a message.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()
 room:=b.TargetID
 if b.Kind=="edit"{
  err=tx.QueryRowContext(ctx,"SELECT room_id FROM messages WHERE id=$1 AND sender_id=$2",b.TargetID,owner).Scan(&room)
  if errors.Is(err,sql.ErrNoRows){return fail(404,"Message unavailable.")}
  if err!=nil{return err}
 }
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 joined,err:=composerMembership(ctx,tx,room,owner)
 if err!=nil{return err}
 if b.RootID!=""{
  if _,err=availableThreadRoot(ctx,tx,room,b.RootID);err!=nil{return err}
 }
 snapshot:=func()(nativeComposerProjection,error){
  if b.Kind=="edit"{return s.composerEdit(ctx,tx,room,owner,b.TargetID,joined)}
  return s.composerDraft(ctx,tx,room,owner,b.RootID,joined)
 }
 current,err:=snapshot()
 if err!=nil{return err}
 var result map[string]any
 if write{
  hash:=s.composerDigest("request",owner,b.Kind,b.TargetID,b.RootID,b.Text,b.Expected,b.Predecessor)
  var savedHash,revision,outcome string
  // Room locks also serialize operations for the same owner (memberships
  // and DMs lock the account) before replay or predecessor resolution.
  err=tx.QueryRowContext(ctx,`SELECT request_digest,revision,outcome FROM native_composer_operations
   WHERE account_id=$1 AND client_id=$2`,owner,b.ClientID).Scan(&savedHash,&revision,&outcome)
  if err==nil{
   if savedHash!=hash{return fail(409,"Composer operation identity already used.")}
   if outcome=="applied"&&revision!=current.Revision{outcome="superseded"}
   result=map[string]any{"clientId":b.ClientID,"outcome":outcome,"changed":false}
  }else{
   if !errors.Is(err,sql.ErrNoRows){return err}
   expected:=""
   if b.Expected!=nil{expected=*b.Expected}
   if b.Predecessor!=nil{
    var kind,target,root,previous,priorOutcome string
    err=tx.QueryRowContext(ctx,`SELECT kind,target_id,root_id,revision,outcome FROM native_composer_operations
     WHERE account_id=$1 AND client_id=$2`,owner,*b.Predecessor).Scan(&kind,&target,&root,&previous,&priorOutcome)
    if errors.Is(err,sql.ErrNoRows){return fail(409,"The preceding composer operation must finish first.")}
    if err!=nil{return err}
    if kind!=b.Kind||target!=b.TargetID||root!=b.RootID{return fail(400,"The preceding operation belongs to a different composer.")}
    if priorOutcome=="applied"{expected=previous}
   }
   outcome="conflict"
   if expected==current.Revision{
    if b.Kind=="draft"{
     if current.Counter==math.MaxInt64{return fail(409,"Draft revision exhausted.")}
     _,err=tx.ExecContext(ctx,`INSERT INTO native_composer_drafts(room_id,account_id,root_id,joined_at,draft,revision)
      VALUES($1,$2,$3,$4,$5,$6) ON CONFLICT(room_id,account_id,root_id) DO UPDATE
      SET joined_at=excluded.joined_at,draft=excluded.draft,revision=excluded.revision`,room,owner,b.RootID,joined,*b.Text,current.Counter+1)
     if err==nil&&b.RootID==""{
      _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner)
     }
    }else{
     tier,e:=membershipAt(ctx,tx,owner)
     if e!=nil{return e}
     window:=15*time.Minute
     if tier.Premium{window=24*time.Hour}
     var changed string
     err=tx.QueryRowContext(ctx,`UPDATE messages SET body=$2,effect=CASE WHEN (effect='emoji_burst' AND NOT $4) OR (effect='emoji_pop' AND NOT $5) THEN 'none' ELSE effect END,
       edited_at=greatest(clock_timestamp(),edited_at+interval '1 microsecond'),revision=revision+1
       WHERE id=$1 AND created_at>=clock_timestamp()-make_interval(secs=>$3) AND deleted_at IS NULL
       AND (expires_at IS NULL OR expires_at>clock_timestamp()) RETURNING id`,b.TargetID,*b.Text,window.Seconds(),validBurstEmoji(*b.Text),validPopEmoji(*b.Text)).Scan(&changed)
     if errors.Is(err,sql.ErrNoRows){return fail(403,"The edit window has ended.")}
    }
    if err!=nil{return err}
    current,err=snapshot()
    if err!=nil{return err}
    outcome="applied"
   }
   if _,err=tx.ExecContext(ctx,`INSERT INTO native_composer_operations(account_id,client_id,kind,target_id,root_id,request_digest,revision,outcome)
    VALUES($1,$2,$3,$4,$5,$6,$7,$8)`,owner,b.ClientID,b.Kind,b.TargetID,b.RootID,hash,current.Revision,outcome);err!=nil{return err}
   result=map[string]any{"clientId":b.ClientID,"outcome":outcome,"changed":outcome=="applied"}
  }
 }else{result=map[string]any{}}
 var root,edited any
 if b.RootID!=""{root=b.RootID}
 if current.EditedAt!=nil{edited=nativeStamp(*current.EditedAt)}
 result["composerVersion"],result["userId"],result["kind"],result["targetId"]=1,owner,b.Kind,b.TargetID
 result["rootId"],result["conversationId"],result["text"],result["revision"],result["editedAt"]=root,room,current.Text,current.Revision,edited
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,result)
 return nil
}
