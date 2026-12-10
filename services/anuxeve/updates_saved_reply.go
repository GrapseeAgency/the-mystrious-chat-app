package main

import (
	"context"
	"net/http"
	"time"
)

// A deliberately opened Saved conversation still checks the thread's regular
// eligibility. A private bookmark is not permission to show a blocked, muted,
// hidden, restricted, held or deleted parent or child in a discussion.
const updatesSavedReplyRoot = `WITH root AS MATERIALIZED (
 SELECT p.id,` + updatesDiscussionHeader + ` AS header FROM update_posts p JOIN accounts a ON a.id=p.author_id
 WHERE p.id=$2 AND p.kind IN ('post','quote') AND ` + updatesFeedEligible + `
)`

func (s *server) updatesSavedReply(w http.ResponseWriter, r *http.Request) (result error) {
	viewer, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	root, child := r.PathValue("root"), r.PathValue("post")
	if !nativeCursorID.MatchString(root) || !nativeCursorID.MatchString(child) || root == child {
		return fail(404, "Saved discussion unavailable.")
	}
	if r.Method == http.MethodGet {
		return s.updatesTimedSurface(w, r, viewer, updatesSavedReplyRoot+`
        SELECT jsonb_build_object('viewerId',$1::text,'rootId',$2::text,'replyId',$3::text,'parent',root.header,'reply',`+updatesProjection+`)
        FROM root JOIN update_posts p ON p.parent_id=root.id JOIN accounts a ON a.id=p.author_id
        JOIN update_signals b ON b.viewer_id=$1 AND b.post_id=p.id AND b.kind='save'
        WHERE p.id=$3 AND p.kind='reply' AND `+updatesFeedEligible, root, child)
	}
	var in struct {
		Enabled *bool `json:"enabled"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Enabled == nil {
		return fail(400, "Choose whether to save the reply.")
	}
	ctx, cancel := context.WithTimeout(r.Context(), 2*time.Second)
	defer cancel()
	defer func() {
		if updatesProjectionTimedOut(r.Context(), ctx, result) {
			result = updatesFeedBusy(w)
		}
	}()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, viewer); err != nil {
		return err
	}
	// The established report/create paths acquire these post locks in the same
	// deterministic order. Recheck the session and read eligibility after waits.
	var n int
	if err = tx.QueryRowContext(ctx, `SELECT count(*) FROM (SELECT id FROM update_posts
        WHERE id IN ($1,$2) ORDER BY id FOR SHARE) AS locked`, root, child).Scan(&n); err != nil {
		return err
	}
	if n != 2 {
		return fail(404, "Saved discussion unavailable.")
	}
	if err = validSession(ctx, tx, r, viewer); err != nil {
		return err
	}
	var eligible, retained bool
	if err = tx.QueryRowContext(ctx, updatesSavedReplyRoot+` SELECT EXISTS(
       SELECT 1 FROM root JOIN update_posts p ON p.parent_id=root.id
       WHERE p.id=$3 AND p.kind='reply' AND `+updatesFeedEligible+`),
       EXISTS(SELECT 1 FROM update_signals b JOIN update_posts c ON c.id=b.post_id
         WHERE b.viewer_id=$1 AND b.kind='save' AND b.post_id=$3 AND c.kind='reply' AND c.parent_id=$2)`, viewer, root, child).Scan(&eligible, &retained); err != nil {
		return err
	}
	if !eligible && (*in.Enabled || !retained) {
		return fail(404, "Saved discussion unavailable.")
	}
	if *in.Enabled {
		// Explicit discussion/library bookkeeping, not a ranked exposure or a new
		// learning signal. Retried saves preserve any prior record as it was.
		_, err = tx.ExecContext(ctx, `INSERT INTO update_signals(viewer_id,post_id,kind,learning_eligible)
         VALUES($1,$2,'save',false) ON CONFLICT DO NOTHING`, viewer, child)
	} else {
		_, err = tx.ExecContext(ctx, "DELETE FROM update_signals WHERE viewer_id=$1 AND post_id=$2 AND kind='save'", viewer, child)
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"viewerId": viewer, "rootId": root, "replyId": child, "saved": *in.Enabled})
	return nil
}
