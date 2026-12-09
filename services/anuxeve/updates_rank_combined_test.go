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

func TestUpdatesCombinedRejectsEarlyRepeatsAndColdHydration(t *testing.T) {
	var rows []updatesCandidate
	for i := 0; i < 10; i++ {
		id := fmt.Sprintf("post%d", i)
		r := updatesCandidate{id: id, canonical: id, author: id, actor: id, score: float64(100-i) / 10, seq: int64(10 - i)}
		rows = append(rows, r)
	}
	ctx := context.Background()
	first, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
	if err != nil {
		t.Fatal(err)
	}
	// Legacy cue adds a strong boost. It must not move a seen item
	// from post seven into the first five just to honor that cue.
	input := updatesCombinedInput{Cues: updatesCueInput{Terms: []string{"novel"}, Documents: map[string]string{"post7": "novel"}},
		Exposure: map[string]int{"post7": 1}}
	out, err := updatesCombinedSlate(ctx, first, rows, input)
	if err != nil || updatesExposureCount(out.ids[:5], input.Exposure) != 0 {
		t.Fatal("contextual boost overrode early repeat protection")
	}
	input.Cold = true
	input.Exposure = nil
	out, err = updatesCombinedSlate(ctx, first, rows, input)
	if err != nil || !slices.Equal(out.ids, first) {
		t.Fatal("cold path unexpectedly applied topic hydration")
	}
}

func TestUpdatesCombinedRankingPostgres(t *testing.T) {
	db, dsn := openUpdatesFaultDB(t)
	pool, err := newUpdatesCombinedPool(dsn)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { _ = pool.Close() })
	s := &server{db: db, updatesCombinedDB: pool, secret: []byte("combined-disposable-lab-only-key"), updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 2), updatesReuseSlots: make(chan struct{}, 2)}
	mux := http.NewServeMux()
	s.registerUpdates(mux)
	owner := "combined_reader"
	key := faultAccount(t, db, owner)
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", key,
		`{"languages":["es-MX","en"],"learnFromActivity":true,"recordFeedImpressions":true}`, 200)
	faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES('combined-coffee','combined-coffee')")
	faultExec(t, db, "INSERT INTO update_topic_aliases(topic,term) VALUES('combined-coffee','café')")
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/interests", key, `{"topics":["combined-coffee"]}`, 204)
	var target string
	for i := 0; i < 14; i++ {
		author := faultAccount(t, db, fmt.Sprintf("combined_author%d", i))
		content := fmt.Sprintf("Una nota ficticia del barrio, número %d.", i)
		if i == 0 {
			content = "Probé un cafe\u0301 nuevo cerca del parque."
		}
		id := faultPublish(t, mux, author, content)
		faultExec(t, db, "UPDATE update_posts SET language='es' WHERE id=$1", id)
		if i == 0 {
			target = id
		}
	}
	feed := updatesPath + "/feed?mode=for-you"
	prior := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", feed, key, "", 200))
	if len(prior.ImpressionClaims) < 3 {
		t.Fatal("no signed ranking receipts")
	}
	m, err := json.Marshal(map[string]any{"snapshot": prior.Snapshot, "claims": prior.ImpressionClaims[:3]})
	if err != nil {
		t.Fatal(err)
	}
	requireFaultHTTP(t, mux, "POST", updatesPath+"/feed/impressions", key, string(m), 204)
	current := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", feed, key, "", 200))
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		t.Fatal(err)
	}
	defer tx.Rollback()
	rows, version, err := loadUpdatesCandidatesAvailable(ctx, tx, owner, "{}", "", false, false)
	if err != nil || current.RankVersion != version || len(rows) != 14 {
		t.Fatalf("baseline lost real fixture inventory: %v", err)
	}
	var epoch int64
	if err := tx.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	if err := tx.Commit(); err != nil {
		t.Fatal(err)
	}
	first := make([]string, 0, updatesRankShadowDepth)
	for _, p := range current.Items[:updatesRankShadowDepth] {
		first = append(first, p.ID)
	}
	if baseline, e := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth); e != nil || !slices.Equal(first, baseline) {
		t.Fatal("served order was not reproduced from the same pool")
	}
	digest := hashToken(key)
	candidatePool := updatesExposurePool(first, rows)
	read := func(epoch int64) updatesCombinedInput {
		t.Helper()
		in, err := s.loadUpdatesCombined(ctx, owner, digest, epoch, current.Snapshot, time.Now(), first, candidatePool)
		if err != nil {
			t.Fatal(err)
		}
		return in
	}
	in := read(epoch)
	if in.Eligible[target] != "es" || in.Cold || !slices.Equal(in.Cues.UnicodeTerms, []string{"café"}) || len(in.Exposure) != 3 {
		t.Fatal("combined read failed to gather opted-in input from both sources")
	}
	out, err := updatesCombinedSlate(ctx, first, rows, in)
	repeatOnly, e := updatesSelectExposureSlate(ctx, first, rows, in.Exposure)
	if err != nil || e != nil || slices.Contains(first, target) || slices.Contains(repeatOnly, target) || !slices.Contains(out.ids, target) ||
		updatesExposureCount(out.ids, in.Exposure) >= updatesExposureCount(first, in.Exposure) {
		t.Fatal("combined fixture did not surface the cue match while reducing repeats")
	}
	t.Logf("combined fixture: eligible cue surfaced; repeats %d→%d in top ten of %d shared candidates",
		updatesExposureCount(first, in.Exposure), updatesExposureCount(out.ids, in.Exposure), len(rows))
	s.configureUpdatesCueShadow("", updatesCombinedV1)
	if s.updatesCueShadow != nil {
		t.Fatal("variant without sampling must remain off")
	}
	s.configureUpdatesCueShadow("100", updatesCombinedV1)
	if s.updatesCueShadow == nil {
		t.Fatal("failed to select explicit combined shadow")
	}
	r := httptest.NewRequest(http.MethodGet, feed, nil)
	r.Header.Set("Authorization", "Bearer "+key)
	s.tryUpdatesCueShadow(r, owner, epoch, strings.Repeat("0", 36), version, rows, first)
	waitCueWindowJob(t, s.updatesCueShadow, 1)
	counts := s.updatesCueShadow.stats
	if counts.BaselineRepeatExposure != 3 || counts.CandidateRepeatExposure != updatesExposureCount(out.ids, in.Exposure) {
		t.Fatalf("aggregate disagreed with composed candidate: %+v", counts)
	}
	faultCount(t, db, 2, "SELECT count(*) FROM update_feed_pages")
	faultCount(t, db, 3, "SELECT count(*) FROM update_feed_impressions")
	faultExec(t, db, "UPDATE update_posts SET audience='connections' WHERE id=$1", target)
	withdrawn := read(epoch)
	verified := withdrawn.verifiedRows(first, rows)
	if _, present := withdrawn.Eligible[target]; withdrawn.Cues.Documents[target] != "" || present ||
		len(verified) != len(rows)-1 {
		t.Fatal("combined scoring pool or hydration ignored withdrawal")
	}
	safe, err := updatesCombinedSlate(ctx, first, verified, withdrawn)
	if err != nil || slices.Contains(safe.ids, target) {
		t.Fatal("post withdrawn after materialization entered the experimental slate")
	}
	// Moderating an already served post invalidates the paired comparison.
	faultExec(t, db, "UPDATE update_posts SET audience='connections' WHERE id=$1", first[0])
	if stale := read(epoch); len(stale.verifiedRows(first, rows)) != 0 || stale.hasCues() || len(stale.Exposure) != 0 {
		t.Fatal("stale baseline was compared or read more inputs")
	}
	faultExec(t, db, "UPDATE update_posts SET audience='public' WHERE id=$1", first[0])
	faultExec(t, db, "DELETE FROM update_interests WHERE viewer_id=$1", owner)
	if cold := read(epoch); !cold.Cold || cold.hasCues() || len(cold.Exposure) != 3 {
		t.Fatal("cold cohort must skip body hydration but may use opt-in repeat count")
	}
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", key,
		`{"languages":["es-MX","en"],"learnFromActivity":true,"recordFeedImpressions":false}`, 200)
	if err := db.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	if toggled := read(epoch); toggled.Cold || toggled.hasCues() || len(toggled.Exposure) != 0 {
		t.Fatal("opted-out combined comparison obtained inputs")
	}
}

func TestUpdatesCombinedPinnedReplay(t *testing.T) {
	input := cueReplayCase{ID: "fixture", Unit: "unit", Cohort: "topic-led", Intent: "Find an example about a cafe.",
		Source: "fictional-review", Variant: updatesCombinedV1, UnicodeCues: []string{"café"}}
	for i := 0; i < 14; i++ {
		row := cueReplayPost{ID: fmt.Sprintf("p%d", i), Author: fmt.Sprintf("author%d", i), Sequence: int64(14 - i),
			Text: fmt.Sprintf("A different fictional post %d.", i), Attribution: "Original fixture", LanguageMatch: true}
		score := 6 - float64(i)/20
		row.RuleScore = &score
		if i < 3 {
			row.ExposureUnits = 4
		}
		if i == 13 {
			row.Text = "Probé un cafe\u0301 nuevo."
		}
		input.Pool = append(input.Pool, row)
	}
	_, captured, err := cueReplayRank(context.Background(), input)
	if err != nil {
		t.Fatal(err)
	}
	pair := captured["pair"].(map[string]any)
	baseline := pair["baseline"].(updatesCapturedArm)
	candidate := pair["candidate"].(updatesCapturedArm)
	if candidate.Version != updatesCombinedV1 || !slices.Equal(baseline.Candidates, candidate.Candidates) ||
		slices.Contains(baseline.Ranking, "p13") || !slices.Contains(candidate.Ranking, "p13") {
		t.Fatal("combined packet did not replay the same-pool improvement")
	}
	input.Source = "licensed-public"
	if _, _, err := cueReplayRank(context.Background(), input); err == nil {
		t.Fatal("licensed review using legacy booleans bypassed the multilingual guard")
	}
	for i := range input.Pool {
		input.Pool[i].PreferredLanguage = "es"
	}
	if _, _, err := cueReplayRank(context.Background(), input); err != nil {
		t.Fatalf("valid explicit preferred-language metadata could not be replayed: %v", err)
	}
	input.Pool[0].ExposureUnits = 10
	if _, _, err := cueReplayRank(context.Background(), input); err == nil {
		t.Fatal("out-of-range exposure entered the packet")
	}
}

func TestUpdatesCombinedPreservesEachPreferredLanguage(t *testing.T) {
	spanish := "es"
	preferred := map[string]string{"es-post": spanish, "ar-post": "ar", "en-post": "en", "en-alt": "en"}
	if updatesCombinedKeepsLanguages([]string{"es-post", "ar-post", "en-post"}, []string{"es-post", "en-alt", "en-post"}, preferred) {
		t.Fatal("aggregate preferred count hid loss of Arabic")
	}
	if !updatesCombinedKeepsLanguages([]string{"es-post", "ar-post", "en-post"}, []string{"ar-post", "es-post", "en-alt"}, preferred) {
		t.Fatal("different content in the same languages must be eligible")
	}
	var rows []updatesCandidate
	first := []string{"es-post", "ar-post", "en-post", "en-alt", "other-en", "es-other"}
	preferred["other-en"], preferred["es-other"] = "en", spanish
	for _, id := range first {
		rows = append(rows, updatesCandidate{id: id, author: id, features: []float64{0, 0, 0, 0, 1}})
	}
	next := []string{"es-post", "es-other", "en-post", "en-alt", "other-en", "ar-post"}
	if updatesCombinedKeepsQuality(first, next, rows, nil, preferred) {
		t.Fatal("same top-ten mix cannot hide moving Arabic below the first viewport")
	}
}

func TestUpdatesCombinedColdStartFindsSafeAlternative(t *testing.T) {
	first := []string{"a1", "b1", "b2", "es-a", "a3", "c1", "d1"}
	topics := []string{"art", "books", "books", "art", "art", "cooking", "design"}
	rows := make([]updatesCandidate, len(first))
	preferred := make(map[string]string)
	for i, id := range first {
		rows[i] = updatesCandidate{id: id, author: id, score: 10 - float64(i)/10,
			topics: []string{topics[i]}, features: []float64{0, 0, 0, 0, 1}}
		preferred[id] = "en"
	}
	preferred["es-a"] = "es"
	old, before, after := updatesColdStartSlate(first, rows)
	if before != 2 || after != 4 || updatesCombinedKeepsQuality(first, old, rows, nil, preferred) {
		t.Fatal("fixture must reproduce a topic gain that loses Spanish in the old greedy path")
	}
	got, err := updatesCombinedSlate(context.Background(), first, rows, updatesCombinedInput{Cold: true, Eligible: preferred})
	if err != nil || got.topicsBefore != 2 || got.topicsAfter != 3 ||
		!slices.Equal(got.ids[:4], first[:4]) || !updatesCombinedKeepsQuality(first, got.ids, rows, nil, preferred) {
		t.Fatalf("expected a safe alternative that preserves Spanish and gains one topic, got %+v (%v)", got, err)
	}
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	if _, err := updatesCombinedSlate(ctx, first, rows, updatesCombinedInput{Cold: true, Eligible: preferred}); err != context.Canceled {
		t.Fatal("bounded alternative selection ignored the deadline")
	}
}

func TestUpdatesCombinedCueFallbackPreservesPreferredLanguage(t *testing.T) {
	ctx := context.Background()
	var rows []updatesCandidate
	langs := make(map[string]string)
	for i := 0; i < 12; i++ {
		id := fmt.Sprintf("card%d", i)
		rows = append(rows, updatesCandidate{id: id, actor: id, author: id, canonical: id,
			score: 10 - float64(i)/10, seq: int64(12 - i), features: []float64{0, 0, 0, 0, 1}})
		langs[id] = "en"
	}
	langs["card0"] = "es"
	first, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
	if err != nil {
		t.Fatal(err)
	}
	input := updatesCombinedInput{Eligible: langs, Exposure: map[string]int{"card0": 9},
		Cues: updatesCueInput{UnicodeTerms: []string{"café"}, Documents: map[string]string{"card10": "A café near the library."}}}
	blended, err := selectUpdatesSlate(ctx, updatesRankWithExposure(updatesRankWithUnicodeCues(rows, input.Cues), input.Exposure), updatesRankShadowDepth)
	if err != nil || updatesCombinedKeepsQuality(first, blended, rows, input.Exposure, langs) {
		t.Fatal("fixture must reproduce preferred-language loss in the blended arm")
	}
	out, err := updatesCombinedSlate(ctx, first, rows, input)
	if err != nil || out.decision.path != combinedCueFallback ||
		out.decision.rejected&(1<<combinedGuardLanguage) == 0 || !slices.Contains(out.ids[:5], "card10") || !slices.Contains(out.ids[:5], "card0") ||
		!updatesCombinedKeepsQuality(first, out.ids, rows, input.Exposure, langs) {
		t.Fatalf("no safe cue fallback found: %v (%v)", out.ids, err)
	}

	// A high cue score cannot let a previously seen outside item replace a
	// fresh one, even if preferred-language coverage would be preserved.
	input.Exposure["card10"] = 1
	out, err = updatesCombinedSlate(ctx, first, rows, input)
	if err != nil || slices.Contains(out.ids, "card10") {
		t.Fatal("cue-only fallback increased visible repeats")
	}
}

func TestUpdatesCombinedPreservesCreatorMixInFirstViewport(t *testing.T) {
	first := []string{"a1", "b1", "c1", "d1", "e1", "a2", "a3", "f1", "g1", "h1"}
	// Same ten cards and creator count; the alternative clusters one
	// person's content near the top instead of spreading it out.
	cluster := []string{"a1", "a2", "a3", "b1", "c1", "d1", "e1", "f1", "g1", "h1"}
	var rows []updatesCandidate
	for _, id := range first {
		rows = append(rows, updatesCandidate{id: id, author: id[:1], actor: id[:1]})
	}
	if updatesCombinedKeepsQuality(first, cluster, rows, nil, nil) {
		t.Fatal("unchanged top-ten creator count concealed first-five concentration")
	}

	// Reposts of different people can look diverse by original author but
	// still all come from the same posting account.
	for i := range rows {
		rows[i].author = rows[i].id
	}
	if updatesCombinedKeepsQuality(first, cluster, rows, nil, nil) {
		t.Fatal("original authors concealed first-five posting-account concentration")
	}
	safe := []string{"a1", "c1", "b1", "d1", "e1", "a3", "a2", "f1", "g1", "h1"}
	if !updatesCombinedKeepsQuality(first, safe, rows, nil, nil) {
		t.Fatal("a different order with the same creator mix must remain viable")
	}
}

func TestUpdatesCombinedKeepsFollowedPresenceWithoutRequiringQuota(t *testing.T) {
	var rows []updatesCandidate
	first := []string{"f1", "a1", "b1", "c1", "d1", "e1", "g1", "h1", "i1", "j1"}
	for _, id := range first {
		rows = append(rows, updatesCandidate{id: id, author: id, actor: id})
	}
	rows[0].originMask = updatesFollowingOriginMask
	rows = append(rows, updatesCandidate{id: "k1", author: "k1", actor: "k1"})
	buried := []string{"e1", "a1", "b1", "c1", "d1", "f1", "g1", "h1", "i1", "j1"}
	if updatesCombinedKeepsQuality(first, buried, rows, nil, nil) {
		t.Fatal("dropping the last followed post below the first viewport passed")
	}
	lost := append(slices.Clone(first[1:]), "k1")
	if updatesCombinedKeepsQuality(first, lost, rows, nil, nil) {
		t.Fatal("dropping the last followed post from the whole slate passed")
	}
	kept := []string{"e1", "a1", "b1", "c1", "f1", "k1", "g1", "h1", "i1", "j1"}
	if !updatesCombinedKeepsQuality(first, kept, rows, nil, nil) {
		t.Fatal("new discoveries should still fit alongside one followed post")
	}
}

func TestUpdatesCombinedLocalCueAfterBroadAlternativesRegress(t *testing.T) {
	ctx := context.Background()
	rows := make([]updatesCandidate, 12)
	langs := make(map[string]string)
	for i := range rows {
		id := fmt.Sprintf("card%d", i)
		rows[i] = updatesCandidate{id: id, author: id, actor: id, canonical: id, score: 10 - float64(i)/10,
			seq: int64(12 - i), features: []float64{0, 0, 0, 0, 1}}
		langs[id] = "en"
	}
	langs["card0"] = "es"
	first, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
	if err != nil {
		t.Fatal(err)
	}
	input := updatesCombinedInput{Eligible: langs, Exposure: map[string]int{"card0": 9, "card10": 1},
		Cues: updatesCueInput{UnicodeTerms: []string{"café"}, Documents: map[string]string{
			"card5": "A useful café note", "card10": "A café post already seen",
		}},
	}
	page, err := updatesCombinedSlate(ctx, first, rows, input)
	if err != nil || page.decision.path != combinedLocalCue || !slices.Equal(page.ids[:4], first[:4]) ||
		page.ids[4] != "card5" || page.ids[5] != "card4" || slices.Contains(page.ids, "card10") {
		t.Fatalf("local move lost or reintroduced seen post: %+v (%v)", page, err)
	}
	input.Exposure["card5"] = 1
	page, err = updatesCombinedSlate(ctx, first, rows, input)
	if err != nil || !slices.Equal(page.ids, first) {
		t.Fatal("localized path must not add a repeat to the first five")
	}
}

func TestUpdatesCombinedTailCueKeepsFirstSevenAndSkipsRepeats(t *testing.T) {
	ctx := context.Background()
	rows := make([]updatesCandidate, 12)
	langs := make(map[string]string)
	for i := range rows {
		id := fmt.Sprintf("tail%d", i)
		rows[i] = updatesCandidate{id: id, author: id, actor: id, canonical: id, score: 10 - float64(i)/10,
			seq: int64(12 - i), features: []float64{0, 0, 0, 0, 1}}
		langs[id] = "en"
	}
	langs["tail0"] = "es"
	first, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
	if err != nil {
		t.Fatal(err)
	}
	input := updatesCombinedInput{Eligible: langs, Exposure: map[string]int{"tail0": 9, "tail10": 1},
		Cues: updatesCueInput{UnicodeTerms: []string{"café", "musée"}, Documents: map[string]string{
			"tail10": "A café beside the musée, seen already.", "tail11": "A café with a fresh recommendation.",
		}},
	}
	page, err := updatesCombinedSlate(ctx, first, rows, input)
	if err != nil || page.decision.path != combinedTailCue || !slices.Equal(page.ids[:7], first[:7]) ||
		page.ids[9] != "tail11" || slices.Contains(page.ids, "tail10") {
		t.Fatalf("bounded discovery did not preserve the first seven and avoid repeated cards: %v (%v)", page.ids, err)
	}
	rows[11].canonical = rows[1].canonical
	lifted := updatesRankWithUnicodeCues(rows, input.Cues)
	got, err := updatesCombinedTailCue(ctx, first, rows, lifted, func(order []string) bool {
		return updatesCombinedKeepsQuality(first, order, rows, input.Exposure, input.Eligible)
	})
	if err != nil || !slices.Equal(first, got) {
		t.Fatal("bounded discovery bypassed canonical deduplication")
	}
}
