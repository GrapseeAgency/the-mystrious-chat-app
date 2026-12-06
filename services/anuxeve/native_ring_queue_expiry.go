package main

import (
	"context"
	"log"
	"time"
)

const nativeRingQueueExpiryBatch = 128

// Retire expired notification jobs whether or not push is configured.
// Use separate budgets for both queues so a delayed group backlog cannot
// starve the direct-call queue or block the unrelated hourly maintenance.
func (s *server) runNativeRingQueueExpiry(ctx context.Context) {
	ticker := time.NewTicker(20 * time.Second)
	defer ticker.Stop()
	for ctx.Err() == nil {
		for _, direct := range []bool{true, false} {
			budget, cancel := context.WithTimeout(ctx, 3*time.Second)
			for count := 0; count < 8 && budget.Err() == nil; count++ {
				n, err := s.expireNativeRingQueueBatch(budget, direct)
				if err != nil {
					if ctx.Err() == nil {
						log.Print("native call ring queue expiry temporarily unavailable")
					}
					break
				}
				if n < nativeRingQueueExpiryBatch {
					break
				}
			}
			cancel()
		}
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
		}
	}
}

func (s *server) expireNativeRingQueueBatch(ctx context.Context, direct bool) (int64, error) {
	queue := nativeRingQueue(direct)
	result, err := s.db.ExecContext(ctx, `WITH expired AS (
 SELECT q.call_id,q.device_id FROM `+queue+` q
 WHERE q.expires_at<=statement_timestamp()
 ORDER BY q.expires_at,q.call_id,q.device_id LIMIT $1 FOR UPDATE OF q SKIP LOCKED
 )
 DELETE FROM `+queue+` q USING expired
 WHERE q.call_id=expired.call_id AND q.device_id=expired.device_id
 AND q.expires_at<=statement_timestamp()`, nativeRingQueueExpiryBatch)
	if err != nil {
		return 0, err
	}
	return result.RowsAffected()
}
