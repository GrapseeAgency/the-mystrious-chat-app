package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode"
 "unicode/utf16"
)

const maxLiveNativeTopics = 128

func requireNativeTopic(ctx context.Context,tx *sql.Tx,room,topic string)error{
 var found bool
 if err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM native_group_topics WHERE room_id=$1 AND id=$2 AND retired_at IS NULL)",room,topic).Scan(&found);err!=nil{return err}
 if !found{return fail(http.StatusNotFound,"Topic unavailable.")}
 return nil
}

type nativeTopicSummary struct{
 ID string `json:"id"`
 Name string `json:"name"`
 Emoji string `json:"emoji"`
 LastMessageAt string `json:"lastMessageAt"`
 MessageCount int64 `json:"messageCount"`
 UnreadCount int64 `json:"unreadCount"`
 FirstUnread *string `json:"firstUnreadMessageId"`
 UnreadExpirations []map[string]any `json:"unreadExpirations"`
 CanRetire bool `json:"canRetire"`
}

func nativeTopicSummaries(ctx context.Context,tx *sql.Tx,room,owner,only string)([]nativeTopicSummary,error){
 rows,err:=tx.QueryContext(ctx,`SELECT t.id,t.name,t.emoji,greatest(t.created_at,coalesce(a.last_at,t.created_at)),a.total,
  EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=t.room_id AND g.account_id=$3
    AND g.left_at IS NULL AND (g.role='admin' OR t.created_by=$3))
  FROM native_group_topics t LEFT JOIN LATERAL(
   SELECT max(m.created_at) AS last_at,count(*) AS total FROM messages m WHERE m.room_id=t.room_id
    AND m.native_topic_id=t.id AND `+liveMessage+`
  ) a ON true WHERE t.room_id=$1 AND t.retired_at IS NULL AND ($2='' OR t.id=$2)
  ORDER BY greatest(t.created_at,coalesce(a.last_at,t.created_at)) DESC,t.id COLLATE "C"`,room,only,owner)
 if err!=nil{return nil,err};defer rows.Close()
 topics:=[]nativeTopicSummary{}
 for rows.Next(){
  var t nativeTopicSummary
  var at time.Time
  if err=rows.Scan(&t.ID,&t.Name,&t.Emoji,&at,&t.MessageCount,&t.CanRetire);err!=nil{return nil,err}
  t.LastMessageAt=nativeStamp(at)
  topics=append(topics,t)
 }
 if err=rows.Err();err!=nil{return nil,err}
 if err=rows.Close();err!=nil{return nil,err}
 for i:=range topics{
  unread,err:=unreadForTopic(ctx,tx,room,owner,topics[i].ID)
  if err!=nil{return nil,err}
  topics[i].UnreadCount=unread.Count
  topics[i].FirstUnread=unread.First
  topics[i].UnreadExpirations=unread.Expirations
 }
 return topics,nil
}

func(s *server) nativeTopics(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 if err=nativeUser(r,owner);err!=nil{return err}
 room:=r.PathValue("room")
 if !nativeHistoryID(room){return fail(http.StatusBadRequest,"Invalid conversation identity.")}
 ctx,cancel:=context.WithTimeout(r.Context(),12*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var allowed bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&allowed);err!=nil{return err}
 if !allowed{return fail(http.StatusNotFound,"Conversation unavailable.")}
 topics,err:=nativeTopicSummaries(ctx,tx,room,owner,"");if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,http.StatusOK,map[string]any{"historyScopeVersion":1,"ownerId":owner,"conversationId":room,"complete":true,"topics":topics})
 return nil
}

func(s *server) nativeCreateTopic(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 room:=r.PathValue("room")
 if !nativeGroupID(room)||!nativeHistoryID(room){return fail(http.StatusBadRequest,"Topics require a group.")}
 var b struct{
  UserID string `json:"userId"`
  Name string `json:"name"`
  Emoji string `json:"emoji,omitempty"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if b.UserID!=owner{return fail(http.StatusForbidden,"Account mismatch.")}
 name:=strings.TrimSpace(b.Name)
 if name==""||len(utf16.Encode([]rune(name)))>32||strings.IndexFunc(name,unicode.IsControl)>=0{
  return fail(http.StatusBadRequest,"Topic names must contain 1 to 32 characters.")
 }
 emoji:=strings.TrimSpace(b.Emoji)
 if !oneOf(emoji,"chat","palette","rocket","brain","confetti","wrench","pin","coffee"){emoji="chat"}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockNativeGroup(ctx,tx,r,owner,room,false);err!=nil{return err}
 var id string
 status:=http.StatusOK
 err=tx.QueryRowContext(ctx,"SELECT id FROM native_group_topics WHERE room_id=$1 AND retired_at IS NULL AND lower(name)=lower($2)",room,name).Scan(&id)
 if errors.Is(err,sql.ErrNoRows){
  var count int
  if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_group_topics WHERE room_id=$1 AND retired_at IS NULL",room).Scan(&count);err!=nil{return err}
  if count>=maxLiveNativeTopics{return fail(http.StatusConflict,"This group has reached its topic limit.")}
  id,err=randomHex(16);if err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"INSERT INTO native_group_topics(id,room_id,created_by,name,emoji) VALUES($1,$2,$3,$4,$5)",id,room,owner,name,emoji);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"UPDATE rooms SET changed_at=now() WHERE id=$1",room);err!=nil{return err}
  status=http.StatusCreated
 }else if err!=nil{return err}
 rows,err:=nativeTopicSummaries(ctx,tx,room,owner,id);if err!=nil{return err}
 if len(rows)!=1{return fail(http.StatusNotFound,"Topic unavailable.")}
 if err=tx.Commit();err!=nil{return err}
 respond(w,status,map[string]any{"historyScopeVersion":1,"ownerId":owner,"conversationId":room,"topic":rows[0]})
 return nil
}

func(s *server) nativeRetireTopic(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 id:=r.PathValue("topic")
 if !nativeCursorID.MatchString(id){return fail(http.StatusBadRequest,"Invalid topic identity.")}
 named:=r.URL.Query().Get("userId")
 if named==""{
  var input struct{UserID string `json:"userId"`}
  if err=decode(w,r,&input);err!=nil{return err}
  named=input.UserID
 }
 if named!=owner{return fail(http.StatusForbidden,"Account mismatch.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 var room string
 err=tx.QueryRowContext(ctx,"SELECT r.id FROM native_group_topics t JOIN rooms r ON r.id=t.room_id WHERE t.id=$1 AND "+nativeRoomVisible("$2"),id,owner).Scan(&room)
 if errors.Is(err,sql.ErrNoRows){return fail(http.StatusNotFound,"Topic unavailable.")}
 if err!=nil{return err}
 if values,provided:=r.URL.Query()["conversationId"];provided&&(len(values)!=1||values[0]!=room){return fail(http.StatusNotFound,"Topic unavailable.")}
 if err=lockNativeGroup(ctx,tx,r,owner,room,false);err!=nil{return err}
 var authorized bool
 err=tx.QueryRowContext(ctx,`SELECT coalesce(t.created_by=$2,false) OR g.role='admin'
  FROM native_group_topics t JOIN native_group_members g ON g.room_id=t.room_id AND g.account_id=$2 AND g.left_at IS NULL
  WHERE t.id=$1 AND t.room_id=$3`,id,owner,room).Scan(&authorized)
 if errors.Is(err,sql.ErrNoRows){return fail(http.StatusNotFound,"Topic unavailable.")}
 if err!=nil{return err}
 if !authorized{return fail(http.StatusForbidden,"Only the topic creator or a group admin can delete this topic.")}
 result,err:=tx.ExecContext(ctx,"UPDATE native_group_topics SET retired_at=clock_timestamp() WHERE id=$1 AND room_id=$2 AND retired_at IS NULL",id,room)
 if err!=nil{return err}
 changed,err:=result.RowsAffected();if err!=nil{return err}
 if changed!=0{
  // The message projection now returns a null topic for these rows. Keeping
  // their original identity avoids rewriting history or replaying old sends.
  if _,err=tx.ExecContext(ctx,"UPDATE rooms SET changed_at=now() WHERE id=$1",room);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,http.StatusOK,map[string]any{"historyScopeVersion":1,"ownerId":owner,"conversationId":room,"topicId":id,"ok":true})
 return nil
}
