package main

import (
 "context"
 "database/sql"
 "errors"
)

func nativeTournamentTables(ctx context.Context,tx *sql.Tx)(bool,error){
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_room_tournaments') IS NOT NULL
  AND to_regclass('native_tournament_entries') IS NOT NULL
  AND to_regclass('native_tournament_match_admissions') IS NOT NULL
  AND to_regclass('native_tournament_scored_matches') IS NOT NULL
  AND to_regclass('native_tournament_create_ops') IS NOT NULL`).Scan(&ready)
 return ready,err
}

// Admission is fixed at the first accepted move, not backfilled from claims
// made after the last move. Both players explicitly joined the same current
// season while occupying their current room membership tenure.
func admitNativeTournamentMatch(ctx context.Context,tx *sql.Tx,g nativeRoomGame)error{
 if g.O==nil||g.OJoined==nil||g.Position.Moves!=0||!nativeGroupID(g.Room){return nil}
 ready,err:=nativeTournamentTables(ctx,tx)
 if err!=nil||!ready{return err}
 _,err=tx.ExecContext(ctx,`INSERT INTO native_tournament_match_admissions(game_id,tournament_id)
  SELECT $1,t.id FROM native_room_tournaments t JOIN messages m ON m.id=t.message_id AND m.room_id=t.room_id
  JOIN native_tournament_entries x ON x.tournament_id=t.id AND x.user_id=$3 AND x.member_since=$5
  JOIN native_tournament_entries o ON o.tournament_id=t.id AND o.user_id=$4 AND o.member_since=$6
  WHERE t.room_id=$2 AND t.ends_at IS NULL AND t.created_at<=$7
   AND `+liveMessage+`
  ON CONFLICT(game_id) DO NOTHING`,g.ID,g.Room,g.X,*g.O,g.XJoined,*g.OJoined,g.Created)
 return err
}

// The enclosing game transaction holds the canonical room and match locks.
// A game scores at most once, and only while its original season is active.
func scoreNativeTournamentMatch(ctx context.Context,tx *sql.Tx,g nativeRoomGame,next nativeGamePosition)error{
 if g.O==nil||g.OJoined==nil||!oneOf(next.Status,"x_won","o_won","draw")||!nativeGroupID(g.Room){return nil}
 ready,err:=nativeTournamentTables(ctx,tx)
 if err!=nil||!ready{return err}
 var tournament string
 err=tx.QueryRowContext(ctx,`INSERT INTO native_tournament_scored_matches(game_id,tournament_id)
  SELECT a.game_id,t.id FROM native_tournament_match_admissions a
  JOIN native_room_tournaments t ON t.id=a.tournament_id
  JOIN messages m ON m.id=t.message_id AND m.room_id=t.room_id
  JOIN native_tournament_entries x ON x.tournament_id=t.id AND x.user_id=$3 AND x.member_since=$5
  JOIN native_tournament_entries o ON o.tournament_id=t.id AND o.user_id=$4 AND o.member_since=$6
  WHERE a.game_id=$1 AND t.room_id=$2 AND t.ends_at IS NULL AND `+liveMessage+`
  ON CONFLICT(game_id) DO NOTHING RETURNING tournament_id`,g.ID,g.Room,g.X,*g.O,g.XJoined,*g.OJoined).Scan(&tournament)
 if errors.Is(err,sql.ErrNoRows){return nil}
 if err!=nil{return err}
 result,err:=tx.ExecContext(ctx,`UPDATE native_tournament_entries
  SET wins=wins+CASE WHEN ($4='x_won' AND user_id=$2) OR ($4='o_won' AND user_id=$3) THEN 1 ELSE 0 END,
      losses=losses+CASE WHEN ($4='x_won' AND user_id=$3) OR ($4='o_won' AND user_id=$2) THEN 1 ELSE 0 END,
      draws=draws+CASE WHEN $4='draw' THEN 1 ELSE 0 END
  WHERE tournament_id=$1 AND user_id IN($2,$3)`,tournament,g.X,*g.O,next.Status)
 if err!=nil{return err}
 changed,err:=result.RowsAffected()
 if err!=nil{return err}
 if changed!=2{return fail(409,"Tournament standings changed; refresh the board.")}
 _,err=tx.ExecContext(ctx,`UPDATE native_room_tournaments SET revision=revision+1 WHERE id=$1`,tournament)
 return err
}
