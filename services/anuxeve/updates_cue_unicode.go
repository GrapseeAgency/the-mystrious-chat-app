package main

import (
	"strings"
	"unicode"
	"unicode/utf8"

	"golang.org/x/text/cases"
	"golang.org/x/text/unicode/norm"
)

const (
	updatesCueUnicodeV3     = "cue-unicode-v3"
	updatesUnicodeCueBudget = 3
	updatesUnicodeAliasRead = 12
)

type updatesUnicodeAlias struct {
	phrase string
	cjk    bool
}

func updatesNormalizedCueWords(fold cases.Caser, text string) []string {
	normalized := norm.NFC.String(fold.String(norm.NFC.String(text)))
	return updatesCueFullWord.FindAllString(normalized, -1)
}

func updatesUnicodeAliases(raw []string) []updatesUnicodeAlias {
	fold := cases.Fold()
	seen := map[string]bool{}
	aliases := make([]updatesUnicodeAlias, 0, updatesUnicodeAliasRead)
	for _, text := range raw[:min(len(raw), updatesUnicodeAliasRead)] {
		if !utf8.ValidString(text) || utf8.RuneCountInString(text) > 48 {
			continue
		}
		words := updatesNormalizedCueWords(fold, text)
		if len(words) == 0 || len(words) > 6 {
			continue
		}
		phrase := strings.Join(words, " ")
		letters := 0
		nonASCII, onlyCJK := false, len(words) == 1
		for _, r := range phrase {
			if unicode.IsLetter(r) {
				letters++
				nonASCII = nonASCII || r > unicode.MaxASCII
			}
			if !unicode.In(r, unicode.Han, unicode.Hiragana, unicode.Katakana) && r != 'ー' {
				onlyCJK = false
			}
		}
		if letters < 2 || !nonASCII || seen[phrase] {
			continue
		}
		seen[phrase] = true
		aliases = append(aliases, updatesUnicodeAlias{phrase: phrase, cjk: onlyCJK})
	}
	return aliases
}

// Keep the existing ASCII scorer unchanged. Additional non-ASCII cues can
// contribute only once per post, within the same bounded hydrated pool.
// Unspaced CJK text uses a conservative literal, multi-character match, not
// dictionary segmentation or translation.
func updatesRankWithUnicodeCues(rows []updatesCandidate, in updatesCueInput) []updatesCandidate {
	out := updatesRankWithSpecificity(rows, in.Documents, in.Terms)
	aliases := updatesUnicodeAliases(in.UnicodeTerms)
	if len(aliases) == 0 || len(in.Documents) == 0 {
		return out
	}
	fold := cases.Fold()
	matches := make([]uint16, len(rows))
	var present [updatesUnicodeAliasRead]bool
	for i, row := range rows {
		body, ok := in.Documents[row.id]
		if !ok {
			continue
		}
		doc := " " + strings.Join(updatesNormalizedCueWords(fold, body), " ") + " "
		for a, alias := range aliases {
			if (alias.cjk && strings.Contains(doc, alias.phrase)) ||
				(!alias.cjk && strings.Contains(doc, " "+alias.phrase+" ")) {
				matches[i] |= 1 << a
				present[a] = true
			}
		}
	}
	// Do not spend the scoring budget on earlier aliases absent from the shared
	// pool. The source order is stable and interleaves explicit topics.
	var accepted uint16
	for a, remaining := 0, updatesUnicodeCueBudget; a < len(aliases) && remaining > 0; a++ {
		if present[a] {
			accepted |= 1 << a
			remaining--
		}
	}
	for i, mask := range matches {
		for matched := mask & accepted; matched != 0; matched &= matched - 1 {
			out[i].score += updatesCueMaxTermLift
		}
	}
	return out
}
