package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
)

type activityPresencePreference struct {
	Sharing bool
	Revision int64
	Operation string
}

func readActivityPresencePreference(ctx context.Context, tx *sql.Tx, owner string) (activityPresencePreference, error) {
	var v activityPresencePreference
	err := tx.QueryRowContext(ctx, `SELECT sharing,revision,operation FROM native_activity_sharing WHERE account_id=$1`,owner).
		Scan(&v.Sharing,&v.Revision,&v.Operation)
	if errors.Is(err,sql.ErrNoRows) { err=nil }
	return v,err
}

func (s *server) nativeActivityPresence(w http.ResponseWriter,r *http.Request) error {
	// Activity is short-lived and audience-checked on every read.
	w.Header().Set("Cache-Control","private, no-store")
	w.Header().Add("Vary", "Authorization")
	viewer,err:=s.actor(r);if err!=nil{return err}
	subject:=r.PathValue("subject")
	if len(subject)==0||len(subject)>128{return fail(404,"Activity unavailable.")}
	write:=r.Method!=http.MethodGet
	if write&&viewer!=subject{return fail(404,"Activity unavailable.")}
	ctx:=r.Context()
	var opts *sql.TxOptions
	if !write { opts=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead} }
	tx,err:=s.db.BeginTx(ctx,opts);if err!=nil{return err};defer tx.Rollback()
	if write { if err=lockAccounts(ctx,tx,viewer);err!=nil{return err} }
	if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
	var installed bool
	if err=tx.QueryRowContext(ctx,`SELECT to_regclass('native_activity_sharing') IS NOT NULL AND to_regclass('native_activity_leases') IS NOT NULL`).Scan(&installed);err!=nil{return err}
	if !installed{return fail(404,"Activity unavailable.")}
	var manualReady bool
	if err=tx.QueryRowContext(ctx,`SELECT to_regclass('native_activity_manual') IS NOT NULL`).Scan(&manualReady);err!=nil{return err}
	if viewer!=subject {
		// No named tracks, app lists, identifiers of sessions or media,
		// start times, or stored history go to another person.
		var kind string
		var displayForSeconds int
		leases := "(SELECT session_hash,account_id,kind,revision,expires_at,false AS manual FROM native_activity_leases WHERE account_id=$2"
		if manualReady { leases += " UNION ALL SELECT session_hash,account_id,kind,revision,expires_at,true FROM native_activity_manual WHERE account_id=$2" }
		leases += ")"
		err=tx.QueryRowContext(ctx,`SELECT l.kind,
		 greatest(0,least(12,floor(extract(epoch FROM least(l.expires_at,se.expires_at,view_session.expires_at)-clock_timestamp()))))::int
		 FROM `+leases+` l
		 JOIN native_activity_sharing p ON p.account_id=l.account_id AND p.sharing AND p.revision=l.revision
		 JOIN accounts a ON a.id=l.account_id
		 JOIN sessions se ON se.token_hash=l.session_hash AND se.account_id=l.account_id
		 JOIN sessions view_session ON view_session.token_hash=$3 AND view_session.account_id=$1
		 LEFT JOIN native_settings n ON n.account_id=a.id
		 WHERE l.account_id=$2 AND l.expires_at>clock_timestamp()
		 AND se.revoked_at IS NULL AND se.expires_at>clock_timestamp()
		 AND view_session.revoked_at IS NULL AND view_session.expires_at>clock_timestamp()
		 AND a.presence<>'invisible' AND n.extras->'lastSeenVisible' IS DISTINCT FROM 'false'::jsonb
		 AND EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted'
		  AND ((c.low_id=$1 AND c.high_id=$2) OR (c.low_id=$2 AND c.high_id=$1)))
		 AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=$2) OR (b.blocker=$2 AND b.blocked=$1))
		 ORDER BY l.manual DESC,(l.kind='profile-audio') DESC,l.expires_at DESC LIMIT 1`,viewer,subject,hashToken(bearer(r))).Scan(&kind,&displayForSeconds)
		if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
		out:=map[string]any{"ownerId":viewer,"subjectId":subject,"activity":nil}
		if kind!=""&&displayForSeconds>0{out["activity"]=kind;out["displayForSeconds"]=displayForSeconds}
		if err=tx.Commit();err!=nil{return err}
		respond(w,200,out);return nil
	}
	var eligible bool
	if err=tx.QueryRowContext(ctx,`SELECT a.presence<>'invisible' AND n.extras->'lastSeenVisible' IS DISTINCT FROM 'false'::jsonb
	 FROM accounts a LEFT JOIN native_settings n ON n.account_id=a.id WHERE a.id=$1`,viewer).Scan(&eligible);err!=nil{return err}
	preference,err:=readActivityPresencePreference(ctx,tx,viewer);if err!=nil{return err}
	var manual *string
	if manualReady&&preference.Sharing&&eligible{
		var kind string
		err=tx.QueryRowContext(ctx,`SELECT a.kind FROM native_activity_manual a
		 JOIN sessions se ON se.token_hash=a.session_hash AND se.account_id=$1
		 WHERE a.account_id=$1 AND a.revision=$2 AND a.expires_at>clock_timestamp()
		 AND se.revoked_at IS NULL AND se.expires_at>clock_timestamp()`,viewer,preference.Revision).Scan(&kind)
		if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
		if err==nil{manual=&kind}
	}
	var operation *string
	switch r.Method {
	case http.MethodPatch:
		var b struct{ Sharing *bool `json:"sharing"`; Manual *string `json:"manualActivity"`; Revision int64 `json:"revision"`; Operation string `json:"operationId"` }
		if err=decode(w,r,&b);err!=nil{return err}
		if (b.Sharing==nil)==(b.Manual==nil)||b.Revision<0||b.Revision>=1<<62||!clientIDRE.MatchString(b.Operation){return fail(400,"Invalid activity preference.")}
		if b.Manual!=nil{
			kind:=*b.Manual
			if !manualReady||!oneOf(kind,"none","declared-game","declared-music"){return fail(400,"Choose an available temporary activity.")}
			if !eligible||!preference.Sharing{return fail(409,"Turn on activity sharing before choosing a temporary activity.")}
			if preference.Operation==b.Operation{
				if preference.Revision!=b.Revision+1||(kind=="none"&&manual!=nil)||(kind!="none"&&(manual==nil||*manual!=kind)){
					return fail(409,"Temporary activity operation changed.")
				}
			}else{
				if preference.Revision!=b.Revision{return fail(409,"Activity preference changed.")}
				preference.Revision++
				if _,err=tx.ExecContext(ctx,`UPDATE native_activity_sharing SET revision=$2,operation=$3 WHERE account_id=$1`,viewer,preference.Revision,b.Operation);err!=nil{return err}
				if kind=="none"{
					if _,err=tx.ExecContext(ctx,`DELETE FROM native_activity_manual WHERE account_id=$1`,viewer);err!=nil{return err}
					manual=nil
				}else{
					if _,err=tx.ExecContext(ctx,`INSERT INTO native_activity_manual(account_id,session_hash,kind,revision,expires_at)
					 VALUES($1,$2,$3,$4,clock_timestamp()+interval '10 minutes')
					 ON CONFLICT(account_id) DO UPDATE SET session_hash=excluded.session_hash,kind=excluded.kind,
					 revision=excluded.revision,expires_at=excluded.expires_at`,viewer,hashToken(bearer(r)),kind,preference.Revision);err!=nil{return err}
					manual=&kind
				}
			}
			operation=&b.Operation
			break
		}
		if *b.Sharing&&!eligible{return fail(409,"Activity sharing is unavailable while presence is hidden.")}
		if preference.Operation==b.Operation {
			if preference.Revision!=b.Revision+1||preference.Sharing!=*b.Sharing{return fail(409,"Activity operation changed.")}
		} else {
			if preference.Revision!=b.Revision{return fail(409,"Activity preference changed.")}
			if _,err=tx.ExecContext(ctx,`INSERT INTO native_activity_sharing(account_id,sharing,revision,operation)
			 VALUES($1,$2,1,$3) ON CONFLICT(account_id) DO UPDATE SET sharing=excluded.sharing,
			 revision=native_activity_sharing.revision+1,operation=excluded.operation`,viewer,*b.Sharing,b.Operation);err!=nil{return err}
			if _,err=tx.ExecContext(ctx,`DELETE FROM native_activity_leases WHERE account_id=$1`,viewer);err!=nil{return err}
			if manualReady{
				if _,err=tx.ExecContext(ctx,`DELETE FROM native_activity_manual WHERE account_id=$1`,viewer);err!=nil{return err}
			}
			manual=nil
			preference.Sharing=*b.Sharing;preference.Revision++
		}
		operation=&b.Operation
	case http.MethodGet:
		if preference.Operation!=""{operation=&preference.Operation}
	default:return fail(405,"Activity method unavailable.")
	}
	var manualSeconds int
	if manual != nil {
		err=tx.QueryRowContext(ctx,`SELECT greatest(0,least(600,floor(extract(epoch FROM
		 least(a.expires_at,se.expires_at)-clock_timestamp()))))::int
		 FROM native_activity_manual a JOIN sessions se ON se.token_hash=a.session_hash AND se.account_id=a.account_id
		 WHERE a.account_id=$1 AND a.revision=$2 AND se.revoked_at IS NULL`,viewer,preference.Revision).Scan(&manualSeconds)
		if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
	}
	if err=tx.Commit();err!=nil{return err}
	out:=map[string]any{"ownerId":viewer,"subjectId":subject,"sharing":preference.Sharing,"eligible":eligible,
	 "revision":preference.Revision,"operationId":operation}
	if manualReady{out["manualActivityVersion"]=1;out["manualActivity"]=manual}
	if manual!=nil{out["manualDisplayForSeconds"]=manualSeconds}
	respond(w,200,out);return nil
}


// Only first-party activity classes are supplied by a foreground native
// client, and nothing is stored unless this owner currently shares activity.
func renewNativeForegroundActivity(ctx context.Context,tx *sql.Tx,owner,sessionHash,kind string,expected int64)(int64,error){
 var ready bool
 if err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_activity_sharing') IS NOT NULL AND to_regclass('native_activity_leases') IS NOT NULL`).Scan(&ready);err!=nil||!ready{return 0,err}
 // The caller holds the account lock. A queued heartbeat from a prior
 // consent epoch must not be repurposed after consent is revoked/re-enabled.
 var revision int64
 if err:=tx.QueryRowContext(ctx,`SELECT coalesce((
  SELECT p.revision FROM native_activity_sharing p JOIN accounts a ON a.id=p.account_id
  LEFT JOIN native_settings n ON n.account_id=a.id
  WHERE p.account_id=$1 AND p.sharing AND a.presence<>'invisible'
   AND n.extras->'lastSeenVisible' IS DISTINCT FROM 'false'::jsonb),0)`,owner).Scan(&revision);err!=nil{return 0,err}
 if revision<=0||expected!=revision{return revision,nil}
 _,err:=tx.ExecContext(ctx,`INSERT INTO native_activity_leases(session_hash,account_id,kind,revision,expires_at)
  SELECT $2,p.account_id,$3,p.revision,clock_timestamp()+interval '30 seconds'
  FROM native_activity_sharing p JOIN accounts a ON a.id=p.account_id LEFT JOIN native_settings n ON n.account_id=a.id
  WHERE p.account_id=$1 AND p.sharing AND p.revision=$4 AND a.presence<>'invisible'
   AND n.extras->'lastSeenVisible' IS DISTINCT FROM 'false'::jsonb
  ON CONFLICT(session_hash) DO UPDATE SET kind=excluded.kind,revision=excluded.revision,expires_at=excluded.expires_at
  WHERE native_activity_leases.kind<>excluded.kind
    OR native_activity_leases.expires_at<clock_timestamp()+interval '18 seconds'
    OR native_activity_leases.revision<>excluded.revision`,owner,sessionHash,kind,expected)
 return revision,err
}
