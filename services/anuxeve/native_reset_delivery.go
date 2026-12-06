package main

import (
	"context"
	"crypto/hmac"
	"crypto/sha256"
	"database/sql"
	"encoding/binary"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"time"
)

const (
	resetDeliveryQueued = "queued-v1"
	resetDeliveryClaimed = "claimed-v1"
	resetDeliveryDiscarded = "discarded-v1"
)

type resetDeliveryMarker struct {
	State string `json:"resetDelivery,omitempty"`
	Owner string `json:"ownerId,omitempty"`
}

func resetDeliveryBinding(payload []byte) (resetDeliveryMarker, error) {
	var marker resetDeliveryMarker
	if len(payload) == 0 { return marker, nil } // challenges issued by the previous gateway
	if err := json.Unmarshal(payload, &marker); err != nil { return marker, err }
	return marker, nil
}

// The unique 192-bit challenge and a separate HMAC domain reconstruct a
// uniform six-digit code without storing plaintext in a delivery queue.
func (s *server) resetDeliveryCode(id, email string) string {
	return s.deliveryCode("reset",id,email)
}

func (s *server) deliveryCode(purpose,id,email string) string {
	const space = uint64(1 << 32)
	const rangeSize = uint64(1_000_000)
	const cutoff = space - space%rangeSize
	for counter := uint64(0); ; counter++ {
		mac := hmac.New(sha256.New, s.secret)
		_, _ = fmt.Fprintf(mac, "anuxeve/%s-delivery-code/v1|%s|%d:%s|%d", purpose,id,len(email),email,counter)
		random := uint64(binary.BigEndian.Uint32(mac.Sum(nil)[:4]))
		if random < cutoff { return fmt.Sprintf("%06d",random%rangeSize) }
	}
}

// No account lookup, client network metadata branch, or broker request runs
// on the HTTP path. Registered and unregistered email addresses enqueue the
// same challenge shape and receive the same response.
func (s *server) enqueueResetChallenge(w http.ResponseWriter,r *http.Request,email string)error{
	id,err:=randomHex(24)
	if err!=nil{return err}
	code:=s.resetDeliveryCode(id,email)
	digest:=s.digest("anuxeve-otp-v1",id,"reset",email,code)
	if _,err=s.db.ExecContext(r.Context(),`INSERT INTO auth_challenges(id,purpose,email,digest,payload,expires_at)
	  VALUES($1,'reset',$2,$3,jsonb_build_object('resetDelivery',$4::text),now()+interval '10 minutes')`,
	  id,email,digest,resetDeliveryQueued);err!=nil{return err}
	respond(w,http.StatusAccepted,map[string]any{"challengeId":id,"expiresInSeconds":600})
	return nil
}

type resetDeliveryJob struct {
	id,email,owner,digest string
	expires time.Time
}

// Claim before contacting the broker. The claim and current account binding
// are durable, but a lost acknowledgement never schedules a second copy.
// If the broker already accepted it, the original code is still usable.
func (s *server) claimResetDelivery(ctx context.Context)(resetDeliveryJob,error){
	var job resetDeliveryJob
	err:=s.db.QueryRowContext(ctx,`WITH next AS (
	   SELECT id,email,digest,expires_at FROM auth_challenges
	   WHERE purpose='reset' AND payload->>'resetDelivery'=$1 AND expires_at>now()+interval '20 seconds'
	   ORDER BY expires_at,id LIMIT 1 FOR UPDATE SKIP LOCKED
	 ), matched AS (
	   SELECT next.*, a.id AS account_id FROM next
	   LEFT JOIN accounts a ON a.email=next.email AND a.created_at<=next.expires_at-interval '10 minutes'
	 )
	 UPDATE auth_challenges AS challenge SET payload=jsonb_build_object(
	   'resetDelivery',CASE WHEN matched.account_id IS NULL THEN $2::text ELSE $3::text END,
	   'ownerId',COALESCE(matched.account_id,''))
	 FROM matched WHERE challenge.id=matched.id
	 RETURNING challenge.id,challenge.email,COALESCE(matched.account_id,''),challenge.digest,challenge.expires_at`,
	 resetDeliveryQueued,resetDeliveryDiscarded,resetDeliveryClaimed).
	 Scan(&job.id,&job.email,&job.owner,&job.digest,&job.expires)
	return job,err
}

func (s *server) deliverClaimedReset(ctx context.Context,job resetDeliveryJob) {
	if job.owner=="" {return}
	code:=s.resetDeliveryCode(job.id,job.email)
	if !hmac.Equal([]byte(job.digest),[]byte(s.digest("anuxeve-otp-v1",job.id,"reset",job.email,code))){return}
	// Confirm that a competing completed recovery did not already retire
	// this challenge, and that the associated mailbox has not changed.
	var stillCurrent bool
	if err:=s.db.QueryRowContext(ctx,`SELECT EXISTS(
	   SELECT 1 FROM auth_challenges c JOIN accounts a ON a.id=$2 AND a.email=c.email
	   WHERE c.id=$1 AND c.purpose='reset' AND c.email=$3
	   AND c.attempts<5 AND c.expires_at>now()+interval '20 seconds'
	   AND c.payload->>'resetDelivery'=$4 AND c.payload->>'ownerId'=$2)`,
	   job.id,job.owner,job.email,resetDeliveryClaimed).Scan(&stillCurrent);err!=nil||!stillCurrent{return}
	// A job claimed just before account isolation must not restart recovery.
	// If mail was already handed to the provider, reset verification still
	// rejects the old challenge under the same account lock.
	if processing,err:=nativeAccountProcessing(ctx,s.db,job.owner);err!=nil||processing{return}
	remaining:=int(time.Until(job.expires)/time.Second)
	if remaining<=20{return}
	if remaining>600{remaining=600}
	_ = s.postOTP(ctx,"reset",job.email,code,remaining)
}

func (s *server) runResetDeliveryWorker(ctx context.Context) {
	for ctx.Err()==nil {
		job,err:=s.claimResetDelivery(ctx)
		if err==nil {
			s.deliverClaimedReset(ctx,job)
			continue
		}
		wait:=750*time.Millisecond
		if !errors.Is(err,sql.ErrNoRows){wait=2*time.Second}
		timer:=time.NewTimer(wait)
		select{case <-ctx.Done():timer.Stop();return;case <-timer.C:}
	}
}
