package main

import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode/utf8"
)

// An exact refusal is safe to skip in a deliberate bulk sweep. A generic
// forbidden, unavailable or auth response must not be interpreted as one.
type nativeDeleteItemRefusal struct {
 owner,room,id,reason string
}
func (e nativeDeleteItemRefusal) Error() string {
 if e.reason=="expired"{return "Message expired."}
 return "The edit/delete window has ended."
}

func(s *server) nativeEdit(w http.ResponseWriter,r *http.Request)error{return s.nativeMutation(w,r,false)}
func(s *server) nativeDelete(w http.ResponseWriter,r *http.Request)error{return s.nativeMutation(w,r,true)}
func(s *server) nativeMutation(w http.ResponseWriter,r *http.Request,remove bool)error{
 // The mutation acknowledgement is an owner-scoped projection, including
 // for masked messages. It is not a response a shared cache may retain.
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("message")
 var b struct{UserID string `json:"userId,omitempty"`;RequesterID string `json:"requesterId,omitempty"`;Content string `json:"content,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err};named:=b.UserID;if remove{named=b.RequesterID;if named==""{named=b.UserID}};if named!=owner{return fail(403,"Account mismatch.")}
 b.Content=strings.TrimSpace(b.Content);if !remove&&(b.Content==""||utf8.RuneCountInString(b.Content)>8000){return fail(400,"Invalid message.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 var room string;err=tx.QueryRowContext(ctx,"SELECT room_id FROM messages WHERE id=$1 AND sender_id=$2",id,owner).Scan(&room);if errors.Is(err,sql.ErrNoRows){return fail(404,"Message unavailable.")};if err!=nil{return err}
 if expected,provided:=r.URL.Query()["conversationId"];provided&&(len(expected)!=1||expected[0]!=room){return fail(404,"Message unavailable.")}
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 m,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE id=$1 AND sender_id=$2",id,owner));if err!=nil{return err}
 deletedNow:=false
 if m.DeletedAt!=nil{if !remove{return fail(410,"Message deleted.")}}else{
  if m.ExpiresAt!=nil&&!m.ExpiresAt.After(time.Now()){
   if remove{return nativeDeleteItemRefusal{owner:owner,room:room,id:id,reason:"expired"}}
   return fail(410,"Message expired.")
  }
  if remove||m.Body!=b.Content{
   tier,e:=membershipAt(ctx,tx,owner);if e!=nil{return e};window:=membershipEditWindow(tier)
   if time.Since(m.CreatedAt)>window{
    if remove{return nativeDeleteItemRefusal{owner:owner,room:room,id:id,reason:"window_closed"}}
    return fail(403,"The edit/delete window has ended.")
   }
   if remove{
    m,err=scanMessage(tx.QueryRowContext(ctx,"UPDATE messages SET body='Deleted message',effect='none',file_name=NULL,media_type=NULL,media_size=NULL,pinned_at=NULL,pinned_by=NULL,deleted_at=now(),revision=revision+1 WHERE id=$1 RETURNING "+messageColumns,id));if err!=nil{return err}
    if _,err=tx.ExecContext(ctx,"DELETE FROM message_media WHERE message_id=$1",id);err!=nil{return err}
    if err=s.queueNativeReadPush(ctx,tx,room,"");err!=nil{return err}
    deletedNow=true
   }else{
    if m.FileName!=nil{return fail(400,"Attachments cannot be edited.")}
    if err=rejectNativeObjectTextEdit(ctx,tx,id);err!=nil{return err}
    m,err=scanMessage(tx.QueryRowContext(ctx,"UPDATE messages SET body=$2,effect=CASE WHEN (effect='emoji_burst' AND NOT $3) OR (effect='emoji_pop' AND NOT $4) THEN 'none' ELSE effect END,edited_at=now(),revision=revision+1 WHERE id=$1 RETURNING "+messageColumns,id,b.Content,validBurstEmoji(b.Content),validPopEmoji(b.Content)));if err!=nil{return err}
   }
  }
 }
 v,err:=nativeMessage(ctx,tx,room,owner,m);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 payload:=map[string]any{"message":v}
 if remove{
  payload["deletionReceipt"]=map[string]any{"version":1,"ownerId":owner,"roomId":room,
   "messageId":id,"topicId":v["topicId"],"deletedAt":v["deletedAt"],"applied":deletedNow}
 }
 respond(w,200,payload);return nil
}

// retireLockedRoom runs under the caller's account and room locks. Keep the
// room tombstone for both devices, but purge transport payloads before the
// room retires so previously saved RTC offers cannot outlive the conversation.
func (s *server) retireLockedRoom(ctx context.Context, tx *sql.Tx, room string) error {
	for _, query := range []string{
		"DELETE FROM messages WHERE room_id=$1",
		"DELETE FROM room_reads WHERE room_id=$1",
		"DELETE FROM native_composer_drafts WHERE room_id=$1",
		"UPDATE native_scheduled_messages SET cancelled_at=coalesce(cancelled_at,clock_timestamp()),cancelled_reason='conversation-unavailable',body='' WHERE room_id=$1 AND sent_at IS NULL AND body<>''",
		"DELETE FROM room_typing WHERE room_id=$1",
		"DELETE FROM room_attention WHERE room_id=$1",
		"DELETE FROM room_pins WHERE room_id=$1",
		"DELETE FROM native_room_archives WHERE room_id=$1",
		"DELETE FROM native_room_mutes WHERE room_id=$1",
		"DELETE FROM native_call_signals s USING direct_calls c WHERE s.call_id=c.id AND c.room_id=$1",
		"DELETE FROM native_direct_ring_push_outbox q USING direct_calls c WHERE q.call_id=c.id AND c.room_id=$1",
		`UPDATE direct_calls SET
			state=CASE WHEN state IN ('ringing','active') THEN 'ended' ELSE state END,
			ended_at=CASE WHEN state IN ('ringing','active') THEN coalesce(ended_at,now()) ELSE ended_at END,
			offer=NULL,answer=NULL,native_caller_session=NULL,native_callee_session=NULL,
			revision=revision+1
			WHERE room_id=$1 AND (state IN ('ringing','active') OR offer IS NOT NULL OR answer IS NOT NULL
				OR native_caller_session IS NOT NULL OR native_callee_session IS NOT NULL)`,
		"UPDATE rooms SET retired_at=now(),retirement_revision=retirement_revision+1 WHERE id=$1",
	} {
		if _, err := tx.ExecContext(ctx, query, room); err != nil {
			return err
		}
	}
	return s.queueNativeRoomRetirementPush(ctx, tx, room)
}
type nativeRetirement struct{Low,High string;Updated time.Time;Revision int64;Retired *time.Time}
func retirementSnapshot(ctx context.Context,tx *sql.Tx,owner,room string)(nativeRetirement,error){
 var v nativeRetirement
 err:=tx.QueryRowContext(ctx,"SELECT low_id,high_id,changed_at,retirement_revision,retired_at FROM rooms WHERE id=$1 AND group_name IS NULL AND $2 IN (low_id,high_id)",room,owner).Scan(&v.Low,&v.High,&v.Updated,&v.Revision,&v.Retired)
 if errors.Is(err,sql.ErrNoRows){return v,fail(404,"Conversation unavailable.")};return v,err
}
func retirementReceipt(v nativeRetirement,owner,room string)map[string]any{
 if v.Retired!=nil{return map[string]any{"viewerId":owner,"conversationId":room,"state":"deleted","deletedAt":nativeStamp(*v.Retired)}}
 return map[string]any{"viewerId":owner,"conversationId":room,"state":"active","updatedAt":nativeStamp(v.Updated),"metadataRev":v.Revision,"eligible":true,"reason":nil}
}
func(s *server) nativeRetirementRead(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 if !nativeCursorID.MatchString(room)||nativeGroupID(room)||nativeNotebookID(room){return fail(404,"Conversation unavailable.")}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 v,err:=retirementSnapshot(ctx,tx,owner,room);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,retirementReceipt(v,owner,room));return nil
}
func(s *server) nativeRetirementWrite(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 if !nativeCursorID.MatchString(room)||nativeGroupID(room)||nativeNotebookID(room){return fail(404,"Conversation unavailable.")}
 var b struct{Confirm string `json:"confirm"`;UpdatedAt string `json:"updatedAt"`;MetadataRev *int64 `json:"metadataRev"`}
 if err=decode(w,r,&b);err!=nil{return err};at,e:=time.Parse(time.RFC3339Nano,b.UpdatedAt);if b.Confirm!="delete-for-both"||b.MetadataRev==nil||*b.MetadataRev<0||e!=nil{return fail(400,"Explicit confirmation and current snapshot required.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 v,err:=retirementSnapshot(ctx,tx,owner,room);if err!=nil{return err}
 if err=lockAccounts(ctx,tx,v.Low,v.High);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var locked string;if err=tx.QueryRowContext(ctx,"SELECT id FROM rooms WHERE id=$1 FOR UPDATE",room).Scan(&locked);err!=nil{return err}
 v,err=retirementSnapshot(ctx,tx,owner,room);if err!=nil{return err}
 if v.Retired==nil{
  if !v.Updated.Equal(at)||v.Revision!=*b.MetadataRev{return fail(409,"Conversation changed. Review again before deleting.")}
  if err=s.retireLockedRoom(ctx,tx,room);err!=nil{return err}
  v,err=retirementSnapshot(ctx,tx,owner,room);if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,retirementReceipt(v,owner,room));return nil
}
func(s *server) nativeRetirementReceipts(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store")
 owner,err:=s.actor(r);if err!=nil{return err};after:=r.URL.Query().Get("after");if after!=""&&!nativeCursorID.MatchString(after){return fail(400,"Invalid retirement cursor.")}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT id,retired_at FROM (SELECT id,retired_at FROM rooms WHERE $1 IN (low_id,high_id) AND retired_at IS NOT NULL UNION ALL SELECT room_id,left_at FROM native_group_members WHERE account_id=$1 AND left_at IS NOT NULL) retired WHERE id COLLATE \"C\">$2 ORDER BY id COLLATE \"C\" LIMIT 101",owner,after);if err!=nil{return err};defer rows.Close()
 items:=[]map[string]any{};var cursor any
 for rows.Next(){var id string;var at time.Time;if err=rows.Scan(&id,&at);err!=nil{return err};if len(items)==100{cursor=items[99]["conversationId"];break};items=append(items,map[string]any{"viewerId":owner,"conversationId":id,"state":"deleted","deletedAt":nativeStamp(at)})};if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"viewerId":owner,"receipts":items,"nextCursor":cursor});return nil
}
