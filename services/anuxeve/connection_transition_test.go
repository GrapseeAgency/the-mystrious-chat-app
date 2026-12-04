package main

import (
	"math"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestConnectionLifecycle(t *testing.T) {
	current := connectionRow{State: "none"}
	move := func(actor, action string, prior int64) {
		t.Helper()
		next, err := connectionTransition(current, actor, action, prior)
		if err != nil {
			t.Fatalf("%s at %d: %v", action, prior, err)
		}
		if next.Revision != prior+1 {
			t.Fatalf("revision is %d, expected %d", next.Revision, prior+1)
		}
		current = next
	}
	refuse := func(actor, action string, prior int64) {
		t.Helper()
		next, err := connectionTransition(current, actor, action, prior)
		if err == nil || next != current {
			t.Fatalf("%s at %d changed a forbidden state", action, prior)
		}
	}
	move("a", "spark", 0)
	if current.view("a") != "outgoing" || current.view("b") != "incoming" {
		t.Fatal("pending pair has the wrong direction")
	}
	refuse("a", "accept", 1)
	refuse("b", "spark", 1)
	refuse("a", "spark", 0)
	refuse("b", "cancel", 1)
	move("b", "accept", 1)
	if current.view("a") != "connected" || current.view("b") != "connected" {
		t.Fatal("acceptance is not mutual")
	}
	refuse("a", "cancel", 2)
	move("b", "remove", 2)
	if current.State != "none" || current.Requester != nil {
		t.Fatal("disconnect retained a requester")
	}
	move("a", "spark", 3)
	move("a", "cancel", 4)
	refuse("b", "accept", 4)
	move("b", "spark", 5)
	move("a", "decline", 6)
	if current.State != "none" || current.Requester != nil {
		t.Fatal("decline retained a requester")
	}
}

func TestConnectionRevisionExhaustion(t *testing.T) {
	current := connectionRow{State: "none", Revision: math.MaxInt64}
	next, err := connectionTransition(current, "a", "spark", current.Revision)
	if err == nil || next != current {
		t.Fatal("overflowed or reused a revision")
	}
}

func TestConnectionCountRequiresAuthentication(t *testing.T) {
	s := &server{}
	mux := http.NewServeMux()
	route(mux, "GET /api/anuxeve/connections/incoming-count", s.incomingConnectionCount)
	out := httptest.NewRecorder()
	mux.ServeHTTP(out, httptest.NewRequest(http.MethodGet, "/api/anuxeve/connections/incoming-count?ownerId=another-account", nil))
	if out.Code != http.StatusUnauthorized {
		t.Fatalf("expected 401, got %d", out.Code)
	}
}

func TestFlarePreservesSignalThroughAcceptance(t *testing.T) {
	pending, err := connectionTransition(connectionRow{State: "none"}, "a", "flare", 0)
	if err != nil || pending.SignalKind != "flare" || pending.view("b") != "incoming" {
		t.Fatal("wrong Flare pending state")
	}
	accepted, err := connectionTransition(pending, "b", "accept", 1)
	if err != nil || accepted.SignalKind != "flare" || accepted.view("a") != "connected" {
		t.Fatal("Flare did not survive acceptance")
	}
	removed, err := connectionTransition(accepted, "a", "remove", 2)
	if err != nil || removed.Requester != nil || removed.SignalKind != "spark" || removed.State != "none" {
		t.Fatal("removal retained previous signal")
	}
}
