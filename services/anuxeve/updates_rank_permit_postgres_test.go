package main

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

type permitJourneyPage struct {
	Snapshot         string
	RankVersion      string
	Items            []struct{ ID string }
	ImpressionClaims []updateImpressionClaim
}

func decodePermitJourneyPage(t *testing.T, raw string) permitJourneyPage {
	t.Helper()
	var page permitJourneyPage
	if err := json.Unmarshal([]byte(raw), &page); err != nil || page.Snapshot == "" || len(page.Items) == 0 {
		t.Fatalf("invalid feed page: %v", err)
	}
	return page
}

func waitForUpdatesPermit(t *testing.T, p *updatesRankPermit, want bool) {
	t.Helper()
	deadline := time.Now().Add(4 * time.Second)
	for time.Now().Before(deadline) {
		if p.allowed() == want {
			return
		}
		time.Sleep(20 * time.Millisecond)
	}
	t.Fatalf("rank permit did not reach %v before its deadline", want)
}

// Exercises real DB-backed feed routes with a real local permit file. Its
// deliberately neutral synthetic weights prove rollback, not relevance.
func TestUpdatesRankPermitPostgres(t *testing.T) {
	db, _ := openUpdatesFaultDB(t)
	dir := t.TempDir()
	artifact := filepath.Join(dir, "neutral-model.json")
	payload, err := json.Marshal(updatesLinearRankModel{Schema: updatesFeatureVersion,
		Beneficial: make([]float64, updatesRankFeatures+1), Unwanted: make([]float64, updatesRankFeatures+1)})
	if err != nil {
		t.Fatal(err)
	}
	if err = os.WriteFile(artifact, payload, 0600); err != nil {
		t.Fatal(err)
	}
	sum := sha256.Sum256(payload)
	digest := hex.EncodeToString(sum[:])
	model := loadUpdatesLinearRankModel(artifact, digest, updatesRichVersion(false))
	if model == nil {
		t.Fatal("synthetic artifact failed the real loader")
	}
	const rollout = "lab_rank_permit"
	permitPath := filepath.Join(dir, "permit")
	permit := newUpdatesRankPermit(permitPath, rollout, model)
	s := &server{db: db, secret: []byte("isolated-updates-permit-journey-key-32"),
		updatesEnabled: true, updatesRankModel: model, updatesRankPermit: permit,
		updatesModelRollout: parseUpdatesRankRollout(rollout, "10000"),
		updatesRankSlots:    make(chan struct{}, 3), updatesReuseSlots: make(chan struct{}, 4)}
	mux := http.NewServeMux()
	s.registerUpdates(mux)
	ctx, stop := context.WithCancel(context.Background())
	defer stop()
	go permit.run(ctx)

	viewer := faultAccount(t, db, "permit_reader")
	author := faultAccount(t, db, "permit_author")
	for i := 0; i < 4; i++ {
		faultPublish(t, mux, author, fmt.Sprintf("distinct synthetic article %d", i))
	}
	forYou := updatesPath + "/feed?mode=for-you"
	measure := updatesPath + "/feed/impressions"
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", viewer,
		`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":true}`, 200)
	baseline := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", forYou, viewer, "", 200))
	if strings.HasPrefix(baseline.RankVersion, "learned-") {
		t.Fatal("unapproved startup served a model")
	}

	// A file of the right length but for a different artifact is not approval.
	invalid := rollout + "\n" + strings.Repeat("0", 64) + "\n"
	if err = os.WriteFile(permitPath, []byte(invalid), 0600); err != nil {
		t.Fatal(err)
	}
	if permit.matches() {
		t.Fatal("wrong artifact digest approved")
	}
	staged := filepath.Join(dir, "staged")
	if err = os.WriteFile(staged, []byte(rollout+"\n"+digest+"\n"), 0600); err != nil {
		t.Fatal(err)
	}
	if err = os.Rename(staged, permitPath); err != nil {
		t.Fatal(err)
	}
	waitForUpdatesPermit(t, permit, true)

	learned := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", forYou, viewer, "", 200))
	if learned.RankVersion != model.payloadID || len(learned.ImpressionClaims) < 2 {
		t.Fatalf("expected model version and at least two signed claims, got %s and %d", learned.RankVersion, len(learned.ImpressionClaims))
	}
	receipt := func(claim updateImpressionClaim) string {
		t.Helper()
		b, e := json.Marshal(map[string]any{"snapshot": learned.Snapshot, "claims": []updateImpressionClaim{claim}})
		if e != nil {
			t.Fatal(e)
		}
		return string(b)
	}
	requireFaultHTTP(t, mux, "POST", measure, viewer, receipt(learned.ImpressionClaims[0]), 204)
	faultCount(t, db, 1, "SELECT count(*) FROM update_feed_impressions WHERE viewer_id='permit_reader'")
	page := forYou + "&snapshot=" + learned.Snapshot
	requireFaultHTTP(t, mux, "GET", page+"&after=0", viewer, "", 200)
	requireFaultHTTP(t, mux, "GET", page+"&anchor="+learned.Items[0].ID, viewer, "", 200)

	if err = os.Remove(permitPath); err != nil {
		t.Fatal(err)
	}
	waitForUpdatesPermit(t, permit, false)
	requireFaultHTTP(t, mux, "GET", page+"&after=0", viewer, "", 404)
	requireFaultHTTP(t, mux, "GET", page+"&anchor="+learned.Items[0].ID, viewer, "", 404)
	requireFaultHTTP(t, mux, "POST", measure, viewer, receipt(learned.ImpressionClaims[1]), 204)
	faultCount(t, db, 1, "SELECT count(*) FROM update_feed_impressions WHERE viewer_id='permit_reader'")

	// An overloaded refresh must not prefer the newer withdrawn snapshot.
	for n := 0; n < cap(s.updatesRankSlots); n++ {
		s.updatesRankSlots <- struct{}{}
	}
	code, raw, headers := faultHTTP(mux, "GET", forYou, viewer, "")
	for n := 0; n < cap(s.updatesRankSlots); n++ {
		<-s.updatesRankSlots
	}
	if code != 200 || headers.Get("X-Anuxeve-Feed-Snapshot") != "reused" {
		t.Fatalf("expected reused rules snapshot: %d", code)
	}
	reused := decodePermitJourneyPage(t, raw)
	if reused.Snapshot != baseline.Snapshot {
		t.Fatal("overload reused the withdrawn learned snapshot")
	}
	fresh := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", forYou, viewer, "", 200))
	if fresh.RankVersion != baseline.RankVersion || fresh.Snapshot == learned.Snapshot {
		t.Fatal("new refresh did not fall back to rules")
	}

	// Opting out and resetting invalidates even the current rules pages and
	// clears both earlier impressions and the ability to submit old receipts.
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", viewer,
		`{"languages":["en"],"learnFromActivity":false,"resetLearning":true,"recordFeedImpressions":true}`, 200)
	requireFaultHTTP(t, mux, "GET", forYou+"&snapshot="+fresh.Snapshot+"&after=0", viewer, "", 404)
	requireFaultHTTP(t, mux, "POST", measure, viewer, receipt(learned.ImpressionClaims[0]), 204)
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_impressions WHERE viewer_id='permit_reader'")
	noSignals := decodePermitJourneyPage(t, requireFaultHTTP(t, mux, "GET", forYou, viewer, "", 200))
	if len(noSignals.ImpressionClaims) != 0 {
		t.Fatal("opted-out feed attached measurement claims")
	}
}
