package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// Uses real authenticated feed snapshots and the exact shadow worker. The
// fixture supplies a sample key in the selected bucket on purpose so that the
// sparse-window report can be tested without thousands of synthetic accounts.
func TestUpdatesCueShadowWindowPostgres(t *testing.T) {
	db, _ := openUpdatesFaultDB(t)
	serving := &server{db: db, secret: []byte("cue-window-disposable-fixture"), updatesEnabled: true,
		updatesRankSlots: make(chan struct{}, 3), updatesReuseSlots: make(chan struct{}, 4)}
	shadow := &server{db: db, updatesCueShadow: newUpdatesRankShadow("100")}
	m := http.NewServeMux()
	serving.registerUpdates(m)
	topics := []string{"cuebooks", "cuelens", "cuemusic"}
	terms := []string{"novel", "lenses", "melody"}
	viewers := make([]string, len(topics))
	var reviewMaterial, reviewCaptures bytes.Buffer
	fixtureDir := os.Getenv("ANUXEVE_UPDATES_CUE_REVIEW_LAB_DIR")
	for i, topic := range topics {
		owner := fmt.Sprintf("cue_window_viewer%d", i)
		viewers[i] = faultAccount(t, db, owner)
		faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES($1,$1)", topic)
		faultExec(t, db, "INSERT INTO update_topic_aliases(topic,term) VALUES($1,$2)", topic, terms[i])
		requireFaultHTTP(t, m, "PUT", updatesPath+"/preferences", viewers[i],
			`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":true}`, 200)
		requireFaultHTTP(t, m, "PUT", updatesPath+"/interests", viewers[i], fmt.Sprintf(`{"topics":["%s"]}`, topic), 204)
	}
	for i := 0; i < 6; i++ {
		author := faultAccount(t, db, fmt.Sprintf("cue_window_author%d", i))
		for n := 0; n < 8; n++ {
			topic := (i + n) % len(topics)
			post := faultPublish(t, m, author,
				fmt.Sprintf("Author %d sample %d %s%s", i, n,
					strings.Repeat(terms[topic]+" ", 1+(i*n)%5), strings.Repeat("detail ", 1+(i+n)%8)))
			faultExec(t, db, "INSERT INTO update_post_topics(post_id,topic) VALUES($1,$2)", post, topics[topic])
			faultExec(t, db, "SELECT update_refresh_discovery($1)", post)
		}
	}
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	for i, key := range viewers {
		owner := fmt.Sprintf("cue_window_viewer%d", i)
		var epoch int64
		if err := db.QueryRowContext(ctx, updatesPreferenceRevision, owner).Scan(&epoch); err != nil {
			t.Fatal(err)
		}
		tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
		if err != nil {
			t.Fatal(err)
		}
		candidates, err := loadUpdatesCandidates(ctx, tx, owner, "{}", "", false, false)
		if err != nil {
			_ = tx.Rollback()
			t.Fatal(err)
		}
		if err = tx.Commit(); err != nil {
			t.Fatal(err)
		}
		if len(candidates) != 48 {
			t.Fatalf("expected 48 eligible candidates, got %d", len(candidates))
		}
		request := httptest.NewRequest(http.MethodGet, updatesPath+"/feed", nil)
		request.Header.Set("Authorization", "Bearer "+key)
		for n := 0; n < 8; n++ {
			body := requireFaultHTTP(t, m, "GET", updatesPath+"/feed?mode=for-you", key, "", 200)
			page := decodePermitJourneyPage(t, body)
			baseline := make([]string, 0, len(page.Items))
			for _, post := range page.Items {
				baseline = append(baseline, post.ID)
			}
			if len(baseline) < 10 {
				t.Fatal("fixture did not produce a full first page")
			}
			var before int
			if err := db.QueryRowContext(ctx, "SELECT count(*) FROM update_feed_pages").Scan(&before); err != nil {
				t.Fatal(err)
			}
			num := i*8 + n
			// The sampler uses just the leading sixteen hex digits.
			selectedKey := fmt.Sprintf("%016x", uint64(num)*10000) + page.Snapshot[16:]
			shadow.tryUpdatesCueShadow(request, owner, epoch, selectedKey, page.RankVersion, candidates, baseline)
			waitCueWindowJob(t, shadow.updatesCueShadow, num+1)
			if fixtureDir != "" && n == 0 {
				exportCueReviewCase(t, ctx, shadow, owner, key, epoch, i, terms[i], page, candidates, baseline, &reviewMaterial, &reviewCaptures)
			}

			faultCount(t, db, before, "SELECT count(*) FROM update_feed_pages")
			if num == 0 {
				// One sample must not emit a sparse operational report. Check
				// that separately without draining the actual fixture window.
				sparse := &updatesRankShadow{stats: updatesRankShadowResult{Completed: 1}}
				if sparse.take() != nil {
					t.Fatal("one comparison escaped sparse-window suppression")
				}
				// Saturation drops the attempt instead of building a queue.
				shadow.updatesCueShadow.slot <- struct{}{}
				shadow.tryUpdatesCueShadow(request, owner, epoch, selectedKey, page.RankVersion, candidates, baseline)
				<-shadow.updatesCueShadow.slot
			}
		}
	}
	if fixtureDir != "" {
		if err := os.Mkdir(fixtureDir, 0700); err != nil {
			t.Fatal(err)
		}
		for _, file := range []struct {
			name string
			data []byte
		}{
			{"material.jsonl", reviewMaterial.Bytes()}, {"captures.jsonl", reviewCaptures.Bytes()},
		} {
			if err := os.WriteFile(filepath.Join(fixtureDir, file.name), file.data, 0600); err != nil {
				t.Fatal(err)
			}
		}
	}
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_impressions")
	result := shadow.updatesCueShadow.take()
	if result == nil || result.Completed != 24 || result.Unfinished != 0 || result.Saturated != 1 {
		t.Fatalf("unexpected shadow window: %+v", result)
	}
	if result.TopTenOverlap < 0 || result.TopTenOverlap > 240 || result.Identical > 24 {
		t.Fatalf("invalid shadow counters: %+v", result)
	}
	t.Logf("cue shadow synthetic window: %+v", *result)
	if shadow.updatesCueShadow.take() != nil {
		t.Fatal("shadow window was not drained once")
	}
}

func waitCueWindowJob(t *testing.T, shadow *updatesRankShadow, want int) {
	t.Helper()
	for deadline := time.Now().Add(2 * time.Second); time.Now().Before(deadline); {
		shadow.mu.Lock()
		completed, unfinished := shadow.stats.Completed, shadow.stats.Unfinished
		shadow.mu.Unlock()
		if unfinished != 0 {
			t.Fatalf("shadow job %d failed or exceeded its budget", want)
		}
		if completed == want && len(shadow.slot) == 0 {
			return
		}
		time.Sleep(5 * time.Millisecond)
	}
	t.Fatalf("shadow job %d never completed", want)
}

// Test-only export for explicitly synthetic material. The production shadow
// path continues to emit aggregate counts and cannot write a review packet.
func exportCueReviewCase(t *testing.T, ctx context.Context, s *server, owner, key string, epoch int64,
	profile int, topic string, page permitJourneyPage, rows []updatesCandidate, baseline []string,
	material, captures *bytes.Buffer,
) {
	t.Helper()
	ids := make([]string, 0, len(rows))
	for _, row := range rows {
		ids = append(ids, row.id)
	}
	input, err := s.loadUpdatesCueInput(ctx, owner, hashToken(key), epoch, ids)
	if err != nil || len(input.Terms) == 0 {
		t.Fatalf("synthetic cue fixture not available: %v", err)
	}
	candidate, err := selectUpdatesSlate(ctx, updatesRankWithSpecificity(rows, input.Documents, input.Terms), 10)
	if err != nil {
		t.Fatal(err)
	}
	baseline = baseline[:min(len(baseline), 10)]
	cards := make(map[string]map[string]string)
	for _, id := range append(append([]string(nil), baseline...), candidate...) {
		text, ok := input.Documents[id]
		if !ok {
			t.Fatal("shown post does not have approved synthetic fixture text")
		}
		cards[id] = map[string]string{"text": text, "attribution": "Fictional Anuxeve sandbox fixture"}
	}
	request := fmt.Sprintf("cue_review_lab_%d", profile)
	sample := map[string]any{"request_id": request, "cohort": "topic-led",
		"intent": "Find a useful post about " + topic + ".", "source_class": "fictional-review", "fixture_only": true, "cards": cards}
	capture := map[string]any{"request_id": request, "pair": map[string]any{
		"schema":    "updates-cue-review-pair-v1",
		"baseline":  updatesCapturedArm{Version: page.RankVersion, Candidates: ids, Ranking: baseline},
		"candidate": updatesCapturedArm{Version: "cue-specificity-v1", Candidates: ids, Ranking: candidate},
	}}
	if err := json.NewEncoder(material).Encode(sample); err != nil {
		t.Fatal(err)
	}
	if err := json.NewEncoder(captures).Encode(capture); err != nil {
		t.Fatal(err)
	}
}
