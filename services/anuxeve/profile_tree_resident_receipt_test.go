package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

// Executed only by the existing loopback fixture after its independent guarded bootstrap.
func exerciseTreeResidentCauses(t *testing.T, ctx context.Context, db *sql.DB) {
	const owner, peer, prefix = "fixture_cue_owner", "fixture_cue_peer", "/api/anuxeve/profile-tree/v1/"
	const rel = "/api/anuxeve/connections/"
	t.Setenv("ANUXEVE_PROFILE_TREE_RESIDENT_RECEIPTS", "0")
	token := func(who string) string { return hashToken("fixture-resident-cause:" + who) }
	run := func(q string, args ...any) {
		t.Helper()
		if _, e := db.ExecContext(ctx, q, args...); e != nil {
			t.Fatal(e)
		}
	}
	for _, u := range []string{owner, peer} {
		run("INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style) VALUES($1,$1,$1,$1||'@example.invalid','fixture','2000-01-01','oak')", u)
		run("INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')", hashToken(token(u)), u)
	}
	run("INSERT INTO profile_expression(account_id,visibility,scene_visibility) VALUES($1,'connections','connections')", owner)
	s := &server{db: db, secret: []byte("resident-private-fixture-service-key"), profileTreeEnabled: true}
	h := s.routes()
	call := func(who, method, path string, b any, want int) *httptest.ResponseRecorder {
		t.Helper()
		raw := ""
		if b != nil {
			v, e := json.Marshal(b)
			if e != nil {
				t.Fatal(e)
			}
			raw = string(v)
		}
		r := httptest.NewRequest(method, path, strings.NewReader(raw)).WithContext(ctx)
		r.Header.Set("Authorization", "Bearer "+token(who))
		r.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		if w.Code != want {
			t.Fatalf("%s %s: %d want %d %s", method, path, w.Code, want, w.Body.String())
		}
		return w
	}
	call(owner, "PUT", "/api/anuxeve/profile-tree/enrollment", map[string]any{"active": true, "expectedRevision": 0, "policyVersion": 1}, 200)
	view := func(who string, opt bool) (profileTreeFrame, profileTreeResidentReview) {
		t.Helper()
		p := prefix + owner
		if opt {
			p += "?residentReview=1"
		}
		w := call(who, "GET", p, nil, 200)
		var f profileTreeFrame
		if e := json.Unmarshal(w.Body.Bytes(), &f); e != nil {
			t.Fatal(e)
		}
		return f, profileTreeResidentReview{1, f.SceneKey, f.ScopeKey, w.Header().Get(profileTreeResidentHeader)}
	}
	_, off := view(owner, true)
	if off.Proof != "" {
		t.Fatal("process gate ignored")
	}
	t.Setenv("ANUXEVE_PROFILE_TREE_RESIDENT_RECEIPTS", "1")
	_, old := view(owner, false)
	if old.Proof != "" {
		t.Fatal("nonparticipating frame obtained proof")
	}
	type response struct {
		Cause     *profileTreeResidentCause   `json:"treeResidentReceipt"`
		Operation *connectionOperationReceipt `json:"operation"`
	}
	read := func(w *httptest.ResponseRecorder) response {
		t.Helper()
		var v response
		if e := json.Unmarshal(w.Body.Bytes(), &v); e != nil {
			t.Fatal(e)
		}
		return v
	}
	action := func(n, rev int, act, fence string, proof *profileTreeResidentReview) map[string]any {
		b := map[string]any{"action": act, "operationId": fmt.Sprintf("00000000-0000-0000-0000-%012d", n), "revision": rev, "reviewedFence": fence}
		if proof != nil {
			b["treeResidentReview"] = proof
		}
		return b
	}
	_, pre := view(owner, true)
	if pre.Proof == "" {
		t.Fatal("opt-in owner got no proof")
	}
	send := action(1, 0, "spark", "0", &pre)
	if read(call(peer, "POST", rel+owner, send, 200)).Cause != nil {
		t.Fatal("request or mixed actor got historical cause")
	}
	accept := action(2, 1, "accept", "0", &pre)
	r := read(call(owner, "POST", rel+peer, accept, 200))
	after, next := view(owner, true)
	if r.Cause == nil || r.Operation == nil || r.Cause.Kind != "accepted" || r.Cause.Scene != after.SceneKey || r.Cause.From != pre.Scope || r.Cause.To != after.ScopeKey || len(after.Birds) != 1 {
		t.Fatalf("no exact acceptance proof: %v", r.Cause)
	}
	if r.Cause.Event == "" || len(r.Cause.Event) != 24 {
		t.Fatal("invalid opaque event key")
	}
	payload, _ := json.Marshal(r.Cause)
	for _, bad := range []string{owner, peer, after.Birds[0].Key, "residentKey", "tier", "premium", "subscriber", "mount"} {
		if strings.Contains(string(payload), bad) {
			t.Fatal("mutation disclosed a person, durable mark, status or perch")
		}
	}
	if read(call(owner, "POST", rel+peer, accept, 200)).Cause != nil || read(call(owner, "GET", rel+peer+"?recovery=1", nil, 200)).Cause != nil {
		t.Fatal("retry or historical read replayed cause")
	}
	_, foreign := view(peer, true)
	if foreign.Proof != "" {
		t.Fatal("visitor obtained a relationship witness")
	}
	end := action(3, 2, "remove", r.Operation.Fence, &next)
	left := read(call(owner, "POST", rel+peer, end, 200))
	current, none := view(owner, true)
	if left.Cause == nil || left.Cause.Kind != "removed" || left.Cause.From != next.Scope || left.Cause.To != none.Scope || len(current.Birds) != 0 || left.Cause.Event == r.Cause.Event {
		t.Fatal("removed relationship did not produce exact first-commit cause")
	}
	if read(call(owner, "POST", rel+peer, end, 200)).Cause != nil {
		t.Fatal("duplicate departure")
	}
	call(peer, "GET", prefix+owner+"?residentReview=1", nil, 404)
	requester := peer
	if got := s.profileTreeResidentCauseFor(ctx, owner, peer, hashToken(token(owner)), connectionRow{State: "pending", Requester: &requester, Revision: 1}, r.Operation, &pre); got != nil {
		t.Fatal("obsolete accepted revision minted a new cause")
	}
	// A new actual acceptance must still be static if the proof is stale, tampered, foreign,
	// for the wrong set, or was never requested. No failure of optional evidence may fail it.
	bogus := none
	bogus.Proof += "x"
	call(peer, "POST", rel+owner, action(4, 3, "flare", "0", nil), 200)
	if read(call(owner, "POST", rel+peer, action(5, 4, "accept", "0", &bogus), 200)).Cause != nil {
		t.Fatal("tampered proof accepted")
	}
	if s.treeResidentReviewCurrent(owner, hashToken(token(peer)), &none, time.Now()) || s.treeResidentReviewCurrent(owner, hashToken(token(owner)), &none, time.Now().Add(6*time.Second)) {
		t.Fatal("cross-session or expired proof accepted")
	}
	if got := read(call(owner, http.MethodGet, rel+peer, nil, 200)); got.Operation == nil || got.Cause != nil {
		t.Fatal("ordinary operation receipt semantics changed")
	}
	_, currentReview := view(owner, true)
	latest := read(call(owner, "GET", rel+peer, nil, 200)).Operation
	cancelled := action(6, 5, "remove", latest.Fence, &currentReview)
	cancelled["cancelPending"] = true
	cancelResponse := read(call(owner, "POST", rel+peer, cancelled, 200))
	if cancelResponse.Cause != nil || cancelResponse.Operation == nil || !cancelResponse.Operation.Cancelled {
		t.Fatal("cancelled reservation became a departure")
	}
	delete(cancelled, "cancelPending")
	if replayed := read(call(owner, "POST", rel+peer, cancelled, 200)); replayed.Cause != nil || !replayed.Operation.Cancelled {
		t.Fatal("delayed cancelled remove minted a cause")
	}
	call(peer, "POST", "/api/v2/blocks/"+owner, nil, 200)
	call(peer, "GET", prefix+owner+"?residentReview=1", nil, 404)
	if afterBlock, _ := view(owner, true); len(afterBlock.Birds) != 0 {
		t.Fatal("access loss left a resident")
	}
	t.Log("only first direct explicit accept/remove earned a cause; exact before/after keys matched independent authorized frames; no return on retry, GET, stale revision, mixed actor, tampered or expired proof; a visitor got no receipt capability")
}

// Use the existing rendered scope as an independent oracle: the optional protocol must
// fail closed if an otherwise plausible event doesn't explain the precise frame change.
func TestProfileTreeResidentWitnessDelta(t *testing.T) {
	key := []byte("synthetic resident render nonce")
	session := "synthetic-session"
	scope := func(stories, peers []string) string {
		f := profileTreeNew().frame(key, stories, peers, false)
		return profileTreeKey([]byte(f.ScopeKey), "session-grant", session)
	}
	before := []string{"b", "c"}
	after := []string{"a", "b", "c"}
	currentStories := []string{"s1"}
	for _, tc := range []struct {
		kind, peer               string
		start, end, priorStories []string
		ok                       bool
	}{
		{"accepted", "a", before, after, currentStories, true},
		{"removed", "a", after, before, currentStories, true},
		{"removed", "missing", after, before, currentStories, false},
		{"accepted", "a", before, after, []string{"revoked-story"}, false},
		{"accepted", "a", before, append([]string{"other"}, after...), currentStories, false},
		{"accepted", "outside", before, after, currentStories, false},
	} {
		to, ok := profileTreeResidentDelta(key, session, tc.peer, tc.kind, currentStories, tc.end, scope(tc.priorStories, tc.start))
		if ok != tc.ok || ok && to != scope(currentStories, tc.end) {
			t.Fatalf("invalid %s proof for permitted set", tc.kind)
		}
	}
	full := make([]string, 32)
	for i := range full {
		full[i] = fmt.Sprintf("%02d", i)
	}
	displaced := append([]string{"!"}, full[:31]...)
	if _, ok := profileTreeResidentDelta(key, session, "!", "accepted", nil, displaced, scope(nil, full)); ok {
		t.Fatal("window displacement mislabelled an arrival")
	}
	if _, ok := profileTreeResidentDelta(key, session, "!", "removed", nil, full, scope(nil, displaced)); ok {
		t.Fatal("replacement mislabelled a departure")
	}
}
