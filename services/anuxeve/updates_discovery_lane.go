package main

import (
	"context"
	"net/http"
	"sync"
	"time"
)

// Discovery can use at most two slots per process and one per viewer.
// It does not acquire the ranking or snapshot-reuse slots.
type updatesDiscoveryLane struct {
	init   sync.Once
	slots  chan struct{}
	owners updatesRankOwners
}

func (g *updatesDiscoveryLane) take(owner string) bool {
	g.init.Do(func() { g.slots = make(chan struct{}, 2) })
	return g.owners.try(g.slots, owner)
}

func (g *updatesDiscoveryLane) release(owner string) {
	g.owners.release(g.slots, owner)
}

func (s *server) withUpdatesDiscovery(w http.ResponseWriter, r *http.Request, owner string, run func(*http.Request) error) error {
	parent := r.Context()
	if err := parent.Err(); err != nil {
		return err
	}
	t := s.updatesTelemetry
	if !s.updatesDiscoveryLane.take(owner) {
		if t != nil {
			t.discoveryShed.Add(1)
		}
		return updatesFeedBusy(w)
	}
	defer s.updatesDiscoveryLane.release(owner)
	ctx, cancel := context.WithTimeout(parent, 850*time.Millisecond)
	defer cancel()
	start := time.Now()
	err := run(r.WithContext(ctx))
	if t != nil {
		t.discovery.record(time.Since(start))
	}
	if updatesProjectionTimedOut(parent, ctx, err) {
		if t != nil {
			t.discoveryTimeout.Add(1)
		}
		return updatesFeedBusy(w)
	}
	return err
}
