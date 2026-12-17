package main

import (
	"strings"
	"testing"
)

func TestNativeNearbyAcceptsOnlyCanonicalV1Ordinals(t *testing.T) {
	for _,c:=range []struct{cell string; valid bool}{
		{"r1.0.0",true},{"r1.288.360",true},{"r1.575.719",true},
		{"r1.576.0",false},{"r1.1.720",false},{"r1.1.-1",false},
		{"r1.01.2",false},{"r1.+1.0",false},{"r1. 1.0",false},
		{"r1.12.3.4",false},{"1.234,-2.345",false},{"r2.3.7",false},
	}{
		if nativeNearbyCell(c.cell)!=c.valid{t.Fatalf("incorrect v1 cell decision for %q",c.cell)}
	}
	if _,ok:=nativeNearbyInteger("9223372036854775807");ok{t.Fatal("generation overflow")}
	if n,ok:=nativeNearbyInteger("0");!ok||n!=0{t.Fatal("zero is the initial generation")}
}

func TestNativeNearbyStopFencesOnlyItsAttempt(t *testing.T) {
	for _,c:=range []struct {
		name string
		current, reviewed int64
		activeId, activeSession, wantId, session string
		advance bool
	}{
		{"stop before ambiguous start",7,7,"","","visit-a","session-a",true},
		{"same signed active stop",8,7,"visit-a","session-a","visit-a","session-a",true},
		{"concurrent same-generation different lease",8,7,"visit-b","session-a","visit-a","session-a",false},
		{"different signed session cannot stop it",8,7,"visit-a","session-b","visit-a","session-a",false},
		{"stale after a new generation",9,7,"visit-b","session-a","visit-a","session-a",false},
		{"repeat completed stop is no-op",8,7,"","","visit-a","session-a",false},
	}{
		t.Run(c.name,func(t *testing.T){
			if nativeNearbyStopAdvances(c.current,c.reviewed,c.activeId,c.activeSession,c.wantId,c.session)!=c.advance{
				t.Fatal("incorrect foreground retirement fence")
			}
		})
	}
}

func TestNativeNearbySelectionKeepsIndependentPrivacyGates(t *testing.T) {
	for _,guard:=range []string{
		"f.generation=l.generation","a.discovery_revision=l.discovery_revision",
		"ss.token_hash=l.session_hash AND ss.account_id=a.id",
		"l.cell_key=$1 AND a.id<>$2 AND l.expires_at>clock_timestamp()",
		"ss.revoked_at IS NULL AND ss.expires_at>clock_timestamp()",
		"a.discovery='region' AND NOT a.private_account",
		"NOT anuxeve_account_erasure_in_progress(a.id)",
		"normalize(a.region,NFC) COLLATE \"C\"",
		"(b.blocker=$2 AND b.blocked=a.id)","(b.blocked=$2 AND b.blocker=a.id)",
		"ORDER BY a.id COLLATE \"C\" LIMIT 12",
	}{
		if !strings.Contains(nativeNearbyCandidateSQL,guard){t.Fatalf("selection is missing %q",guard)}
	}
	if nativeNearbyMinimumPeers!=3 || nativeNearbyPageMs>12000 || nativeNearbyLeaseSeconds>90 {
		t.Fatal("do not weaken the dual-session privacy budget")
	}
}
