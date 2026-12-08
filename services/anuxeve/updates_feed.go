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
 'followedReply',(SELECT jsonb_build_object('id',rp.id,'body',left(rp.body,240),'authorId',ra.id,'name',ra.name)
  FROM update_posts rp JOIN update_follows rf ON rf.viewer_id=$1 AND rf.author_id=rp.author_id
  JOIN accounts ra ON ra.id=rp.author_id WHERE rp.parent_id=p.id AND update_visible($1,rp.id)
   AND NOT EXISTS(SELECT 1 FROM update_mutes rm WHERE rm.viewer_id=$1 AND rm.author_id=rp.author_id)
   AND NOT EXISTS(SELECT 1 FROM update_signals rs WHERE rs.viewer_id=$1 AND rs.post_id=rp.id AND rs.kind IN ('hide','not-interested'))
  ORDER BY rp.seq DESC LIMIT 1))`

const updatesRankedIDs = `
WITH explicit_topics AS (SELECT topic FROM update_interests WHERE viewer_id=$1),
 signals AS MATERIALIZED (
  SELECT x.kind,x.post_id,exp(-extract(epoch FROM (now()-x.changed_at))/864000.0) AS age_weight
  FROM update_signals x WHERE x.viewer_id=$1 AND x.kind IN ('nod','save','not-interested') AND x.learning_eligible
   AND x.changed_at>greatest(now()-interval '30 days',
    coalesce((SELECT learning_reset_at FROM update_feed_preferences WHERE viewer_id=$1),'-infinity'))
   AND coalesce((SELECT learn_from_activity FROM update_feed_preferences WHERE viewer_id=$1),true)
   AND update_visible($1,x.post_id)
  ORDER BY x.changed_at DESC LIMIT 400
 ), affinities AS (
  SELECT t.topic, greatest(-4,least(4,sum(s.age_weight * CASE s.kind WHEN 'not-interested' THEN -1.7 WHEN 'save' THEN 1.3 ELSE 0.8 END))) AS affinity
  FROM signals s JOIN update_post_topics t ON t.post_id=s.post_id GROUP BY t.topic
 ), preferred AS (
  SELECT topic FROM explicit_topics UNION SELECT topic FROM affinities WHERE affinity>0.5
 ), followed AS (
  SELECT p.id FROM update_follows f
  CROSS JOIN LATERAL (SELECT up.id,up.seq FROM update_posts up WHERE up.author_id=f.author_id
   AND up.kind<>'reply' AND up.deleted_at IS NULL AND up.held_at IS NULL ORDER BY up.seq DESC LIMIT 12) p
  WHERE f.viewer_id=$1 ORDER BY p.seq DESC LIMIT 250
 ), topical AS (
  SELECT t.post_id AS id FROM preferred i JOIN update_post_topics t ON t.topic=i.topic
  JOIN update_posts p ON p.id=t.post_id
  WHERE p.audience='public' AND p.kind IN ('post','quote') AND p.deleted_at IS NULL AND p.held_at IS NULL
   AND p.created_at>now()-interval '21 days' ORDER BY p.seq DESC LIMIT 450
 ), recent AS (
  SELECT id FROM update_posts WHERE audience='public' AND kind IN ('post','quote') AND deleted_at IS NULL AND held_at IS NULL
   AND created_at>now()-interval '7 days' ORDER BY seq DESC LIMIT 250
 ), candidates AS (
  SELECT id FROM followed UNION SELECT id FROM topical UNION SELECT id FROM recent
 ), scored AS (
  SELECT p.id,p.author_id,p.seq,
   (6*exp(-greatest(0,extract(epoch FROM (now()-p.created_at)))/259200.0)
    +CASE WHEN EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=p.author_id) THEN 2.5 ELSE 0 END
    +CASE WHEN EXISTS(SELECT 1 FROM update_feed_preferences pf,unnest(pf.languages) lg(tag)
       WHERE pf.viewer_id=$1 AND (p.language=lg.tag OR split_part(p.language,'-',1)=split_part(lg.tag,'-',1))) THEN 1.4 ELSE 0 END
    +coalesce((SELECT greatest(-5,least(7,sum(coalesce(af.affinity,0)
      +CASE WHEN et.topic IS NOT NULL THEN 2.5 ELSE 0 END)))
     FROM update_post_topics pt LEFT JOIN affinities af ON af.topic=pt.topic
     LEFT JOIN explicit_topics et ON et.topic=pt.topic WHERE pt.post_id=p.id),0)) AS score
  FROM candidates c JOIN update_posts p ON p.id=c.id WHERE ` + updatesFeedEligible + `
 ), spread AS (
  SELECT *,row_number() OVER (PARTITION BY author_id ORDER BY score DESC,seq DESC) AS author_place FROM scored
 ), picked AS (
  SELECT id,seq,score-1.4*(author_place-1) AS final_score
  FROM spread WHERE author_place<=12 ORDER BY final_score DESC,seq DESC LIMIT 300
 ) SELECT coalesce(array_agg(id ORDER BY final_score DESC,seq DESC),ARRAY[]::text[]) FROM picked`

func (s *server) updatesFeed(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	mode := r.URL.Query().Get("mode")
	if mode == "following" || mode == "saved" {
		before, err := updatesBefore(r)
		if err != nil {
			return err
		}
		predicate := `p.kind<>'reply' AND (p.author_id=$1 OR EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=p.author_id)) AND ` + updatesFeedEligible
		if mode == "saved" {
			predicate = `EXISTS(SELECT 1 FROM update_signals f WHERE f.viewer_id=$1 AND f.post_id=p.id AND f.kind='save') AND ` + updatesReadable
		}
		return s.updatesResponse(w, r, owner, `WITH pg AS (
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
	var after int64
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
		if err = s.throttle(r.Context(), "updates-feed-refresh", owner, 12, time.Minute); err != nil {
			return err
		}
		id, err = randomHex(18)
		if err != nil {
			return err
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
		// Per-viewer and expiry limits cap durable snapshot storage. Pages recheck current permissions.
		if _, err = tx.ExecContext(ctx, `DELETE FROM update_feed_pages WHERE viewer_id=$1 AND (
    expires_at<=now() OR id IN (SELECT id FROM update_feed_pages WHERE viewer_id=$1 ORDER BY expires_at DESC,id OFFSET 4))`, owner); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, `DELETE FROM update_feed_pages WHERE id IN
    (SELECT id FROM update_feed_pages WHERE expires_at<now() ORDER BY expires_at LIMIT 64 FOR UPDATE SKIP LOCKED)`); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO update_feed_pages(viewer_id,id,ids,expires_at)
   SELECT $1,$2,(`+updatesRankedIDs+`),now()+interval '20 minutes'`, owner, id); err != nil {
			return err
		}
		if err = tx.Commit(); err != nil {
			return err
		}
	}
	return s.updatesResponse(w, r, owner, `WITH snap AS (
  SELECT ids FROM update_feed_pages WHERE id=$2 AND viewer_id=$1 AND expires_at>now()
 ), pg AS (
  SELECT e.pos,`+updatesFeedProjection+` AS item FROM snap CROSS JOIN LATERAL unnest(snap.ids) WITH ORDINALITY e(id,pos)
   JOIN update_posts p ON p.id=e.id JOIN accounts a ON a.id=p.author_id
   WHERE e.pos>$3 AND `+updatesFeedEligible+` ORDER BY e.pos LIMIT 31
 ) SELECT jsonb_build_object('mode','for-you','snapshot',$2::text,
 'items',coalesce((SELECT jsonb_agg(item ORDER BY pos) FROM (SELECT * FROM pg ORDER BY pos LIMIT 30) visible),'[]'::jsonb),
 'nextAfter',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT pos FROM pg ORDER BY pos OFFSET 29 LIMIT 1) END)
 FROM snap`, id, after)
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
	if _, err = tx.ExecContext(ctx, "DELETE FROM update_interests WHERE viewer_id=$1", owner); err != nil {
		return err
	}
	for _, t := range *in.Topics {
		if err = updatesTopicCheck(ctx, tx, t); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, "INSERT INTO update_interests(viewer_id,topic) VALUES($1,$2) ON CONFLICT DO NOTHING", owner, t); err != nil {
			return err
		}
	}
	if _, err = tx.ExecContext(ctx, "DELETE FROM update_feed_pages WHERE viewer_id=$1", owner); err != nil {
		return err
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
			var capped bool
			if err = tx.QueryRowContext(ctx, "SELECT count(*)>=5000 AND NOT coalesce(bool_or(author_id=$2),false) FROM update_mutes WHERE viewer_id=$1", owner, peer).Scan(&capped); err != nil {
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
	if *in.Enabled {
		var visible bool
		if err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_posts p WHERE p.id=$2 AND `+updatesReadable+`)`, owner, id).Scan(&visible); err != nil {
			return err
		}
		if !visible {
			return fail(404, "Update unavailable.")
		}
		_, err = tx.ExecContext(ctx, `INSERT INTO update_signals(viewer_id,post_id,kind,learning_eligible)
 SELECT $1,$2,$3,coalesce((SELECT learn_from_activity FROM update_feed_preferences WHERE viewer_id=$1),true)
 ON CONFLICT DO NOTHING`, owner, id, kind)
	} else {
		_, err = tx.ExecContext(ctx, `DELETE FROM update_signals WHERE viewer_id=$1 AND post_id=$2 AND kind=$3`, owner, id, kind)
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
	var existingReason, existingDetails string
	err = tx.QueryRowContext(ctx, "SELECT reason,details FROM update_reports WHERE reporter_id=$1 AND post_id=$2", owner, id).Scan(&existingReason, &existingDetails)
	if err == nil {
		if existingReason != in.Reason || existingDetails != in.Details {
			return fail(409, "You already reported this update.")
		}
	} else if errors.Is(err, sql.ErrNoRows) {
		var capped bool
		if err = tx.QueryRowContext(ctx, "SELECT count(*)>=40 FROM update_reports WHERE reporter_id=$1 AND submitted_at>now()-interval '1 day'", owner).Scan(&capped); err != nil {
			return err
		}
		if capped {
			return fail(429, "Report limit reached.")
		}
		_, err = tx.ExecContext(ctx, "INSERT INTO update_reports(reporter_id,post_id,reason,details) VALUES($1,$2,$3,$4)", owner, id, in.Reason, in.Details)
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 202, json.RawMessage(`{"received":true}`))
	return nil
}
