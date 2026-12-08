package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

// Keep the inspection and decision statements on the same bounded set. The
// exact ordered versions also detect removal of a pending report by erasure.
const updatesPendingReports = `SELECT report_version,reason,details,submitted_at
 FROM update_reports WHERE post_id=$1 AND reviewed_at IS NULL
 ORDER BY submitted_at,report_version LIMIT 50`

const updatesPendingSelection = `coalesce((SELECT string_agg(report_version::text,',' ORDER BY submitted_at,report_version)
 FROM (` + updatesPendingReports + `) pending),'-')`

// Operator-only entry point: there is no HTTP route for review or authority
// derived from a user-controlled author, account, or session field.
func runUpdatesModeration(ctx context.Context, db *sql.DB, args []string, out io.Writer) error {
	if len(args) == 0 {
		return errors.New("updates-moderation: pending [cursor] | inspect POST | decide POST DECISION_VERSION DECISION OPERATOR REASON | list-media | export-media")
	}
	if args[0] == "list-media" {
		return listUpdatesCaseMedia(ctx, db, args, out)
	}
	if args[0] == "export-media" {
		return exportUpdatesCaseMedia(ctx, db, args, out)
	}
	if oneOf(args[0], "pending-appeals", "inspect-appeal", "decide-appeal") {
		return runUpdatesAppeals(ctx, db, args, out)
	}
	enc := json.NewEncoder(out)
	switch args[0] {
	case "pending":
		if len(args) > 2 {
			return errors.New("invalid queue cursor")
		}
		var afterTime any
		var afterID string
		var legacy bool
		if len(args) == 2 {
			stamp, id, hasTime := strings.Cut(args[1], "|")
			if hasTime {
				at, err := time.Parse(time.RFC3339Nano, stamp)
				if err != nil || !nativeCursorID.MatchString(id) {
					return errors.New("invalid queue cursor")
				}
				afterTime, afterID = at, id
			} else {
				if !nativeCursorID.MatchString(stamp) {
					return errors.New("invalid queue cursor")
				}
				legacy, afterID = true, stamp
			}
		}
		// Prioritize the oldest open report on each post. Only count reports
		// for the selected page, not for every post in the pending queue.
		query := `WITH firsts AS MATERIALIZED (
 SELECT r.post_id,r.submitted_at
 FROM update_reports r WHERE r.reviewed_at IS NULL
  AND ($1::timestamptz IS NULL OR (r.submitted_at,r.post_id COLLATE "C")>($1,$2::text COLLATE "C"))
  AND NOT EXISTS (
   SELECT 1 FROM update_reports older WHERE older.post_id=r.post_id AND older.reviewed_at IS NULL
    AND (older.submitted_at,older.report_version)<(r.submitted_at,r.report_version)
  )
 ORDER BY r.submitted_at,r.post_id COLLATE "C" LIMIT 51
 )
 SELECT f.post_id,q.total,f.submitted_at,q.latest,p.held_at IS NOT NULL,p.deleted_at IS NOT NULL
 FROM firsts f JOIN update_posts p ON p.id=f.post_id
 CROSS JOIN LATERAL (
  SELECT count(*) AS total,max(r.submitted_at) AS latest FROM update_reports r
  WHERE r.post_id=f.post_id AND r.reviewed_at IS NULL
 ) q ORDER BY f.submitted_at,f.post_id COLLATE "C"`
		params := []any{afterTime, afterID}
		if legacy {
			// Finish any already-started old-style page sequence without
			// silently changing its sort order mid-session.
			query = `SELECT r.post_id,count(*),min(r.submitted_at),max(r.submitted_at),p.held_at IS NOT NULL,p.deleted_at IS NOT NULL
 FROM update_reports r JOIN update_posts p ON p.id=r.post_id
 WHERE r.reviewed_at IS NULL AND r.post_id COLLATE "C">$1 COLLATE "C"
 GROUP BY r.post_id,p.held_at,p.deleted_at ORDER BY r.post_id COLLATE "C" LIMIT 51`
			params = []any{afterID}
		}
		rows, err := db.QueryContext(ctx, query, params...)
		if err != nil {
			return errors.New("could not read Updates moderation queue")
		}
		defer rows.Close()
		entries := make([]map[string]any, 0, 50)
		var next, lastID string
		var lastFirst time.Time
		for rows.Next() {
			if len(entries) == 50 {
				next = lastID
				if !legacy {
					next = lastFirst.UTC().Format(time.RFC3339Nano) + "|" + lastID
				}
				break
			}
			var id string
			var count int
			var first, last time.Time
			var held, deleted bool
			if err = rows.Scan(&id, &count, &first, &last, &held, &deleted); err != nil {
				return errors.New("invalid Updates moderation queue row")
			}
			entries = append(entries, map[string]any{"postId": id, "pendingReports": count, "firstReportAt": first,
				"latestReportAt": last, "held": held, "deleted": deleted})
			lastFirst, lastID = first, id
		}
		if rows.Err() != nil {
			return errors.New("could not finish reading Updates moderation queue")
		}
		return enc.Encode(map[string]any{"items": entries, "next": next})
	case "inspect":
		if len(args) != 2 || !nativeCursorID.MatchString(args[1]) {
			return errors.New("invalid moderation target")
		}
		var raw json.RawMessage
		err := db.QueryRowContext(ctx, `SELECT jsonb_build_object(
   'postId',p.id,'body',p.body,'kind',p.kind,'audience',p.audience,'deleted',p.deleted_at IS NOT NULL,'held',p.held_at IS NOT NULL,
   'reportVersion',coalesce((SELECT max(report_version)::text FROM update_reports WHERE post_id=p.id),'0'),
   'decisionVersion',concat(
    coalesce((SELECT max(report_version)::text FROM update_reports WHERE post_id=p.id),'0'),':',
    coalesce(to_jsonb(p)->>'edit_revision','0'),':',
    coalesce((SELECT max(id)::text FROM update_review_audit WHERE post_id=p.id),'0'),':',
    `+updatesPendingSelection+`),
   'reports',coalesce((SELECT jsonb_agg(jsonb_build_object('version',r.report_version::text,
     'reason',r.reason,'details',r.details,'submittedAt',r.submitted_at,'reviewedAt',NULL::timestamptz)
     ORDER BY r.submitted_at,r.report_version) FROM (`+updatesPendingReports+`) r),'[]'::jsonb),
   'hasMorePending',EXISTS(SELECT 1 FROM update_reports WHERE post_id=$1 AND reviewed_at IS NULL OFFSET 50),
   'recentReviewedReports',coalesce((SELECT jsonb_agg(jsonb_build_object('version',r.report_version::text,
     'reason',r.reason,'details',r.details,'submittedAt',r.submitted_at,'reviewedAt',r.reviewed_at)
     ORDER BY r.report_version DESC) FROM (SELECT report_version,reason,details,submitted_at,reviewed_at
      FROM update_reports WHERE post_id=$1 AND reviewed_at IS NOT NULL
      ORDER BY report_version DESC LIMIT 50) r),'[]'::jsonb))
   FROM update_posts p WHERE p.id=$1 AND EXISTS(SELECT 1 FROM update_reports WHERE post_id=p.id)`, args[1]).Scan(&raw)
		if errors.Is(err, sql.ErrNoRows) {
			return errors.New("updates report not found")
		}
		if err != nil {
			return errors.New("could not inspect Updates report")
		}
		return enc.Encode(raw)
	case "decide":
		if len(args) != 6 || !nativeCursorID.MatchString(args[1]) || !oneOf(args[3], "hold", "restore", "dismiss") {
			return errors.New("provide POST DECISION_VERSION hold|restore|dismiss OPERATOR REASON")
		}
		if len(args[2]) > 1100 {
			return errors.New("inspect the reported post before deciding")
		}
		version := strings.Split(args[2], ":")
		if len(version) != 4 {
			return errors.New("inspect the reported post before deciding")
		}
		wanted := [3]int64{}
		for i, part := range version[:3] {
			value, err := strconv.ParseInt(part, 10, 64)
			if err != nil || value < 0 || i == 0 && value < 1 {
				return errors.New("inspect the reported post before deciding")
			}
			wanted[i] = value
		}
		operator, reason := strings.TrimSpace(args[4]), strings.TrimSpace(args[5])
		if operator == "" || utf8.RuneCountInString(operator) > 128 || reason == "" || utf8.RuneCountInString(reason) > 500 {
			return errors.New("provide an operator and bounded review reason")
		}
		tx, err := db.BeginTx(ctx, nil)
		if err != nil {
			return errors.New("could not open Updates review")
		}
		defer tx.Rollback()
		var held, deleted bool
		err = tx.QueryRowContext(ctx, `SELECT held_at IS NOT NULL,deleted_at IS NOT NULL FROM update_posts WHERE id=$1 FOR UPDATE`, args[1]).Scan(&held, &deleted)
		if err != nil {
			return errors.New("reported post unavailable")
		}
		var actual [3]int64
		var inspected string
		if err = tx.QueryRowContext(ctx, `SELECT
  coalesce((SELECT max(report_version) FROM update_reports WHERE post_id=p.id),0),
  coalesce((to_jsonb(p)->>'edit_revision')::bigint,0),
  coalesce((SELECT max(id) FROM update_review_audit WHERE post_id=p.id),0),
  `+updatesPendingSelection+`
 FROM update_posts p WHERE p.id=$1`, args[1]).Scan(&actual[0], &actual[1], &actual[2], &inspected); err != nil {
			return errors.New("could not verify moderation decision version")
		}
		if actual != wanted || inspected != version[3] {
			return errors.New("reports, post text, or prior decisions changed; inspect the post again")
		}
		if args[3] != "restore" && inspected == "-" {
			return errors.New("no pending reports in the inspected batch")
		}
		switch args[3] {
		case "hold":
			if deleted {
				return errors.New("cannot hold a deleted post")
			}
			_, err = tx.ExecContext(ctx, `UPDATE update_posts SET held_at=coalesce(held_at,clock_timestamp()) WHERE id=$1`, args[1])
		case "restore":
			if deleted || !held {
				return errors.New("only a held, non-deleted post can be restored")
			}
			var hasAppeals bool
			if err = tx.QueryRowContext(ctx, `SELECT to_regclass('update_moderation_appeals') IS NOT NULL`).Scan(&hasAppeals); err != nil {
				return errors.New("could not verify appeal availability")
			}
			if hasAppeals {
				var pending bool
				if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_moderation_appeals
 WHERE post_id=$1 AND status='pending')`, args[1]).Scan(&pending); err != nil {
					return errors.New("could not check for a pending appeal")
				}
				if pending {
					return errors.New("resolve the pending appeal with decide-appeal")
				}
			}
			_, err = tx.ExecContext(ctx, `UPDATE update_posts SET held_at=NULL WHERE id=$1`, args[1])
		}
		if err != nil {
			return errors.New("could not change Updates moderation state")
		}
		closed := int64(0)
		if args[3] != "restore" {
			result, updateErr := tx.ExecContext(ctx, `UPDATE update_reports SET reviewed_at=clock_timestamp()
 WHERE post_id=$1 AND reviewed_at IS NULL
 AND report_version=ANY(string_to_array($2,',')::bigint[])`, args[1], inspected)
			if updateErr != nil {
				return errors.New("could not mark inspected reports reviewed")
			}
			closed, err = result.RowsAffected()
			if err != nil || closed != int64(strings.Count(inspected, ",")+1) {
				return errors.New("inspected reports changed; inspect the post again")
			}
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO update_review_audit(post_id,actor,database_role,decision,reason,latest_report)
   VALUES($1,$2,current_user,$3,$4,$5)`, args[1], operator, args[3], reason, strconv.FormatInt(wanted[0], 10)); err != nil {
			return errors.New("could not audit the Updates review")
		}
		if err = tx.Commit(); err != nil {
			return errors.New("Updates review not confirmed")
		}
		return enc.Encode(map[string]any{"postId": args[1], "decision": args[3], "reportVersion": strconv.FormatInt(wanted[0], 10), "decisionVersion": args[2], "reportsClosed": closed})
	}
	return errors.New("unknown Updates moderation command")
}
