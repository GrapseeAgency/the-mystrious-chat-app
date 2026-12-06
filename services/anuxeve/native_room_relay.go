package main

import (
 "context"
 "database/sql"
 "encoding/base64"
 "encoding/json"
 "errors"
 "math"
 "net/http"
 "sort"
 "strconv"
 "strings"
 "sync"
 "time"
 "unicode/utf8"
)

// The native deployment owns one ephemeral relay process. Neither positions,
// captions nor PCM are persisted. A restart invalidates admission and PTT.
var nativeStageAttendanceRetired = errors.New("only this stage attendance ended")

const (
 relaySeatTTL = 24*time.Second
 relayRetiredTTL = 2*time.Minute
 relayEventTTL = 1600*time.Millisecond
 relayRoomLimit = 40
 relayGatewaySeatLimit = 64
 relaySeatLimit = 20
 relayTokenLimit = 8192
 relayEventLimit = 56
)
type nativeRoomRelay struct {
 mu sync.Mutex
 dbOnce sync.Once
 dbSlots chan struct{}
 instance string
 pid int
 rooms map[string]*nativeRelayRoom
 seats map[string]*nativeRelaySeat
 retired map[string]time.Time
 audioBudgetAt time.Time
 audioBytes int
}
type nativeRelayRoom struct {
 id string
 seats map[string]*nativeRelaySeat
 host string
 hadHost bool
 hostVacancy uint64
 cursor, revision uint64
 events []nativeRelayEvent
 notify chan struct{}
 audioBudgetAt time.Time
 audioBytes int
}
type nativeRelaySeat struct {
 room, owner, session, attempt, publicID string
 joined, expiry, hand, lastMove, lastCaption, talkAt time.Time
 voice, stage, speaker, space, talking, stageEnded, polling bool
 x,y float64
 seq int64
 control, gate, voiceGeneration, stageRevision uint64
 commandHash string
 budgetAt time.Time
 audioBytes int
}
type nativeRelayEvent struct {
 Cursor uint64 `json:"cursor"`
 Event string `json:"event"`
 Payload map[string]any `json:"payload"`
 at time.Time
 owner,attempt string
 stage bool
 receivers map[string]string
}
type nativeRelayCommand struct {
 Event string `json:"event"`
 Plane string `json:"plane,omitempty"`
 Attempt string `json:"attempt"`
 Instance string `json:"instance,omitempty"`
 Target string `json:"target,omitempty"`
 ModerationProof string `json:"moderationProof,omitempty"`
 Host bool `json:"asHost,omitempty"`
 Restore bool `json:"restore,omitempty"`
 HostReview string `json:"hostReview,omitempty"`
 On *bool `json:"on,omitempty"`
 Order uint64 `json:"order,omitempty"`
 Gate uint64 `json:"gate,omitempty"`
 Seq int64 `json:"seq,omitempty"`
 Data string `json:"data,omitempty"`
 Text string `json:"text,omitempty"`
 X *float64 `json:"x,omitempty"`
 Y *float64 `json:"y,omitempty"`
}
type nativeRelayIdentity struct {
 ID string `json:"id"`
 UserID string `json:"userId"`
 Name string `json:"name"`
 Username string `json:"username"`
 Color string `json:"color"`
 JoinedAt int64 `json:"joinedAt"`
 Admission string `json:"admission"`
 ModerationProof string `json:"moderationProof,omitempty"`
}
func (r *nativeRelayRoom) signal(){r.revision++;close(r.notify);r.notify=make(chan struct{})}
func (h *nativeRoomRelay) retireLocked(p *nativeRelaySeat, now time.Time){
 h.retired[p.owner+":"+p.attempt]=now.Add(relayRetiredTTL)
 if h.seats[p.owner]==p{delete(h.seats,p.owner)}
 if r:=h.rooms[p.room];r!=nil{
  delete(r.seats,p.owner)
  if r.host==p.owner{r.host="";r.hostVacancy++}
  r.signal()
  if len(r.seats)==0{delete(h.rooms,r.id)}
 }
}
func (h *nativeRoomRelay) pruneLocked(now time.Time){
 for key,expiry:=range h.retired{if !now.Before(expiry){delete(h.retired,key)}}
 for _,p:=range h.seats{if !now.Before(p.expiry){h.retireLocked(p,now)}}
 for _,r:=range h.rooms{r.pruneEvents(now)}
}
func (h *nativeRoomRelay) sweep(ctx context.Context){
 ticker:=time.NewTicker(time.Second);defer ticker.Stop()
 for{select{
 case <-ctx.Done(): return
 case now:=<-ticker.C: h.mu.Lock();h.pruneLocked(now);h.mu.Unlock()
 }}
}
func (r *nativeRelayRoom) pruneEvents(now time.Time){
 n:=0
 for n<len(r.events)&&(!now.Before(r.events[n].at.Add(relayEventTTL))||len(r.events)-n>relayEventLimit){n++}
 if n!=0{
  copy(r.events,r.events[n:])
  remaining:=len(r.events)-n
  clear(r.events[remaining:])
  r.events=r.events[:remaining]
 }
}
func (r *nativeRelayRoom) canSpeak(p *nativeRelaySeat)bool{
 return p.voice&&!p.stageEnded&&(!p.stage||r.host==p.owner||p.speaker)
}
func relayVoiceEpoch(p *nativeRelaySeat) string {
 return p.publicID+":"+strconv.FormatUint(p.voiceGeneration,10)
}
func (r *nativeRelayRoom) fanout(p *nativeRelaySeat, kind string, payload map[string]any, now time.Time){
 to:=make(map[string]string)
 for id,peer:=range r.seats{if (id!=p.owner||kind=="voice:transcript")&&peer.voice&&!peer.stageEnded&&peer.stage==p.stage{to[id]=relayVoiceEpoch(peer)}}
 if len(to)==0{return}
 r.cursor++
 r.events=append(r.events,nativeRelayEvent{Cursor:r.cursor,Event:kind,Payload:payload,at:now,owner:p.owner,attempt:relayVoiceEpoch(p),stage:p.stage,receivers:to})
 r.pruneEvents(now);r.signal()
}
func (p *nativeRelaySeat) stageReview() string {
 return p.publicID+":"+strconv.FormatUint(p.stageRevision,10)
}
func (r *nativeRelayRoom) vacancyReview(p *nativeRelaySeat) string {
 // A space membership may keep the seat alive after leaving a stage, so
 // the same public ID must not carry an old vacancy review into a new admission.
 return hashToken(p.stageReview())[:32]+":"+strconv.FormatUint(r.hostVacancy,10)
}
func nativeRelayJoin(event string)bool{return event=="voice:join"||event=="stage:join"||event=="space:join"}
func relayCoordinate(v *float64)bool{return v!=nil&&!math.IsNaN(*v)&&!math.IsInf(*v,0)&&*v>=0&&*v<=1}

func(h *nativeRoomRelay) apply(room,owner,session string,lease nativeRelayLease,c nativeRelayCommand,now time.Time)(string,bool,error){
 h.mu.Lock();defer h.mu.Unlock()
 if h.instance==""||h.instance!=lease.instance||h.pid!=lease.pid{return "",false,fail(503,"Live rooms are temporarily unavailable.")}
 h.pruneLocked(now)
 if c.Instance!=""&&c.Instance!=h.instance{return "",false,fail(410,"Live room service restarted.")}
 if c.Restore&&c.Event!="stage:join"||c.HostReview!=""&&(c.Event!="stage:claim"||len(c.HostReview)>49){
  return "",false,fail(400,"Invalid stage host review.")
 }
 if c.Plane!=""&&(c.Event!="voice:join"||!oneOf(c.Plane,"voice","stage")){
  return "",false,fail(400,"Invalid live audio plane.")
 }
 p:=h.seats[owner]
 if p!=nil&&(p.room!=room||p.attempt!=c.Attempt||p.session!=session){
  // No ambiguous retry can silently replace a current seat. Clients leave
  // before switching; an uncertain or disconnected old seat expires.
  return "",false,fail(409,"Leave the current live room before joining another.")
 }
 if c.Restore&&p==nil{
  return "",false,fail(410,"Stage attendance ended. Join it again explicitly.")
 }
 if c.Restore&&(!p.stage||p.stageEnded){
  if c.Order==0||c.Order<p.control{return "",false,fail(409,"Stage recovery was superseded.")}
  if p.stageEnded{
   p.stage,p.stageEnded,p.voice,p.talking,p.speaker,p.gate=false,false,false,false,false,0
   p.hand,p.talkAt=time.Time{},time.Time{}
   p.voiceGeneration++;p.stageRevision++
   h.rooms[p.room].signal()
  }
  keepsOtherMode:=p.voice||p.space
  if !keepsOtherMode{h.retireLocked(p,now)}
  return h.instance,keepsOtherMode,nativeStageAttendanceRetired
 }
 if p==nil{
  if c.Event=="voice:join"&&c.Plane=="stage"{return "",false,fail(409,"Join the stage before opening its audio.")}
  if !nativeRelayJoin(c.Event)||c.Instance!=""||c.Order==0{return "",false,fail(410,"Live room admission expired.")}
  if _,seen:=h.retired[owner+":"+c.Attempt];seen{return "",false,fail(410,"Live room admission expired.")}
  r:=h.rooms[room]
  if (r==nil&&len(h.rooms)>=relayRoomLimit)||(r!=nil&&len(r.seats)>=relaySeatLimit)||len(h.seats)>=relayGatewaySeatLimit||len(h.seats)+len(h.retired)>=relayTokenLimit{
   return "",false,fail(429,"Live rooms are at capacity. Try again shortly.")
  }
  if r==nil{r=&nativeRelayRoom{id:room,seats:make(map[string]*nativeRelaySeat),notify:make(chan struct{})};h.rooms[room]=r}
  publicID,err:=randomHex(16);if err!=nil{return "",false,err}
  p=&nativeRelaySeat{room:room,owner:owner,session:session,attempt:c.Attempt,publicID:publicID,joined:now,expiry:now.Add(relaySeatTTL),x:0.5,y:0.5}
  r.seats[owner],h.seats[owner]=p,p
 }
 r:=h.rooms[room]
 control:=c.Event!="voice:chunk"&&c.Event!="voice:transcript"
 fingerprint:=""
 if control {
  if c.Order==0||c.Order>1<<53||c.Order<p.control{return "",false,fail(409,"Live room control was superseded.")}
  copy:=c;copy.Instance="" // same retry after learning the instance
  raw,err:=json.Marshal(copy);if err!=nil{return "",false,err};fingerprint=hashToken(string(raw))
  if c.Order==p.control{
   if p.commandHash!=fingerprint{return "",false,fail(409,"Live room operation changed.")}
   return h.instance,true,nil
  }
 }
 changed:=true
 switch c.Event{
 case "voice:join":
  if p.stageEnded{return "",false,fail(410,"The stage ended.")}
  if c.Plane!=""&&(c.Plane=="stage")!=p.stage{return "",false,fail(409,"The live audio plane changed.")}
  if !p.voice{p.voice=true;p.talking=false;p.gate=0;p.seq=0;p.voiceGeneration++}
 case "voice:leave":
  p.voice,p.talking,p.gate=false,false,0
 case "voice:ptt":
  if c.On==nil||(*c.On&&!r.canSpeak(p)){return "",false,fail(403,"This seat cannot transmit.")}
  if p.talking!=*c.On{p.talkAt=now}
  p.talking=*c.On
  if p.talking{p.gate=c.Order}else{p.gate=0}
 case "voice:chunk":
  if !p.talking||!r.canSpeak(p)||c.Gate==0||c.Gate!=p.gate||c.Seq<=p.seq||c.Seq>1<<53{return "",false,fail(409,"Audio frame does not belong to the active transmit intent.")}
  if len(c.Data)==0||len(c.Data)>10668{return "",false,fail(400,"Invalid live audio frame.")}
  data,err:=base64.StdEncoding.Strict().DecodeString(c.Data)
  if err!=nil||len(data)==0||len(data)>8000||len(data)%2!=0{return "",false,fail(400,"Invalid live audio frame.")}
  if now.Sub(p.budgetAt)>=time.Second{p.budgetAt,p.audioBytes=now,0}
  if now.Sub(r.audioBudgetAt)>=time.Second{r.audioBudgetAt,r.audioBytes=now,0}
  if now.Sub(h.audioBudgetAt)>=time.Second{h.audioBudgetAt,h.audioBytes=now,0}
  if p.audioBytes+len(data)>40000||r.audioBytes+len(data)>180000||h.audioBytes+len(data)>960000{
   return "",false,fail(429,"Live audio rate exceeded.")
  }
  p.audioBytes+=len(data);r.audioBytes+=len(data);h.audioBytes+=len(data);p.seq=c.Seq
  r.fanout(p,"voice:chunk",map[string]any{"conversationId":room,"userId":owner,"seq":c.Seq,"data":c.Data},now)
  changed=false
 case "voice:transcript":
  body:=strings.TrimSpace(c.Text)
  if !r.canSpeak(p)||p.talkAt.IsZero()||(!p.talking&&now.Sub(p.talkAt)>6*time.Second)||body==""||
   utf8.RuneCountInString(body)>280||strings.ContainsRune(body,0){return "",false,fail(403,"A current transmit intent is required.")}
  if now.Sub(p.lastCaption)<700*time.Millisecond{return "",false,fail(429,"Live caption rate exceeded.")}
  p.lastCaption=now
  r.fanout(p,"voice:transcript",map[string]any{"conversationId":room,"userId":owner,"text":body},now)
  changed=false
 case "stage:join":
  if p.stageEnded{return "",false,fail(410,"The stage ended.")}
  if !p.stage{
   // Joining a stage never implicitly turns the ordinary voice seat into a stage seat.
   p.stage=true;p.voice=false;p.speaker=false;p.talking=false;p.gate=0;p.talkAt=time.Time{}
   p.voiceGeneration++;p.stageRevision++
  }
  if !c.Restore&&r.host==""&&!r.hadHost{r.host=owner;r.hadHost=true;r.hostVacancy++;p.hand=time.Time{};p.stageRevision++}
 case "stage:claim":
  if !p.stage||p.stageEnded||r.host!=""||!r.hadHost||
   c.HostReview!=r.vacancyReview(p){
   return "",false,fail(409,"The vacant host seat changed. Review the stage.")
  }
  r.host=owner;r.hostVacancy++;p.hand=time.Time{};p.stageRevision++
 case "stage:leave":
  if !p.stage {changed=false;break}
  // Release stage audio atomically. Only a separate explicit ordinary join
  // can enter the other plane, even if the client's leave sequence is interrupted.
  p.voice=false;p.voiceGeneration++;p.stageRevision++
  if r.host==owner{r.host="";r.hostVacancy++}
  p.stage,p.speaker,p.talking,p.stageEnded,p.gate=false,false,false,false,0
  p.hand,p.talkAt=time.Time{},time.Time{}
 case "stage:hand":
  if !p.stage||p.stageEnded||p.speaker||r.host==owner||c.On==nil{return "",false,fail(403,"Only listeners may raise a hand.")}
  if *c.On&&p.hand.IsZero(){p.hand=now;p.stageRevision++}
  if !*c.On&&!p.hand.IsZero(){p.hand=time.Time{};p.stageRevision++}
 case "stage:approve","stage:mute":
  target:=r.seats[c.Target]
  if r.host!=owner||!p.stage||p.stageEnded{return "",false,fail(403,"Current stage host required.")}
  if target==nil||target==p||!target.stage||target.stageEnded||c.ModerationProof!=target.stageReview()||
   (c.Event=="stage:approve"&&target.hand.IsZero())||
   (c.Event=="stage:mute"&&!target.speaker&&target.hand.IsZero()){
   return "",false,fail(409,"That stage role changed. Review the new roster.")
  }
  if c.Event=="stage:mute"{
   if target.speaker{
    // Retire all undelivered media from this speaker generation even if the
    // same seat is quickly approved again. The roster rotation also flushes
    // each native receiver's queued playback for the old generation.
    target.voiceGeneration++
   }
   target.talking=false;target.gate=0;target.talkAt=time.Time{}
  }
  target.speaker=c.Event=="stage:approve";target.hand=time.Time{};target.stageRevision++
 case "stage:end":
  if r.host!=owner||!p.stage||p.stageEnded{return "",false,fail(403,"Current stage host required.")}
  if c.ModerationProof!=p.stageReview(){return "",false,fail(409,"Review the current stage before ending it.")}
  for _,peer:=range r.seats{if peer.stage{
   peer.stageEnded=true;peer.talking,peer.speaker,peer.gate=false,false,0
   peer.hand=time.Time{};peer.stageRevision++
  }}
  r.host="";r.hadHost=false;r.hostVacancy++
 case "space:join":
  p.space=true
 case "space:leave":
  p.space=false
 case "space:move":
  if !p.space||!relayCoordinate(c.X)||!relayCoordinate(c.Y){return "",false,fail(400,"Invalid spatial position.")}
  if now.Sub(p.lastMove)>=70*time.Millisecond{
   p.x,p.y=math.Round(*c.X*10000)/10000,math.Round(*c.Y*10000)/10000
   p.lastMove=now
  }else{changed=false}
 default:return "",false,fail(400,"Unknown live room action.")
 }
 if control{p.control,p.commandHash=c.Order,fingerprint}
 if control{p.expiry=now.Add(relaySeatTTL)}
 if !p.voice&&!p.stage&&!p.space{h.retireLocked(p,now);return h.instance,false,nil}
 if changed{r.signal()}
 return h.instance,true,nil
}

func (h *nativeRoomRelay) takeDBSlot() bool {
 h.dbOnce.Do(func(){h.dbSlots=make(chan struct{},8)})
 select{case h.dbSlots<-struct{}{}:return true;default:return false}
}
func (h *nativeRoomRelay) freeDBSlot(){<-h.dbSlots}

func nativeRelayRoomID(room string)bool{return nativeHistoryID(room)&&!nativeNotebookID(room)&&len(room)<=128}
func (s *server) nativeRoomRelayAccess(r *http.Request,room string)(string,string,nativeRelayLease,error){
 if !nativeRelayRoomID(room){return "","",nativeRelayLease{},fail(404,"Live room unavailable.")}
 if bearer(r)==""{return "","",nativeRelayLease{},fail(401,"Sign in again.")}
 if !s.roomRelay.takeDBSlot(){return "","",nativeRelayLease{},fail(429,"Live rooms are busy.")}
 defer s.roomRelay.freeDBSlot()
 owner,err:=s.actor(r);if err!=nil{return "","",nativeRelayLease{},err}
 lease:=s.roomRelay.lease()
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return "","",nativeRelayLease{},err}; defer tx.Rollback()
 if err=nativeRelayProveLease(ctx,tx,lease);err!=nil{return "","",nativeRelayLease{},err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return "","",nativeRelayLease{},err}
 var visible bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&visible);err!=nil{return "","",nativeRelayLease{},err}
 if !visible{return "","",nativeRelayLease{},fail(404,"Live room unavailable.")}
 if err=tx.Commit();err!=nil{return "","",nativeRelayLease{},err}
 return owner,hashToken(bearer(r)),lease,nil
}

func (s *server) nativeRoomRelayIntent(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 room:=r.PathValue("room")
 owner,session,lease,err:=s.nativeRoomRelayAccess(r,room);if err!=nil{return err}
 var c nativeRelayCommand
 if err=decode(w,r,&c);err!=nil{return err}
 if !clientIDRE.MatchString(c.Attempt)||c.Instance!=""&&!clientIDRE.MatchString(c.Instance)||
  c.Instance==""&&!nativeRelayJoin(c.Event)||c.Order>1<<53{
  return fail(400,"Invalid live room operation.")
 }
 instance,active,err:=s.roomRelay.apply(room,owner,session,lease,c,time.Now())
 stageRetired:=errors.Is(err,nativeStageAttendanceRetired)
 if err!=nil&&!stageRetired{return err}
 respond(w,200,map[string]any{"version":1,"ownerId":owner,"conversationId":room,"attempt":c.Attempt,"instance":instance,"event":c.Event,"order":c.Order,"active":active,"voicePlaneVersion":1,"stageHostReviewVersion":1,"stageRetired":stageRetired})
 return nil
}

type nativeRelayMemberProof struct{ id,session string }
type nativeRelayMember struct{ nativeRelayIdentity; session string }

func (h *nativeRoomRelay) beginFeed(room,owner,session,attempt,instance string, after, revision uint64, now time.Time)(*nativeRelaySeat,<-chan struct{},error){
 h.mu.Lock();defer h.mu.Unlock()
 h.pruneLocked(now)
 p:=h.seats[owner]
 if instance==""||instance!=h.instance||p==nil||p.room!=room||p.attempt!=attempt||p.session!=session{return nil,nil,fail(410,"Live room admission expired.")}
 r:=h.rooms[room]
 if p.polling{return nil,nil,fail(409,"A live room feed is already open.")}
 if after>r.cursor||revision>r.revision{return nil,nil,fail(409,"Invalid live room continuation.")}
 p.polling=true;p.expiry=now.Add(relaySeatTTL)
 if after<r.cursor||revision<r.revision{return p,nil,nil}
 return p,r.notify,nil
}

func (h *nativeRoomRelay) feedMembers(p *nativeRelaySeat,now time.Time)([]nativeRelayMemberProof,error){
 h.mu.Lock();defer h.mu.Unlock()
 h.pruneLocked(now)
 if h.seats[p.owner]!=p{return nil,fail(410,"Live room admission expired.")}
 r:=h.rooms[p.room]
 out:=make([]nativeRelayMemberProof,0,len(r.seats))
 for _,peer:=range r.seats{out=append(out,nativeRelayMemberProof{peer.owner,peer.session})}
 return out,nil
}

func (h *nativeRoomRelay) endFeed(p *nativeRelaySeat){
 h.mu.Lock(); defer h.mu.Unlock()
 p.polling=false
}

func (s *server) nativeRelayVisibleMembers(r *http.Request,p *nativeRelaySeat, lease nativeRelayLease, proofs []nativeRelayMemberProof)(map[string]nativeRelayMember,error){
 if !s.roomRelay.takeDBSlot(){return nil,fail(429,"Live rooms are busy.")}
 defer s.roomRelay.freeDBSlot()
 ctx:=r.Context()
 ids,sessions:=make([]string,0,len(proofs)),make([]string,0,len(proofs))
 for _,proof:=range proofs{ids,sessions=append(ids,proof.id),append(sessions,proof.session)}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return nil,err}
 defer tx.Rollback()
 if err=nativeRelayProveLease(ctx,tx,lease);err!=nil{return nil,err}
 if err=validSession(ctx,tx,r,p.owner);err!=nil{return nil,err}
 rows,err:=tx.QueryContext(ctx,`SELECT a.id,a.name,a.username,a.color,s.token_hash
  FROM unnest($2::text[],$3::text[]) AS admitted(id,session)
  JOIN accounts a ON a.id=admitted.id JOIN sessions s ON s.token_hash=admitted.session AND s.account_id=a.id
  JOIN rooms r ON r.id=$1
  WHERE s.revoked_at IS NULL AND s.expires_at>now() AND `+nativeRoomVisible("a.id"),p.room,ids,sessions)
 if err!=nil{return nil,err}
 defer rows.Close()
 ok:=make(map[string]nativeRelayMember,len(ids))
 for rows.Next(){
  var m nativeRelayMember
  if err=rows.Scan(&m.ID,&m.Name,&m.Username,&m.Color,&m.session);err!=nil{return nil,err}
  m.UserID=m.ID
  ok[m.ID]=m
 }
 if err=rows.Err();err!=nil{return nil,err}
 if err=rows.Close();err!=nil{return nil,err}
 if self,visible:=ok[p.owner];!visible||self.session!=p.session{return nil,fail(404,"Live room unavailable.")}
 if err=tx.Commit();err!=nil{return nil,err}
 return ok,nil
}

func (h *nativeRoomRelay) feedProjection(p *nativeRelaySeat,after uint64,fromNow bool,proofs []nativeRelayMemberProof, allowed map[string]nativeRelayMember,now time.Time)(map[string]any,error){
 h.mu.Lock();defer h.mu.Unlock()
 h.pruneLocked(now)
 if h.seats[p.owner]!=p{return nil,fail(410,"Live room admission expired.")}
 r:=h.rooms[p.room]
 for _,proof:=range proofs{
  if m,ok:=allowed[proof.id];!ok||m.session!=proof.session{
   if peer:=r.seats[proof.id];peer!=nil&&peer.session==proof.session{h.retireLocked(peer,now)}
  }
 }
 // Never advance beyond a newly admitted sender's events until a new
 // membership projection validates that exact session.
 checked:=make(map[string]string,len(proofs))
 for _,proof:=range proofs{checked[proof.id]=proof.session}
 for _,peer:=range r.seats{
  if checked[peer.owner]!=peer.session{return nil,fail(409,"Live room roster changed; refresh the same continuation.")}
 }
 p.expiry=now.Add(relaySeatTTL)
 ordered:=make([]*nativeRelaySeat,0,len(r.seats))
 for _,peer:=range r.seats{ordered=append(ordered,peer)}
 sort.Slice(ordered,func(i,j int)bool{
  if ordered[i].joined.Equal(ordered[j].joined){return ordered[i].owner<ordered[j].owner}
  return ordered[i].joined.Before(ordered[j].joined)
 })
 voice,talking:=make([]nativeRelayIdentity,0),make([]string,0)
 space:=make([]map[string]any,0)
 speakers,listeners:=make([]nativeRelayIdentity,0),make([]nativeRelayIdentity,0)
 handsOrdered:=make([]*nativeRelaySeat,0)
 var host any
 for _,peer:=range ordered{
  person,ok:=allowed[peer.owner]
  if !ok||person.session!=peer.session{continue}
  identity:=person.nativeRelayIdentity
  identity.JoinedAt=peer.joined.UnixMilli()
  if p.voice&&!p.stageEnded&&peer.voice&&!peer.stageEnded&&p.stage==peer.stage{
   identity.Admission=relayVoiceEpoch(peer)
   voice=append(voice,identity)
   if peer.talking&&r.canSpeak(peer){talking=append(talking,peer.owner)}
  }
  if p.stage&&!p.stageEnded&&peer.stage&&!peer.stageEnded{
   if r.host==p.owner&&(peer==p||peer.speaker||!peer.hand.IsZero()){
    identity.ModerationProof=peer.stageReview()
   }
   switch{
   case r.host==peer.owner: host=identity
   case peer.speaker: speakers=append(speakers,identity)
   default: listeners=append(listeners,identity)
   }
   if !peer.hand.IsZero(){handsOrdered=append(handsOrdered,peer)}
  }
  if p.space&&peer.space{
   space=append(space,map[string]any{"id":identity.ID,"name":identity.Name,"color":identity.Color,"x":peer.x,"y":peer.y})
  }
 }
 sort.SliceStable(handsOrdered,func(i,j int)bool{return handsOrdered[i].hand.Before(handsOrdered[j].hand)})
 hands:=make([]nativeRelayIdentity,0,len(handsOrdered))
 for _,hand:=range handsOrdered{
  identity:=allowed[hand.owner].nativeRelayIdentity
  if r.host==p.owner&&hand!=p{identity.ModerationProof=hand.stageReview()}
  hands=append(hands,identity)
 }
 var stage any
 if p.stage&&!p.stageEnded{
  state:=map[string]any{"conversationId":p.room,"host":host,"speakers":speakers,"listeners":listeners,"hands":hands,"listenerCount":len(listeners)}
  if r.host==""&&r.hadHost{state["hostReview"]=r.vacancyReview(p)}
  stage=state
 }
 events:=make([]nativeRelayEvent,0,12)
 next:=r.cursor
 if !fromNow&&p.voice&&!p.stageEnded{
  for _,event:=range r.events{
   if event.Cursor<=after||event.stage!=p.stage||event.receivers[p.owner]!=relayVoiceEpoch(p){continue}
   peer:=r.seats[event.owner]
   proof,ok:=allowed[event.owner]
   if !ok||peer==nil||peer.session!=proof.session||relayVoiceEpoch(peer)!=event.attempt||peer.stage!=event.stage||!r.canSpeak(peer){continue}
   if len(events)==12{next=events[len(events)-1].Cursor;break}
   events=append(events,event)
  }
 }
 return map[string]any{"version":1,"ownerId":p.owner,"conversationId":p.room,"attempt":p.attempt,"instance":h.instance,
  "voiceJoined":p.voice&&!p.stageEnded,"spaceJoined":p.space,"stageEnded":p.stageEnded,"voice":voice,"talking":talking,
  "stage":stage,"space":space,"events":events,"next":next,"revision":r.revision},nil
}

func (s *server) nativeRoomRelayFeed(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 room:=r.PathValue("room")
 owner,session,lease,err:=s.nativeRoomRelayAccess(r,room);if err!=nil{return err}
 q:=r.URL.Query()
 attempt,instance:=q.Get("attempt"),q.Get("instance")
 after,e1:=strconv.ParseUint(q.Get("after"),10,53)
 revision,e2:=strconv.ParseUint(q.Get("revision"),10,53)
 fresh:=q.Get("fresh")
 if e1!=nil||e2!=nil||(fresh!=""&&fresh!="1")||!clientIDRE.MatchString(attempt)||!clientIDRE.MatchString(instance){return fail(400,"Invalid live room feed.")}
 seat,notify,err:=s.roomRelay.beginFeed(room,owner,session,attempt,instance,after,revision,time.Now());if err!=nil{return err}
 defer s.roomRelay.endFeed(seat)
 if notify!=nil&&fresh!="1"{
  timer:=time.NewTimer(1700*time.Millisecond);defer timer.Stop()
  select{
  case <-r.Context().Done():return r.Context().Err()
  case <-notify:
  case <-timer.C:
  }
 }
 proofs,err:=s.roomRelay.feedMembers(seat,time.Now());if err!=nil{return err}
 allowed,err:=s.nativeRelayVisibleMembers(r,seat,lease,proofs);if err!=nil{return err}
 body,err:=s.roomRelay.feedProjection(seat,after,fresh=="1",proofs,allowed,time.Now());if err!=nil{return err}
 respond(w,200,body)
 return nil
}
