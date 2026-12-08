package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"math"
)

type updatesSemanticHit struct {
	id    string
	seq   int64
	score float64
}

func updatesANNReady(ctx context.Context, db *sql.DB) bool {
	var ready bool
	err := db.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname='vector'
  AND CASE WHEN extversion ~ '^[0-9]+[.][0-9]+[.][0-9]+$'
   THEN string_to_array(extversion,'.')::int[] >= ARRAY[0,8,0] ELSE false END)
  AND EXISTS(SELECT 1 FROM pg_index WHERE indexrelid=to_regclass('update_discovery_ann_v1')
    AND indrelid=to_regclass('update_discovery_docs') AND indisvalid AND indisready)`).Scan(&ready)
	return err == nil && ready
}

func updatesANNHits(ctx context.Context, tx *sql.Tx, owner, model string, seeds [][]float64) ([]updatesSemanticHit, error) {
	if len(seeds) > 6 {
		seeds = seeds[:6]
	}
	// Use a single query with independent nearest-neighbor limits for each seed.
	// Iteration resupplies candidates rejected by the model/privacy predicates.
	if _, err := tx.ExecContext(ctx, "SET LOCAL hnsw.iterative_scan = 'strict_order'"); err != nil {
		return nil, err
	}
	if _, err := tx.ExecContext(ctx, "SET LOCAL hnsw.max_scan_tuples = 2400"); err != nil {
		return nil, err
	}
	b, err := json.Marshal(seeds)
	if err != nil {
		return nil, err
	}
	rows, err := tx.QueryContext(ctx, `WITH seeds AS (
  SELECT (j.item::text)::vector(384) AS seed FROM jsonb_array_elements($3::jsonb) AS j(item)
 ), retrieved AS (
  SELECT found.id,found.seq,found.distance FROM seeds CROSS JOIN LATERAL (
   SELECT d.post_id AS id,d.seq,(d.vector::vector(384)) <=> seeds.seed AS distance
   FROM update_discovery_docs d JOIN update_posts p ON p.id=d.post_id
   JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
   WHERE d.vector IS NOT NULL AND d.model=$2 AND d.published_at>now()-interval '30 days'
    AND p.audience='public' AND p.kind IN ('post','quote') AND `+updatesDiscoveryEligible+`
   ORDER BY (d.vector::vector(384)) <=> seeds.seed LIMIT 24
  ) found
 ) SELECT id,max(seq),1-min(distance) AS similarity FROM retrieved GROUP BY id
  HAVING min(distance)<=0.28 ORDER BY similarity DESC,max(seq) DESC,id LIMIT 90`, owner, model, string(b))
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := make([]updatesSemanticHit, 0, 90)
	for rows.Next() {
		var m updatesSemanticHit
		if err = rows.Scan(&m.id, &m.seq, &m.score); err != nil {
			return nil, err
		}
		if len(m.id) == 36 && nativeCursorID.MatchString(m.id) && !math.IsNaN(m.score) && !math.IsInf(m.score, 0) {
			out = append(out, m)
		}
	}
	return out, rows.Err()
}
