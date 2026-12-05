package main

import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "regexp"
 "strconv"
 "strings"
 "time"
)

var nativeTournamentID=regexp.MustCompile(`^trn_[0-9a-f]{32}$`)
type nativeTournamentRow struct{
 ID,Room,Message,Creator,Name string
 Revision int64
 Created time.Time
 Ended *time.Time
}
const nativeTournamentColumns=`t.id,t.room_id,t.message_id,t.creator_id,t.name,t.revision,t.created_at,t.ends_at`
const nativeTournamentFrom=` FROM native_room_tournaments t JOIN rooms r ON r.id=t.room_id
 JOIN messages m ON m.id=t.message_id AND r.id=m.room_id`
const nativeTournamentCarrier=`m.native_kind='tournament' AND `+liveMessage

func readNativeTournament(r interface{Scan(...any)error})(nativeTournamentRow,error){
 var t nativeTournamentRow
 err:=r.Scan(&t.ID,&t.Room,&t.Message,&t.Creator,&t.Name,&t.Revision,&t.Created,&t.Ended)
 return t,err
}
func(t nativeTournamentRow) wire()map[string]any{
 status:="running"
 var end any
 if t.Ended!=nil{status="finished";end=nativeStamp(*t.Ended)}
 return map[string]any{"id":t.ID,"conversationId":t.Room,"name":t.Name,"game":"tictactoe",
  "status":status,"createdAt":nativeStamp(t.Created),"endsAt":end,"revision":t.Revision}
}
func nativeTournamentReady(ctx context.Context,tx *sql.Tx)error{
 ready,err:=nativeTournamentTables(ctx,tx)
 if err!=nil{return err}
 if !ready{return fail(503,"Room tournaments are not available yet.")}
 return nil
}
func nativeTournamentRoomVisible(ctx context.Context,tx *sql.Tx,room,owner string)error{
 if !nativeGroupID(room)||!nativeHistoryID(room){return fail(404,"Room unavailable.")}
 var allowed bool
 err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND r.group_name IS NOT NULL AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&allowed)
 if err!=nil{return err}
 if !allowed{return fail(404,"Room unavailable.")}
 return nil
}
func loadNativeTournament(ctx context.Context,tx *sql.Tx,id,owner string,lock bool)(nativeTournamentRow,error){
 query:="SELECT "+nativeTournamentColumns+nativeTournamentFrom+
  " WHERE t.id=$2 AND "+nativeRoomVisible("$1")+" AND "+nativeTournamentCarrier
 if lock{query+=" FOR UPDATE OF t"}
 t,err:=readNativeTournament(tx.QueryRowContext(ctx,query,owner,id))
 if errors.Is(err,sql.ErrNoRows){return t,fail(404,"Tournament unavailable.")}
 return t,err
}
func nativeTournamentCanFinish(ctx context.Context,tx *sql.Tx,t nativeTournamentRow,owner string)(bool,error){
 if t.Ended!=nil{return false,nil}
 if t.Creator==owner{return true,nil}
 var admin bool
 err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_group_members WHERE room_id=$1 AND account_id=$2
  AND role='admin' AND left_at IS NULL)`,t.Room,owner).Scan(&admin)
 return admin,err
}
func(s *server) nativeTournamentStanding(ctx context.Context,tx *sql.Tx,t nativeTournamentRow,owner string,qLimit int,raw string)(map[string]any,error){
 limit:=qLimit
 if limit==0{limit=250}
 scope:=s.digest("native-tournament-standings-v1",owner,t.Room,t.ID,strconv.FormatInt(t.Revision,10),strconv.Itoa(limit))
 cursor:=nativeSearchCursor{Version:1,Scope:scope,Expires:time.Now().UTC().Add(15*time.Minute)}
 beforeID:=""
 beforeWins:=0
 var err error
 if raw!=""{
  cursor,err=s.readNativeSearchCursor(raw,scope)
  if err!=nil{return nil,fail(409,"The standings changed. Reload the first page.")}
  left,right,ok:=strings.Cut(cursor.Before.ID,":")
  beforeWins,err=strconv.Atoi(left)
  beforeID=right
  if err!=nil||!ok||beforeWins<0||!nativeHistoryID(beforeID){return nil,fail(400,"Invalid standings continuation.")}
 }
 rows,err:=tx.QueryContext(ctx,`SELECT e.user_id,a.name,a.color,e.wins,e.losses,e.draws,e.joined_at
  FROM native_tournament_entries e JOIN accounts a ON a.id=e.user_id
  WHERE e.tournament_id=$1 AND ($2='' OR e.wins<$3 OR
   (e.wins=$3 AND (e.joined_at,e.user_id COLLATE "C")>($4::timestamptz,$2::text COLLATE "C")))
  ORDER BY e.wins DESC,e.joined_at,e.user_id COLLATE "C" LIMIT $5`,t.ID,beforeID,beforeWins,cursor.Before.CreatedAt,limit+1)
 if err!=nil{return nil,err};defer rows.Close()
 type entry struct{id,name,color string;wins,losses,draws int;joined time.Time}
 ranked:=make([]entry,0,limit+1)
 for rows.Next(){var e entry;if err=rows.Scan(&e.id,&e.name,&e.color,&e.wins,&e.losses,&e.draws,&e.joined);err!=nil{return nil,err};ranked=append(ranked,e)}
 if err=rows.Err();err!=nil{return nil,err}
 if err=rows.Close();err!=nil{return nil,err}
 more:=len(ranked)>limit
 var next any
 if more{
  ranked=ranked[:limit];tail:=ranked[len(ranked)-1]
  cursor.Before=nativeHistoryPosition{ID:strconv.Itoa(tail.wins)+":"+tail.id,CreatedAt:tail.joined.UTC()}
  next,err=s.nativeSearchToken(cursor);if err!=nil{return nil,err}
 }
 public:=make([]map[string]any,0,len(ranked))
 for _,e:=range ranked{public=append(public,map[string]any{"userId":e.id,"name":e.name,"color":e.color,
  "points":e.wins,"wins":e.wins,"losses":e.losses,"draws":e.draws,"joinedAt":nativeStamp(e.joined)})}
 out:=t.wire();out["entries"],out["standingsHasMore"],out["standingsNextCursor"]=public,more,next
 var joined bool
 var total int
 err=tx.QueryRowContext(ctx,`SELECT count(*),coalesce(bool_or(user_id=$2),false) FROM native_tournament_entries e WHERE tournament_id=$1 AND EXISTS(SELECT 1 FROM native_group_members gm
  WHERE gm.room_id=$3 AND gm.account_id=e.user_id AND gm.left_at IS NULL AND gm.joined_at=e.member_since)`,t.ID,owner,t.Room).Scan(&total,&joined)
 if err!=nil{return nil,err}
 out["playerCount"],out["joined"]=total,joined
 allowed,err:=nativeTournamentCanFinish(ctx,tx,t,owner)
 if err!=nil{return nil,err}
 out["canFinish"]=allowed
 return out,nil
}

func(s *server) nativeTournamentDetail(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 q:=r.URL.Query()
 if q.Get("userId")!=owner{return fail(403,"Tournament account mismatch.")}
 id:=r.PathValue("tournament")
 if !nativeTournamentID.MatchString(id){return fail(404,"Tournament unavailable.")}
 limit:=0
 if q.Has("limit"){
  limit,err=strconv.Atoi(q.Get("limit"))
  if err!=nil||limit<1||limit>100{return fail(400,"Choose a standings page size from 1 to 100.")}
 }else if q.Has("cursor"){return fail(400,"Choose a standings page size to continue.")}
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeTournamentReady(ctx,tx);err!=nil{return err}
 t,err:=loadNativeTournament(ctx,tx,id,owner,false);if err!=nil{return err}
 standings,err:=s.nativeTournamentStanding(ctx,tx,t,owner,limit,q.Get("cursor"));if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"gameReadVersion":1,"userId":owner,"conversationId":t.Room,"tournament":standings})
 return nil
}

func(s *server) nativeTournaments(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 q:=r.URL.Query();room:=q.Get("conversationId")
 if q.Get("userId")!=owner{return fail(403,"Tournament account mismatch.")}
 if !nativeGroupID(room)||!nativeHistoryID(room){return fail(404,"Room unavailable.")}
 limit:=5
 if q.Has("limit"){
  limit,err=strconv.Atoi(q.Get("limit"))
  if err!=nil||limit<1||limit>100{return fail(400,"Choose a tournament page size from 1 to 100.")}
 }
 scope:=s.digest("native-room-tournaments-v1",owner,hashToken(bearer(r)),room,strconv.Itoa(limit))
 cursor:=nativeSearchCursor{Version:1,Scope:scope,Expires:time.Now().UTC().Add(20*time.Minute)}
 if q.Has("cursor"){
  cursor,err=s.readNativeSearchCursor(q.Get("cursor"),scope)
  if err!=nil{return fail(400,"Invalid tournament cursor. Start from the newest page.")}
 }
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeTournamentReady(ctx,tx);err!=nil{return err}
 if err=nativeTournamentRoomVisible(ctx,tx,room,owner);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT "+nativeTournamentColumns+nativeTournamentFrom+
  " WHERE r.id=$1 AND "+nativeTournamentCarrier+`
  AND ($2='' OR (t.created_at,t.id COLLATE "C")<($3::timestamptz,$2::text COLLATE "C"))
  ORDER BY t.created_at DESC,t.id COLLATE "C" DESC LIMIT $4`,room,cursor.Before.ID,cursor.Before.CreatedAt,limit+1)
 if err!=nil{return err};defer rows.Close()
 out:=make([]nativeTournamentRow,0,limit+1)
 for rows.Next(){t,err:=readNativeTournament(rows);if err!=nil{return err};out=append(out,t)}
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 more:=len(out)>limit
 var next any
 if more{
  out=out[:limit];tail:=out[len(out)-1]
  cursor.Before=nativeHistoryPosition{ID:tail.ID,CreatedAt:tail.Created.UTC()}
  next,err=s.nativeSearchToken(cursor);if err!=nil{return err}
 }
 views:=make([]map[string]any,0,len(out))
 for _,t:=range out{
  view:=t.wire();var count int;var joined bool
  err=tx.QueryRowContext(ctx,`SELECT count(*),coalesce(bool_or(user_id=$2),false) FROM native_tournament_entries e WHERE tournament_id=$1 AND EXISTS(SELECT 1 FROM native_group_members gm
  WHERE gm.room_id=$3 AND gm.account_id=e.user_id AND gm.left_at IS NULL AND gm.joined_at=e.member_since)`,t.ID,owner,t.Room).Scan(&count,&joined)
  if err!=nil{return err}
  canFinish,err:=nativeTournamentCanFinish(ctx,tx,t,owner)
  if err!=nil{return err}
  view["playerCount"],view["joined"],view["canFinish"]=count,joined,canFinish;views=append(views,view)
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"gameReadVersion":1,"userId":owner,"conversationId":room,
  "tournaments":views,"hasMore":more,"nextCursor":next})
 return nil
}
