package main

import (
	"context"
	"log"
	"time"
)

const nativeDirectCallExpiryBatch = 64

// Keep the worker optional on older schemas. The foreground call paths still
// enforce session liveness without the worker or its covering active-call index.
func (s *server) runNativeDirectCallExpiry(ctx context.Context) {
	ticker := time.NewTicker(15 * time.Second)
	defer ticker.Stop()
	indexReady := false
	for ctx.Err() == nil {
		c, cancel := context.WithTimeout(ctx, 4*time.Second)
		var err error
		if !indexReady {
			err = s.db.QueryRowContext(c, `SELECT EXISTS (
 SELECT 1 FROM pg_index WHERE indexrelid=to_regclass('native_direct_calls_live_expiry_idx')
 AND indrelid=to_regclass('direct_calls') AND indisvalid)`).Scan(&indexReady)
		}
		if err == nil && indexReady {
			for i := 0; i < 4 && c.Err() == nil; i++ {
				var count int64
				count, err = s.expireNativeDirectCallBatch(c)
				if err != nil || count < nativeDirectCallExpiryBatch {
					break
				}
			}
		}
		cancel()
		if err != nil && ctx.Err() == nil {
			log.Print("native direct call expiry temporarily unavailable")
		}
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
		}
	}
}

func (s *server) expireNativeDirectCallBatch(ctx context.Context) (int64, error) {
	result, err := s.db.ExecContext(ctx, `WITH expired AS (
 SELECT c.id FROM direct_calls c
 WHERE c.native_caller_session IS NOT NULL AND c.state IN ('ringing','active')
 AND (c.expires_at<=now()
  OR (c.state='active' AND least(c.caller_seen_at,c.callee_seen_at)<=now()-interval '90 seconds')
  OR NOT (`+nativeDirectCallSessionsLive+`))
 ORDER BY c.expires_at,c.id LIMIT $1 FOR UPDATE OF c SKIP LOCKED
 )
 UPDATE direct_calls c SET state='expired',offer=NULL,answer=NULL,revision=c.revision+1,
 ended_at=greatest(c.created_at,least(now(),c.expires_at,
  CASE WHEN c.state='active' THEN least(c.caller_seen_at,c.callee_seen_at)+interval '90 seconds'
  ELSE c.expires_at END))
 FROM expired WHERE c.id=expired.id`, nativeDirectCallExpiryBatch)
	if err != nil {
		return 0, err
	}
	return result.RowsAffected()
}
