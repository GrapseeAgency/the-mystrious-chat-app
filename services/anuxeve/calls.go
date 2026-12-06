package main
import(
 "context"
 "crypto/hmac"
 "crypto/sha1"
 "database/sql"
 "encoding/base64"
 "errors"
 "net/http"
 "os"
 "strconv"
 "strings"
 "time"
)

type directCall struct{
 ID string `json:"id"`
 RoomID string `json:"roomId"`
 CallerID string `json:"callerId"`
 CalleeID string `json:"calleeId"`
 Mode string `json:"mode"`
 State string `json:"state"`
 Offer *string `json:"offer,omitempty"`
 Answer *string `json:"answer,omitempty"`
 Revision int64 `json:"revision"`
 ExpiresAt time.Time `json:"expiresAt"`
}
const callProjection="id,room_id,caller_id,callee_id,mode,state,offer,answer,revision,expires_at"
func scanCall(row scanner)(directCall,error){
 var c directCall
 err:=row.Scan(&c.ID,&c.RoomID,&c.CallerID,&c.CalleeID,&c.Mode,&c.State,&c.Offer,&c.Answer,&c.Revision,&c.ExpiresAt)
 return c,err
}
func turnConfig()([]string,string){
 secret:=os.Getenv("ANUXEVE_TURN_SECRET")
 if len(secret)<32{return nil,""}
 urls:=[]string{}
 for _,raw:=range strings.Split(os.Getenv("ANUXEVE_TURN_URLS"),","){
  v:=strings.TrimSpace(raw)
  if len(v)>256||(!strings.HasPrefix(v,"turn:")&&!strings.HasPrefix(v,"turns:"))||strings.ContainsAny(v,"\r\n \t@"){return nil,""}
  urls=append(urls,v)
 }
 if len(urls)==0||len(urls)>4{return nil,""};return urls,secret
}
func (s *server) callConfig(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 urls,secret:=turnConfig()
 if len(urls)==0{respond(w,200,map[string]any{"ownerId":owner,"available":false,"iceServers":[]any{}});return nil}
 // Coturn REST credentials; shared secret stays on trusted servers.
 until:=time.Now().Add(5*time.Hour).Unix()
 username:=strconv.FormatInt(until,10)+":"+owner
 mac:=hmac.New(sha1.New,[]byte(secret));mac.Write([]byte(username))
 password:=base64.StdEncoding.EncodeToString(mac.Sum(nil))
 respond(w,200,map[string]any{"ownerId":owner,"available":true,"iceServers":[]any{map[string]any{"urls":urls,"username":username,"credential":password}},"expiresAt":time.Unix(until,0).UTC()});return nil
}
func validSDP(value string)bool{
 return len(value)>=16&&len(value)<=16000&&strings.HasPrefix(value,"v=0")&&!strings.ContainsRune(value,0)
}
func expireCalls(ctx context.Context,tx *sql.Tx,a,b string)error{
 _,err:=tx.ExecContext(ctx,`UPDATE direct_calls c SET state='expired',offer=NULL,answer=NULL,ended_at=now(),revision=revision+1
 WHERE c.state IN ('ringing','active') AND (c.caller_id IN ($1,$2) OR c.callee_id IN ($1,$2))
 AND (c.expires_at<=now() OR (c.state='active' AND (c.caller_seen_at<now()-interval '90 seconds' OR c.callee_seen_at<now()-interval '90 seconds'))
 OR (c.native_caller_session IS NOT NULL AND NOT (`+nativeDirectCallSessionsLive+`)))`,a,b);return err
}
func callPublic(c directCall,owner string)directCall{
 // The caller never needs a copy of its own offer; the callee receives
 // SDP only through the participant-authenticated call detail.
 if c.CallerID==owner{c.Offer=nil}else{c.Answer=nil}
 return c
}
func (s *server) startCall(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room")
 if nativeNotebookID(room){return fail(400,"Note to Self has no call participants.")}
 if nativeGroupID(room){return fail(409,"Group calls are not available on this transport.")}
 urls,_:=turnConfig();if len(urls)==0{return fail(503,"Call infrastructure not configured.")}
 var b struct{Mode string `json:"mode"`;Offer string `json:"offer"`;ClientID string `json:"clientId"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if !oneOf(b.Mode,"voice","video")||!validSDP(b.Offer)||!clientIDRE.MatchString(b.ClientID){return fail(400,"Invalid call offer.")}
 if err=s.throttle(ctx,"call-start",owner,10,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 var peer,presence string
 if err=tx.QueryRowContext(ctx,"SELECT a.id,a.presence FROM rooms r JOIN accounts a ON a.id=CASE WHEN r.low_id=$1 THEN r.high_id ELSE r.low_id END WHERE r.id=$2",owner,room).Scan(&peer,&presence);err!=nil{return err}
 low,high,e:=pair(owner,peer);if e!=nil{return e}
 connection,e:=getConnection(ctx,tx,low,high);if e!=nil{return e};if connection.State!="accepted"{return fail(403,"An accepted Spark is required.")}
 if err=expireCalls(ctx,tx,owner,peer);err!=nil{return err}
 old,err:=scanCall(tx.QueryRowContext(ctx,"SELECT "+callProjection+" FROM direct_calls WHERE caller_id=$1 AND client_id=$2",owner,b.ClientID))
 if err==nil{
  if old.RoomID!=room||old.Mode!=b.Mode{return fail(409,"Call identity already used.")}
  if old.State!="ringing"&&old.State!="active"{return fail(410,"Call ended.")}
  if old.Offer==nil||*old.Offer!=b.Offer{return fail(409,"Call offer changed.")}
  if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"call":callPublic(old,owner)});return nil
 }
 if !errors.Is(err,sql.ErrNoRows){return err}
 if presence=="dnd"{return fail(409,"This contact is not accepting calls.")}
 var occupied bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM direct_calls WHERE state IN ('ringing','active') AND expires_at>now() AND (caller_id IN ($1,$2) OR callee_id IN ($1,$2)))",owner,peer).Scan(&occupied);err!=nil{return err};if occupied{return fail(409,"A participant is already in a call.")}
 id,err:=randomHex(16);if err!=nil{return err}
 c,err:=scanCall(tx.QueryRowContext(ctx,"INSERT INTO direct_calls(id,room_id,caller_id,callee_id,client_id,mode,state,offer,expires_at) VALUES($1,$2,$3,$4,$5,$6,'ringing',$7,now()+interval '60 seconds') RETURNING "+callProjection,id,room,owner,peer,b.ClientID,b.Mode,b.Offer));if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,201,map[string]any{"ownerId":owner,"call":callPublic(c,owner)});return nil
}
func (s *server) callList(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 rows,err:=s.db.QueryContext(r.Context(),"SELECT c.id,c.room_id,c.caller_id,c.callee_id,c.mode,c.state,c.revision,c.expires_at,a.name FROM direct_calls c JOIN accounts a ON a.id=CASE WHEN c.caller_id=$1 THEN c.callee_id ELSE c.caller_id END JOIN rooms r ON r.id=c.room_id WHERE (c.caller_id=$1 OR c.callee_id=$1) AND c.native_caller_session IS NULL AND c.state IN ('ringing','active') AND c.expires_at>now() AND r.retired_at IS NULL AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=c.caller_id AND b.blocked=c.callee_id) OR (b.blocker=c.callee_id AND b.blocked=c.caller_id)) ORDER BY c.created_at DESC LIMIT 10",owner)
 if err!=nil{return err};defer rows.Close();items:=[]map[string]any{}
 for rows.Next(){var c directCall;var name string;if err=rows.Scan(&c.ID,&c.RoomID,&c.CallerID,&c.CalleeID,&c.Mode,&c.State,&c.Revision,&c.ExpiresAt,&name);err!=nil{return err};items=append(items,map[string]any{"id":c.ID,"roomId":c.RoomID,"callerId":c.CallerID,"calleeId":c.CalleeID,"mode":c.Mode,"state":c.State,"revision":c.Revision,"expiresAt":c.ExpiresAt,"peerName":name})}
 if err=rows.Err();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"calls":items});return nil
}
func (s *server) getCall(w http.ResponseWriter,r *http.Request)error{return s.callAction(w,r,false)}
func (s *server) changeCall(w http.ResponseWriter,r *http.Request)error{return s.callAction(w,r,true)}
func (s *server) callAction(w http.ResponseWriter,r *http.Request,change bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("call")
 var b struct{Action string `json:"action"`;Answer string `json:"answer,omitempty"`;Revision int64 `json:"revision"`}
 if change{if err=decode(w,r,&b);err!=nil{return err};if !oneOf(b.Action,"accept","decline","end")||b.Revision<0{return fail(400,"Invalid call action.")}}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 var room string
 err=tx.QueryRowContext(ctx,"SELECT room_id FROM direct_calls WHERE id=$1 AND native_caller_session IS NULL AND (caller_id=$2 OR callee_id=$2)",id,owner).Scan(&room)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Call unavailable.")};if err!=nil{return err}
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 c,err:=scanCall(tx.QueryRowContext(ctx,"SELECT "+callProjection+" FROM direct_calls WHERE id=$1 FOR UPDATE",id));if err!=nil{return err}
 var stale bool
 if err=tx.QueryRowContext(ctx,"SELECT expires_at<=now() OR (state='active' AND (caller_seen_at<now()-interval '90 seconds' OR callee_seen_at<now()-interval '90 seconds')) FROM direct_calls WHERE id=$1",id).Scan(&stale);err!=nil{return err}
 if (c.State=="ringing"||c.State=="active")&&stale{
  c,err=scanCall(tx.QueryRowContext(ctx,"UPDATE direct_calls SET state='expired',offer=NULL,answer=NULL,ended_at=now(),revision=revision+1 WHERE id=$1 RETURNING "+callProjection,id));if err!=nil{return err}
 }
 if change{
  if c.State=="ended"||c.State=="declined"||c.State=="expired"{if b.Action=="accept"{return fail(410,"Call ended.")}}else{
   if c.Revision!=b.Revision{return fail(409,"Call changed. Refresh and retry.")}
   switch b.Action{
   case "accept":
    if c.CalleeID!=owner||c.State!="ringing"||!validSDP(b.Answer){return fail(403,"Cannot accept this call.")}
    c,err=scanCall(tx.QueryRowContext(ctx,"UPDATE direct_calls SET state='active',answer=$2,answered_at=now(),expires_at=now()+interval '4 hours',caller_seen_at=now(),callee_seen_at=now(),revision=revision+1 WHERE id=$1 RETURNING "+callProjection,id,b.Answer))
   case "decline":
    if c.CalleeID!=owner||c.State!="ringing"{return fail(403,"Cannot decline this call.")}
    c,err=scanCall(tx.QueryRowContext(ctx,"UPDATE direct_calls SET state='declined',offer=NULL,answer=NULL,ended_at=now(),revision=revision+1 WHERE id=$1 RETURNING "+callProjection,id))
   case "end":
    c,err=scanCall(tx.QueryRowContext(ctx,"UPDATE direct_calls SET state='ended',offer=NULL,answer=NULL,ended_at=now(),revision=revision+1 WHERE id=$1 RETURNING "+callProjection,id))
   }
   if err!=nil{return err}
  }
 }
 if c.State=="active"{if _,err=tx.ExecContext(ctx,"UPDATE direct_calls SET caller_seen_at=CASE WHEN caller_id=$2 THEN now() ELSE caller_seen_at END,callee_seen_at=CASE WHEN callee_id=$2 THEN now() ELSE callee_seen_at END WHERE id=$1",id,owner);err!=nil{return err}}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"call":callPublic(c,owner)});return nil
}
