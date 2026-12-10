package main

import "os"

// The zero-value leaf program is the original private v2. There is no public model
// selection, version in the v1 snapshot, or persistent private lifecycle checkpoint.
type treeLeafModel uint8

const (
	treeHistoricalLeaves treeLeafModel = iota
	treeReversibleLeaves
)

const treeWiltFlag = "ANUXEVE_PROFILE_TREE_REVERSIBLE_WILT_AUDIT"

func (m treeLeafModel) valid() bool { return m == treeHistoricalLeaves || m == treeReversibleLeaves }
func (m treeLeafModel) version() int {
	switch m {
	case treeHistoricalLeaves:
		return 2
	case treeReversibleLeaves:
		return 3
	default:
		return 0
	}
}

func treeLeafCommand(name string) (treeLeafModel, bool) {
	switch name {
	case "phenology-audit":
		return treeHistoricalLeaves, true
	case "phenology-wilt-audit":
		return treeReversibleLeaves, true
	default:
		return treeHistoricalLeaves, false
	}
}

func (m treeLeafModel) auditEnabled() bool {
	return m.valid() && os.Getenv("ANUXEVE_PROFILE_TREE_V1") == "1" &&
		os.Getenv("ANUXEVE_PROFILE_TREE_PHENOLOGY_AUDIT") == "1" &&
		(m == treeHistoricalLeaves || os.Getenv(treeWiltFlag) == "1")
}

func treeWiltOnset(b treeBlade) int { return treeLowAfter + (b.onset-1)/2 }

// advanceWilt handles only an attached pre-commit blade. On a warm date the caller
// has already excluded missing/partial coverage. On a cold date its calendar is known,
// but its input MUST NOT be interpreted as evidence of worsening or recovery.
// Returning false delegates ordinary growth or committed separation to the shared reducer.
func (p *treePhenology) advanceWilt(b *treeBlade, d treeClosedDay, food bool, side int) bool {
	warm := treeWarm(d.season)
	onset := treeWiltOnset(*b)
	if b.stage != treeWilting {
		if (b.stage != treeExpanding && b.stage != treeExpanded) || !warm || p.care != treeLow || p.lowRun < onset {
			return false
		}
		b.stage, b.reason, b.age = treeWilting, treeByProlongedLow, 0
	}
	if !warm {
		if d.season == "winter" || p.seasonAge >= b.onset {
			b.stage, b.reason, b.age = treeSenescent, treeBySeason, 0
			return false
		}
		return true
	}
	if food {
		// One receipt stops additional modeled injury but is not proof of recovery.
		if p.goodRun >= treeImprovingAfter {
			b.curl = max(0, b.curl-(5+side))
			if b.curl == 0 {
				b.stage, b.reason = treeExpanding, treeNoReason
				if b.area == 64 {
					b.stage = treeExpanded
				}
			}
		}
		return true
	}
	if p.care == treeLow && p.lowRun >= onset {
		b.curl = min(100, b.curl+5+side)
		// Use the contiguous *known* interval, not cumulative wilt age. An interruption
		// or returning receipt cannot turn two disjoint dry intervals into a commitment.
		if p.lowRun >= onset+b.drySpan-1 {
			b.stage, b.age = treeSeparation, 0
		}
	}
	return true
}
