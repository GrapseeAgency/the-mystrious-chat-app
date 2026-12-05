package main

import (
 "context"
 "database/sql"
 "net/http"
 "time"
)

type nativeSlowModeError struct { seconds int }
func (e nativeSlowModeError) Error() string { return "Slow mode is on. Wait before sending again." }

func (s *server) nativeSetSlowMode(w http.ResponseWriter, r *http.Request) error {
 privateNativeMessageResponse(w)
 owner, err := s.actor(r)
 if err != nil { return err }
 room := r.PathValue("room")
 if !nativeGroupID(room) || !nativeHistoryID(room) { return fail(http.StatusNotFound, "Group unavailable.") }
 var input struct {
  OwnerID string `json:"userId"`
  Seconds *int `json:"seconds"`
  Expected *int `json:"expectedSeconds,omitempty"`
 }
 if err := decode(w, r, &input); err != nil { return err }
 if input.OwnerID != owner { return fail(http.StatusForbidden, "Account mismatch.") }
 if input.Seconds == nil { return fail(http.StatusBadRequest, "Choose a slow-mode interval.") }
 if !nativeSlowModePreset(*input.Seconds) ||
  input.Expected != nil && !nativeSlowModePreset(*input.Expected) {
  return fail(http.StatusBadRequest, "Choose a supported slow-mode interval.")
 }
 ctx := r.Context()
 tx, err := s.db.BeginTx(ctx, nil)
 if err != nil { return err }
 defer tx.Rollback()
 if err := lockNativeGroup(ctx, tx, r, owner, room, false); err != nil { return err }
 var role string
 if err := tx.QueryRowContext(ctx, "SELECT role FROM native_group_members WHERE room_id=$1 AND account_id=$2 AND left_at IS NULL", room, owner).Scan(&role); err != nil {
  return err
 }
 if role != "admin" { return fail(http.StatusForbidden, "Group admin required.") }
 var previous int
 if err := tx.QueryRowContext(ctx, "SELECT group_slow_mode_seconds FROM rooms WHERE id=$1", room).Scan(&previous); err != nil {
  return err
 }
 if input.Expected != nil && previous != *input.Expected {
  return fail(http.StatusConflict, "Slow mode changed. Review the current setting before choosing again.")
 }
 if _, err := tx.ExecContext(ctx, `UPDATE rooms SET group_slow_mode_seconds=$2,changed_at=now()
  WHERE id=$1 AND group_slow_mode_seconds IS DISTINCT FROM $2`, room, *input.Seconds); err != nil {
  return err
 }
 if err := tx.Commit(); err != nil { return err }
 respond(w, http.StatusOK, map[string]any{"ok":true,"slowModeSeconds":*input.Seconds,
  "slowModeReceiptVersion":1,"userId":owner,"conversationId":room,"previousSeconds":previous})
 return nil
}

func nativeSlowModePreset(seconds int) bool {
 switch seconds {
 case 0, 5, 10, 30, 60, 300: return true
 default: return false
 }
}

// Called only for new sends under the room lock. The reservation is in the
// same transaction as message/media persistence and rolls back with a failure.
// Replays bypass it. Taking the greater timestamp also covers messages sent
// before slow mode was enabled and avoids early sends after soft-deletion.
func reserveNativeGroupSend(ctx context.Context, tx *sql.Tx, room, owner string) error {
 if !nativeGroupID(room) { return nil }
 var seconds int
 var exempt bool
 var last *time.Time
 var now time.Time
 err := tx.QueryRowContext(ctx, `SELECT r.group_slow_mode_seconds,(r.group_broadcast OR g.role='admin'),
   CASE WHEN r.group_slow_mode_seconds>0 AND NOT r.group_broadcast AND g.role<>'admin'
    THEN greatest(t.last_sent_at,(
     SELECT m.created_at FROM messages m WHERE m.room_id=r.id AND m.sender_id=g.account_id
      ORDER BY m.created_at DESC LIMIT 1)) ELSE NULL END,
   clock_timestamp()
  FROM rooms r JOIN native_group_members g ON g.room_id=r.id AND g.account_id=$2 AND g.left_at IS NULL
  LEFT JOIN native_group_send_times t ON t.room_id=g.room_id AND t.account_id=g.account_id
  WHERE r.id=$1`, room, owner).Scan(&seconds, &exempt, &last, &now)
 if err != nil { return err }
 if seconds == 0 || exempt { return nil }
 period := time.Duration(seconds)*time.Second
 if last != nil {
  remaining := min(period, last.Add(period).Sub(now))
  if remaining > 0 {
   return nativeSlowModeError{seconds:int((remaining+time.Second-1)/time.Second)}
  }
 }
 _, err = tx.ExecContext(ctx, `INSERT INTO native_group_send_times(room_id,account_id,last_sent_at)
  VALUES($1,$2,$3) ON CONFLICT(room_id,account_id) DO UPDATE SET last_sent_at=EXCLUDED.last_sent_at`, room, owner, now)
 return err
}
