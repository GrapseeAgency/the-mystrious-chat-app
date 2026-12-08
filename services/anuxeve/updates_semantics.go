package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"math"
	"net"
	"net/http"
	"net/url"
	"sort"
	"strings"
	"time"
)

type updatesEmbedder struct {
	endpoint string
	model    string
	client   *http.Client
}

func newUpdatesEmbedder(endpoint, model string) *updatesEmbedder {
	u, err := url.Parse(endpoint)
	if err != nil || u.Scheme != "http" || u.User != nil || u.Fragment != "" || u.RawQuery != "" || u.Path != "/embed" ||
		u.Port() == "" || !nativeCursorID.MatchString(model) {
		return nil
	}
	ip := net.ParseIP(u.Hostname())
	if ip == nil || !ip.IsLoopback() {
		return nil
	}
	return &updatesEmbedder{endpoint, model, &http.Client{Timeout: 8 * time.Second,
		Transport:     &http.Transport{MaxIdleConnsPerHost: 1, MaxConnsPerHost: 1, IdleConnTimeout: 30 * time.Second},
		CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}}
}

func normalizeUpdatesVector(v []float64) bool {
	if len(v) != 384 {
		return false
	}
	var norm float64
	for _, f := range v {
		if math.IsNaN(f) || math.IsInf(f, 0) || math.Abs(f) > 1000 {
			return false
		}
		norm += f * f
	}
	if norm < 1e-12 {
		return false
	}
	norm = math.Sqrt(norm)
	for i := range v {
		v[i] /= norm
	}
	return true
}
func (e *updatesEmbedder) embeddings(ctx context.Context, input []string) ([][]float64, error) {
	if e == nil || len(input) == 0 || len(input) > 16 {
		return nil, errors.New("embedding batch unavailable")
	}
	raw, err := json.Marshal(map[string]any{"model": e.model, "inputs": input})
	if err != nil {
		return nil, err
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, e.endpoint, bytes.NewReader(raw))
	if err != nil {
		return nil, err
	}
	req.Header.Set("Content-Type", "application/json")
	res, err := e.client.Do(req)
	if err != nil {
		return nil, err
	}
	defer res.Body.Close()
	if res.StatusCode != 200 {
		return nil, errors.New("embedding service declined request")
	}
	var body struct {
		Model   string      `json:"model"`
		Vectors [][]float64 `json:"vectors"`
	}
	d := json.NewDecoder(io.LimitReader(res.Body, 1<<20))
	if d.Decode(&body) != nil || d.Decode(new(any)) != io.EOF || body.Model != e.model || len(body.Vectors) != len(input) {
		return nil, errors.New("embedding output mismatch")
	}
	for _, v := range body.Vectors {
		if !normalizeUpdatesVector(v) {
			return nil, errors.New("invalid embedding")
		}
	}
	return body.Vectors, nil
}

type updatesEmbeddingDoc struct{ id, document string }

func (s *server) runUpdatesIndex(ctx context.Context) {
	ticker := time.NewTicker(10 * time.Second)
	defer ticker.Stop()
	for {
		turn, cancel := context.WithTimeout(ctx, 9*time.Second)
		s.updateDiscoveryIndex(turn)
		cancel()
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
		}
	}
}

func (s *server) updateDiscoveryIndex(ctx context.Context) {
	// Repair missing entries after rollout or an account/post becoming public.
	// Skip captionless media; until there's text, recent discovery still covers it.
	rows, err := s.db.QueryContext(ctx, `SELECT p.id FROM update_posts p JOIN accounts a ON a.id=p.author_id
   WHERE p.kind IN ('post','quote') AND p.audience='public' AND NOT a.private_account
   AND p.deleted_at IS NULL AND p.held_at IS NULL AND p.created_at>now()-interval '30 days'
   AND NOT EXISTS(SELECT 1 FROM update_discovery_docs d WHERE d.post_id=p.id)
   AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests r WHERE r.owner_id=p.author_id AND r.processing_started_at IS NOT NULL)
   AND (btrim(p.body)<>'' OR EXISTS(SELECT 1 FROM update_media m WHERE m.post_id=p.id AND btrim(m.description)<>''))
   ORDER BY p.seq DESC LIMIT 24`)
	if err != nil {
		return
	}
	var ids []string
	for rows.Next() {
		var id string
		if rows.Scan(&id) != nil {
			rows.Close()
			return
		}
		ids = append(ids, id)
	}
	err = rows.Err()
	rows.Close()
	if err != nil {
		return
	}
	for _, id := range ids {
		if _, err = s.db.ExecContext(ctx, "SELECT update_refresh_discovery($1)", id); err != nil {
			return
		}
	}
	e := s.updatesEmbedder
	if e == nil {
		return
	}
	rows, err = s.db.QueryContext(ctx, `SELECT d.post_id,d.document FROM update_discovery_docs d
  JOIN update_posts p ON p.id=d.post_id JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
  WHERE d.model IS DISTINCT FROM $1 AND p.audience='public' AND p.deleted_at IS NULL AND p.held_at IS NULL
  AND d.published_at>now()-interval '30 days' ORDER BY d.seq DESC LIMIT 12`, e.model)
	if err != nil {
		return
	}
	var batch []updatesEmbeddingDoc
	var input []string
	for rows.Next() {
		var d updatesEmbeddingDoc
		if rows.Scan(&d.id, &d.document) != nil {
			rows.Close()
			return
		}
		batch = append(batch, d)
		input = append(input, "passage: "+d.document)
	}
	err = rows.Err()
	rows.Close()
	if err != nil {
		return
	}
	if len(batch) > 0 {
		v, err := e.embeddings(ctx, input)
		if err != nil {
			return
		}
		for i, d := range batch {
			raw, err := json.Marshal(v[i])
			if err != nil {
				return
			}
			// Compare exact text after inference. Deletions/restrictions remove the row,
			// so a late job can never reinsert a post or overwrite a newer document.
			_, err = s.db.ExecContext(ctx, `UPDATE update_discovery_docs SET vector=ARRAY(
    SELECT jsonb_array_elements_text($3::jsonb)::real),model=$4,embedded_at=now()
    WHERE post_id=$1 AND document=$2`, d.id, d.document, string(raw), e.model)
			if err != nil {
				return
			}
		}
	}
	rows, err = s.db.QueryContext(ctx, `SELECT t.slug,t.label||' '||coalesce(string_agg(a.term,' ' ORDER BY a.term),'')
  FROM update_topics t LEFT JOIN update_topic_aliases a ON a.topic=t.slug
  WHERE t.enabled AND NOT EXISTS(SELECT 1 FROM update_topic_vectors v WHERE v.topic=t.slug AND v.model=$1)
  GROUP BY t.slug,t.label ORDER BY t.slug LIMIT 12`, e.model)
	if err != nil {
		return
	}
	ids = nil
	input = nil
	for rows.Next() {
		var id, label string
		if rows.Scan(&id, &label) != nil {
			rows.Close()
			return
		}
		ids = append(ids, id)
		input = append(input, "query: "+label)
	}
	err = rows.Err()
	rows.Close()
	if err != nil || len(ids) == 0 {
		return
	}
	v, err := e.embeddings(ctx, input)
	if err != nil {
		return
	}
	for i, id := range ids {
		raw, err := json.Marshal(v[i])
		if err != nil {
			return
		}
		_, err = s.db.ExecContext(ctx, `INSERT INTO update_topic_vectors(topic,model,vector)
 VALUES($1,$2,ARRAY(SELECT jsonb_array_elements_text($3::jsonb)::real)) ON CONFLICT DO NOTHING`, id, e.model, string(raw))
		if err != nil {
			return
		}
	}
}

func (s *server) updatesSemanticIDs(ctx context.Context, owner string) string {
	e := s.updatesEmbedder
	if e == nil {
		return "{}"
	}
	// This optional scorer never writes and cannot delay the mandatory policy checks.
	budget, cancel := context.WithTimeout(ctx, 350*time.Millisecond)
	defer cancel()
	tx, err := s.db.BeginTx(budget, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return "{}"
	}
	defer tx.Rollback()
	rows, err := tx.QueryContext(budget, `SELECT to_json(seed.vector) FROM (
  (SELECT t.vector,1 AS position FROM update_interests i JOIN update_topic_vectors t ON t.topic=i.topic
   WHERE i.viewer_id=$1 AND t.model=$2 AND EXISTS(SELECT 1 FROM update_topics x WHERE x.slug=i.topic AND x.enabled) ORDER BY i.topic LIMIT 8)
  UNION ALL
  (SELECT d.vector,2 AS position FROM update_signals s JOIN update_discovery_docs d ON d.post_id=s.post_id
   LEFT JOIN update_feed_preferences f ON f.viewer_id=s.viewer_id
   WHERE s.viewer_id=$1 AND coalesce(f.learn_from_activity,true) AND s.learning_eligible AND s.kind IN ('save','nod') AND d.model=$2
   AND s.changed_at>greatest(now()-interval '20 days',coalesce(f.learning_reset_at,'-infinity'))
   AND update_visible($1,s.post_id) ORDER BY s.changed_at DESC LIMIT 6)
  ) seed ORDER BY seed.position`, owner, e.model)
	if err != nil {
		return "{}"
	}
	seeds := make([][]float64, 0, 14)
	for rows.Next() {
		var data []byte
		var v []float64
		if rows.Scan(&data) != nil || json.Unmarshal(data, &v) != nil || !normalizeUpdatesVector(v) {
			rows.Close()
			return "{}"
		}
		seeds = append(seeds, v)
	}
	err = rows.Err()
	rows.Close()
	if err != nil || len(seeds) == 0 {
		return "{}"
	}
	var approximate []updatesSemanticHit
	if s.updatesANNEnabled {
		var priorTimeout string
		if err = tx.QueryRowContext(budget, "SELECT current_setting('statement_timeout')").Scan(&priorTimeout); err != nil {
			return "{}"
		}
		if _, attempt := tx.ExecContext(budget, "SAVEPOINT updates_ann_optional"); attempt != nil {
			return "{}"
		}
		_, failure := tx.ExecContext(budget, "SET LOCAL statement_timeout = '140ms'")
		if failure == nil {
			approximate, failure = updatesANNHits(budget, tx, owner, e.model, seeds)
		}
		if failure != nil {
			approximate = nil
			if _, failure = tx.ExecContext(budget, "ROLLBACK TO SAVEPOINT updates_ann_optional"); failure != nil {
				return "{}"
			}
		}
		if _, failure = tx.ExecContext(budget, "RELEASE SAVEPOINT updates_ann_optional"); failure != nil {
			return "{}"
		}
		if _, failure = tx.ExecContext(budget, "SELECT set_config('statement_timeout',$1,true)", priorTimeout); failure != nil {
			return "{}"
		}
		if len(approximate) >= 24 {
			if tx.Commit() != nil {
				return "{}"
			}
			return updatesSemanticArray(approximate)
		}
	}
	rows, err = tx.QueryContext(budget, `SELECT d.post_id,to_json(d.vector),d.seq FROM update_discovery_docs d
  JOIN update_posts p ON p.id=d.post_id JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
  WHERE d.model=$2 AND d.published_at>now()-interval '30 days' AND p.audience='public' AND `+updatesDiscoveryEligible+`
  ORDER BY d.seq DESC LIMIT 600`, owner, e.model)
	if err != nil {
		return updatesSemanticArray(approximate)
	}
	defer rows.Close()
	hits := append(make([]updatesSemanticHit, 0, 120), approximate...)
	for rows.Next() {
		var m updatesSemanticHit
		var raw []byte
		var v []float64
		if rows.Scan(&m.id, &raw, &m.seq) != nil || json.Unmarshal(raw, &v) != nil || !normalizeUpdatesVector(v) {
			return updatesSemanticArray(approximate)
		}
		if len(m.id) != 36 || !nativeCursorID.MatchString(m.id) {
			continue
		}
		m.score = -1
		for _, seed := range seeds {
			var cosine float64
			for i, f := range v {
				cosine += f * seed[i]
			}
			if cosine > m.score {
				m.score = cosine
			}
		}
		// Embedding output is an additional source, not permission and not a guaranteed match.
		if m.score >= 0.72 {
			hits = append(hits, m)
		}
	}
	if rows.Err() != nil {
		return updatesSemanticArray(approximate)
	}
	rows.Close()
	if tx.Commit() != nil {
		return updatesSemanticArray(approximate)
	}
	return updatesSemanticArray(hits)
}
func updatesSemanticArray(hits []updatesSemanticHit) string {
	sort.Slice(hits, func(i, j int) bool {
		if hits[i].score == hits[j].score {
			if hits[i].seq == hits[j].seq {
				return hits[i].id < hits[j].id
			}
			return hits[i].seq > hits[j].seq
		}
		return hits[i].score > hits[j].score
	})
	out := make([]string, 0, 90)
	seen := map[string]bool{}
	for _, h := range hits {
		if len(out) == 90 {
			break
		}
		if !seen[h.id] {
			out = append(out, h.id)
			seen[h.id] = true
		}
	}
	return "{" + strings.Join(out, ",") + "}"
}
