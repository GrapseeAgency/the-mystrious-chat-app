package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"slices"
	"strings"
	"testing"
	"time"
)

func TestUpdatesRepeatExposureBounds(t *testing.T) {
	var rows []updatesCandidate
	for i := 0; i < 110; i++ {
		rows = append(rows, updatesCandidate{id: fmt.Sprintf("post%d", i), score: 10})
	}
	watched := []string{"post105", "post109", "post105", "post0"}
	ids := updatesExposurePool(watched, rows)
	if len(ids) != updatesExposureReadCap || !slices.Equal(ids[:3], []string{"post105", "post109", "post0"}) {
		t.Fatalf("first page not prioritized inside read limit: %d", len(ids))
	}
	adjusted := updatesRankWithExposure(rows, map[string]int{"post0": 99, "post1": -1, "post2": 4})
	if adjusted[0].score != 7.75 || adjusted[1].score != 10 || adjusted[2].score != 9 || rows[0].score != 10 ||
		len(adjusted) != len(rows) || adjusted[109].id != rows[109].id {
		t.Fatal("penalty outside bounds, missing candidates, or shared scores mutated")
	}
}

func TestUpdatesExposureRejectsWeakerLanguageCoverage(t *testing.T) {
	rows := make([]updatesCandidate, 0, 11)
	for i := 0; i < 11; i++ {
		id := fmt.Sprintf("post%d", i)
		c := updatesCandidate{id: id, canonical: id, author: id, actor: id, score: float64(110-i) / 10, seq: int64(i + 1)}
		if i < 10 {
			c.features = []float64{0, 0, 0, 0, 1}
		}
		rows = append(rows, c)
	}
	ctx := context.Background()
	first, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
	if err != nil {
		t.Fatal(err)
	}
	units := map[string]int{"post0": 9}
	unsafe, err := selectUpdatesSlate(ctx, updatesRankWithExposure(rows, units), updatesRankShadowDepth)
	if err != nil || slices.Equal(unsafe, first) {
		t.Fatal("fixture does not exercise weaker language fallback")
	}
	guarded, err := updatesSelectExposureSlate(ctx, first, rows, units)
	if err != nil || !slices.Equal(guarded, first) {
		t.Fatal("freshness tradeoff reduced language coverage")
	}
}

func TestUpdatesRepeatExposurePostgres(t *testing.T) {
	db, _ := openUpdatesFaultDB(t)
	s := &server{db: db, secret: []byte("repeat-exposure-disposable-secret"), updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 2), updatesReuseSlots: make(chan struct{}, 2)}
	mux := http.NewServeMux()
	s.registerUpdates(mux)
	owner := "exposure_reader"
	token := faultAccount(t, db, owner)
	other := faultAccount(t, db, "exposure_other")
	prefs := `{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":true}`
	for _, key := range []string{token, other} {
		requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", key, prefs, 200)
	}
	for i := 0; i < 12; i++ {
		author := faultAccount(t, db, fmt.Sprintf("exposure_author%d", i))
		faultPublish(t, mux, author, fmt.Sprintf("Original fictional public post %d", i))
	}
	feed := updatesPath + "/feed?mode=for-you"
	page := func(session string) permitJourneyPage {
		return decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", feed, session, "", 200))
	}
	receive := func(session string, p permitJourneyPage, claims []updateImpressionClaim) {
		t.Helper()
		raw, err := json.Marshal(map[string]any{"snapshot": p.Snapshot, "claims": claims})
		if err != nil {
			t.Fatal(err)
		}
		requireFaultHTTP(t, mux, "POST", updatesPath+"/feed/impressions", session, string(raw), 204)
	}
	earlier := page(token)
	if len(earlier.ImpressionClaims) < 4 {
		t.Fatal("missing signed impression claims")
	}
	receive(token, earlier, earlier.ImpressionClaims[:3])
	receive(token, earlier, earlier.ImpressionClaims[:3]) // retries must not add exposure
	faultCount(t, db, 3, "SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1", owner)
	otherPage := page(other)
	receive(other, otherPage, otherPage.ImpressionClaims[3:4])
	refreshed := page(token)
	if refreshed.RankVersion != updatesRichVersion(false) || refreshed.Snapshot == earlier.Snapshot {
		t.Fatal("expected a new baseline snapshot")
	}

	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		t.Fatal(err)
	}
	defer tx.Rollback()
	rows, v, err := loadUpdatesCandidatesAvailable(ctx, tx, owner, "{}", "", false, false)
	if err != nil || v != refreshed.RankVersion {
		t.Fatalf("comparison baseline unavailable: %v", err)
	}
	var epoch int64
	if err := tx.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	if err := tx.Commit(); err != nil {
		t.Fatal(err)
	}
	first := make([]string, 0, updatesRankShadowDepth)
	for _, item := range refreshed.Items[:min(len(refreshed.Items), updatesRankShadowDepth)] {
		first = append(first, item.ID)
	}
	want, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
	if err != nil || !slices.Equal(first, want) {
		t.Fatal("loaded candidates did not reproduce fresh page")
	}
	pool := updatesExposurePool(first, rows)
	digest := hashToken(token)
	read := func(h string, rev int64, snapshot string, asOf time.Time, ids []string) map[string]int {
		t.Helper()
		u, e := s.loadUpdatesExposure(ctx, owner, h, rev, snapshot, asOf, ids)
		if e != nil {
			t.Fatal(e)
		}
		return u
	}
	input := read(digest, epoch, refreshed.Snapshot, time.Now(), pool)
	if len(input) != 3 || input[otherPage.ImpressionClaims[3].PostID] != 0 {
		t.Fatal("unrelated viewer or duplicate observations affected ranking")
	}
	for _, c := range earlier.ImpressionClaims[:3] {
		if input[c.PostID] != 4 {
			t.Fatal("expected one point per recent observation")
		}
	}
	result, err := updatesSelectExposureSlate(ctx, first, rows, input)
	if err != nil {
		t.Fatal(err)
	}
	before, after := updatesExposureCount(first, input), updatesExposureCount(result, input)
	if before != 3 || after >= before || len(result) != len(first) {
		t.Fatalf("repeats not reduced in constructed page: %d to %d", before, after)
	}
	t.Logf("real signed impressions: %d to %d recently seen posts in first ten; %d unchanged eligible candidates", before, after, len(rows))
	if len(read(hashToken(other), epoch, refreshed.Snapshot, time.Now(), pool)) != 0 ||
		len(read(digest, epoch-1, refreshed.Snapshot, time.Now(), pool)) != 0 {
		t.Fatal("wrong owner or stale preference read exposures")
	}
	s.configureUpdatesCueShadow("100", updatesRepeatExposureV1)
	if s.updatesCueShadow == nil || s.cueShadowVariant() != updatesRepeatExposureV1 {
		t.Fatal("repeat-exposure opt-in comparison unavailable")
	}
	r := httptest.NewRequest(http.MethodGet, feed, nil)
	r.Header.Set("Authorization", "Bearer "+token)
	// Force the sample bucket in this test. It does not use an actual snapshot id,
	// and no receipt from the refreshed snapshot has been recorded yet.
	s.tryUpdatesCueShadow(r, owner, epoch, strings.Repeat("0", 36), refreshed.RankVersion, rows, first)
	waitCueWindowJob(t, s.updatesCueShadow, 1)
	if a := s.updatesCueShadow.stats; a.BaselineRepeatExposure != before || a.CandidateRepeatExposure != after {
		t.Fatalf("shadow counters disagreed: %+v", a)
	}
	faultCount(t, db, 3, "SELECT count(*) FROM update_feed_pages")
	faultCount(t, db, 4, "SELECT count(*) FROM update_feed_impressions")
	receive(token, refreshed, refreshed.ImpressionClaims[3:4])
	if len(read(digest, epoch, refreshed.Snapshot, time.Now(), pool)) != 3 {
		t.Fatal("current-page receipt influenced its own comparison")
	}
	faultExec(t, db, "UPDATE update_feed_impressions SET shown_at = now()-interval '26 hours' WHERE viewer_id=$1 AND post_id=$2", owner, earlier.ImpressionClaims[1].PostID)
	faultExec(t, db, "UPDATE update_feed_impressions SET shown_at = now()-interval '49 hours' WHERE viewer_id=$1 AND post_id=$2", owner, earlier.ImpressionClaims[2].PostID)
	aged := read(digest, epoch, refreshed.Snapshot, time.Now(), pool)
	if aged[earlier.ImpressionClaims[1].PostID] != 1 || aged[earlier.ImpressionClaims[2].PostID] != 0 {
		t.Fatal("exposure age windows did not hold")
	}
	faultExec(t, db, "INSERT INTO update_signals(viewer_id,post_id,kind) VALUES($1,$2,'save')", owner, earlier.ImpressionClaims[0].PostID)
	if read(digest, epoch, refreshed.Snapshot, time.Now(), pool)[earlier.ImpressionClaims[0].PostID] != 0 {
		t.Fatal("saved post should not be penalized")
	}
	faultExec(t, db, "UPDATE update_posts SET audience='connections' WHERE id=$1", earlier.ImpressionClaims[1].PostID)
	if len(read(digest, epoch, refreshed.Snapshot, time.Now(), pool)) != 0 {
		t.Fatal("ineligible post remained in exposure read")
	}
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", token,
		`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":false}`, 200)
	if err := db.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1", owner)
	if len(read(digest, epoch, refreshed.Snapshot, time.Now(), pool)) != 0 {
		t.Fatal("opt-out still allowed impression reuse")
	}
}
