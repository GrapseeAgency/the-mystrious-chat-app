package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"slices"
	"sort"
	"testing"
	"time"
)

// Original, fictional posts. Reusing a topic across cohorts gives a controlled
// fixture, not independent real-world samples or independent editorial votes.
type feedCaseTheme struct {
	slug, cue, intent string
	posts             [3]string
}

var feedCaseThemes = []feedCaseTheme{
	{"garden", "seedlings", "Find a practical way to start plants in a small space.", [3]string{
		"My bean seedlings kept leaning toward the glass. Turning the tray each morning helped more than moving it outdoors.",
		"I saved six yogurt cups for seedlings. Each cup got two tiny drainage holes and a paper label so the basil and mint did not get mixed up.",
		"The shared courtyard gets sun only before lunch. Has anybody here kept herbs growing there through a week of rain?"}},
	{"lens", "aperture", "Find a beginner photography tip that can be tried on a walk.", [3]string{
		"I photographed the same shopfront at three apertures. At f/8 the sign and its reflection were both readable.",
		"The fog blurred everything except a bicycle light. Changing the aperture did less than taking two steps toward the curb.",
		"On Saturday our photo group is comparing the same street corner at dawn and at noon. Phones are welcome."}},
	{"repair", "stitch", "Find small repairs that extend the life of things already owned.", [3]string{
		"The pocket seam opened just above the corner. I used a backstitch and stopped a little beyond the tear rather than sewing over the whole pocket.",
		"The chair slid because its felt pads had worn through. A piece of cork cut to size kept it quiet and did not mark the floor.",
		"I am bringing a sewing kit to the café on Sunday. If you have a loose button, come sit by the window."}},
	{"oven", "dough", "Find an actionable baking lesson rather than a list of photos.", [3]string{
		"Instead of adding flour when the dough stuck, I let it rest for fifteen minutes. It handled much better with wet hands.",
		"The first batch browned before cooking through. I lowered the tray one shelf and divided the next dough into smaller rolls.",
		"I put parchment on the wrong side of the pan and lost the neat edge. The lopsided loaf still made excellent toast."}},
	{"journal", "notebook", "Find low-pressure ways to keep a short record of everyday life.", [3]string{
		"I stopped dating blank pages in advance. Now the notebook can go untouched for a week without feeling overdue.",
		"My notebook prompt this morning was just one thing I heard from the kitchen window. It took less than a minute.",
		"I taped a tram ticket beside a sketch of the seat pattern. Months later, the colours brought back the ride."}},
	{"guitar", "chords", "Find a helpful detail for practising an instrument at home.", [3]string{
		"Practising the two troublesome chord changes on their own helped. I set a timer for two minutes instead of starting the whole song again.",
		"The chords sounded sharp because I squeezed harder than I needed. I tried releasing pressure until a note buzzed, then adding a little back.",
		"Two neighbours are trying a quiet Sunday session. Bring one tune you like, not a polished performance."}},
	{"walking", "route", "Find practical ideas for a relaxed neighbourhood walk.", [3]string{
		"The shaded route behind the old library has three benches, but the gravel after the second bench is uneven.",
		"I tested the route at five after work. The school path was quiet by then, but the traffic lights by the market took two cycles.",
		"Does anyone know when the canal gate closes? I would rather turn around early than walk back on the main road."}},
	{"drawing", "charcoal", "Find a useful drawing exercise that needs few materials.", [3]string{
		"I made a charcoal sketch on the back of a cereal box. The rough surface made a soft shadow much easier to build.",
		"For the cup exercise I put the charcoal down and looked at the shape of the shadow before touching the paper again.",
		"I pinned last week's sketch beside today's. The proportions changed more than the shading, although I spent most of my time on shading."}},
}

var feedCaseCohorts = []string{"new-reader", "following-heavy", "topic-led", "sparse-topic", "mixed-interests"}

type feedCaseNote struct {
	text, topic, lang string
	age               int
	author            int
}

func seedFeedCase(t *testing.T, db *sql.DB, mux *http.ServeMux, i, cohort int) (string, map[string]cueReplayCard, []string) {
	t.Helper()
	key := faultAccount(t, db, "fixture_viewer")
	var authors []string
	for n := 0; n < 8; n++ {
		authors = append(authors, faultAccount(t, db, fmt.Sprintf("fixture_author%d", n)))
	}
	a, b := feedCaseThemes[i], feedCaseThemes[(i+3)%len(feedCaseThemes)]
	for _, group := range []feedCaseTheme{a, b} {
		faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES($1,$1)", group.slug)
		faultExec(t, db, "INSERT INTO update_topic_aliases(topic,term) VALUES($1,$2)", group.slug, group.cue)
	}
	lang := []string{"en"}
	if cohort == 4 {
		lang = append(lang, "es")
	}
	raw, _ := json.Marshal(map[string]any{"languages": lang, "learnFromActivity": true, "recordFeedImpressions": true})
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", key, string(raw), 200)
	var interests []string
	switch cohort {
	case 2, 3:
		interests = []string{a.slug}
	case 4:
		interests = []string{a.slug, b.slug}
	}
	if len(interests) > 0 {
		raw, _ = json.Marshal(map[string][]string{"topics": interests})
		requireFaultHTTP(t, mux, "PUT", updatesPath+"/interests", key, string(raw), 204)
	}
	if cohort == 1 {
		for n := 0; n < 3; n++ {
			faultExec(t, db, "INSERT INTO update_follows(viewer_id,author_id) VALUES('fixture_viewer',$1)", fmt.Sprintf("fixture_author%d", n))
		}
	}

	notes := []feedCaseNote{
		{"The workshop is moving one table closer to the door so people can still get around it when the room fills up.", "", "en", 3, 0},
		{"Our community notice board finally has a map. The pale blue pins show the places where you can refill a water bottle.", "", "en", 7, 1},
		{"I found a pencil in the bottom of my tote, exactly where I looked twice yesterday. It was tucked under the lining.", "", "en", 18, 2},
		{"El domingo dejamos una caja de libros junto a la puerta. Si te llevas uno, no hace falta que traigas otro.", "", "es", 28, 3},
		{"The bus stop has moved one block for the weekend. The old shelter still has the timetable, but no bus is stopping there.", "", "en", 32, 4},
		{"Hoy cambiamos la mesa de sitio para dejar un pasillo más ancho. La luz de la tarde llega mejor a este rincón.", "", "es", 65, 5},
		{"Street cleaners came before sunrise. It is the first morning this week that the square has been quiet enough to hear the birds.", "", "en", 76, 1},
		{"I brought the spare folding chairs. The one with a red strap is easiest to carry back up the stairs.", "", "en", 102, 6},
	}
	for n, text := range a.posts {
		if cohort != 3 || n == 2 {
			notes = append(notes, feedCaseNote{text, a.slug, "en", 8 + 41*n, n})
		}
	}
	for n, text := range b.posts {
		notes = append(notes, feedCaseNote{text, b.slug, "en", 16 + 22*n, 4 + n})
	}
	cards := map[string]cueReplayCard{}
	for _, note := range notes {
		id := faultPublish(t, mux, authors[note.author], note.text)
		faultExec(t, db, "UPDATE update_posts SET language=$2, created_at=now()-($3::int * interval '1 hour') WHERE id=$1", id, note.lang, note.age)
		if note.topic != "" {
			faultExec(t, db, "INSERT INTO update_post_topics(post_id,topic) VALUES($1,$2)", id, note.topic)
		}
		faultExec(t, db, "SELECT update_refresh_discovery($1)", id)
		cards[id] = cueReplayCard{Text: note.text, Attribution: "Original fictional lab post"}
	}
	denied := []string{
		faultPublish(t, mux, authors[7], "This original must be hidden from this viewer."),
		faultPublish(t, mux, authors[0], "This held original is not eligible for either ordering."),
		faultPublish(t, mux, authors[1], "This connections-only original is not visible to this viewer."),
	}
	faultExec(t, db, "INSERT INTO blocks(blocker,blocked) VALUES('fixture_viewer','fixture_author7')")
	faultExec(t, db, "UPDATE update_posts SET held_at=now() WHERE id=$1", denied[1])
	faultExec(t, db, "UPDATE update_posts SET audience='connections' WHERE id=$1", denied[2])
	return key, cards, denied
}

func captureFeedCase(t *testing.T, theme, cohort int, control bool, variant string, material, captures *bytes.Buffer, decisions, guards map[string]int) (bool, int) {
	t.Helper()
	db, dsn := openUpdatesFaultDB(t)
	server := &server{db: db, secret: []byte("fixture-feed-case-lab-key"), updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 3), updatesReuseSlots: make(chan struct{}, 4)}
	if variant == updatesCombinedV1 {
		comparisonDB, err := newUpdatesCombinedPool(dsn)
		if err != nil {
			t.Fatal(err)
		}
		t.Cleanup(func() { _ = comparisonDB.Close() })
		server.updatesCombinedDB = comparisonDB
	}
	mux := http.NewServeMux()
	server.registerUpdates(mux)
	key, cards, denied := seedFeedCase(t, db, mux, theme, cohort)
	feed := updatesPath + "/feed?mode=for-you"
	page := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", feed, key, "", 200))
	expectedPages, expectedImpressions := 1, 0
	if variant == updatesCombinedV1 {
		if len(page.ImpressionClaims) < 2 {
			t.Fatal("combined fixture needs signed exposure receipts")
		}
		claims, err := json.Marshal(map[string]any{"snapshot": page.Snapshot, "claims": page.ImpressionClaims[:2]})
		if err != nil {
			t.Fatal(err)
		}
		requireFaultHTTP(t, mux, "POST", updatesPath+"/feed/impressions", key, string(claims), 204)
		page = decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", feed, key, "", 200))
		expectedPages, expectedImpressions = 2, 2
	}
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		t.Fatal(err)
	}
	defer tx.Rollback()
	owner := "fixture_viewer"
	rows, version, err := loadUpdatesCandidatesAvailable(ctx, tx, owner, "{}", "", false, false)
	if err != nil || version != page.RankVersion || version != updatesRichVersion(false) {
		t.Fatalf("fixture did not exercise the rich ranker: %v", err)
	}
	var epoch int64
	if err := tx.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	if err := tx.Commit(); err != nil {
		t.Fatal(err)
	}
	var ids, served []string
	var followed, topical int
	for _, row := range rows {
		if slices.Contains(denied, row.id) || cards[row.id].Text == "" {
			t.Fatal("unapproved candidate entered the shared pool")
		}
		ids = append(ids, row.id)
		if row.originMask&1 != 0 {
			followed++
		}
		if row.originMask&2 != 0 {
			topical++
		}
	}
	if (followed > 0) != (cohort == 1) || (topical > 0) != (cohort >= 2) ||
		(cohort == 3 && topical != 1) {
		t.Fatalf("fixture retrieval did not match the cohort: followed=%d, topical=%d", followed, topical)
	}
	for _, post := range page.Items {
		served = append(served, post.ID)
	}
	want, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
	if err != nil || len(served) < len(want) || !slices.Equal(served[:len(want)], want) {
		t.Fatalf("replayed baseline disagreed with the actual first page: %v", err)
	}
	sort.SliceStable(rows, func(i, j int) bool {
		if rows[i].score != rows[j].score {
			return rows[i].score > rows[j].score
		}
		return rows[i].seq > rows[j].seq
	})
	other := want
	if variant == updatesCombinedV1 {
		pool := updatesExposurePool(want, rows)
		in, err := server.loadUpdatesCombined(ctx, owner, hashToken(key), epoch, page.Snapshot, time.Now(), want, pool)
		if err != nil || in.Cold != (cohort == 0) || in.hasCues() != (cohort >= 2) || len(in.Exposure) == 0 {
			t.Fatalf("combined inputs did not match the reader cohort: %v", err)
		}
		for id := range in.Eligible {
			if slices.Contains(denied, id) || cards[id].Text == "" {
				t.Fatal("restricted candidate entered combined input")
			}
		}
		for id := range in.Cues.Documents {
			if _, eligible := in.Eligible[id]; !eligible {
				t.Fatal("combined hydration escaped the verified pool")
			}
		}
		verified := in.verifiedRows(want, rows)
		if len(verified) != len(rows) {
			t.Fatal("combined fixture should compare the exact shared eligible pool")
		}
		if !control {
			out, err := updatesCombinedSlate(ctx, want, verified, in)
			if err != nil || !updatesCombinedKeepsQuality(want, out.ids, verified, in.Exposure, in.Eligible) {
				t.Fatalf("combined comparison did not preserve required safeguards: %v", err)
			}
			other = out.ids
			decisions[combinedPathNames[out.decision.path]]++
			for n := 1; n < len(combinedGuardNames); n++ {
				if out.decision.rejected&(1<<n) != 0 {
					guards[combinedGuardNames[n]]++
				}
			}
		}
	} else {
		hydrate := make([]string, 0, min(len(rows), updatesCueDocumentLimit))
		for _, row := range rows[:min(len(rows), updatesCueDocumentLimit)] {
			hydrate = append(hydrate, row.id)
		}
		in, err := server.loadUpdatesCueInput(ctx, owner, hashToken(key), epoch, hydrate)
		if err != nil || (len(in.Terms) > 0) != (cohort >= 2) {
			t.Fatalf("viewer cue gate mismatch: %v", err)
		}
		for id := range in.Documents {
			if cards[id].Text == "" || slices.Contains(denied, id) {
				t.Fatal("unapproved document appeared in hydration")
			}
		}
		if !control {
			var ranked []updatesCandidate
			if variant == updatesCueGuardedV2 {
				ranked = updatesRankWithGuardedCues(rows, in.Documents, in.Terms)
			} else {
				ranked = updatesRankWithSpecificity(rows, in.Documents, in.Terms)
			}
			other, err = selectUpdatesSlate(ctx, ranked, updatesRankShadowDepth)
			if err != nil {
				t.Fatal(err)
			}
		}
	}
	all := append(append([]string(nil), want...), other...)
	approved := map[string]cueReplayCard{}
	for _, id := range all {
		if cards[id].Text == "" {
			t.Fatal("unapproved card appeared in ranked lists")
		}
		approved[id] = cards[id]
	}
	spec := feedCaseThemes[theme]
	request := fmt.Sprintf("sandbox_case_%d_%d_%t", theme, cohort, control)
	intent := spec.intent
	switch cohort {
	case 0:
		intent = "I have just joined and have not picked topics. Show me a varied, readable first page."
	case 1:
		intent = "I follow three local contributors and want to catch their posts without missing useful discoveries."
	case 3:
		intent = spec.intent + " There are only a few posts on the topic."
	case 4:
		intent = spec.intent + " Also leave room for my other topic and posts in Spanish."
	}
	m := map[string]any{"request_id": request, "evaluation_unit": fmt.Sprintf("theme_%d", theme), "cohort": feedCaseCohorts[cohort],
		"intent": intent, "source_class": "fictional-review", "fixture_only": true, "is_control": control, "cards": approved}
	c := map[string]any{"request_id": request, "pair": map[string]any{"schema": "updates-cue-review-pair-v1",
		"baseline":  updatesCapturedArm{Version: version, Candidates: ids, Ranking: want},
		"candidate": updatesCapturedArm{Version: variant, Candidates: ids, Ranking: other}}}
	if err := json.NewEncoder(material).Encode(m); err != nil {
		t.Fatal(err)
	}
	if err := json.NewEncoder(captures).Encode(c); err != nil {
		t.Fatal(err)
	}
	faultCount(t, db, expectedPages, "SELECT count(*) FROM update_feed_pages")
	faultCount(t, db, expectedImpressions, "SELECT count(*) FROM update_feed_impressions")
	return !slices.Equal(want, other), len(ids)
}

func TestUpdatesFeedCaseReplayPostgres(t *testing.T) {
	dir := os.Getenv("ANUXEVE_UPDATES_FEED_CASE_LAB_DIR")
	if dir == "" {
		t.Skip("optional disposable feed-case artifact not requested")
	}
	if os.Getenv(updatesFaultLab) == "" {
		t.Fatal("run in the disposable PostgreSQL lab")
	}
	variant := os.Getenv("ANUXEVE_FEED_CASE_CUE_VARIANT")
	if variant == "" {
		variant = updatesCueSpecificityV1
	}
	if variant != updatesCueSpecificityV1 && variant != updatesCueGuardedV2 && variant != updatesCombinedV1 {
		t.Fatal("unknown lab-only candidate version")
	}
	var material, captures bytes.Buffer
	var changed, total int
	changedByCohort := map[string]int{}
	decisions, guards := map[string]int{}, map[string]int{}
	for n := range feedCaseThemes {
		for c, cohort := range feedCaseCohorts {
			t.Run(fmt.Sprintf("%02d_%s", n, cohort), func(t *testing.T) {
				diff, count := captureFeedCase(t, n, c, false, variant, &material, &captures, decisions, guards)
				if diff {
					changed++
					changedByCohort[cohort]++
				}
				total += count
			})
		}
	}
	for c, cohort := range feedCaseCohorts {
		t.Run("control_"+cohort, func(t *testing.T) {
			diff, _ := captureFeedCase(t, c, c, true, variant, &material, &captures, decisions, guards)
			if diff {
				t.Fatal("designated control must show the same order")
			}
		})
	}
	if t.Failed() {
		return
	}
	if err := os.Mkdir(dir, 0700); err != nil {
		t.Fatal(err)
	}
	ok := false
	defer func() {
		if !ok {
			_ = os.Remove(filepath.Join(dir, "material.jsonl"))
			_ = os.Remove(filepath.Join(dir, "captures.jsonl"))
			_ = os.Remove(dir)
		}
	}()
	for name, data := range map[string][]byte{"material.jsonl": material.Bytes(), "captures.jsonl": captures.Bytes()} {
		if err := os.WriteFile(filepath.Join(dir, name), data, 0600); err != nil {
			t.Fatal(err)
		}
	}
	ok = true
	if variant == updatesCombinedV1 {
		t.Logf("combined lab decisions: %v; guard rejections: %v", decisions, guards)
	}
	t.Logf("feed-case lab (%s): %d measured scenarios, %d changed orders, %d controls, %d eligible candidate occurrences; changed by cohort: %v", variant, len(feedCaseThemes)*len(feedCaseCohorts), changed, len(feedCaseCohorts), total, changedByCohort)
}
