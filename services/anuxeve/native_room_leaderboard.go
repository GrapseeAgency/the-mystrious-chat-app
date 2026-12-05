package main

import (
 "context"
 "database/sql"
 "net/http"
 "time"
)

// A private room is not a source for public popularity rankings. Return
// only current authorized room participants and room-scoped activity.
func(s *server) nativeRoomLeaderboard(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 q:=r.URL.Query()
 room:=q.Get("conversationId")
 if room==""{return fail(403,"Global rankings are unavailable. Private room activity is never published here.")}
 if q.Get("userId")!=owner{return fail(403,"Leaderboard account mismatch.")}
 if !nativeGroupID(room)||!nativeHistoryID(room){return fail(404,"Room unavailable.")}
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second)
 defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeTournamentRoomVisible(ctx,tx,room,owner);err!=nil{return err}
 if err=s.nativeRoomGamesReady(ctx,tx);err!=nil{return err}
 if err=nativeTournamentReady(ctx,tx);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,`WITH current_members AS (
  SELECT account_id,joined_at FROM native_group_members WHERE room_id=$1 AND left_at IS NULL
 ), posted AS (
  SELECT m.sender_id,count(*) total FROM messages m JOIN current_members c ON c.account_id=m.sender_id
  WHERE m.room_id=$1 AND m.created_at>=c.joined_at AND `+liveMessage+`
   AND m.effect='none' AND coalesce(m.native_kind,'text')='text'
   AND NOT m.native_view_once AND m.file_name IS NULL AND m.native_rich_payload IS NULL
   AND NOT EXISTS (SELECT 1 FROM native_mask_messages masked WHERE masked.message_id=m.id)
  GROUP BY m.sender_id
 ), decided_games AS (
  SELECT g.id,CASE WHEN g.status='x_won' THEN g.player_x ELSE g.player_o END winner
  FROM native_room_games g JOIN messages m ON m.id=g.message_id AND m.room_id=g.room_id
   JOIN current_members x ON x.account_id=g.player_x AND x.joined_at=g.x_joined_at
   JOIN current_members o ON o.account_id=g.player_o AND o.joined_at=g.o_joined_at
  WHERE g.room_id=$1 AND g.status IN('x_won','o_won') AND `+nativeRoomGameAlive+`
 ), ranked AS (
  SELECT w.winner,count(*) total FROM decided_games w GROUP BY w.winner
 ), season_wins AS (
  SELECT w.winner,count(*) total FROM decided_games w JOIN native_tournament_scored_matches s ON s.game_id=w.id
  JOIN native_room_tournaments t ON t.id=s.tournament_id AND t.room_id=$1
  JOIN messages m ON m.id=t.message_id AND m.room_id=t.room_id
  WHERE `+nativeTournamentCarrier+` GROUP BY w.winner
 )
 SELECT a.id,a.name,a.color,coalesce(p.total,0),coalesce(g.total,0),coalesce(t.total,0)
 FROM current_members c JOIN accounts a ON a.id=c.account_id
 LEFT JOIN posted p ON p.sender_id=c.account_id
 LEFT JOIN ranked g ON g.winner=c.account_id
 LEFT JOIN season_wins t ON t.winner=c.account_id
 WHERE coalesce(t.total,0)>0 OR coalesce(g.total,0)>0 OR coalesce(p.total,0)>0
 ORDER BY coalesce(t.total,0) DESC,coalesce(g.total,0) DESC,coalesce(p.total,0) DESC,a.id COLLATE "C"
 LIMIT 251`,room)
 if err!=nil{return err}
 defer rows.Close()
 view:=[]map[string]any{}
 for rows.Next(){
  var id,name,color string;var messages,games,points int
  if err=rows.Scan(&id,&name,&color,&messages,&games,&points);err!=nil{return err}
  view=append(view,map[string]any{"userId":id,"name":name,"color":color,"messageCount":messages,
   "gameWins":games,"tournamentPoints":points})
 }
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 if len(view)>250{return fail(409,"The room leaderboard exceeds its current roster limit.")}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"leaderboardVersion":1,"userId":owner,"conversationId":room,
  "scope":"room","rows":view})
 return nil
}
