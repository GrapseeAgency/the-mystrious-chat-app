package main

import (
	"context"
	"slices"
	"testing"
)

func TestUpdatesExactMediaDiversityKeepsRepeatedPostsEligible(t *testing.T) {
	rows := []updatesCandidate{
		{id: "first", canonical: "first", author: "a", actor: "a", score: 10, mediaKey: "same"},
		{id: "reupload", canonical: "reupload", author: "b", actor: "b", score: 9, mediaKey: "same"},
		{id: "different", canonical: "different", author: "c", actor: "c", score: 7, mediaKey: "different"},
	}
	got, err := selectUpdatesSlate(context.Background(), rows, 3)
	if err != nil || !slices.Equal(got, []string{"first", "different", "reupload"}) {
		t.Fatalf("unexpected order %v, err=%v", got, err)
	}
	rows[1].mediaKey = ""
	got, err = selectUpdatesSlate(context.Background(), rows, 3)
	if err != nil || !slices.Equal(got, []string{"first", "reupload", "different"}) {
		t.Fatalf("missing fingerprints must not affect rank: %v, err=%v", got, err)
	}
}
