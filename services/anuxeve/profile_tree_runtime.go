package main

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"strings"
	"time"
)

// New clients negotiate a separate v1 organ-frame route. The existing World/Tree
// routes, response shape, cache behavior, and membership logic stay untouched.
func (s *server) profileTreeRoutes(m *http.ServeMux) {
	route(m, "GET /api/anuxeve/profile-tree/enrollment", s.profileTreeEnrollment)
	route(m, "PUT /api/anuxeve/profile-tree/enrollment", s.profileTreeEnrollment)
	route(m, "GET /api/anuxeve/profile-tree/sources/updates", s.profileTreePostSource)
	route(m, "PUT /api/anuxeve/profile-tree/sources/updates", s.profileTreePostSource)
	if s.profileTreeEnabled {
		route(m, "GET /api/anuxeve/profile-tree/v1/{subject}", s.profileTreeRead)
	}
}

type treeCatalogReader interface {
	QueryRowContext(context.Context, string, ...any) *sql.Row
}

func profileTreeSchemaReady(ctx context.Context, db treeCatalogReader) (bool, error) {
	const schema = `SELECT NOT EXISTS (SELECT 1 FROM unnest(ARRAY['clock','phenology','consent','display_grant','pause_window','stream','input_day','credited','checkpoint','rebuild','scrub_key']) t(name)
 WHERE to_regclass('profile_tree_v1.'||name) IS NULL)
 AND NOT EXISTS(SELECT 1 FROM (VALUES ('stories','profile_tree_story','capture'),('messages','profile_tree_message','capture'),
 ('global_messages','profile_tree_global_message','capture'),('community_messages','profile_tree_community_message','capture'),('connections','profile_tree_friend','capture'),
 ('native_account_deletion_requests','profile_tree_scrub','scrub'),('accounts','profile_tree_deleted_peer','scrub_deleted_peer')) need(tbl,trig,fn)
 WHERE NOT EXISTS(SELECT 1 FROM pg_trigger t WHERE t.tgrelid=to_regclass('public.'||need.tbl) AND t.tgname=need.trig AND t.tgenabled IN('O','A')
  AND t.tgfoid=to_regprocedure('profile_tree_v1.'||need.fn||'()') AND NOT t.tgisinternal AND (tbl<>'messages' OR t.tgdeferrable AND t.tginitdeferred)))
 AND NOT EXISTS(SELECT 1 FROM (VALUES ('clock','profile_tree_close_guard','close_guard'),('phenology','profile_tree_season_guard','season_guard')) n(tbl,trig,fn)
 WHERE NOT EXISTS(SELECT 1 FROM pg_trigger t WHERE t.tgrelid=to_regclass('profile_tree_v1.'||n.tbl) AND t.tgname=n.trig AND t.tgenabled IN('O','A') AND t.tgfoid=to_regprocedure('profile_tree_v1.'||n.fn||'()')))
 AND NOT EXISTS(SELECT 1 FROM (VALUES ('stream','consent'),('consent','public.accounts'),('input_day','stream'),('credited','stream'),('checkpoint','stream'),('rebuild','stream')) d(child,parent)
 WHERE NOT EXISTS(SELECT 1 FROM pg_constraint c WHERE c.conrelid=to_regclass('profile_tree_v1.'||child) AND c.contype='f' AND c.confdeltype='c' AND c.convalidated AND c.confrelid=to_regclass(CASE WHEN d.parent='public.accounts' THEN d.parent ELSE 'profile_tree_v1.'||d.parent END)))
 AND to_regprocedure('profile_tree_v1.keyed_hash(bytea,bytea)') IS NOT NULL AND to_regprocedure('profile_tree_v1.today()') IS NOT NULL`
	var ok bool
	if err := db.QueryRowContext(ctx, schema).Scan(&ok); err != nil || !ok {
		return false, err
	}
	err := db.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM profile_tree_v1.clock WHERE singleton AND contract=1)`).Scan(&ok)
	return ok, err
}
func (s *server) configureProfileTree() {
	if os.Getenv("ANUXEVE_PROFILE_TREE_V1") != "1" {
		return
	}
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	ok, err := profileTreeSchemaReady(ctx, s.db)
	if err != nil || !ok {
		log.Print("Profile Tree unavailable: optional schema contract missing")
		return
	}
	s.profileTreeEnabled = true
}

type profileTreeConsent struct {
	Active    bool  `json:"active"`
	Revision  int64 `json:"revision"`
	Policy    int   `json:"policyVersion"`
	Available bool  `json:"canEnroll"`
}

func (s *server) profileTreeEnrollment(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	ctx, cancel := context.WithTimeout(r.Context(), 2*time.Second)
	defer cancel()
	who, err := s.actor(r.WithContext(ctx))
	if err != nil {
		return err
	}
	if err = connectionOwner(r, who); err != nil {
		return err
	}
	change := r.Method == http.MethodPut
	var body struct {
		Active   *bool  `json:"active"`
		Revision *int64 `json:"expectedRevision"`
		Policy   *int   `json:"policyVersion"`
	}
	if change {
		if err = decode(w, r, &body); err != nil {
			return err
		}
		if body.Active == nil || body.Revision == nil || *body.Revision < 0 || body.Policy == nil || *body.Policy != 1 {
			return fail(400, "Review the current Tree options.")
		}
	}
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: !change})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, who); err != nil {
		return err
	}
	var installed bool
	if err = tx.QueryRowContext(ctx, `SELECT to_regclass('profile_tree_v1.consent') IS NOT NULL`).Scan(&installed); err != nil {
		return err
	}
	result := profileTreeConsent{Policy: 1}
	if !installed {
		if change && *body.Active {
			return fail(404, "Tree unavailable.")
		}
		if err = tx.Commit(); err != nil {
			return err
		}
		respond(w, 200, result)
		return nil
	}
	// Serialize both first enrollment and withdrawal against the canonical account and erasure.
	if change {
		var found string
		err = tx.QueryRowContext(ctx, `SELECT id FROM accounts WHERE id=$1 AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests WHERE owner_id=$1 AND processing_started_at IS NOT NULL) FOR UPDATE`, who).Scan(&found)
		if errors.Is(err, sql.ErrNoRows) {
			return fail(404, "Tree unavailable.")
		}
		if err != nil {
			return err
		}
		err = tx.QueryRowContext(ctx, `SELECT account_id FROM sessions WHERE token_hash=$1 AND account_id=$2 AND revoked_at IS NULL AND expires_at>clock_timestamp() FOR SHARE`, hashToken(bearer(r)), who).Scan(&found)
		if errors.Is(err, sql.ErrNoRows) {
			return fail(401, "Sign in again.")
		}
		if err != nil {
			return err
		}
	}
	// Consent withdrawal must remain possible when process or database serving switches are off.
	// No read creates even a tombstone; old clients' requests are never enrollments.
	var day int
	if s.profileTreeEnabled {
		const q = `SELECT c.enabled AND p.day IS NOT NULL,profile_tree_v1.today() FROM profile_tree_v1.clock c
   LEFT JOIN profile_tree_v1.phenology p ON p.day=profile_tree_v1.today() WHERE c.singleton AND c.contract=1`
		stmt := q
		if change && *body.Active {
			stmt += " FOR SHARE OF c"
		}
		if err = tx.QueryRowContext(ctx, stmt).Scan(&result.Available, &day); err != nil {
			return err
		}
	}
	err = tx.QueryRowContext(ctx, `SELECT active,revision FROM profile_tree_v1.consent WHERE owner=$1`, who).Scan(&result.Active, &result.Revision)
	if err != nil && !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	if change {
		if result.Revision != *body.Revision {
			return fail(409, "Tree preferences changed. Refresh first.")
		}
		if *body.Active && !result.Available {
			return fail(404, "Tree unavailable.")
		}
		if result.Active != *body.Active {
			if result.Revision >= 1<<62 {
				return fail(409, "Tree consent revision unavailable.")
			}
			result.Revision++
			result.Active = *body.Active
			_, err = tx.ExecContext(ctx, `INSERT INTO profile_tree_v1.consent(owner,revision,active,render_nonce)
    VALUES($1,$2,$3,CASE WHEN $3 THEN profile_tree_v1.random_material() END)
    ON CONFLICT(owner) DO UPDATE SET revision=excluded.revision,active=excluded.active,render_nonce=excluded.render_nonce`, who, result.Revision, result.Active)
			if err != nil {
				return err
			}
			if result.Active {
				_, err = tx.ExecContext(ctx, `INSERT INTO profile_tree_v1.stream(owner,planted,due_day,gate_at_planting) SELECT $1,$2,$2,gate_generation FROM profile_tree_v1.clock WHERE singleton AND enabled`, who, day)
			} else {
				_, err = tx.ExecContext(ctx, `DELETE FROM profile_tree_v1.stream WHERE owner=$1`, who)
			}
			if err != nil {
				return err
			}
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, result)
	return nil
}

// The feature clock is global/user-location independent. Advance at most one already ended UTC
// date per statement; no missing calendar cell is invented. No transaction holds an exclusive
// clock lock while growing a plant. A disabled data switch returns before selecting owners.
func profileTreeTick(ctx context.Context, db *sql.DB) (int, error) {
	ready, err := profileTreeSchemaReady(ctx, db)
	if err != nil {
		return 0, err
	}
	if !ready {
		return 0, errors.New("Tree contract unavailable; no growth was advanced")
	}
	for i := 0; i < 14; i++ {
		res, err := db.ExecContext(ctx, `UPDATE profile_tree_v1.clock c SET open_day=open_day+1 WHERE singleton AND enabled AND open_day<profile_tree_v1.today()
   AND EXISTS(SELECT 1 FROM profile_tree_v1.phenology WHERE day=c.open_day) AND EXISTS(SELECT 1 FROM profile_tree_v1.phenology WHERE day=c.open_day+1)`)
		if err != nil {
			return 0, err
		}
		n, err := res.RowsAffected()
		if err != nil {
			return 0, err
		}
		if n == 0 {
			break
		}
	}
	n := 0
	for ; n < 8; n++ {
		var owner string
		// SKIP LOCKED/lease allow several instances without charging a day twice. Errors acquire
		// a one-minute circuit breaker for this stream only, so another tree is not starved.
		err := db.QueryRowContext(ctx, `WITH next AS MATERIALIZED(SELECT s.owner FROM profile_tree_v1.stream s,profile_tree_v1.clock c
    WHERE c.singleton AND c.enabled AND s.due_day<c.open_day AND s.retry_after<=clock_timestamp()
    ORDER BY s.due_day,s.owner COLLATE "C" LIMIT 1 FOR NO KEY UPDATE OF s SKIP LOCKED)
    UPDATE profile_tree_v1.stream s SET retry_after=clock_timestamp()+interval '1 minute' FROM next
    WHERE s.owner=next.owner RETURNING s.owner`).Scan(&owner)
		if errors.Is(err, sql.ErrNoRows) {
			break
		}
		if err != nil {
			return n, err
		}
		if _, _, err = profileTreeAdvance(ctx, db, owner, 8, false); err != nil {
			if ctx.Err() != nil {
				return n, ctx.Err()
			}
			if !errors.Is(err, sql.ErrNoRows) {
				return n, errors.New("profile Tree checkpoint unavailable; work remains queued")
			}
		}
	}
	return n, nil
}
func (s *server) runProfileTreeWorker(parent context.Context) {
	timer := time.NewTimer(0)
	defer timer.Stop()
	for {
		select {
		case <-parent.Done():
			return
		case <-timer.C:
			ctx, cancel := context.WithTimeout(parent, 4*time.Second)
			_, err := profileTreeTick(ctx, s.db)
			cancel()
			if err != nil && parent.Err() == nil {
				log.Print("Profile Tree checkpoint pass deferred")
			}
			timer.Reset(15 * time.Second)
		}
	}
}
func runProfileTreeMaintenance(ctx context.Context, db *sql.DB, args []string, out io.Writer) error {
	return runProfileTreeMaintenanceInput(ctx, db, args, os.Stdin, out)
}
func runProfileTreeMaintenanceInput(ctx context.Context, db *sql.DB, args []string, in io.Reader, out io.Writer) error {
	if len(args) != 1 {
		return errors.New("expected status, tick, audit, repair, or phenology-audit")
	}
	ready, err := profileTreeSchemaReady(ctx, db)
	if err != nil {
		return errors.New("Tree schema inspection failed")
	}
	if args[0] == "status" {
		fmt.Fprintf(out, "schemaReady=%t\n", ready)
		return nil
	}
	if !ready || os.Getenv("ANUXEVE_PROFILE_TREE_V1") != "1" {
		return errors.New("profile Tree maintenance is disabled")
	}
	if args[0] == "tick" {
		n, err := profileTreeTick(ctx, db)
		if err != nil {
			return err
		}
		fmt.Fprintf(out, "batches=%d\n", n)
		return nil
	}
	if args[0] == "phenology-audit" && os.Getenv("ANUXEVE_PROFILE_TREE_PHENOLOGY_AUDIT") != "1" {
		return errors.New("private phenology audit is disabled")
	}
	if args[0] != "audit" && args[0] != "repair" && args[0] != "phenology-audit" {
		return errors.New("unknown Tree maintenance mode")
	}
	// An operator can point at one stream, but need not put the account id in command-line history.
	data, err := io.ReadAll(io.LimitReader(in, 258))
	who := strings.TrimSpace(string(data))
	if err != nil || len(data) > 257 || who == "" || len(who) > 256 || strings.ContainsAny(who, "\x00\r\n\t ") {
		return errors.New("expected one account identifier on stdin")
	}
	var enabled bool
	if err = db.QueryRowContext(ctx, "SELECT enabled FROM profile_tree_v1.clock WHERE singleton").Scan(&enabled); err != nil || !enabled {
		return errors.New("Tree permit is inactive")
	}
	if args[0] == "phenology-audit" {
		if _, err := profileTreePhenologyReview(ctx, db, who); err != nil {
			return errors.New("phenology could not be verified; no state was changed")
		}
		fmt.Fprintf(out, "phenologyVerified=true model=%d\n", treePhenologyVersion)
		return nil
	}
	if args[0] == "audit" {
		ok, err := profileTreeAudit(ctx, db, who)
		if err != nil || !ok {
			return errors.New("checkpoint could not be independently verified")
		}
		fmt.Fprintln(out, "verified=true")
		return nil
	}
	done, err := profileTreeRepair(ctx, db, who, 24)
	if err != nil {
		return errors.New("bounded checkpoint recovery failed")
	}
	fmt.Fprintf(out, "recovered=%t\n", done)
	return nil
}
