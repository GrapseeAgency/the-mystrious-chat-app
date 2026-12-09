package main

import (
	"math"
	"regexp"
	"strings"
)

var updatesCueWord = regexp.MustCompile(`[a-z][a-z0-9]{3,31}`)

// Shared bounded lexical adjustment. Candidates without authorized text
// retain their existing score.
func updatesRankWithSpecificity(rows []updatesCandidate, documents map[string]string, terms []string) []updatesCandidate {
	out := append([]updatesCandidate(nil), rows...)
	available := make(map[string]bool, len(terms))
	for _, term := range terms {
		available[term] = true
	}
	df := make(map[string]int, len(terms))
	counts := make([]map[string]int, len(rows))
	lengths := make([]int, len(rows))
	total, hydrated := 0, 0
	for i, row := range rows {
		text, ok := documents[row.id]
		if !ok {
			continue
		}
		hydrated++
		words := updatesCueWord.FindAllString(strings.ToLower(text), -1)
		lengths[i] = len(words)
		total += len(words)
		counts[i] = make(map[string]int, len(terms))
		for _, word := range words {
			if available[word] {
				if counts[i][word] == 0 {
					df[word]++
				}
				counts[i][word]++
			}
		}
	}
	avg := float64(total) / float64(max(1, hydrated))
	if avg == 0 {
		return out
	}
	raw := make([]float64, len(rows))
	var peak float64
	const k, b = 1.2, 0.75
	for i := range rows {
		norm := k * (1 - b + b*float64(lengths[i])/avg)
		for _, term := range terms {
			tf := float64(counts[i][term])
			if tf == 0 {
				continue
			}
			present := float64(df[term])
			idf := math.Log1p((float64(hydrated) - present + 0.5) / (present + 0.5))
			raw[i] += idf * tf * (k + 1) / (tf + norm)
		}
		peak = max(peak, raw[i])
	}
	if peak > 0 {
		for i := range out {
			out[i].score += 7.5 * raw[i] / peak
		}
	}
	return out
}
