package main
import (
 "context"
 "database/sql"
 "net/http"
 "time"
)

// Archiving changes only the viewer's inbox, never their mute or access.
func(s *server) nativeRoomArchive(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b struct{UserID string `json:"userId"`;Archived *bool `json:"archived"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if b.UserID!=owner{return fail(403,"Account mismatch.")}
 if b.Archived==nil{return fail(400,"Choose an archive state.")}
 room,ctx:=r.PathValue("room"),r.Context()
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err}
 defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 var archivedAt *time.Time
 if err=tx.QueryRowContext(ctx,"SELECT (SELECT archived_at FROM native_room_archives WHERE room_id=$1 AND account_id=$2)",room,owner).Scan(&archivedAt);err!=nil{return err}
 if (archivedAt!=nil)!=*b.Archived{
  if *b.Archived{
   var at time.Time
   err=tx.QueryRowContext(ctx,"INSERT INTO native_room_archives(room_id,account_id) VALUES($1,$2) RETURNING archived_at",room,owner).Scan(&at)
   if err==nil{archivedAt=&at}
  }else{
   _,err=tx.ExecContext(ctx,"DELETE FROM native_room_archives WHERE room_id=$1 AND account_id=$2",room,owner)
   archivedAt=nil
  }
  if err!=nil{return err}
  if err=s.emitNativePersonalRoomUpdate(ctx,tx,room,owner);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 var stamp any
 if archivedAt!=nil{stamp=nativeStamp(*archivedAt)}
 respond(w,200,map[string]any{"ok":true,"conversationPreferenceVersion":1,"conversationId":room,"userId":owner,
  "archived":archivedAt!=nil,"archivedAt":stamp})
 return nil
}

func(s *server) emitNativePersonalRoomUpdate(ctx context.Context,tx *sql.Tx,room,owner string)error{
 if _,err:=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
 return s.queueNativeReadPush(ctx,tx,room,owner)
}

// New incoming messages restore visible rooms. Replays and own sends do not.
func nativeRestoreArchivedRecipients(ctx context.Context,tx *sql.Tx,room,sender string)error{
 _,err:=tx.ExecContext(ctx,"DELETE FROM native_room_archives a USING rooms r WHERE r.id=$1 AND a.room_id=r.id AND a.account_id<>$2 AND "+nativeRoomVisible("a.account_id"),room,sender)
 return err
}
