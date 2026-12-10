package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http/httptest"
	"reflect"
	"strings"
	"testing"
)

// All schedules here are invented. Both private leaf policies consume the same
// in-memory sealed dates and the same real v1 woody reducer; neither can change v1 bytes.
type wiltFixture struct {
	key      []byte
	w        profileTreeState
	now, old treePhenology
}

func wiltFixtureNew() *wiltFixture {
	return &wiltFixture{key: bytes.Repeat([]byte{0x47}, 32), w: profileTreeNew(), now: treePhenology{leafModel: treeReversibleLeaves}}
}
func (f *wiltFixture) next(t *testing.T, season string, observed, positive bool) {
	t.Helper()
	d := treeClosedDay{day: f.w.Day + 1, season: season, observed: observed}
	if positive {
		d.input = profileTreeInput{Stories: 3, Messages: 2}
	}
	if err := profileTreeApplyClosedDay(&f.w, f.key, d); err != nil {
		t.Fatal(err)
	}
	before, _, err := profileTreePack(f.w)
	if err != nil {
		t.Fatal(err)
	}
	for _, p := range []*treePhenology{&f.old, &f.now} {
		if err := p.step(f.key, d, 1, f.w); err != nil {
			t.Fatal("private reducer", d.day, err)
		}
	}
	after, _, err := profileTreePack(f.w)
	if err != nil || !bytes.Equal(before, after) {
		t.Fatal("private leaf simulation mutated v1 checkpoint")
	}
	if f.old.woodProof != f.now.woodProof {
		t.Fatal("leaf choice changed independent woody evidence")
	}
}
func wiltMaturePair(t *testing.T, clearDays int) *wiltFixture {
	t.Helper()
	f := wiltFixtureNew()
	for i := 0; i < 28; i++ {
		f.next(t, "spring", true, true)
	}
	if len(f.now.wood) < 2 {
		t.Fatal("expected a grown shoot")
	}
	for _, b := range f.now.wood[1].leaves {
		if b.stage != treeExpanded || b.area != 64 || b.cohort != 1 {
			t.Fatal("expected first pair of fully expanded blades")
		}
	}
	for i := 0; i < clearDays; i++ {
		f.next(t, "summer", true, false)
	}
	return f
}
func selectedRelease(p *treePhenology, side int) (treeRelease, bool) {
	for _, r := range p.released {
		if r.stem == 1 && r.side == side {
			return r, true
		}
	}
	return treeRelease{}, false
}
func TestProfileTreeReversibleWilt(t *testing.T) {
	t.Run("one_day_before_commit_recovers_original_pair", func(t *testing.T) {
		f := wiltMaturePair(t, 15)
		initial := f.now.wood[1]
		left := initial.leaves[0]
		right := initial.leaves[1]
		if f.now.day != 43 || left.stage != treeWilting || right.stage != treeWilting || left.curl != 15 || right.curl != 12 {
			t.Fatal("wrong pre-commit fixture", left, right)
		}
		legacyDrop := false
		for day := 1; day <= 7; day++ {
			prev := f.now.wood[1].leaves
			f.next(t, "summer", true, true)
			cur := f.now.wood[1]
			if cur.parent != initial.parent || cur.site != initial.site || cur.record.born != initial.record.born {
				t.Fatal("leaf support changed identity")
			}
			for side, b := range cur.leaves {
				if _, released := selectedRelease(&f.now, side); released || b.cohort != 1 || b.lastRelease != 0 || b.area != 64 || b.pigment != 0 {
					t.Fatal("same blade was replaced or season fabricated")
				}
				if day < 3 && b.curl != prev[side].curl || day >= 3 && prev[side].curl > 0 && b.curl >= prev[side].curl {
					t.Fatal("odd recovery timing", day, side, b)
				}
			}
			if _, ok := selectedRelease(&f.old, 0); ok {
				legacyDrop = true
			}
		}
		for _, b := range f.now.wood[1].leaves {
			if b.stage != treeExpanded || b.curl != 0 || b.reason != treeNoReason {
				t.Fatal("posture did not recover", b)
			}
		}
		if !legacyDrop || f.now.care != treeBalanced {
			t.Fatal("counterfactual failed to distinguish policies")
		}
		t.Log("return on day 44: same two cohorts, anchors, attached areas, no release; curl 15/12 held for two observed returns then gradually reached 0/0. Historical v2 released the left blade.")
	})
	t.Run("one_day_later_committed_left_releases_right_recovers", func(t *testing.T) {
		f := wiltMaturePair(t, 16)
		a, b := f.now.wood[1].leaves[0], f.now.wood[1].leaves[1]
		if f.now.day != 44 || a.stage != treeSeparation || b.stage != treeWilting {
			t.Fatal("expected adjacent cohorts on different sides of commitment")
		}
		release := 0
		for day := 45; day <= 54; day++ {
			f.next(t, "summer", true, true)
			a, b = f.now.wood[1].leaves[0], f.now.wood[1].leaves[1]
			if r, ok := selectedRelease(&f.now, 0); ok {
				if release != 0 || day != 46 || r.reason != treeByProlongedLow || r.cohort != 1 || a.stage != treeBare {
					t.Fatal("duplicate, early, or misattributed separation", day, r)
				}
				release = day
			}
			if _, ok := selectedRelease(&f.now, 1); ok || b.cohort != 1 || b.lastRelease != 0 {
				t.Fatal("adjacent uncommitted blade lost")
			}
			if release > 0 && a.stage != treeBare && a.cohort == 1 {
				t.Fatal("already released cohort reattached")
			}
		}
		if release != 46 || a.cohort != 2 || b.stage != treeExpanded || b.curl != 0 {
			t.Fatal("one-day counterfactual did not split", release, a, b)
		}
		t.Log("return on day 45: already committed left cohort released once on day 46 despite return; opposite original blade recovered; later left growth had a new cohort.")
	})
	t.Run("unknown_warm_days_and_partial_evidence_do_not_commit_or_rescue", func(t *testing.T) {
		f := wiltMaturePair(t, 15)
		pair := f.now.wood[1].leaves
		f.next(t, "summer", false, true)
		for n := 0; n < 11; n++ {
			f.next(t, "summer", true, false)
		}
		if f.now.wood[1].leaves != pair {
			t.Fatal("joined two disjoint zero-receipt windows into a committed blade")
		}
		for n := 0; n < 2; n++ {
			f.next(t, "summer", true, true)
		}
		f.next(t, "summer", false, true)
		for n := 0; n < 2; n++ {
			f.next(t, "summer", true, true)
		}
		if f.now.wood[1].leaves != pair {
			t.Fatal("missing day or disjoint positive windows revived the blade")
		}
		f.next(t, "summer", true, true)
		for side, b := range f.now.wood[1].leaves {
			if b.cohort != 1 || b.curl >= pair[side].curl || b.stage != treeWilting {
				t.Fatal("confirmed return did not gradually uncurl", side, b)
			}
		}
	})
	t.Run("seasonal_control_and_transition_reasons", func(t *testing.T) {
		f := wiltMaturePair(t, 0)
		mixed := wiltMaturePair(t, 16)
		controlReleases, mixedReleases := [2]int{}, [2]int{}
		for n := 0; n < 20; n++ {
			// Known season may progress during a capture outage; no water/social evidence is implied.
			f.next(t, "autumn", n%3 != 0, true)
			mixed.next(t, "autumn", n%3 != 0, true)
			if f.old.wood[1].leaves != f.now.wood[1].leaves || !reflect.DeepEqual(f.old.released, f.now.released) {
				t.Fatal("calendar-only control changed", n)
			}
			for side := 0; side < 2; side++ {
				if r, ok := selectedRelease(&f.now, side); ok {
					if r.reason != treeBySeason || controlReleases[side] != 0 {
						t.Fatal("control mislabeled or duplicated")
					}
					controlReleases[side] = r.day
				}
				if r, ok := selectedRelease(&mixed.now, side); ok {
					want := treeBySeason
					if side == 0 {
						want = treeByProlongedLow
					}
					if r.reason != want || mixedReleases[side] != 0 {
						t.Fatal("calendar relabeled an already committed event or inferred low from an outage")
					}
					mixedReleases[side] = r.day
				}
			}
		}
		if controlReleases[0] == 0 || controlReleases[1] == 0 || controlReleases[0] == controlReleases[1] || mixedReleases[0] == 0 || mixedReleases[1] == 0 {
			t.Fatal("expected separate per-cohort seasonal receipts")
		}
		t.Logf("unchanged autumn-only left/right drops on days %d/%d; mixed warm-to-autumn preserved committed/incoming-season causes on days %d/%d", controlReleases[0], controlReleases[1], mixedReleases[0], mixedReleases[1])
	})
	t.Run("young_attached_leaf_resumes_expanding_not_full_size", func(t *testing.T) {
		f := wiltFixtureNew()
		for n := 0; n < 28; n++ {
			f.next(t, "spring", true, true)
			if len(f.now.wood) > 1 && f.now.wood[1].leaves[0].stage == treeExpanding {
				break
			}
		}
		if len(f.now.wood) < 2 {
			t.Fatal("missing young shoot")
		}
		a := f.now.wood[1].leaves[0]
		if a.area >= 64 || a.stage != treeExpanding {
			t.Fatal("did not capture immature blade")
		}
		for n := 0; n < 13; n++ {
			f.next(t, "summer", true, false)
		}
		if b := f.now.wood[1].leaves[0]; b.stage != treeWilting || b.area != a.area {
			t.Fatal("expanding blade misrepresented")
		}
		for n := 0; n < 3; n++ {
			f.next(t, "summer", true, true)
		}
		b := f.now.wood[1].leaves[0]
		if b.stage != treeExpanding || b.cohort != a.cohort || b.curl != 0 || b.area != a.area {
			t.Fatal("rescue invented a mature or new blade")
		}
		f.next(t, "summer", true, true)
		b = f.now.wood[1].leaves[0]
		if b.area <= a.area || b.area >= 64 || b.cohort != a.cohort {
			t.Fatal("expansion did not resume continuously")
		}
	})
	t.Run("private_schema_and_switches", func(t *testing.T) {
		f := wiltMaturePair(t, 15)
		if raw, err := json.Marshal(f.now); err != nil || string(raw) != "{}" {
			t.Fatal("private posture serialized")
		}
		historical := f.now
		historical.leafModel = treeHistoricalLeaves
		if historical.verify() == nil {
			t.Fatal("v2 accepted an experimental-stage snapshot")
		}
		invalid := f.now
		invalid.leafModel = treeLeafModel(99)
		if invalid.verify() == nil || invalid.leafModel.version() != 0 {
			t.Fatal("unknown leaf policy accepted")
		}
		for m := 0; m < 8; m++ {
			for i, flag := range []string{"ANUXEVE_PROFILE_TREE_V1", "ANUXEVE_PROFILE_TREE_PHENOLOGY_AUDIT", treeWiltFlag} {
				v := ""
				if m&(1<<i) != 0 {
					v = "1"
				}
				t.Setenv(flag, v)
			}
			if treeHistoricalLeaves.auditEnabled() != (m&3 == 3) || treeReversibleLeaves.auditEnabled() != (m == 7) || invalid.leafModel.auditEnabled() {
				t.Fatal("invalid private switch combination", m)
			}
		}
	})
}
func testProfileTreeWiltCommand(t *testing.T, ctx context.Context, db *sql.DB, owner, stranger string) {
	t.Helper()
	check := func(cmd, who, expected string) {
		t.Helper()
		var out bytes.Buffer
		err := runProfileTreeMaintenanceInput(ctx, db, []string{cmd}, strings.NewReader(who+"\n"), &out)
		if (expected == "" && err == nil) || (expected != "" && err != nil) || out.String() != expected {
			t.Fatalf("private maintenance command %s did not honor proof scope: %v", cmd, err)
		}
	}
	t.Setenv(treeWiltFlag, "")
	check("phenology-wilt-audit", owner, "")
	t.Setenv(treeWiltFlag, "1")
	check("phenology-audit", owner, "phenologyVerified=true model=2\n")
	check("phenology-wilt-audit", owner, "phenologyVerified=true model=3\n")
	check("phenology-wilt-audit", stranger, "")
	check("phenology-wilt-audit", owner+" "+stranger, "")
	a, err := profileTreeReviewLeafModel(ctx, db, owner, treeReversibleLeaves)
	if err != nil || a.leafModel != treeReversibleLeaves || a.day != 95 {
		t.Fatal("wilt proof did not match caught-up synthetic stream")
	}
	b, err := profileTreeReviewLeafModel(ctx, db, owner, treeReversibleLeaves)
	if err != nil || !reflect.DeepEqual(a, b) {
		t.Fatal("private candidate replay drifted")
	}
	t.Log("historical and reversible programs retained explicit model-2/model-3 redacted proofs against the same 95-day disposable checkpoint")
}
func testProfileTreeWiltDenied(t *testing.T, ctx context.Context, db *sql.DB, owner string) {
	t.Helper()
	if _, err := profileTreeReviewLeafModel(ctx, db, owner, treeReversibleLeaves); err == nil {
		t.Fatal("private leaf candidate bypassed a withdrawn or unavailable proof")
	}
}

// A paired counterfactual on two independent disposable enrollments. The same invented
// morphology seed is for comparison only; a real client cannot choose or supply it.
func exerciseTreeWiltSource(t *testing.T, ctx context.Context, db *sql.DB) {
	t.Helper()
	var start int
	err := db.QueryRowContext(ctx, `SELECT open_day FROM profile_tree_v1.clock WHERE enabled AND open_day=profile_tree_v1.today()
		AND inet_server_addr()=inet '127.0.0.1' AND inet_client_addr()=inet '127.0.0.1'
		AND current_database()='tree_engine_disposable' AND current_setting('cluster_name')='anuxeve_tree_fixture'
		AND to_regclass('public.fixture_tree_date') IS NOT NULL`).Scan(&start)
	if err != nil || start < 99 {
		t.Fatal("not the guarded synthetic ledger window", err)
	}
	t.Setenv(treeWiltFlag, "1")
	const early, late, room = "wilt_early_fixture", "wilt_late_fixture", "wilt_fixture_room"
	owners := [2]string{early, late}
	const enrollment = "/api/anuxeve/profile-tree/enrollment"
	svc := &server{db: db, secret: []byte("fictional wilt comparison only"), profileTreeEnabled: true}
	h := svc.routes()
	token := func(who string) string { return hashToken("wilt-fixture:" + who) }
	exec := func(q string, args ...any) {
		t.Helper()
		if _, err := db.ExecContext(ctx, q, args...); err != nil {
			t.Fatal(err)
		}
	}
	call := func(who, method, path, body string, status int) {
		t.Helper()
		req := httptest.NewRequest(method, path, strings.NewReader(body)).WithContext(ctx)
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("Authorization", "Bearer "+token(who))
		w := httptest.NewRecorder()
		h.ServeHTTP(w, req)
		if w.Code != status {
			t.Fatalf("synthetic HTTP %s %s expected %d got %d: %s", method, path, status, w.Code, w.Body.String())
		}
	}
	// Author only future fake calendar rows; never modify a previously closed season.
	exec("INSERT INTO profile_tree_v1.phenology SELECT n,'spring' FROM generate_series($1::int,$2::int) n ON CONFLICT DO NOTHING", start+1, start+72)
	exec("UPDATE profile_tree_v1.phenology SET season='autumn' WHERE day BETWEEN $1 AND $2", start+54, start+72)
	for _, owner := range owners {
		exec(`INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style) VALUES($1,$1,$1,$1||'@example.invalid','fictional','2000-01-01','oak')`, owner)
		exec("INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')", hashToken(token(owner)), owner)
		call(owner, "PUT", enrollment, `{"active":true,"expectedRevision":0,"policyVersion":1}`, 200)
		exec("UPDATE profile_tree_v1.stream SET secret=decode(repeat('47',32),'hex') WHERE owner=$1", owner)
	}
	exec("INSERT INTO rooms(id,low_id,high_id) VALUES($1,$2,$3)", room, early, late)
	var finalDrops [2][2]int
	for n := 1; n <= 70; n++ {
		for i, owner := range owners {
			if n <= 28 {
				// Real, committed message table/trigger; no direct writes to units or checkpoints.
				exec(`INSERT INTO messages(id,client_id,room_id,sender_id,body) SELECT $1||n,$1||n,$2,$3,'fictional' FROM generate_series(1,6)n`, fmt.Sprintf("wilt-seed-%s-%02d-", owner, n), room, owner)
			}
			if n >= 44+i {
				body := fmt.Sprintf(`{"body":"fictional","clientId":"wilt-return-%s-%02d"}`, owner, n)
				call(owner, "POST", "/api/v2/rooms/"+room+"/messages", body, 201)
				if n == 44+i {
					call(owner, "POST", "/api/v2/rooms/"+room+"/messages", body, 200)
				}
			}
		}
		exec("UPDATE fixture_tree_date SET day=$1", start+n)
		if _, err := profileTreeTick(ctx, db); err != nil {
			t.Fatal("close paired source day", err)
		}
		if n < 43 || n > 49 && n < 55 {
			continue
		}
		for i, owner := range owners {
			p, err := profileTreeReviewLeafModel(ctx, db, owner, treeReversibleLeaves)
			if err != nil || p.day != n || len(p.wood) < 2 {
				t.Fatal("cannot replay real sealed stream", n, err)
			}
			l, r := p.wood[1].leaves[0], p.wood[1].leaves[1]
			switch {
			case n == 43:
				if l.stage != treeWilting || r.stage != treeWilting || l.cohort != 1 || r.cohort != 1 || l.curl != 15 || r.curl != 12 {
					t.Fatal("pair not equally wilted on last common day", n, i, l, r)
				}
			case n == 44:
				if r.stage != treeWilting || i == 0 && l.stage != treeWilting || i == 1 && l.stage != treeSeparation {
					t.Fatal("one receipt did not distinguish boundary day", n, i, l, r)
				}
			case n == 46:
				drop, ok := selectedRelease(&p, 0)
				if (i == 0 && (ok || l.stage != treeWilting || l.curl != 10)) || (i == 1 && (!ok || drop.cohort != 1 || drop.reason != treeByProlongedLow || l.stage != treeBare)) {
					t.Fatal("earlier returning cohort did not differ from committed one", n, i, l, drop)
				}
			case n == 49:
				if r.cohort != 1 || r.stage != treeExpanded || r.curl != 0 || r.lastRelease != 0 || i == 0 && (l.cohort != 1 || l.stage != treeExpanded || l.lastRelease != 0) || i == 1 && (l.cohort != 2 || l.stage != treeExpanding || l.lastRelease != 46) {
					t.Fatal("early/late intact and successor cohorts diverged", i, l, r)
				}
			}
			if n >= 55 {
				for side := 0; side < 2; side++ {
					if drop, ok := selectedRelease(&p, side); ok {
						if drop.reason != treeBySeason || finalDrops[i][side] != 0 {
							t.Fatal("erroneous seasonal receipt", n, drop)
						}
						finalDrops[i][side] = n
					}
				}
			}
		}
	}
	for i, owner := range owners {
		if finalDrops[i][0] == 0 || finalDrops[i][1] == 0 {
			t.Fatal("normal autumn did not release both attached cohorts", finalDrops)
		}
		var recorded int
		if err := db.QueryRowContext(ctx, "SELECT units FROM profile_tree_v1.input_day WHERE owner=$1 AND day=$2 AND kind='message'", owner, start+43+i).Scan(&recorded); err != nil || recorded != 1 {
			t.Fatal("retry counted as recovery evidence", recorded, err)
		}
		call(owner, "PUT", enrollment, `{"active":false,"expectedRevision":1,"policyVersion":1}`, 200)
		testProfileTreeWiltDenied(t, ctx, db, owner)
	}
	t.Logf("2 synthetic opt-ins, 70 sealed days, same wood seed, accepted and retried HTTP sends: early return retained original left cohort, one-day-later return did not undo day-46 release; both original right blades recovered; after autumn, release days %v; withdrawal denied both replays", finalDrops)
}
