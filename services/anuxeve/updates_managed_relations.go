package main

import (
	"net/http"
	"strconv"
	"strings"
)

func updatesManagementKind(path string) (string, string) {
	if path == updatesPath+"/mutes" || strings.HasPrefix(path, updatesPath+"/mutes/") {
		return "mute", "update_mutes"
	}
	return "following", "update_follows"
}

// The managed list is the viewer's own graph. Withheld accounts have no name,
// username or avatar. A continuation is fenced to the same graph generation.
func (s *server) updatesManagedList(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	kind, table := updatesManagementKind(r.URL.Path)
	after, token := r.URL.Query().Get("after"), r.URL.Query().Get("revision")
	revision := int64(-1)
	if after != "" {
		var e error
		revision, e = strconv.ParseInt(token, 10, 64)
		if !nativeCursorID.MatchString(after) || e != nil || revision < 0 || strconv.FormatInt(revision, 10) != token {
			return fail(400, "Invalid relationship page.")
		}
	} else if token != "" {
		return fail(400, "Open the first relationship page without a revision.")
	}
	return s.updatesTimedSurface(w, r, owner, `WITH version AS MATERIALIZED (
       SELECT coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0) AS rev
    ), page AS MATERIALIZED (
       SELECT author_id COLLATE "C" AS author_id FROM `+table+`
       WHERE viewer_id=$1 AND author_id COLLATE "C">$2::text COLLATE "C" ORDER BY author_id COLLATE "C" LIMIT 51
    ), shown AS MATERIALIZED (
       SELECT p.author_id,jsonb_build_object('authorId',p.author_id,'profile',(SELECT jsonb_build_object('id',a.id,'name',a.name,'username',a.username)
        FROM accounts a WHERE a.id=p.author_id AND update_author_audience($1,a.id,'public'))) AS item
       FROM (SELECT author_id FROM page ORDER BY author_id LIMIT 50)p
    ) SELECT jsonb_build_object('viewerId',$1::text,'relationship',$3::text,'revision',v.rev,'requestedAfter',nullif($2::text,''),
      'items',coalesce((SELECT jsonb_agg(item ORDER BY author_id) FROM shown),'[]'::jsonb),
      'nextAfter',CASE WHEN (SELECT count(*) FROM page)>50 THEN (SELECT max(author_id) FROM shown) END)
     FROM version v WHERE $4::bigint<0 OR $4=v.rev`, after, kind, revision)
}

type updateManagedRemoval struct {
	Viewer   string `json:"viewerId"`
	Author   string `json:"authorId"`
	Kind     string `json:"relationship"`
	Revision *int64 `json:"revision"`
}

// Removal is deliberately one-way. An account can withdraw an existing follow
// or mute without regaining the ability to see an inaccessible profile.
func (s *server) updatesRemoveManaged(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	peer := r.PathValue("peer")
	kind, table := updatesManagementKind(r.URL.Path)
	var in struct {
		Expected updateManagedRemoval `json:"expected"`
		Enabled  *bool                `json:"enabled"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if !nativeCursorID.MatchString(peer) || peer == owner || in.Enabled == nil || *in.Enabled || in.Expected.Revision == nil || *in.Expected.Revision < 0 {
		return fail(400, "Review an existing relationship to remove it.")
	}
	if in.Expected.Viewer != owner || in.Expected.Author != peer || in.Expected.Kind != kind {
		return fail(409, "Your relationship list changed.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	// Does not lock or probe another profile. Only the caller's existing edge can be removed.
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	var current int64
	var exists bool
	if err = tx.QueryRowContext(ctx, `SELECT coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0),
        EXISTS(SELECT 1 FROM `+table+` WHERE viewer_id=$1 AND author_id=$2)`, owner, peer).Scan(&current, &exists); err != nil {
		return err
	}
	reviewed := *in.Expected.Revision
	outcome := "notPresent"
	if exists && current == reviewed {
		result, e := tx.ExecContext(ctx, "DELETE FROM "+table+" WHERE viewer_id=$1 AND author_id=$2", owner, peer)
		if e != nil {
			return e
		}
		n, e := result.RowsAffected()
		if e != nil {
			return e
		}
		if n != 1 {
			return fail(409, "Your relationship list changed.")
		}
		if e = advanceUpdatesSocialRevision(ctx, tx, owner); e != nil {
			return e
		}
		current++
		outcome = "removed"
	} else if exists || reviewed >= current || current-reviewed != 1 {
		return fail(409, "Your relationship list changed. Review it again.")
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"viewerId": owner, "authorId": peer, "relationship": kind, "revision": current, "enabled": false, "outcome": outcome})
	return nil
}
