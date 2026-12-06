package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"os"
	"time"
)

type nativeLegacyInvitation struct {
	ID string `json:"id"`
	Revision int64 `json:"revision"`
	DisplayForMillis int64 `json:"displayForMillis"`
}

func nativeLegacyInvitationReady(ctx context.Context, tx *sql.Tx)(bool,error){
	if os.Getenv("ANUXEVE_LEGACY_INVITATIONS_ON")!="1"||inStoreReviewContext(ctx){return false,nil}
	var ready bool
	err:=tx.QueryRowContext(ctx,"SELECT to_regclass('native_legacy_invitations') IS NOT NULL").Scan(&ready)
	return ready,err
}

func (s *server) nativeLegacyInvitation(w http.ResponseWriter,r *http.Request)error{
	privateNativeMessageResponse(w)
	actor,err:=s.actor(r);if err!=nil{return err}
	write:=r.Method==http.MethodPatch
	var b struct{
		Invitation string `json:"invitation"`
		Action string `json:"action"`
		Nonce string `json:"nonce"`
		Revision *int64 `json:"revision"`
	}
	opts:=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}
	if write{
		if err=decode(w,r,&b);err!=nil{return err}
		if !validCommunityID(b.Invitation)||!connectionOperationID.MatchString(b.Nonce)||
		 !oneOf(b.Action,"accept","decline")||b.Revision==nil||*b.Revision<1||*b.Revision>=1<<63-1{
			return fail(400,"Review the invitation before deciding.")
		}
		opts=nil
	}
	ctx:=r.Context()
	tx,err:=s.db.BeginTx(ctx,opts);if err!=nil{return err};defer tx.Rollback()
	if write{if err=lockAccounts(ctx,tx,actor);err!=nil{return err}}
	if err=validSession(ctx,tx,r,actor);err!=nil{return err}
	ready,err:=nativeLegacyInvitationReady(ctx,tx);if err!=nil{return err}
	out:=map[string]any{"version":1,"ownerId":actor,"invitation":nil}
	if !write{
		if ready {
			member,e:=membershipAt(ctx,tx,actor);if e!=nil{return e}
			if member.Tier!="legacy"{
				var view nativeLegacyInvitation;var expires time.Time
				e=tx.QueryRowContext(ctx,`SELECT id,revision,expires_at FROM native_legacy_invitations
				   WHERE account_id=$1 AND state='pending' AND issued_at<=now() AND expires_at>now()`,
				   actor).Scan(&view.ID,&view.Revision,&expires)
				if e!=nil&&!errors.Is(e,sql.ErrNoRows){return e}
				if e==nil{
					remain:=time.Until(expires).Milliseconds()
					if remain>0{
						view.DisplayForMillis=min(25_000,remain)
						out["invitation"]=view
					}
				}
			}
		}
		if err=tx.Commit();err!=nil{return err}
		respond(w,200,out);return nil
	}
	if !ready{return fail(404,"Legacy invitation unavailable.")}
	var state, prior string;var revision int64;var issued,expires time.Time
	err=tx.QueryRowContext(ctx,`SELECT state,COALESCE(decision_nonce,''),revision,issued_at,expires_at
	 FROM native_legacy_invitations WHERE id=$1 AND account_id=$2 FOR UPDATE`,
	 b.Invitation,actor).Scan(&state,&prior,&revision,&issued,&expires)
	if errors.Is(err,sql.ErrNoRows){return fail(404,"Legacy invitation unavailable.")};if err!=nil{return err}
	want:="declined";if b.Action=="accept"{want="accepted"}
	if state==want&&prior==b.Nonce&&revision==*b.Revision+1{
		if want=="accepted"{
			var live bool
			err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM membership_grants WHERE account_id=$1 AND kind='legacy'
			 AND source='invitation' AND evidence_ref=$2 AND issued_at<=now() AND (revoked_at IS NULL OR revoked_at>now()))`,actor,b.Invitation).Scan(&live)
			if err!=nil{return err};if !live{return fail(410,"Legacy membership is no longer active.")}
		}
	}else{
		if state!="pending"||revision!=*b.Revision{return fail(409,"This invitation changed. Refresh and review again.")}
		now:=time.Now()
		if issued.After(now)||!expires.After(now){return fail(410,"This invitation has expired.")}
		if want=="accepted"{
			m,e:=membershipAt(ctx,tx,actor);if e!=nil{return e}
			if m.Tier=="legacy"{return fail(409,"This account already has Legacy membership.")}
			grant,e:=randomHex(16);if e!=nil{return e}
			if _,err=tx.ExecContext(ctx,`INSERT INTO membership_grants(id,account_id,kind,source,evidence_ref,issued_at)
			 VALUES($1,$2,'legacy','invitation',$3,now())`,grant,actor,b.Invitation);err!=nil{return err}
		}
		revision++
		if _,err=tx.ExecContext(ctx,`UPDATE native_legacy_invitations SET state=$2,decision_nonce=$3,decided_at=now(),revision=$4
		 WHERE id=$1`,b.Invitation,want,b.Nonce,revision);err!=nil{return err}
		if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",actor);err!=nil{return err}
	}
	if err=tx.Commit();err!=nil{return err}
	respond(w,200,map[string]any{"version":1,"ownerId":actor,"invitationId":b.Invitation,"action":b.Action,
		"nonce":b.Nonce,"revision":revision})
	return nil
}
