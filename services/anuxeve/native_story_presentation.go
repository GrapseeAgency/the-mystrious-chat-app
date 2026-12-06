package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "time"
)

// A viewer's cached feed entry is not a current audience grant. This read
// only returns a short, exact presentation decision, not bytes, author
// details, a view receipt, or a grant to another story.
func(s *server) nativeStoryPresentation(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 viewer,err:=s.actor(r);if err!=nil{return err}
 if err=nativeIdentity(r,viewer,"");err!=nil{return err}
 story,author:=r.PathValue("story"),r.URL.Query().Get("authorId")
 if !nativeCursorID.MatchString(story)||!nativeCursorID.MatchString(author){
  return fail(http.StatusBadRequest,"Invalid story presentation.")
 }
 ctx,cancel:=context.WithTimeout(r.Context(),4*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
 var expires time.Time
 err=tx.QueryRowContext(ctx,`SELECT s.expires_at FROM stories s
  WHERE s.id=$2 AND s.author_id=$3 AND `+storyAllowed+`
  AND (s.media_type IS NULL OR s.media_type LIKE 'image/%' OR s.media_type='video/mp4')`,
  viewer,story,author).Scan(&expires)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
 var proof string
 if err==nil{
  proof,err=s.signNativeStoryReceiptPolicy(ctx,tx,viewer,story,author,expires)
  if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 valid:=time.Until(expires).Milliseconds()
 if valid<0{valid=0}
 if valid>8000{valid=8000}
 response:=map[string]any{
  "presentationVersion":1,"viewerId":viewer,"storyId":story,"authorId":author,
  "allowed":valid>0,"validForMs":valid,
 }
 if valid>0{response["receiptPolicy"]=proof}
 respond(w,http.StatusOK,response)
 return nil
}
