package main

import (
 "context"
 "crypto/aes"
 "crypto/cipher"
 "crypto/hmac"
 "crypto/rand"
 "crypto/sha256"
 "database/sql"
 "encoding/base64"
 "encoding/json"
 "errors"
 "net/http"
 "time"
)

const nativeSessionPageSize=24

// Both cursors and reviews are authenticated ciphertext: a bearer digest is
// never a public row ID and never appears in plaintext on the wire.
type nativeSessionSeal struct{
 Version int `json:"v"`
 Owner string `json:"owner"`
 Current string `json:"current"`
 Target string `json:"target"`
 Opened time.Time `json:"opened"`
 Expires time.Time `json:"expires"`
}

func(s *server) nativeSessionCipher()(cipher.AEAD,error){
 key:=sha256.Sum256(append([]byte("native-account-session-review-v1:"),s.secret...))
 c,err:=aes.NewCipher(key[:]);if err!=nil{return nil,err}
 return cipher.NewGCM(c)
}

func(s *server) sealNativeSession(purpose string, scope nativeSessionSeal)(string,error){
 c,err:=s.nativeSessionCipher();if err!=nil{return "",err}
 raw,err:=json.Marshal(scope);if err!=nil{return "",err}
 nonce:=make([]byte,c.NonceSize());if _,err=rand.Read(nonce);err!=nil{return "",err}
 out:=c.Seal(nonce,nonce,raw,[]byte("native-account-session-v1:"+purpose))
 return base64.RawURLEncoding.EncodeToString(out),nil
}

func(s *server) openNativeSession(purpose,raw,owner,current string)(nativeSessionSeal,error){
 var result nativeSessionSeal
 invalid:=fail(http.StatusBadRequest,"Invalid sign-in review. Refresh the list.")
 if raw==""||len(raw)>2048{return result,invalid}
 c,err:=s.nativeSessionCipher();if err!=nil{return result,err}
 bytes,err:=base64.RawURLEncoding.DecodeString(raw)
 if err!=nil||len(bytes)<c.NonceSize()+c.Overhead(){return result,invalid}
 proof,err:=c.Open(nil,bytes[:c.NonceSize()],bytes[c.NonceSize():],[]byte("native-account-session-v1:"+purpose))
 if err!=nil||json.Unmarshal(proof,&result)!=nil||result.Version!=1||result.Owner!=owner||
  !hmac.Equal([]byte(result.Current),[]byte(current))||!tokenRE.MatchString(result.Target)||
  result.Target==current||result.Opened.IsZero(){return result,invalid}
 if !result.Expires.After(time.Now()){return result,fail(http.StatusGone,"Sign-in review expired. Refresh the list.")}
 return result,nil
}

func(s *server) nativeSessionPublicID(owner,current,target string)string{
 return s.digest("native-account-session-id-v1",owner,current,target)
}

type nativeSessionRow struct{
 ID string `json:"id"`
 Opened time.Time `json:"openedAt"`
 Expires time.Time `json:"expiresAt"`
 Platform string `json:"platform,omitempty"`
 Current bool `json:"current"`
 Review string `json:"review,omitempty"`
 target string
}

func scanNativeSession(r scanner)(nativeSessionRow,error){
 var row nativeSessionRow
 err:=r.Scan(&row.target,&row.Opened,&row.Expires,&row.Platform)
 return row,err
}

func(s *server) nativeAccountSessions(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 current:=hashToken(bearer(r));q:=r.URL.Query()
 input:=q.Get("cursor")
 if len(q["cursor"])>1||(q.Has("cursor")&&input==""){return fail(400,"Invalid sign-in cursor.")}
 var cursor nativeSessionSeal
 if input!=""{
  cursor,err=s.openNativeSession("page",input,owner,current);if err!=nil{return err}
 }else{cursor.Expires=time.Now().UTC().Add(5*time.Minute)}
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 // Prefer the platform reported by the original sign-in. Older sign-ins
 // may have a registered app platform or no label, regardless of push consent.
 // Row-to-JSON lookup keeps this compatible until the additive column is applied.
 // Never send provider identifiers, IP addresses, or raw user agents.
 const projection=`SELECT a.token_hash,a.created_at,a.expires_at,
  coalesce(CASE WHEN to_jsonb(a)->>'reported_platform' IN ('android','ios')
   THEN to_jsonb(a)->>'reported_platform' END,
  (SELECT d.platform FROM native_push_devices d WHERE d.account_id=a.account_id
   AND d.session_hash=a.token_hash AND d.platform IN ('android','ios') ORDER BY d.updated_at DESC LIMIT 1),'')
  FROM sessions a WHERE a.account_id=$1 AND a.revoked_at IS NULL AND a.expires_at>clock_timestamp()`
 result:=[]nativeSessionRow{}
 if input==""{
  slot,e:=scanNativeSession(tx.QueryRowContext(ctx,projection+" AND a.token_hash=$2",owner,current))
  if errors.Is(e,sql.ErrNoRows){return fail(401,"Sign in again.")};if e!=nil{return e}
  slot.ID=s.nativeSessionPublicID(owner,current,current);slot.Current=true
  result=append(result,slot)
 }
 rows,err:=tx.QueryContext(ctx,projection+` AND a.token_hash<>$2
   AND ($3::text='' OR (a.created_at,a.token_hash COLLATE "C")<($4,$3::text COLLATE "C"))
   ORDER BY a.created_at DESC,a.token_hash COLLATE "C" DESC LIMIT $5`,
  owner,current,cursor.Target,cursor.Opened,nativeSessionPageSize+1)
 if err!=nil{return err}
 others:=[]nativeSessionRow{}
 for rows.Next(){
  row,e:=scanNativeSession(rows);if e!=nil{rows.Close();return e};others=append(others,row)
 }
 if err=rows.Err();err!=nil{rows.Close();return err}
 if err=rows.Close();err!=nil{return err}
 more:=len(others)>nativeSessionPageSize
 if more{others=others[:nativeSessionPageSize]}
 var next *string
 if more{
  last:=others[len(others)-1]
  page,e:=s.sealNativeSession("page",nativeSessionSeal{Version:1,Owner:owner,Current:current,Target:last.target,
   Opened:last.Opened.UTC(),Expires:cursor.Expires})
  if e!=nil{return e};next=&page
 }
 at:=time.Now().UTC().Add(2*time.Minute)
 for _,slot:=range others{
  slot.ID=s.nativeSessionPublicID(owner,current,slot.target)
  until:=at
  if slot.Expires.Before(until){until=slot.Expires}
  slot.Review,err=s.sealNativeSession("revoke",nativeSessionSeal{Version:1,Owner:owner,Current:current,
   Target:slot.target,Opened:slot.Opened.UTC(),Expires:until})
  if err!=nil{return err}
  result=append(result,slot)
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,http.StatusOK,map[string]any{"sessionPageVersion":1,"ownerId":owner,"requestCursor":input,
  "sessions":result,"nextCursor":next,"hasMore":more})
 return nil
}

func(s *server) nativeAccountRevokeSession(w http.ResponseWriter,r *http.Request)error{
 return s.nativeAccountSessionDecision(w,r,true)
}

func(s *server) nativeAccountObserveSession(w http.ResponseWriter,r *http.Request)error{
 return s.nativeAccountSessionDecision(w,r,false)
}

func(s *server) nativeAccountSessionDecision(w http.ResponseWriter,r *http.Request,revoke bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};current:=hashToken(bearer(r))
 var input struct{ID string `json:"sessionId"`;Review string `json:"review"`}
 if err=decode(w,r,&input);err!=nil{return err}
 scope,err:=s.openNativeSession("revoke",input.Review,owner,current);if err!=nil{return err}
 expectedID:=s.nativeSessionPublicID(owner,current,scope.Target)
 if !hmac.Equal([]byte(expectedID),[]byte(input.ID)){return fail(400,"Sign-in review did not match.")}
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second);defer cancel()
 opts:=&sql.TxOptions{Isolation:sql.LevelReadCommitted}
 if !revoke{opts.ReadOnly=true}
 tx,err:=s.db.BeginTx(ctx,opts);if err!=nil{return err};defer tx.Rollback()
 if revoke{
  // A concurrently signed-out reviewer must lose the right to revoke
  // another credential. The current row stays read-locked through commit.
  if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
  var signed string
  err=tx.QueryRowContext(ctx,`SELECT account_id FROM sessions WHERE account_id=$1 AND token_hash=$2
   AND revoked_at IS NULL AND expires_at>clock_timestamp() FOR SHARE`,owner,current).Scan(&signed)
  if errors.Is(err,sql.ErrNoRows){return fail(401,"Sign in again.")}
  if err!=nil{return err}
 }else if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 query:="SELECT revoked_at IS NOT NULL,expires_at>clock_timestamp() FROM sessions WHERE account_id=$1 AND token_hash=$2 AND token_hash<>$3 AND created_at=$4"
 if revoke{query+=" FOR UPDATE"}
 var ended,active bool
 err=tx.QueryRowContext(ctx,query,owner,scope.Target,current,scope.Opened).Scan(&ended,&active)
 state:="notObserved"
 switch {
 case errors.Is(err,sql.ErrNoRows):
 case err!=nil:return err
 case ended:state="revoked"
 case !active:state="expired"
 case !revoke:state="active"
 default:
  result,e:=tx.ExecContext(ctx,`UPDATE sessions SET revoked_at=clock_timestamp()
   WHERE account_id=$1 AND token_hash=$2 AND token_hash<>$3 AND created_at=$4
    AND revoked_at IS NULL AND expires_at>clock_timestamp()`,owner,scope.Target,current,scope.Opened)
  if e!=nil{return e}
  n,e:=result.RowsAffected();if e!=nil{return e}
  if n==1{
   state="revoked"
   if _,e=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);e!=nil{return e}
  }else{state="expired"}
 }
 if err=tx.Commit();err!=nil{return err}
 action:="observe";if revoke{action="revoke"}
 respond(w,http.StatusOK,map[string]any{"sessionDecisionVersion":1,"ownerId":owner,"sessionId":expectedID,
  "review":input.Review,"state":state,"action":action})
 return nil
}
