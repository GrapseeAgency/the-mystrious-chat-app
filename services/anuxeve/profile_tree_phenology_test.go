package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

func treeDemoDay(n int) treeClosedDay {
	// Invented schedule and grants. This is never called by a native client or real account.
	d := treeClosedDay{day: n, season: "spring", observed: true, input: profileTreeInput{Stories: 3, Messages: 2}}
	switch {
	case n <= 28: // build one young, well-formed support and both blades
	case n <= 38:
		d.season = "summer"
		d.input = profileTreeInput{}
	case n <= 42:
		d.season = "summer"
		d.observed = false
		d.input = profileTreeInput{Stories: 8, Friends: 8, Messages: 8}
	case n <= 76:
		d.season = "summer"
		d.input = profileTreeInput{}
		if n >= 60 && n <= 62 {
			d.observed = false
		}
	case n <= 90:
		d.season = "summer"
	case n <= 116:
		d.season = "autumn"
		d.input = profileTreeInput{}
		if n >= 100 && n <= 102 {
			d.observed = false
		}
	case n <= 146:
		d.season = "winter"
		d.input = profileTreeInput{}
	}
	return d
}

type phenologyDemoLeaf struct {
	Side        int              `json:"side"`
	Key         string           `json:"key,omitempty"`
	Stage       string           `json:"stage"`
	AreaQ       int              `json:"areaQ"`
	PigmentQ    int              `json:"pigmentQ"`
	CurlQ       int              `json:"curlQ"`
	ReleasedKey string           `json:"releasedKey,omitempty"`
	Cause       string           `json:"syntheticCause,omitempty"`
	Mount       profileTreeMount `json:"mount"`
}
type phenologyDemoFrame struct {
	Ancestors            []profileTreeWood   `json:"ancestors"`
	Day                  int                 `json:"day"`
	Season               string              `json:"season"`
	SyntheticObservation string              `json:"syntheticObservation"`
	SyntheticCare        string              `json:"syntheticCare"`
	Stem                 profileTreeWood     `json:"stem"`
	Space                profileTreeSpace    `json:"space"`
	Leaves               []phenologyDemoLeaf `json:"leaves"`
}

func TestProfileTreePhenologyLifecycles(t *testing.T) {
	k := bytes.Repeat([]byte{0x47}, 32)
	careNames := []string{"balanced", "sustained-low", "recovering"}
	stageNames := []string{"bare", "expanding", "expanded", "senescent", "separation-zone"}
	reasonNames := []string{"", "seasonal", "observed-prolonged-low"}
	const end = 168
	run := func(page int) (treePhenology, []phenologyDemoFrame) {
		t.Helper()
		v1 := profileTreeNew()
		var p treePhenology
		var frames []phenologyDemoFrame
		var oldWood []treeSupport
		var oldCare treeCareState
		seenRelease := map[string]bool{}
		seenCause := map[treeShiftReason]int{}
		for first := 1; first <= end; first += page {
			for n := first; n <= min(end, first+page-1); n++ {
				d := treeDemoDay(n)
				oldCare = p.care
				oldWood = append(oldWood[:0], p.wood...)
				if e := profileTreeApplyClosedDay(&v1, k, d); e != nil {
					t.Fatal(e)
				}
				if e := p.step(k, d, 1, v1); e != nil {
					t.Fatal(n, e)
				}
				if !d.observed && treeWarm(d.season) && (!reflect.DeepEqual(oldWood, p.wood) || p.care != oldCare || p.lowRun != 0 || p.goodRun != 0 || len(p.released) != 0) {
					t.Fatal("unknown warm day inferred private state", n)
				}
				if n == 38 && (p.lowRun != 10 || p.care != treeBalanced) {
					t.Fatal("premature low", p)
				}
				if n == 42 && p.lowRun != 0 {
					t.Fatal("outage stitched two quiet intervals")
				}
				if n == 53 && (p.lowRun != 11 || p.care != treeBalanced) {
					t.Fatal("partial observation counted as prolonged quiet")
				}
				if n == 54 && p.care != treeLow {
					t.Fatal("observed prolonged low not represented")
				}
				if n == 79 && p.care != treeRecovering || n == 83 && p.care != treeBalanced {
					t.Fatal("confirmed recovery wrong", n, p.care)
				}
				if n > 116 && n <= 146 && (p.care != treeBalanced || p.lowRun != 0) {
					t.Fatal("winter fabricated private inactivity")
				}
				for _, r := range p.released {
					id := treeLeafID(k, r.stem, r.side, r.cohort)
					if seenRelease[id] || oldWood[r.stem].leaves[r.side].stage != treeSeparation {
						t.Fatal("release without prior attached separation zone", r)
					}
					seenRelease[id] = true
					seenCause[r.reason]++
				}
				if len(p.wood) <= 1 {
					continue
				}
				w := v1.frame(profileTreeDigest(k, "owner-render"), nil, nil, true)
				f := phenologyDemoFrame{Day: n, Season: p.season, SyntheticObservation: "observed", SyntheticCare: careNames[p.care], Stem: w.Stems[1], Space: w.Space}
				if !d.observed {
					f.SyntheticObservation = "unobserved"
				}
				if v1.Stems[1].Parent != 0 || v1.Stems[1].Site != 0 {
					t.Fatal("fixture expected first terminal shoot")
				}
				f.Ancestors = []profileTreeWood{w.Stems[0]}
				// Stable support fraction/azimuth are computed from the same identified shoot and side as v1,
				// not copied from whichever v1 leaves happen to remain attached.
				bearing := int(profileTreeU(profileTreeDigest(k, "owner-render"), "phyllotaxis", v1.Stems[1].Parent, 0) % 1000)
				for side, b := range p.wood[1].leaves {
					m := profileTreeMount{.76 + .04*float64(side), float64((bearing+side*500)%1000) * 3.141592653589793 / 500}
					leaf := phenologyDemoLeaf{Side: side, Stage: stageNames[b.stage], AreaQ: b.area, PigmentQ: b.pigment, CurlQ: b.curl, Mount: m}
					for _, original := range w.Leaves {
						if original.Stem == f.Stem.Key && original.Side == side && original.Mount != m {
							t.Fatal("companion leaf mount drifted from shared v1 support")
						}
					}
					if b.stage != treeBare {
						leaf.Key = treeLeafID(k, 1, side, b.cohort)
						if seenRelease[leaf.Key] {
							t.Fatal("released leaf resurrected")
						}
					}
					for _, r := range p.released {
						if r.stem == 1 && r.side == side {
							leaf.ReleasedKey = treeLeafID(k, 1, side, r.cohort)
							leaf.Cause = reasonNames[r.reason]
						}
					}
					f.Leaves = append(f.Leaves, leaf)
				}
				frames = append(frames, f)
			}
		}
		if seenCause[treeBySeason] == 0 || seenCause[treeByProlongedLow] == 0 || p.care != treeBalanced || len(p.wood) < 3 {
			t.Fatal("incomplete seasonal/low/recovery fixture", seenCause)
		}
		return p, frames
	}
	p, frames := run(1)
	q, again := run(24)
	if !reflect.DeepEqual(p, q) || !reflect.DeepEqual(frames, again) {
		t.Fatal("paging changed biology")
	}
	var pairedSplit bool
	var stressDrops, seasonDrops int
	for _, f := range frames {
		a, b := f.Leaves[0], f.Leaves[1]
		if (a.ReleasedKey != "") != (b.ReleasedKey != "") {
			pairedSplit = true
		}
		for _, l := range f.Leaves {
			if l.Cause == "seasonal" {
				seasonDrops++
			}
			if l.Cause == "observed-prolonged-low" {
				stressDrops++
			}
		}
	}
	if !pairedSplit || stressDrops != 2 || seasonDrops != 2 || p.wood[1].leaves[0].cohort < 3 {
		t.Fatal("per-leaf progression missing", pairedSplit, stressDrops, seasonDrops, p.wood[1])
	}
	if out, err := json.Marshal(p); err != nil || string(out) != "{}" {
		t.Fatal("private vitality material serialized")
	}
	payload := struct {
		Contract string               `json:"contract"`
		Scope    string               `json:"scope"`
		Frames   []phenologyDemoFrame `json:"frames"`
	}{"synthetic-tree-phenology-v2", "Fictional schedule; organ mechanics only. Not an authenticated frame, calibrated water status, visitor payload or production signal.", frames}
	raw, err := json.MarshalIndent(payload, "", "  ")
	if err != nil {
		t.Fatal(err)
	}
	if dest := os.Getenv("TREE_FIXTURE_FRAME_JSON"); dest != "" {
		parent := filepath.Dir(dest)
		if parent != filepath.Dir(os.Getenv("TREE_FIXTURE_DATA")) || filepath.Base(dest) != "organ-frames.json" || filepath.Base(os.Getenv("TREE_FIXTURE_DATA")) != "pgdata" {
			t.Fatal("untrusted fixture output")
		}
		out, e := os.OpenFile(filepath.Join(parent, "synthetic-phenology-v2.json"), os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if e != nil {
			t.Fatal(e)
		}
		if _, e = out.Write(raw); e != nil {
			t.Fatal(e)
		}
		if e = out.Close(); e != nil {
			t.Fatal(e)
		}
	}
	t.Logf("168 sealed synthetic days; 2 per-leaf stress and 2 seasonal releases on the selected persistent shoot; new cohorts after recovery; daily and 24-day page replays identical; %d visual samples, fixture SHA256 %x", len(frames), sha256.Sum256(raw))
}
func TestProfileTreePhenologyEvidenceGuards(t *testing.T) {
	for _, r := range []struct {
		p, e, o int
		valid   bool
	}{{1, 1, 2, true}, {10, 739, 740, true}, {10, 740, 741, false}, {10, 11, 13, false}, {0, 3, 4, false}, {10, 8, 9, false}} {
		if treePhenologyClosedSpan(r.p, r.e, r.o) != r.valid {
			t.Fatal("unexpected bounded history policy", r)
		}
	}

	k := bytes.Repeat([]byte{0x8b}, 32)
	p := treePhenology{}
	w := profileTreeNew()
	d := treeClosedDay{day: 25, season: "summer", observed: true}
	if e := profileTreeApplyClosedDay(&w, k, d); e != nil {
		t.Fatal(e)
	}
	if e := p.step(k, d, 25, w); e != nil || p.lowRun != 0 {
		t.Fatal("partial enrollment date counted as a quiet day", e)
	}
	bad := d
	bad.day += 2
	if p.step(k, bad, 25, w) == nil || p.step(k, d, 25, w) == nil {
		t.Fatal("accepted duplicate or gapped day")
	}
	bad = d
	bad.day++
	bad.input.Friends = 9
	if p.step(k, bad, 25, w) == nil {
		t.Fatal("uncapped input accepted")
	}
	// Long absence cannot kill/reseed permanent wood; swiping or rich feedback is not a substitute source.
	for n := 26; n < 126; n++ {
		d.day = n
		if e := profileTreeApplyClosedDay(&w, k, d); e != nil {
			t.Fatal(e)
		}
		if e := p.step(k, d, 25, w); e != nil {
			t.Fatal(e)
		}
	}
	if len(p.wood) != 1 || p.wood[0].parent != -1 || p.care != treeLow {
		t.Fatal("inactivity destroyed a seedling")
	}
	if treeLeafID(k, 1, 0, 1) == treeLeafID(k, 1, 0, 2) || treeLeafID(k, 1, 0, 1) == treeLeafID(k, 1, 1, 1) {
		t.Fatal("cohort or side identity reused")
	}
	t.Log(fmt.Sprintf("day %d reached reversible low state with original, unreset root", p.day))
}
