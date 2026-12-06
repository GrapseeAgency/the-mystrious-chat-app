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
 "strings"
 "time"
 "unicode/utf16"
)

const nativeSearchLimit = 30

type nativeSearchCursor struct {
 Version int `json:"v"`
 Scope string `json:"scope"`
 Before nativeHistoryPosition `json:"before"`
 Expires time.Time `json:"expires"`
}

func (s *server) nativeSearchMAC(body []byte) []byte {
 mac:=hmac.New(sha256.New,s.secret)
 mac.Write([]byte("native-search-v1:"))
 mac.Write(body)
 return mac.Sum(nil)
}

func (s *server) nativeSearchToken(c nativeSearchCursor)(string,error){
 raw,err:=json.Marshal(c)
 if err!=nil{return "",err}
 return base64.RawURLEncoding.EncodeToString(raw)+"."+base64.RawURLEncoding.EncodeToString(s.nativeSearchMAC(raw)),nil
}

func (s *server) readNativeSearchCursor(raw,scope string)(nativeSearchCursor,error){
 var c nativeSearchCursor
 invalid:=fail(http.StatusBadRequest,"Invalid search cursor. Start a new search.")
 if len(raw)>2048{return c,invalid}
 body,signature,ok:=strings.Cut(raw,".")
 if !ok{return c,invalid}
 decoded,err:=base64.RawURLEncoding.DecodeString(body)
 if err!=nil{return c,invalid}
 sig,err:=base64.RawURLEncoding.DecodeString(signature)
 if err!=nil||!hmac.Equal(sig,s.nativeSearchMAC(decoded))||
  json.Unmarshal(decoded,&c)!=nil||c.Version!=1||c.Scope!=scope||
  !nativeHistoryID(c.Before.ID)||c.Before.CreatedAt.IsZero()||!c.Expires.After(time.Now()){
  return c,invalid
 }
 return c,nil
}

type nativeSearchHit struct{
 ID,Room,Title string
 Group bool
 At time.Time
}

// Query only live messages in rooms the current viewer can access. Search
// results use the same message identity as the room's anchored history.
func(s *server) nativeSearch(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 q:=r.URL.Query()
 needle:=strings.TrimSpace(q.Get("q"))
 if q.Get("userId")==""||needle==""||len(utf16.Encode([]rune(needle)))>64||strings.ContainsRune(needle,0){
  return fail(http.StatusBadRequest,"A user and search text of 1 to 64 UTF-16 units are required.")
 }
 if err=nativeUser(r,owner);err!=nil{return err}
 room,topic:=q.Get("roomId"),q.Get("topicId")
 if (q.Has("roomId")&&!nativeHistoryID(room))||(q.Has("topicId")&&(room==""||!nativeHistoryID(topic))){
  return fail(http.StatusBadRequest,"Invalid room or topic search.")
 }

 // Keep the query itself out of the signed continuation token. A cursor for
 // a room cannot be replayed in Global Search or across topic boundaries.
 scope:=s.digest("native-search-scope-v1", owner, needle)
 if room!=""{scope=s.digest("native-room-search-v1",owner,room,topic,needle)}
 cursor:=nativeSearchCursor{Version:1,Scope:scope,Expires:time.Now().UTC().Add(20*time.Minute)}
 if q.Has("cursor"){
  cursor,err=s.readNativeSearchCursor(q.Get("cursor"),scope)
  if err!=nil{return err}
 }
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second)
 defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if room!=""{
  var permitted bool
  err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&permitted)
  if err!=nil{return err}
  if !permitted{return fail(http.StatusNotFound,"Conversation unavailable.")}
  if topic!=""{if err=requireNativeTopic(ctx,tx,room,topic);err!=nil{return err}}
 }

 rows,err:=tx.QueryContext(ctx,`SELECT m.id,r.id,m.created_at,r.group_name IS NOT NULL,
  coalesce(nullif(r.group_name,''),peer.name,'Chat')
  FROM messages m JOIN rooms r ON r.id=m.room_id
  LEFT JOIN accounts peer ON peer.id=CASE WHEN r.low_id=$1 THEN r.high_id WHEN r.high_id=$1 THEN r.low_id END
  WHERE `+nativeRoomVisible("$1")+" AND NOT m.native_view_once AND "+liveMessage+`
   AND (strpos(lower(m.body),lower($2))>0 OR strpos(lower(coalesce(m.file_name,'')),lower($2))>0)
   AND ($3::text='' OR `+nativeHistoryTuple+`<($4::timestamptz,$3::text COLLATE "C"))
   AND ($6::text='' OR m.room_id=$6)
   AND ($7::text='' OR m.native_topic_id=$7)
   AND ($6::text='' OR (
    m.effect NOT IN ('magic','explosive') AND
    (m.native_parent_id IS NULL OR EXISTS (
     SELECT 1 FROM messages parent WHERE parent.id=m.native_parent_id AND parent.room_id=m.room_id
      AND parent.native_parent_id IS NULL AND parent.deleted_at IS NULL
      AND (parent.expires_at IS NULL OR parent.expires_at>now())
    ))
   ))
  ORDER BY m.created_at DESC,m.id COLLATE "C" DESC LIMIT $5`, owner,needle,cursor.Before.ID,cursor.Before.CreatedAt,nativeSearchLimit+1,room,topic)
 if err!=nil{return err}
 defer rows.Close()
 hits:=make([]nativeSearchHit,0,nativeSearchLimit+1)
 for rows.Next(){
  var hit nativeSearchHit
  if err=rows.Scan(&hit.ID,&hit.Room,&hit.At,&hit.Group,&hit.Title);err!=nil{return err}
  hits=append(hits,hit)
 }
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 more:=len(hits)>nativeSearchLimit
 if more{hits=hits[:nativeSearchLimit]}

 type renderedHit struct{Wire map[string]any; Expires *time.Time}
 rendered:=make([]renderedHit,0,len(hits))
 for _,hit:=range hits{
  msg,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND id=$2",hit.Room,hit.ID))
  if errors.Is(err,sql.ErrNoRows){continue}
  if err!=nil{return err}
  if msg.DeletedAt!=nil||(msg.ExpiresAt!=nil&&!msg.ExpiresAt.After(time.Now())){continue}
  wire,err:=nativeMessage(ctx,tx,hit.Room,owner,msg)
  if err!=nil{return err}
  if wire["kind"]=="location"{delete(wire,"payload")}
  wire["conversationName"],wire["isGroup"]=hit.Title,hit.Group
  if room!=""{
   // Search does not grant media or effect playback. Only a bounded text
   // preview and navigation context leave this legacy-compatible route.
   body,_:=wire["content"].(string)
   chars:=[]rune(body)
   if len(chars)>320{body=string(chars[:320])+"…"}
   wire=map[string]any{"id":hit.ID,"conversationId":room,"conversationName":hit.Title,"isGroup":hit.Group,
    "content":body,"kind":wire["kind"],"createdAt":wire["createdAt"],"deletedAt":wire["deletedAt"],
    "expiresAt":wire["expiresAt"],"viewOnce":wire["viewOnce"],"topicId":wire["topicId"],"parentId":wire["parentId"],
    "sender":wire["sender"],"anon":wire["anon"],"anonAlias":wire["anonAlias"],"fileName":wire["fileName"]}
  }
  rendered=append(rendered,renderedHit{Wire:wire,Expires:msg.ExpiresAt})
 }
 var next any
 if more{
  tail:=hits[len(hits)-1]
  cursor.Before=nativeHistoryPosition{ID:tail.ID,CreatedAt:tail.At.UTC()}
  next,err=s.nativeSearchToken(cursor)
  if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 out:=[]map[string]any{}
 at:=time.Now()
 for _,hit:=range rendered{
  if hit.Expires==nil||hit.Expires.After(at){out=append(out,hit.Wire)}
 }
 respond(w,http.StatusOK,map[string]any{"feedPageVersion":1,"searchScopeVersion":1,"ownerId":owner,
  "searchQuery":q.Get("q"),"requestCursor":q.Get("cursor"),"searchRoomId":room,"searchTopicId":topic,
  "messages":out,"hasMore":more,"nextCursor":next,"total":len(out)})
 return nil
}
