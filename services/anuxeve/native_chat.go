package main

import (
 "context"
 "crypto/hmac"
 "crypto/sha256"
 "database/sql"
 "encoding/base64"
 "encoding/json"
 "errors"
 "net/http"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
)

const liveMessage = "m.deleted_at IS NULL AND (m.expires_at IS NULL OR m.expires_at>now())"
const unreadMessage = liveMessage+" AND m.sender_id<>$2 AND NOT EXISTS(SELECT 1 FROM message_observations o WHERE o.message_id=m.id AND o.account_id=$2)"

func privateNativeMessageResponse(w http.ResponseWriter){
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Add("Vary","Authorization")
}

func nativeUser(r *http.Request,owner string)error{
 if u:=r.URL.Query().Get("userId");u!=""&&u!=owner{return fail(403,"Account mismatch.")};return nil
}
func membershipID(room,owner string)string{return room+"_"+owner}
func nativeStamp(t time.Time)string{return t.UTC().Format(time.RFC3339Nano)}
func nativeSender(ctx context.Context,tx *sql.Tx,id string)(map[string]any,error){
 var name,username,color string;var avatar,badge *string;var validUntil *time.Time
 // Same hierarchy as membershipAt. Bound the lifetime of a cached visual
 // assertion even if a grant has no expiry or is revoked after this read.
 err:=tx.QueryRowContext(ctx,`SELECT a.name,a.username,a.color,a.avatar_path,b.badge,b.valid_until
  FROM accounts a LEFT JOIN LATERAL (
   SELECT CASE WHEN g.kind IN ('pro','elite','legacy') THEN 'premium' WHEN g.kind='community' THEN 'community' ELSE 'standard' END AS badge,
    least(g.expires_at,g.revoked_at,now()+interval '2 minutes') AS valid_until
   FROM membership_grants g WHERE g.account_id=a.id AND g.issued_at<=now()
    AND (g.expires_at IS NULL OR g.expires_at>now()) AND (g.revoked_at IS NULL OR g.revoked_at>now())
   ORDER BY CASE WHEN g.kind IN ('pro','elite','legacy') THEN 3 WHEN g.kind='community' THEN 2 ELSE 1 END DESC,valid_until DESC
   LIMIT 1
  ) b ON true WHERE a.id=$1`,id).Scan(&name,&username,&color,&avatar,&badge,&validUntil)
 out:=map[string]any{"id":id,"name":name,"username":username,"color":color,"avatar":avatar}
 if badge!=nil&&validUntil!=nil{out["verificationBadge"]=map[string]string{"kind":*badge,"validUntil":nativeStamp(*validUntil)}}
 return out,err
}
func nativeMessage(ctx context.Context,tx *sql.Tx,room,owner string,m message)(map[string]any,error){
 mask,err:=nativeMaskCachePresentation(ctx,tx,room,m.ID);if err!=nil{return nil,err}
 publicID:=m.SenderID
 var sender map[string]any
 var alias any
 if mask!=nil{
  alias=mask.Alias
  // Keep owner-only message ownership (alignment/edit/delete/idempotency),
  // without handing the row that account's real avatar, badge or name.
  sender=mask.sender()
  if m.SenderID!=owner{publicID=mask.senderID()}
  sender["id"]=publicID
 }
 if sender==nil{sender,err=nativeSender(ctx,tx,m.SenderID);if err!=nil{return nil,err}}
 body:=m.Body;kind:="text";var payload,image,file,audio,reply any;var name,size,duration any
 var topicID,parentID,viewedBy *string;var viewedAt *time.Time;var viewOnce bool
 deleted:=m.DeletedAt
 if m.ExpiresAt!=nil&&!m.ExpiresAt.After(time.Now())&&deleted==nil{deleted=m.ExpiresAt}
 if deleted!=nil{
  body="Deleted message";m.PinnedAt=nil;m.PinnedBy=nil
  if err=tx.QueryRowContext(ctx,"SELECT t.id,m.native_parent_id FROM messages m LEFT JOIN native_group_topics t ON t.id=m.native_topic_id AND t.room_id=m.room_id AND t.retired_at IS NULL WHERE m.id=$1",m.ID).Scan(&topicID,&parentID);err!=nil{return nil,err}
 }else{
  if m.Effect!="none"{
   raw, err := json.Marshal(map[string]string{"effect":m.Effect})
   if err != nil { return nil, err }
   payload=string(raw)
  }
  var nativeKind,upload,replyID,rich *string;var ms *int64
  if err=tx.QueryRowContext(ctx,"SELECT native_kind,duration_ms,reply_to_id,(SELECT id FROM native_story_uploads WHERE message_id=$1),native_rich_payload::text,(SELECT t.id FROM native_group_topics t WHERE t.id=messages.native_topic_id AND t.room_id=messages.room_id AND t.retired_at IS NULL),native_parent_id,native_view_once,native_viewed_at,native_viewed_by FROM messages WHERE id=$1",m.ID).Scan(&nativeKind,&ms,&replyID,&upload,&rich,&topicID,&parentID,&viewOnce,&viewedAt,&viewedBy);err!=nil{return nil,err}
  if replyID!=nil{reply,err=nativeReply(ctx,tx,room,*replyID,owner);if err!=nil{return nil,err}}
  if nativeKind!=nil{kind=*nativeKind};duration=ms
  if rich!=nil&&kind=="sticker"{payload=*rich}
  if kind=="location"{
   // Older persisted rows can contain finer precision. They must not regain
   // access to those coordinates through history, threads or reconnect.
   body="Location"
   if rich!=nil{
    var input map[string]any
    if json.Unmarshal([]byte(*rich),&input)==nil{
     if rounded,label,e:=normalizeNativeObject("location","",input);e==nil{
      encoded,e:=json.Marshal(rounded);if e!=nil{return nil,e}
      payload,body=string(encoded),label
     }
    }
   }
  }
  if kind=="game"{
   var matchID string
   matchErr:=tx.QueryRowContext(ctx,`SELECT id FROM native_room_games WHERE message_id=$1 AND room_id=$2`,m.ID,room).Scan(&matchID)
   if errors.Is(matchErr,sql.ErrNoRows){kind="text";body="Game unavailable."
   }else if matchErr!=nil{return nil,matchErr
   }else{encoded,e:=json.Marshal(map[string]string{"matchId":matchID,"game":"tictactoe"});if e!=nil{return nil,e};payload=string(encoded)}
  }
  if kind=="tournament"{
   var seasonID,seasonName string
   seasonErr:=tx.QueryRowContext(ctx,`SELECT id,name FROM native_room_tournaments WHERE message_id=$1 AND room_id=$2`,m.ID,room).Scan(&seasonID,&seasonName)
   if errors.Is(seasonErr,sql.ErrNoRows){kind="text";body="Tournament unavailable."
   }else if seasonErr!=nil{return nil,seasonErr
   }else{encoded,e:=json.Marshal(map[string]string{"tournamentId":seasonID,"name":seasonName,"game":"tictactoe"});if e!=nil{return nil,e};payload=string(encoded)}
  }
  if m.FileName!=nil&&m.MediaType!=nil{
   p:="/api/v2/rooms/"+room+"/attachments/"+m.ID
   if upload!=nil{p=*upload+"."+nativeMediaExt(*m.MediaType)}else if *m.MediaType=="image/gif"{p+="?media=gif"}
   if viewOnce{p="/api/messages/"+m.ID+"/view-once"}
   if nativeKind==nil{kind="file";if strings.HasPrefix(*m.MediaType,"image/"){kind="image"}}
   switch kind{case "image":image=p;case "audio":audio=p;default:file=p;name=m.FileName;size=m.MediaSize}
   if body==" "{body=""}
  }
 }
 receipts:=[]string{}
 reactions:=[]nativeReactionGroup{}
 if deleted==nil{
  if mask==nil{
   receipts,err=nativeMessageReceipts(ctx,tx,room,owner,m.ID)
   if err!=nil{return nil,err}
  }else{m.PinnedBy=nil}
  reactions,err=nativeReactions(ctx,tx,room,owner,m.ID)
  if err!=nil{return nil,err}
 }
 updated:=m.CreatedAt;if m.EditedAt!=nil{updated=*m.EditedAt};if deleted!=nil{updated=*deleted}
 var poll any
 if deleted==nil&&kind=="poll"{
  poll,err=nativePollProjection(ctx,tx,room,owner,m.ID,m.Body)
  if err!=nil{return nil,err}
 }
 var sendClientID any
 if m.SenderID==owner&&clientIDRE.MatchString(m.ClientID){sendClientID=m.ClientID}
 return map[string]any{"id":m.ID,"sendClientId":sendClientID,"conversationId":room,"topicId":topicID,"parentId":parentID,"senderId":publicID,"sender":sender,"anon":mask!=nil,"anonAlias":alias,"mask":mask,"content":body,"kind":kind,"payload":payload,"createdAt":nativeStamp(m.CreatedAt),"updatedAt":nativeStamp(updated),"editedAt":m.EditedAt,"deletedAt":deleted,"expiresAt":m.ExpiresAt,"imagePath":image,"viewOnce":viewOnce,"viewedAt":viewedAt,"viewedBy":viewedBy,"audioPath":audio,"durationMs":duration,"replyTo":reply,"filePath":file,"fileName":name,"fileSize":size,"reactions":reactions,"poll":poll,"pinnedAt":m.PinnedAt,"pinnedBy":m.PinnedBy,"readByMembershipIds":receipts},nil
}
// Shared by timeline and exact Info snapshots so the two never disagree
// about migrated observations, departed members or read-receipt privacy.
func nativeMessageReceipts(ctx context.Context, tx *sql.Tx, room, owner, id string) ([]string, error) {
 rows, err := tx.QueryContext(ctx, `SELECT o.account_id FROM message_observations o
  JOIN messages m ON m.id=o.message_id JOIN rooms r ON r.id=m.room_id
  WHERE r.id=$1 AND o.message_id=$3 AND o.source IN ('visible','all')
   AND NOT EXISTS(SELECT 1 FROM native_mask_messages b WHERE b.message_id=m.id)
   AND ((r.group_name IS NULL AND o.account_id IN (r.low_id,r.high_id))
    OR EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=o.account_id AND g.left_at IS NULL))
   AND NOT EXISTS (SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=o.account_id) OR (b.blocker=o.account_id AND b.blocked=$2))
   AND (o.account_id=$2 OR (o.receipt_shared IS DISTINCT FROM false AND coalesce((SELECT read_receipts FROM chat_preferences WHERE account_id=o.account_id),true)
    AND coalesce((SELECT read_receipts FROM chat_preferences WHERE account_id=$2),true)))
  ORDER BY o.account_id`, room, owner, id)
 if err != nil { return nil, err }
 defer rows.Close()
 receipts := []string{}
 for rows.Next() {
  var account string
  if err := rows.Scan(&account); err != nil { return nil, err }
  receipts = append(receipts, membershipID(room, account))
 }
 return receipts, rows.Err()
}
type unreadProjection struct{Count int64;First *string;Expirations []map[string]any;Manual bool}
func unreadFor(ctx context.Context,tx *sql.Tx,room,owner string)(unreadProjection,error){
 return unreadForTopic(ctx,tx,room,owner,"")
}
func unreadForTopic(ctx context.Context,tx *sql.Tx,room,owner,topic string)(unreadProjection,error){
 return unreadForScope(ctx,tx,room,owner,topic,"")
}
func unreadForScope(ctx context.Context,tx *sql.Tx,room,owner,topic,thread string)(unreadProjection,error){
 p:=unreadProjection{Expirations:[]map[string]any{}}
 err:=tx.QueryRowContext(ctx,"SELECT count(*),(array_agg(m.id ORDER BY m.created_at,m.id))[1] FROM messages m WHERE m.room_id=$1 AND ($3='' OR m.native_topic_id=$3) AND ($4='' OR m.native_parent_id=$4) AND "+unreadMessage,room,owner,topic,thread).Scan(&p.Count,&p.First);if err!=nil{return p,err}
 rows,err:=tx.QueryContext(ctx,"SELECT m.expires_at,count(*) FROM messages m WHERE m.room_id=$1 AND ($3='' OR m.native_topic_id=$3) AND ($4='' OR m.native_parent_id=$4) AND "+unreadMessage+" AND m.expires_at IS NOT NULL GROUP BY m.expires_at ORDER BY m.expires_at",room,owner,topic,thread);if err!=nil{return p,err}
 for rows.Next(){var at time.Time;var count int64;if err=rows.Scan(&at,&count);err!=nil{rows.Close();return p,err};p.Expirations=append(p.Expirations,map[string]any{"expiresAt":nativeStamp(at),"count":count})};err=rows.Err();rows.Close();if err!=nil{return p,err}
 if topic!=""||thread!=""{return p,nil}
 err=tx.QueryRowContext(ctx,"SELECT coalesce((SELECT manual_unread FROM room_attention WHERE room_id=$1 AND account_id=$2),false)",room,owner).Scan(&p.Manual);return p,err
}
func nativeSummary(ctx context.Context,tx *sql.Tx,room,owner string)(map[string]any,error){
 var low,high,groupName,photoID,photoMediaType *string;var created,updated time.Time;var broadcast,screenPrivacy,myScreenPrivacy bool;var ttlSeconds,slowModeSeconds int;var ttlRevision int64
 err:=tx.QueryRowContext(ctx,"SELECT low_id,high_id,group_name,group_broadcast,group_screen_privacy,p.id,p.media_type,r.native_expiry_seconds,r.native_expiry_revision,r.group_slow_mode_seconds,COALESCE((SELECT enabled FROM native_room_screen_privacy p WHERE p.room_id=r.id AND p.account_id=$2),true),created_at,greatest(created_at,changed_at,coalesce((SELECT max(created_at) FROM messages WHERE room_id=r.id),created_at)) FROM rooms r LEFT JOIN native_group_photos p ON p.room_id=r.id WHERE r.id=$1 AND "+nativeRoomVisible("$2"),room,owner).Scan(&low,&high,&groupName,&broadcast,&screenPrivacy,&photoID,&photoMediaType,&ttlSeconds,&ttlRevision,&slowModeSeconds,&myScreenPrivacy,&created,&updated)
 if errors.Is(err,sql.ErrNoRows){return nil,fail(404,"Conversation unavailable.")};if err!=nil{return nil,err}
 isNotebook:=nativeNotebookID(room)
 if isNotebook{
  if groupName==nil||broadcast{return nil,fail(404,"Notebook unavailable.")}
  if err=nativeNotebookOwner(ctx,tx,owner,room);err!=nil{return nil,err}
 }
 members:=[]map[string]any{}
 roles:=map[string]string{};ids:=[]string{}
 if groupName!=nil{
  rows,e:=tx.QueryContext(ctx,"SELECT account_id,role FROM native_group_members WHERE room_id=$1 AND left_at IS NULL ORDER BY joined_at,account_id",room);if e!=nil{return nil,e}
  for rows.Next(){var id,role string;if e=rows.Scan(&id,&role);e!=nil{rows.Close();return nil,e};ids=append(ids,id);roles[id]=role};e=rows.Err();rows.Close();if e!=nil{return nil,e}
 }else{if low==nil||high==nil{return nil,fail(404,"Conversation unavailable.")};ids=[]string{*low,*high}}
 if isNotebook&&(len(ids)!=1||ids[0]!=owner){return nil,fail(404,"Notebook ownership could not be confirmed.")}
 for _,id:=range ids{
  u,e:=nativeSender(ctx,tx,id);if e!=nil{return nil,e};u["readMembershipId"]=membershipID(room,id);if groupName!=nil&&!isNotebook{u["role"]=roles[id]}
  var at *time.Time;var rev *string
  if e=tx.QueryRowContext(ctx,"SELECT (SELECT read_at FROM room_reads WHERE room_id=$1 AND account_id=$2),(SELECT revision FROM room_attention WHERE room_id=$1 AND account_id=$2)",room,id).Scan(&at,&rev);e!=nil{return nil,e}
  if id==owner{u["lastReadAt"]=at;if rev!=nil{u["readIntent"]=*rev+"."+membershipID(room,id)}}else{u["lastReadAt"]=nil}
  members=append(members,u)
 }
 p,err:=unreadFor(ctx,tx,room,owner);if err!=nil{return nil,err}
 var last any
 m,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages m WHERE room_id=$1 AND "+liveMessage+" ORDER BY created_at DESC,id DESC LIMIT 1",room))
 if err==nil{last,err=nativeMessage(ctx,tx,room,owner,m);if err!=nil{return nil,err}}else if !errors.Is(err,sql.ErrNoRows){return nil,err}
 var pinned,muted,archived *time.Time
 if err=tx.QueryRowContext(ctx,"SELECT (SELECT pinned_at FROM room_pins WHERE room_id=$1 AND account_id=$2),(SELECT muted_until FROM native_room_mutes WHERE room_id=$1 AND account_id=$2 AND muted_until>now()),(SELECT archived_at FROM native_room_archives WHERE room_id=$1 AND account_id=$2)",room,owner).Scan(&pinned,&muted,&archived);err!=nil{return nil,err}
 var draft *string
 if err=tx.QueryRowContext(ctx,`SELECT (SELECT d.draft FROM native_composer_drafts d
  JOIN rooms r ON r.id=d.room_id
  LEFT JOIN native_group_members g ON g.room_id=r.id AND g.account_id=d.account_id AND g.left_at IS NULL
  WHERE d.room_id=$1 AND d.account_id=$2 AND d.root_id=''
    AND d.joined_at=CASE WHEN r.group_name IS NULL THEN r.created_at ELSE g.joined_at END)`,room,owner).Scan(&draft);err!=nil{return nil,err}
 var photo any
 if photoID!=nil&&photoMediaType!=nil{photo="/api/uploads/"+*photoID+"."+nativeMediaExt(*photoMediaType)}
 return map[string]any{"photo":photo,"pinnedAt":pinned,"archivedAt":archived,"myDraft":draft,"mutedUntil":muted,"myMutedUntil":muted,"id":room,"isGroup":groupName!=nil&&!isNotebook,"isSelf":isNotebook,"broadcastMode":broadcast,"screenPrivacy":screenPrivacy,"myScreenPrivacy":myScreenPrivacy,"ttlSeconds":ttlSeconds,"ttlRevision":ttlRevision,"slowModeSeconds":slowModeSeconds,"name":groupName,"createdAt":created,"updatedAt":updated,"members":members,"lastMessage":last,"unreadCount":p.Count,"firstUnreadMessageId":p.First,"unreadExpirations":p.Expirations,"myManualUnread":p.Manual},nil
}
func (s *server) nativeInbox(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if r.URL.Query().Get("userId")!=owner{return fail(403,"Inbox account mismatch.")};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT r.id FROM rooms r WHERE "+nativeRoomVisible("$1")+" ORDER BY (SELECT pinned_at FROM room_pins p WHERE p.room_id=r.id AND p.account_id=$1) DESC NULLS LAST,coalesce((SELECT max(created_at) FROM messages WHERE room_id=r.id),r.created_at) DESC,r.id",owner)
 if err!=nil{return err};ids:=[]string{};for rows.Next(){var id string;if err=rows.Scan(&id);err!=nil{rows.Close();return err};ids=append(ids,id)};err=rows.Err();rows.Close();if err!=nil{return err}
 items:=[]map[string]any{};for _,id:=range ids{v,e:=nativeSummary(ctx,tx,id,owner);if e!=nil{return e};items=append(items,v)}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"inboxVersion":1,"ownerId":owner,"complete":true,"conversations":items});return nil
}
func (s *server) nativeRoom(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeUser(r,owner);err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 room:=r.PathValue("room")
 v,err:=nativeSummary(ctx,tx,room,owner);if err!=nil{return err}
 if nativeGroupID(room){
  link,expiry,e:=s.groupInviteCodeForAdmin(ctx,tx,owner,room);if e!=nil{return e}
  if link!=""{v["inviteCode"]=link;v["inviteExpiresAt"]=expiry}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"historyScopeVersion":1,"ownerId":owner,"conversationId":room,"conversation":v});return nil
}
func (s *server) nativeCreateRoom(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var b nativeRoomCreate
 if err=decode(w,r,&b);err!=nil{return err};if b.CreatorID!=owner{return fail(403,"Account mismatch.")};if b.IsGroup{return s.nativeCreateGroup(w,r,owner,b)};if strings.HasSuffix(r.URL.Path,"/create-v2"){return fail(400,"Group creation required.")}
 peer:="";for _,id:=range b.MemberIDs{if id==owner{continue};if peer!=""&&peer!=id{return fail(400,"Select one contact.")};peer=id}
 low,high,err:=pair(owner,peer);if err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,low,high);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 denied,err:=blocked(ctx,tx,low,high);if err!=nil{return err};if denied{return fail(404,"Conversation unavailable.")}
 c,err:=getConnection(ctx,tx,low,high);if err!=nil{return err};if c.State!="accepted"{return fail(403,"An accepted Spark is required.")}
 id,err:=randomHex(16);if err!=nil{return err}
 err=tx.QueryRowContext(ctx,"INSERT INTO rooms(id,low_id,high_id) VALUES($1,$2,$3) ON CONFLICT(low_id,high_id) WHERE retired_at IS NULL DO NOTHING RETURNING id",id,low,high).Scan(&id)
 if errors.Is(err,sql.ErrNoRows){err=tx.QueryRowContext(ctx,"SELECT id FROM rooms WHERE low_id=$1 AND high_id=$2 AND retired_at IS NULL",low,high).Scan(&id)};if err!=nil{return err}
 v,err:=nativeSummary(ctx,tx,id,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"conversation":v});return nil
}
type nativeSyncCursor struct{Room,Owner string;From,UpperAt,AfterAt time.Time;UpperID,AfterID string;Topic string `json:",omitempty"`}
func(s *server) encodeNativeSync(c nativeSyncCursor)string{
 b,_:=json.Marshal(c);mac:=hmac.New(sha256.New,s.secret);mac.Write([]byte("native-sync-v1:"));mac.Write(b)
 return base64.RawURLEncoding.EncodeToString(b)+"."+base64.RawURLEncoding.EncodeToString(mac.Sum(nil))
}
func(s *server) decodeNativeSync(raw string)(nativeSyncCursor,error){
 var c nativeSyncCursor;if len(raw)>2048{return c,fail(400,"Invalid sync cursor.")}
 parts:=strings.Split(raw,".");if len(parts)!=2{return c,fail(400,"Invalid sync cursor.")}
 b,e:=base64.RawURLEncoding.DecodeString(parts[0]);if e!=nil{return c,fail(400,"Invalid sync cursor.")}
 sig,e:=base64.RawURLEncoding.DecodeString(parts[1]);mac:=hmac.New(sha256.New,s.secret);mac.Write([]byte("native-sync-v1:"));mac.Write(b)
 if e!=nil||!hmac.Equal(sig,mac.Sum(nil))||json.Unmarshal(b,&c)!=nil{return c,fail(400,"Invalid sync cursor.")};return c,nil
}
func(s *server) nativeMessages(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=nativeUser(r,owner);err!=nil{return err}
 ctx:=r.Context();room:=r.PathValue("room");q:=r.URL.Query()
 if q.Has("threadId"){return fail(409,"Native thread history is not yet available.")}
 topic:=q.Get("topicId")
 if q.Has("topicId")&&!nativeCursorID.MatchString(topic){return fail(400,"Invalid topic identity.")}
 limit:=50;if v:=q.Get("limit");v!=""{limit,err=strconv.Atoi(v);if err!=nil||limit<1||limit>200{return fail(400,"Invalid page size.")}}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var allowed bool;err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE id=$1 AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&allowed);if err!=nil{return err};if !allowed{return fail(404,"Conversation unavailable.")}
 var rows *sql.Rows;var cursor nativeSyncCursor;syncMode:=q.Has("syncFrom")||q.Has("syncCursor");search:=strings.TrimSpace(q.Get("q"))
 if syncMode{
  if q.Has("before")||q.Has("after")||q.Has("since")||search!=""||q.Has("syncFrom")&&q.Has("syncCursor"){return fail(400,"Invalid sync request.")}
  if q.Has("syncCursor"){cursor,err=s.decodeNativeSync(q.Get("syncCursor"));if err!=nil{return err};if cursor.Room!=room||cursor.Owner!=owner||(topic!=""&&topic!=cursor.Topic){return fail(400,"Invalid sync scope.")};topic=cursor.Topic
   if topic!=""{if err=requireNativeTopic(ctx,tx,room,topic);err!=nil{return err}}
  }else{
   if topic!=""{if err=requireNativeTopic(ctx,tx,room,topic);err!=nil{return err}}
   cursor.Room=room;cursor.Owner=owner;cursor.Topic=topic;cursor.From,err=time.Parse(time.RFC3339Nano,q.Get("syncFrom"));if err!=nil{return fail(400,"Invalid sync start.")}
   err=tx.QueryRowContext(ctx,"SELECT created_at,id FROM messages WHERE room_id=$1 AND created_at>=$2 AND ($3='' OR native_topic_id=$3) ORDER BY created_at DESC,id DESC LIMIT 1",room,cursor.From,topic).Scan(&cursor.UpperAt,&cursor.UpperID)
   if errors.Is(err,sql.ErrNoRows){if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"historyScopeVersion":1,"ownerId":owner,"conversationId":room,"messages":[]any{},"hasMore":false,"total":0,"syncVersion":1,"nextSyncCursor":nil});return nil};if err!=nil{return err}
  }
  rows,err=tx.QueryContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND created_at>=$2 AND (created_at,id)<=($3,$4) AND ($5='' OR (created_at,id)>($6,$5)) AND ($8='' OR native_topic_id=$8) ORDER BY created_at,id LIMIT $7",room,cursor.From,cursor.UpperAt,cursor.UpperID,cursor.AfterID,cursor.AfterAt,limit+1,topic)
 }else{
  if topic!=""{if err=requireNativeTopic(ctx,tx,room,topic);err!=nil{return err}}
  var before,since time.Time;beforeRaw:=q.Get("before");key:=q.Get("beforeId")
  if beforeRaw!=""{before,err=time.Parse(time.RFC3339Nano,beforeRaw);if err!=nil{return fail(400,"Invalid history boundary.")}}else if key!=""{return fail(400,"Missing history boundary.")}
  for _,k:=range []string{"after","since"}{if v:=q.Get(k);v!=""{at,e:=time.Parse(time.RFC3339Nano,v);if e!=nil{return fail(400,"Invalid history boundary.")};if at.After(since){since=at}}}
  if utf8.RuneCountInString(search)>200{return fail(400,"Search too long.")}
  if search!=""{limit=min(limit,100)}
  rows,err=tx.QueryContext(ctx,"SELECT "+messageColumns+" FROM messages m WHERE room_id=$1 AND (NOT $2 OR ($3='' AND created_at<$4) OR ($3<>'' AND (created_at,id)<($4,$3))) AND (NOT $5 OR created_at>$6) AND ($7='' OR (NOT m.native_view_once AND "+liveMessage+" AND "+nativeSearchableMessage+" AND (strpos(lower(body),lower($7))>0 OR strpos(lower(coalesce(file_name,'')),lower($7))>0))) AND ($9='' OR native_topic_id=$9) ORDER BY created_at DESC,id DESC LIMIT $8",room,beforeRaw!="",key,before,!since.IsZero(),since,search,limit+1,topic)
 }
 if err!=nil{return err};items:=[]message{};for rows.Next(){v,e:=scanMessage(rows);if e!=nil{rows.Close();return e};items=append(items,v)};err=rows.Err();rows.Close();if err!=nil{return err}
 more:=len(items)>limit;if more{items=items[:limit]}
 result:=map[string]any{"historyScopeVersion":1,"ownerId":owner,"conversationId":room,"hasMore":more};var total int64
 if syncMode{result["syncVersion"]=1;result["nextSyncCursor"]=nil;if more{last:=items[len(items)-1];cursor.AfterAt=last.CreatedAt;cursor.AfterID=last.ID;result["nextSyncCursor"]=s.encodeNativeSync(cursor)};total=int64(len(items))}else{
  for i,j:=0,len(items)-1;i<j;i,j=i+1,j-1{items[i],items[j]=items[j],items[i]}
  err=tx.QueryRowContext(ctx,"SELECT count(*) FROM messages m WHERE room_id=$1 AND ($2='' OR (NOT m.native_view_once AND "+liveMessage+" AND "+nativeSearchableMessage+" AND (strpos(lower(body),lower($2))>0 OR strpos(lower(coalesce(file_name,'')),lower($2))>0))) AND ($3='' OR native_topic_id=$3)",room,search,topic).Scan(&total);if err!=nil{return err}
  if search!=""{result["hasMore"]=false}
 }
 out:=[]map[string]any{};for _,m:=range items{v,e:=nativeMessage(ctx,tx,room,owner,m);if e!=nil{return e};out=append(out,v)}
 result["messages"]=out;result["total"]=total;if err=tx.Commit();err!=nil{return err};respond(w,200,result);return nil
}

// nativeSetScreenPrivacy writes only the authenticated viewer's personal
// veil preference. It never changes the conversation-wide group setting.
func (s *server) nativeSetScreenPrivacy(w http.ResponseWriter, r *http.Request) error {
 privateNativeMessageResponse(w)
 owner, err := s.actor(r)
 if err != nil {
  return err
 }
 var input struct {
  UserID string `json:"userId"`
  On     *bool  `json:"on"`
 }
 if err := decode(w, r, &input); err != nil {
  return err
 }
 if input.UserID != owner {
  return fail(http.StatusForbidden, "Account mismatch.")
 }
 if input.On == nil {
  return fail(http.StatusBadRequest, "Choose a screen privacy setting.")
 }
 ctx, room := r.Context(), r.PathValue("room")
 tx, err := s.db.BeginTx(ctx, nil)
 if err != nil {
  return err
 }
 defer tx.Rollback()
 if err := lockRoom(ctx, tx, r, owner, room, false); err != nil {
  return err
 }
 if _, err := tx.ExecContext(ctx, `WITH changed AS (
  INSERT INTO native_room_screen_privacy(room_id,account_id,enabled)
  VALUES ($1,$2,$3)
  ON CONFLICT(room_id,account_id) DO UPDATE SET enabled=EXCLUDED.enabled
  WHERE native_room_screen_privacy.enabled IS DISTINCT FROM EXCLUDED.enabled
  RETURNING account_id
 ) INSERT INTO account_events(account_id) SELECT account_id FROM changed`, room, owner, *input.On); err != nil {
  return err
 }
 if err := tx.Commit(); err != nil {
  return err
 }
 respond(w, http.StatusOK, map[string]any{"ok": true, "screenPrivacy": *input.On, "privacyReceiptVersion": 1,
  "conversationId": room, "userId": owner})
 return nil
}

// Reviewed shared veil for visible direct chats and groups. The persisted flag
// is already projected in nativeSummary for both; a personal setting is separate.
func (s *server) nativeReviewedRoomScreenPrivacy(w http.ResponseWriter,r *http.Request) error {
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 room,ctx:=r.PathValue("room"),r.Context()
 if !nativeHistoryID(room)||nativeNotebookID(room){return fail(http.StatusNotFound,"Conversation unavailable.")}
 var input struct {
  UserID string `json:"userId"`
  Previous *bool `json:"expected"`
  On *bool `json:"on"`
 }
 if err=decode(w,r,&input);err!=nil{return err}
 if input.UserID!=owner{return fail(http.StatusForbidden,"Account mismatch.")}
 if input.Previous==nil||input.On==nil{return fail(http.StatusBadRequest,"Review the current room screen-security setting.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err}
 defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 var current bool
 if err=tx.QueryRowContext(ctx,"SELECT group_screen_privacy FROM rooms WHERE id=$1",room).Scan(&current);err!=nil{return err}
 if current!=*input.Previous{return fail(http.StatusConflict,"Room screen security changed. Review the current setting before updating it.")}
 if current!=*input.On {
  // The existing rooms trigger notifies direct participants and current group members.
  if _,err=tx.ExecContext(ctx,"UPDATE rooms SET group_screen_privacy=$2,changed_at=now() WHERE id=$1",room,*input.On);err!=nil{return err}
 }
 summary,err:=nativeSummary(ctx,tx,room,owner);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,http.StatusOK,map[string]any{"conversation":summary,"roomPrivacyReceipt":map[string]any{
  "version":1,"userId":owner,"conversationId":room,"previous":current,"current":*input.On,
 }})
 return nil
}
