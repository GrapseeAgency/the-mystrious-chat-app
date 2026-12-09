package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
)

// Following in Updates is a private reader setting. It is not a connection request,
// an identity reveal, or an entitlement to see a private post.
type updateFollowState struct {
	Viewer       string `json:"viewerId"`
	Author       string `json:"authorId"`
	Post         string `json:"postId"`
	Role         string `json:"role"`
	Relationship string `json:"relationship"`
	Enabled      bool   `json:"enabled"`
	Revision     int64  `json:"revision"`
}

const updatesFollowCard = `SELECT jsonb_build_object('review',jsonb_build_object(
 'viewerId',$1::text,'authorId',a.id,'postId',p.id,'role',$4::text,'relationship','following',
 'enabled',EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=a.id),
 'revision',coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)),
 'author',` + updatesAuthorProjection + `) FROM update_posts p JOIN accounts a ON a.id=$2
 WHERE p.id=$3 AND a.id<>$1 AND p.kind<>'reply' AND update_author_audience($1,a.id,'public')
 AND CASE WHEN $4='reposter' THEN p.kind='repost' AND a.id=p.author_id
          ELSE a.id=CASE WHEN p.kind='repost' THEN (SELECT original.author_id FROM update_posts original WHERE original.id=p.original_id)
                         ELSE p.author_id END END AND ` + updatesFeedEligible

func (s *server) updatesFollowReview(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	peer := r.PathValue("peer")
	post, role := r.URL.Query().Get("post"), r.URL.Query().Get("role")
	if !nativeCursorID.MatchString(peer) || !nativeCursorID.MatchString(post) || peer == owner || !oneOf(role, "author", "reposter") {
		return fail(404, "Account unavailable.")
	}
	if r.Method == "GET" {
		return s.updatesTimedSurface(w, r, owner, updatesFollowCard, peer, post, role)
	}
	var in struct {
		Expected json.RawMessage `json:"expected"`
		Enabled  *bool           `json:"enabled"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	var expected updateFollowState
	var required struct {
		Enabled  *bool  `json:"enabled"`
		Revision *int64 `json:"revision"`
	}
	if in.Enabled == nil || json.Unmarshal(in.Expected, &expected) != nil || json.Unmarshal(in.Expected, &required) != nil ||
		required.Enabled == nil || required.Revision == nil || expected.Revision < 0 || expected.Relationship != "following" {
		return fail(400, "Review the current Updates follow state.")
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
	// A repost's author can differ from the original author. Lock both post rows
	// before a new eligibility statement so queueing behind a withdrawal cannot revive it.
	var held int
	if err = tx.QueryRowContext(ctx, `SELECT count(*) FROM (SELECT id FROM update_posts WHERE id=$1 OR id=
        (SELECT original_id FROM update_posts WHERE id=$1) ORDER BY id COLLATE "C" FOR SHARE) held`, post).Scan(&held); err != nil {
		return err
	}
	var current updateFollowState
	var raw []byte
	err = tx.QueryRowContext(ctx, "SELECT payload->'review' FROM ("+updatesFollowCard+") card(payload)", owner, peer, post, role).Scan(&raw)
	if errors.Is(err, sql.ErrNoRows) {
		return fail(404, "Account unavailable.")
	}
	if err != nil {
		return err
	}
	if err = json.Unmarshal(raw, &current); err != nil {
		return err
	}
	same := expected == current
	projected := expected
	projected.Enabled = current.Enabled
	projected.Revision = current.Revision
	already := projected == current && current.Enabled == *in.Enabled && expected.Enabled != current.Enabled &&
		expected.Revision < current.Revision && current.Revision-expected.Revision == 1
	if !same && !already {
		return fail(409, "Your Updates follow state changed. Review it again.")
	}
	resolution := "alreadyCurrent"
	if same && current.Enabled != *in.Enabled {
		changed, e := setUpdatesFollow(ctx, tx, owner, peer, *in.Enabled)
		if e != nil {
			return e
		}
		if !changed {
			return fail(409, "Your Updates follow state changed. Review it again.")
		}
		current.Enabled = *in.Enabled
		current.Revision++
		resolution = "changed"
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"review": current, "outcome": resolution})
	return nil
}

// The caller holds both account locks. Legacy and reviewed writes must advance
// the same generation, but a retry must not throw away a reader's ranked page.
func setUpdatesFollow(ctx context.Context, tx *sql.Tx, owner, peer string, enabled bool) (bool, error) {
	var result sql.Result
	var err error
	if enabled {
		var available, capped bool
		err = tx.QueryRowContext(ctx, `SELECT update_author_audience($1,$2,'public'),
            (SELECT count(*)>=5000 AND NOT coalesce(bool_or(author_id=$2),false) FROM update_follows WHERE viewer_id=$1)`, owner, peer).Scan(&available, &capped)
		if err != nil {
			return false, err
		}
		if !available {
			return false, fail(404, "Account unavailable.")
		}
		if capped {
			return false, fail(409, "Following limit reached.")
		}
		result, err = tx.ExecContext(ctx, "INSERT INTO update_follows(viewer_id,author_id) VALUES($1,$2) ON CONFLICT DO NOTHING", owner, peer)
	} else {
		result, err = tx.ExecContext(ctx, "DELETE FROM update_follows WHERE viewer_id=$1 AND author_id=$2", owner, peer)
	}
	if err != nil {
		return false, err
	}
	n, err := result.RowsAffected()
	if err != nil || n == 0 {
		return false, err
	}
	return true, advanceUpdatesSocialRevision(ctx, tx, owner)
}

func advanceUpdatesSocialRevision(ctx context.Context, tx *sql.Tx, owner string) error {
	if _, err := tx.ExecContext(ctx, `INSERT INTO update_feed_preferences(viewer_id,rank_revision) VALUES($1,1)
        ON CONFLICT(viewer_id) DO UPDATE SET rank_revision=update_feed_preferences.rank_revision+1`, owner); err != nil {
		return err
	}
	_, err := tx.ExecContext(ctx, "DELETE FROM update_feed_pages WHERE viewer_id=$1", owner)
	return err
}
