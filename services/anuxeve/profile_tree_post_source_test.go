package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
)

// Called only by the guarded loopback/disposable cluster harness after the v1 replay oracle.
func exerciseTreePostSource(t *testing.T, ctx context.Context, db *sql.DB) {
	t.Helper()
	const owner = "tree_post_owner"
	const other = "tree_post_other"
	const enrollment = "/api/anuxeve/profile-tree/enrollment"
	const source = "/api/anuxeve/profile-tree/sources/updates"
	const posts = updatesPath + "/posts"
	svc := &server{db: db, secret: []byte("tree-source-synthetic-secret"), profileTreeEnabled: true, updatesEnabled: true, updatesTextSchema: true, updatesTextEnabled: true}
	h := svc.routes()
	signed := func(who string) string { return hashToken("tree-post-fixture-token:" + who) }
	run := func(q string, args ...any) {
		t.Helper()
		if _, err := db.ExecContext(ctx, q, args...); err != nil {
			t.Fatal(err)
		}
	}
	number := func(q string, args ...any) int {
		t.Helper()
		var v int
		if err := db.QueryRowContext(ctx, q, args...).Scan(&v); err != nil {
			t.Fatal(err)
		}
		return v
	}
	call := func(who, m, path, body string, status int) []byte {
		t.Helper()
		r := httptest.NewRequest(m, path, strings.NewReader(body)).WithContext(ctx)
		if who != "" {
			r.Header.Set("Authorization", "Bearer "+signed(who))
		}
		r.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		if w.Code != status {
			t.Fatalf("%s %s: %d, want %d, %s", m, path, w.Code, status, w.Body.String())
		}
		return w.Body.Bytes()
	}
	for _, u := range []string{owner, other} {
		run("INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style) VALUES($1,$1,$1,$1||'@example.invalid','synthetic','2000-01-01','oak')", u)
		run("INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')", hashToken(signed(u)), u)
	}
	state := func(who string) treePostSourceState {
		t.Helper()
		var s treePostSourceState
		if err := json.Unmarshal(call(who, "GET", source, "", 200), &s); err != nil {
			t.Fatal(err)
		}
		return s
	}
	set := func(active bool, enroll, rev, status int) {
		t.Helper()
		call(owner, "PUT", source, fmt.Sprintf(`{"active":%t,"expectedRevision":%d,"expectedEnrollmentRevision":%d,"policyVersion":1}`, active, rev, enroll), status)
	}
	input := func(n int, kind, extra string) string {
		return fmt.Sprintf(`{"kind":%q,"clientId":"a0000000-0000-0000-0000-%012d","audience":"connections"%s}`, kind, n, extra)
	}
	body := `,"body":"synthetic intentionally not stored in Tree"`
	publish := func(n int, status int) string {
		t.Helper()
		var res struct {
			ID string `json:"id"`
		}
		if err := json.Unmarshal(call(owner, "POST", posts, input(n, "post", body), status), &res); err != nil {
			t.Fatal(err)
		}
		return res.ID
	}
	units := func() int {
		return number("SELECT coalesce(sum(units),0) FROM profile_tree_v1.input_day WHERE owner=$1 AND kind='post'", owner)
	}
	call("", "GET", source, "", 401)
	call(other, "GET", source+"?ownerId="+owner, "", 403)
	if state(owner).Available {
		t.Fatal("uninstalled source enabled")
	}
	call(owner, "PUT", enrollment, `{"active":true,"expectedRevision":0,"policyVersion":1}`, 200)
	_ = publish(1, 201) // pre-install public API receipt must not be backfilled by upgrading.
	sqlFile, err := os.ReadFile("optional/profile_tree_updates_source.sql")
	if err != nil {
		t.Fatal(err)
	}
	run(string(sqlFile))
	if got := state(owner); got.Active || got.Available || got.Revision != 0 || got.EnrollmentRevision != 1 {
		t.Fatal("implicit install enrollment", got)
	}
	set(true, 1, 0, 404)
	run("UPDATE profile_tree_v1.post_permit SET enabled=true")
	if got := state(owner); !got.Available || got.Active {
		t.Fatal("independent default opt-out missing")
	}
	_ = publish(2, 201)
	set(true, 1, 0, 200)
	set(true, 1, 0, 409)
	set(true, 1, 1, 200)
	if _, got := publish(1, 200), units(); got != 0 {
		t.Fatal("replayed pre-consent action credited")
	}
	root := publish(3, 201)
	if root == "" || publish(3, 200) != root || units() != 1 {
		t.Fatal("missing/duplicated core publication")
	}
	call(owner, "POST", posts, input(3, "post", `,"body":"changed"`), 409)
	call(owner, "GET", updatesPath+"/publication-receipts/a0000000-0000-0000-0000-000000000003", "", 200)
	call(owner, "PUT", updatesPath+"/draft", `{"expectedRevision":0,"draft":{"body":"fixture draft"}}`, 200)
	call(owner, "POST", posts, input(4, "post", body+`,"media":[{"id":"missingFixtureMedia"}]`), 409)
	cancelKey := "a0000000-0000-0000-0000-000000000005"
	call(owner, "PUT", updatesPath+"/publication-receipts/"+cancelKey+"/cancel", "", 200)
	_ = publish(5, 409)
	for i, kind := range []string{"reply", "quote", "repost"} {
		field := "originalId"
		b := body
		if kind == "reply" {
			field = "parentId"
		}
		if kind == "repost" {
			b = ""
		}
		call(owner, "POST", posts, input(6+i, kind, b+fmt.Sprintf(`,"%s":%q`, field, root)), 201)
	}
	for _, k := range []string{"save", "nod"} {
		call(owner, "PUT", posts+"/"+root+"/signals/"+k, `{"enabled":true}`, 204)
	}
	call(owner, "GET", posts+"/"+root, "", 200)
	call(owner, "PUT", posts+"/"+root+"/text", `{"expectedRevision":0,"body":"fixture edited without a new event"}`, 200)
	call(other, "POST", posts, input(1, "post", body), 201)
	if units() != 1 || number("SELECT count(*) FROM profile_tree_v1.credited WHERE owner=$1 AND kind='post'", other) != 0 {
		t.Fatal("passive, unrelated, peer or failed action credited")
	}
	run("INSERT INTO update_posts(id,author_id,audience,kind,body,client_id,intent_hash) VALUES('fixture_import',$1,'public','post','','synthetic_imported','synthetic')", owner)
	if units() != 1 {
		t.Fatal("nonpublisher row credited")
	}
	// A transaction with an exact publisher marker but a row held or deleted before commit must not credit.
	for _, terminal := range []string{"held_at", "deleted_at"} {
		tx, e := db.BeginTx(ctx, nil)
		if e != nil {
			t.Fatal(e)
		}
		id := "terminal_" + terminal
		if _, e = tx.ExecContext(ctx, "SELECT set_config('anuxeve.tree_publish',$1,true)", id); e == nil {
			_, e = tx.ExecContext(ctx, "INSERT INTO update_posts(id,author_id,audience,kind,body,client_id,intent_hash) VALUES($1,$2,'public','post','',$1,'synthetic')", id, owner)
		}
		if e == nil {
			_, e = tx.ExecContext(ctx, "UPDATE update_posts SET "+terminal+"=now() WHERE id=$1", id)
		}
		if e != nil {
			tx.Rollback()
			t.Fatal(e)
		}
		if e = tx.Commit(); e != nil {
			t.Fatal(e)
		}
	}
	if units() != 1 {
		t.Fatal("unavailable post credited")
	}
	// Clock closure and both consent writes fence the canonical publish transaction. Use fixture time only.
	run("UPDATE update_posts SET created_at=now()-interval '1 hour' WHERE author_id=$1", owner)
	for i := 10; i < 20; i++ {
		_ = publish(i, 201)
	}
	if units() != 8 || number("SELECT count(*) FROM profile_tree_v1.credited WHERE owner=$1 AND kind='post' AND peer_tag IS NULL AND octet_length(marker)=32", owner) != 8 {
		t.Fatal("bounded private post journal failed")
	}
	if number("SELECT count(*) FROM profile_tree_v1.input_day WHERE owner=$1 AND kind IN('message','story','friend')", owner) != 0 {
		t.Fatal("post masqueraded as another activity")
	}
	today := number("SELECT profile_tree_v1.today()")
	run("UPDATE fixture_tree_date SET day=day+1")
	run("UPDATE profile_tree_v1.clock SET open_day=open_day+1 WHERE open_day=$1", today)
	wood, day, err := profileTreeAdvance(ctx, db, owner, 4, false)
	if err != nil || day != today || wood.Reserve != 7 || wood.SinceStory != 1 || wood.RecentFriends != 0 {
		t.Fatalf("post-only sealed day did not integrate: day=%d reserve=%d story=%d friends=%d: %v", day, wood.Reserve, wood.SinceStory, wood.RecentFriends, err)
	}
	if same, e := profileTreeAudit(ctx, db, owner); e != nil || !same {
		t.Fatal("replay diverged", e)
	}
	if _, e := db.ExecContext(ctx, "UPDATE profile_tree_v1.checkpoint SET checksum=checksum WHERE owner=$1", owner); e == nil {
		t.Fatal("legacy writer could omit post inputs")
	}
	if _, e := db.ExecContext(ctx, `INSERT INTO profile_tree_v1.rebuild(owner,target,through,frame,checksum)
 SELECT owner,day+1,day,frame,checksum FROM profile_tree_v1.checkpoint WHERE owner=$1`, owner); e == nil {
		t.Fatal("legacy partial repair accepted")
	}
	if number(`SELECT (has_any_column_privilege('anuxeve_tree_visitor_v1','public.update_posts','SELECT') OR
 has_any_column_privilege('anuxeve_tree_visitor_v1','profile_tree_v1.post_source','SELECT'))::integer`) != 0 {
		t.Fatal("visitor could read post source")
	}
	run("UPDATE profile_tree_v1.post_permit SET enabled=false")
	_ = publish(20, 201)
	if units() != 8 {
		t.Fatal("capture continued behind closed permit")
	}
	set(false, 1, 1, 200) // withdrawal must work while the permit is off.
	run("UPDATE profile_tree_v1.post_permit SET enabled=true")
	set(true, 1, 1, 409)
	_ = publish(21, 201)
	if units() != 8 {
		t.Fatal("source withdrawal did not stop new collection")
	}
	if got := state(owner); got.Active || got.Revision != 2 {
		t.Fatal("source preference lost")
	}
	// Global withdrawal purges all measurements, source tombstones and checkpoints.
	call(owner, "PUT", enrollment, `{"active":false,"expectedRevision":1,"policyVersion":1}`, 200)
	if units() != 0 || number("SELECT count(*) FROM profile_tree_v1.post_source WHERE owner=$1", owner) != 0 {
		t.Fatal("source state outlived stream")
	}
	call(owner, "PUT", enrollment, `{"active":true,"expectedRevision":2,"policyVersion":1}`, 200)
	set(true, 1, 0, 409)
	if got := state(owner); got.Active || got.EnrollmentRevision != 3 || got.Revision != 0 {
		t.Fatal("stale source opt-in crossed plant generations")
	}
	if bytes.Contains(call(owner, "GET", source, "", 200), []byte("clientId")) {
		t.Fatal("receipt exposed through source options")
	}
	t.Run("confirmed resident grants", func(t *testing.T) { exerciseTreeResidents(t, ctx, db, owner, other, signed, call, run) })
	// Even with cached process enablement, a missing source/erasure guard forbids a new opt-in;
	// opting out does not depend on a healthy ingestion catalog.
	set(true, 3, 0, 200)
	run("ALTER TABLE public.native_account_deletion_requests DISABLE TRIGGER profile_tree_scrub")
	if got := state(owner); got.Available || !got.Active {
		t.Fatal("stale startup readiness")
	}
	set(false, 3, 1, 200)
	set(true, 3, 2, 404)
	run("ALTER TABLE public.native_account_deletion_requests ENABLE TRIGGER profile_tree_scrub")
	set(true, 3, 2, 200)
	_ = publish(22, 201)
	if units() != 1 {
		t.Fatal("missing new-enrollment unit")
	}
	run("INSERT INTO native_account_deletion_requests(owner_id,operation_id) VALUES($1,'fixture-post-erasure-op')", owner)
	run("UPDATE sessions SET revoked_at=now() WHERE account_id=$1", owner)
	run("UPDATE native_account_deletion_requests SET processing_reviewed_at=now(),processing_started_at=now() WHERE owner_id=$1", owner)
	if units() != 0 || number("SELECT count(*) FROM profile_tree_v1.post_source WHERE owner=$1", owner) != 0 || number("SELECT count(*) FROM profile_tree_v1.credited WHERE owner=$1", owner) != 0 {
		t.Fatal("processing erasure retained an Updates source or receipt")
	}
	t.Log("real publish route: 8 capped original-post units; opt-in, failed and cancelled sends, retries, unrelated actions, closed-day projection/replay, old projector rejection, withdrawal and replant fences")
}

func exerciseTreeResidents(t *testing.T, ctx context.Context, db *sql.DB, owner, spark string,
	signed func(string) string, call func(string, string, string, string, int) []byte, run func(string, ...any)) {
	const flare = "tree_flare_fixture"
	run("INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style) VALUES($1,$1,$1,$1||'@example.invalid','fixture','2000-01-01','oak')", flare)
	run("INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')", hashToken(signed(flare)), flare)
	run("INSERT INTO profile_expression(account_id,visibility,scene_visibility) VALUES($1,'connections','connections')", owner)
	view := func(who string, status int) profileTreeFrame {
		t.Helper()
		raw := call(who, "GET", "/api/anuxeve/profile-tree/v1/"+owner, "", status)
		var f profileTreeFrame
		if status == 200 {
			if err := json.Unmarshal(raw, &f); err != nil {
				t.Fatal(err)
			}
			for _, sensitive := range []string{owner, spark, flare, "premium", "subscriber", "tier", "rarity", `"leave"`, "departure", "friendId"} {
				if bytes.Contains(raw, []byte(sensitive)) {
					t.Fatal("private relation, tier or guessed movement in projection")
				}
			}
			for _, b := range f.Birds {
				if b.Kind != "resident-bird" || b.Stem == "" || b.Key == "" || b.Mount.Along <= 0 || b.Mount.Along > 1 {
					t.Fatal("unapproved or unmounted resident")
				}
			}
		}
		return f
	}
	rel := func(actor, peer, action string, rev int) {
		t.Helper()
		call(actor, "POST", "/api/anuxeve/connections/"+peer, fmt.Sprintf(`{"action":%q,"revision":%d}`, action, rev), 200)
	}
	if len(view(owner, 200).Birds) != 0 {
		t.Fatal("invented initial resident")
	}
	run("INSERT INTO update_follows(viewer_id,author_id) VALUES($1,$2) ON CONFLICT DO NOTHING", spark, owner)
	rel(owner, spark, "spark", 0)
	if len(view(owner, 200).Birds) != 0 {
		t.Fatal("pending Spark or follow became a resident")
	}
	view(spark, 404)
	rel(spark, owner, "accept", 1)
	first := view(owner, 200)
	if len(first.Birds) != 1 || len(view(spark, 200).Birds) != 1 {
		t.Fatal("accepted Spark did not establish exactly one current resident")
	}
	rel(flare, owner, "flare", 0)
	if after := view(owner, 200); len(after.Birds) != 1 || after.Birds[0] != first.Birds[0] {
		t.Fatal("pending Flare altered an existing resident")
	}
	rel(owner, flare, "accept", 1)
	both := view(owner, 200)
	if len(both.Birds) != 2 || both.Birds[0].Key == both.Birds[1].Key {
		t.Fatal("accepted relationships are not distinct")
	}
	private := view(flare, 200)
	if len(private.Birds) != 1 || private.Birds[0].Key == both.Birds[0].Key || private.Birds[0].Key == both.Birds[1].Key {
		t.Fatal("visitor exposed owner's resident list or persistent mark")
	}
	remaining := both.Birds[0]
	if remaining == first.Birds[0] {
		remaining = both.Birds[1]
	} else if both.Birds[1] != first.Birds[0] {
		t.Fatal("accepted second relationship remounted first resident")
	}
	var nonce []byte
	if err := db.QueryRowContext(ctx, "SELECT render_nonce FROM profile_tree_v1.consent WHERE owner=$1", owner).Scan(&nonce); err != nil {
		t.Fatal(err)
	}
	rel(owner, spark, "remove", 2)
	// Simulates a request whose first snapshot already contains both grants before removal.
	if e := profileTreeConfirmGrants(ctx, db, owner, owner, hashToken(signed(owner)), nonce, nil, []string{spark, flare}); e == nil {
		t.Fatal("fresh closure fence accepted stale owner list")
	}
	if e := profileTreeConfirmGrants(ctx, db, spark, owner, hashToken(signed(spark)), nonce, nil, nil); e == nil {
		t.Fatal("revoked visitor could finish in-flight projection")
	}
	view(spark, 404)
	after := view(owner, 200)
	if len(after.Birds) != 1 || after.Birds[0] != remaining || after.ScopeKey == both.ScopeKey {
		t.Fatal("removal retained departed resident or disturbed survivor")
	}
	beforeEvents := 0
	if err := db.QueryRowContext(ctx, "SELECT count(*) FROM account_events WHERE account_id=$1", owner).Scan(&beforeEvents); err != nil {
		t.Fatal(err)
	}
	call(flare, "POST", "/api/v2/blocks/"+owner, "", 200)
	view(flare, 404)
	if blocked := view(owner, 200); len(blocked.Birds) != 0 || len(blocked.Habitat) != 0 {
		t.Fatal("blocked/retired resident or family projected")
	}
	var afterEvents int
	if e := db.QueryRowContext(ctx, "SELECT count(*) FROM account_events WHERE account_id=$1", owner).Scan(&afterEvents); e != nil || afterEvents <= beforeEvents {
		t.Fatal("no committed generic block invalidation")
	}
	t.Log("Spark and Flare: no bird on request/follow, exactly one per accepted relationship, survivor retained identical key + perch, armed stale reads rejected on removal, block cleared silently, visitor saw only its own ordinary resident")
}
