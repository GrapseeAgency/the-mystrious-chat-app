package main

import (
 "context"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "encoding/json"
 "errors"
 "net/http"
 "regexp"
 "sort"
 "time"
)

type settingsStamp struct { Rev int64 `json:"rev"`; IntentAt time.Time `json:"intentAt"`; Writer string `json:"writer"` }
type settingsSnapshot struct {
 OwnerID string `json:"ownerId"`
 Preferences map[string]any `json:"preferences"`
 Revision int64 `json:"revision"`
 FieldStamps map[string]settingsStamp `json:"fieldStamps"`
 Applied []string `json:"applied"`
 Superseded []string `json:"superseded"`
 Replayed bool `json:"replayed,omitempty"`
}
var themeRoomRE=regexp.MustCompile("^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
func defaultsNative()map[string]any{
 return map[string]any{"bubbleRadius":"lg","density":"cozy","wallpaper":"none","notifPreviews":true,"notifSound":true,"notifVibrate":false,"lastSeenVisible":true,"presenceMode":"available","storyViewReceipts":true,"privateAccount":false,"readReceipts":true,"typingVisible":true,"reducedMotion":false,"allowWhisperline":true,"fx.webglMode":"off","chat.convThemes":map[string]any{}}
}
func settingValue(key string,value any)bool{
 switch key{
 case "notifPreviews","notifSound","notifVibrate","lastSeenVisible","storyViewReceipts","privateAccount","readReceipts","typingVisible","reducedMotion","allowWhisperline":
  _,ok:=value.(bool);return ok
 case "chat.convThemes":
  m,ok:=value.(map[string]any);if !ok||len(m)>48{return false}
  for id,raw:=range m{
   if !themeRoomRE.MatchString(id)||oneOf(id,"constructor","prototype"){return false}
   v,ok:=raw.(map[string]any);if !ok||len(v)<1||len(v)>2{return false}
   wallpaper,ok:=v["wallpaper"].(string);if !ok||!oneOf(wallpaper,"none","aurora","dusk","forest","mono"){return false}
   for k,x:=range v{if k=="wallpaper"{continue};t,ok:=x.(string);if k!="tint"||!ok||!oneOf(t,"emerald","rose","amber","violet","teal"){return false}}
  }
  return true
 }
 v,ok:=value.(string);if !ok{return false}
 switch key{
 case "bubbleRadius":return oneOf(v,"md","lg","pill")
 case "density":return oneOf(v,"cozy","compact")
 case "wallpaper":return oneOf(v,"none","aurora","dusk","forest","mono")
 case "presenceMode":return oneOf(v,"available","away","dnd","invisible")
 case "fx.webglMode":return oneOf(v,"off","aurora","caustics","mesh","stars","liquid")
 }
 return false
}
func loadSettings(ctx context.Context,tx *sql.Tx,owner string)(settingsSnapshot,error){
 s:=settingsSnapshot{OwnerID:owner,Preferences:defaultsNative(),FieldStamps:map[string]settingsStamp{},Applied:[]string{},Superseded:[]string{}}
 var raw []byte
 err:=tx.QueryRowContext(ctx,"SELECT revision,extras FROM native_settings WHERE account_id=$1",owner).Scan(&s.Revision,&raw)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return s,err}
 if err==nil{
  var extras map[string]any;if err=json.Unmarshal(raw,&extras);err!=nil{return s,err}
  for k,v:=range extras{if settingValue(k,v){s.Preferences[k]=v}}
 }
 var private,receipts bool;var presence string
 if err=tx.QueryRowContext(ctx,"SELECT private_account,presence,story_receipts FROM accounts WHERE id=$1",owner).Scan(&private,&presence,&receipts);err!=nil{return s,err}
 p,err:=readChatPrefs(ctx,tx,owner);if err!=nil{return s,err}
 s.Preferences["privateAccount"]=private;s.Preferences["presenceMode"]=presence;s.Preferences["storyViewReceipts"]=receipts
 s.Preferences["readReceipts"]=p.ReadReceipts;s.Preferences["typingVisible"]=p.TypingVisible;s.Preferences["reducedMotion"]=p.ReducedMotion
 rows,err:=tx.QueryContext(ctx,"SELECT field,intent_at,revision,writer FROM native_settings_stamps WHERE account_id=$1 AND field NOT LIKE 'chat.convThemes:%'",owner)
 if err!=nil{return s,err};defer rows.Close()
 for rows.Next(){var k string;var stamp settingsStamp;if err=rows.Scan(&k,&stamp.IntentAt,&stamp.Rev,&stamp.Writer);err!=nil{return s,err};s.FieldStamps[k]=stamp}
 return s,rows.Err()
}
func nextSettingsRevision(ctx context.Context,tx *sql.Tx,owner string)(int64,error){
 var rev int64;err:=tx.QueryRowContext(ctx,"INSERT INTO native_settings(account_id,revision) VALUES($1,1) ON CONFLICT(account_id) DO UPDATE SET revision=native_settings.revision+1 RETURNING revision",owner).Scan(&rev);return rev,err
}
func stampSetting(ctx context.Context,tx *sql.Tx,owner,key,writer string,at time.Time,rev int64)error{
 _,err:=tx.ExecContext(ctx,"INSERT INTO native_settings_stamps(account_id,field,intent_at,revision,writer) VALUES($1,$2,$3,$4,$5) ON CONFLICT(account_id,field) DO UPDATE SET intent_at=excluded.intent_at,revision=excluded.revision,writer=excluded.writer",owner,key,at,rev,writer);return err
}
func stampWebSettings(ctx context.Context,tx *sql.Tx,owner string,fields []string)error{
 if len(fields)==0{return nil};rev,err:=nextSettingsRevision(ctx,tx,owner);if err!=nil{return err}
 now:=time.Now().UTC()
 for _,k:=range fields{if err=stampSetting(ctx,tx,owner,k,"web",now,rev);err!=nil{return err}}
 _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);return err
}
func (s *server) nativeSettings(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if r.URL.Query().Get("userId")!=owner{return fail(403,"Account mismatch.")}
 tx,err:=s.db.BeginTx(r.Context(),&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(r.Context(),tx,r,owner);err!=nil{return err}
 p,err:=loadSettings(r.Context(),tx,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 respond(w,200,p);return nil
}
func (s *server) nativePatchSettings(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var b struct{UserID string `json:"userId"`;Preferences map[string]any `json:"preferences"`;ClientID string `json:"clientId,omitempty"`;IntentAt string `json:"intentAt,omitempty"`;FieldTimes map[string]string `json:"fieldTimes,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if b.UserID!=owner{return fail(403,"Account mismatch.")}
 if b.Preferences==nil||len(b.Preferences)>32||(b.ClientID!=""&&!clientIDRE.MatchString(b.ClientID)){return fail(400,"Invalid settings instructions.")}
 raw,err:=json.Marshal(b.Preferences);if err!=nil{return err};if len(raw)>4096{return fail(413,"Preferences payload too large.")}
 h:=sha256.Sum256(raw);digest:=hex.EncodeToString(h[:])
 now:=time.Now().UTC();fallback:=now
 if b.IntentAt!=""{fallback,err=time.Parse(time.RFC3339Nano,b.IntentAt);if err!=nil||fallback.After(now.Add(5*time.Minute)){return fail(400,"Invalid intent time.")}}
 keys:=[]string{};times:=map[string]time.Time{}
 for k,v:=range b.Preferences{
  if !settingValue(k,v){return fail(400,"Unsupported or invalid setting: "+k)}
  at:=fallback;if raw,ok:=b.FieldTimes[k];ok{at,err=time.Parse(time.RFC3339Nano,raw);if err!=nil||at.After(now.Add(5*time.Minute)){return fail(400,"Invalid field intent time.")}}
  if at.After(now){at=now}
  times[k]=at;keys=append(keys,k)
 }
 sort.Strings(keys)
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if b.ClientID!=""{
  var prior string;var receipt []byte
  err=tx.QueryRowContext(ctx,"SELECT digest,receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2",owner,b.ClientID).Scan(&prior,&receipt)
  if err==nil{
   if prior!=digest{return fail(409,"Settings operation identity already used.")}
   var p settingsSnapshot;if err=json.Unmarshal(receipt,&p);err!=nil{return err};p.Replayed=true;p.OwnerID=owner
   if err=tx.Commit();err!=nil{return err};respond(w,200,p);return nil
  };if !errors.Is(err,sql.ErrNoRows){return err}
 }
 old,err:=loadSettings(ctx,tx,owner);if err!=nil{return err}
 applied,superseded:=[]string{},[]string{}
 for _,k:=range keys{
  if stamp,ok:=old.FieldStamps[k];ok&&stamp.IntentAt.After(times[k]){superseded=append(superseded,k);continue}
  value:=b.Preferences[k]
  if k==nativeRoomThemeKey{
   value,err=keepReviewedNativeRoomThemes(ctx,tx,owner,old.Preferences[k],value)
   if err!=nil{return err}
  }
  old.Preferences[k]=value;applied=append(applied,k)
 }
 if len(applied)>0{
  rev,e:=nextSettingsRevision(ctx,tx,owner);if e!=nil{return e}
  writer:=b.ClientID;if writer==""{writer="legacy"}
  touched:=map[string]bool{}
  for _,k:=range applied{touched[k]=true;if err=stampSetting(ctx,tx,owner,k,writer,times[k],rev);err!=nil{return err}}
  p:=old.Preferences
  if touched["privateAccount"]||touched["presenceMode"]||touched["storyViewReceipts"]{
   private:=p["privateAccount"].(bool)
   if _,err=tx.ExecContext(ctx,`UPDATE accounts SET private_account=$2,presence=$3,
    last_active_at=CASE WHEN presence='invisible' OR $3='invisible' THEN NULL ELSE last_active_at END,story_receipts=$4,
    discovery_revision=discovery_revision+CASE
     WHEN (($2 OR private_account) AND (discovery<>'off' OR region IS NOT NULL))
       OR (worldwide_region IS NOT NULL AND ($2 OR private_account OR discovery<>'global')) THEN 1 ELSE 0 END,
    discovery=CASE WHEN $2 OR private_account THEN 'off' ELSE discovery END,
    region=CASE WHEN $2 OR private_account THEN NULL ELSE region END,
    worldwide_region=CASE WHEN $2 OR private_account OR discovery<>'global' THEN NULL ELSE worldwide_region END,
    revision=revision+1 WHERE id=$1`,owner,private,p["presenceMode"],p["storyViewReceipts"]);err!=nil{return err}
   if touched["privateAccount"]{
    if err=retireDiscoveryBoost(ctx,tx,owner,false);err!=nil{return err}
   }
   if touched["storyViewReceipts"]{if _,err=tx.ExecContext(ctx,"INSERT INTO circle_revisions(owner_id,revision) VALUES($1,1) ON CONFLICT(owner_id) DO UPDATE SET revision=circle_revisions.revision+1",owner);err!=nil{return err}}
  }
  if touched["lastSeenVisible"]&&!p["lastSeenVisible"].(bool){
   if _,err=tx.ExecContext(ctx,"UPDATE accounts SET last_active_at=NULL WHERE id=$1 AND last_active_at IS NOT NULL",owner);err!=nil{return err}
  }
  if touched["readReceipts"]||touched["typingVisible"]||touched["reducedMotion"]{
   if _,err=tx.ExecContext(ctx,"INSERT INTO chat_preferences(account_id,read_receipts,typing_visible,reduced_motion,revision) VALUES($1,$2,$3,$4,1) ON CONFLICT(account_id) DO UPDATE SET read_receipts=excluded.read_receipts,typing_visible=excluded.typing_visible,reduced_motion=excluded.reduced_motion,revision=chat_preferences.revision+1",owner,p["readReceipts"],p["typingVisible"],p["reducedMotion"]);err!=nil{return err}
   if !p["typingVisible"].(bool){if _,err=tx.ExecContext(ctx,"DELETE FROM room_typing WHERE account_id=$1",owner);err!=nil{return err}}
  }
  extras:=map[string]any{}
  for k,v:=range p{if !oneOf(k,"privateAccount","presenceMode","storyViewReceipts","readReceipts","typingVisible","reducedMotion"){extras[k]=v}}
  data,e:=json.Marshal(extras);if e!=nil{return e};if len(data)>4096{return fail(413,"Preferences payload too large.")}
  if _,err=tx.ExecContext(ctx,"UPDATE native_settings SET extras=$2::jsonb WHERE account_id=$1",owner,string(data));err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
 }
 next,err:=loadSettings(ctx,tx,owner);if err!=nil{return err};next.Applied=applied;next.Superseded=superseded
 if b.ClientID!=""{
  data,e:=json.Marshal(next);if e!=nil{return e}
  if _,err=tx.ExecContext(ctx,"INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)",owner,b.ClientID,digest,string(data));err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,next);return nil
}
