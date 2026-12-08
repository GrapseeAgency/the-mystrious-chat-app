package main

import (
	"context"
	"time"
)

// Cleanup does not depend on the photo-ranking flag: withdrawal survives a
// rollout rollback. Older schemas keep serving while the new function is absent.
func (s *server) pruneUpdatesPhotoSignatures(ctx context.Context) {
	work, cancel := context.WithTimeout(ctx, 750*time.Millisecond)
	defer cancel()
	var ready bool
	if s.db.QueryRowContext(work, "SELECT to_regprocedure('update_clear_withdrawn_photo_signatures()') IS NOT NULL").Scan(&ready) != nil || !ready {
		return
	}
	_, _ = s.db.ExecContext(work, "SELECT update_clear_withdrawn_photo_signatures()")
}
