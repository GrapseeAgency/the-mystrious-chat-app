package main

import (
	"crypto/hmac"
	"database/sql"
	"encoding/json"
	"net/http"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

// A discovery index is not a visibility or keyword grant. An asynchronously
// indexed previous caption or description must not explain a match after edit.
// Pending document work is ineligible. Exact opens also recheck the source
// used by update_refresh_discovery, without rescanning every matched album.
const updatesPublicSearchSQL = `WITH terms AS (
 SELECT query FROM (SELECT websearch_to_tsquery('simple',$2) AS query) parsed
 WHERE querytree(query) NOT IN ('','T')
), matched AS (
 SELECT p.id,p.seq,floor(1000000*ts_rank_cd(d.terms,t.query,32))::int AS quality
 FROM terms t JOIN update_discovery_docs d ON d.terms @@ t.query
 JOIN update_posts p ON p.id=d.post_id JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
 WHERE numnode(t.query)>0 AND p.audience='public' AND p.kind IN ('post','quote')
 AND ($6::text='' OR p.id=$6) AND d.published_at>now()-interval '90 days'
 AND ($5::bigint=0 OR p.created_at<=to_timestamp($5::bigint/1000000)+($5::bigint%1000000)*interval '1 microsecond')
 AND ` + updatesFeedEligible + `
 AND NOT EXISTS(SELECT 1 FROM update_document_jobs j WHERE j.post_id=p.id)
 AND ($6::text='' OR d.document=left(concat_ws(' ',p.body,(SELECT string_agg(m.description,' ' ORDER BY m.ordinal)
      FROM update_media m WHERE m.post_id=p.id)),9000))
), page AS (
 SELECT id,seq,quality FROM matched WHERE (quality,seq)<($3,$4)
 ORDER BY quality DESC,seq DESC LIMIT 31
), shown AS (
 SELECT page.quality,page.seq, (` + updatesProjection + `) ||
 CASE WHEN p.kind='quote' AND NOT EXISTS(SELECT 1 FROM update_posts o JOIN accounts oa ON oa.id=o.author_id
   WHERE o.id=p.original_id AND o.audience='public' AND NOT oa.private_account AND update_visible($1,o.id))
 THEN jsonb_build_object('original',null,'originalUnavailable',true) ELSE '{}'::jsonb END AS item
 FROM page JOIN update_posts p ON p.id=page.id JOIN accounts a ON a.id=p.author_id
 ORDER BY page.quality DESC,page.seq DESC LIMIT 30
) SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY quality DESC,seq DESC) FROM shown),'[]'::jsonb),
 'next',CASE WHEN (SELECT count(*) FROM page)>30 THEN (SELECT quality::text||':'||seq::text
 FROM shown ORDER BY quality,seq LIMIT 1) END)`

func validUpdatesSearchPhrase(s string) bool {
	return utf8.RuneCountInString(s) >= 2 && updatesTextWithin(s, 100)
}

type updatesSearchRequest struct {
	Query   string `json:"query"`
	Request string `json:"requestId"`
	Cursor  string `json:"cursor"`
	Open    string `json:"openId"`
}
type updatesSearchPoint struct {
	created int64
	rank    int
	seq     int64
}

func (s *server) searchPageToken(viewer string, req updatesSearchRequest, p updatesSearchPoint) string {
	stamp := strconv.FormatInt(p.created, 10)
	rank := strconv.Itoa(p.rank)
	seq := strconv.FormatInt(p.seq, 10)
	return strings.Join([]string{"s1", stamp, rank, seq, s.digest("updates-public-search-v1", viewer, req.Query, req.Request, stamp, rank, seq)}, ".")
}
func (s *server) searchPoint(viewer string, req updatesSearchRequest, now time.Time) (updatesSearchPoint, error) {
	if req.Cursor == "" {
		return updatesSearchPoint{now.UnixMicro(), 1000001, 9223372036854775807}, nil
	}
	parts := strings.Split(req.Cursor, ".")
	if len(parts) == 5 && parts[0] == "s1" {
		stamp, e1 := strconv.ParseInt(parts[1], 10, 64)
		rank, e2 := strconv.Atoi(parts[2])
		seq, e3 := strconv.ParseInt(parts[3], 10, 64)
		p := updatesSearchPoint{stamp, rank, seq}
		if e1 == nil && e2 == nil && e3 == nil && stamp <= now.Add(5*time.Second).UnixMicro() && stamp >= now.Add(-15*time.Minute).UnixMicro() &&
			rank >= 0 && rank <= 1000000 && seq > 0 && hmac.Equal([]byte(s.searchPageToken(viewer, req, p)), []byte(req.Cursor)) {
			return p, nil
		}
	}
	return updatesSearchPoint{}, fail(409, "This search page has changed or expired. Start the search again.")
}

// POST prevents phrases appearing in URL histories or normal request-path logs.
// No search history, impressions or analytics rows are written by this read.
func (s *server) updatesSearchReview(w http.ResponseWriter, r *http.Request) error {
	viewer, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var req updatesSearchRequest
	if err = decode(w, r, &req); err != nil {
		return err
	}
	req.Query = strings.TrimSpace(req.Query)
	if !validUpdatesSearchPhrase(req.Query) || !updatesPublicationUUID.MatchString(req.Request) ||
		len(req.Cursor) > 160 || (req.Open != "" && (!nativeCursorID.MatchString(req.Open) || req.Cursor != "")) {
		return fail(400, "Enter a valid search for public updates.")
	}
	point, err := s.searchPoint(viewer, req, time.Now())
	if err != nil {
		return err
	}
	return s.withUpdatesDiscovery(w, r, viewer, func(r *http.Request) error {
		ctx := r.Context()
		if e := s.throttle(ctx, "updates-search", viewer, 40, time.Minute); e != nil {
			return e
		}
		tx, e := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
		if e != nil {
			return e
		}
		defer tx.Rollback()
		if e = validSession(ctx, tx, r, viewer); e != nil {
			return e
		}
		var raw []byte
		if e = tx.QueryRowContext(ctx, updatesPublicSearchSQL, viewer, req.Query, point.rank, point.seq, point.created, req.Open).Scan(&raw); e != nil {
			return e
		}
		var page struct {
			Items []json.RawMessage `json:"items"`
			Next  *string           `json:"next"`
		}
		if e = json.Unmarshal(raw, &page); e != nil {
			return e
		}
		if req.Open != "" && len(page.Items) != 1 {
			return fail(404, "This update is no longer available in this search.")
		}
		var next *string
		if page.Next != nil {
			a, b, ok := strings.Cut(*page.Next, ":")
			rank, e1 := strconv.Atoi(a)
			seq, e2 := strconv.ParseInt(b, 10, 64)
			if !ok || e1 != nil || e2 != nil || rank < 0 || rank > 1000000 || seq <= 0 {
				return fail(503, "Search is unavailable.")
			}
			value := s.searchPageToken(viewer, req, updatesSearchPoint{point.created, rank, seq})
			next = &value
		}
		if e = tx.Commit(); e != nil {
			return e
		}
		respond(w, 200, map[string]any{"viewerId": viewer, "requestId": req.Request, "requestedCursor": req.Cursor, "openId": req.Open, "items": page.Items, "next": next})
		return nil
	})
}
