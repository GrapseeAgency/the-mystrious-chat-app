package main

import(
 "database/sql"
 "encoding/json"
 "errors"
 "net/http"
 "strconv"
 "strings"
 "time"
)

// Applies only to live native direct calls; terminal receipts remain available.
const nativeDirectCallSessionsLive = `EXISTS(SELECT 1 FROM sessions caller_session
 WHERE caller_session.token_hash=c.native_caller_session AND caller_session.account_id=c.caller_id
 AND caller_session.revoked_at IS NULL AND caller_session.expires_at>now())
 AND ((c.state='ringing' AND c.native_callee_session IS NULL AND c.offer IS NOT NULL)
 OR (c.state='active' AND EXISTS(SELECT 1 FROM sessions callee_session
 WHERE callee_session.token_hash=c.native_callee_session AND callee_session.account_id=c.callee_id
 AND callee_session.revoked_at IS NULL AND callee_session.expires_at>now())))`

type nativeCallPayload struct{
 CallID string `json:"callId"`
 RoomID string `json:"conversationId"`
 From string `json:"from"`
 To string `json:"to"`
 Kind string `json:"kind"`
 SDP string `json:"sdp,omitempty"`
 Candidate string `json:"candidate,omitempty"`
 Mid *string `json:"sdpMid,omitempty"`
 Line *int `json:"sdpMLineIndex,omitempty"`
 Reason string `json:"reason,omitempty"`
 Duration *int64 `json:"durationSec,omitempty"`
 CallerName string `json:"callerName,omitempty"`
 CallerColor string `json:"callerColor,omitempty"`
 CallerAvatar *string `json:"callerAvatar,omitempty"`
}
type nativeCallEnvelope struct{
 Event string `json:"event"`
 Payload nativeCallPayload `json:"payload"`
}
type nativeCallEvent struct{
 Seq int64 `json:"seq"`
 Event string `json:"event"`
 Payload json.RawMessage `json:"payload"`
}

func(s *server) nativeCallSend(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 urls,_:=turnConfig();if len(urls)==0{return fail(503,"Call infrastructure not configured.")}
 nonceValues:=r.URL.Query()["receiptNonce"]
 nonce:=r.URL.Query().Get("receiptNonce")
 if len(nonceValues)>1||(len(nonceValues)==1&&(!clientIDRE.MatchString(nonce)||len(nonce)>64)){return fail(400,"Invalid call receipt nonce.")}
 var b nativeCallEnvelope;if err=decode(w,r,&b);err!=nil{return err};p:=b.Payload
 if p.From!=owner||p.To==owner||p.To==""||!clientIDRE.MatchString(p.CallID)||len(p.CallID)>64||nativeGroupID(p.RoomID)||nativeNotebookID(p.RoomID)||!oneOf(p.Kind,"voice","video"){return fail(400,"Invalid direct-call scope.")}
 if !oneOf(b.Event,"call:offer","call:answer","call:ice","call:reject","call:cancel","call:hangup"){return fail(400,"Unsupported signal.")}
 switch b.Event{
 case "call:offer","call:answer":
  if !validSDP(p.SDP){return fail(400,"Invalid session description.")}
 case "call:ice":
  if len(p.Candidate)<1||len(p.Candidate)>4096||!strings.HasPrefix(p.Candidate,"candidate:")||strings.ContainsAny(p.Candidate,"\x00\r\n")||p.Mid!=nil&&len(*p.Mid)>128||p.Line!=nil&&(*p.Line<0||*p.Line>65535){return fail(400,"Invalid ICE candidate.")}
 }
 if p.Duration!=nil&&(*p.Duration<0||*p.Duration>14400){return fail(400,"Invalid call duration.")}
 if p.Reason!=""&&!oneOf(p.Reason,"cancel","timeout","busy","offline"){return fail(400,"Invalid call reason.")}
 if b.Event=="call:offer"{if err=s.throttle(ctx,"call-start",owner,10,time.Minute);err!=nil{return err}}
 // Ignore caller-supplied profile text. Canonical profile is attached only
 // after scope and session checks. Strip unrelated fields from every event.
 clean:=nativeCallPayload{CallID:p.CallID,RoomID:p.RoomID,From:owner,To:p.To,Kind:p.Kind}
 switch b.Event{case "call:offer","call:answer":clean.SDP=p.SDP;case "call:ice":clean.Candidate=p.Candidate;clean.Mid=p.Mid;clean.Line=p.Line;case "call:cancel","call:reject":clean.Reason=p.Reason;case "call:hangup":clean.Duration=p.Duration}
 raw,err:=json.Marshal(clean);if err!=nil{return err};digest:=s.digest("native-call-v1",b.Event,string(raw));token:=hashToken(bearer(r))
 accepted:=func(){
  receipt:=map[string]any{"ownerId":owner,"callId":p.CallID,"event":b.Event,"accepted":true}
  if nonce!=""{
   receipt["receiptVersion"]=1;receipt["receiptNonce"]=nonce
   receipt["conversationId"]=p.RoomID;receipt["recipientId"]=p.To;receipt["kind"]=p.Kind
  }
  respond(w,http.StatusOK,receipt)
 }
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockRoom(ctx,tx,r,owner,p.RoomID,false);err!=nil{return err}
 var peer,presence string
 if err=tx.QueryRowContext(ctx,"SELECT a.id,a.presence FROM rooms r JOIN accounts a ON a.id=CASE WHEN r.low_id=$1 THEN r.high_id ELSE r.low_id END WHERE r.id=$2 AND r.group_name IS NULL",owner,p.RoomID).Scan(&peer,&presence);err!=nil{return err}
 if peer!=p.To{return fail(403,"Call recipient mismatch.")}
 lo,hi,e:=pair(owner,peer);if e!=nil{return e}
 connection,e:=getConnection(ctx,tx,lo,hi);if e!=nil{return e};if connection.State!="accepted"{return fail(403,"An accepted Spark is required.")}
 if err=expireCalls(ctx,tx,owner,peer);err!=nil{return err}
 var caller,callee,room,kind,state string;var callerSession,calleeSession *string
 err=tx.QueryRowContext(ctx,"SELECT caller_id,callee_id,room_id,mode,state,native_caller_session,native_callee_session FROM direct_calls WHERE id=$1 FOR UPDATE",p.CallID).Scan(&caller,&callee,&room,&kind,&state,&callerSession,&calleeSession)
 if errors.Is(err,sql.ErrNoRows){
  if b.Event!="call:offer"{return fail(404,"Call unavailable.")}
  if presence=="dnd"||presence=="invisible"{return fail(409,"This contact is not accepting calls.")}
  var occupied bool
  if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM direct_calls WHERE state IN ('ringing','active') AND expires_at>now() AND (caller_id IN ($1,$2) OR callee_id IN ($1,$2)))",owner,peer).Scan(&occupied);err!=nil{return err};if occupied{return fail(409,"A participant is already in a call.")}
  for _,participant:=range []string{owner,peer}{
   groupBusy,err:=activeNativeGroupCall(ctx,tx,participant);if err!=nil{return err}
   if groupBusy{return fail(409,"A participant is already in a call.")}
  }
  if _,err=tx.ExecContext(ctx,"INSERT INTO direct_calls(id,room_id,caller_id,callee_id,client_id,mode,state,offer,expires_at,native_caller_session) VALUES($1,$2,$3,$4,$1,$5,'ringing',$6,now()+interval '60 seconds',$7)",p.CallID,p.RoomID,owner,peer,p.Kind,p.SDP,token);err!=nil{return err}
  caller,callee,room,kind,state=owner,peer,p.RoomID,p.Kind,"ringing";callerSession=&token
 }else if err!=nil{return err}
 if room!=p.RoomID||kind!=p.Kind||callerSession==nil||!((caller==owner&&callee==peer)||(callee==owner&&caller==peer)){return fail(404,"Call unavailable.")}
 if caller==owner&&*callerSession!=token||callee==owner&&calleeSession!=nil&&*calleeSession!=token{return fail(409,"This call belongs to another device.")}
 var replay bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM native_call_signals WHERE call_id=$1 AND sender_id=$2 AND digest=$3)",p.CallID,owner,digest).Scan(&replay);err!=nil{return err}
 if replay{
  if err=tx.Commit();err!=nil{return err};accepted();return nil
 }
 if state!="ringing"&&state!="active"{return fail(410,"Call ended.")}
 var admitted bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM direct_calls c WHERE c.id=$1 AND "+nativeDirectCallSessionsLive+")",p.CallID).Scan(&admitted);err!=nil{return err}
 if !admitted{return fail(410,"Call ended.")}
 switch b.Event{
 case "call:offer":
  if caller!=owner||state!="ringing"{return fail(409,"Offer no longer available.")}
  var n int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_call_signals WHERE call_id=$1 AND event='call:offer'",p.CallID).Scan(&n);err!=nil{return err};if n!=0{return fail(409,"Call offer already exists.")}
  if err=tx.QueryRowContext(ctx,"SELECT name,color,avatar_path FROM accounts WHERE id=$1",owner).Scan(&clean.CallerName,&clean.CallerColor,&clean.CallerAvatar);err!=nil{return err}
 case "call:answer":
  if callee!=owner||state!="ringing"{return fail(409,"Call is no longer ringing.")}
  if _,err=tx.ExecContext(ctx,"UPDATE direct_calls SET state='active',answer=$2,answered_at=now(),native_callee_session=$3,expires_at=now()+interval '4 hours',caller_seen_at=now(),callee_seen_at=now(),revision=revision+1 WHERE id=$1",p.CallID,p.SDP,token);err!=nil{return err}
 case "call:ice":
  if callee==owner&&(state!="active"||calleeSession==nil){return fail(409,"Answer the call before sending candidates.")}
  var n int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_call_signals WHERE call_id=$1 AND sender_id=$2 AND event='call:ice'",p.CallID,owner).Scan(&n);err!=nil{return err};if n>=256{return fail(429,"Call candidate limit reached.")}
 case "call:reject":
  if callee!=owner||state!="ringing"{return fail(409,"Call is no longer ringing.")}
  if _,err=tx.ExecContext(ctx,"UPDATE direct_calls SET state='declined',offer=NULL,answer=NULL,ended_at=now(),revision=revision+1 WHERE id=$1",p.CallID);err!=nil{return err}
 case "call:cancel":
  if caller!=owner||state!="ringing"{return fail(409,"Call is no longer ringing.")}
  if _,err=tx.ExecContext(ctx,"UPDATE direct_calls SET state='ended',offer=NULL,answer=NULL,ended_at=now(),revision=revision+1 WHERE id=$1",p.CallID);err!=nil{return err}
 case "call:hangup":
  if state!="active"{return fail(409,"Call is not active.")}
  if _,err=tx.ExecContext(ctx,"UPDATE direct_calls SET state='ended',offer=NULL,answer=NULL,ended_at=now(),revision=revision+1 WHERE id=$1",p.CallID);err!=nil{return err}
 }
 raw,err=json.Marshal(clean);if err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO native_call_signals(call_id,sender_id,recipient_id,event,digest,payload) VALUES($1,$2,$3,$4,$5,$6::jsonb)",p.CallID,owner,peer,b.Event,digest,string(raw));err!=nil{return err}
 if b.Event=="call:offer"{if err=s.queueNativeDirectRingPush(ctx,tx,p.CallID);err!=nil{return err}}
 if err=tx.Commit();err!=nil{return err};accepted();return nil
}

// Call feed uses an ordered per-recipient journal. All writes for a direct
// pair lock the same accounts; no signal for a recipient can commit behind a
// later cursor for the same recipient. SDP and candidates are delivered only
// to the correct ringing/active participant session.
func(s *server) nativeCallFeed(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();token:=hashToken(bearer(r))
 q:=r.URL.Query()
 after:=int64(0);if raw:=q.Get("after");raw!=""{after,err=strconv.ParseInt(raw,10,64);if err!=nil||after<0{return fail(400,"Invalid call cursor.")}}
 version, retained:=q.Get("mediaLeaseVersion"),q.Get("retainedCallId")
 if len(q["mediaLeaseVersion"])>1||len(q["retainedCallId"])>1||
  (version!=""&&version!="1")||(retained!=""&&(version!="1"||!clientIDRE.MatchString(retained)||len(retained)>64)){
  return fail(400,"Invalid direct-call media lease.")
 }
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 // Preserve the same finite expiry for signed devices, and do not treat an
 // inbox listener (or a restarted app with no media) as an active participant.
 if err=expireCalls(ctx,tx,owner,owner);err!=nil{return err}
 const scope=`c.native_caller_session IS NOT NULL AND r.retired_at IS NULL AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=c.caller_id AND b.blocked=c.callee_id) OR (b.blocker=c.callee_id AND b.blocked=c.caller_id)) AND EXISTS(SELECT 1 FROM connections k WHERE k.state='accepted' AND k.low_id=r.low_id AND k.high_id=r.high_id) AND ((c.caller_id=$1 AND c.native_caller_session=$2) OR (c.callee_id=$1 AND (c.native_callee_session=$2 OR c.native_callee_session IS NULL)))`
 renewed:=false
 if version==""||retained!=""{
  result,err:=tx.ExecContext(ctx,`UPDATE direct_calls c SET
    caller_seen_at=CASE WHEN c.caller_id=$1 AND c.native_caller_session=$2 THEN now() ELSE c.caller_seen_at END,
    callee_seen_at=CASE WHEN c.callee_id=$1 AND c.native_callee_session=$2 THEN now() ELSE c.callee_seen_at END
   FROM rooms r WHERE r.id=c.room_id AND `+scope+` AND `+nativeDirectCallSessionsLive+` AND c.state='active' AND c.expires_at>now()
   AND ($3 OR c.id=$4)
   AND ((c.caller_id=$1 AND c.native_caller_session=$2) OR (c.callee_id=$1 AND c.native_callee_session=$2))`,owner,token,version=="",retained)
  if err!=nil{return err};n,err:=result.RowsAffected();if err!=nil{return err};renewed=n==1
 }
 rows,err:=tx.QueryContext(ctx,"SELECT c.id,c.room_id,CASE WHEN c.caller_id=$1 THEN c.callee_id ELSE c.caller_id END,c.mode FROM direct_calls c JOIN rooms r ON r.id=c.room_id WHERE "+scope+" AND "+nativeDirectCallSessionsLive+" AND c.state IN ('ringing','active') AND c.expires_at>now() ORDER BY c.created_at DESC,c.id DESC LIMIT 11",owner,token);if err!=nil{return err}
 active:=[]nativeCallPayload{}
 for rows.Next(){p:=nativeCallPayload{To:owner};if err=rows.Scan(&p.CallID,&p.RoomID,&p.From,&p.Kind);err!=nil{rows.Close();return err};active=append(active,p)};err=rows.Err();rows.Close();if err!=nil{return err}
 activeComplete:=len(active)<=10
 if !activeComplete{active=active[:10]}
 rows,err=tx.QueryContext(ctx,`SELECT j.seq,j.event,j.payload FROM native_call_signals j JOIN direct_calls c ON c.id=j.call_id JOIN rooms r ON r.id=c.room_id WHERE j.recipient_id=$1 AND j.seq>$3 AND j.expires_at>now() AND `+scope+`
 AND ((c.expires_at>now() AND `+nativeDirectCallSessionsLive+`
   AND ((j.event='call:offer' AND c.state='ringing') OR j.event IN ('call:answer','call:ice')))
 OR j.event IN ('call:reject','call:cancel','call:hangup'))
 ORDER BY j.seq LIMIT 100`,owner,token,after);if err!=nil{return err}
 events:=[]nativeCallEvent{};next:=after
 for rows.Next(){var v nativeCallEvent;var raw []byte;if err=rows.Scan(&v.Seq,&v.Event,&raw);err!=nil{rows.Close();return err};v.Payload=json.RawMessage(raw);events=append(events,v);next=v.Seq};err=rows.Err();rows.Close();if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 out:=map[string]any{"ownerId":owner,"version":1,"requestedAfter":after,"nextCursor":next,"signals":events,"active":active,"activeComplete":activeComplete}
 if version=="1"{out["mediaLeaseVersion"]=1;out["retainedCallId"]=retained;out["mediaLeaseRenewed"]=renewed}
 respond(w,200,out);return nil
}
