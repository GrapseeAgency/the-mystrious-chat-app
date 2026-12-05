package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "regexp"
 "strings"
 "strconv"
 "time"
 "unicode/utf8"
)

var clientIDRE=regexp.MustCompile("^[a-zA-Z0-9_-]{16,128}$")
type roomSummary struct{ID string `json:"id"`;PeerID string `json:"peerId"`;Name string `json:"name"`;Unread int64 `json:"unreadCount"`;CreatedAt time.Time `json:"createdAt"`;PinnedAt *time.Time `json:"pinnedAt"`}
type message struct{ID string `json:"id"`;SenderID string `json:"senderId"`;ClientID string `json:"clientId"`;Body string `json:"body"`;Effect string `json:"effect"`;CreatedAt time.Time `json:"createdAt"`;FileName *string `json:"fileName,omitempty"`;MediaType *string `json:"mediaType,omitempty"`;MediaSize *int64 `json:"mediaSize,omitempty"`;Revision int64 `json:"revision"`;EditedAt *time.Time `json:"editedAt,omitempty"`;DeletedAt *time.Time `json:"deletedAt,omitempty"`;ExpiresAt *time.Time `json:"expiresAt,omitempty"`;PinnedAt *time.Time `json:"pinnedAt,omitempty"`;PinnedBy *string `json:"pinnedBy,omitempty"`}
func scanMessage(row scanner)(message,error){var m message;err:=row.Scan(&m.ID,&m.SenderID,&m.ClientID,&m.Body,&m.Effect,&m.CreatedAt,&m.FileName,&m.MediaType,&m.MediaSize,&m.Revision,&m.EditedAt,&m.DeletedAt,&m.ExpiresAt,&m.PinnedAt,&m.PinnedBy);return m,err}
const messageColumns="id,sender_id,client_id,body,effect,created_at,file_name,media_type,media_size,revision,edited_at,deleted_at,expires_at,pinned_at,pinned_by"
func (s *server) rooms(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 rows,err:=s.db.QueryContext(r.Context(),"SELECT r.id,a.id,a.name,(SELECT count(*) FROM messages m WHERE m.room_id=r.id AND m.sender_id<>$1 AND m.deleted_at IS NULL AND (m.expires_at IS NULL OR m.expires_at>now()) AND NOT EXISTS(SELECT 1 FROM message_observations o WHERE o.message_id=m.id AND o.account_id=$1)),r.created_at,(SELECT pinned_at FROM room_pins p WHERE p.room_id=r.id AND p.account_id=$1) FROM rooms r JOIN accounts a ON a.id=CASE WHEN r.low_id=$1 THEN r.high_id ELSE r.low_id END WHERE (r.low_id=$1 OR r.high_id=$1) AND r.retired_at IS NULL AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id)) ORDER BY (SELECT pinned_at FROM room_pins p WHERE p.room_id=r.id AND p.account_id=$1) DESC NULLS LAST,coalesce((SELECT max(created_at) FROM messages WHERE room_id=r.id),r.created_at) DESC,r.id",owner)
 if err!=nil{return err};defer rows.Close();items:=[]roomSummary{}
 for rows.Next(){var item roomSummary;if err=rows.Scan(&item.ID,&item.PeerID,&item.Name,&item.Unread,&item.CreatedAt,&item.PinnedAt);err!=nil{return err};items=append(items,item)}
 if err=rows.Err();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"rooms":items});return nil
}
func (s *server) openRoom(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 var b struct{PeerID string `json:"peerId"`};if err=decode(w,r,&b);err!=nil{return err};low,high,err:=pair(owner,b.PeerID);if err!=nil{return err}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,low,high);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 yes,err:=blocked(ctx,tx,low,high);if err!=nil{return err};if yes{return fail(404,"Conversation unavailable.")}
 c,err:=getConnection(ctx,tx,low,high);if err!=nil{return err};if c.State!="accepted"{return fail(403,"An accepted Spark is required.")}
 id,err:=randomHex(16);if err!=nil{return err}
 err=tx.QueryRowContext(ctx,"INSERT INTO rooms(id,low_id,high_id) VALUES($1,$2,$3) ON CONFLICT(low_id,high_id) WHERE retired_at IS NULL DO NOTHING RETURNING id",id,low,high).Scan(&id)
 if errors.Is(err,sql.ErrNoRows){err=tx.QueryRowContext(ctx,"SELECT id FROM rooms WHERE low_id=$1 AND high_id=$2 AND retired_at IS NULL",low,high).Scan(&id)};if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"roomId":id});return nil
}
// Lock account pair before room row to serialize send, block and retirement.
func lockRoom(ctx context.Context,tx *sql.Tx,r *http.Request,owner,room string,allowBlocked bool)error{
 if nativeNotebookID(room){
  if err:=lockNativeGroup(ctx,tx,r,owner,room,allowBlocked);err!=nil{return err}
  return nativeNotebookOwner(ctx,tx,owner,room)
 }
 if nativeGroupID(room){return lockNativeGroup(ctx,tx,r,owner,room,allowBlocked)}
 var low,high string
 err:=tx.QueryRowContext(ctx,"SELECT low_id,high_id FROM rooms WHERE id=$1 AND retired_at IS NULL AND ($2=low_id OR $2=high_id)",room,owner).Scan(&low,&high)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Conversation unavailable.")};if err!=nil{return err}
 if err=lockAccounts(ctx,tx,low,high);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var id string;err=tx.QueryRowContext(ctx,"SELECT id FROM rooms WHERE id=$1 AND retired_at IS NULL FOR UPDATE",room).Scan(&id)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Conversation unavailable.")};if err!=nil{return err}
 if !allowBlocked{yes,e:=blocked(ctx,tx,low,high);if e!=nil{return e};if yes{return fail(404,"Conversation unavailable.")}}
 return nil
}
func (s *server) messages(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err};room:=r.PathValue("room");ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 limit:=50
 if raw:=r.URL.Query().Get("limit");raw!=""{v,e:=strconv.Atoi(raw);if e!=nil||v<1||v>200{return fail(400,"Invalid page size.")};limit=v}
 before:=r.URL.Query().Get("before")
 var at time.Time;var key string
 if before!=""{parts:=strings.SplitN(before,"|",2);if len(parts)!=2||len(parts[1])!=32{return fail(400,"Invalid cursor.")};at,err=time.Parse(time.RFC3339Nano,parts[0]);if err!=nil{return fail(400,"Invalid cursor.")};key=parts[1]}
 rows,err:=tx.QueryContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND native_parent_id IS NULL AND (expires_at IS NULL OR expires_at>now()) AND ($2='' OR (created_at,id)<($3,$2)) ORDER BY created_at DESC,id DESC LIMIT $4",room,key,at,limit+1)
 if err!=nil{return err};items:=[]message{}
 for rows.Next(){m,e:=scanMessage(rows);if e!=nil{rows.Close();return e};items=append(items,m)};err=rows.Err();rows.Close();if err!=nil{return err}
 // This older endpoint returns bare messages. Redact both the author and
 // operation ID before serialization, without affecting room/cursor ordering.
 for i:=range items{
  if items[i].SenderID==owner{continue}
  // Legacy history has no read-time attribution lease. Always project the
  // stable public mask and omit the owner's private operation identity.
  mask, e := nativeMaskCachePresentation(ctx, tx, room, items[i].ID)
  if e != nil { return e }
  if mask != nil { items[i].ClientID=""; items[i].SenderID=mask.senderID(); items[i].PinnedBy=nil }
 }
 var next any;if len(items)>limit{items=items[:limit];m:=items[limit-1];next=m.CreatedAt.Format(time.RFC3339Nano)+"|"+m.ID}
 // No read receipt merely for polling. Explicit viewport acknowledgement below.
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"messages":items,"nextCursor":next});return nil
}
func (s *server) readRoom(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};room:=r.PathValue("room");ctx:=r.Context()
 var b struct{MessageID string `json:"messageId"`};if err=decode(w,r,&b);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 // Web mark-read is an explicit action covering the displayed boundary.
 var at time.Time;err=tx.QueryRowContext(ctx,"SELECT created_at FROM messages WHERE room_id=$1 AND id=$2 AND deleted_at IS NULL AND (expires_at IS NULL OR expires_at>now())",room,b.MessageID).Scan(&at)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Message unavailable.")};if err!=nil{return err}
 publicChanged,err:=recordExactObservations(ctx,tx,room,owner,"all",b.MessageID,&at,false);if err!=nil{return err}
 if _,err=recordReadBoundary(ctx,tx,room,owner,at);err!=nil{return err}
 if err=rotateAttention(ctx,tx,room,owner,false);err!=nil{return err}
 if err=emitAttention(ctx,tx,room,owner,publicChanged);err!=nil{return err}
 if err=s.queueNativeReadPush(ctx,tx,room,owner);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"messageId":b.MessageID});return nil
}
func (s *server) send(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};room:=r.PathValue("room");ctx:=r.Context()
 var b struct{Body string `json:"body"`;Effect string `json:"effect"`;ClientID string `json:"clientId"`;ExpirySeconds int `json:"expirySeconds,omitempty"`};if err=decode(w,r,&b);err!=nil{return err}
 b.Body=strings.TrimSpace(b.Body);if b.Effect==""{b.Effect="none"}
 if utf8.RuneCountInString(b.Body)<1||utf8.RuneCountInString(b.Body)>8000||!clientIDRE.MatchString(b.ClientID)||!oneOf(b.Effect,"none","explosive","magic")||!validExpiry(b.ExpirySeconds){return fail(400,"Invalid message.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 old,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND sender_id=$2 AND client_id=$3",room,owner,b.ClientID))
 if err==nil{
  if old.DeletedAt!=nil||(old.ExpiresAt!=nil&&!old.ExpiresAt.After(time.Now())){return fail(410,"Message no longer available.")}
  var stored *string;var expiry int;if err=tx.QueryRowContext(ctx,"SELECT request_digest,coalesce(requested_expiry_seconds,expiry_seconds) FROM messages WHERE id=$1",old.ID).Scan(&stored,&expiry);err!=nil{return err}
  if err=checkNativeSendMask(ctx,tx,old.ID,nil);err!=nil{return err}
  if old.FileName!=nil||expiry!=b.ExpirySeconds||(stored!=nil&&*stored!=messageDigest(b.Body,b.Effect,b.ExpirySeconds))||(stored==nil&&(old.Body!=b.Body||old.Effect!=b.Effect)){return fail(409,"Send identity already used.")};if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"roomId":room,"message":old});return nil}
 if !errors.Is(err,sql.ErrNoRows){return err}
 if err=requireNamedDelivery(ctx,tx,room,owner);err!=nil{return err}
 if err=reserveNativeGroupSend(ctx,tx,room,owner);err!=nil{return err}
 id,err:=randomHex(16);if err!=nil{return err}
 m,err:=scanMessage(tx.QueryRowContext(ctx,"INSERT INTO messages(id,room_id,sender_id,client_id,body,effect,expiry_seconds,expires_at,request_digest) VALUES($1,$2,$3,$4,$5,$6,$7,CASE WHEN $7=0 THEN NULL ELSE now()+make_interval(secs=>$7) END,$8) RETURNING "+messageColumns,id,room,owner,b.ClientID,b.Body,b.Effect,b.ExpirySeconds,messageDigest(b.Body,b.Effect,b.ExpirySeconds)));if err!=nil{return err}
 if err=captureNativeMentions(ctx,tx,owner,room,m);err!=nil{return err}
 if err=nativeRestoreArchivedRecipients(ctx,tx,room,owner);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,201,map[string]any{"roomId":room,"message":m});return nil
}
func (s *server) retireRoom(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};room:=r.PathValue("room");ctx:=r.Context()
 if nativeNotebookID(room){return fail(400,"Use Clear my messages in Note to Self.")}
 if nativeGroupID(room){return fail(400,"Groups cannot be deleted for both participants.")}
 var b struct{Confirm bool `json:"confirmBoth"`};if err=decode(w,r,&b);err!=nil{return err};if !b.Confirm{return fail(400,"Confirm deletion for both participants.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,true);err!=nil{return err}
 if err=s.retireLockedRoom(ctx,tx,room);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"roomId":room,"retired":true});return nil
}
