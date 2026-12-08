package main

import (
	"testing"
	"time"
)

func TestUpdatesDocumentPollResetsAfterFailure(t *testing.T) {
	delay := updatesDocumentPoll
	for _, want := range []time.Duration{8, 16, 32, 48, 48} {
		delay = nextUpdatesDocumentPoll(delay, true)
		if delay != want*time.Second {
			t.Fatalf("poll delay = %s, want %s", delay, want*time.Second)
		}
	}
	if delay = nextUpdatesDocumentPoll(delay, false); delay != updatesDocumentPoll {
		t.Fatalf("healthy worker stayed in backoff: %s", delay)
	}
}
