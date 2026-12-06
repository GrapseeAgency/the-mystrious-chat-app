package main

import (
	"context"
	"log"
	"time"
)

const nativeGroupCallExpiryBatch = 24

func (s *server) runNativeGroupCallExpiry(ctx context.Context) {
	ticker := time.NewTicker(15 * time.Second)
	defer ticker.Stop()
	for ctx.Err() == nil {
		c, cancel := context.WithTimeout(ctx, 4*time.Second)
		for i := 0; i < 4 && c.Err() == nil; i++ {
			count, err := s.expireNativeGroupCallBatch(c)
			if err != nil {
				if ctx.Err() == nil {
					log.Print("native group call expiry temporarily unavailable")
				}
				break
			}
			if count < nativeGroupCallExpiryBatch {
				break
			}
		}
		cancel()
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
		}
	}
}

func (s *server) expireNativeGroupCallBatch(ctx context.Context) (int, error) {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return 0, err
	}
	defer tx.Rollback()
	// Lock only the room, in the same order relative to call/member rows as
	// the foreground paths. Recheck under that lock before removing anything.
	rows, err := tx.QueryContext(ctx, `SELECT r.id FROM native_group_calls c JOIN rooms r ON r.id=c.room_id
 WHERE c.expires_at<=now() OR r.retired_at IS NOT NULL
 OR NOT EXISTS(SELECT 1 FROM native_group_call_members g WHERE g.call_id=c.id)
 OR EXISTS(SELECT 1 FROM native_group_call_members g WHERE g.call_id=c.id AND NOT (`+nativeGroupCallMemberLive+`))
 ORDER BY c.expires_at,c.id LIMIT $1 FOR UPDATE OF r SKIP LOCKED`, nativeGroupCallExpiryBatch)
	if err != nil {
		return 0, err
	}
	defer rows.Close()
	rooms := make([]string, 0, nativeGroupCallExpiryBatch)
	for rows.Next() {
		var id string
		if err := rows.Scan(&id); err != nil {
			return 0, err
		}
		rooms = append(rooms, id)
	}
	if err = rows.Err(); err != nil {
		return 0, err
	}
	if err = rows.Close(); err != nil {
		return 0, err
	}
	if len(rooms) > 0 {
		if err = pruneNativeGroupCallRooms(ctx, tx, rooms); err != nil {
			return 0, err
		}
	}
	if err = tx.Commit(); err != nil {
		return 0, err
	}
	return len(rooms), nil
}
