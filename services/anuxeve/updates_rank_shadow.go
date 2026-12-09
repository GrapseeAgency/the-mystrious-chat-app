package main

import (
	"context"
	"errors"
	"strconv"
	"sync"
	"time"
)

const updatesRankShadowDepth = 10

type updatesRankShadowResult struct {
	Completed               int `json:"completed"`
	TopTenOverlap           int `json:"topTenOverlapSum"`
	Identical               int `json:"identicalOrder"`
	ShortCandidate          int `json:"shortCandidate"`
	BaselineAuthors         int `json:"baselineDistinctAuthorsSum"`
	CandidateAuthors        int `json:"candidateDistinctAuthorsSum"`
	Unfinished              int `json:"unfinished"`
	Saturated               int `json:"saturated"`
	BaselineColdTopics      int `json:"baselineColdDistinctTopicsTopFiveSum,omitempty"`
	CandidateColdTopics     int `json:"candidateColdDistinctTopicsTopFiveSum,omitempty"`
	BaselineRepeatExposure  int `json:"baselineRepeatExposureTopTenSum,omitempty"`
	CandidateRepeatExposure int `json:"candidateRepeatExposureTopTenSum,omitempty"`
}

type updatesRankShadow struct {
	basis    uint64
	slot     chan struct{}
	mu       sync.Mutex
	stats    updatesRankShadowResult
	combined updatesCombinedOperations
}

// Shadow evaluation is strictly separate from live traffic exposed to a model.
// An absent or invalid sample rate fails closed; even an operator cannot
// enable more than one percent on a replica with this path.
func newUpdatesRankShadow(raw string) *updatesRankShadow {
	basis, err := strconv.ParseUint(raw, 10, 16)
	if err != nil || basis < 1 || basis > 100 {
		return nil
	}
	return &updatesRankShadow{basis: basis, slot: make(chan struct{}, 1)}
}

func (s *server) tryUpdatesRankShadow(snapshot, version string, rows []updatesCandidate, baseline []string) {
	shadow, model := s.updatesRankShadow, s.updatesRankModel
	if shadow == nil || model == nil || s.updatesPhotoSimilarity ||
		s.updatesModelRollout.basis != 0 || version != updatesRichVersion(false) ||
		len(snapshot) < 16 || len(rows) == 0 || len(baseline) == 0 {
		return
	}
	// The committed snapshot ID is already uniformly random; it need
	// not be retained, sent to a worker, or written to metrics.
	sample, err := strconv.ParseUint(snapshot[:16], 16, 64)
	if err != nil || sample%10000 >= shadow.basis {
		return
	}
	select {
	case shadow.slot <- struct{}{}:
	default:
		shadow.mu.Lock()
		shadow.stats.Saturated++
		shadow.mu.Unlock()
		return
	}
	// Copy the score-bearing structs. Nested slices are immutable; no
	// extra fetch or hydration occurs, and the candidate cannot affect serving.
	candidates := append([]updatesCandidate(nil), rows...)
	first := append([]string(nil), baseline[:min(len(baseline), updatesRankShadowDepth)]...)
	go func() {
		defer func() { <-shadow.slot }()
		ctx, cancel := context.WithTimeout(context.Background(), 40*time.Millisecond)
		defer cancel()
		if model.apply(candidates, version) != model.payloadID {
			shadow.unfinished()
			return
		}
		slate, err := selectUpdatesSlate(ctx, candidates, updatesRankShadowDepth)
		if err != nil {
			shadow.unfinished()
			return
		}
		shadow.record(first, slate, candidates)
	}()
}

func (s *updatesRankShadow) unfinished() {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.stats.Unfinished++
}

func (s *updatesRankShadow) record(baseline, candidate []string, rows []updatesCandidate) {
	s.recordWithColdTopics(baseline, candidate, rows, 0, 0)
}

func (s *updatesRankShadow) recordWithColdTopics(baseline, candidate []string, rows []updatesCandidate, before, after int) {
	s.recordComparison(baseline, candidate, rows, before, after, 0, 0)
}

func (s *updatesRankShadow) recordWithExposure(baseline, candidate []string, rows []updatesCandidate, before, after int) {
	s.recordComparison(baseline, candidate, rows, 0, 0, before, after)
}

func (s *updatesRankShadow) recordComparison(baseline, candidate []string, rows []updatesCandidate, before, after, seenBefore, seenAfter int) {
	baseIDs := make(map[string]bool, len(baseline))
	baselineAuthors, candidateAuthors := make(map[string]bool), make(map[string]bool)
	authors := make(map[string]string, len(rows))
	for _, row := range rows {
		authors[row.id] = row.author
	}
	for _, id := range baseline {
		baseIDs[id] = true
		baselineAuthors[authors[id]] = true
	}
	overlap, identical := 0, len(baseline) == len(candidate)
	for i, id := range candidate {
		if baseIDs[id] {
			overlap++
		}
		candidateAuthors[authors[id]] = true
		identical = identical && baseline[i] == id
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	s.stats.Completed++
	s.stats.BaselineColdTopics += before
	s.stats.CandidateColdTopics += after
	s.stats.BaselineRepeatExposure += seenBefore
	s.stats.CandidateRepeatExposure += seenAfter
	s.stats.TopTenOverlap += overlap
	s.stats.BaselineAuthors += len(baselineAuthors)
	s.stats.CandidateAuthors += len(candidateAuthors)
	if identical {
		s.stats.Identical++
	}
	if len(candidate) < len(baseline) {
		s.stats.ShortCandidate++
	}
}

// A separate operational summary counts terminal outcomes even when there
// are no successful comparisons. It carries no profile or content labels.
type updatesCombinedOperations struct {
	Completed       uint64            `json:"completed"`
	NoInput         uint64            `json:"noInput"`
	Saturated       uint64            `json:"saturated"`
	TimedOut        uint64            `json:"timedOut"`
	Failed          uint64            `json:"failed"`
	Latency         [9]uint64         `json:"completedLatency"`
	Decisions       map[string]uint64 `json:"decisions,omitempty"`
	GuardRejections map[string]uint64 `json:"guardRejections,omitempty"`
	paths           [len(combinedPathNames)]uint64
	guards          [len(combinedGuardNames)]uint64
}

var updatesCombinedLatencyMS = [...]int64{5, 10, 20, 40, 60, 75, 90, 120}

func (s *updatesRankShadow) recordCombinedCompletion(elapsed time.Duration, decision updatesCombinedDecision) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.combined.Completed++
	s.combined.paths[decision.path]++
	for n := 1; n < len(s.combined.guards); n++ {
		if decision.rejected&(1<<n) != 0 {
			s.combined.guards[n]++
		}
	}
	i := len(updatesCombinedLatencyMS)
	for j, upper := range updatesCombinedLatencyMS {
		if elapsed <= time.Duration(upper)*time.Millisecond {
			i = j
			break
		}
	}
	s.combined.Latency[i]++
}

func (s *updatesRankShadow) recordCombinedError(ctx context.Context, err error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if errors.Is(err, context.DeadlineExceeded) || ctx.Err() == context.DeadlineExceeded {
		s.combined.TimedOut++
	} else {
		s.combined.Failed++
	}
}

func (s *updatesRankShadow) takeCombinedOperations() *updatesCombinedOperations {
	if s == nil {
		return nil
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	out := s.combined
	s.combined = updatesCombinedOperations{}
	if out.Completed+out.NoInput+out.Saturated+out.TimedOut+out.Failed < 20 {
		return nil
	}
	out.Decisions = make(map[string]uint64)
	out.GuardRejections = make(map[string]uint64)
	for n, label := range combinedPathNames {
		if out.paths[n] > 0 {
			out.Decisions[label] = out.paths[n]
		}
	}
	for n, label := range combinedGuardNames {
		if out.guards[n] > 0 {
			out.GuardRejections[label] = out.guards[n]
		}
	}
	return &out
}

func (s *updatesRankShadow) take() *updatesRankShadowResult {
	if s == nil {
		return nil
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	out := s.stats
	s.stats = updatesRankShadowResult{}
	if out.Completed < 20 {
		return nil
	}
	return &out
}
