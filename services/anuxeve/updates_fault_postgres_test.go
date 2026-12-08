package main

import (
	"bufio"
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"os/exec"
	"sort"
	"strings"
	"sync"
	"testing"
	"time"
)

const updatesFaultLab = "ANUXEVE_UPDATES_FAULT_LAB_DSN"

func openUpdatesFaultDB(t *testing.T) (*sql.DB, string) {
	t.Helper()
	raw := os.Getenv(updatesFaultLab)
	if raw == "" {
		t.Skip("disposable Updates PostgreSQL lab not configured")
	}
	u, err := url.Parse(raw)
	if err != nil || u.Scheme != "postgres" || u.Hostname() != "127.0.0.1" ||
		u.Port() == "" || u.Path != "/postgres" || u.RawQuery != "sslmode=disable" || u.Fragment != "" {
		t.Fatal("use an explicit IPv4 loopback PostgreSQL lab")
	}
	adm, err := sql.Open("pgx", raw)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { _ = adm.Close() })
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	var cluster string
	if err = adm.QueryRowContext(ctx, "SELECT current_setting('cluster_name')").Scan(&cluster); err != nil || cluster != "anuxeve-updates-fault-lab" {
		t.Fatalf("refusing to create a database outside the named disposable fault cluster: %v", err)
	}

	suffix, err := randomHex(8)
	if err != nil {
		t.Fatal(err)
	}
	name := "updates_fault_" + suffix + "_rank_eval"
	if _, err = adm.ExecContext(ctx, "CREATE DATABASE "+name); err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() {
		c, stop := context.WithTimeout(context.Background(), 5*time.Second)
		defer stop()
		if _, err := adm.ExecContext(c, "DROP DATABASE "+name+" WITH (FORCE)"); err != nil {
			t.Error(err)
		}
	})
	u.Path = "/" + name
	db, err := sql.Open("pgx", u.String())
	if err != nil {
		t.Fatal(err)
	}
	db.SetMaxOpenConns(16)
	t.Cleanup(func() { _ = db.Close() })
	schema, err := migrations.ReadFile("schema.sql")
	if err != nil {
		t.Fatal(err)
	}
	for n := 0; n < 2; n++ {
		if _, err = db.ExecContext(ctx, string(schema)); err != nil {
			t.Fatalf("apply schema pass %d: %v", n+1, err)
		}
	}
	return db, u.String()
}

func faultExec(t *testing.T, db *sql.DB, q string, params ...any) {
	t.Helper()
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	if _, err := db.ExecContext(ctx, q, params...); err != nil {
		t.Fatal(err)
	}
}

func faultCount(t *testing.T, db *sql.DB, want int, q string, params ...any) {
	t.Helper()
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	var got int
	if err := db.QueryRowContext(ctx, q, params...).Scan(&got); err != nil || got != want {
		t.Fatalf("count: got %d, want %d, err=%v; %s", got, want, err, q)
	}
}

func faultAccount(t *testing.T, db *sql.DB, id string) string {
	t.Helper()
	faultExec(t, db, `INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style)
	 VALUES($1,$1,$1,$1||'@example.invalid','unused',DATE '1990-01-01','oak')`, id)
	key := hashToken("fault-lab-session-" + id)
	faultExec(t, db, `INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')`, hashToken(key), id)
	return key
}
func faultHTTP(h http.Handler, method, path, key, body string) (int, string, http.Header) {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	r.Header.Set("Authorization", "Bearer "+key)
	r.Header.Set("Content-Type", "application/json")
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	return w.Code, w.Body.String(), w.Header()
}
func requireFaultHTTP(t *testing.T, h http.Handler, method, path, key, body string, want int) string {
	t.Helper()
	code, data, _ := faultHTTP(h, method, path, key, body)
	if code != want {
		t.Fatalf("%s %s: got %d, want %d: %s", method, path, code, want, data)
	}
	return data
}
func faultPublish(t *testing.T, h http.Handler, key, body string) string {
	t.Helper()
	cid, err := randomHex(16)
	if err != nil {
		t.Fatal(err)
	}
	in, err := json.Marshal(map[string]string{"clientId": cid, "audience": "public", "body": body})
	if err != nil {
		t.Fatal(err)
	}
	raw := requireFaultHTTP(t, h, "POST", updatesPath+"/posts", key, string(in), 201)
	var p struct{ ID string }
	if err = json.Unmarshal([]byte(raw), &p); err != nil || p.ID == "" {
		t.Fatalf("invalid post receipt: %q", raw)
	}
	return p.ID
}

// Child claims real persisted work and waits so the parent can kill its process.
func TestUpdatesFaultLeaseChild(t *testing.T) {
	raw := os.Getenv("ANUXEVE_UPDATES_FAULT_CHILD_DSN")
	if raw == "" {
		t.Skip("worker subprocess only")
	}
	u, err := url.Parse(raw)
	if err != nil || u.Hostname() != "127.0.0.1" || !strings.HasPrefix(u.Path, "/updates_fault_") ||
		!strings.HasSuffix(u.Path, "_rank_eval") || u.RawQuery != "sslmode=disable" {
		t.Fatal("non-lab child database")
	}
	db, err := sql.Open("pgx", raw)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	s := &server{db: db}
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	jobs, err := s.claimUpdatesEmbeddingJobs(ctx, "fault-model", "fault-dead-worker")
	if err != nil || len(jobs) != 1 {
		t.Fatalf("child did not claim exactly one job: %v, count=%d", err, len(jobs))
	}
	fmt.Println("fault-worker-claimed")
	time.Sleep(20 * time.Second)
	t.Fatal("parent failed to kill the worker")
}

func TestUpdatesPostgresFaultRecovery(t *testing.T) {
	db, dsn := openUpdatesFaultDB(t)
	s := &server{db: db, secret: []byte("isolated-updates-fault-lab-key-32bytes"), updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 3), updatesReuseSlots: make(chan struct{}, 4), updatesTelemetry: &updatesServiceTelemetry{}}
	mux := http.NewServeMux()
	s.registerUpdates(mux)
	author := faultAccount(t, db, "fault_author")
	viewer := faultAccount(t, db, "fault_viewer")
	fresh := faultAccount(t, db, "fault_new")
	faultExec(t, db, "INSERT INTO update_embedding_runtime(singleton,model) VALUES(true,'fault-model')")
	faultExec(t, db, "INSERT INTO update_follows(viewer_id,author_id) VALUES('fault_viewer','fault_author')")
	p := faultPublish(t, mux, author, "faultlab public document for worker recovery")
	faultCount(t, db, 1, "SELECT count(*) FROM update_document_jobs WHERE post_id=$1", p)
	faultCount(t, db, 0, "SELECT count(*) FROM update_discovery_docs WHERE post_id=$1", p)
	if err := s.runUpdatesDocumentBatch(context.Background()); err != nil {
		t.Fatal(err)
	}
	faultCount(t, db, 1, "SELECT count(*) FROM update_discovery_docs WHERE post_id=$1", p)
	faultCount(t, db, 0, "SELECT count(*) FROM update_document_jobs WHERE post_id=$1", p)

	t.Run("killed_worker_lease_recovery", func(t *testing.T) {
		ctx, cancel := context.WithTimeout(context.Background(), 12*time.Second)
		defer cancel()
		cmd := exec.CommandContext(ctx, os.Args[0], "-test.run=^TestUpdatesFaultLeaseChild$")
		cmd.Env = append(os.Environ(), "ANUXEVE_UPDATES_FAULT_CHILD_DSN="+dsn)
		out, err := cmd.StdoutPipe()
		if err != nil {
			t.Fatal(err)
		}
		cmd.Stderr = os.Stderr
		if err = cmd.Start(); err != nil {
			t.Fatal(err)
		}
		marker := false
		for scan := bufio.NewScanner(out); scan.Scan(); {
			if scan.Text() == "fault-worker-claimed" {
				marker = true
				break
			}
			t.Log(scan.Text())
		}
		if e := cmd.Process.Kill(); e != nil && marker {
			t.Fatal(e)
		}
		_ = cmd.Wait()
		if !marker {
			t.Fatal("child did not publish its lease checkpoint")
		}
		faultCount(t, db, 1, `SELECT count(*) FROM update_embedding_jobs WHERE post_id=$1
		 AND lease_token='fault-dead-worker' AND lease_until>now()`, p)
		jobs, err := s.claimUpdatesEmbeddingJobs(context.Background(), "fault-model", "early-worker")
		if err != nil || len(jobs) != 0 {
			t.Fatalf("live lease was stolen: %v, %d", err, len(jobs))
		}
		if os.Getenv("ANUXEVE_UPDATES_FAULT_REAL_LEASE") == "1" {
			var until time.Time
			if err = db.QueryRow("SELECT lease_until FROM update_embedding_jobs WHERE post_id=$1", p).Scan(&until); err != nil {
				t.Fatal(err)
			}
			if remaining := time.Until(until); remaining > 0 {
				time.Sleep(remaining + 75*time.Millisecond)
			}
			t.Log("waited for the original 45-second lease to expire")
		} else {
			// Fast path for local reruns. It still exercises the real claim predicate.
			faultExec(t, db, "UPDATE update_embedding_jobs SET lease_until=now()-interval '1 second' WHERE post_id=$1", p)
		}

		jobs, err = s.claimUpdatesEmbeddingJobs(context.Background(), "fault-model", "replacement-worker")
		if err != nil || len(jobs) != 1 || jobs[0].id != p {
			t.Fatalf("job not reclaimed: %v, %d", err, len(jobs))
		}
		v := make([]float64, 384)
		v[0] = 1
		if err = s.settleUpdatesEmbedding(context.Background(), "fault-model", "fault-dead-worker", jobs[0], v); err != nil {
			t.Fatal(err)
		}
		faultCount(t, db, 0, "SELECT count(*) FROM update_discovery_docs WHERE post_id=$1 AND vector IS NOT NULL", p)
		if err = s.settleUpdatesEmbedding(context.Background(), "fault-model", "replacement-worker", jobs[0], v); err != nil {
			t.Fatal(err)
		}
		faultCount(t, db, 1, "SELECT count(*) FROM update_discovery_docs WHERE post_id=$1 AND cardinality(vector)=384", p)
		faultCount(t, db, 0, "SELECT count(*) FROM update_embedding_jobs WHERE post_id=$1", p)
	})

	t.Run("slow_inference_and_retry", func(t *testing.T) {
		pending := faultPublish(t, mux, author, "faultlab slow inference leaves the feed responsive")
		if err := s.runUpdatesDocumentBatch(context.Background()); err != nil {
			t.Fatal(err)
		}
		started := make(chan struct{}, 1)
		local := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			// Read the small request so the peer's timeout cancels this handler.
			_, _ = io.Copy(io.Discard, r.Body)
			started <- struct{}{}
			select {
			case <-r.Context().Done():
			case <-time.After(time.Second):
			}
		}))
		defer local.Close()
		e := newUpdatesEmbedder(local.URL+"/embed", "fault-model")
		if e == nil {
			t.Fatal("loopback inference endpoint rejected")
		}
		e.client.Timeout = 170 * time.Millisecond
		finished := make(chan struct{})
		go func() { defer close(finished); s.runUpdatesEmbeddingBatch(context.Background(), e) }()
		select {
		case <-started:
		case <-time.After(3 * time.Second):
			t.Fatal("worker never called slow sidecar")
		}
		data := requireFaultHTTP(t, mux, "GET", updatesPath+"/feed?mode=following", viewer, "", 200)
		if !strings.Contains(data, pending) {
			t.Fatal("following omitted newly published post during inference")
		}
		select {
		case <-finished:
		case <-time.After(3 * time.Second):
			t.Fatal("worker did not time out")
		}
		faultCount(t, db, 1, `SELECT count(*) FROM update_embedding_jobs WHERE post_id=$1 AND attempts=1
		 AND lease_token IS NULL AND available_at>now()`, pending)
		faultCount(t, db, 0, "SELECT count(*) FROM update_discovery_docs WHERE post_id=$1 AND vector IS NOT NULL", pending)
	})

	t.Run("ranking_deadline_fallback", func(t *testing.T) {
		locked, err := db.BeginTx(context.Background(), nil)
		if err != nil {
			t.Fatal(err)
		}
		defer locked.Rollback()
		if _, err = locked.Exec("LOCK TABLE update_topic_aliases IN ACCESS EXCLUSIVE MODE"); err != nil {
			t.Fatal(err)
		}
		started := time.Now()
		raw := requireFaultHTTP(t, mux, "GET", updatesPath+"/feed?mode=for-you", viewer, "", 200)
		var snap struct {
			Snapshot    string
			RankVersion string
		}
		if err = json.Unmarshal([]byte(raw), &snap); err != nil || snap.Snapshot == "" || snap.RankVersion != updatesFallbackVersion {
			t.Fatalf("rich retrieval did not fall back: %s, err=%v", raw, err)
		}
		t.Logf("fallback responded in %s with rich-ranking source still locked", time.Since(started).Round(time.Millisecond))
		if err = locked.Rollback(); err != nil {
			t.Fatal(err)
		}
	})

	t.Run("duplicate_refresh_reuses_without_taking_rank_slots", func(t *testing.T) {
		const owner = "fault_viewer"
		if !s.updatesRankOwners.try(s.updatesRankSlots, owner) {
			t.Fatal("could not reserve the viewer's first ranking slot")
		}
		defer s.updatesRankOwners.release(s.updatesRankSlots, owner)
		if s.updatesRankOwners.try(s.updatesRankSlots, owner) {
			t.Fatal("one viewer acquired two ranking slots")
		}
		code, _, headers := faultHTTP(mux, "GET", updatesPath+"/feed?mode=for-you", viewer, "")
		if code != 200 || headers.Get("X-Anuxeve-Feed-Snapshot") != "reused" {
			t.Fatalf("duplicate did not reuse its snapshot: %d %v", code, headers)
		}
		if len(s.updatesRankSlots) != 1 || len(s.updatesReuseSlots) != 0 {
			t.Fatal("duplicate did not leave both capacity lanes in the expected state")
		}
		code, _, headers = faultHTTP(mux, "GET", updatesPath+"/feed?mode=for-you", author, "")
		if code != 200 || headers.Get("X-Anuxeve-Feed-Snapshot") != "" {
			t.Fatalf("another viewer could not rank independently: %d %v", code, headers)
		}
	})

	t.Run("statement_caps_never_raise_operator_limit", func(t *testing.T) {
		ctx := context.Background()
		tx, err := db.BeginTx(ctx, nil)
		if err != nil {
			t.Fatal(err)
		}
		defer tx.Rollback()
		for _, tc := range []struct{ operator, want string }{{"600ms", "300ms"}, {"90ms", "90ms"}} {
			if _, err = tx.ExecContext(ctx, "SELECT set_config('statement_timeout',$1,true)", tc.operator); err != nil {
				t.Fatal(err)
			}
			prior, err := limitUpdatesStatement(ctx, tx, 300)
			if err != nil {
				t.Fatal(err)
			}
			var got string
			if err = tx.QueryRowContext(ctx, "SHOW statement_timeout").Scan(&got); err != nil || got != tc.want {
				t.Fatalf("operator %s: got %s, want %s, err=%v", tc.operator, got, tc.want, err)
			}
			if err = restoreUpdatesStatement(ctx, tx, prior); err != nil {
				t.Fatal(err)
			}
			if err = tx.QueryRowContext(ctx, "SHOW statement_timeout").Scan(&got); err != nil || got != tc.operator {
				t.Fatalf("operator limit not restored: got %s, want %s, err=%v", got, tc.operator, err)
			}
		}
	})

	t.Run("privacy_change_during_inference_and_load", func(t *testing.T) {
		target := faultPublish(t, mux, author, "faultlab privacy withdrawal previously public")
		faultExec(t, db, `INSERT INTO update_media(id,owner_id,post_id,ordinal,description,client_id,input_digest,mime,data)
		 VALUES('faultmedia','fault_author',$1,0,'photo','faultmedia','x','image/png',decode('89504e470d0a1a0a','hex'))`, target)
		if err := s.runUpdatesDocumentBatch(context.Background()); err != nil {
			t.Fatal(err)
		}
		raw := requireFaultHTTP(t, mux, "GET", updatesPath+"/feed?mode=for-you", viewer, "", 200)
		var snap struct{ Snapshot string }
		if err := json.Unmarshal([]byte(raw), &snap); err != nil || snap.Snapshot == "" || !strings.Contains(raw, target) {
			t.Fatalf("fixture not visible in original snapshot: %s, err=%v", raw, err)
		}
		requireFaultHTTP(t, mux, "GET", updatesPath+"/media/faultmedia", viewer, "", 200)
		started, give := make(chan struct{}, 1), make(chan struct{})
		var release sync.Once
		defer release.Do(func() { close(give) })
		local := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			var in struct {
				Inputs []string `json:"inputs"`
			}
			_ = json.NewDecoder(r.Body).Decode(&in)
			if !strings.Contains(strings.Join(in.Inputs, " "), "faultlab privacy withdrawal") {
				t.Error("worker did not select target")
			}
			started <- struct{}{}
			select {
			case <-give:
			case <-time.After(4 * time.Second):
				return
			}
			v := make([][]float64, len(in.Inputs))
			for i := range v {
				v[i] = make([]float64, 384)
				v[i][0] = 1
			}
			_ = json.NewEncoder(w).Encode(map[string]any{"model": "fault-model", "vectors": v})
		}))
		defer local.Close()
		e := newUpdatesEmbedder(local.URL+"/embed", "fault-model")
		if e == nil {
			t.Fatal("invalid inference endpoint")
		}
		done := make(chan struct{})
		go func() { defer close(done); s.runUpdatesEmbeddingBatch(context.Background(), e) }()
		select {
		case <-started:
		case <-time.After(3 * time.Second):
			t.Fatal("no inference in flight")
		}
		requireFaultHTTP(t, mux, "PUT", updatesPath+"/posts/"+target+"/restrict", author, "", 204)
		faultCount(t, db, 0, "SELECT count(*) FROM update_discovery_docs WHERE post_id=$1", target)
		faultCount(t, db, 0, "SELECT count(*) FROM update_embedding_jobs WHERE post_id=$1", target)
		release.Do(func() { close(give) })
		select {
		case <-done:
		case <-time.After(3 * time.Second):
			t.Fatal("inference completion stuck")
		}
		faultCount(t, db, 0, "SELECT count(*) FROM update_discovery_docs WHERE post_id=$1", target)
		for i := 0; i < cap(s.updatesRankSlots); i++ {
			s.updatesRankSlots <- struct{}{}
		}
		defer func() {
			for i := 0; i < cap(s.updatesRankSlots); i++ {
				<-s.updatesRankSlots
			}
		}()
		code, _, headers := faultHTTP(mux, "GET", updatesPath+"/feed?mode=for-you", fresh, "")
		if code != 503 || headers.Get("Retry-After") == "" {
			t.Fatalf("overload without a snapshot: %d %v", code, headers)
		}
		const n = 80
		type measurement struct {
			err     error
			elapsed time.Duration
			status  int
		}
		results := make(chan measurement, n)
		paths := []string{
			updatesPath + "/feed?mode=for-you&snapshot=" + snap.Snapshot + "&after=0",
			updatesPath + "/posts/" + target, updatesPath + "/media/faultmedia",
			updatesPath + "/search?q=privacy+withdrawal", updatesPath + "/feed?mode=for-you",
		}
		for i := 0; i < n; i++ {
			go func(i int) {
				started := time.Now()
				path := paths[i%len(paths)]
				c, b, h := faultHTTP(mux, "GET", path, viewer, "")
				expect := 200
				if i%len(paths) == 1 || i%len(paths) == 2 {
					expect = 404
				}
				m := measurement{elapsed: time.Since(started), status: c}
				if strings.Contains(b, target) || strings.Contains(b, "faultmedia") || strings.Contains(b, "faultlab privacy withdrawal") {
					m.err = errors.New("withdrawn content surfaced")
				}
				if c != expect && !((i%len(paths) == 3 || i%len(paths) == 4) && c == 503 && h.Get("Retry-After") != "") {
					m.err = fmt.Errorf("unexpected status %d for path index %d: %s", c, i%len(paths), b)
				}
				if i%len(paths) == 4 && c == 200 && h.Get("X-Anuxeve-Feed-Snapshot") != "reused" {
					m.err = errors.New("fresh ranking ran during overload")
				}
				results <- m
			}(i)
		}
		times := make([]time.Duration, 0, n)
		shed := 0
		for i := 0; i < n; i++ {
			select {
			case m := <-results:
				if m.err != nil {
					t.Error(m.err)
				}
				times = append(times, m.elapsed)
				if m.status == 503 {
					shed++
				}
			case <-time.After(10 * time.Second):
				t.Fatal("concurrent read stalled")
			}
		}
		searchAfterLoad := requireFaultHTTP(t, mux, "GET", updatesPath+"/search?q=privacy+withdrawal", viewer, "", 200)
		if strings.Contains(searchAfterLoad, target) || strings.Contains(searchAfterLoad, "faultlab privacy withdrawal") {
			t.Fatal("withdrawn content surfaced after the discovery lane recovered")
		}
		sort.Slice(times, func(i, j int) bool { return times[i] < times[j] })
		t.Logf("requests=%d overload_503=%d local_p95=%s", n, shed, times[(95*n+99)/100-1].Round(time.Millisecond))
	})
}
