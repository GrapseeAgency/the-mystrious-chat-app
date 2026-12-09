package main

import (
	"context"
	"net/http"
	"net/http/httptest"
	"os"
	"os/exec"
	"regexp"
	"testing"
	"time"
)

var updatesLabName = regexp.MustCompile("^demo_[a-z0-9_]{1,22}$")

// Test-only bridge. The real Updates and block handlers receive every social
// operation; this one local route merely creates synthetic accounts and sessions.
func TestUpdatesNodeJourney(t *testing.T) {
	if os.Getenv("ANUXEVE_UPDATES_RUN_NODE_JOURNEY") != "1" {
		t.Skip("explicit disposable journey not requested")
	}
	if os.Getenv(updatesFaultLab) == "" {
		t.Fatal("the disposable PostgreSQL lab is required")
	}
	node, err := exec.LookPath("node")
	if err != nil {
		t.Fatal("Node.js is required")
	}
	db, _ := openUpdatesFaultDB(t)
	lab, err := randomHex(24)
	if err != nil {
		t.Fatal(err)
	}
	s := &server{db: db, secret: []byte(lab), updatesEnabled: true, updatesTextSchema: true, updatesTextEnabled: true,
		updatesActivitySchema: true, updatesActivityEnabled: true, updatesRankSlots: make(chan struct{}, 3),
		updatesReuseSlots: make(chan struct{}, 4), updatesVideoSlots: make(chan struct{}, 1), uploads: make(chan struct{}, 4)}
	m := http.NewServeMux()
	s.registerUpdates(m)
	route(m, "POST /api/v2/blocks/{peer}", s.block)
	route(m, "DELETE /api/v2/blocks/{peer}", s.unblock)
	m.HandleFunc("POST /__updates_lab/accounts/{id}", func(w http.ResponseWriter, r *http.Request) {
		id := r.PathValue("id")
		if r.Header.Get("X-Updates-Lab") != lab || !updatesLabName.MatchString(id) {
			w.WriteHeader(http.StatusNotFound)
			return
		}
		ctx := r.Context()
		tx, err := db.BeginTx(ctx, nil)
		if err != nil {
			w.WriteHeader(500)
			return
		}
		defer tx.Rollback()
		key, err := randomHex(32)
		if err != nil {
			w.WriteHeader(500)
			return
		}
		if _, err = tx.ExecContext(ctx, "INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style) VALUES($1,$1,$1,$1||'@example.invalid','unused',DATE '1990-01-01','oak')", id); err != nil {
			w.WriteHeader(409)
			return
		}
		if _, err = tx.ExecContext(ctx, "INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')", hashToken(key), id); err != nil {
			w.WriteHeader(500)
			return
		}
		if err = tx.Commit(); err != nil {
			w.WriteHeader(500)
			return
		}
		respond(w, 201, map[string]string{"id": id, "token": key})
	})
	httpLab := httptest.NewServer(m)
	defer httpLab.Close()
	ctx, cancel := context.WithTimeout(context.Background(), 80*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, node, "--test", "--test-concurrency=1", "tools/updates_feed_journey.test.mjs")
	cmd.Env = append(os.Environ(), "ANUXEVE_UPDATES_HTTP_LAB="+httpLab.URL, "ANUXEVE_UPDATES_HTTP_LAB_KEY="+lab)
	output, err := cmd.CombinedOutput()
	t.Logf("JavaScript HTTP journey:\n%s", output)
	if err != nil {
		t.Fatalf("JavaScript HTTP journey failed: %v", err)
	}
}
