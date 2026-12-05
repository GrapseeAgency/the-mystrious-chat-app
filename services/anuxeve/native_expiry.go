package main

import "net/http"

func roomExpiryPreset(seconds int) bool {
 switch seconds {
 case 0, 86400, 604800, 2592000: return true
 default: return false
 }
}

// The room timer applies only to new messages; it neither removes existing
// history nor extends a shorter expiry chosen by the sender.
func (s *server) nativeSetDisappearing(w http.ResponseWriter, r *http.Request) error {
 privateNativeMessageResponse(w)
 owner, err := s.actor(r)
 if err != nil { return err }
 room := r.PathValue("room")
 if !nativeHistoryID(room) { return fail(http.StatusBadRequest, "Invalid conversation identity.") }
 var input struct {
  OwnerID string `json:"userId"`
  TTL *int `json:"ttlSeconds"`
  ExpectedTTL *int `json:"expectedTtlSeconds,omitempty"`
  ExpectedRevision *int64 `json:"expectedTtlRevision,omitempty"`
 }
 if err := decode(w, r, &input); err != nil { return err }
 if input.OwnerID != owner { return fail(http.StatusForbidden, "Account mismatch.") }
 if input.TTL == nil { return fail(http.StatusBadRequest, "Choose a disappearing-message timer.") }
 if !roomExpiryPreset(*input.TTL) {
  return fail(http.StatusBadRequest, "Choose a supported disappearing-message timer.")
 }
 reviewed := input.ExpectedTTL != nil && input.ExpectedRevision != nil
 if (input.ExpectedTTL != nil || input.ExpectedRevision != nil) &&
  (!reviewed || !roomExpiryPreset(*input.ExpectedTTL) || *input.ExpectedRevision < 0) {
  return fail(http.StatusBadRequest,"Refresh the disappearing-message timer before changing it.")
 }
 ctx := r.Context()
 tx, err := s.db.BeginTx(ctx, nil)
 if err != nil { return err }
 defer tx.Rollback()
 if err := lockRoom(ctx, tx, r, owner, room, false); err != nil { return err }
 // lockRoom serializes every change, including requests from older clients.
 // A revision on the timer itself detects A→B→A without treating other room
 // edits or new messages as changes to the reviewed setting.
 var previous int
 var before int64
 if err := tx.QueryRowContext(ctx, `SELECT native_expiry_seconds,native_expiry_revision FROM rooms WHERE id=$1`, room).Scan(&previous,&before); err != nil { return err }
 if reviewed && (previous != *input.ExpectedTTL || before != *input.ExpectedRevision) {
  return fail(http.StatusConflict,"The disappearing-message timer changed. Review the new setting before choosing again.")
 }
 after := before
 if previous != *input.TTL {
  // The rooms update trigger provides a committed inbox refresh hint.
  if err := tx.QueryRowContext(ctx, `UPDATE rooms SET native_expiry_seconds=$2,
     changed_at=now()
     WHERE id=$1 RETURNING native_expiry_revision`, room,*input.TTL).Scan(&after); err != nil { return err }
 }
 result, err := nativeSummary(ctx, tx, room, owner)
 if err != nil { return err }
 if err := tx.Commit(); err != nil { return err }
 respond(w, http.StatusOK, map[string]any{"conversation":result,"timerReceipt":map[string]any{
  "version":1,"conversationId":room,"userId":owner,"previousTtlSeconds":previous,"previousTtlRevision":before,
  "ttlSeconds":*input.TTL,"ttlRevision":after,
 }})
 return nil
}
