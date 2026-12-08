package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestUpdatesDiscoveryLaneBoundsWorkAndReleasesOnError(t *testing.T) {
	s := &server{updatesRankSlots: make(chan struct{}, 1), updatesTelemetry: &updatesServiceTelemetry{}}
	if !s.updatesDiscoveryLane.take("first") {
		t.Fatal("first viewer was not admitted")
	}
	defer s.updatesDiscoveryLane.release("first")
	rejected := func(owner string) {
		t.Helper()
		w := httptest.NewRecorder()
		r := httptest.NewRequest(http.MethodGet, "/", nil)
		err := s.withUpdatesDiscovery(w, r, owner, func(*http.Request) error {
			t.Fatal("rejected work entered the query lane")
			return nil
		})
		if got, ok := err.(apiError); !ok || got.Status != http.StatusServiceUnavailable || w.Header().Get("Retry-After") == "" {
			t.Fatalf("unexpected overload response: %v", err)
		}
	}
	rejected("first")
	if !s.updatesDiscoveryLane.take("second") {
		t.Fatal("unrelated viewer could not use the other slot")
	}
	rejected("third")
	if !s.updatesRankOwners.try(s.updatesRankSlots, "third") {
		t.Fatal("discovery consumed ranking capacity")
	}
	s.updatesRankOwners.release(s.updatesRankSlots, "third")

	s.updatesDiscoveryLane.release("second")
	r := httptest.NewRequest(http.MethodGet, "/", nil)
	if err := s.withUpdatesDiscovery(httptest.NewRecorder(), r, "third", func(*http.Request) error {
		return fail(http.StatusNotFound, "Not found.")
	}); err == nil {
		t.Fatal("authoritative error was lost")
	}
	if !s.updatesDiscoveryLane.take("fourth") {
		t.Fatal("slot leaked after a failed request")
	}
	s.updatesDiscoveryLane.release("fourth")
	if got := s.updatesTelemetry.discoveryShed.Load(); got != 2 {
		t.Fatalf("overload counter = %d, want 2", got)
	}
}
