package main

import (
 "bytes"
 "context"
 "crypto/hmac"
 "crypto/rand"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "encoding/json"
 "errors"
 "fmt"
 "net/http"
 "strconv"
 "regexp"
 "strings"
 "time"
 "unicode/utf8"

 "golang.org/x/crypto/scrypt"
)

var emailRE=regexp.MustCompile("^[a-z0-9.!#$%&'*+/=?^_\\x60{|}~-]{1,64}@[a-z0-9]([a-z0-9-]*[a-z0-9])?(\\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$")
var usernameRE=regexp.MustCompile("^[a-z0-9_]{3,32}$")
var tokenRE=regexp.MustCompile("^[0-9a-f]{64}$")
var challengeRE=regexp.MustCompile("^[0-9a-f]{48}$")
var codeRE=regexp.MustCompile("^[0-9]{6}$")
var colorRE=regexp.MustCompile("^#[0-9a-fA-F]{6}$")
func randomHex(n int)(string,error){b:=make([]byte,n);_,e:=rand.Read(b);return hex.EncodeToString(b),e}
func hashToken(t string)string{h:=sha256.Sum256([]byte(t));return hex.EncodeToString(h[:])}
func bearer(r *http.Request)string{p:=strings.Fields(r.Header.Get("Authorization"));if len(p)==2&&strings.EqualFold(p[0],"Bearer")&&tokenRE.MatchString(p[1]){return p[1]};return ""}
func emailValue(s string)string{s=strings.ToLower(strings.TrimSpace(s));if len(s)>254||!emailRE.MatchString(s){return ""};return s}
func validPassword(s string)bool{return utf8.ValidString(s)&&utf8.RuneCountInString(s)>=15&&len(s)<=256}
func (s *server) derive(ctx context.Context,password string,salt []byte)([]byte,error){
 select{case s.kdf<-struct{}{}:defer func(){<-s.kdf}();case <-ctx.Done():return nil,ctx.Err()}
 return scrypt.Key([]byte(password),salt,32768,8,3,32)
}
func (s *server) passwordHash(ctx context.Context,p string)(string,error){
 salt:=make([]byte,16);if _,err:=rand.Read(salt);err!=nil{return "",err}
 key,err:=s.derive(ctx,p,salt);if err!=nil{return "",err}
 return "scrypt-v1$"+hex.EncodeToString(salt)+"$"+hex.EncodeToString(key),nil
}
func (s *server) verify(ctx context.Context,p,stored string)(bool,error){
 parts:=strings.Split(stored,"$");salt:=make([]byte,16);expected:=make([]byte,32);valid:=false
 if len(parts)==3&&parts[0]=="scrypt-v1"{a,e:=hex.DecodeString(parts[1]);b,f:=hex.DecodeString(parts[2]);if e==nil&&f==nil&&len(a)==16&&len(b)==32{salt,expected,valid=a,b,true}}
 key,err:=s.derive(ctx,p,salt);return valid&&hmac.Equal(key,expected),err
}
func (s *server) digest(parts ...string)string{raw,_:=json.Marshal(parts);m:=hmac.New(sha256.New,s.secret);m.Write(raw);return hex.EncodeToString(m.Sum(nil))}
func (s *server) throttleRemaining(ctx context.Context,kind,key string,max int,window time.Duration)(int64,error){
 seconds:=int64(window/time.Second)
 bucket:=time.Now().Unix()/seconds
 scope:=s.digest("rate-v2",kind,key)
 var n int
 err:=s.db.QueryRowContext(ctx,"INSERT INTO auth_throttle(scope,bucket,count) VALUES($1,$2,1) ON CONFLICT(scope,bucket) DO UPDATE SET count=auth_throttle.count+1 RETURNING count",scope,bucket).Scan(&n)
 if err!=nil{return 0,err}
 if n<=max{return 0,nil}
 wait:=(bucket+1)*seconds-time.Now().Unix();if wait<1{wait=1}
 return wait,nil
}
func (s *server) throttle(ctx context.Context,kind,key string,max int,window time.Duration)error{
 wait,err:=s.throttleRemaining(ctx,kind,key,max,window);if err!=nil{return err}
 if wait>0{return fail(429,"Too many attempts. Try later.")};return nil
}
func (s *server) recoveryThrottle(w http.ResponseWriter,ctx context.Context,kind,key string,max int,window time.Duration)error{
 wait,err:=s.throttleRemaining(ctx,kind,key,max,window);if err!=nil{return err}
 if wait==0{return nil}
 w.Header().Set("Retry-After",strconv.FormatInt(wait,10))
 w.Header().Set("Cache-Control","private, no-store")
 return fail(429,"Too many attempts. Try later.")
}
func (s *server) admission(ctx context.Context,kind,email string)error{
 if err:=s.throttle(ctx,kind+"-global","all",60,time.Minute);err!=nil{return err}
 return s.throttle(ctx,kind+"-email",email,5,time.Hour)
}
type signup struct{Name string `json:"name"`;Username string `json:"username"`;Email string `json:"email"`;Password string `json:"password"`;BirthDate string `json:"birthDate"`;TreeStyle string `json:"treeStyle"`;Color string `json:"color"`}
type signupPayload struct{Name,Username,BirthDate,TreeStyle,Color,PasswordHash string}
type credentials struct{Email string `json:"email"`;Password string `json:"password"`}
type confirmation struct{ChallengeID string `json:"challengeId"`;Code string `json:"code"`;Password string `json:"password,omitempty"`}
type user struct{ID string `json:"id"`;Name string `json:"name"`;Username string `json:"username"`;Color string `json:"color"`;About string `json:"about"`;TreeStyle string `json:"treeStyle"`;Avatar *string `json:"avatar"`;Bio string `json:"bio"`}
const userColumns="id,name,username,color,about,tree_style,avatar_path"
type scanner interface{Scan(...any)error}
// Match userColumns; larger account projections must append to this scan shape.
func userScanDest(u *user)[]any{return []any{&u.ID,&u.Name,&u.Username,&u.Color,&u.About,&u.TreeStyle,&u.Avatar}}
func scanUser(row scanner)(user,error){var u user;err:=row.Scan(userScanDest(&u)...);u.Bio=u.About;return u,err}
func (s *server) postOTP(ctx context.Context,purpose,email,code string,expires int)bool{
 body,_:=json.Marshal(map[string]any{"to":email,"purpose":purpose,"code":code,"expiresInSeconds":expires})
 req,err:=http.NewRequestWithContext(ctx,"POST",s.mailURL,bytes.NewReader(body))
 if err!=nil{return false}
 req.Header.Set("Content-Type","application/json");req.Header.Set("Authorization","Bearer "+s.mailKey)
 response,err:=s.mail.Do(req)
 if response!=nil{defer response.Body.Close()}
 return err==nil&&response!=nil&&response.StatusCode>=200&&response.StatusCode<300
}
func (s *server) signupStart(w http.ResponseWriter,r *http.Request)error{
 var b signup;if err:=decode(w,r,&b);err!=nil{return err}
 b.Email=emailValue(b.Email);b.Name=strings.TrimSpace(b.Name);b.Username=strings.ToLower(strings.TrimSpace(b.Username))
 dob,e:=time.Parse("2006-01-02",b.BirthDate);today:=time.Now().UTC()
 years:=today.Year()-dob.Year();if today.Month()<dob.Month()||(today.Month()==dob.Month()&&today.Day()<dob.Day()){years--}
 if b.Email==""||utf8.RuneCountInString(b.Name)<1||utf8.RuneCountInString(b.Name)>60||!usernameRE.MatchString(b.Username)||!validPassword(b.Password)||e!=nil||years<18||years>120||(b.TreeStyle!="oak"&&b.TreeStyle!="willow"&&b.TreeStyle!="pine"){return fail(400,"Check signup details and adult age requirement.")}
 if color:=profileColor(b.Color);color!=""{b.Color=color}else{b.Color="#b98764"}
 if err:=s.admission(r.Context(),"signup",b.Email);err!=nil{return err}
 // Match KDF and enqueue work for every valid address. Only the delivery
 // worker decides whether an email can be used for registration.
 hash,err:=s.passwordHash(r.Context(),b.Password);if err!=nil{return err}
 return s.enqueueSignupChallenge(w,r,b.Email,signupPayload{b.Name,b.Username,b.BirthDate,b.TreeStyle,b.Color,hash})
}
// Invalid codes commit their attempt increment; successful consumption and
// account mutation are in one transaction.
func (s *server) consume(ctx context.Context,tx *sql.Tx,purpose string,b confirmation)(string,[]byte,error){
 if !challengeRE.MatchString(b.ChallengeID)||!codeRE.MatchString(b.Code){return "",nil,fail(400,"Enter the six-digit code.")}
 var email,digest string;var payload []byte;var attempts int;var expires time.Time
 err:=tx.QueryRowContext(ctx,"SELECT email,digest,payload,attempts,expires_at FROM auth_challenges WHERE id=$1 AND purpose=$2 FOR UPDATE",b.ChallengeID,purpose).Scan(&email,&digest,&payload,&attempts,&expires)
 if errors.Is(err,sql.ErrNoRows){return "",nil,fail(400,"Invalid or expired code.")};if err!=nil{return "",nil,err}
 if attempts>=5||!expires.After(time.Now()){return "",nil,fail(400,"Invalid or expired code.")}
 if !hmac.Equal([]byte(digest),[]byte(s.digest("anuxeve-otp-v1",b.ChallengeID,purpose,email,b.Code))){
  if _,err=tx.ExecContext(ctx,"UPDATE auth_challenges SET attempts=attempts+1 WHERE id=$1",b.ChallengeID);err!=nil{return "",nil,err}
  if err=tx.Commit();err!=nil{return "",nil,err};return "",nil,fail(400,"Invalid or expired code.")
 }
 if _,err=tx.ExecContext(ctx,"DELETE FROM auth_challenges WHERE id=$1",b.ChallengeID);err!=nil{return "",nil,err}
 return email,payload,nil
}
// A client-declared operating-system family is optional display metadata.
// Never infer it from an IP, user agent, or a device identifier.
func nativeReportedPlatform(r *http.Request) string {
 claims := r.Header.Values("X-Anuxeve-Sign-In-Platform")
 if len(claims) == 1 && oneOf(claims[0], "android", "ios") { return claims[0] }
 return ""
}
func mint(ctx context.Context,tx *sql.Tx,id,platform string)(string,error){
 token,err:=randomHex(32);if err!=nil{return "",err}
 digest:=hashToken(token)
 if platform!=""{
  var installed bool
  if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM pg_attribute
   WHERE attrelid=to_regclass('sessions') AND attname='reported_platform' AND NOT attisdropped)`).Scan(&installed);err!=nil{return "",err}
  if installed{
   _,err=tx.ExecContext(ctx,`INSERT INTO sessions(token_hash,account_id,expires_at,reported_platform)
    VALUES($1,$2,now()+interval '30 days',$3)`,digest,id,platform)
   return token,err
  }
 }
 _,err=tx.ExecContext(ctx,"INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '30 days')",digest,id)
 return token,err
}
func (s *server) signupVerify(w http.ResponseWriter,r *http.Request)error{
 var b confirmation;if err:=decode(w,r,&b);err!=nil{return err};ctx:=r.Context()
 if err:=s.throttle(ctx,"signup-verify","all",120,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if !challengeRE.MatchString(b.ChallengeID)||!codeRE.MatchString(b.Code){return fail(400,"Enter the six-digit code.")}
 var hintedEmail,digest string
 err=tx.QueryRowContext(ctx,"SELECT email,digest FROM auth_challenges WHERE id=$1 AND purpose='signup'",b.ChallengeID).Scan(&hintedEmail,&digest)
 if errors.Is(err,sql.ErrNoRows){return fail(400,"Invalid or expired code.")};if err!=nil{return err}
 if !hmac.Equal([]byte(digest),[]byte(s.digest("anuxeve-otp-v1",b.ChallengeID,"signup",hintedEmail,b.Code))){
  if _,err=tx.ExecContext(ctx,"UPDATE auth_challenges SET attempts=attempts+1 WHERE id=$1 AND purpose='signup' AND attempts<5 AND expires_at>now()",b.ChallengeID);err!=nil{return err}
  if err=tx.Commit();err!=nil{return err}
  return fail(400,"Invalid or expired code.")
 }
 if err=s.lockSignupMailbox(ctx,tx,hintedEmail);err!=nil{return err}
 email,payload,err:=s.consume(ctx,tx,"signup",b);if err!=nil{return err}
 if email!=hintedEmail{return fail(400,"Invalid or expired code.")}
 p,err:=s.confirmedSignupPayload(b.ChallengeID,email,payload);if err!=nil{return err}
 id,err:=randomHex(16);if err!=nil{return err}
 u,err:=scanUser(tx.QueryRowContext(ctx,"INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style,color) VALUES($1,$2,$3,$4,$5,$6,$7,$8) ON CONFLICT DO NOTHING RETURNING "+userColumns,id,p.Name,p.Username,email,p.PasswordHash,p.BirthDate,p.TreeStyle,p.Color))
 if errors.Is(err,sql.ErrNoRows){return fail(409,"Account details unavailable. Restart signup.")};if err!=nil{return err}
 token,err:=mint(ctx,tx,id,nativeReportedPlatform(r));if err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"DELETE FROM auth_challenges WHERE email=$1 AND purpose='signup'",email);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,201,map[string]any{"user":u,"token":token});return nil
}
func (s *server) login(w http.ResponseWriter,r *http.Request)error{
 var b credentials;if err:=decode(w,r,&b);err!=nil{return err};ctx:=r.Context();email:=emailValue(b.Email)
 if email==""||!validPassword(b.Password){return fail(400,"Enter email and password.")}
 if err:=s.admission(ctx,"login",email);err!=nil{return err}
 var id,hash string;err:=s.db.QueryRowContext(ctx,"SELECT id,password_hash FROM accounts WHERE email=$1",email).Scan(&id,&hash)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
 ok,err:=s.verify(ctx,b.Password,hash);if err!=nil{return err};if !ok||id==""{return fail(401,"Email or password incorrect.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 var current string;if err=tx.QueryRowContext(ctx,"SELECT password_hash FROM accounts WHERE id=$1 FOR UPDATE",id).Scan(&current);err!=nil{return err}
 if current!=hash{return fail(401,"Email or password incorrect.")}
 // Like credential revocation, this adjudicates under the account lock.
 if processing,e:=nativeAccountProcessing(ctx,tx,id);e!=nil{return e}else if processing{return fail(401,"Email or password incorrect.")}
 u,err:=scanUser(tx.QueryRowContext(ctx,"SELECT "+userColumns+" FROM accounts WHERE id=$1",id));if err!=nil{return err}
 token,err:=mint(ctx,tx,id,nativeReportedPlatform(r));if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,200,map[string]any{"user":u,"token":token});return nil
}
func (s *server) resetStart(w http.ResponseWriter,r *http.Request)error{
 var b struct{Email string `json:"email"`};if err:=decode(w,r,&b);err!=nil{return err};email:=emailValue(b.Email)
 if email==""{return fail(400,"Enter a valid email.")}
 if err:=s.recoveryThrottle(w,r.Context(),"reset-global","all",60,time.Minute);err!=nil{return err}
 if err:=s.recoveryThrottle(w,r.Context(),"reset-email",email,5,time.Hour);err!=nil{return err}
 return s.enqueueResetChallenge(w,r,email)
}
func (s *server) resetVerify(w http.ResponseWriter,r *http.Request)error{
 var b confirmation;if err:=decode(w,r,&b);err!=nil{return err};ctx:=r.Context()
 if !validPassword(b.Password){return fail(400,"Use 15 or more characters, at most 256 bytes.")}
 if err:=s.recoveryThrottle(w,ctx,"reset-verify","all",60,time.Minute);err!=nil{return err}
 hash,err:=s.passwordHash(ctx,b.Password);if err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 // Resolve the account without taking the challenge lock. Like sign-in and
 // session revocation, acquire the account first when it exists. Two valid
 // codes for the same account cannot hold sibling challenge rows while
 // waiting for each other’s account transaction to delete those rows.
 if !challengeRE.MatchString(b.ChallengeID)||!codeRE.MatchString(b.Code){return fail(400,"Enter the six-digit code.")}
 var hintedEmail,digest string
 var hintedPayload []byte
 err=tx.QueryRowContext(ctx,"SELECT email,digest,payload FROM auth_challenges WHERE id=$1 AND purpose='reset'",b.ChallengeID).
  Scan(&hintedEmail,&digest,&hintedPayload)
 if errors.Is(err,sql.ErrNoRows){return fail(400,"Invalid or expired code.")};if err!=nil{return err}
 // Incorrect codes must not reach a different database path for a queued,
 // delivered or decoy challenge. Only proof of mailbox access can proceed
 // to the account lock and the final, atomic consumption below.
 if !hmac.Equal([]byte(digest),[]byte(s.digest("anuxeve-otp-v1",b.ChallengeID,"reset",hintedEmail,b.Code))){
  if _,err=tx.ExecContext(ctx,"UPDATE auth_challenges SET attempts=attempts+1 WHERE id=$1 AND purpose='reset' AND attempts<5 AND expires_at>now()",b.ChallengeID);err!=nil{return err}
  if err=tx.Commit();err!=nil{return err}
  return fail(400,"Invalid or expired code.")
 }
 binding,err:=resetDeliveryBinding(hintedPayload)
 if err!=nil || (binding.State!=""&&(binding.State!=resetDeliveryClaimed||binding.Owner=="")){
  return fail(400,"Invalid or expired code.")
 }
 var id string
 err=tx.QueryRowContext(ctx,"SELECT id FROM accounts WHERE email=$1 AND ($2='' OR id=$2) FOR UPDATE",hintedEmail,binding.Owner).Scan(&id)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
 if id!=""{
  if processing,e:=nativeAccountProcessing(ctx,tx,id);e!=nil{return e}else if processing{return fail(400,"Invalid or expired code.")}
 }
 email,payload,err:=s.consume(ctx,tx,"reset",b);if err!=nil{return err}
 confirmed,err:=resetDeliveryBinding(payload)
 if err!=nil||confirmed!=binding||id==""||email!=hintedEmail||(binding.Owner!=""&&binding.Owner!=id){
  return fail(400,"Invalid or expired code.")
 }
 updated,err:=tx.ExecContext(ctx,"UPDATE accounts SET password_hash=$1 WHERE id=$2 AND email=$3",hash,id,email)
 if err!=nil{return err}
 if n,e:=updated.RowsAffected();e!=nil{return e}else if n!=1{return fail(400,"Invalid or expired code.")}
 if _,err=tx.ExecContext(ctx,`WITH revoked AS (
   UPDATE sessions SET revoked_at=clock_timestamp() WHERE account_id=$1 AND revoked_at IS NULL RETURNING account_id
  ) INSERT INTO account_events(account_id) SELECT DISTINCT account_id FROM revoked`,id);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"DELETE FROM auth_challenges WHERE email=$1",email);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,200,map[string]bool{"ok":true});return nil
}
func (s *server) actor(r *http.Request)(string,error){
 token:=bearer(r);if token==""{return "",fail(401,"Sign in.")}
 var id string;err:=s.db.QueryRowContext(r.Context(),"SELECT account_id FROM sessions WHERE token_hash=$1 AND revoked_at IS NULL AND expires_at>now()",hashToken(token)).Scan(&id)
 if errors.Is(err,sql.ErrNoRows){return "",fail(401,"Sign in again.")};return id,err
}
func (s *server) session(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 token:=bearer(r);if token==""{return fail(401,"Sign in.")}
 // Match the active session and its account in the same database statement.
 u,err:=scanUser(s.db.QueryRowContext(r.Context(),"SELECT "+userColumns+` FROM accounts a
  JOIN sessions s ON s.account_id=a.id
  WHERE s.token_hash=$1 AND s.revoked_at IS NULL AND s.expires_at>now()`,hashToken(token)))
 if errors.Is(err,sql.ErrNoRows){
  respond(w,http.StatusUnauthorized,map[string]any{"error":"Sign in again.","code":"credential_unavailable","sessionProofVersion":1})
  return nil
 };if err!=nil{return err}
 respond(w,200,map[string]any{"user":u,"sessionProofVersion":1,"ownerId":u.ID});return nil
}
func (s *server) logout(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 token:=bearer(r);if token==""{return fail(401,"Sign in.")}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err}
 defer tx.Rollback()
 // Even a retried response captures only the credential on this request.
 // Never need another account credential to finish an explicit sign-out.
 hash:=hashToken(token)
 var owner string;var revoked *time.Time
 err=tx.QueryRowContext(ctx,"SELECT account_id,revoked_at FROM sessions WHERE token_hash=$1 FOR UPDATE",hash).Scan(&owner,&revoked)
 if errors.Is(err,sql.ErrNoRows){
  if err=tx.Commit();err!=nil{return err}
  respond(w,http.StatusOK,map[string]any{"ok":true,"logoutVersion":1,"state":"unavailable"})
  return nil
 }
 if err!=nil{return err}
 if revoked==nil{
  if _,err=tx.ExecContext(ctx,"UPDATE sessions SET revoked_at=clock_timestamp() WHERE token_hash=$1 AND account_id=$2",hash,owner);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,http.StatusOK,map[string]any{"ok":true,"logoutVersion":1,"ownerId":owner,"state":"revoked"})
 return nil
}
func (s *server) security(w http.ResponseWriter,r *http.Request)error{return s.securityAction(w,r,false,"")}
func (s *server) revokeOthers(w http.ResponseWriter,r *http.Request)error{
 var b struct{Action string `json:"action"`;Review string `json:"review,omitempty"`}
 if err:=decode(w,r,&b);err!=nil{return err}
 if b.Action!="revoke-others"||!tokenRE.MatchString(b.Review){return fail(400,"Refresh the session review first.")}
 return s.securityAction(w,r,true,b.Review)
}

// Return a one-way, account- and credential-specific receipt for the
// exact remembered set. Session digests and provider metadata never leave
// the server. Upgraded clients use it as a compare-and-revoke precondition.
func(s *server) securityReview(ctx context.Context,tx *sql.Tx,id,current string)(int64,string,string,error){
 window:=time.Now().Unix()/120
 mac:=hmac.New(sha256.New,s.secret)
 previous:=hmac.New(sha256.New,s.secret)
 for _,entry:=range []struct{target interface{Write([]byte)(int,error)};window int64}{{mac,window},{previous,window-1}}{
  fmt.Fprintf(entry.target,"anuxeve/security-review/v1|%d|%d:%s|%s|",entry.window,len(id),id,current)
 }
 rows,err:=tx.QueryContext(ctx,`SELECT token_hash FROM sessions WHERE account_id=$1 AND token_hash<>$2
  AND revoked_at IS NULL AND expires_at>now() ORDER BY token_hash`,id,current)
 if err!=nil{return 0,"","",err};defer rows.Close()
 var count int64
 for rows.Next(){
  var key string;if err=rows.Scan(&key);err!=nil{return 0,"","",err}
  fmt.Fprintf(mac,"%d:%s|",len(key),key);fmt.Fprintf(previous,"%d:%s|",len(key),key)
  count++
 }
 if err=rows.Err();err!=nil{return 0,"","",err}
 return count,hex.EncodeToString(mac.Sum(nil)),hex.EncodeToString(previous.Sum(nil)),nil
}

func (s *server) securityAction(w http.ResponseWriter,r *http.Request,revoke bool,approved string)error{
 id,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 // Serialize with login, reset and other revoke requests. A later session
 // cannot be swept into an earlier user's reviewed batch.
 if err=lockAccounts(ctx,tx,id);err!=nil{return err}
 if err=validSession(ctx,tx,r,id);err!=nil{return err}
 hash:=hashToken(bearer(r))
 other,review,previous,err:=s.securityReview(ctx,tx,id,hash);if err!=nil{return err}
 var revoked int64
 if revoke{
  if !hmac.Equal([]byte(approved),[]byte(review))&&!hmac.Equal([]byte(approved),[]byte(previous)){
   return fail(409,"Other sessions changed. Refresh and review before revoking.")
  }
  res,e:=tx.ExecContext(ctx,"UPDATE sessions SET revoked_at=now() WHERE account_id=$1 AND token_hash<>$2 AND revoked_at IS NULL AND expires_at>now()",id,hash)
  if e!=nil{return e};revoked,e=res.RowsAffected();if e!=nil{return e}
  // A simultaneous sign-out can remove a credential after the review
  // query. Roll back the batch rather than acknowledge a different set.
  if revoked!=other{return fail(409,"Other sessions changed. Refresh and review before revoking.")}
  if revoked>0{if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",id);err!=nil{return err}}
  other,review,_,err=s.securityReview(ctx,tx,id,hash);if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 out:=map[string]any{"ownerId":id,"currentSession":true,"otherSessions":other,"revoked":revoked,"review":review,"reviewVersion":1}
 if revoke{out["revokedFromReview"]=approved}
 respond(w,200,out)
 return nil
}
