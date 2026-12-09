package main

import (
	"context"
	"math"
	"slices"
	"strings"
	"testing"
)

func TestUpdatesGuardedCuesBoundAndInvariance(t *testing.T) {
	rows := []updatesCandidate{
		{id: "words", score: 2, author: "a", seq: 1, canonical: "words"},
		{id: "repeated", score: 2, author: "b", seq: 2, canonical: "repeated"},
		{id: "unicode_fragment", score: 2, author: "c", seq: 3, canonical: "unicode_fragment"},
		{id: "not_hydrated", score: 3, author: "d", seq: 4, canonical: "not_hydrated"},
		{id: "wide", score: 2, author: "e", seq: 5, canonical: "wide"},
	}
	docs := map[string]string{"words": "The garden is quiet.", "repeated": strings.Repeat("garden ", 60),
		"unicode_fragment": "jardéngardené gardening", "wide": "garden seeds compost"}
	terms := []string{"garden", "seeds", "compost", "garden", "other"}
	out := updatesRankWithGuardedCues(rows, docs, terms)
	if out[0].score <= rows[0].score || out[0].score != out[1].score || out[0].score > rows[0].score+updatesCueMaxTermLift {
		t.Fatal("repetition or duplicate aliases changed the single-cue bound")
	}
	if out[2].score != rows[2].score || out[3].score != rows[3].score ||
		out[4].score <= out[0].score || out[4].score > rows[4].score+3*updatesCueMaxTermLift {
		t.Fatal("unexpected partial, unavailable or multi-cue result")
	}
	for i, row := range rows {
		if math.IsNaN(out[i].score) || out[i].id != row.id || out[i].canonical != row.canonical {
			t.Fatal("scorer changed candidate identity or produced a non-finite score")
		}
	}
	if rows[0].score != 2 || rows[4].score != 2 {
		t.Fatal("input mutated")
	}
	r := updatesRankWithGuardedCues(rows, docs, nil)
	got, err := selectUpdatesSlate(context.Background(), r, 5)
	want, werr := selectUpdatesSlate(context.Background(), rows, 5)
	if err != nil || werr != nil || !slices.Equal(got, want) {
		t.Fatal("no cues must preserve exact ordering")
	}
}
