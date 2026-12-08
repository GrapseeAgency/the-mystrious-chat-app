package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"unicode/utf8"
)

const updatesPath = "/api/v2/updates"

var updatesLanguageRE = regexp.MustCompile(`^[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}$`)

func (s *server) registerUpdates(m *http.ServeMux) {
	endpoints := []struct {
		pattern string
		handler endpoint
	}{
		{"GET " + updatesPath + "/feed", s.updatesFeed},
		{"GET " + updatesPath + "/feed/freshness", s.updatesFollowingFreshness},
		{"POST " + updatesPath + "/feed/impressions", s.updatesObserveFeed},
		{"GET " + updatesPath + "/topics", s.updatesTopics},
		{"GET " + updatesPath + "/authors/{author}/posts", s.updatesAuthorTimeline},
		{"GET " + updatesPath + "/search", s.updatesSearch},
		{"GET " + updatesPath + "/trends", s.updatesTrends},
		{"GET " + updatesPath + "/interests", s.updatesInterests},
		{"GET " + updatesPath + "/preferences", s.updatesPreferences},
		{"PUT " + updatesPath + "/preferences", s.updatesPreferences},
		{"PUT " + updatesPath + "/interests", s.updatesInterests},
		{"GET " + updatesPath + "/following", s.updatesRelationshipsRead},
		{"GET " + updatesPath + "/mutes", s.updatesRelationshipsRead},
		{"PUT " + updatesPath + "/following/{peer}", s.updatesRelationship},
		{"PUT " + updatesPath + "/mutes/{peer}", s.updatesRelationship},
		{"POST " + updatesPath + "/posts", s.updatesCreate},
		{"GET " + updatesPath + "/draft", s.updatesDraft},
		{"PUT " + updatesPath + "/draft", s.updatesDraft},
		{"PUT " + updatesPath + "/posts/{post}/restrict", s.updatesRestrict},
		{"GET " + updatesPath + "/posts/{post}", s.updatesPost},
		{"DELETE " + updatesPath + "/posts/{post}", s.updatesPost},
		{"GET " + updatesPath + "/posts/{post}/replies", s.updatesReplies},
		{"PUT " + updatesPath + "/posts/{post}/signals/{signal}", s.updatesSignal},
		{"POST " + updatesPath + "/posts/{post}/report", s.updatesReport},
		{"GET " + updatesPath + "/posts/{post}/report", s.updatesReportReceipt},
		{"POST " + updatesPath + "/media", s.updatesUpload},
		{"POST " + updatesPath + "/media/metadata", s.updatesMediaMetadata},
		{"GET " + updatesPath + "/media/{media}", s.updatesReadMedia},
	}
	if s.updatesTextSchema {
		route(m, "GET "+updatesPath+"/posts/{post}/text", s.updatesPostText)
		if s.updatesTextEnabled {
			route(m, "PUT "+updatesPath+"/posts/{post}/text", s.updatesPostText)
		}
	}
	if s.updatesActivityEnabled {
		route(m, "GET "+updatesPath+"/activity", s.updatesAccountActivity)
		route(m, "GET "+updatesPath+"/activity/unread", s.updatesActivityUnread)
		route(m, "PUT "+updatesPath+"/activity/read", s.updatesReadActivityBatch)
		route(m, "PUT "+updatesPath+"/activity/{event}/read", s.updatesReadActivity)
	}
	if s.updatesAppealsEnabled {
		route(m, "GET "+updatesPath+"/moderation", s.updatesModerationCases)
		route(m, "GET "+updatesPath+"/posts/{post}/appeal/{hold}", s.updatesModerationAppeal)
		route(m, "PUT "+updatesPath+"/posts/{post}/appeal/{hold}", s.updatesModerationAppeal)
	}
	for _, e := range endpoints {
		route(m, e.pattern, e.handler)
	}
}
func (s *server) updatesActor(w http.ResponseWriter, r *http.Request) (string, error) {
	privateNativeMessageResponse(w)
	return s.actor(r)
}

const updatesAuthorProjection = `jsonb_build_object(
 'id',a.id,'name',a.name,'username',a.username,'color',a.color,
 'avatar',CASE WHEN a.avatar_path ~ '^/api/uploads/[A-Za-z0-9_-]{1,96}[.](jpg|png|webp) THEN a.avatar_path END)`

const updatesProjection = `jsonb_build_object(
 'id',p.id,'kind',p.kind,'audience',p.audience,'body',p.body,'createdAt',p.created_at,
 'parentId',p.parent_id,'language',p.language,'author',` + updatesAuthorProjection + `,
 'original', (SELECT jsonb_build_object('id',o.id,'body',CASE WHEN p.kind='repost' THEN o.body ELSE left(o.body,400) END,
   'author',` + updatesAuthorProjection + `,
   'media',CASE WHEN p.kind='repost' THEN coalesce((SELECT jsonb_agg(jsonb_build_object('id',m.id,'mime',m.mime,'description',m.description,'hasPoster',m.poster IS NOT NULL,'durationMs',m.duration_ms) ORDER BY m.ordinal)
    FROM update_media m WHERE m.post_id=o.id),'[]'::jsonb) ELSE '[]'::jsonb END)
  FROM update_posts o JOIN accounts a ON a.id=o.author_id WHERE o.id=p.original_id AND update_visible($1,o.id)),
 'originalUnavailable', p.kind IN ('quote','repost') AND NOT coalesce(update_visible($1,p.original_id),false),
 'media',coalesce((SELECT jsonb_agg(jsonb_build_object('id',m.id,'mime',m.mime,'description',m.description,'hasPoster',m.poster IS NOT NULL,'durationMs',m.duration_ms) ORDER BY m.ordinal)
   FROM update_media m WHERE m.post_id=p.id),'[]'::jsonb),
 'topics',coalesce((SELECT jsonb_agg(t.topic ORDER BY t.topic) FROM update_post_topics t WHERE t.post_id=p.id),'[]'::jsonb),
 'nodded',EXISTS(SELECT 1 FROM update_signals x WHERE x.viewer_id=$1 AND x.post_id=p.id AND x.kind='nod'),
 'saved',EXISTS(SELECT 1 FROM update_signals x WHERE x.viewer_id=$1 AND x.post_id=p.id AND x.kind='save')
 )`

const updatesReadable = `update_visible($1,p.id) AND (p.kind<>'repost' OR update_visible($1,p.original_id))`
const updatesFeedEligible = updatesReadable + ` AND NOT EXISTS(
 SELECT 1 FROM update_mutes m WHERE m.viewer_id=$1 AND (
 m.author_id=p.author_id OR m.author_id=(SELECT o.author_id FROM update_posts o WHERE o.id=p.original_id)))
 AND NOT EXISTS(SELECT 1 FROM update_signals x WHERE x.viewer_id=$1 AND (x.post_id=p.id OR x.post_id=p.original_id) AND x.kind IN ('hide','not-interested'))`

const updatesDiscoveryEligible = updatesFeedEligible +
	` AND update_recommendation_clear(coalesce(p.original_id,p.id),$1)
  AND update_recommendation_clear(p.id,$1)`
const updatesSnapshotEligible = updatesFeedEligible +
	` AND ((EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=p.author_id))
  OR (update_recommendation_clear(coalesce(p.original_id,p.id),$1) AND update_recommendation_clear(p.id,$1)))`

func (s *server) updatesResponse(w http.ResponseWriter, r *http.Request, owner, query string, args ...any) error {
	tx, err := s.db.BeginTx(r.Context(), &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(r.Context(), tx, r, owner); err != nil {
		return err
	}
	var raw json.RawMessage
	err = tx.QueryRowContext(r.Context(), query, append([]any{owner}, args...)...).Scan(&raw)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Update unavailable.")
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	if r.URL.Path == updatesPath+"/feed" {
		raw, err = s.signUpdatesFeed(owner, raw)
		if err != nil {
			return err
		}
	}
	respond(w, 200, raw)
	return nil
}

type updatesMediaInput struct {
	ID          string `json:"id"`
	Description string `json:"description"`
}
type updatesPostInput struct {
	ClientID      string              `json:"clientId"`
	Body          string              `json:"body"`
	Audience      string              `json:"audience"`
	Kind          string              `json:"kind"`
	ParentID      string              `json:"parentId"`
	OriginalID    string              `json:"originalId"`
	Media         []updatesMediaInput `json:"media"`
	Topics        []string            `json:"topics"`
	Language      string              `json:"language,omitempty"`
	DraftRevision *int64              `json:"draftRevision,omitempty"`
}

func updatesTopicCheck(ctx context.Context, tx *sql.Tx, id string) error {
	var ok bool
	if err := tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM update_topics WHERE slug=$1 AND enabled)", id).Scan(&ok); err != nil {
		return err
	}
	if !ok {
		return fail(400, "Choose available interest categories.")
	}
	return nil
}
func (s *server) updatesCreate(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var in updatesPostInput
	if err = decode(w, r, &in); err != nil {
		return err
	}
	in.Body = strings.TrimSpace(in.Body)
	in.Language = strings.ToLower(strings.TrimSpace(in.Language))
	if in.Language != "" && !updatesLanguageRE.MatchString(in.Language) {
		return fail(400, "Use a valid language tag.")
	}
	if in.Kind == "" {
		in.Kind = "post"
	}
	if !clientIDRE.MatchString(in.ClientID) || !oneOf(in.Audience, "public", "connections") ||
		!oneOf(in.Kind, "post", "reply", "quote", "repost") || utf8.RuneCountInString(in.Body) > 5000 || len(in.Media) > 8 || len(in.Topics) > 5 ||
		((in.Kind == "reply") != (in.ParentID != "")) || ((in.Kind == "quote" || in.Kind == "repost") != (in.OriginalID != "")) ||
		(in.Kind == "repost" && (in.Body != "" || len(in.Media) > 0 || len(in.Topics) > 0)) ||
		(in.Kind != "repost" && in.Body == "" && len(in.Media) == 0) {
		return fail(400, "Invalid post, audience, or attachment list.")
	}
	for _, id := range []string{in.ParentID, in.OriginalID} {
		if id != "" && !nativeCursorID.MatchString(id) {
			return fail(400, "Invalid reference.")
		}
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
	raw, err := json.Marshal(in)
	if err != nil {
		return err
	}
	hash := s.digest("updates-post-v1", owner, string(raw))
	var existing, existingHash string
	err = tx.QueryRowContext(ctx, "SELECT id,intent_hash FROM update_posts WHERE author_id=$1 AND client_id=$2", owner, in.ClientID).Scan(&existing, &existingHash)
	if err == nil {
		if existingHash != hash {
			return fail(409, "This operation belongs to a different post.")
		}
		if err = tx.Commit(); err != nil {
			return err
		}
		respond(w, 200, map[string]any{"id": existing, "replayed": true})
		return nil
	}
	if !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	if in.DraftRevision != nil {
		var rev int64
		err = tx.QueryRowContext(ctx, "SELECT revision FROM update_drafts WHERE owner_id=$1 AND payload IS NOT NULL", owner).Scan(&rev)
		if errors.Is(err, sql.ErrNoRows) || err == nil && rev != *in.DraftRevision {
			return fail(409, "Draft changed. Refresh before publishing.")
		}
		if err != nil {
			return err
		}
	}
	var burst bool
	if err = tx.QueryRowContext(ctx, "SELECT count(*)>=15 FROM update_posts WHERE author_id=$1 AND created_at>now()-interval '1 minute'", owner).Scan(&burst); err != nil {
		return err
	}
	if burst {
		return fail(429, "Too many updates. Try again shortly.")
	}
	target := in.ParentID
	if target == "" {
		target = in.OriginalID
	}
	if target != "" {
		var kind string
		err = tx.QueryRowContext(ctx, "SELECT kind FROM update_posts WHERE id=$1 FOR SHARE", target).Scan(&kind)
		if errors.Is(err, sql.ErrNoRows) {
			return fail(404, "Update unavailable.")
		}
		if err != nil {
			return err
		}
		// A separate statement takes a fresh snapshot after any row-lock
		// wait, so visibility reflects a hold or audience change that just committed.
		var visible bool
		if err = tx.QueryRowContext(ctx, "SELECT update_visible($1,$2)", owner, target).Scan(&visible); err != nil {
			return err
		}
		if !visible {
			return fail(404, "Update unavailable.")
		}
		// Responses attach directly to a visible post; repost wrappers never become a reference chain.
		if kind == "reply" || kind == "repost" || ((in.Kind == "quote" || in.Kind == "repost") && kind == "quote") {
			return fail(400, "Use the original update.")
		}
	}
	if in.Kind == "repost" {
		err = tx.QueryRowContext(ctx, "SELECT id FROM update_posts WHERE author_id=$1 AND original_id=$2 AND kind='repost' AND deleted_at IS NULL", owner, in.OriginalID).Scan(&existing)
		if err == nil {
			return fail(409, "You already reposted this update.")
		}
		if !errors.Is(err, sql.ErrNoRows) {
			return err
		}
	}
	id, err := randomHex(18)
	if err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `INSERT INTO update_posts(id,author_id,audience,kind,parent_id,original_id,body,client_id,intent_hash,language)
  VALUES($1,$2,$3,$4,nullif($5,''),nullif($6,''),$7,$8,$9,nullif($10,''))`, id, owner, in.Audience, in.Kind, in.ParentID, in.OriginalID, in.Body, in.ClientID, hash, in.Language)
	if err != nil {
		return err
	}
	for ordinal, m := range in.Media {
		if !nativeCursorID.MatchString(m.ID) || utf8.RuneCountInString(m.Description) > 1000 {
			return fail(400, "Invalid media description or ID.")
		}
		result, err := tx.ExecContext(ctx, `UPDATE update_media SET post_id=$1,ordinal=$2,description=$3
   WHERE id=$4 AND owner_id=$5 AND post_id IS NULL AND created_at>now()-interval '1 day'`, id, ordinal, m.Description, m.ID, owner)
		if err != nil {
			return err
		}
		changed, err := result.RowsAffected()
		if err != nil {
			return err
		}
		if changed != 1 {
			return fail(409, "Attachment expired, already used, or unavailable.")
		}
	}
	for _, t := range in.Topics {
		if err = updatesTopicCheck(ctx, tx, t); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, "INSERT INTO update_post_topics(post_id,topic) VALUES($1,$2) ON CONFLICT DO NOTHING", id, t); err != nil {
			return err
		}
	}

	if in.DraftRevision != nil {
		if _, err = tx.ExecContext(ctx, "UPDATE update_drafts SET revision=revision+1,payload=NULL,changed_at=now() WHERE owner_id=$1", owner); err != nil {
			return err
		}
	}
	if target != "" && s.updatesActivityEnabled {
		if err = enqueueUpdatesActivity(ctx, tx, id, target); err != nil {
			return err
		}
	}
	if target != "" && oneOf(in.Kind, "reply", "repost") {
		if err = observeUpdatesOutcome(ctx, tx, owner, target, in.Kind); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 201, map[string]any{"id": id, "replayed": false})
	return nil
}

func (s *server) updatesPost(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id := r.PathValue("post")
	if !nativeCursorID.MatchString(id) {
		return fail(404, "Update unavailable.")
	}
	if r.Method == "GET" {
		return s.updatesResponse(w, r, owner, `SELECT `+updatesProjection+` FROM update_posts p JOIN accounts a ON a.id=p.author_id WHERE p.id=$2 AND `+updatesReadable, id)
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
	err = tx.QueryRowContext(ctx, `UPDATE update_posts SET deleted_at=coalesce(deleted_at,clock_timestamp()),body='',language=NULL
  WHERE id=$2 AND author_id=$1 RETURNING id`, owner, id).Scan(&found)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Update unavailable.")
	}
	if err != nil {
		return err
	}
	for _, q := range []string{
		"DELETE FROM update_media WHERE post_id=$1",
		"DELETE FROM update_post_topics WHERE post_id=$1",
	} {
		if _, err = tx.ExecContext(ctx, q, found); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(204)
	return nil
}

func updatesBefore(r *http.Request) (int64, error) {
	raw := r.URL.Query().Get("before")
	if raw == "" {
		return 9223372036854775807, nil
	}
	n, e := strconv.ParseInt(raw, 10, 64)
	if e != nil || n < 1 {
		return 0, fail(400, "Invalid page cursor.")
	}
	return n, nil
}
func (s *server) updatesReplies(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if r.URL.Query().Get("order") == "relevant" {
		return s.updatesRelevantReplies(w, r, owner)
	}
	if order := r.URL.Query().Get("order"); order != "" && order != "latest" {
		return fail(400, "Unknown reply order.")
	}
	before, err := updatesBefore(r)
	if err != nil {
		return err
	}
	return s.updatesResponse(w, r, owner, `WITH pg AS (
 SELECT p.seq,`+updatesProjection+` AS item FROM update_posts p JOIN accounts a ON a.id=p.author_id
  WHERE p.parent_id=$2 AND p.seq<$3 AND `+updatesFeedEligible+` ORDER BY p.seq DESC LIMIT 31
 ) SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM (SELECT * FROM pg ORDER BY seq DESC LIMIT 30) shown),'[]'::jsonb),
 'nextBefore',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT seq::text FROM pg ORDER BY seq DESC OFFSET 29 LIMIT 1) END)
 WHERE update_visible($1,$2) AND EXISTS(SELECT 1 FROM update_posts WHERE id=$2 AND kind NOT IN ('repost','reply'))`, r.PathValue("post"), before)
}
 THEN a.avatar_path END)`

const updatesProjection = `jsonb_build_object(
 'id',p.id,'kind',p.kind,'audience',p.audience,'body',p.body,'createdAt',p.created_at,
 'parentId',p.parent_id,'language',p.language,'author',` + updatesAuthorProjection + `,
 'original', (SELECT jsonb_build_object('id',o.id,'body',CASE WHEN p.kind='repost' THEN o.body ELSE left(o.body,400) END,
   'author',` + updatesAuthorProjection + `,
   'media',CASE WHEN p.kind='repost' THEN coalesce((SELECT jsonb_agg(jsonb_build_object('id',m.id,'mime',m.mime,'description',m.description,'hasPoster',m.poster IS NOT NULL,'durationMs',m.duration_ms) ORDER BY m.ordinal)
    FROM update_media m WHERE m.post_id=o.id),'[]'::jsonb) ELSE '[]'::jsonb END)
  FROM update_posts o JOIN accounts a ON a.id=o.author_id WHERE o.id=p.original_id AND update_visible($1,o.id)),
 'originalUnavailable', p.kind IN ('quote','repost') AND NOT coalesce(update_visible($1,p.original_id),false),
 'media',coalesce((SELECT jsonb_agg(jsonb_build_object('id',m.id,'mime',m.mime,'description',m.description,'hasPoster',m.poster IS NOT NULL,'durationMs',m.duration_ms) ORDER BY m.ordinal)
   FROM update_media m WHERE m.post_id=p.id),'[]'::jsonb),
 'topics',coalesce((SELECT jsonb_agg(t.topic ORDER BY t.topic) FROM update_post_topics t WHERE t.post_id=p.id),'[]'::jsonb),
 'nodded',EXISTS(SELECT 1 FROM update_signals x WHERE x.viewer_id=$1 AND x.post_id=p.id AND x.kind='nod'),
 'saved',EXISTS(SELECT 1 FROM update_signals x WHERE x.viewer_id=$1 AND x.post_id=p.id AND x.kind='save')
 )`

const updatesReadable = `update_visible($1,p.id) AND (p.kind<>'repost' OR update_visible($1,p.original_id))`
const updatesFeedEligible = updatesReadable + ` AND NOT EXISTS(
 SELECT 1 FROM update_mutes m WHERE m.viewer_id=$1 AND (
 m.author_id=p.author_id OR m.author_id=(SELECT o.author_id FROM update_posts o WHERE o.id=p.original_id)))
 AND NOT EXISTS(SELECT 1 FROM update_signals x WHERE x.viewer_id=$1 AND (x.post_id=p.id OR x.post_id=p.original_id) AND x.kind IN ('hide','not-interested'))`

const updatesDiscoveryEligible = updatesFeedEligible +
	` AND update_recommendation_clear(coalesce(p.original_id,p.id),$1)
  AND update_recommendation_clear(p.id,$1)`
const updatesSnapshotEligible = updatesFeedEligible +
	` AND ((EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=p.author_id))
  OR (update_recommendation_clear(coalesce(p.original_id,p.id),$1) AND update_recommendation_clear(p.id,$1)))`

func (s *server) updatesResponse(w http.ResponseWriter, r *http.Request, owner, query string, args ...any) error {
	tx, err := s.db.BeginTx(r.Context(), &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(r.Context(), tx, r, owner); err != nil {
		return err
	}
	var raw json.RawMessage
	err = tx.QueryRowContext(r.Context(), query, append([]any{owner}, args...)...).Scan(&raw)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Update unavailable.")
	}
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	if r.URL.Path == updatesPath+"/feed" {
		raw, err = s.signUpdatesFeed(owner, raw)
		if err != nil {
			return err
		}
	}
	respond(w, 200, raw)
	return nil
}

type updatesMediaInput struct {
	ID          string `json:"id"`
	Description string `json:"description"`
}
type updatesPostInput struct {
	ClientID      string              `json:"clientId"`
	Body          string              `json:"body"`
	Audience      string              `json:"audience"`
	Kind          string              `json:"kind"`
	ParentID      string              `json:"parentId"`
	OriginalID    string              `json:"originalId"`
	Media         []updatesMediaInput `json:"media"`
	Topics        []string            `json:"topics"`
	Language      string              `json:"language,omitempty"`
	DraftRevision *int64              `json:"draftRevision,omitempty"`
}

func updatesTopicCheck(ctx context.Context, tx *sql.Tx, id string) error {
	var ok bool
	if err := tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM update_topics WHERE slug=$1 AND enabled)", id).Scan(&ok); err != nil {
		return err
	}
	if !ok {
		return fail(400, "Choose available interest categories.")
	}
	return nil
}
func (s *server) updatesCreate(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var in updatesPostInput
	if err = decode(w, r, &in); err != nil {
		return err
	}
	in.Body = strings.TrimSpace(in.Body)
	in.Language = strings.ToLower(strings.TrimSpace(in.Language))
	if in.Language != "" && !updatesLanguageRE.MatchString(in.Language) {
		return fail(400, "Use a valid language tag.")
	}
	if in.Kind == "" {
		in.Kind = "post"
	}
	if !clientIDRE.MatchString(in.ClientID) || !oneOf(in.Audience, "public", "connections") ||
		!oneOf(in.Kind, "post", "reply", "quote", "repost") || utf8.RuneCountInString(in.Body) > 5000 || len(in.Media) > 8 || len(in.Topics) > 5 ||
		((in.Kind == "reply") != (in.ParentID != "")) || ((in.Kind == "quote" || in.Kind == "repost") != (in.OriginalID != "")) ||
		(in.Kind == "repost" && (in.Body != "" || len(in.Media) > 0 || len(in.Topics) > 0)) ||
		(in.Kind != "repost" && in.Body == "" && len(in.Media) == 0) {
		return fail(400, "Invalid post, audience, or attachment list.")
	}
	for _, id := range []string{in.ParentID, in.OriginalID} {
		if id != "" && !nativeCursorID.MatchString(id) {
			return fail(400, "Invalid reference.")
		}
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
	raw, err := json.Marshal(in)
	if err != nil {
		return err
	}
	hash := s.digest("updates-post-v1", owner, string(raw))
	var existing, existingHash string
	err = tx.QueryRowContext(ctx, "SELECT id,intent_hash FROM update_posts WHERE author_id=$1 AND client_id=$2", owner, in.ClientID).Scan(&existing, &existingHash)
	if err == nil {
		if existingHash != hash {
			return fail(409, "This operation belongs to a different post.")
		}
		if err = tx.Commit(); err != nil {
			return err
		}
		respond(w, 200, map[string]any{"id": existing, "replayed": true})
		return nil
	}
	if !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	if in.DraftRevision != nil {
		var rev int64
		err = tx.QueryRowContext(ctx, "SELECT revision FROM update_drafts WHERE owner_id=$1 AND payload IS NOT NULL", owner).Scan(&rev)
		if errors.Is(err, sql.ErrNoRows) || err == nil && rev != *in.DraftRevision {
			return fail(409, "Draft changed. Refresh before publishing.")
		}
		if err != nil {
			return err
		}
	}
	var burst bool
	if err = tx.QueryRowContext(ctx, "SELECT count(*)>=15 FROM update_posts WHERE author_id=$1 AND created_at>now()-interval '1 minute'", owner).Scan(&burst); err != nil {
		return err
	}
	if burst {
		return fail(429, "Too many updates. Try again shortly.")
	}
	target := in.ParentID
	if target == "" {
		target = in.OriginalID
	}
	if target != "" {
		var kind string
		err = tx.QueryRowContext(ctx, "SELECT kind FROM update_posts WHERE id=$1 FOR SHARE", target).Scan(&kind)
		if errors.Is(err, sql.ErrNoRows) {
			return fail(404, "Update unavailable.")
		}
		if err != nil {
			return err
		}
		// A separate statement takes a fresh snapshot after any row-lock
		// wait, so visibility reflects a hold or audience change that just committed.
		var visible bool
		if err = tx.QueryRowContext(ctx, "SELECT update_visible($1,$2)", owner, target).Scan(&visible); err != nil {
			return err
		}
		if !visible {
			return fail(404, "Update unavailable.")
		}
		// Responses attach directly to a visible post; repost wrappers never become a reference chain.
		if kind == "reply" || kind == "repost" || ((in.Kind == "quote" || in.Kind == "repost") && kind == "quote") {
			return fail(400, "Use the original update.")
		}
	}
	if in.Kind == "repost" {
		err = tx.QueryRowContext(ctx, "SELECT id FROM update_posts WHERE author_id=$1 AND original_id=$2 AND kind='repost' AND deleted_at IS NULL", owner, in.OriginalID).Scan(&existing)
		if err == nil {
			return fail(409, "You already reposted this update.")
		}
		if !errors.Is(err, sql.ErrNoRows) {
			return err
		}
	}
	id, err := randomHex(18)
	if err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `INSERT INTO update_posts(id,author_id,audience,kind,parent_id,original_id,body,client_id,intent_hash,language)
  VALUES($1,$2,$3,$4,nullif($5,''),nullif($6,''),$7,$8,$9,nullif($10,''))`, id, owner, in.Audience, in.Kind, in.ParentID, in.OriginalID, in.Body, in.ClientID, hash, in.Language)
	if err != nil {
		return err
	}
	for ordinal, m := range in.Media {
		if !nativeCursorID.MatchString(m.ID) || utf8.RuneCountInString(m.Description) > 1000 {
			return fail(400, "Invalid media description or ID.")
		}
		result, err := tx.ExecContext(ctx, `UPDATE update_media SET post_id=$1,ordinal=$2,description=$3
   WHERE id=$4 AND owner_id=$5 AND post_id IS NULL AND created_at>now()-interval '1 day'`, id, ordinal, m.Description, m.ID, owner)
		if err != nil {
			return err
		}
		changed, err := result.RowsAffected()
		if err != nil {
			return err
		}
		if changed != 1 {
			return fail(409, "Attachment expired, already used, or unavailable.")
		}
	}
	for _, t := range in.Topics {
		if err = updatesTopicCheck(ctx, tx, t); err != nil {
			return err
		}
		if _, err = tx.ExecContext(ctx, "INSERT INTO update_post_topics(post_id,topic) VALUES($1,$2) ON CONFLICT DO NOTHING", id, t); err != nil {
			return err
		}
	}

	if in.DraftRevision != nil {
		if _, err = tx.ExecContext(ctx, "UPDATE update_drafts SET revision=revision+1,payload=NULL,changed_at=now() WHERE owner_id=$1", owner); err != nil {
			return err
		}
	}
	if target != "" && s.updatesActivityEnabled {
		if err = enqueueUpdatesActivity(ctx, tx, id, target); err != nil {
			return err
		}
	}
	if target != "" && oneOf(in.Kind, "reply", "repost") {
		if err = observeUpdatesOutcome(ctx, tx, owner, target, in.Kind); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 201, map[string]any{"id": id, "replayed": false})
	return nil
}

func (s *server) updatesPost(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	id := r.PathValue("post")
	if !nativeCursorID.MatchString(id) {
		return fail(404, "Update unavailable.")
	}
	if r.Method == "GET" {
		return s.updatesResponse(w, r, owner, `SELECT `+updatesProjection+` FROM update_posts p JOIN accounts a ON a.id=p.author_id WHERE p.id=$2 AND `+updatesReadable, id)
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
	err = tx.QueryRowContext(ctx, `UPDATE update_posts SET deleted_at=coalesce(deleted_at,clock_timestamp()),body=''
  WHERE id=$2 AND author_id=$1 RETURNING id`, owner, id).Scan(&found)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Update unavailable.")
	}
	if err != nil {
		return err
	}
	if _, err = tx.ExecContext(ctx, "DELETE FROM update_media WHERE post_id=$1", id); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(204)
	return nil
}

func updatesBefore(r *http.Request) (int64, error) {
	raw := r.URL.Query().Get("before")
	if raw == "" {
		return 9223372036854775807, nil
	}
	n, e := strconv.ParseInt(raw, 10, 64)
	if e != nil || n < 1 {
		return 0, fail(400, "Invalid page cursor.")
	}
	return n, nil
}
func (s *server) updatesReplies(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if r.URL.Query().Get("order") == "relevant" {
		return s.updatesRelevantReplies(w, r, owner)
	}
	if order := r.URL.Query().Get("order"); order != "" && order != "latest" {
		return fail(400, "Unknown reply order.")
	}
	before, err := updatesBefore(r)
	if err != nil {
		return err
	}
	return s.updatesResponse(w, r, owner, `WITH pg AS (
 SELECT p.seq,`+updatesProjection+` AS item FROM update_posts p JOIN accounts a ON a.id=p.author_id
  WHERE p.parent_id=$2 AND p.seq<$3 AND `+updatesFeedEligible+` ORDER BY p.seq DESC LIMIT 31
 ) SELECT jsonb_build_object('items',coalesce((SELECT jsonb_agg(item ORDER BY seq DESC) FROM (SELECT * FROM pg ORDER BY seq DESC LIMIT 30) shown),'[]'::jsonb),
 'nextBefore',CASE WHEN (SELECT count(*) FROM pg)>30 THEN (SELECT seq::text FROM pg ORDER BY seq DESC OFFSET 29 LIMIT 1) END)
 WHERE update_visible($1,$2) AND EXISTS(SELECT 1 FROM update_posts WHERE id=$2 AND kind NOT IN ('repost','reply'))`, r.PathValue("post"), before)
}
