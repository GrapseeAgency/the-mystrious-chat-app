package main

import (
	"context"
	"crypto/hmac"
	"database/sql"
	"encoding/json"
	"net/http"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

// A short-lived review of the actor's own live Tree. Neither possession of this proof nor a
// relationship receipt grants access to an image. Frames remain separately authorized.
type profileTreeResidentReview struct {
	Policy int    `json:"policyVersion"`
	Scene  string `json:"sceneKey"`
	Scope  string `json:"scopeKey"`
	Proof  string `json:"proof"`
}
type profileTreeResidentCause struct {
	Version int    `json:"version"`
	Event   string `json:"eventKey"`
	Kind    string `json:"kind"`
	Scene   string `json:"sceneKey"`
	From    string `json:"fromScopeKey"`
	To      string `json:"toScopeKey"`
}

const profileTreeResidentHeader = "X-Tree-Resident-Review"

func (s *server) treeResidentProofEnabled() bool {
	return s.profileTreeEnabled && len(s.secret) >= 16 && os.Getenv("ANUXEVE_PROFILE_TREE_RESIDENT_RECEIPTS") == "1"
}
func (s *server) treeResidentProof(owner, session, scene, scope, deadline string) string {
	return deadline + "." + profileTreeKey(s.secret, "owner-tree-resident-review-v1", owner, session, scene, scope, deadline)
}
func (s *server) treeResidentIssue(w http.ResponseWriter, r *http.Request, owner, subject string, frame profileTreeFrame, ttl int64) {
	if owner != subject || !s.treeResidentProofEnabled() || r.URL.Query().Get("residentReview") != "1" || ttl <= 0 {
		return
	}
	deadline := strconv.FormatInt(time.Now().UnixMilli()+min(int64(5000), ttl), 10)
	w.Header().Set(profileTreeResidentHeader, s.treeResidentProof(owner, hashToken(bearer(r)), frame.SceneKey, frame.ScopeKey, deadline))
}
func (s *server) treeResidentReviewCurrent(owner, session string, review *profileTreeResidentReview, now time.Time) bool {
	if review == nil || review.Policy != 1 || len(review.Scene) != 24 || len(review.Scope) != 24 || len(review.Proof) > 48 {
		return false
	}
	stamp, _, ok := strings.Cut(review.Proof, ".")
	last, err := strconv.ParseInt(stamp, 10, 64)
	if !ok || err != nil || strconv.FormatInt(last, 10) != stamp || last <= now.UnixMilli() || last > now.UnixMilli()+5000 {
		return false
	}
	return hmac.Equal([]byte(review.Proof), []byte(s.treeResidentProof(owner, session, review.Scene, review.Scope, stamp)))
}

// Frame construction and the receipt share this exact projection key; no public tag is
// made from a raw account, relationship ID or tier. Leftovers outside the 32 displayed
// residents and simultaneous changed grants produce no cue.
func profileTreeResidentDelta(render []byte, session, peer, kind string, stories, current []string, seen string) (string, bool) {
	if len(current) > 32 || !oneOf(kind, "accepted", "removed") {
		return "", false
	}
	before := make([]string, 0, len(current)+1)
	member := false
	for _, id := range current {
		if id == peer {
			member = true
		} else {
			before = append(before, id)
		}
	}
	if kind == "accepted" && !member || kind == "removed" && (member || len(current) >= 32) {
		return "", false
	}
	if kind == "removed" {
		before = append(before, peer)
	}
	scope := func(peers []string) string {
		grants := make([]string, 0, len(stories)+len(peers))
		for _, id := range stories {
			grants = append(grants, "story:"+id)
		}
		for _, id := range peers {
			grants = append(grants, "friend:"+id)
		}
		sort.Strings(grants)
		return profileTreeKey([]byte(profileTreeKey(render, "visible-set", grants...)), "session-grant", session)
	}
	if scope(before) != seen {
		return "", false
	}
	return scope(current), true
}

// Called only AFTER the canonical mutation committed, only by the direct actor. An optional
// lookup failure drops the witness, never the ordinary action acknowledgement. No replay,
// GET, auto-accept, block, historical recovery, or frame diff calls this path.
func (s *server) profileTreeResidentCauseFor(ctx context.Context, owner, peer, session string, prior connectionRow,
	op *connectionOperationReceipt, review *profileTreeResidentReview) *profileTreeResidentCause {
	if !s.treeResidentProofEnabled() || op == nil || op.Cancelled || op.Fence == "" || op.ReviewedFence == "" ||
		prior.Revision != op.Reviewed || !s.treeResidentReviewCurrent(owner, session, review, time.Now()) {
		return nil
	}
	kind := ""
	if op.Action == "accept" && prior.view(owner) == "incoming" && op.State == "connected" {
		kind = "accepted"
	}
	if op.Action == "remove" && prior.view(owner) == "connected" && op.State == "none" {
		kind = "removed"
	}
	if kind == "" {
		return nil
	}
	work, cancel := context.WithTimeout(ctx, 350*time.Millisecond)
	defer cancel()
	tx, err := s.db.BeginTx(work, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return nil
	}
	defer tx.Rollback()
	low, high, err := pair(owner, peer)
	if err != nil {
		return nil
	}
	current, err := getConnection(work, tx, low, high)
	if err != nil {
		return nil
	}
	exact, err := readConnectionOperation(work, tx, owner, peer, current)
	if err != nil || exact == nil || *exact != *op {
		return nil
	}
	var secret, storyJSON, peerJSON []byte
	err = tx.QueryRowContext(work, `SELECT st.secret,
 (SELECT coalesce(jsonb_agg(v.id),'[]'::jsonb) FROM
  (SELECT s.id FROM stories s WHERE s.author_id=$1 AND s.expires_at>clock_timestamp() ORDER BY s.created_at DESC,s.id COLLATE "C" LIMIT 32) v),
 (SELECT coalesce(jsonb_agg(r.peer),'[]'::jsonb) FROM (`+profileTreeCurrentResidents+`) r)
 FROM profile_tree_v1.stream st JOIN profile_tree_v1.consent c USING(owner),profile_tree_v1.clock gate
 WHERE st.owner=$1 AND c.active AND gate.singleton AND gate.enabled AND gate.contract=1
 AND EXISTS(SELECT 1 FROM sessions WHERE account_id=$1 AND token_hash=$3 AND revoked_at IS NULL AND expires_at>clock_timestamp())
 AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests WHERE owner_id IN($1,$2) AND processing_started_at IS NOT NULL)
 AND NOT EXISTS(SELECT 1 FROM blocks WHERE (blocker=$1 AND blocked=$2) OR (blocker=$2 AND blocked=$1))`, owner, peer, session).Scan(&secret, &storyJSON, &peerJSON)
	if err != nil || len(secret) != 32 {
		return nil
	}
	render := profileTreeDigest(secret, "owner-render")
	if scene := profileTreeKey(render, "render-instance"); scene != review.Scene {
		return nil
	}
	var stories, peers []string
	if json.Unmarshal(storyJSON, &stories) != nil || json.Unmarshal(peerJSON, &peers) != nil {
		return nil
	}
	to, ok := profileTreeResidentDelta(render, session, peer, kind, stories, peers, review.Scope)
	if !ok || tx.Commit() != nil || !s.treeResidentReviewCurrent(owner, session, review, time.Now()) {
		return nil
	}
	return &profileTreeResidentCause{1, profileTreeKey(render, "owner-resident-cause-v1", session, op.Operation, op.Fence, kind), kind, review.Scene, review.Scope, to}
}
