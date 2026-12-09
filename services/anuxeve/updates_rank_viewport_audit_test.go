package main

import (
	"context"
	"fmt"
	"math/rand"
	"slices"
	"testing"
)

type auditViewportState struct {
	following                                              bool
	countAuthors, authorPeak, actorPeak, topicPeak, recent int
	languages                                              map[string]bool
}

// Independently check the emitted order, not the same helper that accepts it.
func auditCombinedViewport(t *testing.T, ids []string, rows map[string]updatesCandidate,
	eligible map[string]string, recent map[string]int) auditViewportState {
	t.Helper()
	authors, actors, topics := map[string]int{}, map[string]int{}, map[string]int{}
	seen, canonical := map[string]bool{}, map[string]bool{}
	out := auditViewportState{languages: map[string]bool{}}
	for _, id := range ids {
		row, known := rows[id]
		lang, allowed := eligible[id]
		if !known || !allowed || seen[id] || canonical[row.canonical] {
			t.Fatalf("output escaped the verified pool or repeated an item: %q", id)
		}
		seen[id], canonical[row.canonical] = true, true
		authors[row.author]++
		actors[row.actor]++
		out.authorPeak = max(out.authorPeak, authors[row.author])
		out.actorPeak = max(out.actorPeak, actors[row.actor])
		if len(row.topics) > 0 {
			topics[row.topics[0]]++
			out.topicPeak = max(out.topicPeak, topics[row.topics[0]])
		}
		if row.originMask&1 != 0 {
			out.following = true
		}
		if lang != "" {
			out.languages[lang] = true
		}
		if recent[id] > 0 {
			out.recent++
		}
	}
	out.countAuthors = len(authors)
	return out
}

func TestUpdatesCombinedViewportAudit(t *testing.T) {
	profiles := []string{"new-reader", "following-heavy", "topic-led", "sparse-topic", "mixed-interests"}
	langs := []string{"en", "es", "ar", "ja", ""}
	matches := []string{"café", "موسيقى", "写真"}
	ctx := context.Background()
	for p, profile := range profiles {
		t.Run(profile, func(t *testing.T) {
			changed, excluded := 0, 0
			for caseNo := 0; caseNo < 64; caseNo++ {
				rng := rand.New(rand.NewSource(int64(3383 + 97*caseNo + 823*p)))
				n := []int{7, 19, 40, 96, 120, 180, 300, 15}[caseNo%8]
				rows := make([]updatesCandidate, n)
				index := make(map[string]updatesCandidate, n)
				language, eligible := map[string]string{}, map[string]string{}
				docs, exposure := map[string]string{}, map[string]int{}
				for i := range rows {
					id := fmt.Sprintf("post%03d", i)
					author := fmt.Sprintf("author%d", rng.Intn(5+p*4))
					actor := author
					if rng.Intn(3) == 0 {
						actor = fmt.Sprintf("resharer%d", rng.Intn(3))
					}
					l := langs[rng.Intn(len(langs))]
					f := []float64{0, 0, 0, 0, 0}
					if l != "" {
						f[4] = 1
					}
					r := updatesCandidate{id: id, author: author, actor: actor, canonical: id,
						score: 6 + float64(rng.Intn(170))/100, seq: int64(i + 1), features: f,
						emerging: rng.Intn(6) == 0}
					if p == 1 && i%3 == 1 {
						r.originMask = 1
					}
					if p != 3 || rng.Intn(4) == 0 {
						r.topics = []string{fmt.Sprintf("topic%d", rng.Intn(4+p))}
					}
					if i > 2 && rng.Intn(8) == 0 {
						r.canonical = rows[rng.Intn(i)].canonical
					}
					language[id] = l
					rows[i], index[id] = r, r
				}
				first, err := selectUpdatesSlate(ctx, rows, updatesRankShadowDepth)
				if err != nil {
					t.Fatal(err)
				}
				ranked := slices.Clone(rows)
				slices.SortFunc(ranked, func(a, b updatesCandidate) int {
					if a.score > b.score {
						return -1
					}
					if a.score < b.score {
						return 1
					}
					if a.seq > b.seq {
						return -1
					}
					if a.seq < b.seq {
						return 1
					}
					return 0
				})
				for _, id := range updatesExposurePool(first, ranked) {
					if !slices.Contains(first, id) && rng.Intn(4) == 0 {
						excluded++
						continue
					}
					eligible[id] = language[id]
					if rng.Intn(2) == 0 {
						docs[id] = matches[rng.Intn(len(matches))] + " fictional material"
					}
					if rng.Intn(4) == 0 {
						exposure[id] = 1 + rng.Intn(9)
					}
				}
				cold := p == 0 && caseNo%2 == 0
				in := updatesCombinedInput{Cold: cold, Eligible: eligible, Exposure: exposure}
				if !cold {
					in.Cues = updatesCueInput{UnicodeTerms: matches, Documents: docs}
				}
				verified := in.verifiedRows(first, ranked)
				if len(verified) > 96 {
					t.Fatal("exceeded candidate read budget")
				}
				out, err := updatesCombinedSlate(ctx, first, verified, in)
				if err != nil || len(out.ids) != len(first) {
					t.Fatalf("shape changed for case %d: %v", caseNo, err)
				}
				if !slices.Equal(first, out.ids) {
					changed++
				}
				for _, depth := range []int{min(5, len(first)), len(first)} {
					a := auditCombinedViewport(t, first[:depth], index, eligible, exposure)
					b := auditCombinedViewport(t, out.ids[:depth], index, eligible, exposure)
					if b.countAuthors < a.countAuthors || b.authorPeak > a.authorPeak || b.actorPeak > a.actorPeak ||
						b.recent > a.recent || b.topicPeak > a.topicPeak || a.following && !b.following {
						t.Fatalf("case %d depth %d weakened the viewport: baseline=%+v candidate=%+v", caseNo, depth, a, b)
					}
					for l := range a.languages {
						if !b.languages[l] {
							t.Fatalf("case %d depth %d lost a preferred language", caseNo, depth)
						}
					}
				}
			}
			if changed == 0 || excluded == 0 {
				t.Fatalf("profile did not exercise valid changes and removals: %d/%d", changed, excluded)
			}
			t.Logf("64 fictional cases; %d changed safely; %d excluded candidates remained out", changed, excluded)
		})
	}
}
