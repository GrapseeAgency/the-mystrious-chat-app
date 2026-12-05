package main

import (
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode/utf16"
)

func(s *server) createNativeTournament(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 var b struct{
  Owner string `json:"userId"`
  Room string `json:"conversationId"`
  Name string `json:"name"`
  Type string `json:"game"`
  ClientID string `json:"clientId"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Tournament owner mismatch.")}
 b.Name=strings.TrimSpace(b.Name)
 if !nativeGroupID(b.Room)||!nativeHistoryID(b.Room)||b.Name==""||strings.ContainsRune(b.Name,0)||
  len(utf16.Encode([]rune(b.Name)))>40||b.Type!="tictactoe"||!clientIDRE.MatchString(b.ClientID){
  return fail(400,"Choose a group, a 1–40 character name, and the original request identity.")
 }
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-tournament-create",owner,12,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=lockNativeGroup(ctx,tx,r,owner,b.Room,false);err!=nil{return err}
 if err=nativeTournamentReady(ctx,tx);err!=nil{return err}
 digest:=s.digest("native-tournament-create-v1",owner,b.Room,b.Name)
 var id,old string
 err=tx.QueryRowContext(ctx,`SELECT tournament_id,digest FROM native_tournament_create_ops WHERE owner_id=$1 AND client_id=$2`,owner,b.ClientID).Scan(&id,&old)
 replay:=err==nil
 if replay{
  if old!=digest{return fail(409,"This request identity already belongs to a different tournament.")}
 }else{
  if !errors.Is(err,sql.ErrNoRows){return err}
  if err=requireNamedDelivery(ctx,tx,b.Room,owner);err!=nil{return err}
  var broadcast bool
  if err=tx.QueryRowContext(ctx,`SELECT group_broadcast FROM rooms WHERE id=$1`,b.Room).Scan(&broadcast);err!=nil{return err}
  if broadcast{return fail(403,"Tournaments are not available in announcement channels.")}
  if _,err=tx.ExecContext(ctx,`UPDATE native_room_tournaments t SET ends_at=clock_timestamp(),revision=revision+1
   WHERE t.room_id=$1 AND t.ends_at IS NULL AND NOT EXISTS(
    SELECT 1 FROM messages m WHERE m.id=t.message_id AND m.room_id=t.room_id AND `+nativeTournamentCarrier+`)`,b.Room);err!=nil{return err}
  var active bool
  if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_room_tournaments WHERE room_id=$1 AND ends_at IS NULL)`,b.Room).Scan(&active);err!=nil{return err}
  if active{return fail(409,"Finish the current season before starting another.")}
  if err=reserveNativeGroupSend(ctx,tx,b.Room,owner);err!=nil{return err}
  joined,err:=nativeGameSeatLease(ctx,tx,b.Room,owner);if err!=nil{return err}
  key,err:=randomHex(16);if err!=nil{return err};id="trn_"+key
  msg,err:=randomHex(16);if err!=nil{return err}
  prefs,err:=readChatPrefs(ctx,tx,owner);if err!=nil{return err}
  client:="room_tournament_"+s.digest("native-tournament-carrier",owner,b.ClientID)
  if _,err=tx.ExecContext(ctx,`INSERT INTO messages(id,room_id,sender_id,client_id,body,effect,native_kind,expiry_seconds,expires_at)
   VALUES($1,$2,$3,$4,'Tic-tac-toe season','none','tournament',$5,
   CASE WHEN $5=0 THEN NULL ELSE now()+make_interval(secs=>$5) END)`,msg,b.Room,owner,client,prefs.ExpirySeconds);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_room_tournaments(id,room_id,message_id,creator_id,name)
   VALUES($1,$2,$3,$4,$5)`,id,b.Room,msg,owner,b.Name);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_tournament_entries(tournament_id,user_id,member_since)
   VALUES($1,$2,$3)`,id,owner,joined);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_tournament_create_ops(owner_id,client_id,tournament_id,digest)
   VALUES($1,$2,$3,$4)`,owner,b.ClientID,id,digest);err!=nil{return err}
  if err=nativeRestoreArchivedRecipients(ctx,tx,b.Room,owner);err!=nil{return err}
  if err=s.queueNativeMessagePush(ctx,tx,msg,b.Room);err!=nil{return err}
 }
 t,err:=loadNativeTournament(ctx,tx,id,owner,false)
 if err!=nil{
  var problem apiError
  if !replay||!errors.As(err,&problem)||problem.Status!=404{return err}
  if err=tx.Commit();err!=nil{return err}
  respond(w,410,map[string]any{"error":"This season is no longer available.","code":"creation_gone","clientId":b.ClientID,"userId":owner})
  return nil
 }
 msg,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE id=$1 AND room_id=$2",t.Message,t.Room))
 if err!=nil{return err}
 carrier,err:=nativeMessage(ctx,tx,t.Room,owner,msg);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 status:=201;if replay{status=200}
 respond(w,status,map[string]any{"gameReadVersion":1,"userId":owner,"conversationId":t.Room,
  "tournament":t.wire(),"message":carrier,"clientId":b.ClientID,"replayed":replay})
 return nil
}

func(s *server) changeNativeTournament(w http.ResponseWriter,r *http.Request,join bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 id:=r.PathValue("tournament")
 if !nativeTournamentID.MatchString(id){return fail(404,"Tournament unavailable.")}
 var b struct{
  Owner string `json:"userId"`
  Status string `json:"status"`
  Expected *int64 `json:"expectedRevision"`
 }
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Tournament account mismatch.")}
 if b.Expected==nil||*b.Expected<1||(!join&&b.Status!="finished")||(join&&b.Status!=""){return fail(400,"Review this tournament before changing it.")}
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-tournament-action",owner,40,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeTournamentReady(ctx,tx);err!=nil{return err}
 picked,err:=loadNativeTournament(ctx,tx,id,owner,false);if err!=nil{return err}
 if err=lockNativeGroup(ctx,tx,r,owner,picked.Room,false);err!=nil{return err}
 if err=requireNamedDelivery(ctx,tx,picked.Room,owner);err!=nil{return err}
 t,err:=loadNativeTournament(ctx,tx,id,owner,true);if err!=nil{return err}
 before:=t.Revision
 if before!=*b.Expected{return fail(409,"The season changed. Refresh and review it.")}
 reply:=map[string]any{"gameReadVersion":1,"userId":owner,"conversationId":t.Room,"tournamentId":id,"previousRevision":before}
 if join{
  var broadcast bool
  if err=tx.QueryRowContext(ctx,`SELECT group_broadcast FROM rooms WHERE id=$1`,t.Room).Scan(&broadcast);err!=nil{return err}
  if broadcast{return fail(403,"Tournaments are not available in announcement channels.")}
  since,err:=nativeGameSeatLease(ctx,tx,t.Room,owner);if err!=nil{return err}
  var was time.Time
  err=tx.QueryRowContext(ctx,`SELECT member_since FROM native_tournament_entries WHERE tournament_id=$1 AND user_id=$2`,id,owner).Scan(&was)
  if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
  if errors.Is(err,sql.ErrNoRows)||!was.Equal(since){
   if t.Ended!=nil{return fail(409,"This season has ended.")}
   var entrants int
   if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM native_tournament_entries WHERE tournament_id=$1`,id).Scan(&entrants);err!=nil{return err}
   if entrants>=250&&was.IsZero(){return fail(409,"This tournament has reached its participant limit.")}
   if _,err=tx.ExecContext(ctx,`INSERT INTO native_tournament_entries(tournament_id,user_id,member_since)
    VALUES($1,$2,$3) ON CONFLICT(tournament_id,user_id) DO UPDATE SET member_since=excluded.member_since`,id,owner,since);err!=nil{return err}
   if err=tx.QueryRowContext(ctx,`UPDATE native_room_tournaments SET revision=revision+1 WHERE id=$1
    RETURNING revision`,id).Scan(&t.Revision);err!=nil{return err}
  }
  var name,color string;var joined time.Time;var wins,losses,draws int
  err=tx.QueryRowContext(ctx,`SELECT a.name,a.color,e.joined_at,e.wins,e.losses,e.draws
   FROM native_tournament_entries e JOIN accounts a ON a.id=e.user_id
   WHERE e.tournament_id=$1 AND e.user_id=$2 AND e.member_since=$3`,id,owner,since).Scan(&name,&color,&joined,&wins,&losses,&draws)
  if err!=nil{return err}
  reply["entry"]=map[string]any{"id":s.digest("native-tournament-entry",id,owner),"tournamentId":id,"userId":owner,
   "name":name,"color":color,"joinedAt":nativeStamp(joined),"points":wins,"wins":wins,"losses":losses,"draws":draws}
 }else{
  if t.Creator!=owner{
   var admin bool
   if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_group_members WHERE room_id=$1 AND account_id=$2
    AND role='admin' AND left_at IS NULL)`,t.Room,owner).Scan(&admin);err!=nil{return err}
   if !admin{return fail(403,"Only the creator or a group admin can finish this season.")}
  }
  if t.Ended==nil{
   err=tx.QueryRowContext(ctx,`UPDATE native_room_tournaments SET ends_at=clock_timestamp(),revision=revision+1
    WHERE id=$1 RETURNING ends_at,revision`,id).Scan(&t.Ended,&t.Revision)
   if err!=nil{return err}
  }
  standing,err:=s.nativeTournamentStanding(ctx,tx,t,owner,0,"");if err!=nil{return err}
  reply["tournament"]=standing
 }
 reply["revision"]=t.Revision
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,reply);return nil
}

func(s *server) nativeTournamentJoin(w http.ResponseWriter,r *http.Request)error{return s.changeNativeTournament(w,r,true)}
func(s *server) nativeTournamentFinish(w http.ResponseWriter,r *http.Request)error{return s.changeNativeTournament(w,r,false)}
