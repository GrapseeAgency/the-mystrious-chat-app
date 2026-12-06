package main

import (
 "database/sql"
 "net/http"
)

// A bare not-found is not proof of a Story deletion. After an interrupted
// response, the owner can observe the exact retained row and its completed
// media/receipt retirement without repeating the write.
func(s *server) nativeStoryRetirement(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 if err=nativeIdentity(r,owner,"");err!=nil{return err}
 story:=r.PathValue("story")
 if !nativeCursorID.MatchString(story){return fail(http.StatusBadRequest,"Invalid story identity.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var retired bool
 err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM stories s
  WHERE s.id=$1 AND s.author_id=$2 AND s.expires_at<=now()
   AND NOT EXISTS(SELECT 1 FROM story_media m WHERE m.story_id=s.id)
   AND NOT EXISTS(SELECT 1 FROM story_views v WHERE v.story_id=s.id))`,story,owner).Scan(&retired)
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,http.StatusOK,map[string]any{"retirementVersion":1,"ownerId":owner,"storyId":story,"retired":retired})
 return nil
}
