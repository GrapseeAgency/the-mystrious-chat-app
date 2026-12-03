package main

import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
)

const nativeViewOnceTTL = 60.0

func(s *server) nativeViewOnce(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b struct{UserID string `json:"userId"`;GrantVersion int `json:"grantVersion"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if b.UserID!=owner{return fail(403,"Account mismatch.")}
 if b.GrantVersion!=1{return fail(409,"Update the app before opening this one-time photo.")}
 id,ctx:=r.PathValue("message"),r.Context()
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()
 room,err:=s.lockViewOnce(ctx,tx,r,id,owner)
 if err!=nil{return err}
 var grant any
 consumed:=false
 var unopened,sender,media bool
 var root *string
 err=tx.QueryRowContext(ctx,`SELECT native_viewed_at IS NULL,sender_id=$2,
  EXISTS(SELECT 1 FROM message_media WHERE message_id=m.id),native_parent_id
  FROM messages m WHERE id=$1 AND native_view_once AND `+liveMessage,id,owner).Scan(&unopened,&sender,&media,&root)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Photo unavailable.")}
 if err!=nil{return err}
 if root!=nil{if _,err=availableThreadRoot(ctx,tx,room,*root);err!=nil{return err}}
 if sender{return fail(403,"Only a recipient can open this photo.")}
 if unopened&&media{
  token,err:=randomHex(24)
  if err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`UPDATE messages SET native_viewed_at=clock_timestamp(),native_viewed_by=$2,
    native_view_grant_hash=$3,native_view_session_hash=$4,native_view_grant_until=clock_timestamp()+make_interval(secs=>$5),revision=revision+1
    WHERE id=$1`,id,owner,hashToken(token),hashToken(bearer(r)),nativeViewOnceTTL);err!=nil{return err}
  grant="/api/uploads/once/"+id+"/"+token
  consumed=true
 }
 m,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE id=$1",id))
 if err!=nil{return err}
 wire,err:=nativeMessage(ctx,tx,room,owner,m)
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"message":wire,"consumed":consumed,"openURL":grant})
 return nil
}

func(s *server) lockViewOnce(ctx context.Context,tx *sql.Tx,r *http.Request,id,owner string)(string,error){
 var room string
 err:=tx.QueryRowContext(ctx,"SELECT room_id FROM messages WHERE id=$1 AND native_view_once",id).Scan(&room)
 if errors.Is(err,sql.ErrNoRows){return "",fail(404,"Photo unavailable.")}
 if err!=nil{return "",err}
 return room,lockRoom(ctx,tx,r,owner,room,false)
}

func(s *server) nativeViewOnceRead(w http.ResponseWriter,r *http.Request)error{
 // ServeMux also routes HEAD through GET. It must not spend the grant.
 if r.Method!=http.MethodGet{return fail(http.StatusMethodNotAllowed,"Use GET for this photo.")}
 token,id:=r.PathValue("grant"),r.PathValue("message")
 if !challengeRE.MatchString(token){return fail(404,"Photo unavailable.")}
 owner,err:=s.actor(r)
 if err!=nil{return err}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()
 room,err:=s.lockViewOnce(ctx,tx,r,id,owner)
 if err!=nil{return err}
 var data []byte
 var media string
 var root *string
 err=tx.QueryRowContext(ctx,`SELECT a.payload,m.media_type,m.native_parent_id
  FROM messages m JOIN message_media a ON a.message_id=m.id
  WHERE m.id=$1 AND m.native_view_once AND m.native_viewed_by=$2
   AND m.native_view_grant_hash=$3 AND m.native_view_session_hash=$4 AND m.native_view_grant_until>clock_timestamp()
   AND m.deleted_at IS NULL AND (m.expires_at IS NULL OR m.expires_at>clock_timestamp())`,
   id,owner,hashToken(token),hashToken(bearer(r))).Scan(&data,&media,&root)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Photo unavailable.")}
 if err!=nil{return err}
 if !strings.HasPrefix(media,"image/"){return fail(404,"Photo unavailable.")}
 if root!=nil{if _,err=availableThreadRoot(ctx,tx,room,*root);err!=nil{return err}}
 if _,err=tx.ExecContext(ctx,"DELETE FROM message_media WHERE message_id=$1",id);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"UPDATE messages SET native_view_grant_hash=NULL,native_view_session_hash=NULL,native_view_grant_until=NULL WHERE id=$1",id);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Content-Type",media)
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Set("Vary","Authorization")
 w.Header().Set("X-Content-Type-Options","nosniff")
 w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox")
 w.WriteHeader(200)
 _,_=w.Write(data)
 return nil
}
