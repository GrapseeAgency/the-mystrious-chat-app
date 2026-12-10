package main

import (
	"context"
	"encoding/json"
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
// operation; fixture-only routes create synthetic sessions or drain pending
// index work without exposing a test surface in the deployed server.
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
		if _, err = tx.ExecContext(ctx, "INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style,private_account) VALUES($1,$1,$1,$1||'@example.invalid','unused',DATE '1990-01-01','oak',$2)", id, r.URL.Query().Get("private") == "1"); err != nil {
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
	m.HandleFunc("POST /__updates_lab/refresh-index", func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("X-Updates-Lab") != lab {
			w.WriteHeader(404)
			return
		}
		for i := 0; i < 20; i++ {
			var pending bool
			if e := db.QueryRowContext(r.Context(), "SELECT EXISTS(SELECT 1 FROM update_document_jobs)").Scan(&pending); e != nil {
				w.WriteHeader(500)
				return
			}
			if !pending {
				w.WriteHeader(204)
				return
			}
			if e := s.runUpdatesDocumentBatch(r.Context()); e != nil {
				w.WriteHeader(500)
				return
			}
		}
		w.WriteHeader(503)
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
	t.Run("search continuations expire and cannot move between requests or viewers", func(t *testing.T) {
		now := time.Now().UTC()
		req := updatesSearchRequest{Query: "cold forest", Request: "00000000-0000-4000-8000-000000000901"}
		point := updatesReadPoint{created: now.UnixMicro(), rank: 4321, seq: 81}
		req.Cursor = s.searchPageToken("alice", req, point)
		if got, e := s.searchPoint("alice", req, now.Add(14*time.Minute)); e != nil || got != point {
			t.Fatalf("lost valid cursor: %v", e)
		}
		other := req
		other.Query = "winter forest"
		for _, trial := range []struct {
			viewer string
			r      updatesSearchRequest
			at     time.Time
		}{
			{"alice", req, now.Add(16 * time.Minute)}, {"alice", req, now.Add(-10 * time.Second)}, {"bob", req, now}, {"alice", other, now},
		} {
			if _, e := s.searchPoint(trial.viewer, trial.r, trial.at); e == nil {
				t.Fatal("accepted wrong or expired cursor")
			}
		}
	})
	t.Run("latest replies still read under saturated public discovery", func(t *testing.T) {
		key := faultAccount(t, db, "demo_thread_load")
		id := faultPublish(t, m, key, "Discussion lane fixture")
		if !s.updatesDiscoveryLane.take("demo_public_lane_a") {
			t.Fatal("first discovery slot not available")
		}
		defer s.updatesDiscoveryLane.release("demo_public_lane_a")
		if !s.updatesDiscoveryLane.take("demo_public_lane_b") {
			t.Fatal("second discovery slot not available")
		}
		defer s.updatesDiscoveryLane.release("demo_public_lane_b")
		requireFaultHTTP(t, m, "GET", updatesPath+"/posts/"+id+"/discussion?order=relevant", key, "", 503)
		requireFaultHTTP(t, m, "GET", updatesPath+"/posts/"+id+"/discussion?order=latest", key, "", 200)
	})
	t.Run("reading discussions does not create feed measurements or snapshots", func(t *testing.T) {
		var count int
		if e := db.QueryRowContext(ctx, "SELECT (SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_outcomes WHERE viewer_id=$1)", "demo_thread_reader").Scan(&count); e != nil || count != 0 {
			t.Fatalf("discussion ranking data: %d, %v", count, e)
		}
	})
	t.Run("explicit public search never creates a ranking page or impression", func(t *testing.T) {
		var n int
		if e := db.QueryRowContext(ctx, "SELECT (SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)", "demo_search_reader").Scan(&n); e != nil || n != 0 {
			t.Fatalf("rank records: %d, %v", n, e)
		}
	})
	t.Run("reviewed interests survive retirement and never overwrite an unobserved category", func(t *testing.T) {
		const owner = "demo_topic_retirement"
		key := faultAccount(t, db, owner)
		path := updatesPath + "/interests?receipt=1"
		faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES('fixture-archive','Archive')")
		read := func() json.RawMessage {
			t.Helper()
			var state struct {
				Review json.RawMessage `json:"review"`
			}
			if e := json.Unmarshal([]byte(requireFaultHTTP(t, m, "GET", path, key, "", 200)), &state); e != nil || len(state.Review) == 0 {
				t.Fatal("missing interest review", e)
			}
			return state.Review
		}
		put := func(prior json.RawMessage, topics []string, status int) {
			t.Helper()
			payload, e := json.Marshal(map[string]any{"expected": prior, "topics": topics})
			if e != nil {
				t.Fatal(e)
			}
			requireFaultHTTP(t, m, "PUT", path, key, string(payload), status)
		}
		put(read(), []string{"fixture-archive"}, 200)
		whenAvailable := read()
		faultExec(t, db, "UPDATE update_topics SET enabled=false WHERE slug='fixture-archive'")
		put(whenAvailable, []string{"science"}, 409)
		put(read(), []string{"fixture-archive", "science"}, 409)
		put(read(), []string{"science"}, 200)
		faultCount(t, db, 2, "SELECT count(*) FROM update_interests WHERE viewer_id=$1", owner)
		faultExec(t, db, "UPDATE update_topics SET enabled=true WHERE slug='fixture-archive'")
		var restored struct {
			Topics []string `json:"topics"`
		}
		if e := json.Unmarshal(read(), &restored); e != nil || len(restored.Topics) != 2 || restored.Topics[0] != "fixture-archive" || restored.Topics[1] != "science" {
			t.Fatal("retired choices were silently lost", e)
		}
	})
	t.Run("publication receipts fail closed without the guard and erase in owner-only batches", func(t *testing.T) {
		tx, e := db.BeginTx(ctx, nil)
		if e != nil {
			t.Fatal(e)
		}
		defer tx.Rollback()
		// This transaction rolls back entirely in the disposable fixture.
		if _, e = tx.ExecContext(ctx, `ALTER TABLE update_posts DISABLE TRIGGER update_guard_publication_decision`); e != nil {
			t.Fatal(e)
		}
		if failure, ok := updatesPublicationWritesAllowed(ctx, tx, "00000000-0000-4000-8000-000000000001").(apiError); !ok || failure.Status != http.StatusServiceUnavailable {
			t.Fatal("native publication did not fail closed")
		}
		if _, e = tx.ExecContext(ctx, `INSERT INTO update_publication_operations(owner_id,client_id,state)
 SELECT 'demo_send_journal','00000000-0000-4000-8000-'||lpad(i::text,12,'0'),'cancelled' FROM generate_series(1,70) i`); e != nil {
			t.Fatal(e)
		}
		count := func(owner string) int {
			var n int
			if e := tx.QueryRowContext(ctx, "SELECT count(*) FROM update_publication_operations WHERE owner_id=$1", owner).Scan(&n); e != nil {
				t.Fatal(e)
			}
			return n
		}
		start, other := count("demo_send_journal"), count("demo_outsider")
		remaining, e := eraseUpdatesPublicationDecisions(ctx, tx, "demo_send_journal")
		if e != nil || !remaining || start-count("demo_send_journal") != 64 || count("demo_outsider") != other {
			t.Fatal("first receipt-erasure batch or owner fence failed", e)
		}
		remaining, e = eraseUpdatesPublicationDecisions(ctx, tx, "demo_send_journal")
		if e != nil || remaining || count("demo_send_journal") != 0 || count("demo_outsider") != other {
			t.Fatal("final receipt-erasure batch failed", e)
		}
	})
}
