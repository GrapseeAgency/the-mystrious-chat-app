package main

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"slices"
	"strings"
	"sync"
	"testing"
	"time"
)

type updatesPressureReader struct {
	token    string
	baseline permitJourneyPage
	order    []string
}

type updatesPressureResult struct {
	code     int
	duration time.Duration
	page     permitJourneyPage
	err      error
}

// Exercise a genuinely blocked comparison while authenticated For You
// requests still use the only foreground connection, then prove recovery.
func TestUpdatesCombinedShadowPoolIsolation(t *testing.T) {
	db, dsn := openUpdatesFaultDB(t)
	shadowDB, err := newUpdatesCombinedPool(dsn)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { _ = shadowDB.Close() })
	lockDB, err := newUpdatesCombinedPool(dsn)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { _ = lockDB.Close() })
	s := &server{db: db, updatesCombinedDB: shadowDB, secret: []byte("synthetic-pressure-disposable-only"), updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 16), updatesReuseSlots: make(chan struct{}, 64)}
	mux := http.NewServeMux()
	s.registerUpdates(mux)
	for i := 0; i < 16; i++ {
		author := faultAccount(t, db, fmt.Sprintf("pressure_author%d", i))
		faultPublish(t, mux, author, fmt.Sprintf("Original fictional pressure post %d.", i))
	}
	const readerCount = 12
	feed := updatesPath + "/feed?mode=for-you"
	readers := make([]updatesPressureReader, 0, readerCount)
	for i := 0; i < readerCount; i++ {
		token := faultAccount(t, db, fmt.Sprintf("pressure_reader%d", i))
		requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", token,
			`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":true}`, 200)
		page := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", feed, token, "", 200))
		ids := make([]string, 0, len(page.Items))
		for _, post := range page.Items {
			ids = append(ids, post.ID)
		}
		readers = append(readers, updatesPressureReader{token: token, baseline: page, order: ids})
	}
	ctx, stop := context.WithTimeout(context.Background(), 12*time.Second)
	defer stop()
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		t.Fatal(err)
	}
	defer tx.Rollback()
	rows, version, err := loadUpdatesCandidatesAvailable(ctx, tx, "pressure_reader0", "{}", "", false, false)
	if err != nil || version != updatesRichVersion(false) {
		t.Fatalf("read candidates: %v", err)
	}
	var epoch int64
	if err := tx.QueryRowContext(ctx, updatesPreferenceRevision, "pressure_reader0").Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	if err := tx.Commit(); err != nil {
		t.Fatal(err)
	}

	// Inject one deterministic selected comparison separately; the HTTP
	// path shares the exact foreground pool but does not submit another
	// randomly selected job while counting the forced saturation burst.
	foreground := &server{db: db, secret: s.secret, updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 16), updatesReuseSlots: make(chan struct{}, 64)}
	foregroundMux := http.NewServeMux()
	foreground.registerUpdates(foregroundMux)
	web := httptest.NewServer(foregroundMux)
	defer web.Close()
	client := web.Client()
	client.Timeout = 3 * time.Second
	db.SetMaxOpenConns(1)
	db.SetMaxIdleConns(1)
	s.configureUpdatesCueShadow("100", updatesCombinedV1)
	if s.updatesCueShadow == nil || shadowDB.Stats().MaxOpenConnections != 1 {
		t.Fatal("missing separate bounded comparison pool")
	}

	lock, err := lockDB.BeginTx(ctx, nil)
	if err != nil {
		t.Fatal(err)
	}
	defer lock.Rollback()
	if _, err = lock.ExecContext(ctx, "LOCK TABLE update_feed_impressions IN ACCESS EXCLUSIVE MODE"); err != nil {
		t.Fatal(err)
	}
	fixture := readers[0]
	request := httptest.NewRequest(http.MethodGet, feed, nil)
	request.Header.Set("Authorization", "Bearer "+fixture.token)
	queue := func() {
		s.tryUpdatesCueShadow(request, "pressure_reader0", epoch, strings.Repeat("0", 36), version, rows, fixture.order)
	}
	queue()
	// Wait for the real PostgreSQL wait, not just an occupied Go slot.
	var observed bool
	for until := time.Now().Add(80 * time.Millisecond); time.Now().Before(until); time.Sleep(time.Millisecond) {
		if err := lock.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM pg_locks WHERE NOT granted
         AND relation='update_feed_impressions'::regclass
         AND database=(SELECT oid FROM pg_database WHERE datname=current_database()))`).Scan(&observed); err != nil {
			t.Fatal(err)
		}
		if observed {
			break
		}
	}
	if !observed || shadowDB.Stats().InUse != 1 || db.Stats().InUse != 0 {
		t.Fatal("did not observe one blocked comparison isolated from the foreground pool")
	}
	const saturated = 32
	for i := 0; i < saturated; i++ {
		queue()
	}

	// Keep the lock held through the foreground burst. Each reader gets a
	// fresh page and three reads of the exact previously issued snapshot.
	const perReader = 4
	var wg sync.WaitGroup
	results := make(chan updatesPressureResult, readerCount*perReader)
	for i, reader := range readers {
		for j := 0; j < perReader; j++ {
			wg.Add(1)
			go func(i, j int, reader updatesPressureReader) {
				defer wg.Done()
				url := web.URL + feed
				if j != 0 {
					url += "&snapshot=" + reader.baseline.Snapshot + "&after=0"
				}
				started := time.Now()
				req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
				if err != nil {
					results <- updatesPressureResult{err: err}
					return
				}
				req.Header.Set("Authorization", "Bearer "+reader.token)
				response, err := client.Do(req)
				if err != nil {
					results <- updatesPressureResult{err: err}
					return
				}
				defer response.Body.Close()
				raw, err := io.ReadAll(io.LimitReader(response.Body, 1<<20))
				o := updatesPressureResult{code: response.StatusCode, duration: time.Since(started), err: err}
				if err == nil && o.code == 200 {
					o.err = json.Unmarshal(raw, &o.page)
					var actual []string
					for _, p := range o.page.Items {
						actual = append(actual, p.ID)
					}
					if o.err == nil && (o.page.RankVersion != version || !slices.Equal(actual, reader.order) ||
						(j == 0 && o.page.Snapshot == reader.baseline.Snapshot) || (j != 0 && o.page.Snapshot != reader.baseline.Snapshot)) {
						o.err = fmt.Errorf("foreground snapshot/order differed for synthetic reader %d request %d", i, j)
					}
				}
				results <- o
			}(i, j, reader)
		}
	}
	wg.Wait()
	close(results)
	var latency []time.Duration
	for o := range results {
		if o.err != nil || o.code != 200 {
			t.Fatalf("foreground request failed while shadow waited: status %d, error %v", o.code, o.err)
		}
		latency = append(latency, o.duration)
	}
	slices.Sort(latency)
	n := len(latency)
	if n != readerCount*perReader {
		t.Fatal("missing foreground observations")
	}
	t.Logf("blocked-shadow isolation: %d/%d authenticated requests kept baseline order; loopback p95 %s (diagnostic only)", n, n, latency[(95*n+99)/100-1].Round(time.Millisecond))

	for until := time.Now().Add(time.Second); len(s.updatesCueShadow.slot) != 0 && time.Now().Before(until); time.Sleep(time.Millisecond) {
	}
	s.updatesCueShadow.mu.Lock()
	out := s.updatesCueShadow.stats
	s.updatesCueShadow.mu.Unlock()
	if out.Completed != 0 || out.Unfinished != 1 || out.Saturated != saturated || len(s.updatesCueShadow.slot) != 0 {
		t.Fatalf("shadow did not drop, time out and release without queuing: %+v", out)
	}
	if s.updatesCueShadow.take() != nil {
		t.Fatal("comparison quality telemetry must suppress a window with zero completions")
	}
	operations := s.updatesCueShadow.takeCombinedOperations()
	if operations == nil || operations.TimedOut != 1 || operations.Saturated != saturated ||
		operations.Failed != 0 || operations.NoInput != 0 || operations.Completed != 0 {
		t.Fatalf("failure-only window was lost or misclassified: %+v", operations)
	}
	if s.updatesCueShadow.takeCombinedOperations() != nil {
		t.Fatal("operations window was reported twice")
	}
	if err := lock.Rollback(); err != nil {
		t.Fatal(err)
	}
	queue()
	// The timeout is expected by this fault scenario, so observe successful
	// recovery without using the helper that treats all timeouts as failures.
	recovered := false
	for until := time.Now().Add(time.Second); time.Now().Before(until); time.Sleep(time.Millisecond) {
		s.updatesCueShadow.mu.Lock()
		recovered = s.updatesCueShadow.stats.Completed == 1
		s.updatesCueShadow.mu.Unlock()
		if recovered && len(s.updatesCueShadow.slot) == 0 {
			break
		}
	}
	if !recovered || len(s.updatesCueShadow.slot) != 0 {
		t.Fatal("comparison did not recover after lock release")
	}
	faultCount(t, db, 2*readerCount, "SELECT count(*) FROM update_feed_pages")
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_impressions")
	t.Logf("shadow pressure: %d dropped attempts, one deadline, one recovery, zero extra writes", out.Saturated)
}

func TestUpdatesCombinedOperationsBuckets(t *testing.T) {
	shadow := newUpdatesRankShadow("100")
	for range 19 {
		shadow.recordCombinedCompletion(75*time.Millisecond, updatesCombinedDecision{})
	}
	decision := updatesCombinedDecision{path: combinedCueFallback}
	decision.allow(combinedGuardLanguage)
	decision.allow(combinedGuardLanguage)
	shadow.recordCombinedCompletion(75*time.Millisecond+time.Nanosecond, decision)
	out := shadow.takeCombinedOperations()
	if out == nil || out.Completed != 20 || out.Latency[5] != 19 || out.Latency[6] != 1 {
		t.Fatalf("75ms boundary was rounded in the wrong direction: %+v", out)
	}
	if out.Decisions["baseline"] != 19 || out.Decisions["cueOnly"] != 1 ||
		out.GuardRejections["language"] != 1 {
		t.Fatalf("incorrect decision accounting: %+v", out)
	}
	if shadow.takeCombinedOperations() != nil {
		t.Fatal("completed outcomes were double-counted")
	}
}
