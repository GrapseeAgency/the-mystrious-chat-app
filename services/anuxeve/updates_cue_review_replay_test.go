package main

import (
	"bufio"
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"math"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strings"
	"testing"
	"unicode/utf8"
)

const cueReplayLimit = 30_000_000

var cueReplayID = regexp.MustCompile(`^[a-zA-Z0-9_-]{1,96}$`)
var cueReplayCommit = regexp.MustCompile(`^[0-9a-f]{40}$`)
var cueReplayLanguage = regexp.MustCompile(`^[a-z]{2,8}$`)
var cueReplayTerm = regexp.MustCompile(`^[a-z][a-z0-9]{3,31}$`)

type cueReplayPost struct {
	ID                string   `json:"id"`
	Author            string   `json:"author"`
	Sequence          int64    `json:"sequence"`
	RuleScore         *float64 `json:"rule_score"`
	Topics            []string `json:"topics"`
	Emerging          bool     `json:"emerging"`
	PreferredLanguage string   `json:"preferred_language,omitempty"`
	FollowingSource   *bool    `json:"following_source,omitempty"`
	LanguageMatch     bool     `json:"language_match"`
	ExposureUnits     int      `json:"exposure_units"`
	Text              string   `json:"text"`
	Attribution       string   `json:"attribution"`
}

type cueReplayCase struct {
	ID           string          `json:"request_id"`
	Unit         string          `json:"evaluation_unit"`
	Cohort       string          `json:"cohort"`
	Intent       string          `json:"intent"`
	Source       string          `json:"source_class"`
	Check        bool            `json:"is_control"`
	Variant      string          `json:"candidate_version"`
	ColdEligible *bool           `json:"cold_start_eligible,omitempty"`
	Cues         []string        `json:"terms"`
	UnicodeCues  []string        `json:"unicode_terms"`
	Pool         []cueReplayPost `json:"pool"`
}

type cueReplayCard struct {
	Text        string `json:"text"`
	Attribution string `json:"attribution"`
}

func cueReplayText(s string, limit int) bool {
	return utf8.ValidString(s) && strings.TrimSpace(s) != "" && utf8.RuneCountInString(s) <= limit &&
		strings.IndexFunc(s, func(r rune) bool { return r < 32 && r != '\n' && r != '\t' || r >= 127 && r < 160 }) < 0
}

func cueReplayRank(ctx context.Context, row cueReplayCase) (map[string]any, map[string]any, error) {
	variant := row.Variant
	if variant == "" {
		variant = updatesCueSpecificityV1
	}
	if variant != updatesCueSpecificityV1 && variant != updatesCueGuardedV2 && variant != updatesCueUnicodeV3 && variant != updatesColdStartV1 && variant != updatesCombinedV1 {
		return nil, nil, errors.New("unrecognized offline candidate version")
	}
	isCold := variant == updatesColdStartV1
	if variant == updatesCombinedV1 {
		// Only old diagnostic cases infer behavior from an audience label.
		isCold = row.Cohort == "new-reader"
		if row.ColdEligible != nil {
			isCold = *row.ColdEligible
		}
	} else if row.ColdEligible != nil {
		return nil, nil, errors.New("cold-start eligibility only applies to combined replay")
	}
	if isCold && (len(row.Cues) != 0 || len(row.UnicodeCues) != 0 ||
		(variant == updatesColdStartV1 && row.Cohort != "new-reader")) {
		return nil, nil, errors.New("cold-start replay cannot carry cue terms")
	}
	if len(row.UnicodeCues) > updatesUnicodeAliasRead || (len(row.UnicodeCues) > 0 && variant != updatesCueUnicodeV3 && variant != updatesCombinedV1) {
		return nil, nil, errors.New("Unicode aliases require the Unicode variant and must fit its budget")
	}
	if !cueReplayID.MatchString(row.ID) || !cueReplayID.MatchString(row.Unit) ||
		!slices.Contains([]string{"new-reader", "following-heavy", "topic-led", "sparse-topic", "mixed-interests"}, row.Cohort) ||
		!slices.Contains([]string{"licensed-public", "fictional-review"}, row.Source) ||
		!cueReplayText(row.Intent, 600) || len(row.Pool) == 0 || len(row.Pool) > 300 || len(row.Cues) > 3 {
		return nil, nil, errors.New("invalid review scenario")
	}
	slices.Sort(row.Cues)
	for i, term := range row.Cues {
		if !cueReplayTerm.MatchString(term) || i > 0 && row.Cues[i-1] == term {
			return nil, nil, errors.New("invalid cue terms")
		}
	}
	pool := make([]updatesCandidate, 0, len(row.Pool))
	ids := make([]string, 0, len(row.Pool))
	sequences := make(map[int64]bool, len(row.Pool))
	cards := make(map[string]cueReplayCard, len(row.Pool))
	exposure := make(map[string]int)
	preferred := make(map[string]string)
	for _, p := range row.Pool {
		if !cueReplayID.MatchString(p.ID) || !cueReplayID.MatchString(p.Author) || p.RuleScore == nil ||
			math.Abs(*p.RuleScore) > 10000 || math.IsNaN(*p.RuleScore) || p.Sequence <= 0 ||
			sequences[p.Sequence] || cards[p.ID].Text != "" ||
			!cueReplayText(p.Text, 1800) || !cueReplayText(p.Attribution, 400) || len(p.Topics) > 12 {
			return nil, nil, errors.New("invalid replay candidate")
		}
		if p.ExposureUnits < 0 || p.ExposureUnits > updatesExposureMaxUnits ||
			(p.ExposureUnits != 0 && variant != updatesCombinedV1) {
			return nil, nil, errors.New("invalid combined replay exposure units")
		}
		if p.PreferredLanguage != "" && (!p.LanguageMatch || variant != updatesCombinedV1 || !cueReplayLanguage.MatchString(p.PreferredLanguage)) {
			return nil, nil, errors.New("invalid preferred base language in combined replay")
		}
		if variant == updatesCombinedV1 && row.Source == "licensed-public" && p.LanguageMatch && p.PreferredLanguage == "" {
			return nil, nil, errors.New("approved combined review requires the preferred base language for each matching post")
		}
		preferred[p.ID] = p.PreferredLanguage
		if p.FollowingSource != nil && (variant != updatesCombinedV1 || isCold && *p.FollowingSource) {
			return nil, nil, errors.New("following source conflicts with the replay path")
		}
		if p.ExposureUnits > 0 {
			exposure[p.ID] = p.ExposureUnits
		}
		for _, topic := range p.Topics {
			if !cueReplayID.MatchString(topic) {
				return nil, nil, errors.New("invalid replay topic")
			}
		}
		sequences[p.Sequence] = true
		cards[p.ID] = cueReplayCard{p.Text, p.Attribution}
		ids = append(ids, p.ID)
		candidate := updatesCandidate{id: p.ID, author: p.Author, actor: p.Author,
			canonical: p.ID, seq: p.Sequence, topics: p.Topics, emerging: p.Emerging, score: *p.RuleScore}
		if p.FollowingSource != nil && *p.FollowingSource {
			candidate.originMask = updatesFollowingOriginMask
		}
		if (variant == updatesColdStartV1 || variant == updatesCombinedV1) && p.LanguageMatch {
			candidate.features = []float64{0, 0, 0, 0, 1}
		}
		pool = append(pool, candidate)
	}
	baseline, err := selectUpdatesSlate(ctx, pool, updatesRankShadowDepth)
	if err != nil {
		return nil, nil, err
	}
	if isCold && row.ColdEligible != nil && len(baseline) < updatesColdStartViewport {
		return nil, nil, errors.New("cold-start eligibility needs at least five baseline posts")
	}
	other := baseline
	if !row.Check && variant == updatesColdStartV1 {
		other, _, _ = updatesColdStartSlate(baseline, pool)
	} else if !row.Check {
		// Match shadow's bounded public-text hydration. The fixture represents
		// public originals only. It does not reconstruct retrieval or privacy
		// from data outside a disposable, approved candidate manifest.
		sort.SliceStable(pool, func(i, j int) bool {
			if pool[i].score != pool[j].score {
				return pool[i].score > pool[j].score
			}
			return pool[i].seq > pool[j].seq
		})
		docs := make(map[string]string)
		if variant == updatesCombinedV1 {
			allowed := updatesExposurePool(baseline, pool)
			boundedExposure := make(map[string]int)
			eligible := make(map[string]string, len(allowed))
			for _, id := range allowed {
				eligible[id] = preferred[id]
				if !isCold {
					body := []rune(cards[id].Text)
					docs[id] = string(body[:min(len(body), 1500)])
				}
				if exposure[id] > 0 {
					boundedExposure[id] = exposure[id]
				}
			}
			input := updatesCombinedInput{
				Cold: isCold, Exposure: boundedExposure, Eligible: eligible, Cues: updatesCueInput{
					Terms: row.Cues, UnicodeTerms: row.UnicodeCues, Documents: docs,
				},
			}
			out, e := updatesCombinedSlate(ctx, baseline, input.verifiedRows(baseline, pool), input)
			if e != nil {
				return nil, nil, e
			}
			other = out.ids
		} else {
			for _, p := range pool[:min(len(pool), updatesCueDocumentLimit)] {
				body := []rune(cards[p.id].Text)
				docs[p.id] = string(body[:min(len(body), 1500)])
			}
			var ranked []updatesCandidate
			switch variant {
			case updatesCueUnicodeV3:
				ranked = updatesRankWithUnicodeCues(pool, updatesCueInput{Terms: row.Cues, UnicodeTerms: row.UnicodeCues, Documents: docs})
			case updatesCueGuardedV2:
				ranked = updatesRankWithGuardedCues(pool, docs, row.Cues)
			default:
				ranked = updatesRankWithSpecificity(pool, docs, row.Cues)
			}
			other, err = selectUpdatesSlate(ctx, ranked, updatesRankShadowDepth)
			if err != nil {
				return nil, nil, err
			}
		}
	}
	shown := make(map[string]cueReplayCard)
	for _, ranking := range [][]string{baseline, other} {
		for _, id := range ranking {
			shown[id] = cards[id]
		}
	}
	material := map[string]any{"request_id": row.ID, "evaluation_unit": row.Unit, "cohort": row.Cohort,
		"intent": row.Intent, "source_class": row.Source, "is_control": row.Check, "cards": shown}
	capture := map[string]any{"request_id": row.ID, "pair": map[string]any{"schema": "updates-cue-review-pair-v1",
		"baseline":  updatesCapturedArm{Version: updatesRichVersion(false), Candidates: ids, Ranking: baseline},
		"candidate": updatesCapturedArm{Version: variant, Candidates: ids, Ranking: other}}}
	return material, capture, nil
}

func renderCueReviewReplay(ctx context.Context, raw []byte) ([]byte, []byte, error) {
	return renderCueReviewReplayAt(ctx, raw, "")
}

func renderCueReviewReplayAt(ctx context.Context, raw []byte, commit string) ([]byte, []byte, error) {
	if commit != "" && !cueReplayCommit.MatchString(commit) {
		return nil, nil, errors.New("invalid replay source commit")
	}
	if len(raw) == 0 || len(raw) > cueReplayLimit || !utf8.Valid(raw) {
		return nil, nil, errors.New("invalid replay manifest size or encoding")
	}
	var material, capture bytes.Buffer
	manifest := bufio.NewScanner(bytes.NewReader(raw))
	manifest.Buffer(make([]byte, 64*1024), 2*1024*1024)
	seen := make(map[string]bool)
	for manifest.Scan() {
		if len(seen) >= 80 {
			return nil, nil, errors.New("too many replay scenarios")
		}
		dec := json.NewDecoder(bytes.NewReader(manifest.Bytes()))
		dec.DisallowUnknownFields()
		var row cueReplayCase
		if dec.Decode(&row) != nil || dec.Decode(new(any)) != io.EOF || seen[row.ID] {
			return nil, nil, fmt.Errorf("invalid or repeated replay scenario at row %d", len(seen)+1)
		}
		if commit != "" && row.Variant == updatesCombinedV1 {
			if row.ColdEligible == nil {
				return nil, nil, fmt.Errorf("row %d: bound combined replay needs explicit cold-start eligibility", len(seen)+1)
			}
			for _, post := range row.Pool {
				if post.FollowingSource == nil {
					return nil, nil, fmt.Errorf("row %d: bound combined replay needs explicit following-source status", len(seen)+1)
				}
				if post.LanguageMatch && post.PreferredLanguage == "" {
					return nil, nil, fmt.Errorf("row %d: bound combined replay needs explicit preferred base languages", len(seen)+1)
				}
			}
		}
		m, c, err := cueReplayRank(ctx, row)
		if err != nil {
			return nil, nil, fmt.Errorf("row %d: %w", len(seen)+1, err)
		}
		if commit != "" {
			c["pair"].(map[string]any)["sourceCommit"] = commit
		} else if row.Variant == updatesCombinedV1 {
			m["fixture_only"] = true
		}
		seen[row.ID] = true
		if err := json.NewEncoder(&material).Encode(m); err != nil {
			return nil, nil, err
		}
		if err := json.NewEncoder(&capture).Encode(c); err != nil {
			return nil, nil, err
		}
	}
	if err := manifest.Err(); err != nil {
		return nil, nil, err
	}
	if len(seen) == 0 || material.Len() > cueReplayLimit || capture.Len() > cueReplayLimit {
		return nil, nil, errors.New("invalid replay output size")
	}
	return material.Bytes(), capture.Bytes(), nil
}

// Test-only, and performs no network or database access. Pin the externally
// approved input before generating the blind packet; not a production export.
func TestUpdatesCueReviewReplay(t *testing.T) {
	input := os.Getenv("ANUXEVE_CUE_REPLAY_MANIFEST")
	if input == "" {
		t.Skip("no approved offline manifest supplied")
	}
	f, err := os.Open(input)
	if err != nil {
		t.Fatal("cannot read replay manifest")
	}
	defer f.Close()
	raw, err := io.ReadAll(io.LimitReader(f, cueReplayLimit+1))
	hash := sha256.Sum256(raw)
	if err != nil || hex.EncodeToString(hash[:]) != os.Getenv("ANUXEVE_CUE_REPLAY_SHA256") {
		t.Fatal("approved manifest checksum mismatch")
	}
	commit := os.Getenv("ANUXEVE_CUE_REPLAY_SOURCE_COMMIT")
	if commit != "" {
		head, gitErr := exec.Command("git", "rev-parse", "HEAD").Output()
		dirty, statusErr := exec.Command("git", "status", "--porcelain", "--untracked-files=normal").Output()
		if !cueReplayCommit.MatchString(commit) || gitErr != nil || statusErr != nil ||
			strings.TrimSpace(string(head)) != commit || len(dirty) != 0 {
			t.Fatal("bound replay needs the exact clean source checkout")
		}
	}
	material, captures, err := renderCueReviewReplayAt(context.Background(), raw, commit)
	if err != nil {
		t.Fatal(err)
	}
	output := os.Getenv("ANUXEVE_CUE_REPLAY_OUTPUT")
	if output == "" || os.Mkdir(output, 0700) != nil {
		t.Fatal("replay output must be a new directory")
	}
	ok := false
	defer func() {
		if !ok {
			_ = os.Remove(filepath.Join(output, "material.jsonl"))
			_ = os.Remove(filepath.Join(output, "captures.jsonl"))
			_ = os.Remove(output)
		}
	}()
	for name, content := range map[string][]byte{"material.jsonl": material, "captures.jsonl": captures} {
		if err := os.WriteFile(filepath.Join(output, name), content, 0600); err != nil {
			t.Fatal("cannot write private replay files")
		}
	}
	ok = true
}

func TestCueReviewReplayRankAndControls(t *testing.T) {
	strong, weak := 5.0, 1.0
	row := cueReplayCase{ID: "case1", Unit: "unit1", Cohort: "topic-led", Intent: "Find novels.",
		Source: "fictional-review", Cues: []string{"novel"}, Pool: []cueReplayPost{
			{ID: "post1", Author: "one", Sequence: 1, RuleScore: &strong, Text: "A day in the park.", Attribution: "Fictional"},
			{ID: "post2", Author: "two", Sequence: 2, RuleScore: &weak, Text: "An excellent novel to start.", Attribution: "Fictional"},
		}}
	raw, _ := json.Marshal(row)
	_, data, err := renderCueReviewReplay(context.Background(), raw)
	if err != nil {
		t.Fatal(err)
	}
	var cap struct {
		Pair struct{ Baseline, Candidate updatesCapturedArm }
	}
	if err := json.Unmarshal(data, &cap); err != nil || !slices.Equal(cap.Pair.Baseline.Ranking, []string{"post1", "post2"}) ||
		!slices.Equal(cap.Pair.Candidate.Ranking, []string{"post2", "post1"}) ||
		!slices.Equal(cap.Pair.Baseline.Candidates, cap.Pair.Candidate.Candidates) {
		t.Fatal("expected real paired ordering on identical pool")
	}
	commit := strings.Repeat("a", 40)
	_, bound, err := renderCueReviewReplayAt(context.Background(), raw, commit)
	if err != nil || !bytes.Contains(bound, []byte(`"sourceCommit":"`+commit+`"`)) ||
		bytes.Contains(data, []byte("sourceCommit")) {
		t.Fatal("replay did not separate pinned provenance from diagnostics")
	}
	duplicate := append(append(append([]byte(nil), raw...), '\n'), raw...)
	if _, _, err := renderCueReviewReplay(context.Background(), duplicate); err == nil {
		t.Fatal("duplicate scenario was accepted")
	}
	row.Variant = updatesCueGuardedV2
	raw, _ = json.Marshal(row)
	_, data, err = renderCueReviewReplay(context.Background(), raw)
	if err != nil || json.Unmarshal(data, &cap) != nil || cap.Pair.Candidate.Version != updatesCueGuardedV2 ||
		!slices.Equal(cap.Pair.Baseline.Ranking, cap.Pair.Candidate.Ranking) {
		t.Fatal("the guarded arm must keep a four-point prior ahead of one cue")
	}
	row.Variant = "unknown-experiment"
	raw, _ = json.Marshal(row)
	if _, _, err := renderCueReviewReplay(context.Background(), raw); err == nil {
		t.Fatal("unknown rank version was accepted")
	}
	row.Variant = updatesCueUnicodeV3
	row.UnicodeCues = []string{"写真"}
	row.Pool[1].Text = "夜の写真を見ました"
	closeScore := 4.0
	row.Pool[1].RuleScore = &closeScore
	raw, _ = json.Marshal(row)
	_, data, err = renderCueReviewReplay(context.Background(), raw)
	if err != nil || json.Unmarshal(data, &cap) != nil || cap.Pair.Candidate.Version != updatesCueUnicodeV3 ||
		!slices.Equal(cap.Pair.Candidate.Ranking, []string{"post2", "post1"}) {
		t.Fatal("offline Unicode variant did not reorder the same approved candidates")
	}
	row.Variant = updatesCueSpecificityV1
	raw, _ = json.Marshal(row)
	if _, _, err := renderCueReviewReplay(context.Background(), raw); err == nil {
		t.Fatal("legacy candidate should not silently ignore specified Unicode aliases")
	}
	row.UnicodeCues = nil
	row.Variant = ""
	row.Check = true
	raw, _ = json.Marshal(row)
	_, data, err = renderCueReviewReplay(context.Background(), raw)
	if err != nil || json.Unmarshal(data, &cap) != nil || !slices.Equal(cap.Pair.Baseline.Ranking, cap.Pair.Candidate.Ranking) {
		t.Fatal("designated controls must be identical")
	}
	row.Pool[1].ID = row.Pool[0].ID
	if _, _, err := cueReplayRank(context.Background(), row); err == nil {
		t.Fatal("duplicate post was accepted")
	}
}

func TestCombinedReplayUsesEligibilityNotReaderLabel(t *testing.T) {
	ctx := context.Background()
	revision := strings.Repeat("a", 40)
	onboarded := false
	ordinary, topical := 6.0, 5.5
	row := cueReplayCase{ID: "onboarded", Unit: "case1", Cohort: "new-reader", Intent: "Find a cafe example.",
		Source: "fictional-review", Variant: updatesCombinedV1, UnicodeCues: []string{"café"},
		Pool: []cueReplayPost{
			{ID: "a", Author: "author1", Sequence: 2, RuleScore: &ordinary, LanguageMatch: true, PreferredLanguage: "es", Text: "Una nota.", Attribution: "Sandbox"},
			{ID: "b", Author: "author2", Sequence: 1, RuleScore: &topical, LanguageMatch: true, PreferredLanguage: "es", Text: "Un café nuevo.", Attribution: "Sandbox"},
		},
	}
	marshal := func() []byte {
		data, err := json.Marshal(row)
		if err != nil {
			t.Fatal(err)
		}
		return data
	}
	if _, _, err := renderCueReviewReplayAt(ctx, marshal(), revision); err == nil || !strings.Contains(err.Error(), "explicit cold-start eligibility") {
		t.Fatalf("bound replay guessed eligibility from the cohort: %v", err)
	}
	row.ColdEligible = &onboarded
	if _, _, err := renderCueReviewReplayAt(ctx, marshal(), revision); err == nil || !strings.Contains(err.Error(), "explicit following-source status") {
		t.Fatal("bound replay assumed a post was not from a followed account")
	}
	for i := range row.Pool {
		row.Pool[i].FollowingSource = &onboarded
	}
	material, raw, err := renderCueReviewReplayAt(ctx, marshal(), revision)
	var captured struct {
		Pair struct{ Baseline, Candidate updatesCapturedArm }
	}
	if err != nil || json.Unmarshal(raw, &captured) != nil || !slices.Equal(captured.Pair.Baseline.Ranking, []string{"a", "b"}) ||
		!slices.Equal(captured.Pair.Candidate.Ranking, []string{"b", "a"}) || bytes.Contains(material, []byte("fixture_only")) {
		t.Fatalf("onboarded new reader's cues were lost: %s %v", raw, err)
	}
	material, _, err = renderCueReviewReplay(ctx, marshal())
	if err != nil || !bytes.Contains(material, []byte(`"fixture_only":true`)) {
		t.Fatal("unbound combined material was not marked diagnostic")
	}
	row.Pool[0].PreferredLanguage = ""
	if _, _, err := renderCueReviewReplayAt(ctx, marshal(), revision); err == nil || !strings.Contains(err.Error(), "preferred base languages") {
		t.Fatal("bound fictional case silently bypassed the preferred-language guard")
	}
	row.Pool[0].PreferredLanguage = "es"
	cold := true
	row.ColdEligible = &cold
	if _, _, err := renderCueReviewReplayAt(ctx, marshal(), revision); err == nil || !strings.Contains(err.Error(), "cannot carry cue terms") {
		t.Fatal("cold reader accepted explicit cue terms")
	}
	row.UnicodeCues = nil
	if _, _, err := renderCueReviewReplayAt(ctx, marshal(), revision); err == nil || !strings.Contains(err.Error(), "five baseline posts") {
		t.Fatal("an undersized feed entered the cold cohort")
	}
}
