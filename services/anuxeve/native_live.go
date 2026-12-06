package main

import(
 "database/sql"
 "net/http"
 "strconv"
)
type nativeTyper struct {
 RoomID string `json:"roomId"`
 UserID string `json:"userId"`
 Name string `json:"name"`
 VisibleForMillis int `json:"visibleForMillis"`
}
// Authenticated, bounded hint snapshot. A fingerprint of the recent committed
// events (not a high-water sequence) also detects late transaction commits.
// REST snapshots remain the authority, and reconnect/periodic reconciliation
// covers the bounded window and database maintenance.
func(s *server) nativeLive(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeUser(r,owner);err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT seq FROM account_events WHERE account_id=$1 ORDER BY seq DESC LIMIT 256",owner);if err!=nil{return err}
 parts:=[]string{"native-live-v1",owner}
 for rows.Next(){var seq int64;if err=rows.Scan(&seq);err!=nil{rows.Close();return err};parts=append(parts,strconv.FormatInt(seq,10))};err=rows.Err();rows.Close();if err!=nil{return err}
 online:=[]string{};typers:=[]nativeTyper{}
 rows,err=tx.QueryContext(ctx,`SELECT a.id FROM accounts a
 WHERE a.id<>$1 AND a.last_active_at>now()-interval '45 seconds' AND a.presence IN ('available','dnd')
 AND coalesce((SELECT (extras->>'lastSeenVisible')::boolean FROM native_settings WHERE account_id=a.id),true)
 AND EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND ((c.low_id=$1 AND c.high_id=a.id) OR (c.high_id=$1 AND c.low_id=a.id)))
 AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id))
 ORDER BY a.id LIMIT 500`,owner);if err!=nil{return err}
 for rows.Next(){var id string;if err=rows.Scan(&id);err!=nil{rows.Close();return err};online=append(online,id)};err=rows.Err();rows.Close();if err!=nil{return err}
 rows,err=tx.QueryContext(ctx,`SELECT t.room_id,t.account_id,a.name,
 greatest(0,least(4000,floor(extract(epoch FROM (t.expires_at-clock_timestamp()))*1000)))::int
 FROM room_typing t JOIN rooms r ON r.id=t.room_id JOIN accounts a ON a.id=t.account_id
 WHERE `+nativeRoomVisible("$1")+` AND t.account_id<>$1 AND (t.account_id IN(r.low_id,r.high_id) OR EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=t.account_id AND g.left_at IS NULL)) AND t.expires_at>clock_timestamp()
 AND a.presence<>'invisible' AND coalesce((SELECT typing_visible FROM chat_preferences WHERE account_id=t.account_id),true)
 AND NOT EXISTS(SELECT 1 FROM native_mask_sessions s WHERE s.room_id=t.room_id AND s.owner_id=t.account_id AND s.ended_at IS NULL)
 AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=t.account_id) OR (b.blocker=t.account_id AND b.blocked=$1))
 ORDER BY t.room_id,t.account_id LIMIT 200`,owner);if err!=nil{return err}
 for rows.Next(){var t nativeTyper;if err=rows.Scan(&t.RoomID,&t.UserID,&t.Name,&t.VisibleForMillis);err!=nil{rows.Close();return err};if t.VisibleForMillis>0{typers=append(typers,t)}};err=rows.Err();rows.Close();if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"ownerId":owner,"version":1,"fingerprint":s.digest(parts...),"onlineIds":online,"typers":typers});return nil
}
