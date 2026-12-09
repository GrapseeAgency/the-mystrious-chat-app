package main

import "sync"

const updatesFollowingOriginMask uint8 = 1

// Bit order matches the SQL in both candidate queries. These names are
// fixed operational dimensions, never free-form topics or account tags.
var updatesFunnelOrigins = [...]string{"following", "topic", "newAuthor", "recentPublic", "lexical", "graph", "semantic"}

type updatesFunnelSource struct {
	Candidates int `json:"candidates"`
	Exclusive  int `json:"exclusiveCandidates"`
	FirstPage  int `json:"firstPageSelections"`
}

type updatesFunnelCounts struct {
	Snapshots        int                    `json:"snapshots"`
	Candidates       int                    `json:"eligibleCandidates"`
	EmptyCandidates  int                    `json:"emptyCandidateSnapshots"`
	SlateEntries     int                    `json:"slateEntries"`
	FirstPageEntries int                    `json:"firstPageEntries"`
	FirstPageAuthors int                    `json:"firstPageDistinctAuthorsSum"`
	ShortFirstPages  int                    `json:"shortFirstPages"`
	Sources          [7]updatesFunnelSource `json:"-"`
}

type updatesFunnelReport struct {
	updatesFunnelCounts
	Sources map[string]updatesFunnelSource `json:"sources"`
}

type updatesFunnelTelemetry struct {
	mu     sync.Mutex
	window [2]updatesFunnelCounts // rich and degraded paths never share a denominator
}

func (t *updatesFunnelTelemetry) record(candidates []updatesCandidate, slate []string, degraded bool) {
	page := slate
	if len(page) > 30 {
		page = page[:30]
	}
	selected := make(map[string]struct{}, len(page))
	authors := make(map[string]struct{}, len(page))
	for _, id := range page {
		selected[id] = struct{}{}
	}

	var sample updatesFunnelCounts
	for _, candidate := range candidates {
		_, picked := selected[candidate.id]
		if picked {
			authors[candidate.author] = struct{}{}
		}
		for i := range sample.Sources {
			mask := uint8(1 << i)
			if candidate.originMask&mask == 0 {
				continue
			}
			source := &sample.Sources[i]
			source.Candidates++
			if candidate.originMask == mask {
				source.Exclusive++
			}
			if picked {
				source.FirstPage++
			}
		}
	}

	lane := 0
	if degraded {
		lane = 1
	}
	t.mu.Lock()
	defer t.mu.Unlock()
	total := &t.window[lane]
	total.Snapshots++
	total.Candidates += len(candidates)
	if len(candidates) == 0 {
		total.EmptyCandidates++
	}
	total.SlateEntries += len(slate)
	total.FirstPageEntries += len(page)
	total.FirstPageAuthors += len(authors)
	if len(page) < 30 {
		total.ShortFirstPages++
	}
	for i, source := range sample.Sources {
		total.Sources[i].Candidates += source.Candidates
		total.Sources[i].Exclusive += source.Exclusive
		total.Sources[i].FirstPage += source.FirstPage
	}
}

func (t *updatesFunnelTelemetry) take() map[string]updatesFunnelReport {
	t.mu.Lock()
	counts := t.window
	t.window = [2]updatesFunnelCounts{}
	t.mu.Unlock()

	var report map[string]updatesFunnelReport
	for i, lane := range []string{"rich", "fallback"} {
		total := counts[i]
		if total.Snapshots < 20 {
			// Suppress sparse windows; this threshold counts snapshots, not distinct viewers.
			continue
		}
		sources := make(map[string]updatesFunnelSource, len(updatesFunnelOrigins))
		for j, name := range updatesFunnelOrigins {
			sources[name] = total.Sources[j]
		}
		if report == nil {
			report = make(map[string]updatesFunnelReport, len(counts))
		}
		report[lane] = updatesFunnelReport{updatesFunnelCounts: total, Sources: sources}
	}
	return report
}
