package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"time"
)

// The source policy is separate from Tree enrollment. A saved choice applies only to this
// exact enrollment; deleting the stream also deletes its source revision and private journal.
type treePostSourceState struct {
	Active             bool  `json:"active"`
	Revision           int64 `json:"revision"`
	EnrollmentRevision int64 `json:"enrollmentRevision"`
	Policy             int   `json:"policyVersion"`
	Available          bool  `json:"canEnable"`
}

func treePostSourceReady(ctx context.Context, tx *sql.Tx) (bool, error) {
	if ready, err := profileTreeSchemaReady(ctx, tx); err != nil || !ready {
		return false, err
	}
	const query = `SELECT to_regclass('profile_tree_v1.post_permit') IS NOT NULL
 AND EXISTS(SELECT 1 FROM pg_catalog.pg_constraint WHERE contype='f' AND confdeltype='c' AND convalidated
   AND conrelid=to_regclass('profile_tree_v1.post_source') AND confrelid=to_regclass('profile_tree_v1.stream'))
 AND NOT EXISTS(SELECT 1 FROM (VALUES
 ('public.update_posts','profile_tree_post','capture_post',true),
 ('profile_tree_v1.checkpoint','profile_tree_post_checkpoint','require_post_reader',false),
 ('profile_tree_v1.rebuild','profile_tree_post_rebuild','require_post_reader',false)) n(tbl,trig,fn,deferred)
 WHERE NOT EXISTS(SELECT 1 FROM pg_catalog.pg_trigger t WHERE t.tgrelid=to_regclass(n.tbl) AND t.tgname=n.trig
 AND t.tgenabled IN('O','A') AND NOT t.tgisinternal AND t.tgfoid=to_regprocedure('profile_tree_v1.'||n.fn||'()')
 AND (NOT n.deferred OR t.tgdeferrable AND t.tginitdeferred)))`
	var ok bool
	err := tx.QueryRowContext(ctx, query).Scan(&ok)
	return ok, err
}

func (s *server) profileTreePostSource(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	ctx, cancel := context.WithTimeout(r.Context(), 2*time.Second)
	defer cancel()
	owner, err := s.actor(r.WithContext(ctx))
	if err != nil {
		return err
	}
	if err = connectionOwner(r, owner); err != nil {
		return err
	}
	change := r.Method == http.MethodPut
	var body struct {
		Active     *bool  `json:"active"`
		Revision   *int64 `json:"expectedRevision"`
		Enrollment *int64 `json:"expectedEnrollmentRevision"`
		Policy     *int   `json:"policyVersion"`
	}
	if change {
		if err = decode(w, r, &body); err != nil {
			return err
		}
		if body.Active == nil || body.Revision == nil || *body.Revision < 0 || body.Enrollment == nil || *body.Enrollment < 0 || body.Policy == nil || *body.Policy != 1 {
			return fail(400, "Review the Updates source options.")
		}
	}
	opts := &sql.TxOptions{}
	if !change {
		opts.ReadOnly = true
		opts.Isolation = sql.LevelRepeatableRead
	}
	tx, err := s.db.BeginTx(ctx, opts)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if change {
		if err = lockAccounts(ctx, tx, owner); err != nil {
			return err
		}
		var signed string
		err = tx.QueryRowContext(ctx, `SELECT account_id FROM sessions WHERE account_id=$1 AND token_hash=$2 AND revoked_at IS NULL
 AND expires_at>clock_timestamp() FOR SHARE`, owner, hashToken(bearer(r))).Scan(&signed)
		if errors.Is(err, sql.ErrNoRows) {
			return fail(401, "Sign in again.")
		}
		if err != nil {
			return err
		}
	} else if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var installed bool
	if err = tx.QueryRowContext(ctx, "SELECT to_regclass('profile_tree_v1.post_source') IS NOT NULL").Scan(&installed); err != nil {
		return err
	}
	out := treePostSourceState{Policy: 1}
	if installed {
		var enrolled bool
		err = tx.QueryRowContext(ctx, `SELECT c.active,c.revision,coalesce(p.active,false),coalesce(p.revision,0)
 FROM profile_tree_v1.consent c LEFT JOIN profile_tree_v1.post_source p USING(owner)
 WHERE c.owner=$1 AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests WHERE owner_id=$1 AND processing_started_at IS NOT NULL)`, owner).
			Scan(&enrolled, &out.EnrollmentRevision, &out.Active, &out.Revision)
		if err != nil && !errors.Is(err, sql.ErrNoRows) {
			return err
		}
		if enrolled && s.profileTreeEnabled && s.updatesEnabled && (!change || *body.Active) {
			ok, e := treePostSourceReady(ctx, tx)
			if e != nil {
				return e
			}
			if ok {
				q := `SELECT c.enabled AND p.enabled FROM profile_tree_v1.clock c,profile_tree_v1.post_permit p WHERE c.singleton AND c.contract=1 AND p.singleton`
				if change && *body.Active {
					q += " FOR SHARE OF c,p"
				}
				if err = tx.QueryRowContext(ctx, q).Scan(&out.Available); err != nil && !errors.Is(err, sql.ErrNoRows) {
					return err
				}
			}
		}
	}
	if change {
		if out.Revision != *body.Revision || out.EnrollmentRevision != *body.Enrollment {
			return fail(409, "Tree source or enrollment changed. Refresh first.")
		}
		if *body.Active && !out.Available {
			return fail(404, "Updates source unavailable.")
		}
		if out.Active != *body.Active {
			if out.Revision >= 1<<62 {
				return fail(409, "Source revision unavailable.")
			}
			out.Revision++
			out.Active = *body.Active
			_, err = tx.ExecContext(ctx, `INSERT INTO profile_tree_v1.post_source(owner,revision,active) VALUES($1,$2,$3)
 ON CONFLICT(owner) DO UPDATE SET revision=excluded.revision,active=excluded.active`, owner, out.Revision, out.Active)
			if err != nil {
				return err
			}
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, out)
	return nil
}
