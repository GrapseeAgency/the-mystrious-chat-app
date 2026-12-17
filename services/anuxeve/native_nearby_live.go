package main

import (
	"context"
	"database/sql"
	"errors"
	"math"
	"net/http"
	"os"
	"regexp"
	"strconv"
	"strings"
	"time"
)

const nativeNearbyLeaseSeconds = 90
const nativeNearbyPageMs = 12000
const nativeNearbyMinimumPeers = 3

var nativeNearbyUUID = regexp.MustCompile("^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$")

func nativeNearbyUnavailable() error {
	return fail(http.StatusNotFound, "Approximate Nearby unavailable.")
}

func nativeNearbyChanged() error {
	return fail(http.StatusConflict, "Nearby session changed. Review before choosing again.")
}

func nativeNearbyReady(ctx context.Context, q nativeErasureQueryer) (bool, error) {
	var ready bool
	err := q.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM pg_class "+
		"WHERE oid=to_regclass('native_nearby_fences') AND relpersistence='p' AND relkind='r') "+
		"AND EXISTS(SELECT 1 FROM pg_class WHERE oid=to_regclass('native_nearby_leases') "+
		"AND relpersistence='u' AND relkind='r') "+
		"AND to_regprocedure('anuxeve_account_erasure_in_progress(text)') IS NOT NULL").Scan(&ready)
	return ready, err
}

// Only the canonical bounded ordinal is accepted. Coordinates, per-device
// timestamps, reported location accuracy, and neighboring cells are not wire
// types. The service stores a keyed cell token, never the ordinal itself.
func nativeNearbyCell(value string) bool {
	if len(value) < 6 || len(value) > 10 {
		return false
	}
	parts := strings.Split(value, ".")
	if len(parts) != 3 || parts[0] != "r1" {
		return false
	}
	lat, latOK := nativeNearbyInteger(parts[1])
	lon, lonOK := nativeNearbyInteger(parts[2])
	return latOK && lonOK && lat < 576 && lon < 720
}

func nativeNearbyInteger(value string) (int64, bool) {
	if len(value) == 0 || len(value) > 19 {
		return 0, false
	}
	n, err := strconv.ParseInt(value, 10, 64)
	return n, err == nil && n >= 0 && n < math.MaxInt64-2 && strconv.FormatInt(n, 10) == value
}

func nativeNearbyRegion(ctx context.Context, tx *sql.Tx, owner string, revision int64) (string, error) {
	var region string
	err := tx.QueryRowContext(ctx, "SELECT region FROM accounts WHERE id=$1 AND discovery_revision=$2 "+
		"AND discovery='region' AND NOT private_account AND region IS NOT NULL "+
		"AND NOT anuxeve_account_erasure_in_progress(id)", owner, revision).Scan(&region)
	if errors.Is(err, sql.ErrNoRows) || (err == nil && !validRegion(region)) {
		return "", nativeNearbyUnavailable()
	}
	return region, err
}

type nativeNearbyFence struct {
	Generation int64
	Cooldown   time.Time
}

func nativeNearbyCurrentFence(ctx context.Context, tx *sql.Tx, owner string) (nativeNearbyFence, error) {
	var f nativeNearbyFence
	err := tx.QueryRowContext(ctx, "SELECT generation,cooldown_until FROM native_nearby_fences WHERE account_id=$1",
		owner).Scan(&f.Generation, &f.Cooldown)
	if errors.Is(err, sql.ErrNoRows) {
		return f, nil
	}
	return f, err
}

type nativeNearbySession struct {
	Generation int64
	ID         string
	Token      string
	Revision   int64
	CellKey    string
	Expires    time.Time
}

func nativeNearbyCurrentLease(ctx context.Context, tx *sql.Tx, owner string) (nativeNearbySession, error) {
	var l nativeNearbySession
	err := tx.QueryRowContext(ctx, "SELECT generation,lease_id,session_hash,discovery_revision,cell_key,expires_at "+
		"FROM native_nearby_leases WHERE account_id=$1 AND expires_at>clock_timestamp()", owner).Scan(
		&l.Generation, &l.ID, &l.Token, &l.Revision, &l.CellKey, &l.Expires)
	if errors.Is(err, sql.ErrNoRows) {
		return l, nil
	}
	return l, err
}

func nativeNearbyStopAdvances(current, reviewed int64, activeID, activeToken, leaseID, sessionToken string) bool {
	// Retire an unacknowledged start before it can be applied, OR its one
	// exact active successor; an old close cannot retire a later lease or
	// another signed session's concurrently accepted start.
	return current == reviewed ||
		(current == reviewed+1 && activeID == leaseID && activeToken == sessionToken)
}

func nativeNearbySetFence(ctx context.Context, tx *sql.Tx, owner string, f nativeNearbyFence) error {
	_, err := tx.ExecContext(ctx, "INSERT INTO native_nearby_fences(account_id,generation,cooldown_until) "+
		"VALUES($1,$2,$3) ON CONFLICT(account_id) DO UPDATE SET generation=excluded.generation,cooldown_until=excluded.cooldown_until",
		owner, f.Generation, f.Cooldown)
	return err
}

func (s *server) nativeNearbyRead(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	if os.Getenv("ANUXEVE_APPROX_NEARBY_V1") != "1" {
		return nativeNearbyUnavailable()
	}
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	q := r.URL.Query()
	revision, revOK := nativeNearbyInteger(q.Get("revision"))
	leaseID := q.Get("leaseId")
	generation, genOK := nativeNearbyInteger(q.Get("generation"))
	capability := len(q) == 1 && len(q["revision"]) == 1
	if !revOK || (!capability && (len(q)!=3 || len(q["revision"])!=1 ||
		len(q["generation"])!=1 || len(q["leaseId"])!=1 || !genOK || !nativeNearbyUUID.MatchString(leaseID))) {
		return nativeNearbyUnavailable()
	}
	ctx, cancel := context.WithTimeout(r.Context(), 4*time.Second)
	defer cancel()
	installed, err := nativeNearbyReady(ctx, s.db)
	if err != nil { return err }
	if !installed { return nativeNearbyUnavailable() }
	if !capability {
		// Account-only minute bucket uses the existing bounded throttle cleanup.
		// No coordinates, cell token, result data, or lease ID go into it.
		if err = s.recoveryThrottle(w,ctx,"native-nearby-read-v1",owner,24,time.Minute); err != nil { return err }
	}
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	ready, err := nativeNearbyReady(ctx, tx)
	if err != nil {
		return err
	}
	if !ready {
		return nativeNearbyUnavailable()
	}
	region, err := nativeNearbyRegion(ctx, tx, owner, revision)
	if err != nil {
		return err
	}
	fence, err := nativeNearbyCurrentFence(ctx, tx, owner)
	if err != nil {
		return err
	}
	own, err := nativeNearbyCurrentLease(ctx, tx, owner)
	if err != nil {
		return err
	}
	if capability {
		if own.ID != "" && own.Generation == fence.Generation {
			return nativeNearbyChanged()
		}
		if err=tx.Commit();err!=nil { return err }
		respond(w, http.StatusOK, map[string]any{"version":1,"ownerId":owner,"revision":revision,
			"generation":fence.Generation,"leaseSeconds":nativeNearbyLeaseSeconds})
		return nil
	}
	token := hashToken(bearer(r))
	if fence.Generation != generation || own.Generation != generation || own.ID != leaseID ||
		own.Token != token || own.Revision != revision {
		return nativeNearbyUnavailable()
	}
	var ownUntil time.Time
	err = tx.QueryRowContext(ctx, "SELECT least($3::timestamptz,expires_at) FROM sessions WHERE token_hash=$1 "+
		"AND account_id=$2 AND revoked_at IS NULL AND expires_at>clock_timestamp()", token, owner, own.Expires).Scan(&ownUntil)
	if errors.Is(err, sql.ErrNoRows) {
		return nativeNearbyUnavailable()
	}
	if err != nil {
		return err
	}
	people, until, err := nativeNearbyCandidates(ctx, tx, owner, region, own.CellKey, ownUntil)
	if err != nil {
		return err
	}
	if err=tx.Commit();err!=nil { return err }
	valid := min(int64(nativeNearbyPageMs), time.Until(until).Milliseconds()/1000*1000)
	if valid <= 0 {
		return nativeNearbyUnavailable()
	}
	respond(w, http.StatusOK, map[string]any{"version":1,"ownerId":owner,"revision":revision,
		"generation":generation,"leaseId":leaseID,"displayForMs":valid,"people":people})
	return nil
}

const nativeNearbyCandidateSQL = `SELECT a.id,a.name,a.username,a.color,a.avatar_path,least(l.expires_at,ss.expires_at)
 FROM native_nearby_leases l JOIN native_nearby_fences f
  ON f.account_id=l.account_id AND f.generation=l.generation
 JOIN accounts a ON a.id=l.account_id AND a.discovery_revision=l.discovery_revision
 JOIN sessions ss ON ss.token_hash=l.session_hash AND ss.account_id=a.id
 WHERE l.cell_key=$1 AND a.id<>$2 AND l.expires_at>clock_timestamp()
  AND ss.revoked_at IS NULL AND ss.expires_at>clock_timestamp()
  AND a.discovery='region' AND NOT a.private_account AND NOT anuxeve_account_erasure_in_progress(a.id)
  AND (a.region=$3 OR CASE WHEN a.region<>$3 AND current_setting('server_encoding')='UTF8'
   THEN normalize(a.region,NFC) COLLATE "C" =
        normalize(CASE WHEN current_setting('server_encoding')='UTF8' THEN $3::text END,NFC) COLLATE "C"
   ELSE false END)
  AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=a.id)
    OR (b.blocked=$2 AND b.blocker=a.id))
 ORDER BY a.id COLLATE "C" LIMIT 12`

func nativeNearbyCandidates(ctx context.Context, tx *sql.Tx, owner, region, cellKey string,
	ownUntil time.Time) ([]discoveryCard, time.Time, error) {
	// No target search, cursor, previous result, manual region disclosure,
	// precise rank, or public counts. Current leases and ordinary Nearby
	// eligibility are both required before any profile card is projected.

	rows, err := tx.QueryContext(ctx, nativeNearbyCandidateSQL, cellKey, owner, region)
	if err != nil {
		return nil, time.Time{}, err
	}
	defer rows.Close()
	people := []discoveryCard{}
	until := ownUntil
	for rows.Next() {
		var c discoveryCard
		var end time.Time
		if err=rows.Scan(&c.ID,&c.Name,&c.Username,&c.Color,&c.Avatar,&end);err!=nil {
			return nil,time.Time{},err
		}
		if end.Before(until) {
			until = end
		}
		people = append(people, c)
	}
	if err=rows.Err();err!=nil {
		return nil,time.Time{},err
	}
	if len(people)<nativeNearbyMinimumPeers {
		return []discoveryCard{},ownUntil,nil
	}
	return people,until,nil
}

func (s *server) nativeNearbyChange(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	if os.Getenv("ANUXEVE_APPROX_NEARBY_V1") != "1" {
		return nativeNearbyUnavailable()
	}
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	var b struct {
		Action string `json:"action"`
		Revision *int64 `json:"revision"`
		Generation *int64 `json:"generation"`
		LeaseID string `json:"leaseId"`
		Cell *string `json:"cell"`
	}
	r.Body = http.MaxBytesReader(w, r.Body, 512)
	if err=decode(w,r,&b);err!=nil{ return err }
	if len(r.URL.Query()) != 0 || b.Revision==nil || *b.Revision<0 || *b.Revision>=math.MaxInt64-2 ||
		b.Generation==nil || *b.Generation<0 || *b.Generation>=math.MaxInt64-2 || !nativeNearbyUUID.MatchString(b.LeaseID) ||
		(b.Action!="start" && b.Action!="stop") ||
		(b.Action=="stop" && b.Cell!=nil) || (b.Action=="start" && (b.Cell==nil||!nativeNearbyCell(*b.Cell))) {
		return fail(http.StatusBadRequest,"Invalid Nearby session.")
	}
	ctx,cancel:=context.WithTimeout(r.Context(),4*time.Second)
	defer cancel()
	tx,err:=s.db.BeginTx(ctx,nil)
	if err!=nil{return err}
	defer tx.Rollback()
	if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
	if err=validSession(ctx,tx,r,owner);err!=nil{return err}
	ready,err:=nativeNearbyReady(ctx,tx)
	if err!=nil{return err}
	if !ready{return nativeNearbyUnavailable()}
	expected,rev:=*b.Generation,*b.Revision
	f,err:=nativeNearbyCurrentFence(ctx,tx,owner)
	if err!=nil{return err}
	active,err:=nativeNearbyCurrentLease(ctx,tx,owner)
	if err!=nil{return err}
	token:=hashToken(bearer(r))
	if b.Action=="stop" {
		// Stopping does not require continued regional disclosure. It deletes
		// the ephemeral row, not either account's saved discovery setting.
		if nativeNearbyStopAdvances(f.Generation,expected,active.ID,active.Token,b.LeaseID,token) {
			if _,err=tx.ExecContext(ctx,"DELETE FROM native_nearby_leases WHERE account_id=$1",owner);err!=nil{return err}
			f.Generation++
			if err=nativeNearbySetFence(ctx,tx,owner,f);err!=nil{return err}
		}
		if err=tx.Commit();err!=nil{return err}
		respond(w,http.StatusOK,map[string]any{"version":1,"ownerId":owner,"revision":rev,
			"generation":expected,"leaseId":b.LeaseID,"stopped":true})
		return nil
	}
	if _,err=nativeNearbyRegion(ctx,tx,owner,rev);err!=nil{return err}
	if f.Generation!=expected || (active.ID!=""&&active.Generation==f.Generation) {
		return nativeNearbyChanged()
	}
	// Fixed cooldown after a start, even if a user immediately stops. A
	// succession of shows/withdraws cannot probe multiple cells in a lease.
	var now time.Time
	if err=tx.QueryRowContext(ctx,"SELECT clock_timestamp()").Scan(&now);err!=nil{return err}
	if f.Cooldown.After(now) {
		w.Header().Set("Retry-After",strconv.Itoa(max(1,int(f.Cooldown.Sub(now).Seconds()+0.999))))
		return fail(http.StatusTooManyRequests,"Wait before starting another Nearby session.")
	}
	gen:=expected+1
	end:=now.Add(nativeNearbyLeaseSeconds*time.Second)
	if err=nativeNearbySetFence(ctx,tx,owner,nativeNearbyFence{Generation:gen,Cooldown:end});err!=nil{return err}
	key:=s.digest("native-nearby-v1-cell",*b.Cell)
	_,err=tx.ExecContext(ctx,`INSERT INTO native_nearby_leases
 (account_id,generation,lease_id,session_hash,discovery_revision,cell_key,created_at,expires_at)
 VALUES($1,$2,$3,$4,$5,$6,$7,$8)
 ON CONFLICT(account_id) DO UPDATE SET generation=excluded.generation,lease_id=excluded.lease_id,
 session_hash=excluded.session_hash,discovery_revision=excluded.discovery_revision,cell_key=excluded.cell_key,
 created_at=excluded.created_at,expires_at=excluded.expires_at`,owner,gen,b.LeaseID,token,rev,key,now,end)
	if err!=nil{return err}
	if err=tx.Commit();err!=nil{return err}
	valid:=min(int64(nativeNearbyLeaseSeconds*1000),time.Until(end).Milliseconds())
	if valid<=0{return nativeNearbyUnavailable()}
	respond(w,http.StatusOK,map[string]any{"version":1,"ownerId":owner,"revision":rev,
		"generation":gen,"leaseId":b.LeaseID,"validForMs":valid})
	return nil
}

// Serving is optional; erasure and expiry do not inherit the serving flag.
func eraseNativeNearby(ctx context.Context,tx *sql.Tx,owner string) error {
	ready,err:=nativeNearbyReady(ctx,tx)
	if err!=nil||!ready{return err}
	if _,err=tx.ExecContext(ctx,"DELETE FROM native_nearby_leases WHERE account_id=$1",owner);err!=nil{return err}
	_,err=tx.ExecContext(ctx,"DELETE FROM native_nearby_fences WHERE account_id=$1",owner)
	return err
}

func nativeNearbyPresent(ctx context.Context,tx *sql.Tx,owner string)(bool,bool,error){
	ready,err:=nativeNearbyReady(ctx,tx)
	if err!=nil||!ready{return ready,false,err}
	var present bool
	err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM native_nearby_leases WHERE account_id=$1) OR "+
		"EXISTS(SELECT 1 FROM native_nearby_fences WHERE account_id=$1)",owner).Scan(&present)
	return ready,present,err
}

func (s *server) runNativeNearbyExpiry(stop context.Context) {
	// Hygiene only, not discovery or location collection. Expired rows are
	// already unreadable in matching no matter when this janitor runs.
	tick:=time.NewTicker(30*time.Second)
	defer tick.Stop()
	for {
		select {
		case <-stop.Done():return
		case <-tick.C:
			ctx,cancel:=context.WithTimeout(stop,3*time.Second)
			ready,err:=nativeNearbyReady(ctx,s.db)
			if err==nil&&ready {
				_,_ = s.db.ExecContext(ctx,`WITH old AS (
 SELECT account_id FROM native_nearby_leases WHERE expires_at<=clock_timestamp()
 ORDER BY expires_at LIMIT 1000 FOR UPDATE SKIP LOCKED
 ) DELETE FROM native_nearby_leases l USING old WHERE l.account_id=old.account_id AND l.expires_at<=clock_timestamp()`)
			}
			cancel()
		}
	}
}
