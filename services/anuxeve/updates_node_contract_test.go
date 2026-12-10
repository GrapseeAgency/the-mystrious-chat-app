package main

import (
	"context"
	"database/sql"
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

func waitUpdatesLabBlocker(t *testing.T, ctx context.Context, db *sql.DB, blocker int) {
	t.Helper()
	deadline := time.Now().Add(3 * time.Second)
	for {
		var waiting bool
		if err := db.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE datname=current_database() AND $1::int=ANY(pg_blocking_pids(pid)))", blocker).Scan(&waiting); err != nil {
			t.Fatal(err)
		}
		if waiting {
			return
		}
		if time.Now().After(deadline) {
			t.Fatal("request did not reach its expected database lock")
		}
		time.Sleep(5 * time.Millisecond)
	}
}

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
	t.Run("own report history is bounded, content-free, and independent of author appeals", func(t *testing.T) { checkUpdatesReportHistoryLab(t, db, m, s) })
	t.Run("optional private author cases and appeals over loopback", func(t *testing.T) { checkUpdatesAuthorCasesLab(t, db, m, []byte(lab)) })
	t.Run("rising topic pages require current thresholds, signed scope and public eligibility", func(t *testing.T) { checkNativeRisingTopicLab(t, db, m, s) })
	t.Run("a followed comment cannot reopen a withdrawn or expired ranked window", func(t *testing.T) { checkFollowedReplyWindowLab(t, db, m, []byte(lab)) })
	t.Run("opening a followed comment creates no feed pages, signals, outcomes or impressions", func(t *testing.T) {
		faultCount(t, db, 0, `SELECT (SELECT count(*) FROM update_signals WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_outcomes WHERE viewer_id=$1)`, "demo_hint_open_only")
	})
	t.Run("saved reply receipt rechecks a locked parent without adding ranked signals", func(t *testing.T) { checkUpdatesSavedReplyLab(t, db, m) })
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
	t.Run("native reply observes a hide committed while its send waits for the viewer", func(t *testing.T) {
		const reader = "demo_reply_lock_reader"
		key := faultAccount(t, db, reader)
		author := faultAccount(t, db, "demo_reply_lock_writer")
		root := faultPublish(t, m, author, "Visible before a reply starts.")
		path := updatesPath + "/posts/" + root + "/discussion"
		requireFaultHTTP(t, m, "GET", path, key, "", 200)
		tx, e := db.BeginTx(ctx, nil)
		if e != nil {
			t.Fatal(e)
		}
		defer tx.Rollback()
		if e = lockAccounts(ctx, tx, reader); e != nil {
			t.Fatal(e)
		}
		var blocker int
		if e = tx.QueryRowContext(ctx, "SELECT pg_backend_pid()").Scan(&blocker); e != nil {
			t.Fatal(e)
		}
		if _, e = tx.ExecContext(ctx, "INSERT INTO update_signals(viewer_id,post_id,kind) VALUES($1,$2,'hide')", reader, root); e != nil {
			t.Fatal(e)
		}
		id, e := randomHex(16)
		if e != nil {
			t.Fatal(e)
		}
		payload, e := json.Marshal(map[string]string{"clientId": id, "body": "Before eligibility changed.", "kind": "reply", "parentId": root, "audience": "public"})
		if e != nil {
			t.Fatal(e)
		}
		done := make(chan int, 1)
		go func() { status, _, _ := faultHTTP(m, "POST", path, key, string(payload)); done <- status }()
		waitUpdatesLabBlocker(t, ctx, db, blocker)
		if e = tx.Commit(); e != nil {
			t.Fatal(e)
		}
		select {
		case status := <-done:
			if status != 404 {
				t.Fatalf("reply returned %d after concurrent hide", status)
			}
		case <-time.After(3 * time.Second):
			t.Fatal("blocked reply did not return")
		}
		var stored bool
		if e = db.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM update_posts WHERE author_id=$1 AND client_id=$2)", reader, id).Scan(&stored); e != nil || stored {
			t.Fatalf("unexpected publication: %v, %v", stored, e)
		}
	})
	t.Run("reading discussions does not create feed measurements or snapshots", func(t *testing.T) {
		var count int
		if e := db.QueryRowContext(ctx, "SELECT (SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_outcomes WHERE viewer_id=$1)", "demo_thread_reader").Scan(&count); e != nil || count != 0 {
			t.Fatalf("discussion ranking data: %d, %v", count, e)
		}
	})
	t.Run("a new reply report rechecks the parent after a concurrent audience restriction", func(t *testing.T) {
		const actor = "demo_report_lock_reader"
		reader := faultAccount(t, db, actor)
		author := faultAccount(t, db, "demo_report_lock_author")
		root := faultPublish(t, m, author, "Thread open when the form was shown.")
		id, e := randomHex(16)
		if e != nil {
			t.Fatal(e)
		}
		child, e := json.Marshal(map[string]string{"kind": "reply", "clientId": id, "parentId": root, "audience": "public", "body": "Eligible when reviewed."})
		if e != nil {
			t.Fatal(e)
		}
		raw := requireFaultHTTP(t, m, "POST", updatesPath+"/posts/"+root+"/discussion", author, string(child), 201)
		var reply struct{ ID string }
		if e = json.Unmarshal([]byte(raw), &reply); e != nil || reply.ID == "" {
			t.Fatalf("no reply: %v", e)
		}
		requireFaultHTTP(t, m, "GET", updatesPath+"/posts/"+root+"/discussion?order=latest", reader, "", 200)
		tx, e := db.BeginTx(ctx, nil)
		if e != nil {
			t.Fatal(e)
		}
		defer tx.Rollback()
		var blocker int
		if e = tx.QueryRowContext(ctx, "SELECT pg_backend_pid()").Scan(&blocker); e != nil {
			t.Fatal(e)
		}
		if _, e = tx.ExecContext(ctx, "UPDATE update_posts SET audience='connections' WHERE id=$1", root); e != nil {
			t.Fatal(e)
		}
		path := updatesPath + "/posts/" + root + "/discussion/" + reply.ID + "/report?receipt=1"
		done := make(chan int, 1)
		go func() {
			status, _, _ := faultHTTP(m, "POST", path, reader, `{"reason":"other","details":"Reviewed before the audience changed."}`)
			done <- status
		}()
		waitUpdatesLabBlocker(t, ctx, db, blocker)
		if e = tx.Commit(); e != nil {
			t.Fatal(e)
		}
		select {
		case status := <-done:
			if status != 404 {
				t.Fatalf("new report after withdrawal: %d", status)
			}
		case <-time.After(3 * time.Second):
			t.Fatal("report worker did not return")
		}
		faultCount(t, db, 0, "SELECT count(*) FROM update_reports WHERE reporter_id=$1 AND post_id=$2", actor, reply.ID)
	})
	t.Run("reply reporting stores one private action without new ranking data", func(t *testing.T) {
		const reader = "demo_thread_reporter"
		var reports, noteSize, rank int
		if err := db.QueryRowContext(ctx, `SELECT
         (SELECT count(*) FROM update_reports WHERE reporter_id=$1),
         (SELECT coalesce(max(char_length(details)),0) FROM update_reports WHERE reporter_id=$1 AND reason='harassment'),
         (SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_outcomes WHERE viewer_id=$1)`, reader).Scan(&reports, &noteSize, &rank); err != nil || reports != 1 || noteSize != 500 || rank != 0 {
			t.Fatalf("reports=%d details length=%d ranked records=%d err=%v", reports, noteSize, rank, err)
		}
	})
	t.Run("deliberately opening a quoted original creates no ranking measurement", func(t *testing.T) {
		var n int
		if e := db.QueryRowContext(ctx, "SELECT (SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_outcomes WHERE viewer_id=$1)", "demo_quote_reader").Scan(&n); e != nil || n != 0 {
			t.Fatalf("expected no quoted-read measurements, got %d: %v", n, e)
		}
	})
	t.Run("explicit public search never creates a ranking page or impression", func(t *testing.T) {
		var n int
		if e := db.QueryRowContext(ctx, "SELECT (SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)", "demo_search_reader").Scan(&n); e != nil || n != 0 {
			t.Fatalf("rank records: %d, %v", n, e)
		}
	})
	t.Run("draft clear waiting behind a replacement cannot remove unreviewed work", func(t *testing.T) {
		const owner = "demo_draft_clear_lock"
		key := faultAccount(t, db, owner)
		requireFaultHTTP(t, m, "PUT", updatesPath+"/draft", key, `{"expectedRevision":0,"draft":{"body":"First reviewed version","audience":"connections"}}`, 200)
		tx, e := db.BeginTx(ctx, nil)
		if e != nil {
			t.Fatal(e)
		}
		defer tx.Rollback()
		if e = lockAccounts(ctx, tx, owner); e != nil {
			t.Fatal(e)
		}
		if _, e = tx.ExecContext(ctx, `UPDATE update_drafts SET revision=2,payload='{"body":"Independent new version","audience":"connections"}'::jsonb WHERE owner_id=$1`, owner); e != nil {
			t.Fatal(e)
		}
		var blocker int
		if e = tx.QueryRowContext(ctx, "SELECT pg_backend_pid()").Scan(&blocker); e != nil {
			t.Fatal(e)
		}
		done := make(chan int, 1)
		go func() {
			status, _, _ := faultHTTP(m, "POST", updatesPath+"/draft/clear", key, `{"expectedRevision":1}`)
			done <- status
		}()
		waitUpdatesLabBlocker(t, ctx, db, blocker)
		if e = tx.Commit(); e != nil {
			t.Fatal(e)
		}
		select {
		case status := <-done:
			if status != 409 {
				t.Fatalf("stale clear gave %d", status)
			}
		case <-time.After(3 * time.Second):
			t.Fatal("clear did not return")
		}
		faultCount(t, db, 1, "SELECT count(*) FROM update_drafts WHERE owner_id=$1 AND revision=2 AND payload->>'body'='Independent new version'", owner)
		faultCount(t, db, 0, "SELECT count(*) FROM update_posts WHERE author_id=$1", owner)
	})
	t.Run("retiring a publication topic preserves the draft and permits a reviewed correction", func(t *testing.T) {
		const owner = "demo_labels_retired"
		const retired = "fixture-retired-post"
		key := faultAccount(t, db, owner)
		faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES($1,'Withdrawn publication label')", retired)
		draftPath := updatesPath + "/draft"
		item := map[string]any{"body": "Keep the author's original words.", "audience": "connections", "language": "sv", "topics": []string{retired}, "media": []any{}}
		encode := func(v any) string {
			t.Helper()
			b, e := json.Marshal(v)
			if e != nil {
				t.Fatal(e)
			}
			return string(b)
		}
		write := func(expected int, code int) string {
			t.Helper()
			return requireFaultHTTP(t, m, "PUT", draftPath, key, encode(map[string]any{"expectedRevision": expected, "draft": item}), code)
		}
		write(0, 200)
		faultExec(t, db, "UPDATE update_topics SET enabled=false WHERE slug=$1", retired)
		read := func() struct {
			Revision int
			Draft    map[string]any
		} {
			t.Helper()
			var r struct {
				Revision int
				Draft    map[string]any
			}
			if e := json.Unmarshal([]byte(requireFaultHTTP(t, m, "GET", draftPath, key, "", 200)), &r); e != nil {
				t.Fatal(e)
			}
			return r
		}
		initial := read()
		if initial.Revision != 1 || encode(initial.Draft["topics"]) != encode([]string{retired}) {
			t.Fatalf("retirement mutated the private draft")
		}
		var catalog struct {
			ViewerID string
			Catalog  []struct{ ID string }
		}
		if e := json.Unmarshal([]byte(requireFaultHTTP(t, m, "GET", updatesPath+"/topics?receipt=1", key, "", 200)), &catalog); e != nil || catalog.ViewerID != owner {
			t.Fatalf("catalog owner: %v", e)
		}
		for _, row := range catalog.Catalog {
			if row.ID == retired {
				t.Fatal("retired category was selectable")
			}
		}
		write(1, 400)
		const sendKey = "00000000-0000-4000-8000-000000000a11"
		send := func(cid string, revision int, code int) {
			t.Helper()
			payload := map[string]any{"clientId": cid, "kind": "post", "draftRevision": revision}
			for k, v := range item {
				payload[k] = v
			}
			requireFaultHTTP(t, m, "POST", updatesPath+"/posts?receipt=1", key, encode(payload), code)
		}
		send(sendKey, 1, 400)
		if got := read(); encode(got) != encode(initial) {
			t.Fatal("rejected label consumed or altered draft")
		}
		requireFaultHTTP(t, m, "PUT", updatesPath+"/publication-receipts/"+sendKey+"/cancel", key, "", 200)
		item["topics"] = []string{"books"}
		write(1, 200)
		send(sendKey, 2, 409)
		const newKey = "00000000-0000-4000-8000-000000000a12"
		send(newKey, 2, 201)
		got := read()
		if got.Revision != 3 || got.Draft != nil {
			t.Fatal("corrected draft not consumed")
		}
		var count int
		if e := db.QueryRowContext(ctx, "SELECT count(*) FROM update_posts p JOIN update_post_topics t ON t.post_id=p.id WHERE p.author_id=$1 AND p.client_id=$2 AND p.language='sv' AND t.topic='books'", owner, newKey).Scan(&count); e != nil || count != 1 {
			t.Fatalf("stored classification: %d, %v", count, e)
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
