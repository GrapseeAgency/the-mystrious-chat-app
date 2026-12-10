package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strconv"
	"strings"
	"testing"
	"time"
)

// Only the pre-existing disposable PostgreSQL journey calls this fixture. The optional
// capability is enabled on an additional loopback handler, never on the base server.
func checkUpdatesAuthorCasesLab(t *testing.T, db *sql.DB, disabled http.Handler, secret []byte) {
	const owner = "demo_case_writer"
	key := faultAccount(t, db, owner)
	other := faultAccount(t, db, "demo_case_peer")
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	if !updatesAppealsReady(ctx, db) {
		t.Fatal("disposable appeal schema unavailable")
	}
	const list = updatesPath + "/moderation?receipt=1&scope="
	requireFaultHTTP(t, disabled, "GET", list+"active", key, "", 404)
	srv := &server{db: db, secret: secret, updatesEnabled: true, updatesAppealsEnabled: true}
	mux := http.NewServeMux()
	srv.registerUpdates(mux)
	httpLab := httptest.NewServer(mux)
	defer httpLab.Close()
	read := func(method, route, bearer, body string, want int) map[string]any {
		t.Helper()
		req, e := http.NewRequestWithContext(ctx, method, httpLab.URL+route, strings.NewReader(body))
		if e != nil {
			t.Fatal(e)
		}
		if bearer != "" {
			req.Header.Set("Authorization", "Bearer "+bearer)
		}
		req.Header.Set("Content-Type", "application/json")
		res, e := httpLab.Client().Do(req)
		if e != nil {
			t.Fatal(e)
		}
		defer res.Body.Close()
		b, e := io.ReadAll(io.LimitReader(res.Body, 1<<20))
		if e != nil {
			t.Fatal(e)
		}
		if res.StatusCode != want {
			t.Fatalf("%s %s returned %d; expected %d: %s", method, route, res.StatusCode, want, b)
		}
		if want >= 300 || want == 204 {
			return nil
		}
		if !strings.Contains(res.Header.Get("Cache-Control"), "no-store") {
			t.Fatal("missing no-store")
		}
		var value map[string]any
		if e = json.Unmarshal(b, &value); e != nil {
			t.Fatal(e)
		}
		return value
	}
	checkItem := func(raw any) map[string]any {
		t.Helper()
		v, ok := raw.(map[string]any)
		if !ok || len(v) != 7 {
			t.Fatalf("unexpected case shape: %v", raw)
		}
		for _, field := range []string{"postId", "holdVersion", "held", "status", "heldAt", "submittedAt", "resolvedAt"} {
			if _, ok := v[field]; !ok {
				t.Fatalf("missing %s", field)
			}
		}
		return v
	}
	page := func(filter, cursor, bearer string, want int) map[string]any {
		t.Helper()
		v := read("GET", list+filter+"&cursor="+url.QueryEscape(cursor), bearer, "", want)
		if want == 200 {
			picked := owner
			if bearer == other {
				picked = "demo_case_peer"
			}
			if len(v) != 5 || v["viewerId"] != picked || v["scope"] != filter || v["requestedCursor"] != cursor {
				t.Fatal("case page scope mismatch")
			}
			items, ok := v["items"].([]any)
			if !ok || len(items) > 30 {
				t.Fatal("invalid bounded case page")
			}
			for _, item := range items {
				checkItem(item)
			}
		}
		return v
	}
	read("GET", list+"active", "", "", 401)
	page("arbitrary", "", key, 400)
	if n := len(page("active", "", key, 200)["items"].([]any)); n != 0 {
		t.Fatalf("expected empty, got %d", n)
	}
	// No actual operator decision is made. These isolated fixtures simulate recorded
	// review state, with sentinel content/identity that must never reach an author response.
	faultExec(t, db, `INSERT INTO update_posts(id,author_id,audience,kind,body,client_id,intent_hash,held_at)
       SELECT 'lab_case_'||g,$1,'connections','post','private held body','case-op-'||g,'lab',clock_timestamp() FROM generate_series(1,32) g`, owner)
	faultExec(t, db, `INSERT INTO update_review_audit(post_id,actor,database_role,decision,reason)
       SELECT id,'lab staff','lab role','hold','private staff rationale' FROM update_posts WHERE author_id=$1 ORDER BY seq`, owner)
	first := page("active", "", key, 200)
	rows := first["items"].([]any)
	if len(rows) != 30 {
		t.Fatalf("first page = %d", len(rows))
	}
	cursor, ok := first["next"].(string)
	if !ok || cursor == "" {
		t.Fatal("missing continuation")
	}
	last := page("active", cursor, key, 200)
	if len(last["items"].([]any)) != 2 || last["next"] != nil {
		t.Fatal("incorrect second page")
	}
	seen := map[string]bool{}
	for _, item := range append(rows, last["items"].([]any)...) {
		p := checkItem(item)["postId"].(string)
		if seen[p] {
			t.Fatal("duplicate case")
		}
		seen[p] = true
	}
	page("submitted", cursor, key, 409)
	page("active", cursor, other, 409)
	page("active", "changed", key, 409)
	if len(page("active", "", other, 200)["items"].([]any)) != 0 {
		t.Fatal("different owner's list leaked")
	}
	one := checkItem(rows[0])
	post, hold := one["postId"].(string), one["holdVersion"].(string)
	detail := func(version string) string {
		return updatesPath + "/posts/" + post + "/appeal/" + version + "?receipt=1"
	}
	checkProof := func(v map[string]any, want, version string) {
		t.Helper()
		if len(v) != 2 || v["viewerId"] != owner {
			t.Fatal("wrong case receipt")
		}
		item := checkItem(v["item"])
		if item["postId"] != post || item["holdVersion"] != version || item["status"] != want {
			t.Fatalf("unexpected case: %v", item)
		}
	}
	checkProof(read("GET", detail(hold), key, "", 200), "eligible", hold)
	read("GET", detail("0"+hold), key, "", 404)
	read("GET", detail(hold), other, "", 404)
	addRecord := func(decision string) string {
		t.Helper()
		var id int64
		if e := db.QueryRowContext(ctx, `INSERT INTO update_review_audit(post_id,actor,database_role,decision,reason)
          VALUES($1,'lab staff','lab role',$2,'private decision') RETURNING id`, post, decision).Scan(&id); e != nil {
			t.Fatal(e)
		}
		return strconv.FormatInt(id, 10)
	}
	repeat := addRecord("hold")
	read("GET", detail(repeat), key, "", 404)
	const claims = `{"statement":"  My private appeal about this update.  "}`
	read("PUT", detail(hold), other, claims, 404)
	read("PUT", detail(hold), key, `{"statement":" "}`, 400)
	read("PUT", detail(hold), key, `{"statement":"`+strings.Repeat("羽", 1001)+`"}`, 400)
	checkProof(read("PUT", detail(hold), key, claims, 200), "pending", hold)
	checkProof(read("PUT", detail(hold), key, claims, 200), "pending", hold)
	read("PUT", detail(hold), key, `{"statement":"Different statement."}`, 409)
	submitted := page("submitted", "", key, 200)["items"].([]any)
	if len(submitted) != 1 || checkItem(submitted[0])["holdVersion"] != hold {
		t.Fatal("missing submitted case")
	}
	faultCount(t, db, 1, "SELECT count(*) FROM update_moderation_appeals WHERE post_id=$1 AND statement='My private appeal about this update.'", post)
	addRecord("restore")
	faultExec(t, db, "UPDATE update_posts SET held_at=NULL WHERE id=$1", post)
	checkProof(read("GET", detail(hold), key, "", 200), "closed", hold)
	checkProof(read("PUT", detail(hold), key, claims, 200), "closed", hold)
	again := addRecord("hold")
	faultExec(t, db, "UPDATE update_posts SET held_at=clock_timestamp() WHERE id=$1", post)
	checkProof(read("GET", detail(again), key, "", 200), "eligible", again)
	checkProof(read("GET", detail(hold), key, "", 200), "closed", hold)
	faultExec(t, db, `INSERT INTO update_moderation_appeals(hold_id,post_id,statement) SELECT h.id,p.id,'private seeded statement'
      FROM update_posts p JOIN update_review_audit h ON h.id=`+updatesActiveHold+` WHERE p.author_id=$1 ON CONFLICT DO NOTHING`, owner)
	sp := page("submitted", "", key, 200)
	sp2 := page("submitted", sp["next"].(string), key, 200)
	if len(sp["items"].([]any)) != 30 || len(sp2["items"].([]any)) != 3 || sp2["next"] != nil {
		t.Fatal("bad submitted history boundary")
	}
	// Simulate existing completed records, without calling any operator workflow.
	for index, status := range []string{"accepted", "denied"} {
		entry := checkItem(rows[index+1])
		pid, hid := entry["postId"].(string), entry["holdVersion"].(string)
		faultExec(t, db, `UPDATE update_moderation_appeals SET status=$1,resolved_at=clock_timestamp(),resolved_actor='fixture staff',
          resolved_role='fixture role',resolution_reason='private review reason' WHERE hold_id=$2::bigint`, status, hid)
		if status == "accepted" {
			faultExec(t, db, `INSERT INTO update_review_audit(post_id,actor,database_role,decision,reason) VALUES($1,'fixture','fixture','restore','internal')`, pid)
			faultExec(t, db, "UPDATE update_posts SET held_at=NULL WHERE id=$1", pid)
		}
		v := read("GET", updatesPath+"/posts/"+pid+"/appeal/"+hid+"?receipt=1", key, "", 200)
		entry = checkItem(v["item"])
		if entry["status"] != status || entry["held"] != (status == "denied") || entry["resolvedAt"] == nil {
			t.Fatal("incorrect resolved author status")
		}
		read("GET", updatesPath+"/posts/"+pid, other, "", 404) // source privacy does not change
	}
	read("DELETE", updatesPath+"/posts/"+post, key, "", 204)
	read("GET", detail(hold), key, "", 404)
	read("GET", detail(again), key, "", 404)
	for _, raw := range page("submitted", "", key, 200)["items"].([]any) {
		if checkItem(raw)["postId"] == post {
			t.Fatal("deleted case resurfaced")
		}
	}
	faultCount(t, db, 0, "SELECT count(*) FROM update_moderation_appeals WHERE post_id=$1", post)
	for _, table := range []string{"update_feed_pages", "update_feed_impressions", "update_feed_outcomes"} {
		faultCount(t, db, 0, fmt.Sprintf("SELECT count(*) FROM %s WHERE viewer_id=$1", table), owner)
	}
}
