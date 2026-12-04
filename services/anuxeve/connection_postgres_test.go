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
	for _, id := range []string{"test_a", "test_b", "test_c"} {
		if _, err = db.ExecContext(ctx, `INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style)
			VALUES ($1,$1,$1,$2,'test fixture','1990-01-01','oak')`, id, id+"@example.invalid"); err != nil {
			t.Fatal(err)
		}
		if _, err = db.ExecContext(ctx, `INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')`, hashToken(id), id); err != nil {
			t.Fatal(err)
		}
	}
	s := &server{db: db}
	mux := http.NewServeMux()
	route(mux, "GET /api/anuxeve/connections", s.connections)
	route(mux, "GET /api/anuxeve/connections/{peer}", s.connection)
	route(mux, "POST /api/anuxeve/connections/{peer}", s.changeConnection)
	route(mux, "GET /api/anuxeve/connections/incoming-count", s.incomingConnectionCount)
	route(mux, "POST /api/v2/blocks/{peer}", s.block)
	route(mux, "DELETE /api/v2/blocks/{peer}", s.unblock)
	const base = "/api/anuxeve/connections"
	call := func(actor, method, path, payload string, status int) map[string]any {
		t.Helper()
		r := httptest.NewRequest(method, base+path, strings.NewReader(payload)).WithContext(ctx)
		r.Header.Set("Authorization", "Bearer "+actor)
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
		req.Header.Set("Authorization", "Bearer "+actor)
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

}
