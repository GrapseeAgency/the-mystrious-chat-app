package main

import "testing"

func TestUpdatesFunnelSeparatesPathsAndOverlappingSources(t *testing.T) {
	var funnel updatesFunnelTelemetry
	rows := []updatesCandidate{
		{id: "a", author: "one", originMask: 1 | 64},
		{id: "b", author: "one", originMask: 64},
		{id: "c", author: "two", originMask: 8},
	}
	for i := 0; i < 20; i++ {
		funnel.record(rows, []string{"a", "b"}, false)
	}
	funnel.record(rows[2:], []string{"c"}, true)
	result := funnel.take()
	rich, ok := result["rich"]
	if !ok || len(result) != 1 || rich.Snapshots != 20 || rich.Candidates != 60 ||
		rich.FirstPageEntries != 40 || rich.FirstPageAuthors != 20 || rich.ShortFirstPages != 20 {
		t.Fatalf("unexpected lane or totals: %+v", result)
	}
	if got := rich.Sources["semantic"]; got != (updatesFunnelSource{Candidates: 40, Exclusive: 20, FirstPage: 40}) {
		t.Fatalf("unexpected semantic attribution: %+v", got)
	}
	if got := rich.Sources["following"]; got != (updatesFunnelSource{Candidates: 20, FirstPage: 20}) {
		t.Fatalf("unexpected following attribution: %+v", got)
	}
	if got := rich.Sources["recentPublic"]; got != (updatesFunnelSource{Candidates: 20, Exclusive: 20}) {
		t.Fatalf("unexpected unselected attribution: %+v", got)
	}
	if next := funnel.take(); len(next) != 0 {
		t.Fatalf("report did not drain its window: %+v", next)
	}
	for i := 0; i < 20; i++ {
		funnel.record(nil, nil, true)
	}
	result = funnel.take()
	if len(result) != 1 || result["fallback"].EmptyCandidates != 20 || result["fallback"].FirstPageEntries != 0 {
		t.Fatalf("unexpected fallback counts: %+v", result)
	}
}
