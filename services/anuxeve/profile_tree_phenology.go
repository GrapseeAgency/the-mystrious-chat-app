package main

import (
	"errors"
	"fmt"
)

// Private revisions are separately gated, read-only owner models. All fields, including the reason
// for separation, stay private. No visitor, v1 snapshot, HTTP or operator output encodes it.
const treePhenologyHistoryLimit = 730 // audit budget: reject a longer history instead of silently resetting it.
type treeCareState uint8

const (
	treeBalanced treeCareState = iota
	treeLow
	treeRecovering
)

type treeBladeStage uint8

const (
	treeBare treeBladeStage = iota
	treeExpanding
	treeExpanded
	treeSenescent
	treeSeparation
	treeWilting // private candidate only; append rather than renumber historical stages
)

type treeShiftReason uint8

const (
	treeNoReason treeShiftReason = iota
	treeBySeason
	treeByProlongedLow
)

type treeClosedDay struct {
	day      int
	season   string
	observed bool
	input    profileTreeInput
}

type treeBlade struct {
	cohort                   int
	stage                    treeBladeStage
	reason                   treeShiftReason
	age, area, pigment, curl int // graphical normalized values, not chlorophyll, water potential or measured stiffness
	lastRelease              int
	// Stable per-cohort variation. These are parameters of this simulation, not claimed species constants.
	onset, zoneSpan, drySpan int
}
type treeSupport struct {
	parent, site int
	record       treeWoodRecord
	leaves       [2]treeBlade
}
type treeRelease struct {
	day, stem, side, cohort int
	reason                  treeShiftReason
}
type treePhenology struct {
	leafModel                       treeLeafModel
	woodProof                       treeWoodEvidence
	day, seasonAge, lowRun, goodRun int
	season                          string
	care                            treeCareState
	wood                            []treeSupport
	released                        []treeRelease // only today's confirmed transitions, never reconstructed by diffing visible keys
}

const treeLowAfter = 12
const treeImprovingAfter = 3
const treeRecoveredAfter = 7

func treeWarm(s string) bool                { return s == "spring" || s == "summer" }
func treeOccupied(in profileTreeInput) bool { return in.Stories+in.Friends+in.Messages+in.Posts > 0 }
func treeBoundInput(in profileTreeInput) bool {
	return in.Stories >= 0 && in.Stories <= 8 && in.Friends >= 0 && in.Friends <= 8 && in.Messages >= 0 && in.Messages <= 8 && in.Posts >= 0 && in.Posts <= 8
}
func (p *treePhenology) observe(season string, complete bool, in profileTreeInput) {
	// Unknown time breaks evidence for a consecutive interval, but does NOT deplete or revive vigor.
	// Winter dormancy and autumn senescence have their own clock. A return during winter is not a spring flush.
	if !complete || !treeWarm(season) {
		p.lowRun = 0
		p.goodRun = 0
		return
	}
	if treeOccupied(in) {
		p.goodRun = min(treeRecoveredAfter, p.goodRun+1)
		p.lowRun = 0
		if p.care == treeLow && p.goodRun >= treeImprovingAfter {
			p.care = treeRecovering
		}
		if p.care == treeRecovering && p.goodRun >= treeRecoveredAfter {
			p.care = treeBalanced
		}
	} else {
		p.lowRun = min(treeLowAfter+12, p.lowRun+1)
		p.goodRun = 0
		if p.lowRun >= treeLowAfter {
			p.care = treeLow
		}
	}
}
func treeLeafID(key []byte, i, side, cohort int) string {
	return profileTreeKey(key, "phenology-v2-leaf", fmt.Sprint(i), fmt.Sprint(side), fmt.Sprint(cohort))
}
func (p *treePhenology) prepare(key []byte, i, side int, b *treeBlade) {
	prior := b.lastRelease
	n := b.cohort + 1
	// Adjacent opposite leaves start with different offsets, without tying their colors or release together.
	d := profileTreeDigest(key, "v2-cohort-shape", fmt.Sprint(i), fmt.Sprint(n))
	*b = treeBlade{cohort: n, stage: treeExpanding, area: 3, lastRelease: prior,
		onset: 1 + int(d[0]%5) + side*3, drySpan: 3 + int(d[1+side]%4), zoneSpan: 2 + int(d[4+side]%3)}
}
func (p *treePhenology) advanceBlade(key []byte, i, side int, b *treeBlade, day treeClosedDay, complete bool) {
	warm := treeWarm(day.season)
	food := complete && treeOccupied(day.input)
	if b.stage == treeBare {
		if warm && food && p.care != treeLow && (b.lastRelease == 0 || p.day-b.lastRelease > 2) {
			p.prepare(key, i, side, b)
		}
		return
	}
	// An autumn program can proceed through a capture interruption: that is known calendar time.
	// An ongoing low-activity program cannot consume an unobserved warm day.
	if !warm {
		if p.leafModel == treeHistoricalLeaves && b.reason == treeByProlongedLow {
			b.reason = treeBySeason
		}
		b.pigment = min(100, b.pigment+3+((b.onset+side)%4))
	} else if !complete {
		return
	}
	if p.leafModel == treeReversibleLeaves && p.advanceWilt(b, day, food, side) {
		return
	}
	if b.stage == treeExpanding || b.stage == treeExpanded {
		cause := treeNoReason
		if !warm && (day.season == "winter" || p.seasonAge >= b.onset) {
			cause = treeBySeason
		}
		if p.leafModel == treeHistoricalLeaves && warm && p.care == treeLow && p.lowRun >= treeWiltOnset(*b) {
			cause = treeByProlongedLow
		}
		if cause != treeNoReason {
			b.stage = treeSenescent
			b.reason = cause
			b.age = 0
		}
		if cause == treeNoReason {
			if warm && food && p.care != treeLow {
				b.area = min(64, b.area+7)
				if b.area == 64 {
					b.stage = treeExpanded
				}
			}
			return
		}
	}
	// Physical area does not evaporate as a mature blade changes appearance. Separation advances
	// independently of pigment reaching a magic color; anchor connectivity is maintained until release.
	b.age++
	if b.stage == treeSenescent {
		b.curl = min(100, b.curl+5+side)
		if b.age >= b.drySpan {
			b.stage = treeSeparation
			b.age = 0
		}
		return
	}
	b.curl = min(100, b.curl+7)
	if b.age < b.zoneSpan {
		return
	}
	p.released = append(p.released, treeRelease{p.day, i, side, b.cohort, b.reason})
	*b = treeBlade{cohort: b.cohort, stage: treeBare, lastRelease: p.day}
}

// Each step consumes the same contiguous, sealed day used for v1 wood, exactly once. In a
// season change the two clocks remain orthogonal, even when its first day was not observed.
func (p *treePhenology) step(key []byte, day treeClosedDay, planted int, v1 profileTreeState) error {
	if !p.leafModel.valid() || len(key) < 16 || !profileTreeSeason(day.season) || !treeBoundInput(day.input) || planted < 1 ||
		day.day != planted+p.day || v1.Day != p.day+1 || v1.Season != day.season || len(v1.Stems) < len(p.wood) {
		return errors.New("invalid phenology day")
	}
	if err := v1.validate(); err != nil {
		return err
	}
	proof, err := p.reconcileWood(key, day, planted, v1)
	if err != nil {
		return err
	}
	p.woodProof = proof
	p.day++
	p.released = p.released[:0]
	if p.season == day.season {
		p.seasonAge++
	} else {
		p.season = day.season
		p.seasonAge = 1
	}
	// A planting date may be a partial observation. Never interpret it as an entire inactive day.
	complete := day.observed && day.day > planted
	p.observe(day.season, complete, day.input)
	for i, w := range v1.Stems {
		if i == len(p.wood) {
			p.wood = append(p.wood, treeSupport{parent: w.Parent, site: w.Site})
		}
		p.wood[i].record = treeRecord(w)
		if i == 0 {
			continue
		} // persistent primary support, no fictitious seed leaves
		for side := 0; side < 2; side++ {
			p.advanceBlade(key, i, side, &p.wood[i].leaves[side], day, complete)
		}
	}
	return p.verify()
}
func (p treePhenology) verify() error {
	if !p.leafModel.valid() || p.day < 1 || !profileTreeSeason(p.season) || p.seasonAge < 1 || p.seasonAge > p.day ||
		p.lowRun < 0 || p.lowRun > treeLowAfter+12 || p.goodRun < 0 || p.goodRun > treeRecoveredAfter || p.goodRun*p.lowRun != 0 ||
		p.care > treeRecovering || len(p.wood) < 1 || len(p.wood) > profileTreeMaxWood || len(p.released) > 2*len(p.wood) {
		return errors.New("invalid phenology envelope")
	}
	for i, s := range p.wood {
		for _, l := range s.leaves {
			if l.stage == treeWilting && (p.leafModel != treeReversibleLeaves || l.reason != treeByProlongedLow || l.age != 0 || l.curl <= 0) {
				return errors.New("invalid private pre-separation stage")
			}
			if l.stage > treeWilting || l.reason > treeByProlongedLow || l.cohort < 0 || l.lastRelease < 0 || l.lastRelease > p.day {
				return errors.New("invalid phenology site")
			}
			if l.stage == treeBare {
				if l.area != 0 || l.reason != treeNoReason || l.curl != 0 || l.pigment != 0 {
					return errors.New("invalid resting site")
				}
				continue
			}
			if i == 0 || l.cohort < 1 || l.area < 1 || l.area > 64 || l.curl < 0 || l.curl > 100 || l.pigment < 0 || l.pigment > 100 ||
				l.onset < 1 || l.zoneSpan < 1 || l.drySpan < 1 || l.age < 0 ||
				(l.stage == treeWilting || l.stage == treeSenescent || l.stage == treeSeparation) != (l.reason != treeNoReason) {
				return errors.New("invalid phenology blade")
			}
		}
	}
	seen := [profileTreeMaxWood][2]bool{}
	for _, r := range p.released {
		if r.day != p.day || r.stem <= 0 || r.stem >= len(p.wood) || r.side < 0 || r.side > 1 || (r.reason != treeBySeason && r.reason != treeByProlongedLow) ||
			seen[r.stem][r.side] {
			return errors.New("invalid leaf separation")
		}
		b := p.wood[r.stem].leaves[r.side]
		if b.stage != treeBare || b.cohort != r.cohort || b.lastRelease != r.day {
			return errors.New("unconfirmed leaf separation")
		}
		seen[r.stem][r.side] = true
	}
	return nil
}
