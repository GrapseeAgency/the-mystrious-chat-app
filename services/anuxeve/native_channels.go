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

func nativeChannelsReady(ctx context.Context,tx *sql.Tx)error{
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_channel_rooms') IS NOT NULL
 AND to_regclass('native_channel_create_ops') IS NOT NULL`).Scan(&ready)
 if err!=nil{return err}
 if !ready{return fail(503,"Announcement channels are not available yet.")}
 return nil
}

type nativeChannelRow struct {
 id,title,description string
 created time.Time
 count int
 revision int64
 subscribed bool
}

const nativeChannelMetadata=`SELECT r.id,r.group_name,c.description,c.listed_at,r.retirement_revision,
 (SELECT count(*) FROM native_group_members gm WHERE gm.room_id=r.id AND gm.left_at IS NULL),
 EXISTS(SELECT 1 FROM native_group_members gm WHERE gm.room_id=r.id AND gm.account_id=$1 AND gm.left_at IS NULL)
 FROM native_channel_rooms c JOIN rooms r ON r.id=c.room_id`

// Only deliberately listed channels. The directory contains no rooms
// merely set to "announcements" by an admin, and respects both directions
// of blocking before exposing even the title or description.
const nativeChannelDirectoryPolicy=`r.group_name IS NOT NULL AND r.group_broadcast
 AND r.retired_at IS NULL AND c.creator_id IS NOT NULL
 AND EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.role='admin' AND g.left_at IS NULL)
 AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=c.creator_id)
  OR (b.blocker=c.creator_id AND b.blocked=$1))
 AND NOT EXISTS(SELECT 1 FROM native_group_members g JOIN blocks b
  ON ((b.blocker=$1 AND b.blocked=g.account_id) OR (b.blocker=g.account_id AND b.blocked=$1))
  WHERE g.room_id=r.id)`

func readNativeChannel(scanner interface{Scan(...any)error})(nativeChannelRow,error){
 var item nativeChannelRow
 err:=scanner.Scan(&item.id,&item.title,&item.description,&item.created,&item.revision,&item.count,&item.subscribed)
 return item,err
}

func (r nativeChannelRow) wire()map[string]any{
 return map[string]any{"id":r.id,"conversationId":r.id,"name":r.title,"description":r.description,
  "createdAt":nativeStamp(r.created),"revision":r.revision,"memberCount":r.count,"isSubscribed":r.subscribed,
  "unread":false,"preview":nil,"photo":nil}
}

func nativeChannelPrivateSummary(r nativeChannelRow,room map[string]any)map[string]any{
 view:=r.wire()
 if !r.subscribed{return view}
 view["photo"]=room["photo"]
 if unread,ok:=room["unreadCount"].(int64);ok{view["unread"]=unread>0}
 // Announcement text and images remain member-only. Covered or special
 // message bodies are never converted into directory snippets.
 if last,ok:=room["lastMessage"].(map[string]any);ok&&last["kind"]=="text"&&last["deletedAt"]==nil&&
  last["viewOnce"]!=true&&last["payload"]==nil&&last["anon"]!=true{
  if content,ok:=last["content"].(string);ok&&strings.TrimSpace(content)!=""{view["preview"]=nativeChannelSnippet(content)}
 }
 return view
}

func nativeChannelSnippet(content string) string {
 chars:=[]rune(strings.TrimSpace(content))
 n:=0
 for i,c:=range chars{
  n++
  if c>0xffff{n++}
  if n>=60{if i+1<len(chars)||n>60{return string(chars[:i])+"…"}}
 }
 return string(chars)
}

func(s *server) nativeChannels(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 q:=r.URL.Query()
 if q.Get("userId")!=owner{return fail(403,"Channel directory belongs to the signed-in account.")}
 if q.Has("mine")&&q.Get("mine")!="1"{return fail(400,"Invalid channels view.")}
 mine:=q.Get("mine")
 scope:=s.digest("native-channel-directory-v1",owner,hashToken(bearer(r)),mine)
 cursor:=nativeSearchCursor{Version:1,Scope:scope,Expires:time.Now().UTC().Add(20*time.Minute)}
 if q.Has("cursor"){
  cursor,err=s.readNativeSearchCursor(q.Get("cursor"),scope)
  if err!=nil{return fail(400,"Invalid channel cursor. Open the newest page.")}
 }
 ctx,cancel:=context.WithTimeout(r.Context(),10*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeChannelsReady(ctx,tx);err!=nil{return err}
 const pageSize=40
 rows,err:=tx.QueryContext(ctx,nativeChannelMetadata+` WHERE `+nativeChannelDirectoryPolicy+`
 AND ($2='' OR EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=$1 AND g.left_at IS NULL))
 AND ($3='' OR (c.listed_at,r.id COLLATE "C")<($4::timestamptz,$3::text COLLATE "C"))
 ORDER BY c.listed_at DESC,r.id COLLATE "C" DESC LIMIT $5`,owner,mine,cursor.Before.ID,cursor.Before.CreatedAt,pageSize+1)
 if err!=nil{return err};defer rows.Close()
 items:=make([]nativeChannelRow,0,pageSize+1)
 for rows.Next(){item,err:=readNativeChannel(rows);if err!=nil{return err};items=append(items,item)}
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 var next any
 more:=len(items)>pageSize
 if more{
  items=items[:pageSize]
  tail:=items[len(items)-1];cursor.Before=nativeHistoryPosition{ID:tail.id,CreatedAt:tail.created.UTC()}
  next,err=s.nativeSearchToken(cursor);if err!=nil{return err}
 }
 view:=make([]map[string]any,0,len(items))
 for _,item:=range items{
  if !item.subscribed{view=append(view,item.wire());continue}
  p,err:=unreadFor(ctx,tx,item.id,owner);if err!=nil{return err}
  photo,err:=currentNativeGroupPhoto(ctx,tx,item.id);if err!=nil{return err}
  wire:=item.wire();wire["unread"]=p.Count>0||p.Manual
  if photo!=""{wire["photo"]=photo}
  var excerpt string
  err=tx.QueryRowContext(ctx,`SELECT m.body FROM messages m WHERE m.room_id=$1 AND
   m.effect='none' AND coalesce(m.native_kind,'text')='text' AND NOT m.native_view_once
   AND m.native_parent_id IS NULL AND m.native_topic_id IS NULL AND m.file_name IS NULL
   AND m.native_rich_payload IS NULL AND `+liveMessage+`
   AND NOT EXISTS(SELECT 1 FROM native_mask_messages b WHERE b.message_id=m.id)
   ORDER BY m.created_at DESC,m.id COLLATE "C" DESC LIMIT 1`,item.id).Scan(&excerpt)
  if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
  if strings.TrimSpace(excerpt)!=""{wire["preview"]=nativeChannelSnippet(excerpt)}
  view=append(view,wire)
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"channelVersion":1,"userId":owner,"mineOnly":mine=="1",
  "channels":view,"hasMore":more,"nextCursor":next})
 return nil
}

type nativeChannelCreate struct {
 Owner string `json:"userId"`
 Name string `json:"name"`
 Description string `json:"description"`
 Photo string `json:"photo"`
 ClientID string `json:"clientId"`
}

func(s *server) createNativeChannel(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b nativeChannelCreate
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Channel owner mismatch.")}
 b.Name,b.Description,b.Photo=strings.TrimSpace(b.Name),strings.TrimSpace(b.Description),strings.TrimSpace(b.Photo)
 size:=utf8.RuneCountInString(b.Name)
 if size<2||size>40||utf8.RuneCountInString(b.Description)>200||strings.ContainsRune(b.Name+b.Description,0)||
  !clientIDRE.MatchString(b.ClientID){return fail(400,"Use a 2–40 character channel name, a description up to 200 characters and the original request identity.")}
 if b.Photo!=""{
  if _,ok:=nativeUploadID(b.Photo);!ok||!strings.HasPrefix(b.Photo,"/api/uploads/"){return fail(400,"Choose an uploaded channel photo.")}
 }
 digest:=s.digest("native-channel-create-v1",owner,b.Name,b.Description,b.Photo)
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-channel-create",owner,12,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeChannelsReady(ctx,tx);err!=nil{return err}
 var id,previous string
 err=tx.QueryRowContext(ctx,`SELECT room_id,digest FROM native_channel_create_ops WHERE owner_id=$1 AND client_id=$2`,owner,b.ClientID).Scan(&id,&previous)
 replay:=err==nil
 if replay{
  if previous!=digest{return fail(409,"That request identity already belongs to a different channel.")}
 }else{
  if !errors.Is(err,sql.ErrNoRows){return err}
  key,err:=randomHex(16);if err!=nil{return err};id="g_"+key
  if _,err=tx.ExecContext(ctx,`INSERT INTO rooms(id,group_name,group_broadcast) VALUES($1,$2,true)`,id,b.Name);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_group_members(room_id,account_id,role) VALUES($1,$2,'admin')`,id,owner);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_channel_rooms(room_id,creator_id,description) VALUES($1,$2,$3)`,id,owner,b.Description);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_channel_create_ops(owner_id,client_id,room_id,digest) VALUES($1,$2,$3,$4)`,owner,b.ClientID,id,digest);err!=nil{return err}
  if b.Photo!=""{if _,err=setNativeGroupPhoto(ctx,tx,id,owner,b.Photo);err!=nil{return err}}
 }
 item,err:=readNativeChannel(tx.QueryRowContext(ctx,nativeChannelMetadata+` WHERE r.id=$2 AND `+nativeChannelDirectoryPolicy,owner,id))
 if errors.Is(err,sql.ErrNoRows)||err==nil&&!item.subscribed{
  if !replay{return fail(409,"The channel could not be confirmed.")}
  if err=tx.Commit();err!=nil{return err}
  respond(w,410,map[string]any{"error":"The original channel is no longer available to this account.",
   "code":"creation_gone","clientId":b.ClientID,"userId":owner,"channelVersion":1})
  return nil
 }
 if err!=nil{return err}
 room,err:=nativeSummary(ctx,tx,id,owner)
 if err!=nil{return err}
 projected:=nativeChannelPrivateSummary(item,room)
 if err=tx.Commit();err!=nil{return err}
 status:=201;if replay{status=200}
 respond(w,status,map[string]any{"channelVersion":1,"userId":owner,"clientId":b.ClientID,
  "replayed":replay,"channel":projected,"conversationId":id,"conversation":room})
 return nil
}

func nativeChannelMemberCount(ctx context.Context,tx *sql.Tx,room string)(int,error){
 var count int
 err:=tx.QueryRowContext(ctx,`SELECT count(*) FROM native_group_members WHERE room_id=$1 AND left_at IS NULL`,room).Scan(&count)
 return count,err
}

// An explicit subscribe changes only the signed user's join record.
// Unsubscribe is available even when a block has hidden this channel, so a
// privacy restriction cannot trap a user in a membership they want removed.
func(s *server) nativeChannelSubscription(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 id:=r.PathValue("channel")
 if !nativeGroupID(id)||!nativeHistoryID(id){return fail(404,"Channel unavailable.")}
 join:=r.Method==http.MethodPost
 if !join&&r.Method!=http.MethodDelete{return fail(405,"Unsupported channel membership change.")}
 var b struct{
  Owner string `json:"userId"`
  ExpectedRevision *int64 `json:"expectedRevision,omitempty"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Channel membership owner mismatch.")}
 if b.ExpectedRevision!=nil&&*b.ExpectedRevision<0{return fail(400,"Review the selected channel before changing membership.")}
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-channel-membership",owner,45,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeChannelsReady(ctx,tx);err!=nil{return err}
 var revision int64
 err=tx.QueryRowContext(ctx,`SELECT r.retirement_revision FROM native_channel_rooms c JOIN rooms r ON r.id=c.room_id
 WHERE r.id=$1 AND r.group_name IS NOT NULL AND r.retired_at IS NULL FOR UPDATE OF r`,id).Scan(&revision)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Channel unavailable.")}
 if err!=nil{return err}
 var eligible bool
 if join{
  if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_channel_rooms c JOIN rooms r ON r.id=c.room_id
   WHERE r.id=$2 AND `+nativeChannelDirectoryPolicy+`)`,owner,id).Scan(&eligible);err!=nil{return err}
  if !eligible{return fail(404,"Channel unavailable.")}
 }
 var role string
 var active bool
 err=tx.QueryRowContext(ctx,`SELECT role,left_at IS NULL FROM native_group_members WHERE room_id=$1 AND account_id=$2`,id,owner).Scan(&role,&active)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
 previous:=revision
 if b.ExpectedRevision!=nil&&*b.ExpectedRevision!=revision{
  if join!=active||revision<=0||*b.ExpectedRevision!=revision-1{return fail(409,"The channel changed. Review it before changing membership again.")}
 }
 already:=active==join
 if !already{
  if join{
   count,err:=nativeChannelMemberCount(ctx,tx,id);if err!=nil{return err}
   if count>=250{return fail(409,"This channel has reached its member limit.")}
   if _,err=tx.ExecContext(ctx,`INSERT INTO native_group_members(room_id,account_id,role)
    VALUES($1,$2,'member') ON CONFLICT(room_id,account_id) DO UPDATE SET
    role='member',joined_at=clock_timestamp(),left_at=NULL`,id,owner);err!=nil{return err}
  }else{
   if role=="admin"{if err=protectNativeChannelAdmin(ctx,tx,id);err!=nil{return err}}
   if _,err=tx.ExecContext(ctx,`UPDATE native_group_members SET left_at=clock_timestamp() WHERE room_id=$1 AND account_id=$2`,id,owner);err!=nil{return err}
   for _,query:=range []string{
    "DELETE FROM room_reads WHERE room_id=$1 AND account_id=$2",
    "DELETE FROM room_typing WHERE room_id=$1 AND account_id=$2",
    "DELETE FROM room_attention WHERE room_id=$1 AND account_id=$2",
    "DELETE FROM room_pins WHERE room_id=$1 AND account_id=$2",
    "DELETE FROM native_room_screen_privacy WHERE room_id=$1 AND account_id=$2",
    `DELETE FROM native_push_outbox q USING native_push_devices d,messages m
      WHERE d.id=q.device_id AND m.id=q.message_id AND m.room_id=$1 AND d.account_id=$2`,
   }{if _,err=tx.ExecContext(ctx,query,id,owner);err!=nil{return err}}
  }
  if err=tx.QueryRowContext(ctx,`UPDATE rooms SET changed_at=clock_timestamp(),retirement_revision=retirement_revision+1 WHERE id=$1
   RETURNING retirement_revision`,id).Scan(&revision);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO account_events(account_id) VALUES($1)`,owner);err!=nil{return err}
 }
 count,err:=nativeChannelMemberCount(ctx,tx,id);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"channelVersion":1,"userId":owner,"channelId":id,
  "previousRevision":previous,"revision":revision,"isSubscribed":join,"already":already,
  "memberCount":count,"ok":true})
 return nil
}


func protectNativeChannelAdmin(ctx context.Context,tx *sql.Tx,room string)error{
 var ready bool
 if err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_channel_rooms') IS NOT NULL`).Scan(&ready);err!=nil||!ready{return err}
 var last bool
 err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_channel_rooms WHERE room_id=$1) AND
  (SELECT count(*) FROM native_group_members WHERE room_id=$1 AND role='admin' AND left_at IS NULL)<=1`,room).Scan(&last)
 if err!=nil{return err}
 if last{return fail(403,"Appoint another admin before leaving this channel.")}
 return nil
}
