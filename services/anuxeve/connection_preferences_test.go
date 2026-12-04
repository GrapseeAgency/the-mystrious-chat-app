package main

import (
	"math"
	"testing"
)

func TestConnectionPreferencesReplayAndStaleChoice(t *testing.T) {
	start := connectionPreferences{OwnerID: "owner", Preferred: "spark"}
	changed, write, err := changeConnectionPreference(start, "flare", 0)
	if err != nil || !write || changed.OwnerID != "owner" || changed.Preferred != "flare" || changed.Revision != 1 {
		t.Fatalf("invalid change: %#v, %t, %v", changed, write, err)
	}
	replay, write, err := changeConnectionPreference(changed, "flare", 0)
	if err != nil || write || replay != changed {
		t.Fatalf("replay changed state: %#v, %t, %v", replay, write, err)
	}
	future, write, err := changeConnectionPreference(changed, "flare", 2)
	if err == nil || write || future != changed {
		t.Fatal("future revision was accepted as a replay")
	}
	refused, write, err := changeConnectionPreference(changed, "spark", 0)
	if err == nil || write || refused != changed {
		t.Fatal("stale second device overwrote preference")
	}
	switched, write, err := changeConnectionPreference(changed, "spark", 1)
	if err != nil || !write || switched.Revision != 2 || switched.Preferred != "spark" {
		t.Fatal("valid second choice not applied")
	}
}

func TestConnectionPreferencesRejectBadChoices(t *testing.T) {
	state := connectionPreferences{OwnerID: "owner", Preferred: "spark", Revision: math.MaxInt64}
	for _, bad := range []struct {
		value    string
		revision int64
	}{{"extra", state.Revision}, {"spark", -1}, {"flare", state.Revision}} {
		next, write, err := changeConnectionPreference(state, bad.value, bad.revision)
		if err == nil || write || next != state {
			t.Fatalf("invalid input changed preference: %#v", bad)
		}
	}
}

func TestConnectionPreferencesRestrictOnlyNewSignals(t *testing.T) {
	active := connectionPreferences{OwnerID: "owner", Preferred: "spark", AcceptsSpark: true, AcceptsFlare: true}
	deny := false
	revision := int64(0)
	gated, changed, err := applyConnectionPreferencePatch(active, connectionPreferencePatch{AcceptsFlare: &deny, Revision: &revision})
	if err != nil || !changed || gated.Revision != 1 || gated.Preferred != active.Preferred ||
		!gated.allowsNewRequest("spark") || gated.allowsNewRequest("flare") ||
		!gated.allowsNewRequest("accept") || !gated.allowsNewRequest("cancel") {
		t.Fatalf("wrong request policy: %#v, %v", gated, err)
	}
	repeated, changed, err := applyConnectionPreferencePatch(gated, connectionPreferencePatch{AcceptsFlare: &deny, Revision: &revision})
	if err != nil || changed || repeated != gated {
		t.Fatal("repeated restriction changed the revision")
	}
	_, _, err = applyConnectionPreferencePatch(gated, connectionPreferencePatch{AcceptsSpark: &deny, Revision: &revision})
	if err == nil {
		t.Fatal("competing restriction accepted a stale write")
	}
}

func TestConnectionLimitPreference(t *testing.T) {
	current := connectionPreferences{OwnerID: "owner", Preferred: "spark", Revision: 2, AcceptsSpark: true}
	two, zero, negative := int32(2), int32(0), int32(-1)
	prior, stale, after := int64(2), int64(1), int64(3)
	next, changed, err := applyConnectionPreferencePatch(current, connectionPreferencePatch{Limit: &two, Revision: &prior})
	if err != nil || !changed || next.Limit != 2 || next.Revision != 3 || !next.AcceptsSpark {
		t.Fatalf("set limit: %+v %v %v", next, changed, err)
	}
	if got, changed, err := applyConnectionPreferencePatch(next, connectionPreferencePatch{Limit: &two, Revision: &prior}); err != nil || changed || got != next {
		t.Fatalf("retry: %+v %v %v", got, changed, err)
	}
	if _, _, err := applyConnectionPreferencePatch(next, connectionPreferencePatch{Limit: &zero, Revision: &stale}); err == nil {
		t.Fatal("stale request cleared limit")
	}
	if _, _, err := applyConnectionPreferencePatch(next, connectionPreferencePatch{Limit: &negative, Revision: &after}); err == nil {
		t.Fatal("accepted negative limit")
	}
	if got, changed, err := applyConnectionPreferencePatch(next, connectionPreferencePatch{Limit: &zero, Revision: &after}); err != nil || !changed || got.Limit != 0 || got.Revision != 4 {
		t.Fatalf("clear limit: %+v %v %v", got, changed, err)
	}
}
