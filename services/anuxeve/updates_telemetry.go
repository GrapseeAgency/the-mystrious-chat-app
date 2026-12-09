package main

import (
	"context"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"sync/atomic"
	"time"
)

// Operational metrics intentionally have no viewer, post, text, token, IP,
// preference, or raw query labels. This is separate from opt-in feed feedback.
type updatesTiming struct {
	buckets [8]atomic.Uint64
}

var updatesTimingMS = [...]int64{25, 50, 100, 250, 500, 1000, 2000}

func (t *updatesTiming) record(elapsed time.Duration) {
	i := len(updatesTimingMS)
	for j, b := range updatesTimingMS {
		if elapsed.Milliseconds() <= b {
			i = j
			break
		}
	}
	t.buckets[i].Add(1)
}
func (t *updatesTiming) drain() (counts [8]uint64) {
	for i := range counts {
		counts[i] = t.buckets[i].Swap(0)
	}
	return counts
}

type updatesServiceTelemetry struct {
	funnel                                                                  updatesFunnelTelemetry
	discovery                                                               updatesTiming
	discoveryShed, discoveryTimeout                                         atomic.Uint64
	documentBatchErrors, documentRetries                                    atomic.Uint64
	documentAuthorRepairErrors, documentCorpusRepairErrors                  atomic.Uint64
	forYou, following, saved                                                updatesTiming
	semantic, ranking, materialize                                          updatesTiming
	newSnapshot, reusedSnapshot, fallbackRank, limited, settingRace, failed atomic.Uint64
}

func (t *updatesServiceTelemetry) feed(mode string, reused bool, err error, elapsed time.Duration) {
	if t == nil {
		return
	}
	switch mode {
	case "following":
		t.following.record(elapsed)
	case "saved":
		t.saved.record(elapsed)
	case "", "for-you":
		t.forYou.record(elapsed)
	default:
		return
	}
	if reused && err == nil {
		t.reusedSnapshot.Add(1)
	}
	if err == nil {
		return
	}
	var api apiError
	if errors.As(err, &api) {
		switch api.Status {
		case http.StatusServiceUnavailable, http.StatusTooManyRequests:
			t.limited.Add(1)
		case http.StatusConflict:
			t.settingRace.Add(1)
		default:
			if api.Status >= 500 {
				t.failed.Add(1)
			}
		}
	} else if !errors.Is(err, context.Canceled) {
		t.failed.Add(1)
	}
}

func (s *server) reportUpdatesServiceTelemetry(ctx context.Context) {
	t := s.updatesTelemetry
	if t == nil {
		return
	}
	ticker := time.NewTicker(time.Minute)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
			first, following, saved := t.forYou.drain(), t.following.drain(), t.saved.drain()
			discovery := t.discovery.drain()
			discoveryShed, discoveryTimeout := t.discoveryShed.Swap(0), t.discoveryTimeout.Swap(0)
			documentErrors, documentRetries := t.documentBatchErrors.Swap(0), t.documentRetries.Swap(0)
			authorErrors, corpusErrors := t.documentAuthorRepairErrors.Swap(0), t.documentCorpusRepairErrors.Swap(0)
			stats := map[string]any{
				"documentBatchErrors": documentErrors, "documentRetries": documentRetries,
				"documentAuthorRepairErrors": authorErrors, "documentCorpusRepairErrors": corpusErrors,
				"intervalSeconds": 60, "latencyUpperBoundsMs": updatesTimingMS, "forYou": first, "following": following, "saved": saved,
				"discovery": discovery, "discoveryShed": discoveryShed, "discoveryTimeout": discoveryTimeout,
				"semantic": t.semantic.drain(), "rank": t.ranking.drain(), "persist": t.materialize.drain(),
				"newSnapshots": t.newSnapshot.Swap(0), "reusedSnapshots": t.reusedSnapshot.Swap(0),
				"rankingFallbacks": t.fallbackRank.Swap(0), "overloadOrRateLimit": t.limited.Swap(0),
				"settingsRevisionConflicts": t.settingRace.Swap(0), "errors": t.failed.Swap(0),
			}
			if funnel := t.funnel.take(); len(funnel) != 0 {
				stats["rankFunnel"] = funnel
			}
			if shadow := s.updatesRankShadow.take(); shadow != nil {
				stats["rankShadow"] = shadow
			}
			if cue := s.updatesCueShadow.take(); cue != nil {
				stats["rankCueShadow"] = cue
				stats["rankCueShadowVariant"] = s.cueShadowVariant()
			}
			if ops := s.updatesCueShadow.takeCombinedOperations(); ops != nil {
				stats["rankCombinedOperations"] = ops
				stats["rankCombinedLatencyUpperBoundsMs"] = updatesCombinedLatencyMS
			}
			anyRequests := discoveryShed != 0 || discoveryTimeout != 0 ||
				documentErrors != 0 || documentRetries != 0 || authorErrors != 0 || corpusErrors != 0
			for i := range first {
				if first[i]+following[i]+saved[i]+discovery[i] > 0 {
					anyRequests = true
					break
				}
			}
			if anyRequests || stats["rankFunnel"] != nil || stats["rankShadow"] != nil || stats["rankCueShadow"] != nil || stats["rankCombinedOperations"] != nil {
				if raw, err := json.Marshal(stats); err == nil {
					log.Printf("updates_serving %s", raw)
				}
			}
		}
	}
}
