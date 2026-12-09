package main

import (
	"regexp"
	"slices"
	"strings"
)

const (
	updatesCueSpecificityV1 = "cue-specificity-v1"
	updatesCueGuardedV2     = "cue-guarded-v2"
	updatesCueMaxTermLift   = 1.25
)

var updatesCueFullWord = regexp.MustCompile(`[\pL\pM\pN]+`)

// The experimental guarded arm deliberately keeps the production cue budget
// and exact aliases. A term can only count once per public document; pool
// rarity scales a fixed per-term cap and never normalizes the winner to a
// maximum. This is a scorer, not a spam classifier or eligibility filter.
func updatesRankWithGuardedCues(rows []updatesCandidate, documents map[string]string, terms []string) []updatesCandidate {
	out := slices.Clone(rows)
	var indexes map[string]int
	for _, term := range terms {
		if len(term) > 32 || updatesCueWord.FindString(term) != term || term == "" {
			continue
		}
		if indexes == nil {
			indexes = make(map[string]int, 3)
		}
		if _, seen := indexes[term]; !seen && len(indexes) < 3 {
			indexes[term] = len(indexes)
		}
	}
	if len(indexes) == 0 {
		return out
	}

	// Hydration is already bounded by the caller. Tokenize complete words so
	// an ASCII cue is not mistaken for a substring of a longer Unicode word.
	var counts [3]int
	hydrated := 0
	masks := make([]uint8, len(rows))
	for i, row := range rows {
		text, ok := documents[row.id]
		if !ok {
			continue
		}
		tokens := updatesCueFullWord.FindAllString(strings.ToLower(text), -1)
		if len(tokens) == 0 {
			continue
		}
		hydrated++
		for _, word := range tokens {
			index, match := indexes[word]
			if !match {
				continue
			}
			bit := uint8(1 << index)
			if masks[i]&bit == 0 {
				masks[i] |= bit
				counts[index]++
			}
			if masks[i] == (uint8(1)<<len(indexes))-1 {
				break
			}
		}
	}
	for i, mask := range masks {
		for term := 0; term < len(indexes); term++ {
			if mask&(1<<term) != 0 {
				// Smoothed rarity stays bounded, including a one-document pool.
				rarity := float64(hydrated-counts[term]) / float64(hydrated+2)
				out[i].score += updatesCueMaxTermLift * (0.5 + 0.5*rarity)
			}
		}
	}
	return out
}
