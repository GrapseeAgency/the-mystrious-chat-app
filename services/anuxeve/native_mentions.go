package main

import (
 "context"
 "database/sql"
 "encoding/json"
 "net/http"
 "strconv"
 "strings"
 "time"
 "unicode"
 "unicode/utf16"
)

type mentionRecipient struct {
 id, name, handle string
}

func nativeMentionBoundary(r rune) bool {
 return !unicode.IsLetter(r) && !unicode.IsNumber(r) && !unicode.IsMark(r) &&
  r != '_' && r != '@' && r != '\u200c' && r != '\u200d'
}

// Use the longest complete roster name at each explicit @ marker. Equal names
// written by different members are ambiguous and must not target either one.
// Email addresses and prefixes of longer words are not mention tokens.
func nativeMentionRecipients(body string, roster []mentionRecipient) []string {
 points := []rune(body)
 found := make(map[string]bool)
 ids := []string{}
 type candidate struct{ label,id string; size int }
 labels:=make([]candidate,0,len(roster)*2)
 for _,person:=range roster{
  for _,label:=range []string{strings.TrimSpace(person.name),person.handle}{
   if label!=""{labels=append(labels,candidate{label,person.id,len([]rune(label))})}
  }
 }
 for i, r := range points {
  if r != '@' || (i > 0 && !nativeMentionBoundary(points[i-1])) { continue }
  bestLen, bestID, ambiguous := 0, "", false
  for _, person := range labels {
   count:=person.size
   end:=i+1+count
   if count<bestLen||end>len(points)||(end<len(points)&&!nativeMentionBoundary(points[end]))||
    !strings.EqualFold(person.label,string(points[i+1:end])){continue}
   if count>bestLen {bestLen,bestID,ambiguous=count,person.id,false
   }else if person.id!=bestID{ambiguous=true}
  }
  if bestLen != 0 && !ambiguous && !found[bestID] {
   found[bestID] = true
   ids = append(ids,bestID)
  }
 }
 return ids
}

func nativeMentionsReady(ctx context.Context, tx *sql.Tx) (bool,error) {
 var ok bool
 err := tx.QueryRowContext(ctx,`SELECT to_regclass('native_message_mentions') IS NOT NULL`).Scan(&ok)
 return ok,err
}

// The enclosing send transaction owns the room lock. Persist only recipient
// IDs and only for a new ordinary message. Do not backfill old authorship.
func captureNativeMentions(ctx context.Context, tx *sql.Tx, sender, room string, msg message) error {
 if msg.Effect != "none" || !strings.ContainsRune(msg.Body,'@') || msg.FileName != nil { return nil }
 ready,err := nativeMentionsReady(ctx,tx)
 if err != nil || !ready { return err }
 rows,err := tx.QueryContext(ctx,`SELECT a.id,a.name,a.username FROM rooms r JOIN accounts a
  ON ((r.group_name IS NULL AND a.id IN(r.low_id,r.high_id)) OR
   (r.group_name IS NOT NULL AND EXISTS(SELECT 1 FROM native_group_members g
    WHERE g.room_id=r.id AND g.account_id=a.id AND g.left_at IS NULL)))
  WHERE r.id=$1 AND r.retired_at IS NULL
  ORDER BY a.id LIMIT 251`,room)
 if err != nil { return err }
 defer rows.Close()
 roster := []mentionRecipient{}
 for rows.Next() {
  var p mentionRecipient
  if err=rows.Scan(&p.id,&p.name,&p.handle); err!=nil { return err }
  roster=append(roster,p)
 }
 if err=rows.Err();err!=nil { return err }
 if err=rows.Close();err!=nil { return err }
 if len(roster)>250 { return nil }
 ids:=nativeMentionRecipients(msg.Body,roster)
 if len(ids)==0 { return nil }
 target,_:=json.Marshal(ids)
 _,err=tx.ExecContext(ctx,`INSERT INTO native_message_mentions(recipient_id,message_id,sent_at)
  SELECT a.id,$1,$2 FROM rooms r JOIN accounts a
  ON a.id IN(SELECT jsonb_array_elements_text($3::jsonb))
  WHERE r.id=$4 AND a.id<>$5 AND `+nativeRoomVisible("a.id")+ `
  AND NOT EXISTS(SELECT 1 FROM blocks b WHERE
   (b.blocker=$5 AND b.blocked=a.id) OR (b.blocker=a.id AND b.blocked=$5))
  ON CONFLICT(recipient_id,message_id) DO NOTHING`,msg.ID,msg.CreatedAt,string(target),room,sender)
 return err
}

func nativeMentionSnippet(body string) string {
 const limit = 160
 r := []rune(body)
 if len(utf16.Encode(r))<=limit { return body }
 n:=0
 for i,c:=range r {
  n++
  if c>0xffff { n++ }
  if n>=limit { return string(r[:i])+"…" }
 }
 return body
}

var nativeMentionLiveRows=`  FROM native_message_mentions p JOIN messages m ON m.id=p.message_id
  JOIN rooms r ON r.id=m.room_id JOIN accounts a ON a.id=m.sender_id
  LEFT JOIN messages parent ON parent.id=m.native_parent_id AND parent.room_id=r.id
  WHERE p.recipient_id=$1 AND m.sender_id<>$1 AND `+nativeRoomVisible("$1")+ ` AND `+liveMessage+ `
  AND NOT m.native_view_once AND m.native_topic_id IS NULL
  AND (m.native_parent_id IS NULL OR (parent.id IS NOT NULL AND parent.native_parent_id IS NULL
   AND parent.native_topic_id IS NULL AND parent.deleted_at IS NULL
   AND (parent.expires_at IS NULL OR parent.expires_at>now())
   AND NOT parent.native_view_once AND parent.effect='none'
   AND NOT EXISTS(SELECT 1 FROM native_mask_messages b WHERE b.message_id=parent.id)))
  AND m.effect='none' AND m.file_name IS NULL AND m.edited_at IS NULL AND m.native_rich_payload IS NULL
  AND coalesce(m.native_kind,'text')='text'
  AND NOT EXISTS(SELECT 1 FROM native_mask_messages b WHERE b.message_id=m.id)
  AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=m.sender_id)
    OR (b.blocked=$1 AND b.blocker=m.sender_id))
  AND (r.group_name IS NULL OR EXISTS(SELECT 1 FROM native_group_members g
   WHERE g.room_id=r.id AND g.account_id=$1 AND g.left_at IS NULL AND g.joined_at<=p.sent_at))`

func(s *server) nativeMentions(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 q:=r.URL.Query()
 if q.Get("userId")!=owner{return fail(403,"Mentions belong to the signed-in account.")}
 limit:=50
 if q.Has("limit"){
  limit,err=strconv.Atoi(q.Get("limit"))
  if err!=nil||limit<1||limit>100{return fail(400,"Choose a page size from 1 to 100.")}
 }

 // Use the same signed opaque envelope as private search with a distinct,
 // unguessable owner-and-session scope and a fixed continuation page size.
 scope:=s.digest("native-mention-scope-v1",owner,hashToken(bearer(r)),strconv.Itoa(limit))
 cursor:=nativeSearchCursor{Version:1,Scope:scope,Expires:time.Now().UTC().Add(20*time.Minute)}
 if q.Has("cursor"){
  cursor,err=s.readNativeSearchCursor(q.Get("cursor"),scope)
  if err!=nil{return fail(400,"Invalid mention cursor. Start from the newest page.")}
 }
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second)
 defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 ready,err:=nativeMentionsReady(ctx,tx)
 if err!=nil{return err}
 if !ready{return fail(503,"Mentions are not available yet.")}
 rows,err:=tx.QueryContext(ctx,`SELECT m.id,r.id,p.sent_at,least(m.expires_at,parent.expires_at),
  r.group_name IS NOT NULL,coalesce(nullif(r.group_name,''),a.name,'Chat'),a.id,a.name,a.color,m.body
  `+nativeMentionLiveRows+`
  AND ($2::text='' OR (p.sent_at,p.message_id COLLATE "C")<($3::timestamptz,$2::text COLLATE "C"))
  ORDER BY p.sent_at DESC,p.message_id COLLATE "C" DESC LIMIT $4`,owner,cursor.Before.ID,cursor.Before.CreatedAt,limit+1)
 if err!=nil{return err}
 defer rows.Close()
 type result struct{
  id,room,title,authorID,author,color,body string
  at time.Time
  expires *time.Time
  group bool
 }
 results:=make([]result,0,limit+1)
 for rows.Next(){
  var item result
  if err=rows.Scan(&item.id,&item.room,&item.at,&item.expires,&item.group,&item.title,
    &item.authorID,&item.author,&item.color,&item.body);err!=nil{return err}
  results=append(results,item)
 }
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 more:=len(results)>limit
 var next any
 if more{
  results=results[:limit]
  tail:=results[len(results)-1]
  cursor.Before=nativeHistoryPosition{ID:tail.id,CreatedAt:tail.at.UTC()}
  next,err=s.nativeSearchToken(cursor)
  if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 out:=[]map[string]any{}
 now:=time.Now()
 for _,item:=range results{
  if item.expires!=nil&&!item.expires.After(now){continue}
  var expires any
  if item.expires!=nil{expires=nativeStamp(*item.expires)}
  out=append(out,map[string]any{
   "messageId":item.id,"conversationId":item.room,"conversationName":item.title,
   "isGroup":item.group,"createdAt":nativeStamp(item.at),"expiresAt":expires,
   "author":map[string]any{"id":item.authorID,"name":item.author,"color":item.color},
   "snippet":nativeMentionSnippet(item.body),
  })
 }
 respond(w,200,map[string]any{
  "feedPageVersion":1,"nativeMentions":true,"userId":owner,"items":out,"hasMore":more,"nextCursor":next,
 })
 return nil
}


func(s *server) verifyNativeMention(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 room,id:=r.URL.Query().Get("roomId"),r.PathValue("message")
 if r.URL.Query().Get("userId")!=owner{return fail(403,"Mentions belong to the signed-in account.")}
 if !nativeHistoryID(room)||!nativeHistoryID(id){return fail(400,"Invalid mention identity.")}
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second)
 defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 ready,err:=nativeMentionsReady(ctx,tx)
 if err!=nil{return err}
 if !ready{return fail(503,"Mentions are not available yet.")}
 var available bool
 err=tx.QueryRowContext(ctx,`SELECT EXISTS (SELECT 1 `+nativeMentionLiveRows+
  ` AND p.message_id=$2 AND r.id=$3)`,owner,id,room).Scan(&available)
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{
  "feedPageVersion":1,"nativeMentions":true,"userId":owner,
  "conversationId":room,"messageId":id,"available":available,
 })
 return nil
}
