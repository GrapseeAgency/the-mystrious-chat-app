package main

import "errors"

// This witness lives only within the existing consented, closed-day private replay. It is
// not a renderer grant, a biological prognosis, a measure of strength, or a new input stream.
type treeCoverage uint8

const (
	treeUnobserved treeCoverage = iota
	treePartialPlanting
	treeSealedCoverage
)

type treeReceiptEvidence uint8

const (
	treeReceiptsUnknown     treeReceiptEvidence = iota
	treeNoQualifyingReceipt                     // not "the person was inactive"
	treeHasQualifyingReceipt
	treeSustainedReceipts
)

type treeAxisStage uint8

const (
	treeStageUnavailable treeAxisStage = iota
	treePrimaryOnly
	treeExtendedLeader
	treeLaterallyBranched
)

const treeWoodReceiptWindow = 7 // a bounded product-evidence window, not a botanical threshold.

type treeWoodRecord struct {
	born, order, length, radius int
	opened                      uint8
}

func treeRecord(s profileTreeStem) treeWoodRecord {
	return treeWoodRecord{s.Born, s.Order, s.Length, s.Radius, s.Opened}
}

type treeWoodEvidence struct {
	key                          [32]byte
	day                          int
	season                       string
	coverage                     treeCoverage
	receipts                     treeReceiptEvidence
	positiveRun                  int
	stage                        treeAxisStage
	added, lengthened, thickened int
}

func privateWoodKey(k []byte) [32]byte {
	return [32]byte(profileTreeDigest(k, "private-wood-evidence-v1"))
}

// Called before mutating the companion. Activity, seasonal opportunity, and actual
// dimensions are independent: even an observed zero can spend a reserve accumulated earlier.
func (p *treePhenology) reconcileWood(k []byte, d treeClosedDay, planted int, current profileTreeState) (treeWoodEvidence, error) {
	e := treeWoodEvidence{day: current.Day, season: d.season, key: privateWoodKey(k), stage: treePrimaryOnly}
	if p.day != 0 && p.woodProof.key != e.key {
		return treeWoodEvidence{}, errors.New("different Tree evidence stream")
	}
	switch {
	case !d.observed:
		e.coverage = treeUnobserved
	case d.day == planted:
		e.coverage = treePartialPlanting
	default:
		e.coverage = treeSealedCoverage
		if treeOccupied(d.input) {
			e.positiveRun = min(treeWoodReceiptWindow, p.woodProof.positiveRun+1)
			e.receipts = treeHasQualifyingReceipt
			if e.positiveRun == treeWoodReceiptWindow {
				e.receipts = treeSustainedReceipts
			}
		} else {
			e.receipts = treeNoQualifyingReceipt
		}
	}
	for i, s := range current.Stems {
		if i > 0 && e.stage == treePrimaryOnly {
			e.stage = treeExtendedLeader
		}
		if i > 0 && s.Site != 0 {
			e.stage = treeLaterallyBranched
		}
		if i >= len(p.wood) {
			if p.day == 0 {
				if i != 0 {
					return treeWoodEvidence{}, errors.New("unknown initial Tree support")
				}
				continue // the planted axis is the baseline, not observed growth.
			}
			if s.Born != current.Day {
				return treeWoodEvidence{}, errors.New("retroactive Tree support")
			}
			e.added++
			continue
		}
		old := p.wood[i]
		a := old.record
		if old.parent != s.Parent || old.site != s.Site || a.born != s.Born || a.order != s.Order ||
			s.Length < a.length || s.Radius < a.radius || s.Opened&a.opened != a.opened {
			return treeWoodEvidence{}, errors.New("Tree support identity or dimensions regressed")
		}
		if s.Length > a.length {
			e.lengthened++
		}
		if s.Radius > a.radius {
			e.thickened++
		}
	}
	if e.added > 1 || (e.added+e.lengthened+e.thickened > 0 && (e.coverage != treeSealedCoverage || !treeWarm(e.season))) {
		return treeWoodEvidence{}, errors.New("woody growth outside confirmed warm interval")
	}
	return e, nil
}

// Current private wood must still match every verified support, not merely an age, branch
// count or cached 'mature' label. The caller gets only topological stage, never private
// activity/cause. This function supplies neither audience authorization nor a perch permit.
func (p *treePhenology) confirmedWoodStage(k []byte, snapshot profileTreeState) (treeAxisStage, bool) {
	e := p.woodProof
	if len(k) < 16 || p.day == 0 || e.key != privateWoodKey(k) || e.day != p.day || e.day != snapshot.Day ||
		e.season != snapshot.Season || e.season != p.season || e.stage < treePrimaryOnly || e.stage > treeLaterallyBranched ||
		len(snapshot.Stems) != len(p.wood) || snapshot.validate() != nil {
		return treeStageUnavailable, false
	}
	topology := treePrimaryOnly
	for i, s := range snapshot.Stems {
		if i > 0 && topology == treePrimaryOnly {
			topology = treeExtendedLeader
		}
		if i > 0 && s.Site != 0 {
			topology = treeLaterallyBranched
		}
		support := p.wood[i]
		if support.parent != s.Parent || support.site != s.Site || support.record != treeRecord(s) {
			return treeStageUnavailable, false
		}
	}
	if topology != e.stage {
		return treeStageUnavailable, false
	}
	return topology, true
}
