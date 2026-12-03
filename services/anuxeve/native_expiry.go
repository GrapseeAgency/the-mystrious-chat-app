package main

import "net/http"

// The room timer applies only to new messages; it neither removes existing
// history nor extends a shorter expiry chosen by the sender.
func (s *server) nativeSetDisappearing(w http.ResponseWriter, r *http.Request) error {
 owner, err := s.actor(r)
 if err != nil { return err }
 room := r.PathValue("room")
 if !nativeHistoryID(room) { return fail(http.StatusBadRequest, "Invalid conversation identity.") }
 var input struct {
  OwnerID string `json:"userId"`
  TTL *int `json:"ttlSeconds"`
 }
 if err := decode(w, r, &input); err != nil { return err }
 if input.OwnerID != owner { return fail(http.StatusForbidden, "Account mismatch.") }
 if input.TTL == nil { return fail(http.StatusBadRequest, "Choose a disappearing-message timer.") }
 switch *input.TTL {
 case 0, 86400, 604800, 2592000:
 default:
  return fail(http.StatusBadRequest, "Choose a supported disappearing-message timer.")
 }
 ctx := r.Context()
 tx, err := s.db.BeginTx(ctx, nil)
 if err != nil { return err }
 defer tx.Rollback()
 if err := lockRoom(ctx, tx, r, owner, room, false); err != nil { return err }
 // The rooms update trigger provides a committed inbox refresh hint.
 if _, err := tx.ExecContext(ctx, `UPDATE rooms SET native_expiry_seconds=$2,changed_at=now()
  WHERE id=$1 AND native_expiry_seconds IS DISTINCT FROM $2`, room, *input.TTL); err != nil { return err }
 result, err := nativeSummary(ctx, tx, room, owner)
 if err != nil { return err }
 if err := tx.Commit(); err != nil { return err }
 respond(w, http.StatusOK, map[string]any{"conversation": result})
 return nil
}
