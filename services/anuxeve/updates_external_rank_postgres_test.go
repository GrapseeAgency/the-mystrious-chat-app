package main

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"strings"
	"testing"
	"time"
)

type externalRankCase struct {
	Domain  string
	Aliases []string
	Items   []struct {
		Text    string
		Matched bool
	}
}

type externalRankTotals struct {
	Cases              int
	KnownTargets       int
	RetrievedTargets   int
	RulesTop10Hits     int
	CandidateTop10Hits int
	RulesRR10          float64
	CandidateRR10      float64
}

func externalRankPlace(ids []string, target map[string]bool) float64 {
	for i, id := range ids {
		if i >= 10 {
			break
		}
		if target[id] {
			return 1 / float64(i+1)
		}
	}
	return 0
}

// Uses actual candidate SQL and page assembly over isolated PostgreSQL. This
// external retrieval proxy is deliberately not connected to promotion/rollout.
func TestUpdatesExternalRankBenchmark(t *testing.T) {
	path := os.Getenv("ANUXEVE_UPDATES_EXTERNAL_CASES")
	if path == "" {
		t.Skip("explicit external ranking cases required")
	}
	f, err := os.Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	raw, err := io.ReadAll(io.LimitReader(f, 4<<20))
	if err != nil {
		t.Fatal(err)
	}
	var cases []externalRankCase
	if err = json.Unmarshal(raw, &cases); err != nil || len(cases) < 1 || len(cases) > 80 {
		t.Fatal("invalid external cases")
	}
	db, _ := openUpdatesFaultDB(t)
	// Frozen before reading any metric. This candidate tests additional lexical
	// salience, not a trained or approved model. Six other weights remain zero.
	model := &updatesLinearRankModel{
		Beneficial: []float64{-2, 0, 0, 0, 4, 0, 0, 0},
		Unwanted:   []float64{-8, 0, 0, 0, 0, 0, 0, 0},
		payloadID:  "external-lexical-diagnostic-v1",
	}
	stats := map[string]*externalRankTotals{}
	for n, one := range cases {
		if len(one.Items) < 20 || len(one.Items) > 120 || len(one.Aliases) == 0 || len(one.Aliases) > 3 {
			t.Fatal("invalid case shape")
		}
		f := runExternalRankCase(t, db, n, one, model)
		for _, cohort := range []string{"overall", one.Domain} {
			if stats[cohort] == nil {
				stats[cohort] = new(externalRankTotals)
			}
			s := stats[cohort]
			s.Cases++
			s.KnownTargets += f.KnownTargets
			s.RetrievedTargets += f.RetrievedTargets
			s.RulesTop10Hits += f.RulesTop10Hits
			s.CandidateTop10Hits += f.CandidateTop10Hits
			s.RulesRR10 += f.RulesRR10
			s.CandidateRR10 += f.CandidateRR10
		}
	}
	for _, s := range stats {
		s.RulesRR10 /= float64(s.Cases)
		s.CandidateRR10 /= float64(s.Cases)
	}
	b, err := json.Marshal(map[string]any{"inputSHA256": fmt.Sprintf("%x", sha256.Sum256(raw)), "rulesVersion": updatesRankVersion,
		"experimentalVersion": model.payloadID, "byDomain": stats})
	if err != nil {
		t.Fatal(err)
	}
	t.Logf("external rank diagnostic %s", b)
}

func runExternalRankCase(t *testing.T, db *sql.DB, n int, one externalRankCase, model *updatesLinearRankModel) externalRankTotals {
	t.Helper()
	ctx, cancel := context.WithTimeout(context.Background(), 7*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		t.Fatal(err)
	}
	defer tx.Rollback()
	exec := func(q string, args ...any) {
		t.Helper()
		if _, e := tx.ExecContext(ctx, q, args...); e != nil {
			t.Fatalf("case %d: %v", n, e)
		}
	}
	// Each viewer sees an isolated case, with synthetic authors and identical
	// freshness. The public corpus's author identifiers never enter the lab.
	for a := 0; a < 7; a++ {
		id := fmt.Sprintf("external_%d", a)
		exec("INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style) VALUES($1,$1,$1,$1||'@example.invalid','unused',DATE '1990-01-01','oak')", id)
	}
	const topic = "external-rank-research"
	exec("INSERT INTO update_topics(slug,label) VALUES($1,'External relevance diagnostic')", topic)
	exec("INSERT INTO update_interests(viewer_id,topic) VALUES('external_0',$1)", topic)
	for _, alias := range one.Aliases {
		if len(alias) < 3 || len(alias) > 48 || strings.ContainsRune(alias, 0) {
			t.Fatal("invalid cue")
		}
		exec("INSERT INTO update_topic_aliases(topic,term) VALUES($1,$2) ON CONFLICT DO NOTHING", topic, alias)
	}
	target := map[string]bool{}
	for i, item := range one.Items {
		if item.Text == "" || !updatesTextWithin(item.Text, 1800) {
			t.Fatal("invalid case document")
		}
		hash := sha256.Sum256([]byte(fmt.Sprintf("case-%d-post-%d", n, i)))
		id := hex.EncodeToString(hash[:18])
		author := fmt.Sprintf("external_%d", 1+i%6)
		exec("INSERT INTO update_posts(id,author_id,audience,kind,body,client_id,intent_hash,language,created_at) VALUES($1,$2,'public','post',$3,$1,$1,'en',now()-interval '1 minute')", id, author, item.Text)
		exec("INSERT INTO update_post_topics(post_id,topic) VALUES($1,$2)", id, topic)
		exec("SELECT update_refresh_discovery($1)", id)
		if item.Matched {
			target[id] = true
		}
	}
	if len(target) == 0 {
		t.Fatal("case has no independently labeled target")
	}
	rows, err := loadUpdatesCandidates(ctx, tx, "external_0", "{}", "", false, false)
	if err != nil {
		t.Fatalf("case %d retrieval: %v", n, err)
	}
	if len(rows) == 0 {
		t.Fatal("no retrieved candidates")
	}
	var out externalRankTotals
	out.KnownTargets = len(target)
	for _, r := range rows {
		if target[r.id] {
			out.RetrievedTargets++
		}
	}
	control, err := selectUpdatesSlate(ctx, rows, 10)
	if err != nil {
		t.Fatal(err)
	}
	candidate := append([]updatesCandidate(nil), rows...)
	if model.apply(candidate, updatesRichVersion(false)) != model.payloadID {
		t.Fatal("diagnostic candidate did not apply")
	}
	alternative, err := selectUpdatesSlate(ctx, candidate, 10)
	if err != nil {
		t.Fatal(err)
	}
	out.RulesRR10 = externalRankPlace(control, target)
	out.CandidateRR10 = externalRankPlace(alternative, target)
	if out.RulesRR10 > 0 {
		out.RulesTop10Hits = 1
	}
	if out.CandidateRR10 > 0 {
		out.CandidateTop10Hits = 1
	}
	return out
}
