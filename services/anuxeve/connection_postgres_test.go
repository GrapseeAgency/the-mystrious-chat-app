package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
	"time"
)

// Deliberately opt-in for a fresh, socket-only, disposable PostgreSQL database.
func TestConnectionPostgres(t *testing.T) {
	dsn := os.Getenv("ANUXEVE_SPARK_TEST_DSN")
	if dsn == "" {
		t.Skip("set ANUXEVE_SPARK_TEST_DSN to use a disposable PostgreSQL socket")
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	var local, fresh bool
	if err = db.QueryRowContext(ctx, `SELECT inet_server_addr() IS NULL, to_regclass('public.accounts') IS NULL`).Scan(&local, &fresh); err != nil {
		t.Fatal(err)
	}
	if !local || !fresh {
		t.Fatal("requires an empty local database; no writes performed")
	}
	schema, err := os.ReadFile("schema.sql")
	if err != nil {
		t.Fatal(err)
	}
	if _, err = db.ExecContext(ctx, string(schema)); err != nil {
		t.Fatal(err)
	}
	fixtureToken := func(id string) string { return hashToken("connection-test:" + id) }
	for _, id := range []string{"test_a", "test_b", "test_c", "test_d", "test_e"} {
		if _, err = db.ExecContext(ctx, `INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style)
			VALUES ($1,$1,$1,$2,'test fixture','1990-01-01','oak')`, id, id+"@example.invalid"); err != nil {
			t.Fatal(err)
		}
		if _, err = db.ExecContext(ctx, `INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')`, hashToken(fixtureToken(id)), id); err != nil {
			t.Fatal(err)
		}
	}
	s := &server{db: db}
	mux := s.routes()
	const base = "/api/anuxeve/connections"
	call := func(actor, method, path, payload string, status int) map[string]any {
		t.Helper()
		r := httptest.NewRequest(method, base+path, strings.NewReader(payload)).WithContext(ctx)
		r.Header.Set("Authorization", "Bearer "+fixtureToken(actor))
		r.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != status {
			t.Fatalf("%s %s by %s: got %d, want %d: %s", method, path, actor, w.Code, status, w.Body.String())
		}
		var result map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &result); err != nil {
			t.Fatal(err)
		}
		return result
	}
	check := func(result map[string]any, key string, want any) {
		t.Helper()
		if result[key] != want {
			t.Fatalf("%s = %v, want %v", key, result[key], want)
		}
	}
	mutate := func(actor, peer, action string, revision, status int) map[string]any {
		t.Helper()
		return call(actor, http.MethodPost, "/"+peer, fmt.Sprintf(`{"action":%q,"revision":%d}`, action, revision), status)
	}
	count := func(actor string, expected float64) {
		t.Helper()
		result := call(actor, http.MethodGet, "/incoming-count?ownerId=test_b", "", 200)
		check(result, "ownerId", actor)
		check(result, "pendingCount", expected)
	}

	check(mutate("test_a", "test_b", "spark", 0, 200), "state", "outgoing")
	count("test_a", 0)
	count("test_b", 1)
	count("test_c", 0)
	list := call("test_b", http.MethodGet, "?filter=incoming", "", 200)["connections"].([]any)
	if len(list) != 1 {
		t.Fatalf("wrong pending-list size: %d", len(list))
	}
	check(list[0].(map[string]any), "peerId", "test_a")
	sent := call("test_a", http.MethodGet, "?filter=outgoing", "", 200)["connections"].([]any)
	if len(sent) != 1 {
		t.Fatalf("wrong sent-list size: %d", len(sent))
	}
	check(sent[0].(map[string]any), "peerId", "test_b")
	if len(call("test_b", http.MethodGet, "?filter=outgoing", "", 200)["connections"].([]any)) != 0 {
		t.Fatal("recipient could see incoming request in the sent list")
	}

	mutate("test_a", "test_b", "accept", 1, 409)
	mutate("test_c", "test_a", "accept", 0, 409)
	check(mutate("test_b", "test_a", "accept", 1, 200), "state", "connected")
	check(call("test_a", http.MethodGet, "/test_b", "", 200), "state", "connected")
	count("test_b", 0)
	mutate("test_a", "test_b", "remove", 2, 200)
	mutate("test_b", "test_a", "spark", 3, 200)
	mutate("test_b", "test_a", "cancel", 4, 200)
	mutate("test_a", "test_b", "accept", 4, 409)
	mutate("test_a", "test_b", "spark", 5, 200)
	mutate("test_b", "test_a", "decline", 6, 200)
	count("test_b", 0)
	mutate("test_a", "test_b", "spark", 7, 200)
	if _, err = db.ExecContext(ctx, "INSERT INTO blocks(blocker,blocked) VALUES ('test_b','test_a')"); err != nil {
		t.Fatal(err)
	}
	count("test_b", 0)
	hidden := call("test_b", http.MethodGet, "?filter=incoming", "", 200)["connections"].([]any)
	if len(hidden) != 0 {
		t.Fatal("blocked request still listed")
	}
	call("test_a", http.MethodGet, "/test_b", "", 404)
	mutate("test_b", "test_a", "accept", 8, 404)
	block := func(actor, method, peer string, expected bool) {
		t.Helper()
		req := httptest.NewRequest(method, "/api/v2/blocks/"+peer, nil).WithContext(ctx)
		req.Header.Set("Authorization", "Bearer "+fixtureToken(actor))
		out := httptest.NewRecorder()
		mux.ServeHTTP(out, req)
		var reply map[string]any
		if out.Code != http.StatusOK || json.Unmarshal(out.Body.Bytes(), &reply) != nil {
			t.Fatalf("%s blocked status: %d %s", method, out.Code, out.Body.String())
		}
		check(reply, "blocked", expected)
	}
	block("test_b", http.MethodDelete, "test_a", false)
	cleared := call("test_b", http.MethodGet, "/test_a", "", 200)
	check(cleared, "state", "none")
	check(cleared, "revision", float64(9))
	count("test_b", 0)
	mutate("test_b", "test_a", "accept", 8, 409)

	// Repeating an already-applied unblock does not cancel a newer request.
	mutate("test_a", "test_b", "spark", 9, 200)
	block("test_b", http.MethodDelete, "test_a", false)
	count("test_b", 1)
	block("test_b", http.MethodPost, "test_a", true)
	count("test_b", 0)
	block("test_b", http.MethodDelete, "test_a", false)
	check(call("test_a", http.MethodGet, "/test_b", "", 200), "state", "none")
	count("test_b", 0)

	pref := func(actor, method, body string, status int) map[string]any {
		t.Helper()
		r := httptest.NewRequest(method, "/api/anuxeve/connection-preferences", strings.NewReader(body)).WithContext(ctx)
		r.Header.Set("Authorization", "Bearer "+fixtureToken(actor))
		r.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		var result map[string]any
		if w.Code != status || json.Unmarshal(w.Body.Bytes(), &result) != nil {
			t.Fatalf("preference response: %d %s", w.Code, w.Body.String())
		}
		return result
	}
	check(pref("test_a", "GET", "", 200), "preferredSignal", "spark")
	check(pref("test_a", "POST", `{"preferredSignal":"flare","revision":0}`, 200), "revision", float64(1))
	check(pref("test_a", "POST", `{"preferredSignal":"flare","revision":0}`, 200), "revision", float64(1))
	pref("test_a", "POST", `{"preferredSignal":"spark","revision":0}`, 409)
	check(pref("test_c", "GET", "", 200), "preferredSignal", "spark")
	check(call("test_a", "GET", "/test_c", "", 200), "preferredSignal", "flare")
	check(pref("test_c", "POST", `{"acceptsFlare":false,"revision":0}`, 200), "acceptsFlare", false)
	mutate("test_a", "test_c", "flare", 0, 409)
	check(call("test_a", "GET", "/test_c", "", 200), "revision", float64(0))
	check(pref("test_c", "POST", `{"acceptsFlare":true,"revision":1}`, 200), "acceptsFlare", true)

	check(mutate("test_a", "test_c", "flare", 0, 200), "signalKind", "flare")
	received := call("test_c", http.MethodGet, "?filter=incoming", "", 200)["connections"].([]any)
	if len(received) != 1 {
		t.Fatalf("expected a single received Flare, got %d", len(received))
	}
	check(received[0].(map[string]any), "signalKind", "flare")
	check(mutate("test_c", "test_a", "accept", 1, 200), "signalKind", "flare")
	check(call("test_a", http.MethodGet, "/test_c", "", 200), "signalKind", "flare")
	// An owner's cap is never included in a receipt for someone else. Pending
	// requests do not consume capacity, and a rejected accept leaves the request intact.
	check(pref("test_a", "POST", `{"connectionLimit":1,"revision":1}`, 200), "connectionLimit", float64(1))
	check(pref("test_b", "GET", "", 200), "connectionLimit", float64(0))
	check(call("test_b", "GET", "/test_a", "", 200), "connectionLimit", nil)
	prior := int(call("test_b", "GET", "/test_a", "", 200)["revision"].(float64))
	mutate("test_a", "test_b", "spark", prior, 200)
	mutate("test_b", "test_a", "accept", prior+1, 409)
	check(call("test_b", "GET", "/test_a", "", 200), "state", "incoming")
	check(call("test_b", "GET", "/test_a", "", 200), "revision", float64(prior+1))
	check(call("test_c", "GET", "/test_a", "", 200), "state", "connected")
	check(mutate("test_a", "test_c", "remove", 2, 200), "signalKind", nil)
	check(mutate("test_b", "test_a", "accept", prior+1, 200), "state", "connected")

	if _, err = db.ExecContext(ctx, "INSERT INTO close_friends(owner_id,peer_id) VALUES ('test_a','test_b'),('test_b','test_a')"); err != nil {
		t.Fatal(err)
	}
	mutate("test_b", "test_a", "remove", prior+2, 200)
	var hiddenCircleCount, advancedRevisions int
	if err = db.QueryRowContext(ctx, "SELECT (SELECT count(*) FROM close_friends),(SELECT count(*) FROM circle_revisions WHERE revision=1)").Scan(&hiddenCircleCount, &advancedRevisions); err != nil {
		t.Fatal(err)
	}
	if hiddenCircleCount != 0 || advancedRevisions != 2 {
		t.Fatalf("disconnect left old audience grants or revisions: %d, %d", hiddenCircleCount, advancedRevisions)
	}
	// A stale grant written by an old server must not revive on re-accept.
	if _, err = db.ExecContext(ctx, "INSERT INTO close_friends(owner_id,peer_id) VALUES ('test_a','test_b')"); err != nil {
		t.Fatal(err)
	}
	mutate("test_a", "test_b", "spark", prior+3, 200)
	mutate("test_b", "test_a", "accept", prior+4, 200)
	if err = db.QueryRowContext(ctx, "SELECT count(*) FROM close_friends").Scan(&hiddenCircleCount); err != nil || hiddenCircleCount != 0 {
		t.Fatalf("reconnect revived an old audience grant: %d, %v", hiddenCircleCount, err)
	}

	rule := func(actor, peer, signal string, revision, status int) map[string]any {
		return call(actor, http.MethodPost, "/"+peer+"/auto-accept", fmt.Sprintf(`{"signal":%q,"revision":%d}`, signal, revision), status)
	}
	send := func(actor, peer, signal string, revision int) map[string]any {
		return call(actor, http.MethodPost, "/"+peer+"?autoAcceptReceipt=1", fmt.Sprintf(`{"action":%q,"revision":%d}`, signal, revision), 200)
	}
	eventsFor := func(owner string) int {
		t.Helper()
		var count int
		if err := db.QueryRowContext(ctx, "SELECT count(*) FROM account_events WHERE account_id=$1", owner).Scan(&count); err != nil {
			t.Fatal(err)
		}
		return count
	}
	dEvents, eEvents := eventsFor("test_d"), eventsFor("test_e")
	rule("test_d", "test_e", "flare", 0, 200)
	if eventsFor("test_d") != dEvents+1 || eventsFor("test_e") != eEvents {
		t.Fatal("preapproval refresh must notify only its owner")
	}
	rule("test_d", "test_e", "flare", 0, 200)
	if eventsFor("test_d") != dEvents+1 {
		t.Fatal("replaying a rule save must not send a new refresh")
	}

	listRules := func(actor string, expected int) []any {
		req := httptest.NewRequest("GET", "/api/anuxeve/connection-auto-accept?ownerId=test_d", nil).WithContext(ctx)
		req.Header.Set("Authorization", "Bearer "+fixtureToken(actor))
		resp := httptest.NewRecorder()
		mux.ServeHTTP(resp, req)
		var result map[string]any
		if resp.Code != 200 || json.Unmarshal(resp.Body.Bytes(), &result) != nil {
			t.Fatalf("rule listing: %d %s", resp.Code, resp.Body.String())
		}
		check(result, "ownerId", actor)
		if resp.Header().Get("Cache-Control") != "private, no-store" {
			t.Fatal("private rule list was cacheable")
		}
		items := result["rules"].([]any)
		if len(items) != expected {
			t.Fatalf("rule list by %s: got %d, want %d", actor, len(items), expected)
		}
		return items
	}
	check(listRules("test_d", 1)[0].(map[string]any), "peerId", "test_e")
	check(listRules("test_d", 1)[0].(map[string]any), "signal", "flare")
	listRules("test_e", 0)
	check(call("test_e", "GET", "/test_d", "", 200)["autoAcceptRule"].(map[string]any), "signal", "off")
	check(send("test_e", "test_d", "spark", 0), "state", "outgoing")
	mutate("test_e", "test_d", "cancel", 1, 200)
	check(mutate("test_e", "test_d", "flare", 2, 200), "state", "outgoing") // legacy receipt stays compatible
	mutate("test_e", "test_d", "cancel", 3, 200)
	dEvents, eEvents = eventsFor("test_d"), eventsFor("test_e")
	accepted := send("test_e", "test_d", "flare", 4)
	if eventsFor("test_d") <= dEvents || eventsFor("test_e") <= eEvents {
		t.Fatal("accepted request must refresh both accounts")
	}
	check(accepted, "state", "connected")
	check(accepted, "revision", float64(5))
	check(accepted, "signalKind", "flare")
	check(call("test_d", "GET", "/test_e", "", 200)["autoAcceptRule"].(map[string]any), "signal", "off")
	listRules("test_d", 0)
	mutate("test_e", "test_d", "remove", 5, 200)
	check(send("test_e", "test_d", "flare", 6), "state", "outgoing") // one-shot grant was consumed
	rule("test_d", "test_a", "spark", 0, 200)
	check(send("test_a", "test_d", "spark", 0), "state", "outgoing") // sender is already at capacity
	rule("test_c", "test_e", "flare", 0, 200)
	block("test_e", http.MethodPost, "test_c", true)
	rule("test_c", "test_e", "flare", 1, 404)
	block("test_e", http.MethodDelete, "test_c", false)
	rule("test_c", "test_e", "flare", 1, 409) // delayed pre-block intent cannot re-arm the grant
	check(send("test_e", "test_c", "flare", 0), "state", "outgoing")
	t.Run("Global Chat visibility and receipts", func(t *testing.T) {
		testGlobalChatFlow(t, ctx, db, mux, fixtureToken)
	})
}

func testGlobalChatFlow(t *testing.T, ctx context.Context, db *sql.DB, handler http.Handler, token func(string) string) {
	call := func(actor, method string, body map[string]string, status int) map[string]any {
		t.Helper()
		raw, err := json.Marshal(body)
		if err != nil { t.Fatal(err) }
		path := "/api/anuxeve/global-chat"
		if method == http.MethodGet && body["before"] != "" {
			path += "?before=" + body["before"]
		}
		req := httptest.NewRequest(method, path, strings.NewReader(string(raw))).WithContext(ctx)
		req.Header.Set("Authorization", "Bearer "+token(actor))
		req.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, req)
		if w.Code != status || w.Header().Get("Cache-Control") != "private, no-store" {
			t.Fatalf("%s by %s: got %d, want %d: %s", method, actor, w.Code, status, w.Body.String())
		}
		var result map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &result); err != nil { t.Fatal(err) }
		return result
	}
	const alice, bob = "test_d", "test_e"
	for _, actor := range []string{alice, bob} {
		call(actor, http.MethodPost, map[string]string{"action":"join","rulesVersion":"global-v1"}, http.StatusOK)
	}
	send := map[string]string{"action":"send","content":strings.Repeat("🪶",1000),"clientId":"837ba4b1-5c9c-42d2-a2e0-edf4cfa900aa"}
	posted := call(alice, http.MethodPost, send, http.StatusCreated)["message"].(map[string]any)
	id := posted["id"].(string)
	if got := call(bob, http.MethodGet, nil, http.StatusOK)["messages"].([]any); len(got)!=1 || got[0].(map[string]any)["id"]!=id {
		t.Fatalf("expected the valid Unicode post: %v", got)
	}
	report := map[string]string{"action":"report","messageId":id,"reason":"spam"}
	call(bob, http.MethodPost, report, http.StatusOK)
	remove := map[string]string{"action":"remove","messageId":id}
	call(bob, http.MethodPost, remove, http.StatusNotFound)
	for i := 0; i < 2; i++ {
		if receipt := call(alice, http.MethodPost, remove, http.StatusOK); receipt["removedId"] != id {
			t.Fatalf("removal did not confirm the requested post: %v", receipt)
		}
	}
	if got := call(bob, http.MethodGet, nil, http.StatusOK)["messages"].([]any);len(got)!=0 {
		t.Fatal("removed message still visible")
	}
	call(bob, http.MethodPost, report, http.StatusOK)
	report["reason"] = "unsafe"
	call(bob, http.MethodPost, report, http.StatusConflict)
	call(alice, http.MethodPost, send, http.StatusGone)

	historyID := func(i int) string { return fmt.Sprintf("c0000000-0000-4000-8000-0000000000%02d", i) }
	stamp := time.Now().UTC().Truncate(time.Millisecond).Add(-24 * time.Hour)
	for i := 1; i <= 42; i++ {
		if _, err := db.ExecContext(ctx, `INSERT INTO global_messages(id,author_id,client_id,body,created_at)
		 VALUES($1,$2,$3,'history',$5::timestamptz+(100-$4::int)*interval '1 microsecond')`,
			historyID(i), alice, fmt.Sprintf("history-fixture-%d", i), i, stamp); err != nil {
			t.Fatal(err)
		}
	}
	if _, err := db.ExecContext(ctx, `INSERT INTO global_messages(id,author_id,client_id,body,created_at,hidden_at)
	 VALUES ('d0000000-0000-4000-8000-000000000001',$1,'hidden-fixture','hidden',now(),now()),
	        ('d0000000-0000-4000-8000-000000000002','test_c','blocked-fixture','blocked',now(),NULL)`, alice); err != nil {
		t.Fatal(err)
	}
	if _, err := db.ExecContext(ctx, "INSERT INTO blocks(blocker,blocked) VALUES($1,'test_c')", bob); err != nil {
		t.Fatal(err)
	}
	latest := call(bob, http.MethodGet, nil, http.StatusOK)
	first := latest["messages"].([]any)
	before := latest["nextCursor"].(string)
	if len(first) != 40 || first[0].(map[string]any)["id"] != historyID(1) ||
		first[39].(map[string]any)["id"] != historyID(40) || !strings.HasPrefix(before, "u") {
		t.Fatal("latest history leaked an excluded author or sorted equal milliseconds incorrectly")
	}
	older := call(bob, http.MethodGet, map[string]string{"before": before}, http.StatusOK)
	tail := older["messages"].([]any)
	if len(tail) != 2 || tail[0].(map[string]any)["id"] != historyID(41) ||
		tail[1].(map[string]any)["id"] != historyID(42) || older["nextCursor"] != nil {
		t.Fatal("older history repeated or omitted a message")
	}

	if _, err := db.ExecContext(ctx, "UPDATE global_members SET rules_version='legacy-test' WHERE account_id=$1", bob); err != nil {
		t.Fatal(err)
	}
	stale := call(bob, http.MethodGet, nil, http.StatusOK)
	if stale["joined"] != false || len(stale["messages"].([]any)) != 0 || stale["nextCursor"] != nil {
		t.Fatal("obsolete consent retained access to the feed")
	}
	call(bob, http.MethodPost, map[string]string{"action": "join", "rulesVersion": "legacy-test"}, http.StatusConflict)
	call(bob, http.MethodPost, map[string]string{"action": "join", "rulesVersion": "global-v1"}, http.StatusOK)
}
