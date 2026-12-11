package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"path/filepath"
	"sort"
	"testing"
)

func mbLightEligible(p *mbTrial, b mbBud, day int) bool {
	s := p.w.Stems[b.parent]
	age := day - s.Born
	return b.bound < 0 && b.formed < day && s.Opened&(1<<b.site) == 0 && (b.site == 0 && age >= 2 || b.site > 0 && age >= 8 && s.Order < 6) && p.wood[b.parent].length >= .003
}

type mbSite struct{ x, z, y, r, theta float64 }

func mbSiteOf(z mbV) mbSite {
	return mbSite{z[0], z[2], z[1], math.Hypot(z[0], z[2]), math.Atan2(z[2], z[0])}
}
func mbCover(p *mbTrial) ([]mbSite, float64) {
	sites := make([]mbSite, 0, len(p.wood))
	height := 0.
	for i, a := range p.wood {
		height = math.Max(height, math.Max(a.base[1], a.end[1]))
		if i == 0 || a.length <= .002 {
			continue
		}
		sites = append(sites, mbSiteOf(mbAdd(a.base, a.axis, .78*a.length)))
	}
	return sites, height
}

// Allocate an existing opportunity to a reachable, underoccupied light volume, rather
// than globally rewarding a currently long whip. A virtual short look from a presented
// bud is a design query (not the actual dimension of a future child and not measured light).
// All candidate scores depend solely on existing/source-day geometry. There are no
// preassigned uniform angle sectors or target branch counts in this selection rule.
func mbSpacePreference(p *mbTrial, d treeClosedDay) mbChoice    { return mbSpaceDecision(p, d, false) }
func mbRamifiedPreference(p *mbTrial, d treeClosedDay) mbChoice { return mbSpaceDecision(p, d, true) }
func mbSpaceDecision(p *mbTrial, d treeClosedDay, ramify bool) mbChoice {
	none := mbChoice{-1, -1, false}
	if !d.observed || !treeWarm(d.season) || d.day%3 != 0 || d.day%15 == 0 {
		return none
	}
	sites, h := mbCover(p)
	if len(sites) < 2 {
		return none
	}
	rGoal := .035 + .42*h
	spread := .045 + .12*h
	best := -1e20
	chosen := none
	for _, b := range p.buds {
		if !mbLightEligible(p, b, d.day) {
			continue
		}
		a := p.wood[b.parent]
		axis := mbRotate(a.q, b.dir)
		if axis[1] < -.33 {
			continue
		}
		anchor := mbAdd(a.base, a.axis, a.length*b.along)
		probe := mbSiteOf(mbAdd(anchor, axis, .065))
		if probe.y < .035 || probe.r < .012 {
			continue
		}
		coverage, local := 0., 0.
		for _, s := range sites {
			near := (probe.x-s.x)*(probe.x-s.x) + (probe.z-s.z)*(probe.z-s.z) + .42*(probe.y-s.y)*(probe.y-s.y)
			if near < spread*spread*10 {
				local += math.Exp(-near / (2 * spread * spread))
			}
			if s.r > .006 {
				w := math.Max(0, math.Cos(probe.theta-s.theta))
				cov := math.Min(1.2, s.r/rGoal)
				coverage += cov * cov * w * w * w * w
			}
		}
		outer := probe.r / rGoal
		// Saturate (and eventually discourage) extra reach: the previous trial's merit
		// remained positively proportional to the longest arm, despite its sector penalty.
		outward := math.Min(outer, 1.) - .95*math.Max(0, outer-1.)
		distGain := (probe.r - math.Hypot(anchor[0], anchor[2])) / .065
		merit := 1.15*outward + .18*distGain - .72*math.Log1p(local) - 1.22*math.Log1p(coverage) + .06*axis[1]
		if b.site > 0 {
			merit += .155
		}
		if ramify {
			mask := p.w.Stems[b.parent].Opened
			children := 0
			for x := 0; x < 3; x++ {
				if mask&(1<<x) != 0 {
					children++
				}
			}
			// Prefer a genuinely new branch on a previously extending shoot, not chains
			// of entirely unforked pipes. Do not displace the separate apical opportunity.
			if children == 1 {
				merit += .72
			} else if children == 2 {
				merit += .23
			}
		}
		if merit > best {
			best = merit
			chosen = mbChoice{b.parent, b.site, false}
		}
	}
	return chosen
}

type mbOccupied struct {
	Height, Span, MeanRad, R50, R75, HullM2, CircularR                                     float64
	LeafN, Inside30, Outside50, OuterOctants, OuterRotatedOctants, Supports, AncestorForks int
	Octants, Tilted                                                                        [8]int
}

func mbHull(a []mbSite) float64 {
	if len(a) < 3 {
		return 0
	}
	b := append([]mbSite(nil), a...)
	sort.Slice(b, func(i, j int) bool {
		if b[i].x == b[j].x {
			return b[i].z < b[j].z
		}
		return b[i].x < b[j].x
	})
	turn := func(a, b, c mbSite) float64 { return (b.x-a.x)*(c.z-a.z) - (b.z-a.z)*(c.x-a.x) }
	chain := []mbSite{}
	for _, v := range b {
		for len(chain) >= 2 && turn(chain[len(chain)-2], chain[len(chain)-1], v) <= 0 {
			chain = chain[:len(chain)-1]
		}
		chain = append(chain, v)
	}
	base := len(chain)
	for i := len(b) - 2; i >= 0; i-- {
		v := b[i]
		for len(chain) > base && turn(chain[len(chain)-2], chain[len(chain)-1], v) <= 0 {
			chain = chain[:len(chain)-1]
		}
		chain = append(chain, v)
	}
	area := 0.
	for i := 1; i < len(chain); i++ {
		area += chain[i-1].x*chain[i].z - chain[i].x*chain[i-1].z
	}
	return math.Abs(area) / 2
}
func mbOccupiedByLeaves(p *mbTrial) mbOccupied {
	h, w, _, _ := p.dim()
	m := mbOccupied{Height: h, Span: w, Supports: len(p.wood)}
	sites := []mbSite{}
	rads := []float64{}
	sumx, sumz, sumw := 0., 0., 0.
	for _, st := range p.w.Stems {
		if st.Opened == 3 || st.Opened == 5 || st.Opened == 6 || st.Opened == 7 {
			m.AncestorForks++
		}
	}
	for _, b := range p.buds {
		if b.bound < 0 {
			continue
		}
		z := p.wood[b.bound]
		s := p.sample(b)
		for _, l := range s.Leaf {
			if l.Display <= 0 {
				continue
			}
			v := mbSiteOf(mbAdd(z.base, z.axis, z.length*l.Mount))
			sites = append(sites, v)
			rads = append(rads, v.r)
			m.MeanRad += v.r
			m.LeafN++
			if v.r < .30 {
				m.Inside30++
			}
			if v.r > .50 {
				m.Outside50++
				k := (8 + int(math.Floor(v.theta*4/math.Pi))) % 8
				m.Octants[k]++
				alt := (8 + int(math.Floor((v.theta+math.Pi/8)*4/math.Pi))) % 8
				m.Tilted[alt]++
			}
			sumx += v.x
			sumz += v.z
			sumw += v.r
		}
	}
	if m.LeafN > 0 {
		m.MeanRad /= float64(m.LeafN)
		sort.Float64s(rads)
		m.R50 = rads[(len(rads)-1)/2]
		m.R75 = rads[(len(rads)-1)*3/4]
		m.HullM2 = mbHull(sites)
		m.CircularR = math.Hypot(sumx, sumz) / sumw
	}
	for i, q := range m.Octants {
		if q >= 2 {
			m.OuterOctants++
		}
		if m.Tilted[i] >= 2 {
			m.OuterRotatedOctants++
		}
	}
	return m
}
func TestPrivateMapleCrowdPilot(t *testing.T) {
	k := bytes.Repeat([]byte{0x47}, 32)
	base, _ := newMBTrial(k, true)
	base.spread = true
	p, _ := newMBTrial(k, true)
	p.extraProspect = mbSpacePreference
	q, _ := newMBTrial(k, true)
	q.extraProspect = mbRamifiedPreference
	for d := 1; d <= 720; d++ {
		x := mbStudyDay(d)
		if e := q.step(x); e != nil {
			t.Fatal(e)
		}
		if err := p.step(x); err != nil {
			t.Fatal(err)
		}
		if err := base.step(x); err != nil {
			t.Fatal(err)
		}
		if len(p.wood) != len(base.wood) || p.w.Vitality != base.w.Vitality || p.w.Reserve != base.w.Reserve {
			t.Fatal("budget changed", d)
		}
	}
	t.Log("old", fmt.Sprintf("%+v", mbOccupiedByLeaves(base)))
	t.Log("ramified", fmt.Sprintf("%+v", mbOccupiedByLeaves(q)))
	t.Log("trial", fmt.Sprintf("%+v", mbOccupiedByLeaves(p)), "accepted", p.extraCount)
}

func TestPrivateMapleRamifiedOutput(t *testing.T) {
	mbWriteTreatment(t, false, mbRamifiedPreference, "maple-bud-ramified-720-v1", "ANUXEVE_PRIVATE_RAMIFIED_OUT")
}

type mbSpaceResult struct {
	Day                        int
	Old, Distributed, Ramified mbOccupied
}
type mbSeedResult struct {
	SeedTag string
	Source  string
	Runs    []mbSpaceResult
}

func TestPrivateMapleDistributedHoldout(t *testing.T) {
	// Eight new 256-bit, SHA-derived keys fixed without reading their geometry. Seed 47
	// is development: retained separately, not counted towards the eight. No tree rejected.
	report := []mbSeedResult{}
	for i := -1; i < 8; i++ {
		var k []byte
		tag := fmt.Sprintf("anuxeve-private-maple-sector-holdout-v1/%d", i)
		if i < 0 {
			k = bytes.Repeat([]byte{0x47}, 32)
			tag = "development/repeated-47"
		} else {
			hash := sha256.Sum256([]byte(tag))
			k = hash[:]
		}
		a, _ := newMBTrial(k, true)
		a.spread = true
		b, _ := newMBTrial(k, true)
		b.extraProspect = mbSpacePreference
		c, _ := newMBTrial(k, true)
		c.extraProspect = mbRamifiedPreference
		rec := mbSeedResult{SeedTag: tag, Source: "fixed matched calendar and resource stream; lower is not silently excluded"}
		for day := 1; day <= 720; day++ {
			d := mbStudyDay(day)
			for _, arm := range []*mbTrial{a, b, c} {
				if err := arm.step(d); err != nil {
					t.Fatal(tag, day, err)
				}
			}
			if len(a.wood) != len(b.wood) || len(a.wood) != len(c.wood) || a.w.Reserve != b.w.Reserve || a.w.Reserve != c.w.Reserve || a.w.Vitality != b.w.Vitality || a.w.Vitality != c.w.Vitality {
				t.Fatal("unmatched structural stream", tag, day)
			}
			if day == 156 || day == 425 || day == 605 || day == 720 {
				rec.Runs = append(rec.Runs, mbSpaceResult{day, mbOccupiedByLeaves(a), mbOccupiedByLeaves(b), mbOccupiedByLeaves(c)})
			}
		}
		out := rec.Runs[len(rec.Runs)-1]
		t.Logf("%s: old/radial/ramified occupied>0.5m sectors %d/%d/%d, R50 %.3f/%.3f/%.3fm; projected hull %.2f/%.2f/%.2f m²; forks %d/%d/%d", tag, out.Old.OuterOctants, out.Distributed.OuterOctants, out.Ramified.OuterOctants, out.Old.R50, out.Distributed.R50, out.Ramified.R50, out.Old.HullM2, out.Distributed.HullM2, out.Ramified.HullM2, out.Old.AncestorForks, out.Distributed.AncestorForks, out.Ramified.AncestorForks)
		report = append(report, rec)
	}
	if path := os.Getenv("ANUXEVE_PRIVATE_CROWN_HOLDOUT"); path != "" {
		if filepath.Base(path) != "maple-crown-space-holdout-v1.json" {
			t.Fatal("wrong artifact name")
		}
		f, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
		if err != nil {
			t.Fatal(err)
		}
		if err = json.NewEncoder(f).Encode(report); err != nil {
			f.Close()
			t.Fatal(err)
		}
		if err = f.Close(); err != nil {
			t.Fatal(err)
		}
	}
}

func TestPrivateRamifiedBudActivation(t *testing.T) {
	mbRunLocalActivation(t, "maple-bud-ramified-720-v1", "6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844", false, mbRamifiedPreference, "ANUXEVE_TREE_RAMIFIED_LOCAL_BUD_STUDY", "maple-ramified-local-buds-v1.json")
}
