package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"sort"
)

type updatesCapturedArm struct {
	Version    string   `json:"rankVersion"`
	Candidates []string `json:"candidates"`
	Ranking    []string `json:"ranking"`
}

// Pair only the reranker: both arms see one retrieved set in the baseline
// retrieval order. Running two independent requests would introduce data,
// freshness, and retrieval drift into the difference.
func captureUpdatesPair(ctx context.Context, tx *sql.Tx, owner, semanticModel, semantics string, rows []updatesCandidate, model *updatesLinearRankModel, baselineVersion string, out io.Writer) error {
	if len(rows) == 0 {
		return errors.New("paired capture requires at least one eligible candidate")
	}
	sort.Slice(rows, func(i, j int) bool {
		if rows[i].score != rows[j].score {
			return rows[i].score > rows[j].score
		}
		return rows[i].seq > rows[j].seq
	})
	ids := make([]string, 0, len(rows))
	authors := make(map[string]string, len(rows))
	origins := make(map[string]uint8, len(rows))
	for _, row := range rows {
		ids = append(ids, row.id)
		authors[row.id] = row.author
		origins[row.id] = row.originMask
	}
	candidate := append([]updatesCandidate(nil), rows...)
	version := model.apply(candidate, baselineVersion)
	if version != model.payloadID {
		return errors.New("paired capture candidate did not apply")
	}
	if semantics != "{}" {
		// Each arm hydrates its own promising pool, just as serving does,
		// but both hydrate from this same read-only database snapshot.
		if err := attachUpdatesDiversityVectors(ctx, tx, owner, semanticModel, rows); err != nil {
			return err
		}
		if err := attachUpdatesDiversityVectors(ctx, tx, owner, semanticModel, candidate); err != nil {
			return err
		}
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	baselineRanking, err := selectUpdatesSlate(ctx, rows, 300)
	if err != nil {
		return err
	}
	candidateRanking, err := selectUpdatesSlate(ctx, candidate, 300)
	if err != nil {
		return err
	}

	// No timing here: reusing retrieval makes a pair excellent ranking
	// evidence but not two measurements of actual request latency.
	return json.NewEncoder(out).Encode(map[string]any{
		"schema": "updates-reranker-pair-v3", "featureVersion": updatesFeatureVersion, "authors": authors,
		"originMasks": origins,
		"candidateArtifactSHA256": model.payloadSHA,
		"baseline":  updatesCapturedArm{baselineVersion, ids, baselineRanking},
		"candidate": updatesCapturedArm{version, ids, candidateRanking},
	})
}
