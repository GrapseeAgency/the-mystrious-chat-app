package main

import (
	"bytes"
	"encoding/json"
	"reflect"
	"testing"
)

func TestProfileTreeWoodBoundaryWitness(t *testing.T) {
	k := bytes.Repeat([]byte{0x6a}, 32)
	p := treePhenology{}
	w := profileTreeNew()
	burst := profileTreeInput{Posts: 8, Messages: 8}
	step := func(season string, observed bool, input profileTreeInput) treeWoodEvidence {
		t.Helper()
		d := treeClosedDay{day: 41 + w.Day, season: season, observed: observed, input: input}
		if e := profileTreeApplyClosedDay(&w, k, d); e != nil {
			t.Fatal(e)
		}
		if e := p.step(k, d, 41, w); e != nil {
			t.Fatal(e)
		}
		if stage, ok := p.confirmedWoodStage(k, w); !ok || stage != p.woodProof.stage {
			t.Fatal("current structural witness rejected")
		}
		return p.woodProof
	}
	first := step("spring", true, burst)
	if first.coverage != treePartialPlanting || first.positiveRun != 0 || first.receipts != treeReceiptsUnknown || first.stage != treePrimaryOnly {
		t.Fatal("partial enrollment was promoted to a whole observed day")
	}
	stageSeen := map[treeAxisStage]bool{first.stage: true}
	for day := 0; day < 60; day++ {
		e := step("spring", true, profileTreeInput{Messages: 3})
		stageSeen[e.stage] = true
		if day == 5 && e.receipts != treeHasQualifyingReceipt || day >= 6 && e.receipts != treeSustainedReceipts {
			t.Fatal("sustained interval shifted", day)
		}
	}
	if !stageSeen[treeExtendedLeader] || !stageSeen[treeLaterallyBranched] {
		t.Fatal("topology stages were not supported by actual wood", stageSeen)
	}
	// A reserve, not a fresh action today, may still grow wood; don't infer one from the other.
	carry := false
	for i := 0; i < 7; i++ {
		e := step("summer", true, profileTreeInput{})
		if e.receipts != treeNoQualifyingReceipt || e.coverage != treeSealedCoverage {
			t.Fatal("zero receipt became a behavioral claim")
		}
		carry = carry || e.added+e.lengthened+e.thickened > 0
	}
	if !carry {
		t.Fatal("fixture failed to exercise reserve-supported wood")
	}
	frozenStage := p.woodProof.stage
	for i := 0; i < 9; i++ {
		e := step("winter", true, burst)
		if e.stage != frozenStage || e.added+e.lengthened+e.thickened != 0 || p.goodRun != 0 || p.lowRun != 0 || (i >= 6 && e.receipts != treeSustainedReceipts) {
			t.Fatal("winter activity confused with woody growth", i)
		}
	}
	prev := append([]treeSupport(nil), p.wood...)
	u := step("spring", false, burst)
	if u.coverage != treeUnobserved || u.receipts != treeReceiptsUnknown || u.positiveRun != 0 || u.stage != frozenStage || !reflect.DeepEqual(prev, p.wood) {
		t.Fatal("an unobserved warm interval altered visible biology or supplied evidence")
	}
	for i := 0; i < 6; i++ {
		if e := step("spring", true, profileTreeInput{Posts: 1}); e.receipts != treeHasQualifyingReceipt {
			t.Fatal("unknown interval bridged a sustained run")
		}
	}
	if e := step("spring", true, profileTreeInput{Posts: 1}); e.receipts != treeSustainedReceipts {
		t.Fatal("fresh full evidence run not established")
	}
	u = step("winter", false, burst)
	if u.coverage != treeUnobserved || u.season != "winter" || u.receipts != treeReceiptsUnknown {
		t.Fatal("known winter mislabeled unobserved inputs as real receipts")
	}
	raw, e := json.Marshal(p.woodProof)
	if e != nil || string(raw) != "{}" {
		t.Fatal("private facts crossed JSON boundary")
	}
	if _, ok := p.confirmedWoodStage(bytes.Repeat([]byte{0x6b}, 32), w); ok {
		t.Fatal("wrong private stream accepted")
	}
	mutate := func() profileTreeState {
		copy := w
		copy.Stems = append([]profileTreeStem(nil), w.Stems...)
		return copy
	}
	bad := mutate()
	bad.Day--
	if _, ok := p.confirmedWoodStage(k, bad); ok {
		t.Fatal("stale day accepted")
	}
	bad = mutate()
	bad.Stems[0].Radius++
	if _, ok := p.confirmedWoodStage(k, bad); ok {
		t.Fatal("equal-day altered support accepted")
	}
	// Forge a source that still passes the v1 snapshot validator: longitudinal invariants are stronger.
	future := treeClosedDay{day: 41 + w.Day, season: "winter", observed: false}
	next := mutate()
	if e := profileTreeApplyClosedDay(&next, k, future); e != nil {
		t.Fatal(e)
	}
	saved := p.woodProof
	for _, delta := range []int{-1, 1} {
		changed := next
		changed.Stems = append([]profileTreeStem(nil), next.Stems...)
		changed.Stems[0].Length += delta
		if changed.validate() != nil || p.step(k, future, 41, changed) == nil || p.woodProof != saved {
			t.Fatal("accepted impossible between-day woody change or consumed rejected day", delta)
		}
	}
	if e := p.step(k, future, 41, next); e != nil {
		t.Fatal("valid replay after rejection failed", e)
	}
	t.Logf("synthetic closed ledger; all three structural stages, reserve growth without a receipt, sustained winter receipts without wood change, interruption, stale/wrong-stream and invalid support guard verified; observed day count=%d", p.day)
}
