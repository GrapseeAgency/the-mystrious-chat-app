package main

import (
	"bytes"
	"testing"
)

// A longer synthetic clock is NOT a real tree age. The production/native envelopes are
// not touched or enlarged by this diagnostic.
func TestPrivateMapleReachHorizon(t *testing.T) {
	key := bytes.Repeat([]byte{0x47}, 32)
	p, _ := newMBTrial(key, true)
	p.extraProspect = mbRamifiedPreference
	n := mnNew(key)
	saturated := 0
	nodeStop := 0
	for day := 1; day <= 2300; day++ {
		d := mbStudyDay(day)
		if e := p.step(d); e != nil {
			t.Fatal("wood", day, e)
		}
		if saturated == 0 && len(p.w.Stems) == profileTreeMaxWood {
			saturated = day
		}
		if nodeStop == 0 {
			if _, e := n.step(d); e != nil {
				nodeStop = day
				t.Log("study's first failed node day", day, len(n.nodes), e)
			}
		}
		if day == 720 || day%180 == 0 || day == saturated || day == 2300 {
			h, w, r, g := p.dim()
			t.Logf("day %d axes %d height %.9fm woody width %.9fm root-tip %.5fm graph collar %.7fm", day, len(p.w.Stems), h, w, r, g)
		}
	}
	if saturated == 0 || nodeStop == 0 {
		t.Fatal("reach boundaries not established")
	}
}
