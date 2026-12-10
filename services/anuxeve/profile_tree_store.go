package main

import (
	"context"
	"crypto/hmac"

	"database/sql"
	"errors"

	"net/http"
	"strconv"
	"time"
)

// Calendar dates are explicit, versioned and common to this scene. In particular they are NOT derived from
// an owner's IP, country, device clock, or time zone. The visitor cannot even read the owner ledger.
func profileTreeClosedPage(ctx context.Context, tx *sql.Tx, owner string, base, end int, visit func(treeClosedDay) error) error {
	if end < base {
		return errors.New("invalid Tree interval")
	}
	rows, err := tx.QueryContext(ctx, `SELECT p.day,p.season,
   EXISTS(SELECT 1 FROM profile_tree_v1.pause_window z WHERE z.generation>(SELECT gate_at_planting FROM profile_tree_v1.stream WHERE owner=$1) AND p.day BETWEEN z.first_day AND z.last_day),
   coalesce(sum(d.units) FILTER(WHERE d.kind='story'),0),coalesce(sum(d.units) FILTER(WHERE d.kind='friend'),0),
   coalesce(sum(d.units) FILTER(WHERE d.kind='message'),0),coalesce(sum(d.units) FILTER(WHERE d.kind='post'),0)
   FROM profile_tree_v1.phenology p LEFT JOIN profile_tree_v1.input_day d ON d.owner=$1 AND d.day=p.day
   WHERE p.day>$2 AND p.day<=$3 GROUP BY p.day,p.season ORDER BY p.day`, owner, base, end)
	if err != nil {
		return err
	}
	defer rows.Close()
	next := base + 1
	for rows.Next() {
		var d treeClosedDay
		var interrupted bool
		if err = rows.Scan(&d.day, &d.season, &interrupted, &d.input.Stories, &d.input.Friends, &d.input.Messages, &d.input.Posts); err != nil {
			return err
		}
		if d.day != next {
			return errors.New("missing Tree calendar interval")
		}
		d.observed = !interrupted
		if err = visit(d); err != nil {
			return err
		}
		next++
	}
	if err = rows.Err(); err != nil {
		return err
	}
	if next != end+1 {
		return errors.New("incomplete Tree season series")
	}
	return nil
}
func profileTreeApplyClosedDay(t *profileTreeState, key []byte, d treeClosedDay) error {
	if !d.observed {
		return t.advanceUnobserved(key, d.season)
	}
	return t.advance(key, d.season, d.input)
}
func profileTreeReduce(ctx context.Context, tx *sql.Tx, owner string, key []byte, planted, base, end int, t profileTreeState) (profileTreeState, error) {
	if end < base || base < planted-1 || t.Day != base-planted+1 {
		return t, errors.New("bad Tree cursor")
	}
	// Older projectors must not save a checkpoint or partial repair that omits post days.
	// This transaction-local protocol marker never survives the connection returning to its pool.
	if _, err := tx.ExecContext(ctx, "SET LOCAL anuxeve.tree_inputs = 'post-v1'"); err != nil {
		return t, err
	}
	err := profileTreeClosedPage(ctx, tx, owner, base, end, func(d treeClosedDay) error { return profileTreeApplyClosedDay(&t, key, d) })
	return t, err
}

// A bounded, retryable private worker, not an HTTP endpoint. Crash before commit cannot mutate wood or spend a day twice.
// replay=true ignores the derived snapshot and reconstructs it from credited daily inputs; ordinary reads never do this work.
func profileTreeAdvance(ctx context.Context, db *sql.DB, owner string, limit int, replay bool) (profileTreeState, int, error) {
	var t profileTreeState
	if limit <= 0 || limit > 90 {
		return t, 0, errors.New("expected a work window of 1..90 days")
	}
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		return t, 0, err
	}
	defer tx.Rollback()
	var open, planted int
	var key []byte
	// Same locking order as capture: logical clock, then owner. Enroll/scrub uses the owner stream row.
	if err = tx.QueryRowContext(ctx, "SELECT open_day FROM profile_tree_v1.clock WHERE singleton AND enabled FOR SHARE").Scan(&open); err != nil {
		return t, 0, err
	}
	if err = tx.QueryRowContext(ctx, `SELECT planted,secret FROM profile_tree_v1.stream WHERE owner=$1 AND NOT EXISTS
   (SELECT 1 FROM native_account_deletion_requests WHERE owner_id=$1 AND processing_started_at IS NOT NULL) FOR NO KEY UPDATE`, owner).Scan(&planted, &key); err != nil {
		return t, 0, err
	}
	base := planted - 1
	t = profileTreeNew()
	var committed int
	var raw, checksum []byte
	err = tx.QueryRowContext(ctx, `SELECT day,frame,checksum FROM profile_tree_v1.checkpoint WHERE owner=$1 AND model=1`, owner).Scan(&committed, &raw, &checksum)
	if err != nil && !errors.Is(err, sql.ErrNoRows) {
		return t, 0, err
	}
	if err == nil {
		if committed >= open || committed < planted {
			return t, 0, errors.New("invalid stored day")
		}
		if !replay {
			t, err = profileTreeUnpack(raw, checksum, committed-planted+1)
			if err != nil {
				return t, 0, err
			}
			base = committed
		}
	}
	// A bounded replay must never replace a newer, valid checkpoint with an earlier one.
	// Longer disaster-recovery rebuilds need the separate streaming/equality auditor below.
	end := min(open-1, base+limit)
	if replay && end < committed {
		return t, 0, errors.New("replay window cannot cover current checkpoint")
	}
	if end == base {
		if _, err = tx.ExecContext(ctx, "UPDATE profile_tree_v1.stream SET due_day=greatest(due_day,$2+1),retry_after='-infinity' WHERE owner=$1", owner, base); err != nil {
			return t, 0, err
		}
		return t, base, tx.Commit()
	}
	t, err = profileTreeReduce(ctx, tx, owner, key, planted, base, end, t)
	if err != nil {
		return t, 0, err
	}
	raw, checksum, err = profileTreePack(t)
	if err != nil {
		return t, 0, err
	}
	_, err = tx.ExecContext(ctx, `INSERT INTO profile_tree_v1.checkpoint(owner,day,model,frame,checksum,stem_count) VALUES($1,$2,1,$3,$4,$5)
 ON CONFLICT(owner) DO UPDATE SET day=excluded.day,model=excluded.model,frame=excluded.frame,checksum=excluded.checksum,stem_count=excluded.stem_count
 WHERE profile_tree_v1.checkpoint.day<=excluded.day`, owner, end, raw, checksum, len(t.Stems))
	if err != nil {
		return t, 0, err
	}
	if _, err = tx.ExecContext(ctx, "UPDATE profile_tree_v1.stream SET due_day=$2+1,retry_after='-infinity' WHERE owner=$1", owner, end); err != nil {
		return t, 0, err
	}
	return t, end, tx.Commit()
}

// Independently replay bounded pages for a snapshot audit; no growing per-event arrays and no DB mutation.
// REPEATABLE READ keeps the epoch and snapshot mutually consistent even while capture continues.
func profileTreeAudit(ctx context.Context, db *sql.DB, owner string) (bool, error) {
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return false, err
	}
	defer tx.Rollback()
	var p, end int
	var key, raw, sum []byte
	if err = tx.QueryRowContext(ctx, `SELECT s.planted,s.secret,c.day,c.frame,c.checksum FROM profile_tree_v1.stream s JOIN profile_tree_v1.checkpoint c USING(owner) WHERE owner=$1`, owner).Scan(&p, &key, &end, &raw, &sum); err != nil {
		return false, err
	}
	if _, err = profileTreeUnpack(raw, sum, end-p+1); err != nil {
		return false, err
	}
	t := profileTreeNew()
	for b := p - 1; b < end; {
		e := min(end, b+30)
		t, err = profileTreeReduce(ctx, tx, owner, key, p, b, e, t)
		if err != nil {
			return false, err
		}
		b = e
	}
	candidate, hash, err := profileTreePack(t)
	if err != nil {
		return false, err
	}
	ok := hmac.Equal(hash, sum) && hmac.Equal(raw, candidate)
	return ok, tx.Commit()
}
func profileTreeReadMarks(ctx context.Context, tx *sql.Tx, q string, args ...any) ([]string, map[string]int, error) {
	rows, err := tx.QueryContext(ctx, q, args...)
	if err != nil {
		return nil, nil, err
	}
	defer rows.Close()
	ids := []string{}
	anchors := map[string]int{}
	for rows.Next() {
		var id string
		var anchor int
		if err = rows.Scan(&id, &anchor); err != nil {
			return nil, nil, err
		}
		ids = append(ids, id)
		anchors[id] = anchor
	}
	return ids, anchors, rows.Err()
}
func profileTreeFrameTTL(ctx context.Context, tx *sql.Tx, viewer, subject, tokenHash string) (int64, error) {
	// Session and eligible Story expiry can be earlier than the short max refresh interval. Omitted from the visual payload.
	started := time.Now()
	var ms int64
	err := tx.QueryRowContext(ctx, `SELECT floor(extract(epoch FROM(least(clock_timestamp()+interval '5 seconds',
 (SELECT expires_at FROM sessions WHERE account_id=$1 AND token_hash=$3 AND revoked_at IS NULL),
 (SELECT min(v.expires_at) FROM (SELECT s.expires_at FROM stories s WHERE s.author_id=$2 AND `+storyAllowed+` ORDER BY s.created_at DESC,s.id COLLATE "C" LIMIT 32)v))-clock_timestamp()))*1000)::bigint`, viewer, subject, tokenHash).Scan(&ms)
	if err != nil {
		return 0, err
	}
	ms = min(int64(5000), ms-time.Since(started).Milliseconds()-1)
	if ms <= 0 {
		return 0, fail(404, "Tree unavailable.")
	}
	return ms, nil
}

// A visitor read cannot fall back to the ordinary application role. SET LOCAL is bound to
// this read-only transaction on the same database, so a pooled connection never changes role
// for another request. Fail closed on a missing, inherited, or accidentally overprivileged grant.
func profileTreeEnterVisitor(ctx context.Context, tx *sql.Tx) error {
	if _, err := tx.ExecContext(ctx, "SET LOCAL ROLE anuxeve_tree_visitor_v1"); err != nil {
		return fail(503, "Tree visitor projection unavailable.")
	}
	var safe bool
	err := tx.QueryRowContext(ctx, `SELECT current_user='anuxeve_tree_visitor_v1' AND
 EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=current_user AND NOT(r.rolcanlogin OR r.rolsuper OR r.rolcreaterole OR r.rolcreatedb OR r.rolreplication OR r.rolbypassrls)
 AND NOT EXISTS(SELECT 1 FROM pg_catalog.pg_auth_members m WHERE m.member=r.oid))
 AND NOT EXISTS (SELECT 1 FROM unnest(ARRAY['stream','input_day','checkpoint','rebuild','credited','consent','scrub_key']) t(n)
 WHERE has_any_column_privilege(current_user,'profile_tree_v1.'||t.n,'SELECT'))
 AND NOT EXISTS (SELECT 1 FROM unnest(ARRAY['profile_tree_v1.post_source','public.update_posts']) r(n)
 WHERE has_any_column_privilege(current_user,to_regclass(r.n),'SELECT'))
 AND NOT has_any_column_privilege(current_user,'public.messages','SELECT')
 AND NOT EXISTS (SELECT 1 FROM (VALUES
 ('accounts',ARRAY['id']),('sessions',ARRAY['account_id','token_hash','expires_at','revoked_at']),
 ('profile_expression',ARRAY['account_id','scene_visibility','visibility']),('native_account_deletion_requests',ARRAY['owner_id','processing_started_at']),
 ('connections',ARRAY['low_id','high_id','state','requester','revision','signal_kind']),('close_friends',ARRAY['owner_id','peer_id']),
 ('stories',ARRAY['id','author_id','created_at','expires_at','visibility']),('blocks',ARRAY['blocker','blocked'])) allowed(tbl,cols)
 JOIN pg_catalog.pg_attribute a ON a.attrelid=to_regclass('public.'||allowed.tbl)
 WHERE a.attnum>0 AND NOT a.attisdropped AND a.attname::text<>ALL(allowed.cols)
 AND has_column_privilege(current_user,a.attrelid,a.attnum,'SELECT'))`).Scan(&safe)
	if err != nil || !safe {
		return fail(503, "Tree visitor projection unavailable.")
	}
	return nil
}
func (s *server) profileTreeRead(w http.ResponseWriter, r *http.Request) error {
	w.Header().Set("Cache-Control", "private, no-store")
	w.Header().Set("Vary", "Authorization")
	if !s.profileTreeEnabled {
		return fail(404, "Tree unavailable.")
	}
	ctx, cancel := context.WithTimeout(r.Context(), 2*time.Second)
	defer cancel()
	viewer, err := s.actor(r.WithContext(ctx))
	if err != nil {
		return err
	}
	subject := r.PathValue("subject")
	if r.Method != "GET" {
		return fail(405, "Read only.")
	}
	if err := connectionOwner(r, viewer); err != nil {
		return err
	}
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if viewer != subject {
		if err = profileTreeEnterVisitor(ctx, tx); err != nil {
			return err
		}
	}
	if err = validSession(ctx, tx, r, viewer); err != nil {
		return err
	}
	if err = expressionAudience(ctx, tx, viewer, subject); err != nil {
		return err
	}
	var available bool
	if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM accounts WHERE id=$1) AND NOT EXISTS
 (SELECT 1 FROM native_account_deletion_requests WHERE owner_id IN ($1,$2) AND processing_started_at IS NOT NULL)`, subject, viewer).Scan(&available); err != nil {
		return err
	}
	if !available {
		return fail(404, "Tree unavailable.")
	}
	var salt []byte
	if err = tx.QueryRowContext(ctx, `SELECT e.render_nonce FROM profile_tree_v1.display_grant e,profile_tree_v1.clock c
 WHERE e.owner=$1 AND c.singleton AND c.enabled`, subject).Scan(&salt); errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Tree unavailable.")
	} else if err != nil {
		return err
	}
	var f profileTreeFrame
	var projectedStories, projectedResidents []string
	if viewer == subject {
		var key, raw, sum []byte
		var planted int
		var d sql.NullInt64
		err = tx.QueryRowContext(ctx, `SELECT s.secret,s.planted,c.day,c.frame,c.checksum FROM profile_tree_v1.stream s LEFT JOIN profile_tree_v1.checkpoint c USING(owner) WHERE s.owner=$1`, viewer).Scan(&key, &planted, &d, &raw, &sum)
		if errors.Is(err, sql.ErrNoRows) {
			return fail(404, "Tree unavailable.")
		}
		if err != nil {
			return err
		}
		t := profileTreeNew()
		if !d.Valid {
			if err = tx.QueryRowContext(ctx, `SELECT season FROM profile_tree_v1.phenology WHERE day=profile_tree_v1.today()`).Scan(&t.Season); errors.Is(err, sql.ErrNoRows) {
				return fail(503, "Tree season not ready.")
			} else if err != nil {
				return err
			}
		}
		if d.Valid {
			t, err = profileTreeUnpack(raw, sum, int(d.Int64)-planted+1)
			if err != nil {
				return err
			}
		}
		stories, flowerAnchors, e := profileTreeReadMarks(ctx, tx, `WITH visible AS MATERIALIZED(
   SELECT s.id,s.author_id,s.client_id FROM stories s WHERE s.author_id=$2 AND `+storyAllowed+`
   ORDER BY s.created_at DESC,s.id COLLATE "C" LIMIT 32)
   SELECT v.id,coalesce(c.anchor,0) FROM visible v LEFT JOIN profile_tree_v1.credited c ON c.owner=v.author_id AND c.kind='story'
    AND c.marker=profile_tree_v1.keyed_hash(convert_to(jsonb_build_array('anuxeve-tree-v1','story',jsonb_build_array(v.client_id))::text,'UTF8'),$3)
   ORDER BY v.id COLLATE "C"`, viewer, subject, key)
		if e != nil {
			return e
		}
		friends, birdAnchors, e := profileTreeReadMarks(ctx, tx, `WITH own AS MATERIALIZED (`+profileTreeCurrentResidents+`)
  SELECT peer,coalesce(c.anchor,0) FROM own LEFT JOIN profile_tree_v1.credited c ON c.owner=$1 AND c.kind='friend' AND c.peer_tag=profile_tree_v1.scrub_tag(peer)
   ORDER BY peer COLLATE "C"`, viewer)
		if e != nil {
			return e
		}
		projectedStories, projectedResidents = stories, friends
		f = t.frame(profileTreeDigest(key, "owner-render"), stories, friends, true, flowerAnchors, birdAnchors)
	} else {
		// No access to stream, checkpoints, historical credits, past visible events, private inputs, or hidden owner seed.
		var share bool
		err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM profile_expression WHERE account_id=$1 AND coalesce(scene_visibility,visibility)='connections')`, subject).Scan(&share)
		if err != nil {
			return err
		}
		if !share {
			return fail(404, "Tree unavailable.")
		}
		var nowDay int
		if err = tx.QueryRowContext(ctx, "SELECT profile_tree_v1.today()").Scan(&nowDay); err != nil {
			return err
		}
		rows, e := tx.QueryContext(ctx, `SELECT s.id,least(13,greatest(0,floor(extract(epoch FROM(now()-s.created_at))/86400)))::integer
   FROM stories s WHERE s.author_id=$2 AND `+storyAllowed+` ORDER BY s.created_at DESC,s.id COLLATE "C" LIMIT 32`, viewer, subject)
		if e != nil {
			return e
		}
		type grant struct {
			id  string
			age int
		}
		var grants []grant
		for rows.Next() {
			var g grant
			if e = rows.Scan(&g.id, &g.age); e != nil {
				rows.Close()
				return e
			}
			grants = append(grants, g)
		}
		e = rows.Err()
		rows.Close()
		if e != nil {
			return e
		}
		if len(s.secret) < 16 {
			return errors.New("independent visitor render key unavailable")
		}
		key := profileTreeDigest(s.secret, "visitor-tree-v1", viewer, subject, string(salt))
		t := profileTreeNew()
		start := max(1, nowDay-13)
		phases, e := tx.QueryContext(ctx, "SELECT day,season FROM profile_tree_v1.phenology WHERE day BETWEEN $1 AND $2 ORDER BY day", start, nowDay)
		if e != nil {
			return e
		}
		inputs := map[int]int{}
		ids := []string{}
		for _, g := range grants {
			d := max(start, nowDay-g.age)
			inputs[d]++
			ids = append(ids, g.id)
		}
		next := start
		for phases.Next() {
			var d int
			var p string
			if e = phases.Scan(&d, &p); e != nil {
				phases.Close()
				return e
			}
			if d != next {
				phases.Close()
				return errors.New("incomplete public season window")
			}
			if e = t.advance(key, p, profileTreeInput{Stories: min(8, inputs[d])}); e != nil {
				phases.Close()
				return e
			}
			next++
		}
		e = phases.Err()
		phases.Close()
		if e != nil {
			return e
		}
		if next != nowDay+1 {
			return errors.New("missing public season window")
		}
		// Only their already-authorized connection is represented. Never project the subject's whole bird family.
		projectedStories = ids
		f = t.frame(key, ids, []string{"your-current-connection"}, false)
	}
	ttl, e := profileTreeFrameTTL(ctx, tx, viewer, subject, hashToken(bearer(r)))
	if e != nil {
		return e
	}
	commitStart := time.Now()
	if e = tx.Commit(); e != nil {
		return e
	}
	if err = profileTreeConfirmGrants(ctx, s.db, viewer, subject, hashToken(bearer(r)), salt, projectedStories, projectedResidents); err != nil {
		return err
	}
	// An old frame never crosses a login boundary, even if the same person signs back in.
	ttl -= time.Since(commitStart).Milliseconds() + 1
	if ttl <= 0 {
		return fail(404, "Tree unavailable.")
	}
	f.ScopeKey = profileTreeKey([]byte(f.ScopeKey), "session-grant", hashToken(bearer(r)))
	s.treeResidentIssue(w, r, viewer, subject, f, ttl)
	w.Header().Set("X-Tree-Display-For-Ms", strconv.FormatInt(ttl, 10))
	respond(w, http.StatusOK, f)
	return nil
}

// Rebuild a corrupt/enrolled owner's derived model in bounded transactions. Only fully caught-up
// replay replaces the visible checkpoint; partial state is private and restartable. A stale worker
// never replaces wood produced by a more recent worker. New calendar inputs cannot mutate a sealed day.
func profileTreeRepair(ctx context.Context, db *sql.DB, owner string, budget int) (bool, error) {
	if budget < 1 || budget > 45 {
		return false, errors.New("repair budget must be 1..45 days")
	}
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		return false, err
	}
	defer tx.Rollback()
	var open, p int
	var key []byte
	if err = tx.QueryRowContext(ctx, "SELECT open_day FROM profile_tree_v1.clock WHERE singleton AND enabled FOR SHARE").Scan(&open); err != nil {
		return false, err
	}
	if err = tx.QueryRowContext(ctx, `SELECT planted,secret FROM profile_tree_v1.stream WHERE owner=$1 AND NOT EXISTS
  (SELECT 1 FROM native_account_deletion_requests WHERE owner_id=$1 AND processing_started_at IS NOT NULL) FOR NO KEY UPDATE`, owner).Scan(&p, &key); err != nil {
		return false, err
	}
	var c sql.NullInt64
	if err = tx.QueryRowContext(ctx, "SELECT max(day) FROM profile_tree_v1.checkpoint WHERE owner=$1", owner).Scan(&c); err != nil {
		return false, err
	}
	if c.Valid && (int(c.Int64) < p || int(c.Int64) >= open) {
		return false, errors.New("checkpoint date outside verified calendar")
	}
	base, target := p-1, open-1
	t := profileTreeNew()
	var raw, sum []byte
	var previousBase, previousTarget int
	e := tx.QueryRowContext(ctx, "SELECT through,target,frame,checksum FROM profile_tree_v1.rebuild WHERE owner=$1", owner).Scan(&previousBase, &previousTarget, &raw, &sum)
	if e != nil && !errors.Is(e, sql.ErrNoRows) {
		return false, e
	}
	if e == nil {
		if previousBase <= base || previousBase >= previousTarget || previousTarget >= open {
			return false, errors.New("invalid repair cursor")
		}
		t, err = profileTreeUnpack(raw, sum, previousBase-p+1)
		if err != nil {
			return false, err
		}
		base, target = previousBase, previousTarget
	}
	// Fix the initial acceptance target so constant new activity cannot starve repair; only extend
	// to match an actual newer *committed* model, not a continually ticking clock.
	if c.Valid {
		target = max(target, int(c.Int64))
	}
	if target < p {
		return true, tx.Commit()
	}
	end := min(target, base+budget)
	t, err = profileTreeReduce(ctx, tx, owner, key, p, base, end, t)
	if err != nil {
		return false, err
	}
	raw, sum, err = profileTreePack(t)
	if err != nil {
		return false, err
	}
	if end < target {
		_, err = tx.ExecContext(ctx, `INSERT INTO profile_tree_v1.rebuild(owner,target,through,frame,checksum) VALUES($1,$2,$3,$4,$5)
   ON CONFLICT(owner) DO UPDATE SET target=excluded.target,through=excluded.through,frame=excluded.frame,checksum=excluded.checksum`, owner, target, end, raw, sum)
	} else {
		_, err = tx.ExecContext(ctx, `INSERT INTO profile_tree_v1.checkpoint(owner,day,model,frame,checksum,stem_count) VALUES($1,$2,1,$3,$4,$5)
   ON CONFLICT(owner) DO UPDATE SET day=excluded.day,model=excluded.model,frame=excluded.frame,checksum=excluded.checksum,stem_count=excluded.stem_count
   WHERE profile_tree_v1.checkpoint.day<=excluded.day`, owner, end, raw, sum, len(t.Stems))
		if err == nil {
			_, err = tx.ExecContext(ctx, "DELETE FROM profile_tree_v1.rebuild WHERE owner=$1", owner)
		}
	}
	if err != nil {
		return false, err
	}
	if end == target {
		if _, err = tx.ExecContext(ctx, "UPDATE profile_tree_v1.stream SET due_day=$2+1,retry_after='-infinity' WHERE owner=$1", owner, end); err != nil {
			return false, err
		}
	}
	return end == target, tx.Commit()
}
