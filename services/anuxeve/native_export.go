package main

import (
 "crypto/hmac"
 "crypto/sha256"
 "database/sql"
 "encoding/base64"
 "encoding/json"
 "errors"
 "net/http"
 "strings"
 "time"
)

const nativeExportLimit = 200
const nativeExportLifetime = 20*time.Minute

type nativeExportCursor struct {
 Version int `json:"v"`
 Owner string `json:"owner"`
 Room string `json:"room"`
 Upper nativeHistoryPosition `json:"upper"`
 After nativeHistoryPosition `json:"after"`
 Expires time.Time `json:"expires"`
}

func (s *server) nativeExportMAC(raw []byte) []byte {
 mac:=hmac.New(sha256.New,s.secret)
 mac.Write([]byte("native-export-v1:"))
 mac.Write(raw)
 return mac.Sum(nil)
}

func (s *server) encodeNativeExport(cursor nativeExportCursor) (string,error) {
 raw,err:=json.Marshal(cursor)
 if err!=nil{return "",err}
 return base64.RawURLEncoding.EncodeToString(raw)+"."+base64.RawURLEncoding.EncodeToString(s.nativeExportMAC(raw)),nil
}

func (s *server) readNativeExportCursor(raw,owner,room string) (nativeExportCursor,error) {
 var cursor nativeExportCursor
 invalid:=fail(http.StatusBadRequest,"Invalid export cursor.")
 if len(raw)>4096{return cursor,invalid}
 bodyPart,signaturePart,ok:=strings.Cut(raw,".")
 if !ok{return cursor,invalid}
 body,err:=base64.RawURLEncoding.DecodeString(bodyPart)
 if err!=nil{return cursor,invalid}
 signature,err:=base64.RawURLEncoding.DecodeString(signaturePart)
 if err!=nil||!hmac.Equal(signature,s.nativeExportMAC(body)){return cursor,invalid}
 if json.Unmarshal(body,&cursor)!=nil || cursor.Version!=1 || cursor.Owner!=owner || cursor.Room!=room ||
  !nativeHistoryID(cursor.Upper.ID)||!nativeHistoryID(cursor.After.ID) ||
  cursor.Upper.CreatedAt.IsZero()||cursor.After.CreatedAt.IsZero() ||
  cursor.After.CreatedAt.After(cursor.Upper.CreatedAt)||
  (cursor.After.CreatedAt.Equal(cursor.Upper.CreatedAt)&&cursor.After.ID>=cursor.Upper.ID) {
  return cursor,invalid
 }
 if !cursor.Expires.After(time.Now()){return cursor,fail(http.StatusGone,"Export cursor expired. Start a new export.")}
 return cursor,nil
}

type nativeExportRow struct {
 ID,Sender,Name,Body string
 Kind,Media *string
 Created time.Time
 Deleted,Expires *time.Time
}

func (v nativeExportRow) exportMessage(room string) map[string]any {
 content,kind:=v.Body,"text"
 if v.Deleted!=nil{
  content="Deleted message"
 }else{
  if v.Kind!=nil{kind=*v.Kind}else if v.Media!=nil{
   kind="file"
   if strings.HasPrefix(*v.Media,"image/"){kind="image"}
   if strings.HasPrefix(*v.Media,"audio/"){kind="audio"}
  }
  if v.Media!=nil&&content==" "{content=""}
 }
 // A transcript does not embed attachment URLs, reactions, quoted content,
 // account handles or richer poll and profile metadata.
 return map[string]any{
  "id":v.ID,"conversationId":room,"senderId":v.Sender,
  "sender":map[string]string{"id":v.Sender,"name":v.Name},
  "content":content,"kind":kind,"createdAt":nativeStamp(v.Created),
  "deletedAt":v.Deleted,"expiresAt":v.Expires,
 }
}

func(s *server) nativeExportPage(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 room:=r.PathValue("room")
 if !nativeHistoryID(room){return fail(http.StatusBadRequest,"Invalid conversation identity.")}
 if err=nativeUser(r,owner);err!=nil{return err}
 ctx:=r.Context();q:=r.URL.Query()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var allowed bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&allowed);err!=nil{return err}
 if !allowed{return fail(http.StatusNotFound,"Conversation unavailable.")}

 out:=[]map[string]any{}
 result:=map[string]any{"exportVersion":1,"exportPrivacyVersion":1,"historyScopeVersion":1,"ownerId":owner,"conversationId":room,"syncVersion":1,"messages":out,"hasMore":false,"total":0,"nextSyncCursor":nil,"exportPosition":nil}
 var cursor nativeExportCursor
 if q.Has("cursor"){
  cursor,err=s.readNativeExportCursor(q.Get("cursor"),owner,room)
  if err!=nil{return err}
 }else{
  cursor=nativeExportCursor{Version:1,Owner:owner,Room:room,Expires:time.Now().UTC().Add(nativeExportLifetime)}
  err=tx.QueryRowContext(ctx,`SELECT m.created_at,m.id FROM messages m WHERE `+nativeHistoryFilter+
   " AND NOT m.native_view_once AND "+liveNativeThreadRoot+
   ` ORDER BY m.created_at DESC,m.id COLLATE "C" DESC LIMIT 1`,room).Scan(&cursor.Upper.CreatedAt,&cursor.Upper.ID)
  if errors.Is(err,sql.ErrNoRows){
   if err=tx.Commit();err!=nil{return err}
   respond(w,http.StatusOK,result)
   return nil
  }
  if err!=nil{return err}
 }

 // An export can outlive its reader’s live room grant. Keep the public
 // persona in exported copies, including for the owner of a revealed mask.
 // Protected text must be projected out here before it can reach an export file;
 // a child also inherits its live root's disappearing-message restriction.
 rows,err:=tx.QueryContext(ctx,`SELECT m.id,
  CASE WHEN b.message_id IS NOT NULL THEN 'mask_'||b.session_id ELSE m.sender_id END,
  CASE WHEN b.message_id IS NOT NULL THEN coalesce(s.alias,'Masked sender') ELSE a.name END,
  CASE
   WHEN m.deleted_at IS NOT NULL THEN 'Deleted message'
   WHEN m.expires_at IS NOT NULL OR root.expires_at IS NOT NULL THEN 'Disappearing message'
   WHEN m.effect='magic' THEN 'Magic message'
   WHEN m.effect='explosive' THEN 'Explosive letters'
   WHEN m.effect='whisperline' THEN 'Whisperline note'
   ELSE m.body
  END,
  m.native_kind,m.media_type,m.created_at,m.deleted_at,least(m.expires_at,root.expires_at)
  FROM messages m JOIN accounts a ON a.id=m.sender_id
  LEFT JOIN messages root ON root.id=m.native_parent_id AND root.room_id=m.room_id
  LEFT JOIN native_mask_messages b ON b.message_id=m.id LEFT JOIN native_mask_sessions s ON s.id=b.session_id
  WHERE `+nativeHistoryFilter+" AND NOT m.native_view_once AND "+liveNativeThreadRoot+
  " AND "+nativeHistoryTuple+`<=($2::timestamptz,$3::text COLLATE "C")`+
  " AND ($4::text='' OR "+nativeHistoryTuple+`>($5::timestamptz,$4::text COLLATE "C"))
  ORDER BY m.created_at,m.id COLLATE "C" LIMIT $6`,room,cursor.Upper.CreatedAt,cursor.Upper.ID,
  cursor.After.ID,cursor.After.CreatedAt,nativeExportLimit+1)
 if err!=nil{return err}
 defer rows.Close()
 page:=make([]nativeExportRow,0,nativeExportLimit+1)
 for rows.Next(){
  var row nativeExportRow
  if err=rows.Scan(&row.ID,&row.Sender,&row.Name,&row.Body,&row.Kind,&row.Media,&row.Created,&row.Deleted,&row.Expires);err!=nil{return err}
  page=append(page,row)
 }
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 more:=len(page)>nativeExportLimit
 if more{page=page[:nativeExportLimit]}
 if len(page)>0{
  last:=page[len(page)-1]
  cursor.After=nativeHistoryPosition{ID:last.ID,CreatedAt:last.Created.UTC()}
  result["exportPosition"]=cursor.After
  if more{
   next,err:=s.encodeNativeExport(cursor)
   if err!=nil{return err}
   result["nextSyncCursor"]=next
  }
 }
 if err=tx.Commit();err!=nil{return err}
 at:=time.Now()
 for _,entry:=range page{
  if entry.Expires==nil||entry.Expires.After(at){out=append(out,entry.exportMessage(room))}
 }
 result["messages"],result["hasMore"],result["total"]=out,more,len(out)
 respond(w,http.StatusOK,result)
 return nil
}
