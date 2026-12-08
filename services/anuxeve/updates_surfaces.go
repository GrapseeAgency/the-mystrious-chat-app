package main

import (
	"context"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

// All feed projections are bounded, including fresh and continuation pages.
func (s *server) updatesTimedSurface(w http.ResponseWriter, r *http.Request, owner, query string, args ...any) error {
	return s.updatesProjectWithBudget(w, r, owner, 850*time.Millisecond, query, args...)
}

func (s *server) updatesProjectWithBudget(w http.ResponseWriter, r *http.Request, owner string, budget time.Duration, query string, args ...any) error {
	ctx, cancel := context.WithTimeout(r.Context(), budget)
	defer cancel()
	err := s.updatesResponse(w, r.WithContext(ctx), owner, query, args...)
	if updatesProjectionTimedOut(r.Context(), ctx, err) {
		return updatesFeedBusy(w)
	}
	return err
}

func updatesProjectionTimedOut(parent, projection context.Context, err error) bool {
	if err == nil || parent.Err() != nil {
		return false
	}
	var api apiError
	return !errors.As(err, &api) && (errors.Is(projection.Err(), context.DeadlineExceeded) ||
		errors.Is(err, context.DeadlineExceeded) || updatesSQLTimeout(err))
}

func (s *server) updatesSearch(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	q := strings.TrimSpace(r.URL.Query().Get("q"))
	if utf8.RuneCountInString(q) < 2 || utf8.RuneCountInString(q) > 100 {
		return fail(400, "Enter a search phrase from 2 to 100 characters.")
	}
	cursorRank, before, err := updatesPriorityCursor(r, 1000000)
	if err != nil {
		return err
	}
	return s.withUpdatesDiscovery(w, r, owner, func(r *http.Request) error {
		if err := s.throttle(r.Context(), "updates-search", owner, 40, time.Minute); err != nil {
			return err
		}
		return s.updatesResponse(w, r, owner, `WITH terms AS (
  SELECT query FROM (SELECT websearch_to_tsquery('simple',$2) AS query) parsed
  WHERE querytree(query) NOT IN ('','T')
 ), matched AS (
  SELECT p.id,p.seq,floor(1000000*ts_rank_cd(d.terms,t.query,32))::int AS quality
  FROM terms t JOIN update_discovery_docs d ON d.terms @@ t.query
  JOIN update_posts p ON p.id=d.post_id JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
  WHERE numnode(t.query)>0 AND p.audience='public' AND p.kind IN ('post','quote')
   AND d.published_at>now()-interval '90 days' AND `+updatesFeedEligible+`
 ), page AS (
  SELECT id,seq,quality FROM matched WHERE (quality,seq)<($3,$4)
   ORDER BY quality DESC,seq DESC LIMIT 31
 ), shown AS (
  SELECT page.quality,page.seq,`+updatesProjection+` AS item FROM page JOIN update_posts p ON p.id=page.id
  JOIN accounts a ON a.id=p.author_id ORDER BY page.quality DESC,page.seq DESC LIMIT 30
 ) SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY quality DESC,seq DESC) FROM shown),'[]'::jsonb),
   'next',CASE WHEN (SELECT count(*) FROM page)>30 THEN (SELECT quality::text||':'||seq::text
    FROM shown ORDER BY quality,seq LIMIT 1) END)`, q, cursorRank, before)
	})
}

// Topic trends are counts of distinct eligible public authors, never raw likes
// or private posts. Require minimum support and acceleration over the daily baseline.
func (s *server) updatesTrends(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	lang := strings.ToLower(strings.TrimSpace(r.URL.Query().Get("language")))
	if lang != "" && !updatesLanguageRE.MatchString(lang) {
		return fail(400, "Use a valid language tag.")
	}
	return s.withUpdatesDiscovery(w, r, owner, func(r *http.Request) error {
		if err := s.throttle(r.Context(), "updates-trends", owner, 12, time.Minute); err != nil {
			return err
		}
		return s.updatesResponse(w, r, owner, `WITH recent_docs AS (
  SELECT p.id,p.author_id,p.created_at FROM update_posts p JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
  WHERE p.audience='public' AND p.kind='post' AND p.deleted_at IS NULL AND p.held_at IS NULL
   AND p.created_at>now()-interval '30 hours' AND
   ($2='' OR split_part(p.language,'-',1)=split_part($2,'-',1))
   AND `+updatesDiscoveryEligible+` ORDER BY p.seq DESC LIMIT 3000
 ), topic_counts AS (
  SELECT pt.topic,count(DISTINCT d.author_id) FILTER(WHERE d.created_at>now()-interval '6 hours') AS active,
   count(DISTINCT d.author_id) FILTER(WHERE d.created_at<=now()-interval '6 hours') AS earlier
  FROM recent_docs d JOIN update_post_topics pt ON pt.post_id=d.id GROUP BY pt.topic
 ), picked AS (
  SELECT t.slug,t.label,tc.active,(tc.active::double precision+1)/(tc.earlier/4.0+2) AS acceleration
  FROM topic_counts tc JOIN update_topics t ON t.slug=tc.topic AND t.enabled
  WHERE tc.active>=5 AND tc.active>tc.earlier/4.0 ORDER BY acceleration DESC,tc.active DESC,t.slug LIMIT 15
 ) SELECT coalesce(jsonb_agg(jsonb_build_object('topic',slug,'label',label) ORDER BY acceleration DESC,active DESC,slug),'[]'::jsonb) FROM picked`, lang)
	})
}

func updatesPriorityCursor(r *http.Request, max int) (int, int64, error) {
	const first = int64(9223372036854775807)
	c := r.URL.Query().Get("cursor")
	if c == "" {
		return max + 1, first, nil
	}
	a, b, ok := strings.Cut(c, ":")
	if !ok {
		return 0, 0, fail(400, "Invalid page cursor.")
	}
	rank, err := strconv.Atoi(a)
	seq, e := strconv.ParseInt(b, 10, 64)
	if err != nil || e != nil || rank < 0 || rank > max || seq <= 0 {
		return 0, 0, fail(400, "Invalid page cursor.")
	}
	return rank, seq, nil
}
func (s *server) updatesRelevantReplies(w http.ResponseWriter, r *http.Request, owner string) error {
	rank, seq, err := updatesPriorityCursor(r, 3)
	if err != nil {
		return err
	}
	root := r.PathValue("post")
	return s.withUpdatesDiscovery(w, r, owner, func(r *http.Request) error {
		return s.updatesResponse(w, r, owner, `WITH scored AS (
  SELECT p.id,p.seq,CASE WHEN p.author_id=root.author_id THEN 3 WHEN EXISTS(
   SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=p.author_id) THEN 2
   WHEN p.author_id=$1 THEN 1 ELSE 0 END AS priority
  FROM update_posts p JOIN update_posts root ON root.id=p.parent_id
  WHERE p.parent_id=$2 AND `+updatesFeedEligible+`
 ), page AS (
  SELECT * FROM scored WHERE (priority,seq)<($3,$4) ORDER BY priority DESC,seq DESC LIMIT 31
 ), shown AS (
  SELECT page.priority,page.seq,`+updatesProjection+` AS item FROM page JOIN update_posts p ON p.id=page.id
   JOIN accounts a ON a.id=p.author_id ORDER BY page.priority DESC,page.seq DESC LIMIT 30
 ) SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY priority DESC,seq DESC) FROM shown),'[]'::jsonb),
  'next',CASE WHEN (SELECT count(*) FROM page)>30 THEN (SELECT priority::text||':'||seq::text FROM shown ORDER BY priority,seq LIMIT 1) END)
 WHERE update_visible($1,$2) AND EXISTS(SELECT 1 FROM update_posts WHERE id=$2 AND kind NOT IN ('repost','reply'))`, root, rank, seq)
	})
}

func (s *server) updatesAuthorTimeline(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	author := r.PathValue("author")
	if !nativeCursorID.MatchString(author) {
		return fail(404, "Updates timeline unavailable.")
	}
	before, err := updatesBefore(r)
	if err != nil {
		return err
	}
	var filter string
	kind := r.URL.Query().Get("kind")
	switch kind {
	case "", "posts":
		kind = "posts"
		filter = "p.kind<>'reply'"
	case "replies":
		filter = "p.kind='reply'"
	case "media":
		filter = "p.kind IN ('post','quote') AND EXISTS (SELECT 1 FROM update_media m WHERE m.post_id=p.id)"
	default:
		return fail(400, "Unknown Updates timeline kind.")
	}
	if err = s.throttle(r.Context(), "updates-author-timeline", owner, 60, time.Minute); err != nil {
		return err
	}
	// Intentional direct browsing is not a recommendation. Keep ordinary
	// visibility and exact hides, but do not apply interest or mute ranking.
	return s.updatesTimedSurface(w, r, owner, `WITH subject AS MATERIALIZED (
 SELECT a.id,`+updatesAuthorProjection+` AS profile FROM accounts a
 WHERE a.id=$2 AND update_author_audience($1,a.id,'public')
 ), page_window AS MATERIALIZED (
 SELECT p.id,p.seq FROM subject u JOIN update_posts p ON p.author_id=u.id
 WHERE p.seq<$3 AND p.held_at IS NULL AND p.deleted_at IS NULL AND `+filter+`
  AND `+updatesReadable+`
  AND NOT EXISTS (SELECT 1 FROM update_signals x WHERE x.viewer_id=$1 AND x.kind='hide'
   AND (x.post_id=p.id OR x.post_id=p.original_id))
 ORDER BY p.seq DESC LIMIT 31
 ), shown AS (
 SELECT q.seq,`+updatesProjection+` AS item
 FROM (SELECT id,seq FROM page_window ORDER BY seq DESC LIMIT 30) q
 JOIN update_posts p ON p.id=q.id JOIN accounts a ON a.id=p.author_id
 ) SELECT jsonb_build_object(
 'authorId',u.id,'author',u.profile,'kind',$4::text,
 'following',EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=u.id),
 'muted',EXISTS(SELECT 1 FROM update_mutes m WHERE m.viewer_id=$1 AND m.author_id=u.id),
 'items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM shown),'[]'::jsonb),
 'nextBefore',CASE WHEN (SELECT count(*) FROM page_window)>30 THEN (SELECT min(seq)::text FROM shown) END)
 FROM subject u`, author, before, kind)
}
