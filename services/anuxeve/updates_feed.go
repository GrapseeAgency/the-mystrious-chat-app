package main

import (
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"
)

const updatesFeedProjection = updatesProjection + ` || jsonb_build_object(
 'followedReply',(SELECT jsonb_build_object('id',preview.id,'body',left(preview.body,240),
   'hasMoreText',char_length(preview.body)>240,'authorId',preview.author_id,'name',preview.name,
   'avatar',preview.avatar,'color',preview.color,
   'mediaCount',(SELECT count(*) FROM update_media rm WHERE rm.post_id=preview.id))
  FROM LATERAL (
   SELECT rp.id,rp.body,rp.author_id,ra.name,ra.color,
    CASE WHEN ra.avatar_path ~ '^/api/uploads/[A-Za-z0-9_-]{1,96}[.](jpg|png|webp) THEN ra.avatar_path END AS avatar
   FROM update_posts rp JOIN update_follows rf ON rf.viewer_id=$1 AND rf.author_id=rp.author_id
   JOIN accounts ra ON ra.id=rp.author_id WHERE rp.parent_id=p.id AND update_visible($1,rp.id)
    AND NOT EXISTS(SELECT 1 FROM update_mutes rm WHERE rm.viewer_id=$1 AND rm.author_id=rp.author_id)
    AND NOT EXISTS(SELECT 1 FROM update_signals rs WHERE rs.viewer_id=$1 AND rs.post_id=rp.id AND rs.kind IN ('hide','not-interested'))
   ORDER BY rp.seq DESC LIMIT 1
  ) preview))`

const updatesFollowingEligible = `p.kind<>'reply' AND (p.author_id=$1 OR EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=p.author_id)) AND ` + updatesFeedEligible

func (s *server) updatesFeed(w http.ResponseWriter, r *http.Request) (result error) {
	begin := time.Now()
	mode := r.URL.Query().Get("mode")
	defer func() {
		s.updatesTelemetry.feed(mode, w.Header().Get("X-Anuxeve-Feed-Snapshot") == "reused", result, time.Since(begin))
	}()

	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if mode == "following" || mode == "saved" {
		predicate := updatesFollowingEligible
		if mode == "saved" {
			predicate = `EXISTS(SELECT 1 FROM update_signals f WHERE f.viewer_id=$1 AND f.post_id=p.id AND f.kind='save') AND ` + updatesReadable
		}
		if r.URL.Query().Has("anchor") {
			anchor := r.URL.Query().Get("anchor")
			if !nativeCursorID.MatchString(anchor) || r.URL.Query().Has("before") ||
				r.URL.Query().Has("snapshot") || r.URL.Query().Has("after") {
				return fail(400, "Choose an update anchor without a page cursor.")
			}
			return s.updatesChronologicalAnchor(w, r, owner, mode, anchor, predicate)
		}
		before, err := updatesBefore(r)
		if err != nil {
			return err
		}
		return s.updatesTimedSurface(w, r, owner, `WITH pg AS (
   SELECT p.seq,`+updatesFeedProjection+` AS item FROM update_posts p JOIN accounts a ON a.id=p.author_id
   WHERE p.seq<$2 AND `+predicate+` ORDER BY p.seq DESC LIMIT 31
  ) SELECT jsonb_build_object('mode',$3::text,'items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM
   (SELECT * FROM pg ORDER BY seq DESC LIMIT 30) visible),'[]'::jsonb),
   'nextBefore',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT seq::text FROM pg ORDER BY seq DESC OFFSET 29 LIMIT 1) END)`, before, mode)
	}
	if mode != "" && mode != "for-you" {
		return fail(400, "Unknown feed mode.")
	}
	id := r.URL.Query().Get("snapshot")
	if r.URL.Query().Has("anchor") {
		anchor := r.URL.Query().Get("anchor")
		if !nativeCursorID.MatchString(anchor) || !nativeCursorID.MatchString(id) ||
			r.URL.Query().Has("after") || r.URL.Query().Has("before") {
			return fail(400, "Choose an update anchor and its snapshot without a page cursor.")
		}
		return s.updatesRankedAnchor(w, r, owner, id, anchor)
	}
	var after int64
	projectionBudget := 850 * time.Millisecond
	reused := false
	if id != "" {
		if !nativeCursorID.MatchString(id) {
			return fail(400, "Invalid feed snapshot.")
		}
		raw := r.URL.Query().Get("after")
		after, err = strconv.ParseInt(raw, 10, 64)
		if err != nil || after < 0 || after > 300 {
			return fail(400, "Invalid feed position.")
		}
	} else {
		if r.URL.Query().Has("after") {
			return fail(400, "Snapshot required.")
		}
		var releaseReuse func()
		id, releaseReuse, err = s.newUpdatesFeedSnapshot(w, r, owner)
		if err != nil {
			return err
		}
		if releaseReuse != nil {
			defer releaseReuse()
			reused = true
			projectionBudget = 300 * time.Millisecond
		}
	}
	err = s.updatesProjectWithBudget(w, r, owner, projectionBudget, `WITH snap AS (
  SELECT ids,rank_version FROM update_feed_pages WHERE id=$2 AND viewer_id=$1 AND expires_at>now()
  AND preference_revision=coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)
 ), pg AS MATERIALIZED (
  SELECT e.id,e.pos FROM snap CROSS JOIN LATERAL unnest(snap.ids) WITH ORDINALITY e(id,pos)
   JOIN update_posts p ON p.id=e.id
   WHERE e.pos>$3 AND `+updatesSnapshotEligible+` ORDER BY e.pos LIMIT 31
 ), shown AS MATERIALIZED (
  SELECT visible.pos,`+updatesFeedProjection+` AS item
  FROM (SELECT id,pos FROM pg ORDER BY pos LIMIT 30) visible
  JOIN update_posts p ON p.id=visible.id JOIN accounts a ON a.id=p.author_id
 ) SELECT jsonb_build_object('mode','for-you','snapshot',$2::text,'rankVersion',snap.rank_version,
 'measureSlots',CASE WHEN EXISTS(SELECT 1 FROM update_feed_preferences
  WHERE viewer_id=$1 AND learn_from_activity AND record_feed_impressions)
 THEN (SELECT jsonb_agg(jsonb_build_object('postId',item->>'id','position',pos) ORDER BY pos)
   FROM shown) END,
 'items',coalesce((SELECT jsonb_agg(item ORDER BY pos) FROM shown),'[]'::jsonb),
 'nextAfter',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT pos FROM pg ORDER BY pos OFFSET 29 LIMIT 1) END)
 FROM snap`, id, after)
	var api apiError
	if reused && errors.As(err, &api) && api.Status == http.StatusNotFound {
		// Reuse is opportunistic, not a client-supplied cursor lookup.
		return updatesFeedBusy(w)
	}
	return err
}

// Resume within the exact ranked snapshot without reranking, extending its
// lifetime, or returning measurement slots for items the reader already saw.
func (s *server) updatesRankedAnchor(w http.ResponseWriter, r *http.Request, owner, snapshot, anchor string) error {
	return s.updatesTimedSurface(w, r, owner, `WITH snap AS MATERIALIZED (
 SELECT ids,rank_version FROM update_feed_pages WHERE id=$2 AND viewer_id=$1 AND expires_at>now()
 AND preference_revision=coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)
 ), entries AS MATERIALIZED (
 SELECT e.id,e.pos FROM snap CROSS JOIN LATERAL unnest(snap.ids) WITH ORDINALITY e(id,pos)
 ), anchored AS MATERIALIZED (
 SELECT e.id,e.pos FROM entries e JOIN update_posts p ON p.id=e.id
 WHERE e.id=$3 AND `+updatesSnapshotEligible+` ORDER BY e.pos LIMIT 1
 ), preceding AS MATERIALIZED (
 SELECT e.id,e.pos FROM entries e JOIN update_posts p ON p.id=e.id
 WHERE e.pos<(SELECT pos FROM anchored) AND `+updatesSnapshotEligible+`
 ORDER BY e.pos DESC LIMIT 10
 ), following AS MATERIALIZED (
 SELECT e.id,e.pos FROM entries e JOIN update_posts p ON p.id=e.id
 WHERE e.pos>(SELECT pos FROM anchored) AND `+updatesSnapshotEligible+`
 ORDER BY e.pos LIMIT 20
 ), chosen AS MATERIALIZED (
 SELECT id,pos FROM preceding UNION ALL SELECT id,pos FROM anchored UNION ALL
 SELECT id,pos FROM (SELECT id,pos FROM following ORDER BY pos LIMIT 19) trailing
 ), projected AS (
 SELECT chosen.pos,`+updatesFeedProjection+` AS item FROM chosen
 JOIN update_posts p ON p.id=chosen.id JOIN accounts a ON a.id=p.author_id
 )
 SELECT jsonb_build_object('mode','for-you','snapshot',$2::text,'rankVersion',snap.rank_version,
 'anchorId',anchored.id,'anchorIndex',(SELECT count(*) FROM preceding),
 'items',coalesce((SELECT jsonb_agg(item ORDER BY pos) FROM projected),'[]'::jsonb),
 'nextAfter',CASE WHEN (SELECT count(*) FROM following)>19 THEN (SELECT max(pos) FROM chosen) END)
 FROM anchored CROSS JOIN snap`, snapshot, anchor)
}

// Following can signal that new posts are waiting without replacing the feed
// under someone who is reading. It does not generate ranking or impression data.
func (s *server) updatesFollowingFreshness(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	head := r.URL.Query().Get("head")
	if r.URL.Query().Has("head") && !nativeCursorID.MatchString(head) {
		return fail(400, "Choose a valid Following head.")
	}
	return s.updatesTimedSurface(w, r, owner, `WITH baseline AS MATERIALIZED (
 SELECT p.seq FROM update_posts p WHERE p.id=$2 AND `+updatesFollowingEligible+`
 UNION ALL SELECT 0::bigint WHERE $2=''
 ), newer AS (
 SELECT p.seq FROM update_posts p WHERE p.seq>(SELECT seq FROM baseline) AND `+updatesFollowingEligible+`
 ORDER BY p.seq DESC LIMIT 100
 ), tally AS (SELECT count(*) AS total FROM newer)
 SELECT jsonb_build_object('count',least(tally.total,99),'hasMore',tally.total>99)
 FROM baseline CROSS JOIN tally`, head)
}

// Reload the immediate neighborhood of a known visible update, not the top
// of the feed. Both its anchor and neighbors use the normal feed rules.
func (s *server) updatesChronologicalAnchor(w http.ResponseWriter, r *http.Request, owner, mode, anchor, predicate string) error {
	return s.updatesTimedSurface(w, r, owner, `WITH anchored AS MATERIALIZED (
 SELECT p.seq FROM update_posts p WHERE p.id=$2 AND `+predicate+`
 ), newer AS MATERIALIZED (
 SELECT p.id,p.seq FROM update_posts p WHERE p.seq>(SELECT seq FROM anchored) AND `+predicate+`
 ORDER BY p.seq LIMIT 10
 ), older AS MATERIALIZED (
 SELECT p.id,p.seq FROM update_posts p WHERE p.seq<=(SELECT seq FROM anchored) AND `+predicate+`
 ORDER BY p.seq DESC LIMIT 21
 ), chosen AS (
 SELECT id,seq FROM newer UNION ALL
 SELECT id,seq FROM (SELECT id,seq FROM older ORDER BY seq DESC LIMIT 20) page_older
 ), projected AS (
 SELECT chosen.seq,`+updatesFeedProjection+` AS item FROM chosen
 JOIN update_posts p ON p.id=chosen.id JOIN accounts a ON a.id=p.author_id
 )
 SELECT jsonb_build_object('mode',$3::text,'anchorId',$2::text,
 'anchorIndex',(SELECT count(*) FROM newer),
 'items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM projected),'[]'::jsonb),
 'nextBefore',CASE WHEN (SELECT count(*) FROM older)>20
  THEN (SELECT min(seq)::text FROM chosen) END) FROM anchored`, anchor, mode)
}

func (s *server) updatesTopics(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	return s.updatesResponse(w, r, owner, `SELECT coalesce(jsonb_agg(jsonb_build_object('id',slug,'label',label) ORDER BY label),'[]'::jsonb)
 FROM update_topics WHERE enabled AND $1::text IS NOT NULL`)
}
func (s *server) updatesInterests(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if r.Method == "GET" {
		return s.updatesResponse(w, r, owner, `SELECT coalesce(jsonb_agg(topic ORDER BY topic),'[]'::jsonb)
 FROM update_interests JOIN update_topics ON slug=topic AND enabled WHERE viewer_id=$1`)
	}
	var in struct {
		Topics *[]string `json:"topics"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Topics == nil || len(*in.Topics) > 25 || !validUpdatesTopicList(*in.Topics) {
		return fail(400, "Provide up to 25 interest categories.")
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
	requested, err := json.Marshal(*in.Topics)
	if err != nil {
		return err
	}
	var valid, changed bool
	if err = tx.QueryRowContext(ctx, `WITH wanted AS (
  SELECT DISTINCT topic FROM jsonb_array_elements_text($2::jsonb) AS input(topic)
 ), existing AS (
  SELECT topic FROM update_interests WHERE viewer_id=$1
 ) SELECT NOT EXISTS(SELECT 1 FROM wanted w WHERE NOT EXISTS(
  SELECT 1 FROM update_topics t WHERE t.slug=w.topic AND t.enabled)),
  EXISTS((SELECT topic FROM wanted EXCEPT SELECT topic FROM existing)
  UNION ALL (SELECT topic FROM existing EXCEPT SELECT topic FROM wanted))`, owner, string(requested)).Scan(&valid, &changed); err != nil {
		return err
	}
	if !valid {
		return fail(400, "Choose available interest categories.")
	}
	if changed {
		if _, err = tx.ExecContext(ctx, `DELETE FROM update_interests WHERE viewer_id=$1
  AND NOT EXISTS(SELECT 1 FROM jsonb_array_elements_text($2::jsonb) AS input(topic) WHERE input.topic=update_interests.topic)`, owner, string(requested)); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO update_interests(viewer_id,topic)
  SELECT $1,topic FROM jsonb_array_elements_text($2::jsonb) AS input(topic) ON CONFLICT DO NOTHING`, owner, string(requested)); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO update_feed_preferences(viewer_id,rank_revision) VALUES($1,1)
  ON CONFLICT(viewer_id) DO UPDATE SET rank_revision=update_feed_preferences.rank_revision+1`, owner); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, "DELETE FROM update_feed_pages WHERE viewer_id=$1", owner); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(204)
	return nil
}
func (s *server) updatesRelationship(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	peer := r.PathValue("peer")
	if !nativeCursorID.MatchString(peer) || peer == owner {
		return fail(400, "Choose another account.")
	}
	table := "update_follows"
	if strings.HasPrefix(r.URL.Path, updatesPath+"/mutes/") {
		table = "update_mutes"
	}
	var in struct {
		Enabled *bool `json:"enabled"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Enabled == nil {
		return fail(400, "Choose a state.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner, peer); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	if *in.Enabled {
		if table == "update_follows" {
			var visible bool
			if err = tx.QueryRowContext(ctx, "SELECT update_author_audience($1,$2,'public')", owner, peer).Scan(&visible); err != nil {
				return err
			}
			if !visible {
				return fail(404, "Account unavailable.")
			}
			var capped bool
			if err = tx.QueryRowContext(ctx, "SELECT count(*)>=5000 AND NOT coalesce(bool_or(author_id=$2),false) FROM update_follows WHERE viewer_id=$1", owner, peer).Scan(&capped); err != nil {
				return err
			}
			if capped {
				return fail(409, "Following limit reached.")
			}
		} else {
			// A retry may acknowledge the viewer's own existing setting.
			// Creating a new mute must not distinguish an unavailable
			// account from a nonexistent one through a foreign-key error.
			var already, visible bool
			if err = tx.QueryRowContext(ctx, `SELECT
 EXISTS(SELECT 1 FROM update_mutes WHERE viewer_id=$1 AND author_id=$2),
 update_author_audience($1,$2,'public')`, owner, peer).Scan(&already, &visible); err != nil {
				return err
			}
			if already {
				if err = tx.Commit(); err != nil {
					return err
				}
				w.WriteHeader(http.StatusNoContent)
				return nil
			}
			if !visible {
				return fail(404, "Account unavailable.")
			}
			var capped bool
			if err = tx.QueryRowContext(ctx, "SELECT count(*)>=5000 FROM update_mutes WHERE viewer_id=$1", owner).Scan(&capped); err != nil {
				return err
			}
			if capped {
				return fail(409, "Mute limit reached.")
			}
		}
		_, err = tx.ExecContext(ctx, "INSERT INTO "+table+"(viewer_id,author_id) VALUES($1,$2) ON CONFLICT DO NOTHING", owner, peer)
	} else {
		_, err = tx.ExecContext(ctx, "DELETE FROM "+table+" WHERE viewer_id=$1 AND author_id=$2", owner, peer)
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(204)
	return nil
}
func (s *server) updatesSignal(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id, kind := r.PathValue("post"), r.PathValue("signal")
	if !nativeCursorID.MatchString(id) || !oneOf(kind, "nod", "save", "hide", "not-interested") {
		return fail(400, "Choose an available update action.")
	}
	var in struct {
		Enabled *bool `json:"enabled"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Enabled == nil {
		return fail(400, "Choose a state.")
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
	var added sql.Result
	if *in.Enabled {
		// Match report intake: lock the direct target before evaluating
		// visibility on a fresh statement. Removals need no target access.
		var locked string
		if err = tx.QueryRowContext(ctx, "SELECT id FROM update_posts WHERE id=$1 FOR SHARE", id).Scan(&locked); errors.Is(err, sql.ErrNoRows) {
			return fail(404, "Update unavailable.")
		} else if err != nil {
			return err
		}
		var visible bool
		if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_posts p WHERE p.id=$2 AND `+updatesReadable+`)`, owner, id).Scan(&visible); err != nil {
			return err
		}
		if !visible {
			return fail(404, "Update unavailable.")
		}
		added, err = tx.ExecContext(ctx, `INSERT INTO update_signals(viewer_id,post_id,kind,learning_eligible)
 SELECT $1,$2,$3,coalesce((SELECT learn_from_activity FROM update_feed_preferences WHERE viewer_id=$1),true)
 ON CONFLICT DO NOTHING`, owner, id, kind)
	} else {
		_, err = tx.ExecContext(ctx, `DELETE FROM update_signals WHERE viewer_id=$1 AND post_id=$2 AND kind=$3`, owner, id, kind)
	}
	if err != nil {
		return err
	}
	if added != nil {
		n, e := added.RowsAffected()
		if e != nil {
			return e
		}
		if n > 0 {
			if err = observeUpdatesOutcome(ctx, tx, owner, id, kind); err != nil {
				return err
			}
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(204)
	return nil
}
func (s *server) updatesReport(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id := r.PathValue("post")
	var in struct {
		Reason  string `json:"reason"`
		Details string `json:"details"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if !nativeCursorID.MatchString(id) || !oneOf(in.Reason, "spam", "harassment", "inappropriate", "scam", "other") || !updatesTextWithin(in.Details, 500) {
		return fail(400, "Invalid report.")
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
	// A previously accepted action is the reporter's own receipt, even if
	// they can no longer see the target. New reports still require access.
	var existingReason, existingDetails string
	err = tx.QueryRowContext(ctx, "SELECT reason,details FROM update_reports WHERE reporter_id=$1 AND post_id=$2", owner, id).Scan(&existingReason, &existingDetails)
	if err == nil {
		if existingReason != in.Reason || existingDetails != in.Details {
			return fail(409, "You already reported this update.")
		}
		if err = tx.Commit(); err != nil {
			return err
		}
		respond(w, 202, json.RawMessage(`{"received":true}`))
		return nil
	}
	if !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	// Serialize intake with the operator decision and deletion for this post.
	var locked string
	if err = tx.QueryRowContext(ctx, "SELECT id FROM update_posts WHERE id=$1 FOR SHARE", id).Scan(&locked); errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Update unavailable.")
	} else if err != nil {
		return err
	}
	var allowed bool
	if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_posts p WHERE p.id=$2 AND p.author_id<>$1 AND `+updatesReadable+`)`, owner, id).Scan(&allowed); err != nil {
		return err
	}
	if !allowed {
		return fail(404, "Update unavailable.")
	}
	var capped bool
	if err = tx.QueryRowContext(ctx, "SELECT count(*)>=40 FROM update_reports WHERE reporter_id=$1 AND submitted_at>now()-interval '1 day'", owner).Scan(&capped); err != nil {
		return err
	}
	if capped {
		return fail(429, "Report limit reached.")
	}
	if _, err = tx.ExecContext(ctx, "INSERT INTO update_reports(reporter_id,post_id,reason,details) VALUES($1,$2,$3,$4)", owner, id, in.Reason, in.Details); err != nil {
		return err
	}
	if err = observeUpdatesOutcome(ctx, tx, owner, id, "report"); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 202, json.RawMessage(`{"received":true}`))
	return nil
}

func (s *server) updatesReportReceipt(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	post := r.PathValue("post")
	if !nativeCursorID.MatchString(post) {
		return fail(404, "Report unavailable.")
	}
	// Deliberately no source post, reporter directory, operator identity,
	// report discussion, or moderation outcome in a receipt.
	return s.updatesTimedSurface(w, r, owner, `SELECT jsonb_build_object('postId',post_id,
 'status',CASE WHEN reviewed_at IS NULL THEN 'received' ELSE 'reviewed' END,
 'submittedAt',submitted_at,'reviewedAt',reviewed_at)
 FROM update_reports WHERE reporter_id=$1 AND post_id=$2`, post)
}

func (s *server) updatesRelationshipsRead(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	after := r.URL.Query().Get("after")
	if after != "" && !nativeCursorID.MatchString(after) {
		return fail(400, "Invalid relationship cursor.")
	}
	table := "update_follows"
	if r.URL.Path == updatesPath+"/mutes" {
		table = "update_mutes"
	}
	// This is an account's own manage list, not an author or follower
	// directory. A withheld target has no profile details in the response.
	return s.updatesTimedSurface(w, r, owner, `WITH page AS MATERIALIZED (
 SELECT author_id FROM `+table+` WHERE viewer_id=$1 AND author_id>$2 ORDER BY author_id LIMIT 51
 ), visible AS (
 SELECT p.author_id,jsonb_build_object('authorId',p.author_id,'profile',
  (SELECT jsonb_build_object('id',a.id,'name',a.name,'username',a.username)
   FROM accounts a WHERE a.id=p.author_id AND update_author_audience($1,a.id,'public'))) AS item
 FROM (SELECT author_id FROM page ORDER BY author_id LIMIT 50) p
 ) SELECT jsonb_build_object(
  'items',coalesce((SELECT jsonb_agg(item ORDER BY author_id) FROM visible),'[]'::jsonb),
  'nextAfter',CASE WHEN (SELECT count(*) FROM page)>50 THEN (SELECT max(author_id) FROM visible) END)`, after)
}
 THEN ra.avatar_path END AS avatar
   FROM update_posts rp JOIN update_follows rf ON rf.viewer_id=$1 AND rf.author_id=rp.author_id
   JOIN accounts ra ON ra.id=rp.author_id WHERE rp.parent_id=p.id AND update_visible($1,rp.id)
    AND NOT EXISTS(SELECT 1 FROM update_mutes rm WHERE rm.viewer_id=$1 AND rm.author_id=rp.author_id)
    AND NOT EXISTS(SELECT 1 FROM update_signals rs WHERE rs.viewer_id=$1 AND rs.post_id=rp.id AND rs.kind IN ('hide','not-interested'))
   ORDER BY rp.seq DESC LIMIT 1
  ) preview))`

const updatesFollowingEligible = `p.kind<>'reply' AND (p.author_id=$1 OR EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=p.author_id)) AND ` + updatesFeedEligible

func (s *server) updatesFeed(w http.ResponseWriter, r *http.Request) (result error) {
	begin := time.Now()
	mode := r.URL.Query().Get("mode")
	defer func() {
		s.updatesTelemetry.feed(mode, w.Header().Get("X-Anuxeve-Feed-Snapshot") == "reused", result, time.Since(begin))
	}()

	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if mode == "following" || mode == "saved" {
		predicate := updatesFollowingEligible
		if mode == "saved" {
			predicate = `EXISTS(SELECT 1 FROM update_signals f WHERE f.viewer_id=$1 AND f.post_id=p.id AND f.kind='save') AND ` + updatesReadable
		}
		if r.URL.Query().Has("anchor") {
			anchor := r.URL.Query().Get("anchor")
			if !nativeCursorID.MatchString(anchor) || r.URL.Query().Has("before") ||
				r.URL.Query().Has("snapshot") || r.URL.Query().Has("after") {
				return fail(400, "Choose an update anchor without a page cursor.")
			}
			return s.updatesChronologicalAnchor(w, r, owner, mode, anchor, predicate)
		}
		before, err := updatesBefore(r)
		if err != nil {
			return err
		}
		return s.updatesTimedSurface(w, r, owner, `WITH pg AS (
   SELECT p.seq,`+updatesFeedProjection+` AS item FROM update_posts p JOIN accounts a ON a.id=p.author_id
   WHERE p.seq<$2 AND `+predicate+` ORDER BY p.seq DESC LIMIT 31
  ) SELECT jsonb_build_object('mode',$3::text,'items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM
   (SELECT * FROM pg ORDER BY seq DESC LIMIT 30) visible),'[]'::jsonb),
   'nextBefore',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT seq::text FROM pg ORDER BY seq DESC OFFSET 29 LIMIT 1) END)`, before, mode)
	}
	if mode != "" && mode != "for-you" {
		return fail(400, "Unknown feed mode.")
	}
	id := r.URL.Query().Get("snapshot")
	if r.URL.Query().Has("anchor") {
		anchor := r.URL.Query().Get("anchor")
		if !nativeCursorID.MatchString(anchor) || !nativeCursorID.MatchString(id) ||
			r.URL.Query().Has("after") || r.URL.Query().Has("before") {
			return fail(400, "Choose an update anchor and its snapshot without a page cursor.")
		}
		return s.updatesRankedAnchor(w, r, owner, id, anchor)
	}
	var after int64
	projectionBudget := 850 * time.Millisecond
	reused := false
	if id != "" {
		if !nativeCursorID.MatchString(id) {
			return fail(400, "Invalid feed snapshot.")
		}
		raw := r.URL.Query().Get("after")
		after, err = strconv.ParseInt(raw, 10, 64)
		if err != nil || after < 0 || after > 300 {
			return fail(400, "Invalid feed position.")
		}
	} else {
		if r.URL.Query().Has("after") {
			return fail(400, "Snapshot required.")
		}
		var releaseReuse func()
		id, releaseReuse, err = s.newUpdatesFeedSnapshot(w, r, owner)
		if err != nil {
			return err
		}
		if releaseReuse != nil {
			defer releaseReuse()
			reused = true
			projectionBudget = 300 * time.Millisecond
		}
	}
	err = s.updatesProjectWithBudget(w, r, owner, projectionBudget, `WITH snap AS (
  SELECT ids,rank_version FROM update_feed_pages WHERE id=$2 AND viewer_id=$1 AND expires_at>now()
  AND preference_revision=coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)
 ), pg AS MATERIALIZED (
  SELECT e.id,e.pos FROM snap CROSS JOIN LATERAL unnest(snap.ids) WITH ORDINALITY e(id,pos)
   JOIN update_posts p ON p.id=e.id
   WHERE e.pos>$3 AND `+updatesSnapshotEligible+` ORDER BY e.pos LIMIT 31
 ), shown AS MATERIALIZED (
  SELECT visible.pos,`+updatesFeedProjection+` AS item
  FROM (SELECT id,pos FROM pg ORDER BY pos LIMIT 30) visible
  JOIN update_posts p ON p.id=visible.id JOIN accounts a ON a.id=p.author_id
 ) SELECT jsonb_build_object('mode','for-you','snapshot',$2::text,'rankVersion',snap.rank_version,
 'measureSlots',CASE WHEN EXISTS(SELECT 1 FROM update_feed_preferences
  WHERE viewer_id=$1 AND learn_from_activity AND record_feed_impressions)
 THEN (SELECT jsonb_agg(jsonb_build_object('postId',item->>'id','position',pos) ORDER BY pos)
   FROM shown) END,
 'items',coalesce((SELECT jsonb_agg(item ORDER BY pos) FROM shown),'[]'::jsonb),
 'nextAfter',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT pos FROM pg ORDER BY pos OFFSET 29 LIMIT 1) END)
 FROM snap`, id, after)
	var api apiError
	if reused && errors.As(err, &api) && api.Status == http.StatusNotFound {
		// Reuse is opportunistic, not a client-supplied cursor lookup.
		return updatesFeedBusy(w)
	}
	return err
}

// Resume within the exact ranked snapshot without reranking, extending its
// lifetime, or returning measurement slots for items the reader already saw.
func (s *server) updatesRankedAnchor(w http.ResponseWriter, r *http.Request, owner, snapshot, anchor string) error {
	return s.updatesTimedSurface(w, r, owner, `WITH snap AS MATERIALIZED (
 SELECT ids,rank_version FROM update_feed_pages WHERE id=$2 AND viewer_id=$1 AND expires_at>now()
 AND preference_revision=coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)
 ), entries AS MATERIALIZED (
 SELECT e.id,e.pos FROM snap CROSS JOIN LATERAL unnest(snap.ids) WITH ORDINALITY e(id,pos)
 ), anchored AS MATERIALIZED (
 SELECT e.id,e.pos FROM entries e JOIN update_posts p ON p.id=e.id
 WHERE e.id=$3 AND `+updatesSnapshotEligible+` ORDER BY e.pos LIMIT 1
 ), preceding AS MATERIALIZED (
 SELECT e.id,e.pos FROM entries e JOIN update_posts p ON p.id=e.id
 WHERE e.pos<(SELECT pos FROM anchored) AND `+updatesSnapshotEligible+`
 ORDER BY e.pos DESC LIMIT 10
 ), following AS MATERIALIZED (
 SELECT e.id,e.pos FROM entries e JOIN update_posts p ON p.id=e.id
 WHERE e.pos>(SELECT pos FROM anchored) AND `+updatesSnapshotEligible+`
 ORDER BY e.pos LIMIT 20
 ), chosen AS MATERIALIZED (
 SELECT id,pos FROM preceding UNION ALL SELECT id,pos FROM anchored UNION ALL
 SELECT id,pos FROM (SELECT id,pos FROM following ORDER BY pos LIMIT 19) trailing
 ), projected AS (
 SELECT chosen.pos,`+updatesFeedProjection+` AS item FROM chosen
 JOIN update_posts p ON p.id=chosen.id JOIN accounts a ON a.id=p.author_id
 )
 SELECT jsonb_build_object('mode','for-you','snapshot',$2::text,'rankVersion',snap.rank_version,
 'anchorId',anchored.id,'anchorIndex',(SELECT count(*) FROM preceding),
 'items',coalesce((SELECT jsonb_agg(item ORDER BY pos) FROM projected),'[]'::jsonb),
 'nextAfter',CASE WHEN (SELECT count(*) FROM following)>19 THEN (SELECT max(pos) FROM chosen) END)
 FROM anchored CROSS JOIN snap`, snapshot, anchor)
}

// Following can signal that new posts are waiting without replacing the feed
// under someone who is reading. It does not generate ranking or impression data.
func (s *server) updatesFollowingFreshness(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	head := r.URL.Query().Get("head")
	if r.URL.Query().Has("head") && !nativeCursorID.MatchString(head) {
		return fail(400, "Choose a valid Following head.")
	}
	return s.updatesTimedSurface(w, r, owner, `WITH baseline AS MATERIALIZED (
 SELECT p.seq FROM update_posts p WHERE p.id=$2 AND `+updatesFollowingEligible+`
 UNION ALL SELECT 0::bigint WHERE $2=''
 ), newer AS (
 SELECT p.seq FROM update_posts p WHERE p.seq>(SELECT seq FROM baseline) AND `+updatesFollowingEligible+`
 ORDER BY p.seq DESC LIMIT 100
 ), tally AS (SELECT count(*) AS total FROM newer)
 SELECT jsonb_build_object('count',least(tally.total,99),'hasMore',tally.total>99)
 FROM baseline CROSS JOIN tally`, head)
}

// Reload the immediate neighborhood of a known visible update, not the top
// of the feed. Both its anchor and neighbors use the normal feed rules.
func (s *server) updatesChronologicalAnchor(w http.ResponseWriter, r *http.Request, owner, mode, anchor, predicate string) error {
	return s.updatesTimedSurface(w, r, owner, `WITH anchored AS MATERIALIZED (
 SELECT p.seq FROM update_posts p WHERE p.id=$2 AND `+predicate+`
 ), newer AS MATERIALIZED (
 SELECT p.id,p.seq FROM update_posts p WHERE p.seq>(SELECT seq FROM anchored) AND `+predicate+`
 ORDER BY p.seq LIMIT 10
 ), older AS MATERIALIZED (
 SELECT p.id,p.seq FROM update_posts p WHERE p.seq<=(SELECT seq FROM anchored) AND `+predicate+`
 ORDER BY p.seq DESC LIMIT 21
 ), chosen AS (
 SELECT id,seq FROM newer UNION ALL
 SELECT id,seq FROM (SELECT id,seq FROM older ORDER BY seq DESC LIMIT 20) page_older
 ), projected AS (
 SELECT chosen.seq,`+updatesFeedProjection+` AS item FROM chosen
 JOIN update_posts p ON p.id=chosen.id JOIN accounts a ON a.id=p.author_id
 )
 SELECT jsonb_build_object('mode',$3::text,'anchorId',$2::text,
 'anchorIndex',(SELECT count(*) FROM newer),
 'items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM projected),'[]'::jsonb),
 'nextBefore',CASE WHEN (SELECT count(*) FROM older)>20
  THEN (SELECT min(seq)::text FROM chosen) END) FROM anchored`, anchor, mode)
}

func (s *server) updatesTopics(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	return s.updatesResponse(w, r, owner, `SELECT coalesce(jsonb_agg(jsonb_build_object('id',slug,'label',label) ORDER BY label),'[]'::jsonb)
 FROM update_topics WHERE enabled AND $1::text IS NOT NULL`)
}
func (s *server) updatesInterests(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if r.Method == "GET" {
		return s.updatesResponse(w, r, owner, `SELECT coalesce(jsonb_agg(topic ORDER BY topic),'[]'::jsonb)
 FROM update_interests JOIN update_topics ON slug=topic AND enabled WHERE viewer_id=$1`)
	}
	var in struct {
		Topics *[]string `json:"topics"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Topics == nil || len(*in.Topics) > 25 {
		return fail(400, "Provide up to 25 interest categories.")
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
	requested, err := json.Marshal(*in.Topics)
	if err != nil {
		return err
	}
	var valid, changed bool
	if err = tx.QueryRowContext(ctx, `WITH wanted AS (
  SELECT DISTINCT topic FROM jsonb_array_elements_text($2::jsonb) AS input(topic)
 ), existing AS (
  SELECT topic FROM update_interests WHERE viewer_id=$1
 ) SELECT NOT EXISTS(SELECT 1 FROM wanted w WHERE NOT EXISTS(
  SELECT 1 FROM update_topics t WHERE t.slug=w.topic AND t.enabled)),
  EXISTS((SELECT topic FROM wanted EXCEPT SELECT topic FROM existing)
  UNION ALL (SELECT topic FROM existing EXCEPT SELECT topic FROM wanted))`, owner, string(requested)).Scan(&valid, &changed); err != nil {
		return err
	}
	if !valid {
		return fail(400, "Choose available interest categories.")
	}
	if changed {
		if _, err = tx.ExecContext(ctx, `DELETE FROM update_interests WHERE viewer_id=$1
  AND NOT EXISTS(SELECT 1 FROM jsonb_array_elements_text($2::jsonb) AS input(topic) WHERE input.topic=update_interests.topic)`, owner, string(requested)); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO update_interests(viewer_id,topic)
  SELECT $1,topic FROM jsonb_array_elements_text($2::jsonb) AS input(topic) ON CONFLICT DO NOTHING`, owner, string(requested)); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO update_feed_preferences(viewer_id,rank_revision) VALUES($1,1)
  ON CONFLICT(viewer_id) DO UPDATE SET rank_revision=update_feed_preferences.rank_revision+1`, owner); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, "DELETE FROM update_feed_pages WHERE viewer_id=$1", owner); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(204)
	return nil
}
func (s *server) updatesRelationship(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	peer := r.PathValue("peer")
	if !nativeCursorID.MatchString(peer) || peer == owner {
		return fail(400, "Choose another account.")
	}
	table := "update_follows"
	if strings.HasPrefix(r.URL.Path, updatesPath+"/mutes/") {
		table = "update_mutes"
	}
	var in struct {
		Enabled *bool `json:"enabled"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Enabled == nil {
		return fail(400, "Choose a state.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner, peer); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	if *in.Enabled {
		if table == "update_follows" {
			var visible bool
			if err = tx.QueryRowContext(ctx, "SELECT update_author_audience($1,$2,'public')", owner, peer).Scan(&visible); err != nil {
				return err
			}
			if !visible {
				return fail(404, "Account unavailable.")
			}
			var capped bool
			if err = tx.QueryRowContext(ctx, "SELECT count(*)>=5000 AND NOT coalesce(bool_or(author_id=$2),false) FROM update_follows WHERE viewer_id=$1", owner, peer).Scan(&capped); err != nil {
				return err
			}
			if capped {
				return fail(409, "Following limit reached.")
			}
		} else {
			// A retry may acknowledge the viewer's own existing setting.
			// Creating a new mute must not distinguish an unavailable
			// account from a nonexistent one through a foreign-key error.
			var already, visible bool
			if err = tx.QueryRowContext(ctx, `SELECT
 EXISTS(SELECT 1 FROM update_mutes WHERE viewer_id=$1 AND author_id=$2),
 update_author_audience($1,$2,'public')`, owner, peer).Scan(&already, &visible); err != nil {
				return err
			}
			if already {
				if err = tx.Commit(); err != nil {
					return err
				}
				w.WriteHeader(http.StatusNoContent)
				return nil
			}
			if !visible {
				return fail(404, "Account unavailable.")
			}
			var capped bool
			if err = tx.QueryRowContext(ctx, "SELECT count(*)>=5000 FROM update_mutes WHERE viewer_id=$1", owner).Scan(&capped); err != nil {
				return err
			}
			if capped {
				return fail(409, "Mute limit reached.")
			}
		}
		_, err = tx.ExecContext(ctx, "INSERT INTO "+table+"(viewer_id,author_id) VALUES($1,$2) ON CONFLICT DO NOTHING", owner, peer)
	} else {
		_, err = tx.ExecContext(ctx, "DELETE FROM "+table+" WHERE viewer_id=$1 AND author_id=$2", owner, peer)
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(204)
	return nil
}
func (s *server) updatesSignal(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id, kind := r.PathValue("post"), r.PathValue("signal")
	if !nativeCursorID.MatchString(id) || !oneOf(kind, "nod", "save", "hide", "not-interested") {
		return fail(400, "Choose an available update action.")
	}
	var in struct {
		Enabled *bool `json:"enabled"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Enabled == nil {
		return fail(400, "Choose a state.")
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
	var added sql.Result
	if *in.Enabled {
		// Match report intake: lock the direct target before evaluating
		// visibility on a fresh statement. Removals need no target access.
		var locked string
		if err = tx.QueryRowContext(ctx, "SELECT id FROM update_posts WHERE id=$1 FOR SHARE", id).Scan(&locked); errors.Is(err, sql.ErrNoRows) {
			return fail(404, "Update unavailable.")
		} else if err != nil {
			return err
		}
		var visible bool
		if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_posts p WHERE p.id=$2 AND `+updatesReadable+`)`, owner, id).Scan(&visible); err != nil {
			return err
		}
		if !visible {
			return fail(404, "Update unavailable.")
		}
		added, err = tx.ExecContext(ctx, `INSERT INTO update_signals(viewer_id,post_id,kind,learning_eligible)
 SELECT $1,$2,$3,coalesce((SELECT learn_from_activity FROM update_feed_preferences WHERE viewer_id=$1),true)
 ON CONFLICT DO NOTHING`, owner, id, kind)
	} else {
		_, err = tx.ExecContext(ctx, `DELETE FROM update_signals WHERE viewer_id=$1 AND post_id=$2 AND kind=$3`, owner, id, kind)
	}
	if err != nil {
		return err
	}
	if added != nil {
		n, e := added.RowsAffected()
		if e != nil {
			return e
		}
		if n > 0 {
			if err = observeUpdatesOutcome(ctx, tx, owner, id, kind); err != nil {
				return err
			}
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(204)
	return nil
}
func (s *server) updatesReport(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id := r.PathValue("post")
	var in struct {
		Reason  string `json:"reason"`
		Details string `json:"details"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if !nativeCursorID.MatchString(id) || !oneOf(in.Reason, "spam", "harassment", "inappropriate", "scam", "other") || len([]rune(in.Details)) > 500 {
		return fail(400, "Invalid report.")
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
	// A previously accepted action is the reporter's own receipt, even if
	// they can no longer see the target. New reports still require access.
	var existingReason, existingDetails string
	err = tx.QueryRowContext(ctx, "SELECT reason,details FROM update_reports WHERE reporter_id=$1 AND post_id=$2", owner, id).Scan(&existingReason, &existingDetails)
	if err == nil {
		if existingReason != in.Reason || existingDetails != in.Details {
			return fail(409, "You already reported this update.")
		}
		if err = tx.Commit(); err != nil {
			return err
		}
		respond(w, 202, json.RawMessage(`{"received":true}`))
		return nil
	}
	if !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	// Serialize intake with the operator decision and deletion for this post.
	var locked string
	if err = tx.QueryRowContext(ctx, "SELECT id FROM update_posts WHERE id=$1 FOR SHARE", id).Scan(&locked); errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Update unavailable.")
	} else if err != nil {
		return err
	}
	var allowed bool
	if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_posts p WHERE p.id=$2 AND p.author_id<>$1 AND `+updatesReadable+`)`, owner, id).Scan(&allowed); err != nil {
		return err
	}
	if !allowed {
		return fail(404, "Update unavailable.")
	}
	var capped bool
	if err = tx.QueryRowContext(ctx, "SELECT count(*)>=40 FROM update_reports WHERE reporter_id=$1 AND submitted_at>now()-interval '1 day'", owner).Scan(&capped); err != nil {
		return err
	}
	if capped {
		return fail(429, "Report limit reached.")
	}
	if _, err = tx.ExecContext(ctx, "INSERT INTO update_reports(reporter_id,post_id,reason,details) VALUES($1,$2,$3,$4)", owner, id, in.Reason, in.Details); err != nil {
		return err
	}
	if err = observeUpdatesOutcome(ctx, tx, owner, id, "report"); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 202, json.RawMessage(`{"received":true}`))
	return nil
}

func (s *server) updatesReportReceipt(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	post := r.PathValue("post")
	if !nativeCursorID.MatchString(post) {
		return fail(404, "Report unavailable.")
	}
	// Deliberately no source post, reporter directory, operator identity,
	// report discussion, or moderation outcome in a receipt.
	return s.updatesTimedSurface(w, r, owner, `SELECT jsonb_build_object('postId',post_id,
 'status',CASE WHEN reviewed_at IS NULL THEN 'received' ELSE 'reviewed' END,
 'submittedAt',submitted_at,'reviewedAt',reviewed_at)
 FROM update_reports WHERE reporter_id=$1 AND post_id=$2`, post)
}

func (s *server) updatesRelationshipsRead(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	after := r.URL.Query().Get("after")
	if after != "" && !nativeCursorID.MatchString(after) {
		return fail(400, "Invalid relationship cursor.")
	}
	table := "update_follows"
	if r.URL.Path == updatesPath+"/mutes" {
		table = "update_mutes"
	}
	// This is an account's own manage list, not an author or follower
	// directory. A withheld target has no profile details in the response.
	return s.updatesTimedSurface(w, r, owner, `WITH page AS MATERIALIZED (
 SELECT author_id FROM `+table+` WHERE viewer_id=$1 AND author_id>$2 ORDER BY author_id LIMIT 51
 ), visible AS (
 SELECT p.author_id,jsonb_build_object('authorId',p.author_id,'profile',
  (SELECT jsonb_build_object('id',a.id,'name',a.name,'username',a.username)
   FROM accounts a WHERE a.id=p.author_id AND update_author_audience($1,a.id,'public'))) AS item
 FROM (SELECT author_id FROM page ORDER BY author_id LIMIT 50) p
 ) SELECT jsonb_build_object(
  'items',coalesce((SELECT jsonb_agg(item ORDER BY author_id) FROM visible),'[]'::jsonb),
  'nextAfter',CASE WHEN (SELECT count(*) FROM page)>50 THEN (SELECT max(author_id) FROM visible) END)`, after)
}
