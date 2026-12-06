package main

import (
 "bytes"
 "context"
 "crypto"
 "crypto/ecdsa"
 "crypto/rand"
 "crypto/rsa"
 "crypto/sha256"
 "crypto/x509"
 "encoding/base64"
 "encoding/json"
 "encoding/pem"
 "errors"
 "fmt"
 "io"
 randv2 "math/rand/v2"
 "net/http"
 "net/url"
 "os"
 "strconv"
 "regexp"
 "strings"
 "sync"
 "time"
)

const nativeGoogleTokenURL = "https://oauth2.googleapis.com/token"

var nativePushIdentifier = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$`)

type nativePushCredentialCache struct {
 mu sync.Mutex
 token string
 renew time.Time
}

type nativeApplePush struct {
 key *ecdsa.PrivateKey
 team, keyID, bundle string
 cache nativePushCredentialCache
}

type nativeFirebasePush struct {
 key *rsa.PrivateKey
 project, email string
 cache nativePushCredentialCache
}

type nativePushProviders struct {
 apple *nativeApplePush
 firebase *nativeFirebasePush
 http *http.Client
 origin string
}

type nativePushConfigurationIssue string

func (e nativePushConfigurationIssue) Error() string { return string(e) }

// A bad mount for one transport must not take the healthy transport offline.
func loadNativePushProviders() (*nativePushProviders,error) {
 applePath:=os.Getenv("ANUXEVE_APNS_KEY_FILE")
 fcmPath:=os.Getenv("ANUXEVE_FCM_CREDENTIALS_FILE")
 if applePath==""&&fcmPath==""{return nil,nil}
 origin,err:=url.Parse(os.Getenv("ANUXEVE_PUSH_ORIGIN"))
 if err!=nil||origin.Scheme!="https"||origin.Hostname()==""||origin.User!=nil||
    (origin.Path!=""&&origin.Path!="/")||origin.RawPath!=""||origin.RawQuery!=""||origin.ForceQuery||origin.Fragment!=""{
  return nil,nativePushConfigurationIssue("native_push_origin_invalid")
 }
 p:=&nativePushProviders{origin:"https://"+origin.Host,http:&http.Client{
  Timeout:8*time.Second,CheckRedirect:func(*http.Request,[]*http.Request)error{return http.ErrUseLastResponse},
 }}
 var appleErr, firebaseErr error
 if applePath!=""{p.apple,appleErr=loadNativeApplePush(applePath)}
 if fcmPath!=""{p.firebase,firebaseErr=loadNativeFirebasePush(fcmPath)}
 joined:=errors.Join(appleErr,firebaseErr)
 if p.apple==nil&&p.firebase==nil{return nil,joined}
 return p,joined
}

func readNativePushMount(path string) ([]byte,error){
 const capBytes=64<<10
 info,err:=os.Stat(path)
 if err!=nil||!info.Mode().IsRegular()||info.Size()<=0||info.Size()>capBytes{
  return nil,errors.New("invalid key mount")
 }
 f,err:=os.Open(path)
 if err!=nil{return nil,err}
 defer f.Close()
 info,err=f.Stat()
 if err!=nil||!info.Mode().IsRegular(){return nil,errors.New("invalid key mount")}
 raw,err:=io.ReadAll(io.LimitReader(f,capBytes+1))
 if err!=nil||len(raw)==0||len(raw)>capBytes{return nil,errors.New("invalid key mount")}
 return raw,nil
}

func loadNativeApplePush(path string)(*nativeApplePush,error){
 raw,err:=readNativePushMount(path)
 if err!=nil{return nil,nativePushConfigurationIssue("native_push_apns_key_unavailable")}
 pk,err:=readNativePushKey(raw)
 k,ok:=pk.(*ecdsa.PrivateKey)
 cfg:=&nativeApplePush{key:k,team:os.Getenv("ANUXEVE_APNS_TEAM_ID"),keyID:os.Getenv("ANUXEVE_APNS_KEY_ID"),bundle:os.Getenv("ANUXEVE_APNS_BUNDLE_ID")}
 if err!=nil||!ok||k==nil||k.Curve.Params().BitSize!=256||!nativePushIdentifier.MatchString(cfg.team)||
    !nativePushIdentifier.MatchString(cfg.keyID)||!nativePushIdentifier.MatchString(cfg.bundle){
  return nil,nativePushConfigurationIssue("native_push_apns_configuration_invalid")
 }
 return cfg,nil
}

func loadNativeFirebasePush(path string)(*nativeFirebasePush,error){
 raw,err:=readNativePushMount(path)
 if err!=nil{return nil,nativePushConfigurationIssue("native_push_fcm_key_unavailable")}
 var cfg struct{
  Type string `json:"type"`
  Email string `json:"client_email"`
  Project string `json:"project_id"`
  Key string `json:"private_key"`
 }
 if json.Unmarshal(raw,&cfg)!=nil||cfg.Type!="service_account"||!nativePushIdentifier.MatchString(cfg.Project)||
    cfg.Email==""||emailValue(cfg.Email)!=cfg.Email{
  return nil,nativePushConfigurationIssue("native_push_fcm_configuration_invalid")
 }
 pk,err:=readNativePushKey([]byte(cfg.Key))
 k,ok:=pk.(*rsa.PrivateKey)
 if err!=nil||!ok||k==nil||k.N.BitLen()<2048{return nil,nativePushConfigurationIssue("native_push_fcm_key_invalid")}
 return &nativeFirebasePush{key:k,project:cfg.Project,email:cfg.Email},nil
}

func readNativePushKey(raw []byte)(any,error){
 block,rest:=pem.Decode(raw)
 if block==nil||len(bytes.TrimSpace(rest))!=0||block.Type!="PRIVATE KEY"{
  return nil,fmt.Errorf("invalid configured push key")
 }
 return x509.ParsePKCS8PrivateKey(block.Bytes)
}

func nativePushJWTInput(headers,claims map[string]any)string{
 h,_:=json.Marshal(headers)
 c,_:=json.Marshal(claims)
 return base64.RawURLEncoding.EncodeToString(h)+"."+base64.RawURLEncoding.EncodeToString(c)
}

func (a *nativeApplePush) bearer()(string,error){
 a.cache.mu.Lock()
 defer a.cache.mu.Unlock()
 now:=time.Now()
 if now.Before(a.cache.renew){return a.cache.token,nil}
 input:=nativePushJWTInput(map[string]any{"alg":"ES256","kid":a.keyID},map[string]any{"iss":a.team,"iat":now.Unix()})
 digest:=sha256.Sum256([]byte(input))
 r,s,err:=ecdsa.Sign(rand.Reader,a.key,digest[:])
 if err!=nil{return "",err}
 signature:=make([]byte,64)
 r.FillBytes(signature[:32])
 s.FillBytes(signature[32:])
 a.cache.token=input+"."+base64.RawURLEncoding.EncodeToString(signature)
 a.cache.renew=now.Add(45*time.Minute)
 return a.cache.token,nil
}

func (f *nativeFirebasePush) bearer(ctx context.Context,client *http.Client)(string,error){
 f.cache.mu.Lock()
 defer f.cache.mu.Unlock()
 now:=time.Now()
 if now.Before(f.cache.renew){return f.cache.token,nil}
 input:=nativePushJWTInput(map[string]any{"alg":"RS256","typ":"JWT"},map[string]any{
  "iss":f.email,"scope":"https://www.googleapis.com/auth/firebase.messaging","aud":nativeGoogleTokenURL,
  "iat":now.Unix(),"exp":now.Add(time.Hour).Unix(),
 })
 digest:=sha256.Sum256([]byte(input))
 signature,err:=rsa.SignPKCS1v15(rand.Reader,f.key,crypto.SHA256,digest[:])
 if err!=nil{return "",err}
 form:=url.Values{"grant_type":{"urn:ietf:params:oauth:grant-type:jwt-bearer"},"assertion":{input+"."+base64.RawURLEncoding.EncodeToString(signature)}}
 req,err:=http.NewRequestWithContext(ctx,http.MethodPost,nativeGoogleTokenURL,strings.NewReader(form.Encode()))
 if err!=nil{return "",err}
 req.Header.Set("Content-Type","application/x-www-form-urlencoded")
 res,err:=client.Do(req)
 if err!=nil{return "",err}
 defer res.Body.Close()
 var token struct{
  Value string `json:"access_token"`
  Lifetime int `json:"expires_in"`
 }
 if res.StatusCode!=200||json.NewDecoder(io.LimitReader(res.Body,65536)).Decode(&token)!=nil||
    token.Value==""||token.Lifetime<=0||token.Lifetime>3600{
  return "",fmt.Errorf("Firebase authorization unavailable")
 }
 f.cache.token=token.Value
 f.cache.renew=now.Add(time.Duration(token.Lifetime-min(60,token.Lifetime/2))*time.Second)
 return f.cache.token,nil
}

type nativePushMessage struct {
 platform,environment,token,room,message,recipient,kind string
 callID,callMode,soundPack,ringBy,ringAttempt string
 expiresAt,registrationUpdatedAt time.Time
 sound,vibrate,quiet,priority bool
 refreshDeliveryPolicy func(context.Context)(nativePushMessage,bool,error)
}

type nativePushResult struct {
 delivered, retry, unregistered bool
 invalidatedAt time.Time
 retryAfterSeconds int
}

func (p *nativePushProviders) sendMessage(ctx context.Context,n nativePushMessage) nativePushResult {
 if !n.expiresAt.After(time.Now()){return nativePushResult{}}
 var auth string
 var err error
 switch n.platform{
 case "ios":
  if p.apple==nil||!oneOf(n.environment,"sandbox","production"){return nativePushResult{}}
  auth,err=p.apple.bearer()
 case "android":
  if p.firebase==nil{return nativePushResult{}}
  auth,err=p.firebase.bearer(ctx,p.http)
 default:return nativePushResult{}
 }
 if err!=nil{
  result:=nativePushResult{retry:true}
  if n.platform=="android"{result.retryAfterSeconds=10}
  return result
 }
 if n.refreshDeliveryPolicy!=nil{
  latest,eligible,refreshErr:=n.refreshDeliveryPolicy(ctx)
  if refreshErr!=nil{return nativePushResult{retry:true}}
  if !eligible{return nativePushResult{}}
  // Rechecking can withdraw a priority lease, never promote an alert
  // that was originally admitted as ordinary after the provider wait.
  latest.priority=latest.priority&&n.priority
  n=latest
 }else{
  // Jobs without a fresh dispatch policy cannot carry a Priority lease.
  n.priority=false
 }
 now:=time.Now()
 if !n.expiresAt.After(now){return nativePushResult{}}
 data:=map[string]string{"kind":"message","conversationId":n.room,"messageId":n.message,
  "recipientUserId":n.recipient,"origin":p.origin,"expiresAt":nativeStamp(n.expiresAt),
  "title":"Anuxeve","body":"New message","attentionSource":"go-snapshot-v1"}
 if n.priority{
  data["priorityContact"]="true"
  data["priorityContactUntil"]=strconv.FormatInt(n.expiresAt.Unix(),10)
  if limit:=now.Add(20*time.Second).Unix();limit<n.expiresAt.Unix(){
   data["priorityContactUntil"]=strconv.FormatInt(limit,10)
  }
 }
 if oneOf(n.kind,"gcall","call"){
  if n.quiet{return nativePushResult{}}
  body,source:="Incoming call","go-direct-v1"
  if n.kind=="gcall"{body,source="Incoming group call","go-group-v1"}
  data=map[string]string{"kind":n.kind,"conversationId":n.room,"callId":n.callID,"callKind":n.callMode,
   "recipientUserId":n.recipient,"origin":p.origin,"expiresAt":nativeStamp(n.expiresAt),
   "title":"Anuxeve","body":body,"attentionSource":source}
 }
 if n.kind=="read-state"{
  data=map[string]string{"kind":"read-state","conversationId":n.room,"recipientUserId":n.recipient,"origin":p.origin}
 }
 switch n.platform{
 case "ios":
  aps:=map[string]any{"alert":map[string]string{"title":data["title"],"body":data["body"]},"content-available":1,"category":"PULSE_MSG"}
  if oneOf(n.kind,"gcall","call"){delete(aps,"category");delete(aps,"content-available")}
  if n.sound{
   aps["sound"]="default"
   if !oneOf(n.kind,"gcall","call","read-state"){aps["sound"]=nativeAPNSMessageSound(n.soundPack)}
  }
  pushType,priority:="alert","10"
  if n.quiet&&!n.priority||n.kind=="read-state"{
   aps=map[string]any{"content-available":1}
   data["kind"]="read-state"
   pushType,priority="background","5"
  }
  body:=map[string]any{"aps":aps}
  for k,v:=range data{if k!="title"&&k!="body"{body[k]=v}}
  host:="api.push.apple.com"
  if n.environment=="sandbox"{host="api.sandbox.push.apple.com"}
  packed,_:=json.Marshal(body)
  req,err:=http.NewRequestWithContext(ctx,http.MethodPost,"https://"+host+"/3/device/"+url.PathEscape(n.token),bytes.NewReader(packed))
  if err!=nil{return nativePushResult{}}
  req.Header.Set("authorization","bearer "+auth)
  req.Header.Set("content-type","application/json")
  req.Header.Set("apns-topic",p.apple.bundle)
  req.Header.Set("apns-push-type",pushType)
  req.Header.Set("apns-priority",priority)
  req.Header.Set("apns-expiration","0")
  collapse:=n.message
  if n.kind=="gcall"{collapse="g:"+n.callID}
  if n.kind=="call"{hashed:=sha256.Sum256([]byte(n.callID));collapse="d:"+base64.RawURLEncoding.EncodeToString(hashed[:])}
  if n.kind=="read-state"{
   hashed:=sha256.Sum256([]byte(n.room))
   collapse="r:"+base64.RawURLEncoding.EncodeToString(hashed[:])
  }
  req.Header.Set("apns-collapse-id",collapse)
  return p.pushRequest(req,true,auth)
 case "android":
  if !oneOf(n.kind,"read-state","gcall","call"){
   data["messageSound"]=strconv.FormatBool(n.sound)
   data["messageVibration"]=strconv.FormatBool(n.vibrate)
  }
  // Data-only preserves the client's owner/gateway/expiry checks on cold delivery.
  priority:="HIGH"
  if n.kind=="read-state"{priority="NORMAL"}
  packed,_:=json.Marshal(map[string]any{"message":map[string]any{"token":n.token,"data":data,
   "android":map[string]string{"ttl":"0s","priority":priority}}})
  req,err:=http.NewRequestWithContext(ctx,http.MethodPost,"https://fcm.googleapis.com/v1/projects/"+url.PathEscape(p.firebase.project)+"/messages:send",bytes.NewReader(packed))
  if err!=nil{return nativePushResult{}}
  req.Header.Set("Authorization","Bearer "+auth)
  req.Header.Set("Content-Type","application/json")
  return p.pushRequest(req,false,auth)
 }
 return nativePushResult{}
}

// The provider floor is additive to the worker's bounded attempts. A delay
// past the notification's own expiry leaves no later eligible dispatch.
func nativePushRetrySeconds(result nativePushResult, base int) int {
 floor:=max(base,result.retryAfterSeconds)
 return floor+randv2.IntN(min(5,max(1,floor/5))+1)
}

func nativePushRetryAfter(header string, now time.Time) int {
 header=strings.TrimSpace(header)
 const maximum=24*60*60 // Longer than any job in these queues.
 if header==""{return 0}
 if value,err:=strconv.ParseUint(header,10,64);err==nil{
  return int(min(uint64(maximum),value))
 }else if n,ok:=err.(*strconv.NumError);ok&&n.Err==strconv.ErrRange{
  return maximum
 }
 if until,err:=http.ParseTime(header);err==nil&&until.After(now){
  wait:=min(until.Sub(now),24*time.Hour)
  return int((wait+time.Second-1)/time.Second)
 }
 return 0
}

func (c *nativePushCredentialCache) forgetIfCurrent(token string){
 c.mu.Lock()
 defer c.mu.Unlock()
 if c.token==token{c.token="";c.renew=time.Time{}}
}

func (p *nativePushProviders) pushRequest(req *http.Request,apple bool,auth string)nativePushResult{
 res,err:=p.http.Do(req)
 if err!=nil{
  result:=nativePushResult{retry:true}
  if !apple{result.retryAfterSeconds=10}
  return result
 }
 defer res.Body.Close()
 if res.StatusCode>=200&&res.StatusCode<300{
  _,_=io.Copy(io.Discard,io.LimitReader(res.Body,32768))
  return nativePushResult{delivered:true}
 }
 switch {
 case apple&&res.StatusCode==403:
  var refusal struct{Reason string `json:"reason"`}
  if json.NewDecoder(io.LimitReader(res.Body,32768)).Decode(&refusal)==nil&&refusal.Reason=="ExpiredProviderToken"{
   // Never invalidate a newer credential already minted by another worker.
   p.apple.cache.forgetIfCurrent(auth)
   return nativePushResult{retry:true}
  }
 case apple&&res.StatusCode==410:
  var refusal struct{
   Reason string `json:"reason"`
   Timestamp int64 `json:"timestamp"`
  }
  if json.NewDecoder(io.LimitReader(res.Body,32768)).Decode(&refusal)==nil&&refusal.Reason=="Unregistered"&&refusal.Timestamp>0{
   return nativePushResult{unregistered:true,invalidatedAt:time.UnixMilli(refusal.Timestamp)}
  }
 case !apple&&res.StatusCode==404:
  var refusal struct{Error struct{Details []struct{Type string `json:"@type"`;Code string `json:"errorCode"`} `json:"details"`} `json:"error"`}
  if json.NewDecoder(io.LimitReader(res.Body,32768)).Decode(&refusal)==nil{
   for _,detail:=range refusal.Error.Details{
    if detail.Type=="type.googleapis.com/google.firebase.fcm.v1.FcmError"&&detail.Code=="UNREGISTERED"{
     return nativePushResult{unregistered:true}
    }
   }
  }
 }
 if res.StatusCode!=429&&res.StatusCode<500{return nativePushResult{}}
 retryAfter:=nativePushRetryAfter(res.Header.Get("Retry-After"),time.Now())
 if !apple{
  retryAfter=max(retryAfter,10)
  if res.StatusCode==429{retryAfter=max(retryAfter,60)}
 }else if res.StatusCode==429{
  retryAfter=max(retryAfter,10)
 }
 return nativePushResult{retry:true,retryAfterSeconds:retryAfter}
}
