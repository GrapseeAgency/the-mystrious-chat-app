package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"sort"
)

// Limit exact pairwise comparison to a small promising pool of public
// vectors. Beyond it the established author/topic and fingerprint rules hold.
func attachUpdatesDiversityVectors(ctx context.Context, tx *sql.Tx, owner, model string, rows []updatesCandidate) error {
	if model == "" || len(rows) < 2 {
		return nil
	}
	order := make([]int, 0, len(rows))
	for i := range rows {
		order = append(order, i)
	}
	sort.Slice(order, func(i, j int) bool {
		a, b := rows[order[i]], rows[order[j]]
		if a.score == b.score {
			return a.seq > b.seq
		}
		return a.score > b.score
	})
	if len(order) > 96 {
		order = order[:96]
	}
	ids := make([]string, 0, len(order))
	positions := make(map[string]int, len(order))
	for _, i := range order {
		ids = append(ids, rows[i].id)
		positions[rows[i].id] = i
	}
	payload, err := json.Marshal(ids)
	if err != nil {
		return err
	}
	v, err := tx.QueryContext(ctx, `SELECT d.post_id,to_json(d.vector) FROM update_discovery_docs d
  JOIN update_posts p ON p.id=d.post_id JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
  JOIN jsonb_array_elements_text($3::jsonb) expected(id) ON expected.id=d.post_id
  WHERE d.model=$2 AND EXISTS(SELECT 1 FROM update_embedding_runtime WHERE singleton AND model=$2)
   AND d.vector IS NOT NULL AND p.audience='public' AND `+updatesDiscoveryEligible, owner, model, string(payload))
	if err != nil {
		return err
	}
	defer v.Close()
	for v.Next() {
		var id string
		var raw []byte
		if err = v.Scan(&id, &raw); err != nil {
			return err
		}
		var data []float64
		if json.Unmarshal(raw, &data) == nil && normalizeUpdatesVector(data) {
			rows[positions[id]].vector = data
		}
	}
	return v.Err()
}

func updatesMaxSimilarity(selected []float64, remaining []updatesCandidate, maxSimilarity []float64) {
	if len(selected) != 384 {
		return
	}
	for i, c := range remaining {
		if len(c.vector) != 384 {
			continue
		}
		var score float64
		for j, f := range c.vector {
			score += selected[j] * f
		}
		if score > maxSimilarity[i] {
			maxSimilarity[i] = score
		}
	}
}
