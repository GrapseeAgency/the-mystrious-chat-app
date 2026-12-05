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
	"encoding/binary"
	"encoding/json"
	"errors"
	"net/http"
	"time"
)

type signupDeliveryMarker struct {
	State string `json:"signupDelivery,omitempty"`
	Sealed string `json:"sealedSignup,omitempty"`
}

func(s *server) signupDeliveryAEAD()(cipher.AEAD,error) {
	mac:=hmac.New(sha256.New,s.secret)
	_,_=mac.Write([]byte("anuxeve/signup-delivery-encryption/v1"))
	block,err:=aes.NewCipher(mac.Sum(nil))
	if err!=nil{return nil,err}
	return cipher.NewGCM(block)
}

func signupDeliveryContext(id,email string)[]byte {
	return []byte("anuxeve/signup-delivery/v1|"+id+"|"+email)
}

func(s *server) sealSignupDelivery(id,email string,p signupPayload)(string,error){
	aead,err:=s.signupDeliveryAEAD();if err!=nil{return "",err}
	clear,err:=json.Marshal(p);if err!=nil{return "",err}
	nonce:=make([]byte,aead.NonceSize())
	if _,err=rand.Read(nonce);err!=nil{return "",err}
	ciphertext:=aead.Seal(nonce,nonce,clear,signupDeliveryContext(id,email))
	return base64.RawURLEncoding.EncodeToString(ciphertext),nil
}

func(s *server) confirmedSignupPayload(id,email string,raw []byte)(signupPayload,error){
	var recipient signupPayload
	var m signupDeliveryMarker
	invalid:=fail(400,"Invalid or expired code.")
	if len(raw)==0||json.Unmarshal(raw,&m)!=nil{return recipient,invalid}
	if m.State!=""||m.Sealed!="" {
		if m.State!=resetDeliveryClaimed||m.Sealed==""{return recipient,invalid}
		aead,err:=s.signupDeliveryAEAD();if err!=nil{return recipient,err}
		payload,err:=base64.RawURLEncoding.DecodeString(m.Sealed)
		if err!=nil||len(payload)<aead.NonceSize()+aead.Overhead(){return recipient,invalid}
		raw,err=aead.Open(nil,payload[:aead.NonceSize()],payload[aead.NonceSize():],signupDeliveryContext(id,email))
		if err!=nil{return recipient,invalid}
	}
	// The original plaintext format is accepted only for already-issued
	// legacy challenges during their existing short expiry.
	if json.Unmarshal(raw,&recipient)!=nil||recipient.PasswordHash==""||recipient.Username==""||recipient.BirthDate==""{
		return signupPayload{},invalid
	}
	return recipient,nil
}

func(s *server) enqueueSignupChallenge(w http.ResponseWriter,r *http.Request,email string,p signupPayload)error{
	id,err:=randomHex(24);if err!=nil{return err}
	sealed,err:=s.sealSignupDelivery(id,email,p);if err!=nil{return err}
	code:=s.deliveryCode("signup",id,email)
	digest:=s.digest("anuxeve-otp-v1",id,"signup",email,code)
	if _,err=s.db.ExecContext(r.Context(),`INSERT INTO auth_challenges(id,purpose,email,digest,payload,expires_at)
	  VALUES($1,'signup',$2,$3,jsonb_build_object('signupDelivery',$4::text,'sealedSignup',$5::text),now()+interval '10 minutes')`,
	  id,email,digest,resetDeliveryQueued,sealed);err!=nil{return err}
	respond(w,http.StatusAccepted,map[string]any{"challengeId":id,"expiresInSeconds":600})
	return nil
}

type signupDeliveryJob struct {
	id,email,digest string
	expires time.Time
	eligible bool
}

func(s *server) claimSignupDelivery(ctx context.Context)(signupDeliveryJob,error){
	var job signupDeliveryJob
	err:=s.db.QueryRowContext(ctx,`WITH next AS (
	  SELECT id,email FROM auth_challenges
	  WHERE purpose='signup' AND payload->>'signupDelivery'=$1 AND expires_at>now()+interval '20 seconds'
	  ORDER BY expires_at,id LIMIT 1 FOR UPDATE SKIP LOCKED
	), eligibility AS (
	  SELECT id,NOT EXISTS(SELECT 1 FROM accounts a WHERE a.email=next.email) AS eligible FROM next
	)
	UPDATE auth_challenges AS c SET payload=CASE WHEN eligibility.eligible
	  THEN c.payload||jsonb_build_object('signupDelivery',$2::text)
	  ELSE jsonb_build_object('signupDelivery',$3::text) END
	FROM eligibility WHERE c.id=eligibility.id
	RETURNING c.id,c.email,c.digest,c.expires_at,eligibility.eligible`,
	resetDeliveryQueued,resetDeliveryClaimed,resetDeliveryDiscarded).
	Scan(&job.id,&job.email,&job.digest,&job.expires,&job.eligible)
	return job,err
}

func(s *server) deliverClaimedSignup(ctx context.Context,job signupDeliveryJob){
	if !job.eligible{return}
	code:=s.deliveryCode("signup",job.id,job.email)
	if !hmac.Equal([]byte(s.digest("anuxeve-otp-v1",job.id,"signup",job.email,code)),[]byte(job.digest)){return}
	var current bool
	if err:=s.db.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM auth_challenges c
	  WHERE c.id=$1 AND c.purpose='signup' AND c.email=$2 AND c.attempts<5
	  AND c.payload->>'signupDelivery'=$3 AND c.expires_at>now()+interval '20 seconds'
	  AND NOT EXISTS(SELECT 1 FROM accounts a WHERE a.email=c.email))`,
	  job.id,job.email,resetDeliveryClaimed).Scan(&current);err!=nil||!current{return}
	remaining:=int(time.Until(job.expires)/time.Second)
	if remaining<=20{return}
	if remaining>600{remaining=600}
	_ = s.postOTP(ctx,"signup",job.email,code,remaining)
}

func(s *server) runSignupDeliveryWorker(ctx context.Context){
	for ctx.Err()==nil {
		job,err:=s.claimSignupDelivery(ctx)
		if err==nil {
			s.deliverClaimedSignup(ctx,job)
			continue
		}
		wait:=750*time.Millisecond
		if !errors.Is(err,sql.ErrNoRows){wait=2*time.Second}
		timer:=time.NewTimer(wait)
		select{case <-ctx.Done():timer.Stop();return;case <-timer.C:}
	}
}

// Correct code only: serialize distinct valid signup challenges for one
// mailbox before locking any individual challenge. The winner can retire
// siblings without a deadlock against another signup waiting on accounts.
func(s *server) lockSignupMailbox(ctx context.Context,tx *sql.Tx,email string)error{
	mac:=hmac.New(sha256.New,s.secret)
	_,_=mac.Write([]byte("anuxeve/signup-mailbox-lock/v1\x00"+email))
	key:=int64(binary.BigEndian.Uint64(mac.Sum(nil)[:8]))
	_,err:=tx.ExecContext(ctx,"SELECT pg_advisory_xact_lock($1::bigint)",key)
	return err
}
