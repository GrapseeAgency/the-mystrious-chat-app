package main

import "testing"

func TestConnectionRuleUsesSpecificSignal(t *testing.T) {
	zero := connectionRule{Signal: "off"}
	if zero.accepts("spark") || zero.accepts("flare") || zero.accepts("off") {
		t.Fatal("default rule must never accept")
	}
	next, changed, err := updateConnectionRule(zero, "flare", 0, "none")
	if err != nil || !changed || next.Revision != 1 || !next.accepts("flare") || next.accepts("spark") {
		t.Fatalf("specific rule not honored: %+v %v %v", next, changed, err)
	}
	if got, changed, err := updateConnectionRule(next, "flare", 0, "none"); err != nil || changed || got != next {
		t.Fatalf("retry changed a configured rule: %+v %v %v", got, changed, err)
	}
	for _, state := range []string{"pending", "accepted"} {
		if _, _, err := updateConnectionRule(zero, "spark", 0, state); err == nil {
			t.Fatalf("new rule accepted against %q", state)
		}
	}
	off, changed, err := updateConnectionRule(next, "off", 1, "pending")
	if err != nil || !changed || off.Signal != "off" || off.Revision != 2 {
		t.Fatalf("could not revoke while request is pending: %+v %v %v", off, changed, err)
	}
	if _, _, err := updateConnectionRule(off, "flare", 1, "none"); err == nil {
		t.Fatal("stale save re-enabled the rule")
	}
}
