package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"path/filepath"
	"testing"
)

// This file is absent from the production executable. Its exporter accepts neither a
// person, stream, session, database, real frame nor input path.
const motionStudyDays = 156
const motionStudyName = "juvenile-cycle-156-v1"

type motionStudyStem struct {
	ID          string     `json:"id"`
	Parent      string     `json:"parent,omitempty"`
	Site        int        `json:"site"`
	ParentAlong float64    `json:"parentAlong"`
	Direction   [3]float64 `json:"localDirection"`
	First       int        `json:"firstDay"`
	// length, base radius, tapered tip radius; actual v1 projected metres, NOT art.
	Samples [][3]float64 `json:"metres"`
}
type motionStudyBlade struct {
	ID          string           `json:"id"`
	Stem        string           `json:"stem"`
	Side        int              `json:"side"`
	Mount       profileTreeMount `json:"mount"`
	First       int              `json:"firstDay"`
	LastRelease int              `json:"releasedAtDay,omitempty"`
	// Actual private trial graphical parameters, not real area, pigment or water units.
	Samples [][3]int `json:"areaPigmentCurlQ"`
}
type motionSeason struct {
	From   int    `json:"fromDay"`
	Season string `json:"season"`
}
type treeMotionStudy struct {
	Format  string             `json:"format"`
	Fixture string             `json:"fixture"`
	Clock   string             `json:"clock"`
	Space   profileTreeSpace   `json:"space"`
	Last    int                `json:"lastDay"`
	Seasons []motionSeason     `json:"calendar"`
	Stems   []motionStudyStem  `json:"stems"`
	Blades  []motionStudyBlade `json:"leaves"`
}

func motionDay(n int) treeClosedDay {
	d := treeClosedDay{day: n, season: "spring", observed: true, input: profileTreeInput{Stories: 3, Messages: 2}}
	switch {
	case n <= 28:
	case n <= 88:
		d.season = "summer"
	case n <= 113:
		d.season = "autumn"
	case n <= 127:
		d.season = "winter"
	}
	if (n >= 29 && n <= 43) || (n >= 55 && n <= 74) || !treeWarm(d.season) {
		d.input = profileTreeInput{}
	}
	if n == 79 || n == 80 {
		d.observed = false
		d.input = profileTreeInput{}
	}
	return d
}

// With buds on opposite sides of a lateral shoot the v1 rest direction includes both
// lateral-side rotation and stable jitter. Looking only at the parent's bearing gives
// plausible but wrong mounts. Recover the actual discrete bearing from the issued
// unit direction (which stays defined even when v1 isn't drawing a leaf on this wood).
func motionMount(stem profileTreeWood, side int) profileTreeMount {
	a := math.Atan2(stem.Direction[2], stem.Direction[0])
	turn := (int(math.Round(a*500/math.Pi)) + 1000 + side*500) % 1000
	return profileTreeMount{Along: .76 + .04*float64(side), Azimuth: float64(turn) * math.Pi / 500}
}

func fixedTreeMotionStudy(t *testing.T) treeMotionStudy {
	t.Helper()
	key := bytes.Repeat([]byte{0x47}, 32)
	render := profileTreeDigest(key, "owner-render") // same convention, fixed fictional seed only
	leafID := func(stem, side, cohort int) string {
		return profileTreeKey(key, "synthetic-motion-v3-leaf", fmt.Sprint(stem), fmt.Sprint(side), fmt.Sprint(cohort))
	}
	w := profileTreeNew()
	p := treePhenology{leafModel: treeReversibleLeaves}
	result := treeMotionStudy{Format: "anuxeve.synthetic.organ-growth/1", Fixture: motionStudyName, Clock: "synthetic-model-day", Last: motionStudyDays}
	leafAt := map[string]int{}
	priorPresent := map[string]bool{}
	mountChecks, lateralMountChecks, recovered, seasonalReleases, otherReleases := 0, 0, 0, 0, 0
	for day := 0; day <= motionStudyDays; day++ {
		if day > 0 {
			d := motionDay(day)
			// Use the production day reducers. No fake copy of the growth or wilting algorithm.
			var e error
			if d.observed {
				e = w.advance(key, d.season, d.input)
			} else {
				e = w.advanceUnobserved(key, d.season)
			}
			if e != nil {
				t.Fatal(e)
			}
			if e = p.step(key, d, 1, w); e != nil {
				t.Fatal(day, e)
			}
		}
		f := w.frame(render, nil, nil, false)
		result.Space = f.Space
		if day == 0 || f.Season != result.Seasons[len(result.Seasons)-1].Season {
			result.Seasons = append(result.Seasons, motionSeason{day, f.Season})
		}
		if len(f.Flowers)+len(f.Birds)+len(f.Habitat) != 0 {
			t.Fatal("unexpected social input in closed fixture")
		}
		current := map[string]bool{}
		for i, s := range f.Stems {
			if i == len(result.Stems) {
				result.Stems = append(result.Stems, motionStudyStem{ID: s.Key, Parent: s.Parent, Site: s.Site, ParentAlong: s.Mount, Direction: s.Direction, First: day})
			}
			row := &result.Stems[i]
			if row.ID != s.Key || row.Parent != s.Parent || row.Site != s.Site || row.ParentAlong != s.Mount || row.Direction != s.Direction || row.First+len(row.Samples) != day {
				t.Fatal("persistent rest support changed or skipped")
			}
			row.Samples = append(row.Samples, [3]float64{s.LengthM, s.BaseM, s.TipM})
			if i == 0 {
				continue
			}
			for side, leaf := range p.wood[i].leaves {
				if leaf.stage == treeBare {
					continue
				}
				id := leafID(i, side, leaf.cohort)
				idx, seen := leafAt[id]
				m := motionMount(s, side)
				if !seen {
					idx = len(result.Blades)
					leafAt[id] = idx
					result.Blades = append(result.Blades, motionStudyBlade{ID: id, Stem: s.Key, Side: side, Mount: m, First: day})
				}
				b := &result.Blades[idx]
				if b.First+len(b.Samples) != day || b.LastRelease != 0 || b.Stem != s.Key || b.Side != side || b.Mount != m {
					t.Fatal("revived or reassigned leaf identity")
				}
				if seen && b.Samples[len(b.Samples)-1][2] > leaf.curl {
					recovered++
				}
				b.Samples = append(b.Samples, [3]int{leaf.area, leaf.pigment, leaf.curl})
				current[id] = true
			}
		}
		for _, v := range f.Leaves {
			found := false
			for _, s := range f.Stems {
				if s.Key == v.Stem {
					if motionMount(s, v.Side) != v.Mount {
						t.Fatal("companion mount differs from real v1 projection", day, s.Site, v.Side)
					}
					found = true
					mountChecks++
					if s.Site > 0 {
						lateralMountChecks++
					}
					break
				}
			}
			if !found {
				t.Fatal("source leaf unmounted")
			}
		}
		confirmed := map[string]bool{}
		for _, release := range p.released {
			id := leafID(release.stem, release.side, release.cohort)
			idx, ok := leafAt[id]
			if !ok || !priorPresent[id] || current[id] || confirmed[id] || release.day != day {
				t.Fatal("release had no previously attached matching cohort")
			}
			b := &result.Blades[idx]
			if b.LastRelease != 0 || b.First+len(b.Samples) != day {
				t.Fatal("mis-timed separation")
			}
			b.LastRelease = day
			confirmed[id] = true
			if release.reason == treeBySeason {
				seasonalReleases++
			} else if release.reason == treeByProlongedLow {
				otherReleases++
			} else {
				t.Fatal("unknown release cause")
			}
			// Only confirmed DATE is exported. Neither cause nor care/observation is in the carrier.
		}
		for id := range priorPresent {
			if !current[id] && !confirmed[id] {
				t.Fatal("missing is not a biological release")
			}
		}
		if day == 127 && len(current) != 0 {
			t.Fatal("normal winter did not reach leafless persistent wood")
		}
		priorPresent = current
	}
	if len(result.Stems) > profileTreeMaxWood || len(result.Stems) < 20 || len(result.Blades) > 2048 || len(priorPresent) < 20 || recovered == 0 || seasonalReleases == 0 || otherReleases == 0 || lateralMountChecks == 0 {
		t.Fatal("incomplete fixture", len(result.Stems), len(result.Blades), len(priorPresent), recovered, seasonalReleases, otherReleases, lateralMountChecks)
	}
	t.Logf("full fictional replay %d days: %d persistent woody supports, %d separate leaf lifetimes, %d final attached, %d original-leaf uncurl steps, %d explicit releases, %d live-contract leaf mount matches (%d lateral)", motionStudyDays, len(result.Stems), len(result.Blades), len(priorPresent), recovered, seasonalReleases+otherReleases, mountChecks, lateralMountChecks)
	return result
}

func TestProfileTreeGrowthMotionStudy(t *testing.T) {
	data, err := json.Marshal(fixedTreeMotionStudy(t))
	if err != nil {
		t.Fatal(err)
	}
	if len(data) > 2<<20 {
		t.Fatal("unexpected fixture budget")
	}
	if out := os.Getenv("ANUXEVE_SYNTHETIC_MOTION_OUT"); out != "" {
		// Only this test binary writes the deterministic fake data. No overwrite or symlink-follow.
		if filepath.Base(out) != "juvenile-cycle-156-v1.json" {
			t.Fatal("unexpected fixture output name")
		}
		f, e := os.OpenFile(out, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
		if e != nil {
			t.Fatal(e)
		}
		if _, e = f.Write(data); e != nil {
			f.Close()
			t.Fatal(e)
		}
		if e = f.Close(); e != nil {
			t.Fatal(e)
		}
	}
	t.Logf("geometry-only source SHA256 %x (%d bytes)", sha256.Sum256(data), len(data))
}
