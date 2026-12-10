package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"net/http"
	"net/http/httptest"
	"os"
	osexec "os/exec"
	"path/filepath"
	"reflect"
	"strconv"
	"strings"
	"sync"
	"testing"
	"time"
)

func TestProfileTreeModelBoundaries(t *testing.T) {
	k := []byte("fixed synthetic juvenile seed 0001")
	a := profileTreeNew()
	stages := map[string]bool{}
	broodKey := ""
	var mids []profileTreeStem
	firstSpring := map[string]bool{}
	for d := 1; d <= 200; d++ {
		p := "spring"
		if d >= 45 && d < 75 {
			p = "summer"
		}
		if d >= 75 && d < 105 {
			p = "autumn"
		}
		if d >= 105 && d < 145 {
			p = "winter"
		}
		in := profileTreeInput{Stories: 1, Messages: 1}
		if d == 1 {
			in.Friends = 2
		}
		if d >= 45 && d < 75 {
			in = profileTreeInput{}
		} // deliberately idle summer, independently of autumn/winter
		if err := a.advance(k, p, in); err != nil {
			t.Fatal(err)
		}
		f := a.frame(k, nil, []string{"a", "b"}, true)
		for _, x := range f.Habitat {
			stages[x.Kind] = true
			if x.Kind == "chick" || x.Kind == "fledgling" {
				if broodKey != "" && broodKey != x.Key {
					t.Fatal("child changed identity at fledging")
				}
				broodKey = x.Key
			}
		}
		if d == 44 {
			mids = append([]profileTreeStem{}, a.Stems...)
			for _, l := range f.Leaves {
				firstSpring[l.Key] = true
			}
		}
		if d == 74 && (a.Vitality >= 50 || len(f.Stems) < len(mids)) {
			t.Fatal("idle summer rewound wood or never reduced vitality")
		}
		if d == 130 && (len(f.Leaves) != 0 || a.Vitality != 100) {
			t.Fatalf("active winter differs from stress: leaves=%d vitality=%d", len(f.Leaves), a.Vitality)
		}
		if d == 161 {
			if len(f.Leaves) == 0 {
				t.Fatal("no new spring leaf cohort")
			}
			for _, l := range f.Leaves {
				if firstSpring[l.Key] {
					t.Fatal("old winter leaf resurrected")
				}
			}
		}
	}
	for _, v := range []string{"nest", "chick", "fledgling"} {
		if !stages[v] {
			t.Fatal("missing family phase", v)
		}
	}
	for i, b := range mids {
		n := a.Stems[i]
		if b.Parent != n.Parent || b.Born != n.Born || b.Site != n.Site || b.Length > n.Length || b.Radius > n.Radius {
			t.Fatal("woody identity not monotone")
		}
	}
	// Equal resource/vitality and same site architecture: taking a break from Story publishing alone
	// modestly thins foliage, and publishing again can restore it. The app never labels somebody inactive publicly.
	quiet, fresh := profileTreeNew(), profileTreeNew()
	for d := 1; d <= 86; d++ {
		q, fr := profileTreeInput{Messages: 6}, profileTreeInput{Messages: 6}
		if d == 1 || d == 76 {
			q = profileTreeInput{Stories: 1, Messages: 4}
		}
		if d == 1 || d%7 == 0 {
			fr = profileTreeInput{Stories: 1, Messages: 4}
		}
		if err := quiet.advance(k, "summer", q); err != nil {
			t.Fatal(err)
		}
		if err := fresh.advance(k, "summer", fr); err != nil {
			t.Fatal(err)
		}
		if d == 70 {
			if quiet.Vitality != fresh.Vitality || len(quiet.Stems) != len(fresh.Stems) || quiet.Stems[1].Area >= fresh.Stems[1].Area || quiet.Stems[1].Radius != fresh.Stems[1].Radius {
				t.Fatal("story cadence confounded structure or did not thin the canopy")
			}
		}
	}
	if quiet.Stems[1].Area < 60 {
		t.Fatal("canopy failed to recover after another story")
	}
	if err := a.advance(k, "unselected-location", profileTreeInput{}); err == nil {
		t.Fatal("unknown climate accepted")
	}
	x := profileTreeNew()
	if err := x.advance(k, "summer", profileTreeInput{Stories: 9}); err == nil {
		t.Fatal("unbounded input")
	}
	t.Logf("200 synthetic days; retained %d original stems, ended with %d; winter dormancy, new spring leaf identities, nest→chick→same fledgling, deliberate idle season verified", len(mids), len(a.Stems))
}
func TestProfileTreeIsolatedPostgres(t *testing.T) {
	dsn := os.Getenv("ANUXEVE_TREE_FIXTURE_DSN")
	if dsn == "" {
		t.Skip("dedicated local fixture required")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 110*time.Second)
	defer cancel()
	open := func() *sql.DB {
		d, e := sql.Open("pgx", dsn)
		if e != nil {
			t.Fatal(e)
		}
		return d
	}
	db := open()
	defer func() { db.Close() }()
	var safe bool
	if e := db.QueryRowContext(ctx, `SELECT inet_server_addr()=inet '127.0.0.1' AND inet_client_addr()=inet '127.0.0.1' AND current_database()='tree_engine_disposable'
 AND current_setting('cluster_name')='anuxeve_tree_fixture' AND to_regclass('public.accounts') IS NULL AND to_regnamespace('profile_tree_v1') IS NULL`).Scan(&safe); e != nil || !safe {
		t.Fatal("refusing nonempty or nonlocal DB", e)
	}
	exec := func(q string, args ...any) sql.Result {
		t.Helper()
		r, e := db.ExecContext(ctx, q, args...)
		if e != nil {
			t.Fatal(e)
		}
		return r
	}
	scalar := func(q string, args ...any) int {
		t.Helper()
		var n int
		if e := db.QueryRowContext(ctx, q, args...).Scan(&n); e != nil {
			t.Fatal(e)
		}
		return n
	}
	for _, name := range []string{"schema.sql", "optional/profile_tree_v1.sql"} {
		if name != "schema.sql" {
			if ok, e := profileTreeSchemaReady(ctx, db); e != nil || ok {
				t.Fatal("base migration unexpectedly enables Tree or readiness fails", e)
			}
			exec("CREATE EXTENSION pgcrypto WITH SCHEMA public")
		}
		b, e := os.ReadFile(name)
		if e != nil {
			t.Fatal(e)
		}
		exec(string(b))
	}
	if ok, e := profileTreeSchemaReady(ctx, db); e != nil || !ok {
		t.Fatal("complete optional contract not ready", e)
	}
	if scalar("SELECT count(*) FROM profile_tree_v1.clock WHERE enabled") != 0 || scalar("SELECT profile_tree_v1.today()") != 1 {
		t.Fatal("not dormant on install or incorrect UTC date")
	}
	if _, e := db.ExecContext(ctx, "UPDATE profile_tree_v1.clock SET origin_utc=origin_utc-interval '1 day'"); e == nil {
		t.Fatal("calendar origin mutable")
	}
	// Only this disposable fixture replaces the UTC clock. Production has no client or simulated clock.
	exec("CREATE TABLE fixture_tree_date(day integer NOT NULL); INSERT INTO fixture_tree_date VALUES(1)")
	exec("CREATE OR REPLACE FUNCTION profile_tree_v1.today() RETURNS integer LANGUAGE sql STABLE SET search_path=pg_catalog AS 'SELECT day FROM public.fixture_tree_date'")
	exec("CREATE ROLE anuxeve_tree_visitor_v1 NOLOGIN")
	grants, ge := os.ReadFile("optional/profile_tree_visitor_access.sql")
	if ge != nil {
		t.Fatal(ge)
	}
	exec(string(grants))
	// The fixture-only simulation clock needs read access to its synthetic date table, not any user fields.
	exec("GRANT SELECT ON public.fixture_tree_date TO anuxeve_tree_visitor_v1")
	// Synthetic seasonal series.
	exec(`INSERT INTO profile_tree_v1.phenology SELECT n,CASE WHEN n<=26 THEN 'spring' WHEN n<=48 THEN 'summer' WHEN n<=61 THEN 'autumn' WHEN n<=75 THEN 'winter' ELSE 'spring' END FROM generate_series(1,140)n`)
	owner, viewer, other, stranger := "lab_owner", "lab_viewer", "lab_friend", "lab_stranger"
	token := func(id string) string { return hashToken("profile-tree-lab-token:" + id) }
	for _, u := range []string{owner, viewer, other, stranger} {
		exec(`INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style) VALUES($1,$1,$1,$1||'@example.invalid','synthetic-only','2000-01-01','oak')`, u)
		exec("INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '2 hours')", hashToken(token(u)), u)
	}
	exec("INSERT INTO profile_expression(account_id,visibility,scene_visibility) VALUES($1,'connections','connections')", owner)
	serverKey := []byte("synthetic only! visitor key unrelated to owner tree seeds")
	t.Setenv("ANUXEVE_PROFILE_TREE_V1", "1")
	var real, fixture http.Handler
	routeFixture := func() {
		svc := &server{db: db, secret: serverKey}
		svc.configureProfileTree()
		if !svc.profileTreeEnabled {
			t.Fatal("server did not discover optional schema")
		}
		real = svc.routes()
		fixture = real
	}
	routeFixture()
	invoke := func(h http.Handler, u, m, path, body string, want int) *httptest.ResponseRecorder {
		t.Helper()
		r := httptest.NewRequest(m, path, strings.NewReader(body)).WithContext(ctx)
		r.Header.Set("Content-Type", "application/json")
		if u != "" {
			r.Header.Set("Authorization", "Bearer "+token(u))
		}
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		if w.Code != want {
			t.Fatalf("%s %s -> %d wanted %d: %s", m, path, w.Code, want, w.Body.String())
		}
		return w
	}

	const enrollment = "/api/anuxeve/profile-tree/enrollment"
	prefs := func(h http.Handler, u, method, body string, want int) profileTreeConsent {
		w := invoke(h, u, method, enrollment, body, want)
		var c profileTreeConsent
		if want == 200 {
			if err := json.Unmarshal(w.Body.Bytes(), &c); err != nil {
				t.Fatal(err)
			}
		}
		return c
	}
	disabled := (&server{db: db, secret: serverKey}).routes()
	req := func(active bool, revision int) string {
		return fmt.Sprintf(`{"active":%t,"expectedRevision":%d,"policyVersion":1}`, active, revision)
	}
	prefs(real, "", "GET", "", 401)
	if c := prefs(real, owner, "GET", "", 200); c.Active || c.Available || c.Revision != 0 {
		t.Fatal("default deployment not off")
	}
	prefs(real, owner, "PUT", req(true, 0), 404)
	exec("UPDATE profile_tree_v1.clock SET enabled=true WHERE singleton")
	if _, e := db.ExecContext(ctx, "UPDATE profile_tree_v1.clock SET open_day=2"); e == nil {
		t.Fatal("allowed future day sealing")
	}
	invoke(disabled, viewer, "GET", "/api/anuxeve/profile-tree/v1/"+owner, "", 404)
	prefs(disabled, owner, "PUT", req(true, 0), 404)
	if scalar("SELECT count(*) FROM profile_tree_v1.stream") != 0 {
		t.Fatal("reads planted a Tree")
	}
	prefs(real, other, "PUT", req(true, 0), 200)
	exec("UPDATE profile_tree_v1.clock SET enabled=false")
	if c := prefs(disabled, other, "PUT", req(false, 1), 200); c.Active || c.Revision != 2 {
		t.Fatal("withdrawal blocked after kill")
	}
	exec("UPDATE profile_tree_v1.clock SET enabled=true")
	prefs(real, other, "PUT", req(true, 0), 409)
	if scalar("SELECT count(*) FROM profile_tree_v1.stream WHERE owner=$1", other) != 0 {
		t.Fatal("stale retry replanted")
	}
	prefs(real, other, "PUT", req(true, 2), 200)
	prefs(real, other, "PUT", req(false, 3), 200)
	if c := prefs(real, owner, "PUT", req(true, 0), 200); !c.Active || c.Revision != 1 {
		t.Fatal("did not enroll")
	}
	// Fixed seed only in this synthetic fixture; never supplied by a client.
	exec("UPDATE profile_tree_v1.stream SET secret=decode(repeat('1a',32),'hex') WHERE owner=$1", owner)
	if c := prefs(real, owner, "GET", "", 200); !c.Active || c.Revision != 1 {
		t.Fatal("consent not persisted")
	}
	prefs(real, owner, "PUT", req(true, 0), 409)
	if scalar("SELECT count(*) FROM profile_tree_v1.pause_window") != 1 {
		t.Fatal("missing conservative interrupted-capture calendar")
	}
	read := func(u string, want int) (profileTreeFrame, string) {
		t.Helper()
		w := invoke(fixture, u, "GET", "/api/anuxeve/profile-tree/v1/"+owner, "", want)
		var f profileTreeFrame
		b := w.Body.String()
		if want == 200 {
			if e := json.Unmarshal([]byte(b), &f); e != nil {
				t.Fatal(e)
			}
			ttl, e := strconv.Atoi(w.Header().Get("X-Tree-Display-For-Ms"))
			if e != nil || ttl <= 0 || ttl > 5000 || w.Header().Get("Cache-Control") != "private, no-store" || w.Header().Get("Vary") != "Authorization" {
				t.Fatal("unsafe viewing contract")
			}
			for _, id := range []string{owner, viewer, other, "lab-private", "@example", "vitality", "reserve", "habitatDays", "room_id", "messages", "created_at"} {
				if strings.Contains(b, id) {
					t.Fatalf("private field in visual response: %s", id)
				}
			}
		}
		return f, b
	}
	connect := func(a, b string) {
		invoke(real, a, "POST", "/api/anuxeve/connections/"+b, `{"action":"spark","revision":0}`, 200)
		invoke(real, b, "POST", "/api/anuxeve/connections/"+a, `{"action":"accept","revision":1}`, 200)
	}
	if f, _ := read(owner, 200); len(f.Stems) != 1 || len(f.Leaves) != 0 {
		t.Fatal("initial tree not juvenile")
	}
	read("", 401)
	read(viewer, 404)
	invoke(fixture, owner, "GET", "/api/anuxeve/profile-tree/v1/"+owner+"?ownerId="+other, "", 403)
	publish := func(client, vis string) string {
		t.Helper()
		w := invoke(real, owner, "POST", "/api/v2/stories", fmt.Sprintf(`{"clientId":%q,"visibility":%q,"caption":"lab-private fixture, never copy","background":"forest"}`, client, vis), 200)
		var x struct {
			Story struct {
				ID string `json:"id"`
			} `json:"story"`
		}
		if e := json.Unmarshal(w.Body.Bytes(), &x); e != nil || x.Story.ID == "" {
			t.Fatal("missing server Story receipt", e)
		}
		return x.Story.ID
	}
	legacyStage := func() int {
		var o struct {
			Stage int `json:"stage"`
		}
		json.Unmarshal(invoke(real, owner, "GET", "/api/v2/tree", "", 200).Body.Bytes(), &o)
		return o.Stage
	}
	// This historical regression is against the actual public repo handler, not a recreation of its formula.
	before := legacyStage()
	id := publish("lab_story_initial_0001", "private")
	issued := legacyStage()
	if id != publish("lab_story_initial_0001", "private") || scalar("SELECT count(*) FROM profile_tree_v1.credited WHERE owner=$1 AND kind='story'", owner) != 1 {
		t.Fatal("duplicate story credited")
	}
	invoke(real, owner, "DELETE", "/api/v2/stories/"+id, "", 200)
	retired := legacyStage()
	if issued <= before || retired != before {
		t.Fatalf("legacy shrink not reproduced: %d→%d→%d", before, issued, retired)
	}
	if scalar("SELECT units FROM profile_tree_v1.input_day WHERE day=1 AND kind='story' AND owner=$1", owner) != 1 {
		t.Fatal("expiry erased private resource")
	}
	connect(owner, viewer)
	connect(owner, other)
	invoke(real, owner, "GET", "/api/anuxeve/profile-tree/v1/"+other, "", 404)

	noGrants, baseline := read(viewer, 200)
	if len(noGrants.Birds) != 1 || len(noGrants.Flowers) != 0 || len(noGrants.Habitat) != 0 {
		t.Fatal("visitor founder/privacy leak")
	}
	privacyStory := publish("lab_story_secret_0001", "private")
	if _, a := read(viewer, 200); a != baseline {
		t.Fatal("private story changed visitor bytes")
	}
	grant := publish("lab_story_close_000001", "close")
	if _, a := read(viewer, 200); a != baseline {
		t.Fatal("close story visible without circle")
	}
	exec("INSERT INTO close_friends VALUES($1,$2)", owner, viewer)
	if a, _ := read(viewer, 200); len(a.Flowers) != 1 || a.ScopeKey == noGrants.ScopeKey {
		t.Fatal("authorized close story missing")
	}
	exec("DELETE FROM close_friends WHERE owner_id=$1 AND peer_id=$2", owner, viewer)
	if _, a := read(viewer, 200); a != baseline {
		t.Fatal("revoked grant left derived structure")
	}
	visible := publish("lab_story_shared_0001", "connections")
	if f, _ := read(viewer, 200); len(f.Flowers) != 1 {
		t.Fatal("authorized flower absent")
	}
	exec("UPDATE stories SET visibility='private' WHERE id=$1", visible)
	if _, a := read(viewer, 200); a != baseline {
		t.Fatal("restriction left derived structure")
	}
	invoke(real, owner, "DELETE", "/api/v2/stories/"+privacyStory, "", 200)
	invoke(real, owner, "DELETE", "/api/v2/stories/"+grant, "", 200)
	exec("UPDATE profile_expression SET scene_visibility='private' WHERE account_id=$1", owner)
	read(viewer, 404)
	exec("UPDATE profile_expression SET scene_visibility='connections' WHERE account_id=$1", owner)
	for _, ab := range [][2]string{{owner, viewer}, {viewer, owner}} {
		exec("INSERT INTO blocks VALUES($1,$2)", ab[0], ab[1])
		read(viewer, 404)
		exec("DELETE FROM blocks WHERE blocker=$1 AND blocked=$2", ab[0], ab[1])
	}
	read(stranger, 404)
	exec("UPDATE sessions SET revoked_at=now() WHERE account_id=$1", viewer)
	read(viewer, 401)
	exec("UPDATE sessions SET revoked_at=NULL WHERE account_id=$1", viewer)
	low, high, _ := pair(owner, viewer)
	exec("INSERT INTO rooms(id,low_id,high_id) VALUES('lab-room',$1,$2)", low, high)
	mbody := `{"body":"private words, never copy","clientId":"lab_message_confirmed_0001"}`
	invoke(real, owner, "POST", "/api/v2/rooms/lab-room/messages", mbody, 201)
	invoke(real, owner, "POST", "/api/v2/rooms/lab-room/messages", mbody, 200)
	if scalar("SELECT units FROM profile_tree_v1.input_day WHERE owner=$1 AND day=1 AND kind='message'", owner) != 1 {
		t.Fatal("message retry counted twice")
	}
	if _, a := read(viewer, 200); a != baseline {
		t.Fatal("private conversation changed visitor")
	}
	// Mask linkage is intentionally inserted after the message itself in the same transaction.
	// Neither a late-bound mask nor disappearing content may fund a named profile.
	exec("INSERT INTO native_group_members(room_id,account_id,role) VALUES('lab-room',$1,'member')", owner)
	exec("INSERT INTO native_mask_sessions(id,room_id,owner_id,client_id,avatar,alias) VALUES(repeat('a',32),'lab-room',$1,'mask-synthetic','moth','Mask 0000000000000001')", owner)
	protected, e := db.BeginTx(ctx, nil)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = protected.ExecContext(ctx, "INSERT INTO messages(id,client_id,room_id,sender_id,body,native_kind) VALUES('mask-synthetic','mask-synthetic','lab-room',$1,'private','text')", owner); e != nil {
		t.Fatal(e)
	}
	if _, e = protected.ExecContext(ctx, "INSERT INTO native_mask_messages(message_id,session_id) VALUES('mask-synthetic',repeat('a',32))"); e != nil {
		t.Fatal(e)
	}
	if e = protected.Commit(); e != nil {
		t.Fatal(e)
	}
	exec("INSERT INTO messages(id,client_id,room_id,sender_id,body,expires_at) VALUES('ephemeral-synthetic','ephemeral-synthetic','lab-room',$1,'private',now()+interval '1 hour')", owner)
	if scalar("SELECT units FROM profile_tree_v1.input_day WHERE owner=$1 AND day=1 AND kind='message'", owner) != 1 {
		t.Fatal("private mask or expiring message entered named Tree")
	}
	exec("UPDATE native_mask_sessions SET ended_at=now() WHERE owner_id=$1", owner)
	// Failed source transactions leave no private resource, even though AFTER INSERT fired in that tx.
	tx, e := db.BeginTx(ctx, nil)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = tx.ExecContext(ctx, `INSERT INTO messages(id,client_id,room_id,sender_id,body) VALUES('aborted-id','aborted-client','lab-room',$1,'private content')`, owner); e != nil {
		t.Fatal(e)
	}
	if e = tx.Rollback(); e != nil {
		t.Fatal(e)
	}
	if scalar("SELECT units FROM profile_tree_v1.input_day WHERE owner=$1 AND day=1 AND kind='message'", owner) != 1 {
		t.Fatal("rollback left credit")
	}
	// Churn and redundant state writes do not create new birds or permanent units.
	exec("UPDATE connections SET state='none',requester=NULL,revision=revision+1 WHERE low_id=$1 AND high_id=$2", low, high)
	read(viewer, 404)
	exec("UPDATE connections SET state='accepted',requester=$1,revision=revision+1 WHERE low_id=$1 AND high_id=$2", low, high)
	if scalar("SELECT units FROM profile_tree_v1.input_day WHERE owner=$1 AND kind='friend' AND day=1", owner) != 2 {
		t.Fatal("friend churn double credited")
	}
	// Prove the time barrier by obtaining a source row, then observing a competing closer cannot acquire the same lock.
	captureTx, e := db.BeginTx(ctx, nil)
	if e != nil {
		t.Fatal(e)
	}
	_, e = captureTx.ExecContext(ctx, `INSERT INTO messages(id,client_id,room_id,sender_id,body) VALUES('barrier-id','barrier-client','lab-room',$1,'private content')`, owner)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = captureTx.ExecContext(ctx, "SET CONSTRAINTS profile_tree_message IMMEDIATE"); e != nil {
		t.Fatal(e)
	}
	guard, e := db.BeginTx(ctx, nil)
	if e != nil {
		t.Fatal(e)
	}
	_, e = guard.ExecContext(ctx, "SELECT open_day FROM profile_tree_v1.clock FOR UPDATE NOWAIT")
	if e == nil {
		t.Fatal("day was sealable during source commit")
	}
	guard.Rollback()
	captureTx.Commit()
	exec("UPDATE public.fixture_tree_date SET day=2")
	exec("UPDATE profile_tree_v1.clock SET open_day=2")
	if scalar("SELECT open_day FROM profile_tree_v1.clock") != 2 {
		t.Fatal("worker failed to seal first day")
	}
	if _, err := db.ExecContext(ctx, "UPDATE profile_tree_v1.clock SET open_day=4"); err == nil {
		t.Fatal("skipped calendar days")
	}
	if _, err := db.ExecContext(ctx, "UPDATE profile_tree_v1.phenology SET season='autumn' WHERE day=1"); err == nil {
		t.Fatal("changed a sealed phenology input")
	}
	if scalar("SELECT units FROM profile_tree_v1.input_day WHERE owner=$1 AND day=1 AND kind='message'", owner) != 2 {
		t.Fatal("missing committed boundary input")
	}
	var wg sync.WaitGroup
	concurrencyErr := make(chan error, 8)
	for i := 0; i < 6; i++ {
		wg.Add(1)
		go func() { defer wg.Done(); _, _, x := profileTreeAdvance(ctx, db, owner, 90, false); concurrencyErr <- x }()
	}
	wg.Wait()
	close(concurrencyErr)
	for x := range concurrencyErr {
		if x != nil {
			t.Fatal(x)
		}
	}
	if scalar("SELECT day FROM profile_tree_v1.checkpoint WHERE owner=$1", owner) != 1 {
		t.Fatal("competing workers charged multiple days")
	}
	// Synthetic producer days go through the real source tables/triggers; saves/checkpoints go to real PostgreSQL.
	var juvenile, atWinter, spring profileTreeState
	var preRestart []byte
	var anchoredStem, anchoredID string
	type sample struct {
		Day   int              `json:"day"`
		Scope string           `json:"scope"`
		Frame profileTreeFrame `json:"frame"`
	}
	modelSeed := profileTreeDigest(bytes.Repeat([]byte{0x1a}, 32), "owner-render")
	samples := []sample{{0, "synthetic organs only; no visitor or private data", profileTreeNew().frame(modelSeed, nil, nil, false)}}
	first, _, e := profileTreeAdvance(ctx, db, owner, 1, false)
	if e != nil {
		t.Fatal(e)
	}
	samples = append(samples, sample{1, "synthetic organs only; no visitor or private data", first.frame(modelSeed, nil, nil, false)})
	for d := 2; d <= 95; d++ {
		isActive := d <= 30 || d > 54
		if isActive {
			for j := 0; j < 3; j++ {
				c := fmt.Sprintf("fixture-d%03d-message-%02d", d, j)
				exec("INSERT INTO messages(id,client_id,room_id,sender_id,body) VALUES($1,$1,'lab-room',$2,'synthetic')", c, owner)
			}
		}
		if d == 6 {
			exec("INSERT INTO communities(id,creator_id,name,client_id) VALUES('lab-community',$1,'Synthetic','lab-community-client')", owner)
			exec("INSERT INTO global_messages(id,author_id,client_id,body) VALUES('lab-global-message',$1,'shared-client','synthetic')", owner)
			exec("INSERT INTO community_messages(id,community_id,sender_id,client_id,body) VALUES('lab-community-message','lab-community',$1,'shared-client','synthetic')", owner)
			if scalar("SELECT units FROM profile_tree_v1.input_day WHERE owner=$1 AND day=6 AND kind='message'", owner) != 5 {
				t.Fatal("confirmed messages across domains collided")
			}
		}
		if d == 5 {
			var senders sync.WaitGroup
			errch := make(chan error, 20)
			for j := 0; j < 20; j++ {
				senders.Add(1)
				go func(j int) {
					defer senders.Done()
					c := fmt.Sprintf("cap-test-message-%02d", j)
					_, e := db.ExecContext(ctx, "INSERT INTO messages(id,client_id,room_id,sender_id,body) VALUES($1,$1,'lab-room',$2,'synthetic')", c, owner)
					errch <- e
				}(j)
			}
			senders.Wait()
			close(errch)
			for err := range errch {
				if err != nil {
					t.Fatal("concurrent capture", err)
				}
			}
			if scalar("SELECT count(*) FROM profile_tree_v1.credited WHERE owner=$1 AND credited_day=5 AND kind='message'", owner) != 8 {
				t.Fatal("bounded marker retention violated")
			}

			if scalar("SELECT units FROM profile_tree_v1.input_day WHERE owner=$1 AND day=5 AND kind='message'", owner) != 8 {
				t.Fatal("daily cap missing")
			}
		}
		exec("UPDATE public.fixture_tree_date SET day=$1", d+1)
		if _, x := profileTreeTick(ctx, db); x != nil {
			t.Fatal("scheduled advancement", d, x)
		}
		current, _, e := profileTreeAdvance(ctx, db, owner, 10, false)
		if e != nil {
			t.Fatal(e)
		}
		{
			samples = append(samples, sample{d, "synthetic organs only; no visitor or private data", current.frame(modelSeed, nil, nil, false)})
		}
		if d == 22 {
			juvenile = current
			f, _ := read(owner, 200)
			if len(f.Habitat) < 2 || f.Habitat[1].Kind != "chick" {
				t.Fatal("habitat lifecycle didn't persist across days")
			}
		}
		if d == 36 {
			anchoredID = publish("lab_story_anchor_0001", "connections")
			f, _ := read(owner, 200)
			for _, m := range f.Flowers {
				if m.Key == profileTreeKey(profileTreeDigest(bytes.Repeat([]byte{0x1a}, 32), "owner-render"), "story-flower", anchoredID) {
					anchoredStem = m.Stem
				}
			}
			if anchoredStem == "" || anchoredStem == f.Stems[0].Key {
				t.Fatal("new fixture flower has no anchor")
			}
		}
		if d == 37 {
			if e = db.QueryRowContext(ctx, "SELECT frame FROM profile_tree_v1.checkpoint WHERE owner=$1", owner).Scan(&preRestart); e != nil {
				t.Fatal(e)
			}
			var datadir string
			var postmasterStarted time.Time
			if e = db.QueryRowContext(ctx, "SELECT current_setting('data_directory'),pg_postmaster_start_time()").Scan(&datadir, &postmasterStarted); e != nil {
				t.Fatal(e)
			}
			candidate := os.Getenv("TREE_FIXTURE_DATA")
			ctl := os.Getenv("TREE_FIXTURE_PG_CTL")
			if candidate == "" || datadir != candidate || filepath.Base(candidate) != "pgdata" || !strings.HasPrefix(filepath.Base(filepath.Dir(candidate)), "run.") || filepath.Base(ctl) != "pg_ctl" {
				t.Fatal("not the isolated runner cluster")
			}
			db.Close()
			restart := osexec.CommandContext(ctx, ctl, "-D", candidate, "-m", "fast", "-w", "-l", filepath.Join(filepath.Dir(candidate), "postgres.log"), "restart")
			if out, x := restart.CombinedOutput(); x != nil {
				t.Fatalf("isolated postmaster restart: %v %s", x, out)
			}
			db = open()
			var actualStart time.Time
			if e = db.QueryRowContext(ctx, "SELECT pg_postmaster_start_time()").Scan(&actualStart); e != nil || !actualStart.After(postmasterStarted) {
				t.Fatal("database process did not restart", e)
			}
			routeFixture()
			second := []byte{}
			if e = db.QueryRowContext(ctx, "SELECT frame FROM profile_tree_v1.checkpoint WHERE owner=$1", owner).Scan(&second); e != nil || !bytes.Equal(preRestart, second) {
				t.Fatal("failed disk reload")
			}
			if ok, e := profileTreeAudit(ctx, db, owner); e != nil || !ok {
				t.Fatalf("restart replay mismatch: %v", e)
			}
		}
		if d == 73 {
			atWinter = current
			f, _ := read(owner, 200)
			if len(f.Leaves) != 0 || len(f.Habitat) < 2 {
				t.Fatal("winter or habitat conflated")
			}
		}
		if d == 95 {
			spring = current
		}
	}
	if len(spring.Stems) <= len(juvenile.Stems) || len(atWinter.Stems) < len(juvenile.Stems) {
		t.Fatal("woody graph did not advance")
	}
	// Survivor stays on the exact same stem, though the sapling has grown since its publication.
	late, _ := read(owner, 200)
	foundAnchor := false
	for _, m := range late.Flowers {
		if m.Key == profileTreeKey(profileTreeDigest(bytes.Repeat([]byte{0x1a}, 32), "owner-render"), "story-flower", anchoredID) {
			foundAnchor = m.Stem == anchoredStem
		}
	}
	if !foundAnchor {
		t.Fatal("a growing tree moved its surviving flower")
	}
	// Remove random server-issued Story IDs before taking a reproducible cross-process visual digest.
	invoke(real, owner, "DELETE", "/api/v2/stories/"+anchoredID, "", 200)
	invoke(real, owner, "DELETE", "/api/v2/stories/"+visible, "", 200)
	endFrame, endBytes := read(owner, 200)
	if len(endFrame.Leaves) == 0 || endFrame.Habitat[1].Kind != "fledgling" {
		t.Fatal("spring recovery or fledgling missing")
	}
	if ok, e := profileTreeAudit(ctx, db, owner); e != nil || !ok {
		t.Fatalf("95-day replay mismatch: %v", e)
	}
	t.Setenv("ANUXEVE_PROFILE_TREE_PHENOLOGY_AUDIT", "")
	if _, e := profileTreePhenologyReview(ctx, db, owner); e == nil {
		t.Fatal("private companion ran without explicit review gate")
	}
	t.Setenv("ANUXEVE_PROFILE_TREE_PHENOLOGY_AUDIT", "1")
	p95, e := profileTreePhenologyReview(ctx, db, owner)
	if e != nil || p95.day != 95 || len(p95.wood) != len(spring.Stems) {
		t.Fatal("private companion did not cover real closed ledger", e)
	}
	modelOwnerKey := bytes.Repeat([]byte{0x1a}, 32)
	if stage, ok := p95.confirmedWoodStage(modelOwnerKey, spring); !ok || stage != treeLaterallyBranched || p95.woodProof.coverage != treeSealedCoverage || p95.woodProof.receipts != treeSustainedReceipts {
		t.Fatal("current closed owner ledger did not support the independent wood/receipt witness")
	}
	var auditOutput bytes.Buffer
	if e := runProfileTreeMaintenanceInput(ctx, db, []string{"phenology-audit"}, strings.NewReader(owner+"\n"), &auditOutput); e != nil || auditOutput.String() != "phenologyVerified=true model=2\n" {
		t.Fatal("private CLI did not produce the exact redacted proof", e)
	}
	auditOutput.Reset()
	if e := runProfileTreeMaintenanceInput(ctx, db, []string{"phenology-audit"}, strings.NewReader(owner+" "+stranger), &auditOutput); e == nil || auditOutput.Len() != 0 {
		t.Fatal("private CLI accepted ambiguous scope")
	}
	again, e := profileTreePhenologyReview(ctx, db, owner)
	if e != nil || !reflect.DeepEqual(p95, again) {
		t.Fatal("private phenology reconstruction drifted", e)
	}
	if _, e = profileTreePhenologyReview(ctx, db, stranger); e == nil {
		t.Fatal("unenrolled account accepted")
	}
	_, beforeWiltVisitorBytes := read(viewer, 200)
	testProfileTreeWiltCommand(t, ctx, db, owner, stranger)
	if _, raw := read(viewer, 200); raw != beforeWiltVisitorBytes {
		t.Fatal("private leaf audit changed visitor response")
	}
	if _, current := read(owner, 200); current != endBytes {
		t.Fatal("phenology review changed v1 owner bytes")
	}
	if _, _, e := profileTreeAdvance(ctx, db, owner, 30, true); e == nil {
		t.Fatal("partial replay rewound committed history")
	}
	// Repair reference from exact private inputs after deliberately corrupting only the fake database.
	var saved []byte
	if e := db.QueryRowContext(ctx, "SELECT checksum FROM profile_tree_v1.checkpoint WHERE owner=$1", owner).Scan(&saved); e != nil {
		t.Fatal(e)
	}
	exec("UPDATE profile_tree_v1.checkpoint SET checksum=decode(repeat('00',32),'hex') WHERE owner=$1", owner)
	if _, _, e := profileTreeAdvance(ctx, db, owner, 10, false); e == nil {
		t.Fatal("wrong snapshot checksum accepted")
	}
	if _, e := profileTreePhenologyReview(ctx, db, owner); e == nil {
		t.Fatal("private audit accepted corrupted v1 checkpoint")
	}
	testProfileTreeWiltDenied(t, ctx, db, owner)
	// The visitor cannot use or observe even an unreadable/missing owner state.
	_, v1 := read(viewer, 200)
	for i := 1; i <= 4; i++ {
		done, re := profileTreeRepair(ctx, db, owner, 24)
		if re != nil || done != (i == 4) {
			t.Fatalf("resumable repair page %d complete=%v error=%v", i, done, re)
		}
		if i < 4 {
			if scalar("SELECT through FROM profile_tree_v1.rebuild WHERE owner=$1", owner) != i*24 {
				t.Fatal("repair cursor lost")
			}
			if i == 1 {
				db.Close()
				db = open()
				routeFixture()
			}
		}
	}
	if scalar("SELECT count(*) FROM profile_tree_v1.rebuild WHERE owner=$1", owner) != 0 {
		t.Fatal("completed repair leaked staging snapshot")
	}
	var repaired []byte
	if e := db.QueryRowContext(ctx, "SELECT checksum FROM profile_tree_v1.checkpoint WHERE owner=$1", owner).Scan(&repaired); e != nil || !bytes.Equal(saved, repaired) {
		t.Fatal("repair changed verified checksum")
	}

	_, v2 := read(viewer, 200)
	if v1 != v2 {
		t.Fatal("visitor depends on hidden owner checkpoint")
	}
	f2, s2 := read(owner, 200)
	if s2 != endBytes || !reflect.DeepEqual(f2, endFrame) {
		t.Fatal("restore changed rendered owner")
	}
	// Database ACL: a visitor projection role can access the shared calendar and app audience records,
	// but every query fails if it accidentally attempts to select owner checkpoints or daily input.
	var forbidden bool
	if e := db.QueryRowContext(ctx, `SELECT has_table_privilege('anuxeve_tree_visitor_v1','profile_tree_v1.checkpoint','SELECT') OR has_table_privilege('anuxeve_tree_visitor_v1','profile_tree_v1.input_day','SELECT') OR has_table_privilege('anuxeve_tree_visitor_v1','profile_tree_v1.stream','SELECT') OR has_table_privilege('anuxeve_tree_visitor_v1','profile_tree_v1.credited','SELECT')
 OR has_table_privilege('anuxeve_tree_visitor_v1','profile_tree_v1.rebuild','SELECT')
 OR has_table_privilege('anuxeve_tree_visitor_v1','profile_tree_v1.scrub_key','SELECT') OR has_table_privilege('anuxeve_tree_visitor_v1','profile_tree_v1.consent','SELECT')
 OR has_column_privilege('anuxeve_tree_visitor_v1','stories','caption','SELECT')
 OR has_column_privilege('anuxeve_tree_visitor_v1','accounts','email','SELECT')
 OR has_column_privilege('anuxeve_tree_visitor_v1','messages','body','SELECT')`).Scan(&forbidden); e != nil || forbidden {
		t.Fatal("role can see private tree data", e)
	}
	separatePool, e := sql.Open("pgx", dsn+" options='-c role=anuxeve_tree_visitor_v1'")
	if e != nil {
		t.Fatal(e)
	}
	var roleName string
	if e = separatePool.QueryRowContext(ctx, "SELECT current_user").Scan(&roleName); e != nil || roleName != "anuxeve_tree_visitor_v1" {
		t.Fatal("isolation role missing", e)
	}
	rs := &server{db: separatePool, secret: serverKey, profileTreeEnabled: true}
	rm := rs.routes()
	rb := invoke(rm, viewer, "GET", "/api/anuxeve/profile-tree/v1/"+owner, "", 200)
	if rb.Body.String() != v2 {
		t.Fatal("restricted visitor role diverged")
	}
	if _, e := profileTreePhenologyReview(ctx, separatePool, owner); e == nil {
		t.Fatal("restricted visitor role read private phenology")
	}
	testProfileTreeWiltDenied(t, ctx, separatePool, owner)
	separatePool.Close()
	// A broken grant must refuse to serve, rather than silently reading with the application's broader identity.
	exec("GRANT SELECT(secret) ON profile_tree_v1.stream TO anuxeve_tree_visitor_v1")
	read(viewer, 503)
	read(owner, 200)
	exec("REVOKE SELECT(secret) ON profile_tree_v1.stream FROM anuxeve_tree_visitor_v1")
	exec("GRANT SELECT(background) ON public.stories TO anuxeve_tree_visitor_v1")
	read(viewer, 503)
	exec("REVOKE SELECT(background) ON public.stories FROM anuxeve_tree_visitor_v1")
	read(viewer, 200)

	// An explicit pause cannot be interpreted as a user's inactivity. No delivery restarts
	// personally identifiable collection; partial edge days are conservatively unobserved.
	exec("UPDATE profile_tree_v1.clock SET enabled=false")
	read(owner, 404)
	read(viewer, 404)
	if _, e := profileTreePhenologyReview(ctx, db, owner); e == nil {
		t.Fatal("private audit bypassed disabled data permit")
	}
	testProfileTreeWiltDenied(t, ctx, db, owner)
	for j := 0; j < 12; j++ {
		c := fmt.Sprintf("unknown-pause-%d", j)
		exec("INSERT INTO messages(id,client_id,room_id,sender_id,body) VALUES($1,$1,'lab-room',$2,'private')", c, owner)
	}
	if scalar("SELECT count(*) FROM profile_tree_v1.input_day WHERE owner=$1 AND day=96", owner) != 0 {
		t.Fatal("captured while switched off")
	}
	exec("UPDATE public.fixture_tree_date SET day=99")
	exec("UPDATE profile_tree_v1.clock SET enabled=true")
	if _, e := profileTreeTick(ctx, db); e != nil {
		t.Fatal(e)
	}
	frozen, _, e := profileTreeAdvance(ctx, db, owner, 8, false)
	if e != nil {
		t.Fatal(e)
	}
	if frozen.Day != 98 || frozen.Vitality != spring.Vitality || frozen.Reserve != spring.Reserve || frozen.SinceStory != spring.SinceStory || !reflect.DeepEqual(frozen.Stems, spring.Stems) {
		t.Fatal("pause treated as inactivity")
	}
	if ok, e := profileTreeAudit(ctx, db, owner); e != nil || !ok {
		t.Fatal("interrupted input did not replay exactly", e)
	}
	p98, e := profileTreePhenologyReview(ctx, db, owner)
	if e != nil || p98.day != 98 || p98.care != p95.care || !reflect.DeepEqual(p98.wood, p95.wood) {
		t.Fatal("read-only companion charged paused observation days", e)
	}
	if stage, ok := p98.confirmedWoodStage(modelOwnerKey, frozen); !ok || stage != p95.woodProof.stage || p98.woodProof.coverage != treeUnobserved || p98.woodProof.receipts != treeReceiptsUnknown {
		t.Fatal("recorded pause was not isolated from current wood stage")
	}
	_, v2 = read(viewer, 200)
	// Scrub pseudonymous peer tokens, even when the other party deletes their own account separately.
	if scalar("SELECT count(*) FROM profile_tree_v1.credited WHERE owner=$1 AND peer_tag=profile_tree_v1.scrub_tag($2)", owner, other) != 1 {
		t.Fatal("missing peer marker")
	}
	exec("INSERT INTO native_account_deletion_requests(owner_id,operation_id) VALUES($1,'peer_erasure_request_000001')", other)
	exec("UPDATE sessions SET revoked_at=now() WHERE account_id=$1", other)
	exec("UPDATE native_account_deletion_requests SET processing_reviewed_at=now(),processing_started_at=now() WHERE owner_id=$1", other)
	if scalar("SELECT count(*) FROM profile_tree_v1.credited WHERE owner=$1 AND peer_tag=profile_tree_v1.scrub_tag($2)", owner, other) != 0 {
		t.Fatal("surviving peer retained deleted friend's token")
	}
	one, _ := read(owner, 200)
	if len(one.Birds) != 1 || len(one.Habitat) != 0 {
		t.Fatal("deleting a peer retained their bird/group motif")
	}
	_, still := read(viewer, 200)
	if still != v2 {
		t.Fatal("visitor saw another person's erasure")
	}
	// Real source-erasure phase order is preserved; erase only a disposable synthetic account.
	exec("INSERT INTO native_account_deletion_requests(owner_id,operation_id) VALUES($1,'lab_erasure_request_000001')", owner)
	exec("UPDATE sessions SET revoked_at=now() WHERE account_id=$1", owner)
	exec("UPDATE native_account_deletion_requests SET processing_reviewed_at=now(),processing_started_at=now() WHERE owner_id=$1", owner)
	for _, n := range []string{"consent", "stream", "input_day", "credited", "checkpoint", "rebuild"} {
		if scalar("SELECT count(*) FROM profile_tree_v1."+n+" WHERE owner=$1", owner) != 0 {
			t.Fatal("erasure left " + n)
		}
	}
	read(viewer, 404)
	read(owner, 401)
	if _, _, e := profileTreeAdvance(ctx, db, owner, 5, false); !errors.Is(e, sql.ErrNoRows) {
		t.Fatal("erased worker resurrected")
	}
	if _, e := profileTreePhenologyReview(ctx, db, owner); e == nil {
		t.Fatal("erasure did not withdraw private phenology audit")
	}
	testProfileTreeWiltDenied(t, ctx, db, owner)
	t.Log("private phenology: exact 95-day owner ledger replay twice; old owner bytes unchanged; bad checksum, unenrolled owner, permit-off, erasure and restricted visitor denied; 3 unobserved warm days froze the private leaf state")
	if len(samples) != 96 {
		t.Fatal("daily renderer sequence missing")
	}
	mounted := 0
	recent := map[string]profileTreeLeaf{}
	for _, s := range samples {
		this := map[string]profileTreeLeaf{}
		for _, v := range s.Frame.Leaves {
			if old, ok := recent[v.Key]; ok && (old.Stem != v.Stem || old.Side != v.Side || old.Mount != v.Mount) {
				t.Fatal("surviving leaf jumped between supports")
			}
			if v.Mount.Along <= 0 || v.Mount.Along > 1 || v.Mount.Azimuth < 0 || v.Mount.Azimuth >= 2*math.Pi {
				t.Fatal("invalid leaf attachment")
			}
			this[v.Key] = v
			mounted++
		}
		recent = this
	}
	t.Logf("all %d daily frames carry stable glTF meter coordinates and %d checked leaf mounts; masks, disappearance, stale consent retries and interrupted capture were exercised", len(samples), mounted)
	for _, s := range samples {
		for i, stem := range s.Frame.Stems {
			dir := stem.Direction
			if math.Abs(dir[0]*dir[0]+dir[1]*dir[1]+dir[2]*dir[2]-1) > 1e-12 || stem.LengthM <= 0 || stem.TipM >= stem.BaseM || i > 0 && (stem.Parent == "" || stem.Mount <= 0 || stem.Mount > 1) {
				t.Fatal("invalid rest coordinates")
			}
		}
	}
	for i := 1; i < len(samples); i++ {
		prev, after := samples[i-1].Frame, samples[i].Frame
		if prev.SceneKey != after.SceneKey || prev.ScopeKey != after.ScopeKey || len(after.Stems) < len(prev.Stems) {
			t.Fatal("continuity contract")
		}
		for j, x := range prev.Stems {
			y := after.Stems[j]
			if x.Key != y.Key || x.Parent != y.Parent || x.Mount != y.Mount || x.Direction != y.Direction || x.LengthM > y.LengthM || x.BaseM > y.BaseM {
				t.Fatal("survivor snapped")
			}
		}
	}
	t.Run("Updates original publication source", func(t *testing.T) { exerciseTreePostSource(t, ctx, db) })
	t.Run("first commit resident causes", func(t *testing.T) { exerciseTreeResidentCauses(t, ctx, db) })
	t.Run("reversible leaf source through withdrawal", func(t *testing.T) { exerciseTreeWiltSource(t, ctx, db) })
	exec("ALTER TABLE public.native_account_deletion_requests DISABLE TRIGGER profile_tree_scrub")
	if ok, e := profileTreeSchemaReady(ctx, db); e != nil || ok {
		t.Fatal("missing erasure safeguard not detected", e)
	}
	if _, e := profileTreeTick(ctx, db); e == nil {
		t.Fatal("maintenance continued without erasure safeguard")
	}
	if dest := os.Getenv("TREE_FIXTURE_FRAME_JSON"); dest != "" {
		if filepath.Dir(dest) != filepath.Dir(os.Getenv("TREE_FIXTURE_DATA")) {
			t.Fatal("untrusted geometry export path")
		}
		b, e := json.MarshalIndent(samples, "", "  ")
		if e != nil {
			t.Fatal(e)
		}
		out, e := os.OpenFile(dest, os.O_CREATE|os.O_WRONLY|os.O_EXCL, 0600)
		if e != nil {
			t.Fatal(e)
		}
		if _, e = out.Write(b); e != nil {
			t.Fatal(e)
		}
		if e = out.Close(); e != nil {
			t.Fatal(e)
		}
	}
	h := sha256.Sum256([]byte(endBytes))
	t.Logf("legacy stage %d→%d→%d at Story expiry; synthetic PostgreSQL 95 days: %d stems day22, %d day73, %d day95; 6 competing workers; PostgreSQL process restart, 95-day immutable replay, 4-page post-corruption rebuild, stable flower anchor, least-privilege visitor SQL role verified; visual digest %x; current viewer, both blocking directions, close-circle removal, private scene, session revoke, peer and account erasure and disabled owner read verified", before, issued, retired, len(juvenile.Stems), len(atWinter.Stems), len(spring.Stems), h)
}
