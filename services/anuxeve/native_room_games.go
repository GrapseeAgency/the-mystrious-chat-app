package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "regexp"
 "strconv"
 "time"
)

var nativeRoomGameID=regexp.MustCompile(`^gm_[0-9a-f]{32}$`)

type nativeRoomGame struct{
 ID,Room,Message,X string
 O *string
 XJoined time.Time
 OJoined *time.Time
 Position nativeGamePosition
 Revision int64
 Created,Updated time.Time
}
const nativeRoomGameColumns=`g.id,g.room_id,g.message_id,g.player_x,g.player_o,g.x_joined_at,g.o_joined_at,
 g.board,g.turn,g.status,g.move_count,g.revision,g.created_at,g.updated_at`
const nativeRoomGameSource=` FROM native_room_games g JOIN messages m ON m.id=g.message_id AND m.room_id=g.room_id
 JOIN rooms r ON r.id=g.room_id`
const nativeRoomGameAlive=`m.native_kind='game' AND `+liveMessage
const nativeRoomGameSeatFresh=`(r.group_name IS NULL OR
 (EXISTS(SELECT 1 FROM native_group_members p WHERE p.room_id=r.id AND p.account_id=g.player_x
   AND p.left_at IS NULL AND p.joined_at=g.x_joined_at)
  AND (g.player_o IS NULL OR EXISTS(SELECT 1 FROM native_group_members p WHERE p.room_id=r.id AND p.account_id=g.player_o
   AND p.left_at IS NULL AND p.joined_at=g.o_joined_at))))`

func readNativeRoomGame(r interface{Scan(...any)error})(nativeRoomGame,error){
 var g nativeRoomGame
 err:=r.Scan(&g.ID,&g.Room,&g.Message,&g.X,&g.O,&g.XJoined,&g.OJoined,
  &g.Position.Board,&g.Position.Turn,&g.Position.Status,&g.Position.Moves,&g.Revision,&g.Created,&g.Updated)
 return g,err
}

func(g nativeRoomGame) wire() map[string]any{
 var winner any
 var line []int
 side:=""
 if g.Position.Status=="active" && g.Created.Before(time.Now().Add(-7*24*time.Hour)){g.Position.Status="abandoned"}
 switch g.Position.Status{case "x_won":side="X";winner=g.X;case "o_won":side="O";winner=g.O}
 if side!=""&&len(g.Position.Board)==9{
  for _,v:=range nativeGameWinLines{
   if g.Position.Board[v[0]]==side[0]&&g.Position.Board[v[1]]==side[0]&&g.Position.Board[v[2]]==side[0]{line=[]int{v[0],v[1],v[2]};break}
  }
 }
 return map[string]any{"id":g.ID,"conversationId":g.Room,"game":"tictactoe","playerXId":g.X,"playerOId":g.O,
  "board":g.Position.Board,"turn":g.Position.Turn,"status":g.Position.Status,"moveCount":g.Position.Moves,
  "winnerId":winner,"winLine":line,"revision":g.Revision,"createdAt":nativeStamp(g.Created),"updatedAt":nativeStamp(g.Updated)}
}

func(s *server) nativeRoomGamesReady(ctx context.Context,tx *sql.Tx)error{
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_room_games') IS NOT NULL AND
  to_regclass('native_room_game_create_ops') IS NOT NULL`).Scan(&ready)
 if err!=nil{return err}
 if !ready{return fail(503,"Private room games are not available yet.")}
 return nil
}
func(s *server) nativeGameWithPeople(ctx context.Context,tx *sql.Tx,g nativeRoomGame,owner string)(map[string]any,error){
 first,err:=nativeSender(ctx,tx,g.X);if err!=nil{return nil,err}
 var second any
 if g.O!=nil{second,err=nativeSender(ctx,tx,*g.O);if err!=nil{return nil,err}}
 return map[string]any{"gameReadVersion":1,"userId":owner,"conversationId":g.Room,
  "match":g.wire(),"playerX":first,"playerO":second},nil
}

func(s *server) nativeRoomGameRead(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 if r.URL.Query().Get("userId")!=owner{return fail(403,"Game owner mismatch.")}
 id:=r.PathValue("game")
 if !nativeRoomGameID.MatchString(id){return fail(404,"Game unavailable.")}
 ctx,cancel:=context.WithTimeout(r.Context(),6*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=s.nativeRoomGamesReady(ctx,tx);err!=nil{return err}
 g,err:=readNativeRoomGame(tx.QueryRowContext(ctx,"SELECT "+nativeRoomGameColumns+nativeRoomGameSource+
  " WHERE g.id=$2 AND "+nativeRoomVisible("$1")+" AND "+nativeRoomGameAlive+" AND "+nativeRoomGameSeatFresh,owner,id))
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Game unavailable.")}
 if err!=nil{return err}
 out,err:=s.nativeGameWithPeople(ctx,tx,g,owner);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,out);return nil
}

func(s *server) nativeRoomGameList(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 q:=r.URL.Query();room:=q.Get("conversationId")
 if q.Get("userId")!=owner{return fail(403,"Game owner mismatch.")}
 if !nativeHistoryID(room)||nativeNotebookID(room){return fail(404,"Room unavailable.")}
 limit:=25
 if q.Has("limit"){
  limit,err=strconv.Atoi(q.Get("limit"))
  if err!=nil||limit<1||limit>100{return fail(400,"Choose a page size from 1 to 100.")}
 }
 scope:=s.digest("native-room-games-v1",owner,hashToken(bearer(r)),room,strconv.Itoa(limit))
 cursor:=nativeSearchCursor{Version:1,Scope:scope,Expires:time.Now().UTC().Add(20*time.Minute)}
 if q.Has("cursor"){
  cursor,err=s.readNativeSearchCursor(q.Get("cursor"),scope)
  if err!=nil{return fail(400,"Invalid game cursor. Start from the newest page.")}
 }
 ctx,cancel:=context.WithTimeout(r.Context(),6*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=s.nativeRoomGamesReady(ctx,tx);err!=nil{return err}
 var visible bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$2 AND "+nativeRoomVisible("$1")+")",owner,room).Scan(&visible);err!=nil{return err}
 if !visible{return fail(404,"Room unavailable.")}
 rows,err:=tx.QueryContext(ctx,"SELECT "+nativeRoomGameColumns+nativeRoomGameSource+
  " WHERE r.id=$1 AND "+nativeRoomGameAlive+" AND "+nativeRoomGameSeatFresh+`
  AND ($2::text='' OR (g.created_at,g.id COLLATE "C")<($3::timestamptz,$2::text COLLATE "C"))
  ORDER BY g.created_at DESC,g.id COLLATE "C" DESC LIMIT $4`,room,cursor.Before.ID,cursor.Before.CreatedAt,limit+1)
 if err!=nil{return err};defer rows.Close()
 matches:=make([]nativeRoomGame,0,limit+1)
 for rows.Next(){g,err:=readNativeRoomGame(rows);if err!=nil{return err};matches=append(matches,g)}
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 more:=len(matches)>limit
 var next any
 if more{
  matches=matches[:limit];last:=matches[len(matches)-1]
  cursor.Before=nativeHistoryPosition{ID:last.ID,CreatedAt:last.Created.UTC()}
  next,err=s.nativeSearchToken(cursor);if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 views:=make([]map[string]any,0,len(matches))
 for _,g:=range matches{views=append(views,g.wire())}
 respond(w,200,map[string]any{"gameReadVersion":1,"userId":owner,"conversationId":room,
  "matches":views,"hasMore":more,"nextCursor":next})
 return nil
}
