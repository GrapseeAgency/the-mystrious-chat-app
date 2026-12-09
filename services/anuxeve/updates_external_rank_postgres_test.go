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
	"slices"
	"sort"
	"strings"
	"testing"
	"time"
)

type externalRankCase struct {
	Domain         string
	Aliases        []string
	QueryTerms     []string
	RetrievalProbe bool
	EqualCueProbe  bool
	Items          []struct {
		Text    string
		Matched bool
	}
}

type externalRankTotals struct {
	Cases                  int
	KnownTargets           int
	RetrievedTargets       int
	RulesTop10Hits         int
	CandidateTop10Hits     int
	RulesRR10              float64
	CandidateRR10          float64
	SpecificityCases       int
	SpecificityHits        int
	SpecificityRR10        float64
	SpecificityWins        int
	SpecificityLosses      int
	RetrievalCases         int
	BaselineLexicalTargets int
	ProbeLexicalTargets    int
	BaselinePoolTargets    int
	ProbePoolTargets       int
	ProbeTop10Hits         int
	ProbeRR10              float64
	EqualCueCases          int
	EqualCueOnRulesHits    int
	GuardedCueHits         int
	GuardedCueRR10         float64
	GuardedCueWins         int
	GuardedCueLosses       int
	EqualCueOnProbeHits    int
	EqualCueOnRulesRR10    float64
	EqualCueOnProbeRR10    float64
	EqualCueOnProbeWins    int
	EqualCueOnProbeLosses  int
	RecoveredTopTenTargets int
	CombinedProxyCases     int
	CombinedRulesHits      int
	CombinedRulesRR10      float64
	CombinedHits           int
	CombinedRR10           float64
	CombinedChanged        int
	CombinedWins           int
	CombinedLosses         int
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

// Run the real combined scorer on the same SQL pool and topic cues as
// the baseline. Duplicate-question labels do not supply feed history,
// follows, multilingual preferences, or full-page human judgments.
func externalCombinedProxy(ctx context.Context, rows []updatesCandidate, first []string,
	documents map[string]string, cues []string) ([]string, error) {
	ranked := slices.Clone(rows)
	sort.SliceStable(ranked, func(i, j int) bool {
		if ranked[i].score != ranked[j].score {
			return ranked[i].score > ranked[j].score
		}
		return ranked[i].seq > ranked[j].seq
	})
	input := updatesCombinedInput{Eligible: make(map[string]string), Cues: updatesCueInput{Terms: cues, Documents: make(map[string]string)}}
	for _, id := range updatesExposurePool(first, ranked) {
		input.Eligible[id] = ""
		body := []rune(documents[id])
		input.Cues.Documents[id] = string(body[:min(len(body), 1500)])
	}
	out, err := updatesCombinedSlate(ctx, first, input.verifiedRows(first, ranked), input)
	return out.ids, err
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
	const maxBytes = 12 << 20
	raw, err := io.ReadAll(io.LimitReader(f, maxBytes+1))
	if err != nil || len(raw) == 0 || len(raw) > maxBytes {
		t.Fatal("invalid external case file size or read")
	}
	inputSHA := fmt.Sprintf("%x", sha256.Sum256(raw))
	if expected := os.Getenv("ANUXEVE_UPDATES_EXTERNAL_CASES_SHA256"); expected != "" && expected != inputSHA {
		t.Fatal("external rank manifest checksum mismatch; refusing to score it")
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
		if len(one.Items) < 20 || len(one.Items) > 320 || !one.RetrievalProbe && len(one.Items) > 120 || len(one.Aliases) == 0 || len(one.Aliases) > 3 {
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
			s.SpecificityCases += f.SpecificityCases
			s.SpecificityHits += f.SpecificityHits
			s.SpecificityRR10 += f.SpecificityRR10
			s.SpecificityWins += f.SpecificityWins
			s.SpecificityLosses += f.SpecificityLosses
			s.RetrievalCases += f.RetrievalCases
			s.BaselineLexicalTargets += f.BaselineLexicalTargets
			s.ProbeLexicalTargets += f.ProbeLexicalTargets
			s.BaselinePoolTargets += f.BaselinePoolTargets
			s.ProbePoolTargets += f.ProbePoolTargets
			s.ProbeTop10Hits += f.ProbeTop10Hits
			s.ProbeRR10 += f.ProbeRR10
			s.EqualCueCases += f.EqualCueCases
			s.EqualCueOnRulesHits += f.EqualCueOnRulesHits
			s.GuardedCueHits += f.GuardedCueHits
			s.GuardedCueRR10 += f.GuardedCueRR10
			s.GuardedCueWins += f.GuardedCueWins
			s.GuardedCueLosses += f.GuardedCueLosses
			s.EqualCueOnProbeHits += f.EqualCueOnProbeHits
			s.EqualCueOnRulesRR10 += f.EqualCueOnRulesRR10
			s.EqualCueOnProbeRR10 += f.EqualCueOnProbeRR10
			s.EqualCueOnProbeWins += f.EqualCueOnProbeWins
			s.EqualCueOnProbeLosses += f.EqualCueOnProbeLosses
			s.RecoveredTopTenTargets += f.RecoveredTopTenTargets
			s.CombinedProxyCases += f.CombinedProxyCases
			s.CombinedRulesHits += f.CombinedRulesHits
			s.CombinedRulesRR10 += f.CombinedRulesRR10
			s.CombinedHits += f.CombinedHits
			s.CombinedRR10 += f.CombinedRR10
			s.CombinedChanged += f.CombinedChanged
			s.CombinedWins += f.CombinedWins
			s.CombinedLosses += f.CombinedLosses
		}
	}
	for _, s := range stats {
		s.RulesRR10 /= float64(s.Cases)
		s.CandidateRR10 /= float64(s.Cases)
		if s.RetrievalCases != 0 {
			s.ProbeRR10 /= float64(s.RetrievalCases)
		}
		if s.EqualCueCases != 0 {
			s.EqualCueOnRulesRR10 /= float64(s.EqualCueCases)
			s.GuardedCueRR10 /= float64(s.EqualCueCases)
			s.EqualCueOnProbeRR10 /= float64(s.EqualCueCases)
		}
		if s.CombinedProxyCases != 0 {
			s.CombinedRulesRR10 /= float64(s.CombinedProxyCases)
			s.CombinedRR10 /= float64(s.CombinedProxyCases)
		}
		if s.SpecificityCases != 0 {
			s.SpecificityRR10 /= float64(s.SpecificityCases)
		}
	}
	b, err := json.Marshal(map[string]any{"inputSHA256": inputSHA, "rulesVersion": updatesRankVersion,
		"experimentalVersion": model.payloadID, "specificityVersion": "external-bm25-cues-v1", "retrievalVersion": "external-multi-cue-retrieval-v1", "equalCueVersion": "external-bm25-same-three-cues-v1", "guardedCueVersion": updatesCueGuardedV2, "combinedProxyVersion": updatesCombinedV1, "byDomain": stats})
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
	documents := make(map[string]string, len(one.Items))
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
		documents[id] = item.Text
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
	if one.RetrievalProbe {
		out.RetrievalCases = 1
		out.BaselineLexicalTargets = externalLexicalTargets(rows, target)
		out.BaselinePoolTargets = out.RetrievedTargets
		added, err := loadExternalLexicalProbe(ctx, tx)
		if err != nil {
			t.Fatalf("case %d alternative retrieval: %v", n, err)
		}
		for _, row := range added {
			if target[row.id] {
				out.ProbePoolTargets++
			}
		}
		out.ProbeLexicalTargets = externalLexicalTargets(added, target)
		probe, err := selectUpdatesSlate(ctx, added, 10)
		if err != nil {
			t.Fatal(err)
		}
		out.ProbeRR10 = externalRankPlace(probe, target)
		if out.ProbeRR10 > 0 {
			out.ProbeTop10Hits = 1
		}
		if one.EqualCueProbe {
			out.EqualCueCases = 1
			paired, err := externalCombinedProxy(ctx, rows, control, documents, one.Aliases)
			if err != nil || len(paired) != len(control) {
				t.Fatalf("combined paired rank: %v", err)
			}
			out.CombinedProxyCases = 1
			out.CombinedRulesRR10 = externalRankPlace(control, target)
			out.CombinedRR10 = externalRankPlace(paired, target)
			if out.CombinedRulesRR10 > 0 {
				out.CombinedRulesHits = 1
			}
			if out.CombinedRR10 > 0 {
				out.CombinedHits = 1
			}
			if !slices.Equal(paired, control) {
				out.CombinedChanged = 1
			}
			if out.CombinedRR10 > out.CombinedRulesRR10 {
				out.CombinedWins = 1
			}
			if out.CombinedRR10 < out.CombinedRulesRR10 {
				out.CombinedLosses = 1
			}
			var cueErr error
			baselineCue, cueErr := selectUpdatesSlate(ctx, updatesRankWithSpecificity(rows, documents, one.Aliases), 10)
			if cueErr != nil {
				t.Fatal(cueErr)
			}
			probeCue, cueErr := selectUpdatesSlate(ctx, updatesRankWithSpecificity(added, documents, one.Aliases), 10)
			if cueErr != nil {
				t.Fatal(cueErr)
			}
			out.EqualCueOnRulesRR10 = externalRankPlace(baselineCue, target)
			guarded, guardErr := selectUpdatesSlate(ctx, updatesRankWithGuardedCues(rows, documents, one.Aliases), 10)
			if guardErr != nil {
				t.Fatal(guardErr)
			}
			out.GuardedCueRR10 = externalRankPlace(guarded, target)
			if out.GuardedCueRR10 > 0 {
				out.GuardedCueHits = 1
			}
			if out.GuardedCueRR10 > out.EqualCueOnRulesRR10 {
				out.GuardedCueWins = 1
			} else if out.GuardedCueRR10 < out.EqualCueOnRulesRR10 {
				out.GuardedCueLosses = 1
			}
			out.EqualCueOnProbeRR10 = externalRankPlace(probeCue, target)
			if out.EqualCueOnRulesRR10 > 0 {
				out.EqualCueOnRulesHits = 1
			}
			if out.EqualCueOnProbeRR10 > 0 {
				out.EqualCueOnProbeHits = 1
			}
			if baseline := externalRankPlace(control, target); out.EqualCueOnProbeRR10 > baseline {
				out.EqualCueOnProbeWins = 1
			} else if out.EqualCueOnProbeRR10 < baseline {
				out.EqualCueOnProbeLosses = 1
			}
			nowRecovered := make(map[string]bool, len(target))
			for id := range target {
				nowRecovered[id] = true
			}
			for _, row := range rows {
				delete(nowRecovered, row.id)
			}
			for _, id := range probeCue {
				if nowRecovered[id] {
					out.RecoveredTopTenTargets++
				}
			}
		}
	}
	out.RulesRR10 = externalRankPlace(control, target)
	out.CandidateRR10 = externalRankPlace(alternative, target)
	if out.RulesRR10 > 0 {
		out.RulesTop10Hits = 1
	}
	if out.CandidateRR10 > 0 {
		out.CandidateTop10Hits = 1
	}
	if len(one.QueryTerms) > 0 {
		if len(one.QueryTerms) > 16 {
			t.Fatal("too many independent query cues")
		}
		seenTerms := make(map[string]bool, len(one.QueryTerms))
		for _, term := range one.QueryTerms {
			if len(term) > 32 || term != updatesCueWord.FindString(term) || seenTerms[term] {
				t.Fatal("invalid independent query cue")
			}
			seenTerms[term] = true
		}
		detailed := updatesRankWithSpecificity(rows, documents, one.QueryTerms)
		slate, err := selectUpdatesSlate(ctx, detailed, 10)
		if err != nil {
			t.Fatal(err)
		}
		out.SpecificityCases = 1
		out.SpecificityRR10 = externalRankPlace(slate, target)
		if out.SpecificityRR10 > 0 {
			out.SpecificityHits = 1
		}
		if out.SpecificityRR10 > out.RulesRR10 {
			out.SpecificityWins = 1
		} else if out.SpecificityRR10 < out.RulesRR10 {
			out.SpecificityLosses = 1
		}
	}
	return out
}
