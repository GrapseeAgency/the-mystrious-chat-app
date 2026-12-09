package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"regexp"
	"time"
)

var updatesPublicationUUID = regexp.MustCompile("^[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$")

const updatesPublicationGuardSQL = `EXISTS(SELECT 1 FROM pg_trigger WHERE tgrelid=to_regclass('update_posts')
 AND tgname='update_guard_publication_decision' AND tgenabled IN ('O','A'))`

func updatesPublicationReady(ctx context.Context, db *sql.DB) bool {
	var ready bool
	return db.QueryRowContext(ctx, "SELECT to_regclass('update_publication_operations') IS NOT NULL AND "+updatesPublicationGuardSQL).Scan(&ready) == nil && ready
}

func updatesPublicationWritesAllowed(ctx context.Context, tx *sql.Tx, key string) error {
	if !updatesPublicationUUID.MatchString(key) {
		return nil
	}
	var installed, guard bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('update_publication_operations') IS NOT NULL,"+updatesPublicationGuardSQL).Scan(&installed, &guard); err != nil {
		return err
	}
	if installed && !guard {
		return fail(http.StatusServiceUnavailable, "Publication safety check unavailable.")
	}
	return nil
}

func eraseUpdatesPublicationDecisions(ctx context.Context, tx *sql.Tx, owner string) (bool, error) {
	var present bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('update_publication_operations') IS NOT NULL").Scan(&present); err != nil || !present {
		return false, err
	}
	// Called only by account erasure after sign-in and outstanding writes are fenced.
	if _, err := tx.ExecContext(ctx, `DELETE FROM update_publication_operations WHERE owner_id=$1 AND client_id IN
 (SELECT client_id FROM update_publication_operations WHERE owner_id=$1 ORDER BY client_id LIMIT 64 FOR UPDATE SKIP LOCKED)`, owner); err != nil {
		return false, err
	}
	var remaining bool
	err := tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM update_publication_operations WHERE owner_id=$1)", owner).Scan(&remaining)
	return remaining, err
}

// Read-only receipt checks are useful on older schemas, but cancellation must
// never say it succeeded unless this database actually fences late inserts.
func (s *server) updatesPublicationStatus(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	client := r.PathValue("client")
	cancelSend := r.Method == http.MethodPut
	if !clientIDRE.MatchString(client) || (cancelSend && !updatesPublicationUUID.MatchString(client)) {
		return fail(http.StatusBadRequest, "Invalid publication receipt.")
	}
	ctx, stop := context.WithTimeout(r.Context(), 2*time.Second)
	defer stop()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: !cancelSend})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if cancelSend {
		if err = lockAccounts(ctx, tx, owner); err != nil {
			return err
		}
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var posted, installed, guarded bool
	err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_posts WHERE author_id=$1 AND client_id=$2),
 to_regclass('update_publication_operations') IS NOT NULL,`+updatesPublicationGuardSQL, owner, client).Scan(&posted, &installed, &guarded)
	if err != nil {
		return err
	}
	state := "notObserved"
	if posted {
		state = "committed"
	} else if installed && updatesPublicationUUID.MatchString(client) {
		err = tx.QueryRowContext(ctx, `SELECT state FROM update_publication_operations WHERE owner_id=$1 AND client_id=$2`, owner, client).Scan(&state)
		if errors.Is(err, sql.ErrNoRows) {
			state = "notObserved"
		} else if err != nil {
			return err
		}
		if state == "cancelled" && !guarded {
			return fail(http.StatusServiceUnavailable, "Publication safety check unavailable.")
		}
	}
	if cancelSend && state == "notObserved" {
		if !installed || !guarded {
			return fail(http.StatusServiceUnavailable, "This gateway cannot safely cancel a pending publication.")
		}
		var atLimit bool
		err = tx.QueryRowContext(ctx, `SELECT count(*)>=20 FROM (SELECT 1 FROM update_publication_operations
 WHERE owner_id=$1 AND state='cancelled' AND settled_at>clock_timestamp()-interval '1 hour' LIMIT 20) bounded`, owner).Scan(&atLimit)
		if err != nil {
			return err
		}
		if atLimit {
			return fail(http.StatusTooManyRequests, "Too many publication cancellations. Try later.")
		}
		result, e := tx.ExecContext(ctx, `INSERT INTO update_publication_operations(owner_id,client_id,state)
 VALUES($1,$2,'cancelled') ON CONFLICT(owner_id,client_id) DO NOTHING`, owner, client)
		if e != nil {
			return e
		}
		count, e := result.RowsAffected()
		if e != nil {
			return e
		}
		if count == 1 {
			state = "cancelled"
		} else {
			err = tx.QueryRowContext(ctx, `SELECT state FROM update_publication_operations WHERE owner_id=$1 AND client_id=$2`, owner, client).Scan(&state)
			if err != nil {
				return err
			}
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	// No caption, audience, post ID or referenced identity, even after post deletion.
	respond(w, http.StatusOK, map[string]any{"viewerId": owner, "clientId": client, "state": state})
	return nil
}
