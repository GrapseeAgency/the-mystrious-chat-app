package main

import (
 "context"
 "crypto/sha256"
 "database/sql"
 "encoding/hex"
 "encoding/json"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode/utf8"
)
func validExpiry(n int)bool{return n==0||n==3600||n==86400||n==604800}
func messageDigest(body,effect string,expiry int)string{
 b,_:=json.Marshal([]any{body,effect,expiry});h:=sha256.Sum256(b);return hex.EncodeToString(h[:])
}
type chatPrefs struct{
 ExpirySeconds int `json:"expirySeconds"`
 ReadReceipts bool `json:"readReceipts"`
 TypingVisible bool `json:"typingVisible"`
 ReducedMotion bool `json:"reducedMotion"`
 Theme string `json:"theme"`
 Revision int64 `json:"revision"`
}
func readChatPrefs(ctx context.Context,tx *sql.Tx,owner string)(chatPrefs,error){
 var p chatPrefs
 err:=tx.QueryRowContext(ctx,"SELECT expiry_seconds,read_receipts,typing_visible,reduced_motion,theme,revision FROM chat_preferences WHERE account_id=$1",owner).Scan(&p.ExpirySeconds,&p.ReadReceipts,&p.TypingVisible,&p.ReducedMotion,&p.Theme,&p.Revision)
 if errors.Is(err,sql.ErrNoRows){return chatPrefs{0,true,true,false,"standard",0},nil};return p,err
}
func (s *server) chatPreferences(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 p,err:=readChatPrefs(ctx,tx,owner);if err!=nil{return err};m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err}
 if !m.Premium{p.Theme="standard"}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"preferences":p,"premium":m.Premium});return nil
}
func (s *server) saveChatPreferences(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var p chatPrefs;if err=decode(w,r,&p);err!=nil{return err}
 if !validExpiry(p.ExpirySeconds)||!oneOf(p.Theme,"standard","aurora","neon","ember")||p.Revision<0{return fail(400,"Invalid chat preferences.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err}
 if !m.Premium&&p.Theme!="standard"{return fail(403,"Premium theme required.")}
 old,err:=readChatPrefs(ctx,tx,owner);if err!=nil{return err};if old.Revision!=p.Revision{return fail(409,"Preferences changed. Refresh and retry.")}
 p.Revision++
 if _,err=tx.ExecContext(ctx,"INSERT INTO chat_preferences(account_id,expiry_seconds,read_receipts,typing_visible,reduced_motion,theme,revision) VALUES($1,$2,$3,$4,$5,$6,$7) ON CONFLICT(account_id) DO UPDATE SET expiry_seconds=excluded.expiry_seconds,read_receipts=excluded.read_receipts,typing_visible=excluded.typing_visible,reduced_motion=excluded.reduced_motion,theme=excluded.theme,revision=excluded.revision",owner,p.ExpirySeconds,p.ReadReceipts,p.TypingVisible,p.ReducedMotion,p.Theme,p.Revision);err!=nil{return err}
 fields:=[]string{};if old.ReadReceipts!=p.ReadReceipts{fields=append(fields,"readReceipts")};if old.TypingVisible!=p.TypingVisible{fields=append(fields,"typingVisible")};if old.ReducedMotion!=p.ReducedMotion{fields=append(fields,"reducedMotion")}
 if err=stampWebSettings(ctx,tx,owner,fields);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"preferences":p,"premium":m.Premium});return nil
}
func (s *server) editMessage(w http.ResponseWriter,r *http.Request)error{return s.changeMessage(w,r,false)}
func (s *server) deleteMessage(w http.ResponseWriter,r *http.Request)error{return s.changeMessage(w,r,true)}
func (s *server) changeMessage(w http.ResponseWriter,r *http.Request,remove bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room");id:=r.PathValue("message")
 var b struct{Body string `json:"body,omitempty"`;Revision int64 `json:"revision"`}
 if err=decode(w,r,&b);err!=nil{return err};b.Body=strings.TrimSpace(b.Body)
 if b.Revision<0||(!remove&&(utf8.RuneCountInString(b.Body)<1||utf8.RuneCountInString(b.Body)>8000)){return fail(400,"Invalid message change.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 old,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE id=$1 AND room_id=$2 AND sender_id=$3",id,room,owner))
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Message unavailable.")};if err!=nil{return err}
 if old.DeletedAt!=nil{if remove{if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"message":old});return nil};return fail(410,"Message deleted.")}
 if old.ExpiresAt!=nil&&!old.ExpiresAt.After(time.Now()){return fail(410,"Message expired.")}
 if old.Revision!=b.Revision{return fail(409,"Message changed. Refresh and retry.")}
 m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err};window:=membershipEditWindow(m)
 if time.Since(old.CreatedAt)>window{return fail(403,"The edit/delete window has ended.")}
 var next message
 if remove{
  // Retain send identity, not deleted content. Attached bytes disappear in
  // the same transaction; daily accounting is not refunded.
  next,err=scanMessage(tx.QueryRowContext(ctx,"UPDATE messages SET body='Deleted message',effect='none',file_name=NULL,media_type=NULL,media_size=NULL,pinned_at=NULL,pinned_by=NULL,deleted_at=now(),revision=revision+1 WHERE id=$1 RETURNING "+messageColumns,id))
  if err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"DELETE FROM message_media WHERE message_id=$1",id);err!=nil{return err}
  if err=s.queueNativeReadPush(ctx,tx,room,"");err!=nil{return err}
 }else{
  if old.FileName!=nil{return fail(400,"Attachments cannot be edited.")}
  if err=rejectNativeObjectTextEdit(ctx,tx,id);err!=nil{return err}
  next,err=scanMessage(tx.QueryRowContext(ctx,"UPDATE messages SET body=$2,effect=CASE WHEN (effect='emoji_burst' AND NOT $3) OR (effect='emoji_pop' AND NOT $4) THEN 'none' ELSE effect END,edited_at=now(),revision=revision+1 WHERE id=$1 RETURNING "+messageColumns,id,b.Body,validBurstEmoji(b.Body),validPopEmoji(b.Body)));if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"message":next});return nil
}
