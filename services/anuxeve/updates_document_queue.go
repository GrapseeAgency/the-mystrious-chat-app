package main

import (
	"context"
	"database/sql"
	"errors"
	"math/rand/v2"
	"time"
)

func (s *server) repairUpdatesDocuments(ctx context.Context) error {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if _, err = tx.ExecContext(ctx, `INSERT INTO update_document_rebuild(singleton,next_before) VALUES(true,9223372036854775807)
  ON CONFLICT DO NOTHING`); err != nil {
		return err
	}
	var before int64
	var done bool
	err = tx.QueryRowContext(ctx, "SELECT next_before,done FROM update_document_rebuild WHERE singleton FOR UPDATE SKIP LOCKED").Scan(&before, &done)
	if errors.Is(err, sql.ErrNoRows) || done {
		return nil
	}
	if err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `WITH batch AS MATERIALIZED (
  SELECT p.id,p.seq,p.author_id FROM update_posts p WHERE p.seq<$1 AND p.audience='public' AND p.kind IN ('post','quote')
   AND p.deleted_at IS NULL AND p.held_at IS NULL AND p.created_at>now()-interval '90 days' ORDER BY p.seq DESC LIMIT 128
 ), queued AS (
  INSERT INTO update_document_jobs(post_id) SELECT b.id FROM batch b JOIN accounts a ON a.id=b.author_id AND NOT a.private_account
   WHERE NOT EXISTS(SELECT 1 FROM update_discovery_docs d WHERE d.post_id=b.id)
    AND NOT EXISTS(SELECT 1 FROM native_account_deletion_requests r WHERE r.owner_id=a.id AND r.processing_started_at IS NOT NULL)
   ON CONFLICT DO NOTHING
 ) UPDATE update_document_rebuild SET next_before=coalesce((SELECT min(seq) FROM batch),0),
  done=(SELECT count(*)<128 FROM batch) WHERE singleton`, before)
	if err != nil {
		return err
	}
	return tx.Commit()
}

func (s *server) repairUpdatesAuthorDocuments(ctx context.Context) error {
	// The author job is a cursor, not a potentially unbounded insert in the
	// account privacy transaction. Serialize with that transition via account first.
	var author string
	err := s.db.QueryRowContext(ctx, "SELECT author_id FROM update_document_author_jobs ORDER BY enqueued_at,author_id LIMIT 1").Scan(&author)
	if errors.Is(err, sql.ErrNoRows) {
		return nil
	}
	if err != nil {
		return err
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	var private bool
	err = tx.QueryRowContext(ctx, "SELECT private_account FROM accounts WHERE id=$1 FOR SHARE SKIP LOCKED", author).Scan(&private)
	if errors.Is(err, sql.ErrNoRows) {
		return nil
	}
	if err != nil {
		return err
	}
	var before int64
	err = tx.QueryRowContext(ctx, "SELECT next_before FROM update_document_author_jobs WHERE author_id=$1 FOR UPDATE SKIP LOCKED", author).Scan(&before)
	if errors.Is(err, sql.ErrNoRows) {
		return nil
	}
	if err != nil {
		return err
	}
	var erasing bool
	if err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM native_account_deletion_requests WHERE owner_id=$1 AND processing_started_at IS NOT NULL)", author).Scan(&erasing); err != nil {
		return err
	}
	count := 0
	next := before
	if !private && !erasing {
		err = tx.QueryRowContext(ctx, `WITH batch AS MATERIALIZED (
    SELECT p.id,p.seq FROM update_posts p WHERE p.author_id=$1 AND p.seq<$2 AND p.audience='public'
     AND p.kind IN ('post','quote') AND p.deleted_at IS NULL AND p.held_at IS NULL
     AND p.created_at>now()-interval '90 days' ORDER BY p.seq DESC LIMIT 64
   ), queued AS (
    INSERT INTO update_document_jobs(post_id) SELECT b.id FROM batch b
     WHERE NOT EXISTS(SELECT 1 FROM update_discovery_docs d WHERE d.post_id=b.id) ON CONFLICT DO NOTHING
   ) SELECT count(*),coalesce(min(seq),0) FROM batch`, author, before).Scan(&count, &next)
		if err != nil {
			return err
		}
	}
	if count < 64 {
		_, err = tx.ExecContext(ctx, "DELETE FROM update_document_author_jobs WHERE author_id=$1", author)
	} else {
		_, err = tx.ExecContext(ctx, "UPDATE update_document_author_jobs SET next_before=$2,enqueued_at=clock_timestamp() WHERE author_id=$1", author, next)
	}
	if err != nil {
		return err
	}
	return tx.Commit()
}

func (s *server) runUpdatesDocumentBatch(ctx context.Context) error {
	token, err := randomHex(18)
	if err != nil {
		return err
	}
	rows, err := s.db.QueryContext(ctx, `WITH picked AS (
  SELECT post_id FROM update_document_jobs WHERE available_at<=now() AND (lease_until IS NULL OR lease_until<=now())
  ORDER BY available_at,post_id LIMIT 16 FOR UPDATE SKIP LOCKED
 ) UPDATE update_document_jobs j SET lease_token=$1,lease_until=clock_timestamp()+interval '30 seconds'
 FROM picked p WHERE j.post_id=p.post_id RETURNING j.post_id`, token)
	if err != nil {
		return err
	}
	ids := make([]string, 0, 16)
	for rows.Next() {
		var id string
		if err = rows.Scan(&id); err != nil {
			rows.Close()
			return err
		}
		ids = append(ids, id)
	}
	err = rows.Err()
	rows.Close()
	if err != nil {
		return err
	}
	for _, id := range ids {
		if ctx.Err() != nil {
			return ctx.Err()
		}
		// Refresh locks account then post, and checks today's eligibility. A stale
		// lease cannot acknowledge a newer queue item or recreate withdrawn content.
		tx, err := s.db.BeginTx(ctx, nil)
		if err != nil {
			return err
		}
		_, err = tx.ExecContext(ctx, "SET LOCAL lock_timeout='300ms'")
		if err == nil {
			_, err = tx.ExecContext(ctx, "SELECT update_refresh_discovery($1)", id)
		}
		if err == nil {
			_, err = tx.ExecContext(ctx, "DELETE FROM update_document_jobs WHERE post_id=$1 AND lease_token=$2", id, token)
		}
		if err == nil {
			err = tx.Commit()
		} else {
			_ = tx.Rollback()
		}
		if err != nil {
			if ctx.Err() != nil {
				return ctx.Err()
			}
			if _, retryErr := s.db.ExecContext(ctx, `UPDATE update_document_jobs SET lease_token=NULL,lease_until=NULL,
    attempts=least(10,attempts+1),available_at=clock_timestamp()+make_interval(secs=>least(60,2*power(2,least(5,attempts)))::double precision)
    WHERE post_id=$1 AND lease_token=$2`, id, token); retryErr != nil {
				return retryErr
			}
			if t := s.updatesTelemetry; t != nil {
				t.documentRetries.Add(1)
			}
		}
	}
	return nil
}

const updatesDocumentPoll = 4 * time.Second
const updatesDocumentMaxPoll = 48 * time.Second

func nextUpdatesDocumentPoll(previous time.Duration, failed bool) time.Duration {
	if !failed {
		return updatesDocumentPoll
	}
	return min(max(previous, updatesDocumentPoll)*2, updatesDocumentMaxPoll)
}

func (s *server) runUpdatesIndex(ctx context.Context) {
	delay := updatesDocumentPoll
	var nextRepair time.Time
	for ctx.Err() == nil {
		batch, cancel := context.WithTimeout(ctx, 3*time.Second)
		err := s.runUpdatesDocumentBatch(batch)
		cancel()
		if ctx.Err() != nil {
			return
		}
		t := s.updatesTelemetry
		if err != nil && t != nil {
			t.documentBatchErrors.Add(1)
		}
		delay = nextUpdatesDocumentPoll(delay, err != nil)
		if err == nil && !time.Now().Before(nextRepair) {
			// A blocked legacy repair must not consume the author-repair budget.
			// Repair remains sequential so one primary transaction is used at a time.
			author, stopAuthor := context.WithTimeout(ctx, 900*time.Millisecond)
			authorErr := s.repairUpdatesAuthorDocuments(author)
			stopAuthor()
			corpus, stopCorpus := context.WithTimeout(ctx, 900*time.Millisecond)
			corpusErr := s.repairUpdatesDocuments(corpus)
			stopCorpus()
			if t != nil && ctx.Err() == nil {
				if authorErr != nil {
					t.documentAuthorRepairErrors.Add(1)
				}
				if corpusErr != nil {
					t.documentCorpusRepairErrors.Add(1)
				}
			}
			nextRepair = time.Now().Add(16 * time.Second)
		}
		// Schedule from completion rather than catching up with pending ticks.
		// Per-replica jitter avoids synchronized attempts after database recovery.
		jitter := time.Duration(rand.Int64N(int64(delay / 4)))
		timer := time.NewTimer(delay + jitter)
		select {
		case <-ctx.Done():
			timer.Stop()
			return
		case <-timer.C:
		}
	}
}
