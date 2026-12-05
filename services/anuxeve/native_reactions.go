package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "time"
)

type nativeReactionGroup struct {
 Emoji string `json:"emoji"`
 UserIDs []string `json:"userIds"`
 Count int `json:"count"`
}

func nativeReactions(ctx context.Context, tx *sql.Tx, room, viewer, id string) ([]nativeReactionGroup, error) {
 // This projection is cached by native clients. Keep a masked author's
 // own toggle usable without storing an author association for recipients.
 // Even a live reveal proof does not authorize a durable reaction join.
 rows, err := tx.QueryContext(ctx, `SELECT n.emoji,n.account_id FROM native_message_reactions n
  JOIN messages m ON m.id=n.message_id JOIN rooms r ON r.id=m.room_id
  WHERE r.id=$1 AND m.id=$3
   AND (n.account_id=$2 OR NOT EXISTS(
    SELECT 1 FROM native_mask_messages b JOIN native_mask_sessions masked ON masked.id=b.session_id
    WHERE b.message_id=m.id AND masked.owner_id=n.account_id))
   AND ((r.group_name IS NULL AND n.account_id IN(r.low_id,r.high_id))
    OR EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=n.account_id AND g.left_at IS NULL))
   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=n.account_id)
     OR (b.blocked=$2 AND b.blocker=n.account_id))
  ORDER BY n.emoji COLLATE "C",n.account_id COLLATE "C"`, room, viewer, id)
 if err != nil { return nil, err }
 defer rows.Close()
 out := []nativeReactionGroup{}
 for rows.Next() {
  var emoji, account string
  if err := rows.Scan(&emoji, &account); err != nil { return nil, err }
  if last:=len(out)-1; last>=0 && out[last].Emoji==emoji {
   out[last].UserIDs=append(out[last].UserIDs,account)
   out[last].Count++
  } else {
   out=append(out,nativeReactionGroup{Emoji:emoji,UserIDs:[]string{account},Count:1})
  }
 }
 return out, rows.Err()
}

func (s *server) nativeReactState(w http.ResponseWriter, r *http.Request) error {
 privateNativeMessageResponse(w)
 owner, err := s.actor(r)
 if err != nil { return err }
 id := r.PathValue("message")
 var input struct {
  Owner string `json:"userId"`
  Emoji string `json:"emoji"`
  Present *bool `json:"present"`
 }
 if err := decode(w, r, &input); err != nil { return err }
 if input.Owner != owner { return fail(http.StatusForbidden, "Account mismatch.") }
 if input.Present == nil || !nativeHistoryID(id) || !oneOf(input.Emoji,"heart","fire","laugh","wow","sad","celebrate","thumbsup") {
  return fail(http.StatusBadRequest, "Choose a supported reaction and its desired state.")
 }
 ctx := r.Context()
 tx, err := s.db.BeginTx(ctx, nil)
 if err != nil { return err }
 defer tx.Rollback()
 var room string
 err = tx.QueryRowContext(ctx,"SELECT r.id FROM messages m JOIN rooms r ON r.id=m.room_id WHERE m.id=$1 AND "+nativeRoomVisible("$2"),id,owner).Scan(&room)
 if errors.Is(err,sql.ErrNoRows) { return fail(http.StatusNotFound,"Message unavailable.") }
 if err != nil { return err }
 if expected,provided:=r.URL.Query()["conversationId"];provided&&(len(expected)!=1||expected[0]!=room){return fail(http.StatusNotFound,"Message unavailable.")}
 if err := lockRoom(ctx,tx,r,owner,room,false); err != nil { return err }
 if err := requireUnmaskedGroupAction(ctx,tx,room,owner); err != nil { return err }
 // Also lock the individual message against the background expiry sweep.
 msg,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND id=$2 FOR UPDATE",room,id))
 if errors.Is(err,sql.ErrNoRows) { return fail(http.StatusNotFound,"Message unavailable.") }
 if err != nil { return err }
 if msg.DeletedAt!=nil || (msg.ExpiresAt!=nil && !msg.ExpiresAt.After(time.Now())) {
  return fail(http.StatusGone,"Message no longer available.")
 }
 var write sql.Result
 if *input.Present {
  write,err=tx.ExecContext(ctx,"INSERT INTO native_message_reactions(message_id,account_id,emoji) VALUES($1,$2,$3) ON CONFLICT DO NOTHING",id,owner,input.Emoji)
 } else {
  write,err=tx.ExecContext(ctx,"DELETE FROM native_message_reactions WHERE message_id=$1 AND account_id=$2 AND emoji=$3",id,owner,input.Emoji)
 }
 if err != nil { return err }
 changed,err:=write.RowsAffected()
 if err != nil { return err }
 if changed != 0 {
  // The message update's account-event trigger invalidates foreground snapshots.
  // Do not change editedAt or createdAt for a reaction.
  if _,err=tx.ExecContext(ctx,"UPDATE messages SET revision=revision+1 WHERE id=$1",id);err!=nil { return err }
 }
 message,err:=nativeMessage(ctx,tx,room,owner,msg)
 if err != nil { return err }
 if msg.ExpiresAt!=nil && !msg.ExpiresAt.After(time.Now()) { return fail(http.StatusGone,"Message no longer available.") }
 if err := tx.Commit(); err != nil { return err }
 respond(w,http.StatusOK,map[string]any{"message":message,"reaction":map[string]any{
  "scopeVersion":1,"ownerId":owner,"roomId":room,"messageId":id,"emoji":input.Emoji,"present":*input.Present,
 }})
 return nil
}
