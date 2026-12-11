package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"path/filepath"
	"reflect"
	"testing"
)

type mbShapeAt struct {
	Day, Wood                                int
	HeightM, WoodySpanM, FarthestM, CollarMM float64
}

func mbShape(p *mbTrial) mbShapeAt {
	h, w, r, d := p.dim()
	return mbShapeAt{p.day, len(p.wood), h, w, r, 1000 * d}
}

type mbHold struct {
	Seed                           string
	Base, Upward, SharedLight      mbShapeAt
	AcceptedUpper, AcceptedOutward int
	MaxAbsC0SocketErrorM           float64
}
type mbThreshold struct {
	TargetM                                        float64
	Label                                          string
	WithinHeightReference, WithinDiameterReference bool
	ReferenceDiameterBinMM                         [2]float64
	Actual                                         mbShapeAt
}
type mbAudit struct {
	Version                string
	Trials                 []mbHold
	Seed47ShapeByThreshold []mbThreshold
	Limits                 []string
}

// Each untouched seed is fixed here, not selected after looking at its shape. No assertions
// require preferred outcomes: lower or slimmer outcomes are informative, not discarded.
func TestPrivateBudAllocationHoldout(t *testing.T) {
	seeds := []byte{0x47, 0x27, 0x51, 0x73, 0x91, 0xab}
	audit := mbAudit{Version: "matched-allocation-comparator/1", Limits: []string{"Hypothetical synthetic day; not an age.", "Height is vertical wood extent; crown is a maximum projected woody diameter; farthest tip is straight-line. None includes the leaf envelope.", "Collar is a one-point design estimate, not independent thickness evidence. Early girth is a plot-derived comparison across growing substrates and a different named horticultural form; the measurement site may differ.", "All arms have exactly the same number of allocated axes, observed-day input, vitality and reserve. No metric in this file certifies bearing capacity, a named cultivar or mature appearance."}}
	for _, seed := range seeds {
		key := bytes.Repeat([]byte{seed}, 32)
		a, _ := newMBTrial(key, false)
		b, _ := newMBTrial(key, true)
		c, _ := newMBTrial(key, true)
		c.spread = true
		threshold := [3]float64{.0327, .1178, .45}
		done := [3]bool{}
		labels := []string{"Pošta et al. low-treatment mean at 60 days after emergence (comparison only)", "Pošta et al. high-treatment mean at 60 days after emergence (comparison only)", "Zhejiang growing-season initial cohort (calibration context only; height metric differs)"}
		bins := [][2]float64{{.6, .8}, {1.8, 2.1}, {4.18, 4.18}}
		var maxErr float64
		for day := 1; day <= 720; day++ {
			d := mbStudyDay(day)
			for _, arm := range []*mbTrial{a, b, c} {
				if err := arm.step(d); err != nil {
					t.Fatal(seed, day, err)
				}
			}
			if len(a.w.Stems) != len(b.w.Stems) || len(a.w.Stems) != len(c.w.Stems) || a.w.Reserve != c.w.Reserve || a.w.Vitality != c.w.Vitality || a.w.Reserve != b.w.Reserve || a.w.Vitality != b.w.Vitality {
				t.Fatal("not matched opportunities", seed, day)
			}
			for _, z := range c.wood[1:] {
				q := c.wood[z.parent]
				diff := mbAdd(z.base, mbAdd(q.base, q.axis, q.length*z.along), -1)
				maxErr = math.Max(maxErr, math.Sqrt(mbDot(diff, diff)))
			}
			if seed == 0x47 && !done[2] {
				z := mbShape(c)
				for i, tr := range threshold {
					if !done[i] && z.HeightM >= tr {
						done[i] = true
						audit.Seed47ShapeByThreshold = append(audit.Seed47ShapeByThreshold, mbThreshold{tr, labels[i], z.HeightM >= tr && z.HeightM <= tr+.015, z.CollarMM >= bins[i][0] && z.CollarMM <= bins[i][1], bins[i], z})
					}
				}
			}
		}
		if c.sideApplied < 1 || maxErr > 1e-12 {
			t.Fatal("unexercised or non-continuous comparator", seed)
		}
		row := mbHold{fmt.Sprintf("%02x", seed), mbShape(a), mbShape(b), mbShape(c), c.applied - c.sideApplied, c.sideApplied, maxErr}
		audit.Trials = append(audit.Trials, row)
		t.Logf("seed=%02x same axes=%d base %.3f/%.3f; upper %.3f/%.3f; spread %.3f/%.3f m; upper=%d outward=%d", seed, row.Base.Wood, row.Base.HeightM, row.Base.WoodySpanM, row.Upward.HeightM, row.Upward.WoodySpanM, row.SharedLight.HeightM, row.SharedLight.WoodySpanM, row.AcceptedUpper, row.AcceptedOutward)
	}
	if path := os.Getenv("ANUXEVE_PRIVATE_BUD_AUDIT_OUT"); path != "" {
		if filepath.Base(path) != "maple-bud-holdout-v1.json" {
			t.Fatal("wrong audit filename")
		}
		q, e := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if e != nil {
			t.Fatal(e)
		}
		if e = json.NewEncoder(q).Encode(audit); e != nil {
			q.Close()
			t.Fatal(e)
		}
		if e = q.Close(); e != nil {
			t.Fatal(e)
		}
	}
}

// A future straightening or missing observation cannot determine the ID, socket or unspent
// mounting transform of an already declared bud. Unknown warm receipts are not cold injury.
func TestPrivateBudNoFutureBirth(t *testing.T) {
	k := bytes.Repeat([]byte{0x47}, 32)
	a, _ := newMBTrial(k, true)
	b, _ := newMBTrial(k, true)
	for i := 1; i <= 143; i++ {
		x := mbStudyDay(i)
		if a.step(x) != nil || b.step(x) != nil {
			t.Fatal(i)
		}
	}
	if !reflect.DeepEqual(a.buds, b.buds) || !reflect.DeepEqual(a.wood, b.wood) {
		t.Fatal("prefix is not deterministic")
	}
	n := len(a.w.Stems)
	frozen := append([]mbBud(nil), b.buds...)
	x := mbStudyDay(144)
	if err := a.step(x); err != nil {
		t.Fatal(err)
	}
	x.observed = false
	x.input = profileTreeInput{}
	if err := b.step(x); err != nil {
		t.Fatal(err)
	}
	if len(a.w.Stems) != n+1 || len(b.w.Stems) != n || len(b.buds) != len(frozen) || !reflect.DeepEqual(frozen, b.buds) {
		t.Fatal("opportunity advanced through a missing warm day")
	}
	id := a.wood[n].id
	var old *mbBud
	for i := range b.buds {
		if b.buds[i].id == id {
			old = &b.buds[i]
			break
		}
	}
	if old == nil || old.bound != -1 || old.formed >= 144 {
		t.Fatal("bud inferred retrospectively")
	}
	new := a.buds[a.bound[n]]
	if old.parent != new.parent || old.along != new.along || old.dir != new.dir || old.site != new.site || a.wood[n].length != 0 {
		t.Fatal("bud's anchor or identity changed at registration")
	}
}
