package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
)

// A general feed report keeps its prior contract. Discussion reports additionally
// carry the exact immutable parent. Recovering the reporter's own acknowledgement
// never requires or returns the underlying content after withdrawal.
type updatesReportTarget struct{ post, root string }

func (t updatesReportTarget) previous(ctx context.Context, tx *sql.Tx, viewer string) (reason, details string, err error) {
	if t.root == "" {
		err = tx.QueryRowContext(ctx, "SELECT reason,details FROM update_reports WHERE reporter_id=$1 AND post_id=$2", viewer, t.post).Scan(&reason, &details)
	} else {
		err = tx.QueryRowContext(ctx, `SELECT r.reason,r.details FROM update_reports r JOIN update_posts p ON p.id=r.post_id
          WHERE r.reporter_id=$1 AND r.post_id=$2 AND p.kind='reply' AND p.parent_id=$3`, viewer, t.post, t.root).Scan(&reason, &details)
	}
	return
}

func (t updatesReportTarget) checkNew(ctx context.Context, tx *sql.Tx, viewer string) error {
	var allowed bool
	if t.root == "" {
		var id string
		if err := tx.QueryRowContext(ctx, "SELECT id FROM update_posts WHERE id=$1 FOR SHARE", t.post).Scan(&id); errors.Is(err, sql.ErrNoRows) {
			return fail(404, "Update unavailable.")
		} else if err != nil {
			return err
		}
		if err := tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_posts p WHERE p.id=$2 AND p.author_id<>$1 AND `+updatesReadable+`)`, viewer, t.post).Scan(&allowed); err != nil {
			return err
		}
	} else {
		// Use deterministic row order and a fresh statement snapshot after lock waits.
		// Both sides must still be readable under the actual discussion rules.
		var count int
		if err := tx.QueryRowContext(ctx, `SELECT count(*) FROM (SELECT id FROM update_posts
          WHERE id IN ($1,$2) ORDER BY id FOR SHARE) AS locked`, t.root, t.post).Scan(&count); err != nil {
			return err
		}
		if count != 2 {
			return fail(404, "Reply unavailable.")
		}
		if err := tx.QueryRowContext(ctx, `WITH root AS MATERIALIZED (
          SELECT p.id FROM update_posts p WHERE p.id=$3 AND p.kind IN ('post','quote') AND `+updatesFeedEligible+`
        ) SELECT EXISTS(SELECT 1 FROM update_posts p JOIN root ON root.id=p.parent_id
          WHERE p.id=$2 AND p.kind='reply' AND p.author_id<>$1 AND `+updatesFeedEligible+`)`, viewer, t.post, t.root).Scan(&allowed); err != nil {
			return err
		}
	}
	if !allowed {
		return fail(http.StatusNotFound, "Update unavailable.")
	}
	return nil
}

func (t updatesReportTarget) ack(w http.ResponseWriter, r *http.Request, viewer string) {
	receipt := map[string]any{"received": true}
	if r.URL.Query().Get("receipt") == "1" {
		receipt["viewerId"] = viewer
		receipt["postId"] = t.post
		if t.root != "" {
			receipt["rootId"] = t.root
		}
	}
	respond(w, http.StatusAccepted, receipt)
}
