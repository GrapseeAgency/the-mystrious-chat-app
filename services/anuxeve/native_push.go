package main

import (
 "crypto/aes"
 "crypto/cipher"
 "crypto/hmac"
 "crypto/rand"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "errors"
 "net/http"
 "strings"
)

type nativePushRegistration struct {
 UserID string `json:"userId"`
 Platform string `json:"platform"`
 Token string `json:"token"`
 ReadStateHints int `json:"readStateHints,omitempty"`
 APNSEnvironment string `json:"apnsEnvironment,omitempty"`
 QuietHours *nativeDeviceQuietHours `json:"quietHours,omitempty"`
 MessageSound *nativeDeviceMessageSound `json:"messageSound,omitempty"`
}

type nativeDeviceMessageSound struct {
 Enabled *bool `json:"enabled"`
 Pack string `json:"pack"`
}

func nativeAPNSMessageSound(pack string) string {
 switch pack {
 case "woodland": return "pulse_message_woodland.wav"
 case "raindrop": return "pulse_message_raindrop.wav"
 default: return "default"
 }
}

func (s *server) nativePushKey(purpose string) []byte {
 mac := hmac.New(sha256.New,s.secret)
 mac.Write([]byte("anuxeve/native-push/v1/"+purpose))
 return mac.Sum(nil)
}

func (s *server) nativePushTokenID(token string) string {
 mac := hmac.New(sha256.New,s.nativePushKey("lookup"))
 mac.Write([]byte(token))
 return hex.EncodeToString(mac.Sum(nil))
}

func (s *server) nativePushTokenCipher() (cipher.AEAD,error) {
 block,err:=aes.NewCipher(s.nativePushKey("encryption"))
 if err!=nil{return nil,err}
 return cipher.NewGCM(block)
}

func (s *server) sealNativePushToken(token, identity string) ([]byte,error) {
 box,err:=s.nativePushTokenCipher()
 if err!=nil{return nil,err}
 nonce:=make([]byte,box.NonceSize())
 if _,err=rand.Read(nonce);err!=nil{return nil,err}
 // The stable token digest is authenticated as associated data.
 return box.Seal(nonce,nonce,[]byte(token),[]byte(identity)),nil
}

func normalizeNativePushToken(token string) string {
 token=strings.TrimSpace(token)
 if len(token)<16||len(token)>4096{return ""}
 for _,c:=range token {
  if c<33||c>126{return ""}
 }
 return token
}

// The signed-in session owns this registration. Neither a user identifier nor
// knowledge of a token is sufficient to remove another session's binding.
func (s *server) nativePushRegistration(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b nativePushRegistration
 if r.Method==http.MethodDelete {
  var input struct{Token string `json:"token"`}
  if err:=decode(w,r,&input);err!=nil{return err}
  b.Token=input.Token
 }else{
  if err:=decode(w,r,&b);err!=nil{return err}
  if b.UserID!=owner{return fail(403,"Account mismatch.")}
  if !oneOf(b.Platform,"android","ios"){return fail(400,"Choose a native push platform.")}
  if b.APNSEnvironment!=""&&(b.Platform!="ios"||!oneOf(b.APNSEnvironment,"sandbox","production")){
   return fail(400,"Invalid APNs environment.")
  }
  if b.ReadStateHints!=0&&b.ReadStateHints!=1{return fail(400,"Unsupported read-state hints version.")}
  if values:=r.URL.Query()["registrationNonce"];len(values)>1||(len(values)==1&&!connectionOperationID.MatchString(values[0])) {
   return fail(400,"Invalid device registration nonce.")
  }
  if b.MessageSound!=nil&&(b.Platform!="ios"||b.MessageSound.Enabled==nil||
     !oneOf(b.MessageSound.Pack,"system","woodland","raindrop")){
   return fail(400,"Invalid device message sound policy.")
  }
 }
 var start,end,zone any
 if b.QuietHours!=nil{
  if !b.QuietHours.valid(){return fail(400,"Invalid device quiet hours.")}
  start,end,zone=b.QuietHours.StartMinute,b.QuietHours.EndMinute,b.QuietHours.TimeZone
 }
 token:=normalizeNativePushToken(b.Token)
 if token==""{return fail(400,"Invalid device token.")}
 if b.Platform=="ios" {
  if _,err:=hex.DecodeString(token);err!=nil{return fail(400,"Invalid APNs device token.")}
  token=strings.ToLower(token)
 }
 identity:=s.nativePushTokenID(token)
 ctx:=r.Context()
 sessionHash:=hashToken(bearer(r))
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()

 // Serialize with logout, session revocation and other writes for this
 // session, preventing a registration from landing after revocation.
 var locked string
 err=tx.QueryRowContext(ctx,`SELECT token_hash FROM sessions WHERE token_hash=$1 AND account_id=$2
   AND revoked_at IS NULL AND expires_at>clock_timestamp() FOR UPDATE`,sessionHash,owner).Scan(&locked)
 if errors.Is(err,sql.ErrNoRows){return fail(401,"Sign in again.")}
 if err!=nil{return err}
 if r.Method==http.MethodDelete {
  // APNs is hex and case-insensitive; FCM tokens are case-sensitive.
  apnsIdentity:=s.nativePushTokenID(strings.ToLower(token))
  if _,err=tx.ExecContext(ctx,`DELETE FROM native_push_devices WHERE session_hash=$2 AND account_id=$3
   AND (token_id=$1 OR (platform='ios' AND token_id=$4))`,identity,sessionHash,owner,apnsIdentity);err!=nil{return err}
  if err=tx.Commit();err!=nil{return err}
  respond(w,200,map[string]bool{"ok":true})
  return nil
 }

 secret,err:=s.sealNativePushToken(token,identity)
 if err!=nil{return err}
 id,err:=randomHex(16)
 if err!=nil{return err}
 var revision int64
 // Queued alerts bind to the recipient and provider destination, not a
 // snapshot of alert preferences. A policy refresh on that same binding
 // must not discard queued alerts. A different binding still fences them.
 err=tx.QueryRowContext(ctx,`INSERT INTO native_push_devices
   (id,token_id,token_ciphertext,account_id,session_hash,platform,apns_environment,read_state_hints,quiet_start,quiet_end,quiet_timezone)
   VALUES($1,$2,$3,$4,$5,$6,NULLIF($7,''),$8,$9,$10,$11)
   ON CONFLICT(token_id) DO UPDATE SET token_ciphertext=excluded.token_ciphertext,
     account_id=excluded.account_id,session_hash=excluded.session_hash,platform=excluded.platform,
     apns_environment=excluded.apns_environment,read_state_hints=excluded.read_state_hints,
     quiet_start=excluded.quiet_start,quiet_end=excluded.quiet_end,quiet_timezone=excluded.quiet_timezone,
     revision=native_push_devices.revision+CASE
       WHEN (native_push_devices.account_id,native_push_devices.session_hash,native_push_devices.platform,native_push_devices.apns_environment)
        IS DISTINCT FROM (excluded.account_id,excluded.session_hash,excluded.platform,excluded.apns_environment)
       THEN 1 ELSE 0 END,
     updated_at=greatest(clock_timestamp(),native_push_devices.updated_at+interval '1 microsecond')
   RETURNING id,revision`,id,identity,secret,owner,sessionHash,b.Platform,b.APNSEnvironment,b.ReadStateHints,start,end,zone).Scan(&id,&revision)
 if err!=nil{return err}
 var count int
 if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_push_devices WHERE session_hash=$1",sessionHash).Scan(&count);err!=nil{return err}
 if count>8{return fail(429,"Too many registered push devices for this session.")}
 // A rolling server deployment may not have the optional source migration
 // yet. Keep registration functional and report support only when recorded.
 var supportsMessageSound bool
 if b.Platform=="ios"{
  if err=tx.QueryRowContext(ctx,`SELECT count(*)=2 FROM pg_attribute
   WHERE attrelid=to_regclass('native_push_devices') AND NOT attisdropped
   AND attname IN ('message_sound_enabled','message_sound_pack')`).Scan(&supportsMessageSound);err!=nil{return err}
  if supportsMessageSound{
   enabled,pack:=true,"system"
   if b.MessageSound!=nil{enabled,pack=*b.MessageSound.Enabled,b.MessageSound.Pack}
   if _,err=tx.ExecContext(ctx,`UPDATE native_push_devices SET message_sound_enabled=$3,message_sound_pack=$4
    WHERE id=$1 AND revision=$2`,id,revision,enabled,pack);err!=nil{return err}
  }
 }
 if err=tx.Commit();err!=nil{return err}
 payload:=map[string]any{"ok":true,"id":id,"revision":revision,"deviceMessageSound":supportsMessageSound&&b.MessageSound!=nil}
 if nonce:=r.URL.Query().Get("registrationNonce");nonce!=""{
  payload["registrationVersion"]=1
  payload["registrationNonce"]=nonce
  payload["ownerId"]=owner
  payload["platform"]=b.Platform
  payload["apnsEnvironment"]=b.APNSEnvironment
  payload["quietHours"]=b.QuietHours
  payload["readStateHints"]=b.ReadStateHints
  if supportsMessageSound&&b.MessageSound!=nil{payload["appliedMessageSound"]=b.MessageSound}
 }
 respond(w,200,payload)
 return nil
}
