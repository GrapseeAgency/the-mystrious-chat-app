package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"time"
)

type updatesEmbeddingDoc struct{ id, document string }

// Backfill scans a finite, durable cursor for the active model. Inserts after
// the cursor passed are already covered by the public document-change trigger.
func (s *server) repairUpdatesEmbeddingQueue(ctx context.Context, model string) error {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	var active string
	err = tx.QueryRowContext(ctx, "SELECT model FROM update_embedding_runtime WHERE singleton AND model=$1 FOR SHARE", model).Scan(&active)
	if errors.Is(err, sql.ErrNoRows) {
		return nil
	}
	if err != nil {
		return err
	}
	if _, err = tx.ExecContext(ctx, `INSERT INTO update_embedding_repair(model,next_before) VALUES($1,9223372036854775807)
  ON CONFLICT DO NOTHING`, model); err != nil {
		return err
	}
	var cursor int64
	var done bool
	err = tx.QueryRowContext(ctx, `SELECT next_before,done FROM update_embedding_repair WHERE model=$1
  FOR UPDATE SKIP LOCKED`, model).Scan(&cursor, &done)
	if errors.Is(err, sql.ErrNoRows) || done {
		return nil
	}
	if err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `WITH batch AS MATERIALIZED (
   SELECT d.post_id,d.seq,d.model FROM update_discovery_docs d
    WHERE d.seq<$2 AND d.published_at>now()-interval '30 days' ORDER BY d.seq DESC LIMIT 96
  ), queued AS (
   INSERT INTO update_embedding_jobs(post_id) SELECT post_id FROM batch WHERE model IS DISTINCT FROM $1
   ON CONFLICT DO NOTHING
  )
  UPDATE update_embedding_repair SET next_before=coalesce((SELECT min(seq) FROM batch),0),
    done=(SELECT count(*)<96 FROM batch) WHERE model=$1`, model, cursor)
	if err != nil {
		return err
	}
	return tx.Commit()
}

func (s *server) claimUpdatesEmbeddingJobs(ctx context.Context, model, lease string) ([]updatesEmbeddingDoc, error) {
	rows, err := s.db.QueryContext(ctx, `WITH candidates AS MATERIALIZED (
   SELECT j.post_id,j.attempts,d.document
   FROM update_embedding_jobs j JOIN update_discovery_docs d ON d.post_id=j.post_id
   JOIN update_posts p ON p.id=d.post_id JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
   WHERE j.available_at<=now() AND (j.lease_until IS NULL OR j.lease_until<=now())
    AND p.audience='public' AND p.deleted_at IS NULL AND p.held_at IS NULL
    AND d.published_at>now()-interval '30 days'
    AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests r WHERE r.owner_id=p.author_id AND r.processing_started_at IS NOT NULL)
    AND EXISTS(SELECT 1 FROM update_embedding_runtime WHERE singleton AND model=$1)
   ORDER BY j.available_at,j.attempts,j.post_id LIMIT 12 FOR UPDATE OF j SKIP LOCKED
 ), picked AS (
   SELECT * FROM candidates WHERE attempts=0 OR NOT EXISTS(SELECT 1 FROM candidates WHERE attempts=0)
   ORDER BY attempts,post_id LIMIT
    (SELECT CASE WHEN coalesce(min(attempts),0)>0 THEN 1 ELSE 12 END FROM candidates)
 ), claimed AS (
   UPDATE update_embedding_jobs j SET lease_token=$2,lease_until=clock_timestamp()+interval '45 seconds'
   FROM picked p WHERE j.post_id=p.post_id RETURNING j.post_id
 ) SELECT p.post_id,p.document FROM picked p JOIN claimed c USING(post_id) ORDER BY p.post_id`, model, lease)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := make([]updatesEmbeddingDoc, 0, 12)
	for rows.Next() {
		var d updatesEmbeddingDoc
		if err = rows.Scan(&d.id, &d.document); err != nil {
			return nil, err
		}
		out = append(out, d)
	}
	return out, rows.Err()
}

func (s *server) retryUpdatesEmbeddingJobs(ctx context.Context, lease string) error {
	// Backoff is bounded and per document. A rejected document retries on its
	// own once older retry work is reached, rather than blocking every new post.
	_, err := s.db.ExecContext(ctx, `UPDATE update_embedding_jobs SET lease_token=NULL,lease_until=NULL,
  attempts=least(12,attempts+1),available_at=clock_timestamp()
   +make_interval(secs=>(least(300,5*power(2,least(6,attempts)))+mod(hashtextextended(post_id,0) & 2147483647,5))::double precision)
  WHERE lease_token=$1`, lease)
	return err
}
func (s *server) settleUpdatesEmbedding(ctx context.Context, model, lease string, doc updatesEmbeddingDoc, v []float64) error {
	raw, err := json.Marshal(v)
	if err != nil {
		return err
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	var active, text string
	err = tx.QueryRowContext(ctx, "SELECT model FROM update_embedding_runtime WHERE singleton AND model=$1 FOR SHARE", model).Scan(&active)
	if errors.Is(err, sql.ErrNoRows) {
		return nil
	}
	if err != nil {
		return err
	}
	// Always take the document lock before the job lock; publication and
	// immediate withdrawal use that same order through the trigger and FK.
	err = tx.QueryRowContext(ctx, "SELECT document FROM update_discovery_docs WHERE post_id=$1 FOR UPDATE", doc.id).Scan(&text)
	if errors.Is(err, sql.ErrNoRows) || err == nil && text != doc.document {
		return nil
	}
	if err != nil {
		return err
	}
	var token string
	err = tx.QueryRowContext(ctx, "SELECT lease_token FROM update_embedding_jobs WHERE post_id=$1 AND lease_token=$2 AND lease_until>now() FOR UPDATE", doc.id, lease).Scan(&token)
	if errors.Is(err, sql.ErrNoRows) {
		return nil
	}
	if err != nil {
		return err
	}
	if _, err = tx.ExecContext(ctx, `UPDATE update_discovery_docs
 SET vector=ARRAY(SELECT jsonb_array_elements_text($2::jsonb)::real),model=$3,embedded_at=clock_timestamp() WHERE post_id=$1`, doc.id, string(raw), model); err != nil {
		return err
	}
	if _, err = tx.ExecContext(ctx, "DELETE FROM update_embedding_jobs WHERE post_id=$1 AND lease_token=$2", doc.id, lease); err != nil {
		return err
	}
	return tx.Commit()
}

func (s *server) runUpdatesEmbeddingBatch(ctx context.Context, e *updatesEmbedder) {
	var active bool
	if err := s.db.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM update_embedding_runtime WHERE singleton AND model=$1)", e.model).Scan(&active); err != nil || !active {
		return
	}
	if s.repairUpdatesEmbeddingQueue(ctx, e.model) != nil {
		return
	}
	lease, err := randomHex(18)
	if err != nil {
		return
	}
	jobs, err := s.claimUpdatesEmbeddingJobs(ctx, e.model, lease)
	if err != nil {
		return
	}
	if len(jobs) == 0 {
		return
	}
	prompts := make([]string, 0, len(jobs))
	for _, j := range jobs {
		prompts = append(prompts, "passage: "+j.document)
	}
	vectors, err := e.embeddings(ctx, prompts)
	if err != nil {
		if ctx.Err() == nil {
			_ = s.retryUpdatesEmbeddingJobs(ctx, lease)
		}
		return // An interrupted worker leaves a lease that another worker can reclaim.
	}
	for i, j := range jobs {
		if err = s.settleUpdatesEmbedding(ctx, e.model, lease, j, vectors[i]); err != nil {
			break
		}
	}
	if ctx.Err() == nil {
		_ = s.retryUpdatesEmbeddingJobs(ctx, lease)
	}
}

func (s *server) runUpdatesEmbeddings(ctx context.Context) {
	ticker := time.NewTicker(3 * time.Second)
	defer ticker.Stop()
	for turn := 0; ; turn++ {
		c, cancel := context.WithTimeout(ctx, 9*time.Second)
		e := s.updatesEmbedder
		if turn%15 == 0 {
			var active bool
			if err := s.db.QueryRowContext(c, "SELECT EXISTS(SELECT 1 FROM update_embedding_runtime WHERE singleton AND model=$1)", e.model).Scan(&active); err == nil && active {
				s.embedUpdatesTopics(c, e)
			}
		} else {
			s.runUpdatesEmbeddingBatch(c, e)
		}
		cancel()
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
		}
	}
}

func reportUpdatesEmbeddingStatus(ctx context.Context, db *sql.DB, out io.Writer) error {
	var report json.RawMessage
	err := db.QueryRowContext(ctx, `SELECT jsonb_build_object(
  'activeModel',(SELECT model FROM update_embedding_runtime WHERE singleton),
  'documentQueued',(SELECT count(*) FROM update_document_jobs),
  'documentReady',(SELECT count(*) FROM update_document_jobs WHERE available_at<=now() AND (lease_until IS NULL OR lease_until<=now())),
  'documentLeased',(SELECT count(*) FROM update_document_jobs WHERE lease_until>now()),
  'documentRetried',(SELECT count(*) FROM update_document_jobs WHERE attempts>0),
  'documentOldestSeconds',(SELECT coalesce(extract(epoch FROM (now()-min(enqueued_at)))::bigint,0) FROM update_document_jobs),
  'authorRebuilds',(SELECT count(*) FROM update_document_author_jobs),
  'queued',count(*),
  'ready',count(*) FILTER(WHERE available_at<=now() AND (lease_until IS NULL OR lease_until<=now())),
  'leased',count(*) FILTER(WHERE lease_until>now()),
  'retried',count(*) FILTER(WHERE attempts>0),
  'oldestQueuedSeconds',coalesce(extract(epoch FROM (now()-min(enqueued_at)))::bigint,0),
  'currentModelIndexed',(SELECT count(*) FROM update_discovery_docs d
    JOIN update_embedding_runtime r ON r.singleton AND r.model=d.model)
 ) FROM update_embedding_jobs`).Scan(&report)
	if err != nil {
		return fmt.Errorf("Updates index status unavailable")
	}
	return json.NewEncoder(out).Encode(report)
}
