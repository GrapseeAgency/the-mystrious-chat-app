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
 "math/big"
 "net/http"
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
func (s *server) throttle(ctx context.Context,kind,key string,max int,window time.Duration)error{
 bucket:=time.Now().Unix()/int64(window/time.Second)
 scope:=s.digest("rate-v2",kind,key)
 var n int
 err:=s.db.QueryRowContext(ctx,"INSERT INTO auth_throttle(scope,bucket,count) VALUES($1,$2,1) ON CONFLICT(scope,bucket) DO UPDATE SET count=auth_throttle.count+1 RETURNING count",scope,bucket).Scan(&n)
 if err!=nil{return err};if n>max{return fail(429,"Too many attempts. Try later.")};return nil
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
func scanUser(row scanner)(user,error){var u user;err:=row.Scan(&u.ID,&u.Name,&u.Username,&u.Color,&u.About,&u.TreeStyle,&u.Avatar);u.Bio=u.About;return u,err}
func (s *server) issue(w http.ResponseWriter,r *http.Request,purpose,email string,payload *signupPayload,deliver bool)error{
 ctx:=r.Context();id,err:=randomHex(24);if err!=nil{return err}
 n,err:=rand.Int(rand.Reader,big.NewInt(1000000));if err!=nil{return err};code:=fmt.Sprintf("%06d",n.Int64())
 var data any
 if payload!=nil{b,e:=json.Marshal(payload);if e!=nil{return e};data=string(b)}
 if _,err=s.db.ExecContext(ctx,"INSERT INTO auth_challenges(id,purpose,email,digest,payload,expires_at) VALUES($1,$2,$3,$4,$5,now()+interval '10 minutes')",id,purpose,email,s.digest("anuxeve-otp-v1",id,purpose,email,code),data);err!=nil{return err}
 if deliver{
  b,_:=json.Marshal(map[string]any{"to":email,"purpose":purpose,"code":code,"expiresInSeconds":600})
  req,e:=http.NewRequestWithContext(ctx,"POST",s.mailURL,bytes.NewReader(b));if e!=nil{return e}
  req.Header.Set("Content-Type","application/json");req.Header.Set("Authorization","Bearer "+s.mailKey)
  response,e:=s.mail.Do(req)
  if e!=nil||response.StatusCode<200||response.StatusCode>=300{
   if response!=nil{response.Body.Close()}
   cleanup,cancel:=context.WithTimeout(context.Background(),2*time.Second);defer cancel();_,_=s.db.ExecContext(cleanup,"DELETE FROM auth_challenges WHERE id=$1",id)
   return fail(503,"Could not send verification email.")
  }
  response.Body.Close()
 }
 respond(w,202,map[string]any{"challengeId":id,"expiresInSeconds":600});return nil
}
func (s *server) signupStart(w http.ResponseWriter,r *http.Request)error{
 var b signup;if err:=decode(w,r,&b);err!=nil{return err}
 b.Email=emailValue(b.Email);b.Name=strings.TrimSpace(b.Name);b.Username=strings.ToLower(strings.TrimSpace(b.Username))
 dob,e:=time.Parse("2006-01-02",b.BirthDate);today:=time.Now().UTC()
 years:=today.Year()-dob.Year();if today.Month()<dob.Month()||(today.Month()==dob.Month()&&today.Day()<dob.Day()){years--}
 if b.Email==""||utf8.RuneCountInString(b.Name)<1||utf8.RuneCountInString(b.Name)>60||!usernameRE.MatchString(b.Username)||!validPassword(b.Password)||e!=nil||years<18||years>120||(b.TreeStyle!="oak"&&b.TreeStyle!="willow"&&b.TreeStyle!="pine"){return fail(400,"Check signup details and adult age requirement.")}
 if !colorRE.MatchString(b.Color){b.Color="#b98764"}
 if err:=s.admission(r.Context(),"signup",b.Email);err!=nil{return err}
 var exists bool;if err:=s.db.QueryRowContext(r.Context(),"SELECT EXISTS(SELECT 1 FROM accounts WHERE email=$1)",b.Email).Scan(&exists);err!=nil{return err}
 if exists{return s.issue(w,r,"signup",b.Email,nil,false)}
 hash,err:=s.passwordHash(r.Context(),b.Password);if err!=nil{return err}
 return s.issue(w,r,"signup",b.Email,&signupPayload{b.Name,b.Username,b.BirthDate,b.TreeStyle,b.Color,hash},true)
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
func mint(ctx context.Context,tx *sql.Tx,id string)(string,error){
 token,err:=randomHex(32);if err!=nil{return "",err}
 _,err=tx.ExecContext(ctx,"INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '30 days')",hashToken(token),id)
 return token,err
}
func (s *server) signupVerify(w http.ResponseWriter,r *http.Request)error{
 var b confirmation;if err:=decode(w,r,&b);err!=nil{return err};ctx:=r.Context()
 if err:=s.throttle(ctx,"signup-verify","all",120,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 email,payload,err:=s.consume(ctx,tx,"signup",b);if err!=nil{return err};if len(payload)==0{return fail(400,"Invalid or expired code.")}
 var p signupPayload;if err=json.Unmarshal(payload,&p);err!=nil{return err}
 id,err:=randomHex(16);if err!=nil{return err}
 u,err:=scanUser(tx.QueryRowContext(ctx,"INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style,color) VALUES($1,$2,$3,$4,$5,$6,$7,$8) ON CONFLICT DO NOTHING RETURNING "+userColumns,id,p.Name,p.Username,email,p.PasswordHash,p.BirthDate,p.TreeStyle,p.Color))
 if errors.Is(err,sql.ErrNoRows){return fail(409,"Account details unavailable. Restart signup.")};if err!=nil{return err}
 token,err:=mint(ctx,tx,id);if err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"DELETE FROM auth_challenges WHERE email=$1 AND purpose='signup'",email);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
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
 u,err:=scanUser(tx.QueryRowContext(ctx,"SELECT "+userColumns+" FROM accounts WHERE id=$1",id));if err!=nil{return err}
 token,err:=mint(ctx,tx,id);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"user":u,"token":token});return nil
}
func (s *server) resetStart(w http.ResponseWriter,r *http.Request)error{
 var b struct{Email string `json:"email"`};if err:=decode(w,r,&b);err!=nil{return err};email:=emailValue(b.Email)
 if email==""{return fail(400,"Enter a valid email.")}
 if err:=s.admission(r.Context(),"reset",email);err!=nil{return err}
 var exists bool;if err:=s.db.QueryRowContext(r.Context(),"SELECT EXISTS(SELECT 1 FROM accounts WHERE email=$1)",email).Scan(&exists);err!=nil{return err}
 return s.issue(w,r,"reset",email,nil,exists)
}
func (s *server) resetVerify(w http.ResponseWriter,r *http.Request)error{
 var b confirmation;if err:=decode(w,r,&b);err!=nil{return err};ctx:=r.Context()
 if !validPassword(b.Password){return fail(400,"Use 15 or more characters, at most 256 bytes.")}
 if err:=s.throttle(ctx,"reset-verify","all",60,time.Minute);err!=nil{return err}
 hash,err:=s.passwordHash(ctx,b.Password);if err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 email,_,err:=s.consume(ctx,tx,"reset",b);if err!=nil{return err}
 var id string;err=tx.QueryRowContext(ctx,"UPDATE accounts SET password_hash=$1 WHERE email=$2 RETURNING id",hash,email).Scan(&id)
 if errors.Is(err,sql.ErrNoRows){return fail(400,"Invalid or expired code.")};if err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"UPDATE sessions SET revoked_at=now() WHERE account_id=$1 AND revoked_at IS NULL",id);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"DELETE FROM auth_challenges WHERE email=$1",email);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]bool{"ok":true});return nil
}
func (s *server) actor(r *http.Request)(string,error){
 token:=bearer(r);if token==""{return "",fail(401,"Sign in.")}
 var id string;err:=s.db.QueryRowContext(r.Context(),"SELECT account_id FROM sessions WHERE token_hash=$1 AND revoked_at IS NULL AND expires_at>now()",hashToken(token)).Scan(&id)
 if errors.Is(err,sql.ErrNoRows){return "",fail(401,"Sign in again.")};return id,err
}
func (s *server) session(w http.ResponseWriter,r *http.Request)error{
 id,err:=s.actor(r);if err!=nil{return err};u,err:=scanUser(s.db.QueryRowContext(r.Context(),"SELECT "+userColumns+" FROM accounts WHERE id=$1",id));if err!=nil{return err}
 respond(w,200,map[string]any{"user":u});return nil
}
func (s *server) logout(w http.ResponseWriter,r *http.Request)error{
 token:=bearer(r);if token==""{return fail(401,"Sign in.")};ctx:=r.Context()
 // Logout is idempotent, including after a lost acknowledgement.
 if _,err:=s.db.ExecContext(ctx,"UPDATE sessions SET revoked_at=now() WHERE token_hash=$1 AND revoked_at IS NULL",hashToken(token));err!=nil{return err}
 respond(w,200,map[string]bool{"ok":true});return nil
}
func (s *server) security(w http.ResponseWriter,r *http.Request)error{return s.securityAction(w,r,false)}
func (s *server) revokeOthers(w http.ResponseWriter,r *http.Request)error{
 var b struct{Action string `json:"action"`};if err:=decode(w,r,&b);err!=nil{return err};if b.Action!="revoke-others"{return fail(400,"Choose revoke-others.")};return s.securityAction(w,r,true)
}
func (s *server) securityAction(w http.ResponseWriter,r *http.Request,revoke bool)error{
 id,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 // All session mint/reset and revoke-other operations lock the account row.
 var lock string;if err=tx.QueryRowContext(ctx,"SELECT id FROM accounts WHERE id=$1 FOR UPDATE",id).Scan(&lock);err!=nil{return err}
 hash:=hashToken(bearer(r));var valid bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM sessions WHERE token_hash=$1 AND account_id=$2 AND revoked_at IS NULL AND expires_at>now())",hash,id).Scan(&valid);err!=nil{return err}
 if !valid{return fail(401,"Sign in again.")}
 var other,revoked int64
 if revoke{res,e:=tx.ExecContext(ctx,"UPDATE sessions SET revoked_at=now() WHERE account_id=$1 AND token_hash<>$2 AND revoked_at IS NULL AND expires_at>now()",id,hash);if e!=nil{return e};revoked,e=res.RowsAffected();if e!=nil{return e}}else{if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM sessions WHERE account_id=$1 AND token_hash<>$2 AND revoked_at IS NULL AND expires_at>now()",id,hash).Scan(&other);err!=nil{return err}}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":id,"currentSession":true,"otherSessions":other,"revoked":revoked});return nil
}
