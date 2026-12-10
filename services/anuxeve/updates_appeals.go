package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"strconv"
	"strings"
	"unicode/utf8"
)

// A repeated operator hold on an already-held post does not start another
// appeal window. The first hold after the last restoration identifies it.
const updatesActiveHold = `(
 SELECT min(a.id) FROM update_review_audit a
 WHERE a.post_id=p.id AND a.decision='hold' AND a.id>coalesce(
  (SELECT max(z.id) FROM update_review_audit z WHERE z.post_id=p.id AND z.decision='restore'),0)
)`

const updatesAppealProjection = `jsonb_build_object(
 'postId',p.id,'holdVersion',h.id::text,'held',coalesce(p.held_at IS NOT NULL AND h.id=` + updatesActiveHold + `,false),
 'status',coalesce(a.status,CASE WHEN p.held_at IS NOT NULL AND h.id=` + updatesActiveHold + ` THEN 'eligible' ELSE 'closed' END),
 'heldAt',h.reviewed_at,'submittedAt',a.submitted_at,'resolvedAt',a.resolved_at
)`

const updatesAppealTarget = ` FROM update_posts p
 JOIN update_review_audit h ON h.id=$3 AND h.post_id=p.id AND h.decision='hold'
 LEFT JOIN update_moderation_appeals a ON a.hold_id=h.id
 WHERE p.author_id=$1 AND p.id=$2 AND p.deleted_at IS NULL`

func updatesAppealsReady(ctx context.Context, db *sql.DB) bool {
	var ready bool
	return db.QueryRowContext(ctx, `SELECT to_regclass('update_moderation_appeals') IS NOT NULL
 AND EXISTS(SELECT 1 FROM pg_trigger WHERE tgrelid=to_regclass('update_posts')
  AND tgname='update_close_moderation_appeals' AND tgenabled IN ('O','A') AND NOT tgisinternal)`).Scan(&ready) == nil && ready
}

func (s *server) updatesModerationCases(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if r.URL.Query().Get("receipt") == "1" {
		return s.updatesAuthorCaseWindow(w, r, owner)
	}
	before, err := updatesBefore(r)
	if err != nil {
		return err
	}
	return s.updatesResponse(w, r, owner, `WITH pg AS (
 SELECT p.seq,`+updatesAppealProjection+` AS item FROM update_posts p
 JOIN update_review_audit h ON h.id=`+updatesActiveHold+`
 LEFT JOIN update_moderation_appeals a ON a.hold_id=h.id
 WHERE p.author_id=$1 AND p.deleted_at IS NULL AND p.held_at IS NOT NULL AND p.seq<$2
 ORDER BY p.seq DESC LIMIT 31
 ) SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC)
 FROM (SELECT * FROM pg ORDER BY seq DESC LIMIT 30) shown),'[]'::jsonb),
 'nextBefore',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT pg.seq::text FROM pg ORDER BY pg.seq DESC OFFSET 29 LIMIT 1) END)`, before)
}

func (s *server) updatesModerationAppeal(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	post := r.PathValue("post")
	hold, err := strconv.ParseInt(r.PathValue("hold"), 10, 64)
	if err != nil || hold < 1 || !nativeCursorID.MatchString(post) {
		return fail(404, "Appeal unavailable.")
	}
	projection, target := updatesAppealProjection, updatesAppealTarget
	if r.URL.Query().Get("receipt") == "1" {
		if strconv.FormatInt(hold, 10) != r.PathValue("hold") {
			return fail(404, "Appeal unavailable.")
		}
		projection = "jsonb_build_object('viewerId',$1::text,'item'," + updatesAppealProjection + ")"
		// Repeating a hold without an intervening restore is not a second author case.
		target += ` AND h.id=(SELECT min(ev.id) FROM update_review_audit ev WHERE ev.post_id=p.id AND ev.decision='hold'
          AND ev.id>coalesce((SELECT max(prior.id) FROM update_review_audit prior WHERE prior.post_id=p.id AND prior.decision='restore' AND prior.id<h.id),0))`
	}
	if r.Method == http.MethodGet {
		if r.URL.Query().Get("receipt") == "1" {
			return s.updatesTimedSurface(w, r, owner, "SELECT "+projection+target, post, hold)
		}
		return s.updatesResponse(w, r, owner, "SELECT "+projection+updatesAppealTarget, post, hold)
	}
	var in struct {
		Statement string `json:"statement"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	in.Statement = strings.TrimSpace(in.Statement)
	if n := utf8.RuneCountInString(in.Statement); n < 1 || n > 1000 || strings.ContainsRune(in.Statement, 0) {
		return fail(400, "Provide an appeal statement of 1 to 1000 characters.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var found string
	err = tx.QueryRowContext(ctx, `SELECT p.id FROM update_posts p
 WHERE p.id=$1 AND p.author_id=$2 AND p.deleted_at IS NULL FOR UPDATE`, post, owner).Scan(&found)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Appeal unavailable.")
	}
	if err != nil {
		return err
	}
	var previously string
	err = tx.QueryRowContext(ctx, `SELECT statement FROM update_moderation_appeals WHERE hold_id=$1 AND post_id=$2`, hold, post).Scan(&previously)
	if err != nil && !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	if err == nil {
		if previously != in.Statement {
			return fail(409, "An appeal has already been submitted for this hold.")
		}
	} else {
		result, err := tx.ExecContext(ctx, `INSERT INTO update_moderation_appeals(hold_id,post_id,statement)
 SELECT $3,p.id,$4 FROM update_posts p
 WHERE p.id=$2 AND p.author_id=$1 AND p.held_at IS NOT NULL AND $3=`+updatesActiveHold, owner, post, hold, in.Statement)
		if err != nil {
			return err
		}
		n, err := result.RowsAffected()
		if err != nil {
			return err
		}
		if n != 1 {
			return fail(409, "This moderation hold no longer accepts an appeal.")
		}
	}
	var raw json.RawMessage
	if err = tx.QueryRowContext(ctx, "SELECT "+projection+target, owner, post, hold).Scan(&raw); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, raw)
	return nil
}

func runUpdatesAppeals(ctx context.Context, db *sql.DB, args []string, out io.Writer) error {
	if !updatesAppealsReady(ctx, db) {
		return errors.New("Updates appeal schema is unavailable")
	}
	enc := json.NewEncoder(out)
	if args[0] == "pending-appeals" {
		after := int64(0)
		if len(args) == 2 {
			var err error
			after, err = strconv.ParseInt(args[1], 10, 64)
			if err != nil || after < 1 {
				return errors.New("invalid appeal cursor")
			}
		} else if len(args) != 1 {
			return errors.New("provide pending-appeals [after-hold-version]")
		}
		var raw json.RawMessage
		err := db.QueryRowContext(ctx, `WITH pg AS (
 SELECT a.hold_id,jsonb_build_object('holdVersion',a.hold_id::text,'postId',a.post_id,'submittedAt',a.submitted_at) item
 FROM update_moderation_appeals a JOIN update_posts p ON p.id=a.post_id
 WHERE a.status='pending' AND a.hold_id>$1 AND p.held_at IS NOT NULL AND p.deleted_at IS NULL
 ORDER BY a.hold_id LIMIT 51
 ) SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY hold_id)
 FROM (SELECT * FROM pg ORDER BY hold_id LIMIT 50) shown),'[]'::jsonb),
 'next',CASE WHEN (SELECT count(*) FROM pg)>50 THEN (SELECT hold_id::text FROM pg ORDER BY hold_id OFFSET 49 LIMIT 1) END)`, after).Scan(&raw)
		if err != nil {
			return errors.New("could not read the Updates appeal queue")
		}
		return enc.Encode(raw)
	}
	if len(args) < 2 {
		return errors.New("provide an appeal hold version")
	}
	hold, err := strconv.ParseInt(args[1], 10, 64)
	if err != nil || hold < 1 {
		return errors.New("invalid appeal hold version")
	}
	if args[0] == "inspect-appeal" {
		if len(args) != 2 {
			return errors.New("provide inspect-appeal HOLD_VERSION")
		}
		var raw json.RawMessage
		err := db.QueryRowContext(ctx, `SELECT jsonb_build_object(
 'postId',p.id,'body',p.body,'kind',p.kind,'audience',p.audience,'holdVersion',a.hold_id::text,
 'holdReason',h.reason,'statement',a.statement,'submittedAt',a.submitted_at,'status',a.status,
 'reportVersion',(SELECT coalesce(max(r.report_version),0)::text FROM update_reports r WHERE r.post_id=p.id))
 FROM update_moderation_appeals a JOIN update_posts p ON p.id=a.post_id
 JOIN update_review_audit h ON h.id=a.hold_id AND h.post_id=a.post_id AND h.decision='hold'
 WHERE a.hold_id=$1 AND p.deleted_at IS NULL`, hold).Scan(&raw)
		if err != nil {
			return errors.New("Updates appeal unavailable")
		}
		return enc.Encode(raw)
	}
	if len(args) != 6 || !oneOf(args[3], "accept", "deny") {
		return errors.New("provide decide-appeal HOLD_VERSION REPORT_VERSION accept|deny OPERATOR REASON")
	}
	expected, err := strconv.ParseInt(args[2], 10, 64)
	if err != nil || expected < 0 {
		return errors.New("inspect the appeal before deciding")
	}
	operator, reason := strings.TrimSpace(args[4]), strings.TrimSpace(args[5])
	if operator == "" || utf8.RuneCountInString(operator) > 128 || reason == "" || utf8.RuneCountInString(reason) > 500 ||
		strings.ContainsRune(operator, 0) || strings.ContainsRune(reason, 0) {
		return errors.New("provide an operator and bounded review reason")
	}
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		return errors.New("could not open Updates appeal review")
	}
	defer tx.Rollback()
	var post string
	err = tx.QueryRowContext(ctx, `SELECT p.id FROM update_posts p JOIN update_moderation_appeals a ON a.post_id=p.id
 WHERE a.hold_id=$1 AND p.deleted_at IS NULL AND p.held_at IS NOT NULL FOR UPDATE OF p`, hold).Scan(&post)
	if err != nil {
		return errors.New("Updates appeal unavailable")
	}
	var active, reports int64
	var state string
	err = tx.QueryRowContext(ctx, `SELECT coalesce(`+updatesActiveHold+`,0),a.status,
 (SELECT coalesce(max(r.report_version),0) FROM update_reports r WHERE r.post_id=p.id)
 FROM update_posts p JOIN update_moderation_appeals a ON a.post_id=p.id AND a.hold_id=$2 WHERE p.id=$1`, post, hold).Scan(&active, &state, &reports)
	if err != nil || active != hold || state != "pending" || reports != expected {
		return errors.New("appeal or reports changed; inspect again")
	}
	status := "denied"
	if args[3] == "accept" {
		status = "accepted"
	}
	if _, err = tx.ExecContext(ctx, `UPDATE update_moderation_appeals SET status=$2,resolved_at=clock_timestamp(),
 resolved_actor=$3,resolved_role=current_user,resolution_reason=$4 WHERE hold_id=$1`, hold, status, operator, reason); err != nil {
		return errors.New("could not record the appeal decision")
	}
	if status == "accepted" {
		if _, err = tx.ExecContext(ctx, "UPDATE update_posts SET held_at=NULL WHERE id=$1", post); err != nil {
			return errors.New("could not release the moderation hold")
		}
		// An appeal decides the hold, not uninspected individual reports.
		if _, err = tx.ExecContext(ctx, `INSERT INTO update_review_audit(post_id,actor,database_role,decision,reason,latest_report)
 VALUES($1,$2,current_user,'restore',$3,$4)`, post, operator, reason, args[2]); err != nil {
			return errors.New("could not audit the restored post")
		}
	}
	if err = tx.Commit(); err != nil {
		return errors.New("appeal decision not confirmed")
	}
	return enc.Encode(map[string]any{"postId": post, "holdVersion": args[1], "status": status})
}
