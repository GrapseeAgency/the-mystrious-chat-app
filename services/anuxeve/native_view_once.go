package main

import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
)

const nativeViewOnceTTL = 60.0

func(s *server) nativeViewOnce(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b struct{
  UserID string `json:"userId"`
  GrantVersion int `json:"grantVersion"`
  Review *struct{
   RoomID string `json:"roomId"`
   MessageID string `json:"messageId"`
   ParentID *string `json:"parentId"`
  } `json:"review,omitempty"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if b.UserID!=owner{return fail(403,"Account mismatch.")}
 if b.GrantVersion!=1&&b.GrantVersion!=2{return fail(409,"Update the app before opening this one-time photo.")}
 id,ctx:=r.PathValue("message"),r.Context()
 if !nativeHistoryID(id)||(b.GrantVersion==2&&(b.Review==nil||b.Review.MessageID!=id||
  !nativeHistoryID(b.Review.RoomID)||(b.Review.ParentID!=nil&&!nativeHistoryID(*b.Review.ParentID)))){
  return fail(400,"Review the one-time photo in its original conversation.")
 }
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
 if b.GrantVersion==2&&(b.Review.RoomID!=room||!sameViewOnceParent(root,b.Review.ParentID)){
  return fail(404,"Photo unavailable in this conversation or thread.")
 }
 if root!=nil{if _,err=availableThreadRoot(ctx,tx,room,*root);err!=nil{return err}}
 if sender{return fail(403,"Only a recipient can open this photo.")}
 if unopened&&media{
  token,err:=randomHex(24)
  if err!=nil{return err}
  sessionHash:=viewOnceSessionHash(bearer(r),b.GrantVersion==2)
  updated,err:=tx.ExecContext(ctx,`UPDATE messages SET native_viewed_at=clock_timestamp(),native_viewed_by=$2,
    native_view_grant_hash=$3,native_view_session_hash=$4,native_view_grant_until=clock_timestamp()+make_interval(secs=>$5),revision=revision+1
    WHERE id=$1 AND native_viewed_at IS NULL AND deleted_at IS NULL
      AND (expires_at IS NULL OR expires_at>clock_timestamp())`,id,owner,hashToken(token),sessionHash,nativeViewOnceTTL)
  if err!=nil{return err}
  if n,e:=updated.RowsAffected();e!=nil{return e}else if n!=1{return fail(410,"This one-time photo is no longer available.")}
  grant=token
  if b.GrantVersion==1{grant="/api/uploads/once/"+id+"/"+token}
  consumed=true
 }
 m,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE id=$1",id))
 if err!=nil{return err}
 wire,err:=nativeMessage(ctx,tx,room,owner,m)
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 result:=map[string]any{"message":wire,"consumed":consumed}
 if b.GrantVersion==2{
  result["grantToken"]=grant
  result["openScope"]=map[string]any{
   "version":2,"viewerId":owner,"roomId":room,"messageId":id,"parentId":root,
  }
 }else{result["openURL"]=grant}
 respond(w,200,result)
 return nil
}

func viewOnceSessionHash(token string,reviewed bool)string {
 if reviewed{return hashToken("view-once-v2\x00"+token)}
 return hashToken(token)
}

func sameViewOnceParent(a,b *string)bool{
 if a==nil||b==nil{return a==b}
 return *a==*b
}

func(s *server) lockViewOnce(ctx context.Context,tx *sql.Tx,r *http.Request,id,owner string)(string,error){
 var room string
 err:=tx.QueryRowContext(ctx,"SELECT room_id FROM messages WHERE id=$1 AND native_view_once",id).Scan(&room)
 if errors.Is(err,sql.ErrNoRows){return "",fail(404,"Photo unavailable.")}
 if err!=nil{return "",err}
 return room,lockRoom(ctx,tx,r,owner,room,false)
}

// V2 keeps the single-use credential out of the requested URL and logs.
func(s *server) nativeReviewedViewOnceRead(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 if r.URL.Query().Get("reviewed")!="2"||!nativeHistoryID(r.URL.Query().Get("roomId")){
  return fail(400,"Review the one-time photo in its original conversation.")
 }
 return s.readViewOnceGrant(w,r,r.Header.Get("X-Anuxeve-Once-Grant"),true)
}

func(s *server) nativeViewOnceRead(w http.ResponseWriter,r *http.Request)error{
 return s.readViewOnceGrant(w,r,r.PathValue("grant"),false)
}

func(s *server) readViewOnceGrant(w http.ResponseWriter,r *http.Request,token string,reviewed bool)error{
 privateNativeMessageResponse(w)
 // ServeMux also routes HEAD through GET. It must not spend the grant.
 if r.Method!=http.MethodGet{return fail(http.StatusMethodNotAllowed,"Use GET for this photo.")}
 id:=r.PathValue("message")
 if !nativeHistoryID(id)||!challengeRE.MatchString(token){return fail(404,"Photo unavailable.")}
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
 var expires *time.Time
 var grantUntil time.Time
 err=tx.QueryRowContext(ctx,`SELECT a.payload,m.media_type,m.native_parent_id,m.expires_at,m.native_view_grant_until
  FROM messages m JOIN message_media a ON a.message_id=m.id
  WHERE m.id=$1 AND m.native_view_once AND m.native_viewed_by=$2
   AND m.native_view_grant_hash=$3 AND m.native_view_session_hash=$4 AND m.native_view_grant_until>clock_timestamp()
   AND m.deleted_at IS NULL AND (m.expires_at IS NULL OR m.expires_at>clock_timestamp())`,
   id,owner,hashToken(token),viewOnceSessionHash(bearer(r),reviewed)).Scan(&data,&media,&root,&expires,&grantUntil)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Photo unavailable.")}
 if err!=nil{return err}
 if !strings.HasPrefix(media,"image/"){return fail(404,"Photo unavailable.")}
 if reviewed{
  if !oneOf(media,"image/jpeg","image/png","image/webp")||len(data)==0||len(data)>10*1024*1024{return fail(404,"Photo unavailable.")}
  var expectedRoot *string
  if p:=r.URL.Query().Get("parentId");p!=""{expectedRoot=&p}
  if r.URL.Query().Get("roomId")!=room||!sameViewOnceParent(root,expectedRoot){
   return fail(404,"Photo unavailable in this conversation or thread.")
  }
 }
 if root!=nil{if _,err=availableThreadRoot(ctx,tx,room,*root);err!=nil{return err}}
 now:=time.Now()
 if !grantUntil.After(now)||(expires!=nil&&!expires.After(now)){return fail(404,"Photo unavailable.")}
 if _,err=tx.ExecContext(ctx,"DELETE FROM message_media WHERE message_id=$1",id);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"UPDATE messages SET native_view_grant_hash=NULL,native_view_session_hash=NULL,native_view_grant_until=NULL WHERE id=$1",id);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Content-Type",media)
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Set("Vary","Authorization")
 if reviewed{
  w.Header().Set("X-Anuxeve-Once-Version","2")
  w.Header().Set("X-Anuxeve-Once-Room",room)
  w.Header().Set("X-Anuxeve-Once-Message",id)
  if root!=nil{w.Header().Set("X-Anuxeve-Once-Parent",*root)}
 }
 w.Header().Set("X-Content-Type-Options","nosniff")
 w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox")
 w.WriteHeader(200)
 _,_=w.Write(data)
 return nil
}
