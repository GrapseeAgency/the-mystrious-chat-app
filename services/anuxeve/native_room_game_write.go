package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "time"
)

func nativeGameSeatLease(ctx context.Context,tx *sql.Tx,room,member string)(time.Time,error){
 var since time.Time
 err:=tx.QueryRowContext(ctx,`SELECT CASE WHEN r.group_name IS NULL THEN r.created_at ELSE g.joined_at END
  FROM rooms r LEFT JOIN native_group_members g ON g.room_id=r.id AND g.account_id=$2 AND g.left_at IS NULL
  WHERE r.id=$1 AND r.retired_at IS NULL AND ((r.group_name IS NULL AND $2 IN(r.low_id,r.high_id))
   OR (r.group_name IS NOT NULL AND g.account_id IS NOT NULL))`,room,member).Scan(&since)
 if errors.Is(err,sql.ErrNoRows){return since,fail(404,"Participant unavailable.")}
 return since,err
}

func(s *server) createNativeRoomGame(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 var b struct{
  Owner string `json:"userId"`
  Room string `json:"conversationId"`
  Type string `json:"game"`
  Opponent *string `json:"opponentId"`
  ClientID string `json:"clientId"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Game owner mismatch.")}
 if !nativeHistoryID(b.Room)||nativeNotebookID(b.Room)||b.Type!="tictactoe"||!clientIDRE.MatchString(b.ClientID){
  return fail(400,"Choose a conversation and the original game request identity.")
 }
 opponent:=""
 if b.Opponent!=nil{
  opponent=*b.Opponent
  if !nativeHistoryID(opponent)||opponent==owner{return fail(400,"Choose another participant.")}
 }
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-game-create",owner,12,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,b.Room,false);err!=nil{return err}
 if err=s.nativeRoomGamesReady(ctx,tx);err!=nil{return err}
 digest:=s.digest("native-tictactoe-create-v1",owner,b.Room,opponent)
 var id,old string
 err=tx.QueryRowContext(ctx,`SELECT game_id,digest FROM native_room_game_create_ops WHERE owner_id=$1 AND client_id=$2`,owner,b.ClientID).Scan(&id,&old)
 replay:=err==nil
 if replay{
  if old!=digest{return fail(409,"This request identity already belongs to a different game.")}
 }else{
  if !errors.Is(err,sql.ErrNoRows){return err}
  if err=requireNamedDelivery(ctx,tx,b.Room,owner);err!=nil{return err}
  var isGroup,broadcast bool
  var low,high *string
  if err=tx.QueryRowContext(ctx,`SELECT group_name IS NOT NULL,group_broadcast,low_id,high_id FROM rooms WHERE id=$1`,b.Room).Scan(&isGroup,&broadcast,&low,&high);err!=nil{return err}
  if broadcast{return fail(403,"Games are not available in announcement channels.")}
  if !isGroup{
   if low==nil||high==nil||opponent==""||
    (*low==owner&&*high!=opponent)||(*high==owner&&*low!=opponent){
    return fail(400,"Challenge the other person in this conversation.")
   }
  }
  acceptedAt,err:=nativeGameSeatLease(ctx,tx,b.Room,owner);if err!=nil{return err}
  var opponentAt *time.Time
  if opponent!=""{
   stamp,err:=nativeGameSeatLease(ctx,tx,b.Room,opponent);if err!=nil{return err};opponentAt=&stamp
  }
  if err=reserveNativeGroupSend(ctx,tx,b.Room,owner);err!=nil{return err}
  var active int
  if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM native_room_games g JOIN messages m ON m.id=g.message_id
   WHERE g.room_id=$1 AND g.status='active' AND g.created_at>now()-interval '7 days' AND `+nativeRoomGameAlive,b.Room).Scan(&active);err!=nil{return err}
  if active>=20{return fail(409,"Finish one of this room's open games before creating another.")}
  key,err:=randomHex(16);if err!=nil{return err};id="gm_"+key
  msg,err:=randomHex(16);if err!=nil{return err}
  prefs,err:=readChatPrefs(ctx,tx,owner);if err!=nil{return err}
  wireClient:="room_game_"+s.digest("native-game-invite",owner,b.ClientID)
  if _,err=tx.ExecContext(ctx,`INSERT INTO messages(id,room_id,sender_id,client_id,body,effect,
   native_kind,expiry_seconds,expires_at) VALUES($1,$2,$3,$4,'Tic-tac-toe challenge','none','game',$5,
   CASE WHEN $5=0 THEN NULL ELSE now()+make_interval(secs=>$5) END)`,msg,b.Room,owner,wireClient,prefs.ExpirySeconds);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_room_games(id,room_id,message_id,player_x,player_o,x_joined_at,o_joined_at)
   VALUES($1,$2,$3,$4,NULLIF($5::text,''),$6,$7)`,id,b.Room,msg,owner,opponent,acceptedAt,opponentAt);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_room_game_create_ops(owner_id,client_id,game_id,digest)
   VALUES($1,$2,$3,$4)`,owner,b.ClientID,id,digest);err!=nil{return err}
  if err=nativeRestoreArchivedRecipients(ctx,tx,b.Room,owner);err!=nil{return err}
  if err=s.queueNativeMessagePush(ctx,tx,msg,b.Room);err!=nil{return err}
 }
 g,err:=readNativeRoomGame(tx.QueryRowContext(ctx,"SELECT "+nativeRoomGameColumns+nativeRoomGameSource+
  " WHERE g.id=$1 AND r.id=$2 AND g.player_x=$3 AND "+nativeRoomGameAlive+" AND "+nativeRoomGameSeatFresh,id,b.Room,owner))
 if errors.Is(err,sql.ErrNoRows)&&replay{
  if err=tx.Commit();err!=nil{return err}
  respond(w,410,map[string]any{"error":"This challenge is no longer available.","code":"creation_gone","clientId":b.ClientID,"userId":owner})
  return nil
 }
 if err!=nil{return err}
 msg,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE id=$1 AND room_id=$2",g.Message,g.Room))
 if err!=nil{return err}
 carrier,err:=nativeMessage(ctx,tx,g.Room,owner,msg)
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 status:=201;if replay{status=200}
 respond(w,status,map[string]any{"gameReadVersion":1,"userId":owner,"conversationId":g.Room,
  "match":g.wire(),"message":carrier,"clientId":b.ClientID,"replayed":replay})
 return nil
}

func(s *server) changeNativeRoomGame(w http.ResponseWriter,r *http.Request,join bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 id:=r.PathValue("game")
 if !nativeRoomGameID.MatchString(id){return fail(404,"Game unavailable.")}
 var b struct{
  Owner string `json:"userId"`
  Cell *int `json:"cell"`
  Expected *int64 `json:"expectedRevision"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Game owner mismatch.")}
 if b.Expected==nil||*b.Expected<1{return fail(400,"Review this game before playing.")}
 if (join&&b.Cell!=nil)||(!join&&(b.Cell==nil||*b.Cell<0||*b.Cell>8)){
  return fail(400,"Choose one valid action.")
 }
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-game-move",owner,90,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=s.nativeRoomGamesReady(ctx,tx);err!=nil{return err}
 var room string
 err=tx.QueryRowContext(ctx,"SELECT g.room_id"+nativeRoomGameSource+
  " WHERE g.id=$2 AND "+nativeRoomVisible("$1")+" AND "+nativeRoomGameAlive,owner,id).Scan(&room)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Game unavailable.")}
 if err!=nil{return err}
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 if err=requireNamedDelivery(ctx,tx,room,owner);err!=nil{return err}
 g,err:=readNativeRoomGame(tx.QueryRowContext(ctx,"SELECT "+nativeRoomGameColumns+nativeRoomGameSource+
  " WHERE g.id=$1 AND r.id=$2 AND NOT r.group_broadcast AND "+nativeRoomGameAlive+" AND "+nativeRoomGameSeatFresh+" FOR UPDATE OF g",id,room))
 if errors.Is(err,sql.ErrNoRows){return fail(404,"The game is unavailable or its participants have changed.")}
 if err!=nil{return err}
 before:=g.Revision
 if before!=*b.Expected{return fail(409,"The game changed. Refresh and review the board.")}
 if g.Position.Status!="active"||g.Created.Before(time.Now().Add(-7*24*time.Hour)){return fail(409,"This game has ended.")}
 if join{
  if owner==g.X{return fail(403,"You already have the X seat.")}
  if g.O!=nil&&*g.O!=owner{return fail(409,"Another participant already has the O seat.")}
  if g.O==nil{
   since,err:=nativeGameSeatLease(ctx,tx,room,owner);if err!=nil{return err}
   if _,err=tx.ExecContext(ctx,`UPDATE native_room_games SET player_o=$2,o_joined_at=$3,
    revision=revision+1,updated_at=clock_timestamp() WHERE id=$1`,id,owner,since);err!=nil{return err}
  }
 }else{
  if g.O==nil{return fail(409,"Wait for the other seat to join.")}
  side:=""
  if owner==g.X{side="X"}else if owner==*g.O{side="O"}else{return fail(403,"Only the players can move.")}
  position,err:=nativePlaceGamePiece(g.Position,side,*b.Cell)
  if err!=nil{return fail(409,err.Error())}
  if err=admitNativeTournamentMatch(ctx,tx,g);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`UPDATE native_room_games SET board=$2,turn=$3,status=$4,
   move_count=$5,revision=revision+1,updated_at=clock_timestamp() WHERE id=$1`,
   id,position.Board,position.Turn,position.Status,position.Moves);err!=nil{return err}
  if err=scoreNativeTournamentMatch(ctx,tx,g,position);err!=nil{return err}
 }
 next,err:=readNativeRoomGame(tx.QueryRowContext(ctx,"SELECT "+nativeRoomGameColumns+nativeRoomGameSource+" WHERE g.id=$1",id))
 if err!=nil{return err}
 out,err:=s.nativeGameWithPeople(ctx,tx,next,owner);if err!=nil{return err}
 out["previousRevision"]=before
 if err=tx.Commit();err!=nil{return err};respond(w,200,out);return nil
}
func(s *server) nativeRoomGameJoin(w http.ResponseWriter,r *http.Request)error{return s.changeNativeRoomGame(w,r,true)}
func(s *server) nativeRoomGameMove(w http.ResponseWriter,r *http.Request)error{return s.changeNativeRoomGame(w,r,false)}
