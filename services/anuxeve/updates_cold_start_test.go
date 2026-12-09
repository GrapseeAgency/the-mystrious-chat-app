package main

import (
	"context"
	"database/sql"
	"fmt"
	"net/http"
	"net/http/httptest"
	"slices"
	"testing"
	"time"
)

func TestUpdatesColdStartSlateBounds(t *testing.T) {
	topics := []string{"garden", "books", "garden", "books", "garden", "art", "walking"}
	var rows []updatesCandidate
	var baseline []string
	for i, topic := range topics {
		id := fmt.Sprintf("item%d", i)
		rows = append(rows, updatesCandidate{id: id, author: id, topics: []string{topic}, score: float64(12-i) / 2, features: []float64{0, 0, 0, 0, 1}})
		baseline = append(baseline, id)
	}
	order, before, after := updatesColdStartSlate(baseline, rows)
	if before != 2 || after < 3 || !slices.Equal(order[:2], baseline[:2]) || !slices.Equal(baseline, []string{"item0", "item1", "item2", "item3", "item4", "item5", "item6"}) {
		t.Fatalf("expected a bounded increase without mutating source: %v %d→%d", order, before, after)
	}
	sorted := slices.Clone(order)
	slices.Sort(sorted)
	if !slices.Equal(sorted, baseline) {
		t.Fatal("output must be a permutation of first page")
	}
	for i := 5; i < len(rows); i++ {
		rows[i].features[4] = 0
	}
	order, before, after = updatesColdStartSlate(baseline, rows)
	if before != after || !slices.Equal(order, baseline) {
		t.Fatal("nonpreferred language displaced a match")
	}
	for i := 5; i < len(rows); i++ {
		rows[i].features[4] = 1
		rows[i].score = -10
	}
	order, _, _ = updatesColdStartSlate(baseline, rows)
	if !slices.Equal(order, baseline) {
		t.Fatal("too-far-below scores should not be promoted")
	}
	order, _, _ = updatesColdStartSlate(baseline, rows[:len(rows)-1])
	if !slices.Equal(order, baseline) {
		t.Fatal("incomplete input must leave baseline alone")
	}
}

func TestUpdatesColdStartReplay(t *testing.T) {
	caseInput := cueReplayCase{ID: "case", Unit: "unit", Cohort: "new-reader", Intent: "Find a few different subjects",
		Source: "fictional-review", Variant: updatesColdStartV1}
	for i, topic := range []string{"garden", "garden", "garden", "garden", "books", "books", "art"} {
		id := fmt.Sprintf("post%d", i)
		score := []float64{6, 5.92, 5.84, 5.76, 5.67, 5.55, 4.74}[i]
		caseInput.Pool = append(caseInput.Pool, cueReplayPost{ID: id, Author: id, Sequence: int64(i + 1),
			Topics: []string{topic}, RuleScore: &score, LanguageMatch: true, Text: fmt.Sprintf("Fictional %s post %d.", topic, i),
			Attribution: "Original test material"})
	}
	_, captured, err := cueReplayRank(context.Background(), caseInput)
	if err != nil {
		t.Fatal(err)
	}
	pair := captured["pair"].(map[string]any)
	before, after := pair["baseline"].(updatesCapturedArm), pair["candidate"].(updatesCapturedArm)
	if after.Version != updatesColdStartV1 || !slices.Equal(before.Candidates, after.Candidates) ||
		!slices.Contains(after.Ranking[:5], "post6") || slices.Contains(before.Ranking[:5], "post6") {
		t.Fatal("pinned replay did not demonstrate the exact cold-start change")
	}
	caseInput.Cues = []string{"garden"}
	if _, _, err := cueReplayRank(context.Background(), caseInput); err == nil {
		t.Fatal("cold-start replay should not accept personalized cues")
	}
}

func TestUpdatesColdStartShadowPostgres(t *testing.T) {
	db, _ := openUpdatesFaultDB(t)
	s := &server{db: db, secret: []byte("cold-start-disposable-lab-secret"), updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 2), updatesReuseSlots: make(chan struct{}, 2)}
	mux := http.NewServeMux()
	s.registerUpdates(mux)
	owner := "cold_lab_viewer"
	token := faultAccount(t, db, owner)
	for _, topic := range []string{"cold-garden", "cold-books", "cold-art"} {
		faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES($1,$1)", topic)
	}
	preferences := `{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":true}`
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", token, preferences, 200)
	var originalIDs []string
	for i, spec := range []struct {
		topic, body string
		hours       int
	}{
		{"cold-garden", "The rain finally watered the balcony pots.", 0},
		{"cold-garden", "Move your seed tray out of the direct afternoon sun.", 1},
		{"cold-garden", "I put the mint in a separate pot this morning.", 2},
		{"cold-garden", "Try turning the tray once so the shoots stand more evenly.", 3},
		{"cold-books", "This novella takes place around a train station.", 4},
		{"cold-books", "I finished the essay on the way to work and kept thinking about the last paragraph.", 5},
		{"cold-art", "I sketched the stone steps with a pencil worn down to a stub.", 17},
	} {
		account := fmt.Sprintf("cold_lab_author%d", i)
		key := faultAccount(t, db, account)
		id := faultPublish(t, mux, key, spec.body)
		faultExec(t, db, "UPDATE update_posts SET language='en',created_at=now()-($2::int*interval '1 hour') WHERE id=$1", id, spec.hours)
		faultExec(t, db, "INSERT INTO update_post_topics(post_id,topic) VALUES($1,$2)", id, spec.topic)
		originalIDs = append(originalIDs, id)
	}
	page := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", updatesPath+"/feed?mode=for-you", token, "", 200))
	if page.RankVersion != updatesRichVersion(false) || len(page.Items) != len(originalIDs) {
		t.Fatal("expected real rich first page")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	first := make([]string, 0, len(page.Items))
	for _, p := range page.Items {
		first = append(first, p.ID)
	}
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		t.Fatal(err)
	}
	defer tx.Rollback()
	rows, v, err := loadUpdatesCandidatesAvailable(ctx, tx, owner, "{}", "", false, false)
	if err != nil || v != page.RankVersion {
		t.Fatalf("shared pool unavailable: %v", err)
	}
	var epoch int64
	if err := tx.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	if err := tx.Commit(); err != nil {
		t.Fatal(err)
	}
	want, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
	if err != nil || !slices.Equal(first, want) {
		t.Fatal("actual first page diverged from baseline")
	}
	candidate, before, after := updatesColdStartSlate(first, rows)
	if before != 2 || after != 3 || slices.Equal(first, candidate) {
		t.Fatalf("expected two to three first-viewport topics, got %d to %d", before, after)
	}
	t.Logf("actual cold-start first viewport: %d to %d classified topics; %d same candidates", before, after, len(first))
	assertAccess := func(digest string, revision int64, ids []string, want bool) {
		t.Helper()
		actual, err := s.allowUpdatesColdStart(ctx, owner, digest, revision, ids)
		if err != nil || actual != want {
			t.Fatalf("cold-start gate: got %t want %t, error %v", actual, want, err)
		}
	}
	digest := hashToken(token)
	assertAccess(digest, epoch, first, true)
	assertAccess(digest, epoch-1, first, false)
	assertAccess("unknown-session", epoch, first, false)
	s.configureUpdatesCueShadow("100", updatesColdStartV1)
	if s.updatesCueShadow == nil || s.cueShadowVariant() != updatesColdStartV1 {
		t.Fatal("cold-start setting did not select comparison mode")
	}
	r := httptest.NewRequest(http.MethodGet, updatesPath+"/feed", nil)
	r.Header.Set("Authorization", "Bearer "+token)
	s.tryUpdatesCueShadow(r, owner, epoch, "000000000000000000", page.RankVersion, rows, first)
	waitCueWindowJob(t, s.updatesCueShadow, 1)
	if out := s.updatesCueShadow.stats; out.Identical != 0 || out.TopTenOverlap != len(first) || out.BaselineColdTopics != 2 || out.CandidateColdTopics != 3 {
		t.Fatalf("unexpected cold-start shadow comparison: %+v", out)
	}
	faultCount(t, db, 1, "SELECT count(*) FROM update_feed_pages")
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_impressions")

	faultExec(t, db, "INSERT INTO update_follows(viewer_id,author_id) VALUES($1,'cold_lab_author0')", owner)
	assertAccess(digest, epoch, first, false)
	faultExec(t, db, "DELETE FROM update_follows WHERE viewer_id=$1", owner)
	faultExec(t, db, "INSERT INTO update_interests(viewer_id,topic) VALUES($1,'cold-art')", owner)
	assertAccess(digest, epoch, first, false)
	faultExec(t, db, "DELETE FROM update_interests WHERE viewer_id=$1", owner)
	faultExec(t, db, "INSERT INTO update_signals(viewer_id,post_id,kind) VALUES($1,$2,'save')", owner, first[0])
	assertAccess(digest, epoch, first, false)
	faultExec(t, db, "DELETE FROM update_signals WHERE viewer_id=$1", owner)
	faultExec(t, db, "UPDATE update_posts SET audience='connections' WHERE id=$1", first[0])
	assertAccess(digest, epoch, first, false)
	faultExec(t, db, "UPDATE update_posts SET audience='public' WHERE id=$1", first[0])
	assertAccess(digest, epoch, first, true)
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", token,
		`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":false}`, 200)
	if err := db.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	assertAccess(digest, epoch, first, false)
}
