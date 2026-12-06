package main

import(
 "context"
 "crypto/sha256"
 "encoding/hex"
 "database/sql"
 "errors"
 "net/http"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
)
type supportTicket struct{
 ID string `json:"id"`; OwnerID string `json:"ownerId"`; Subject string `json:"subject"`; Category string `json:"category"`; State string `json:"state"`; Priority int `json:"priority"`; UpdatedAt time.Time `json:"updatedAt"`; CloseReview string `json:"closeReview,omitempty"`; MembershipLane bool `json:"membershipLane,omitempty"`; LegacyTeamLane bool `json:"legacyTeamLane,omitempty"`
}
type supportMessage struct{
 ID string `json:"id"`; Role string `json:"role"`; Body string `json:"body"`; CreatedAt time.Time `json:"createdAt"`
}
const supportLane = "coalesce((to_jsonb(support_tickets)->>'membership_lane')::boolean,false)"
const supportLegacyLane = "coalesce((to_jsonb(support_tickets)->>'legacy_team_lane')::boolean,false)"
const supportColumns = "id,owner_id,subject,category,state,priority,updated_at," + supportLane + "," + supportLegacyLane
const supportTicketScope = "id=$1 AND ((NOT $2 AND owner_id=$3) OR ($2 AND ($4 OR NOT " + supportLane + ") AND ($5 OR NOT " + supportLegacyLane + ")))"
func scanSupport(r interface{Scan(...any)error})(supportTicket,error){var t supportTicket;err:=r.Scan(&t.ID,&t.OwnerID,&t.Subject,&t.Category,&t.State,&t.Priority,&t.UpdatedAt,&t.MembershipLane,&t.LegacyTeamLane);return t,err}
type supportRole struct{ staff, membership, legacyTeam bool }
func supportStaff(ctx context.Context,tx *sql.Tx,actor string)(supportRole,error){
 var role supportRole
 err:=tx.QueryRowContext(ctx,`SELECT enabled,
  enabled AND coalesce((to_jsonb(support_staff)->>'membership_support')::boolean,false),
  enabled AND coalesce((to_jsonb(support_staff)->>'legacy_team_support')::boolean,false)
  FROM support_staff WHERE account_id=$1`,actor).Scan(&role.staff,&role.membership,&role.legacyTeam)
 if errors.Is(err,sql.ErrNoRows){err=nil}
 return role,err
}
func supportLaneAvailable(ctx context.Context,tx *sql.Tx,lane string)(bool,error){
 field, permission := "membership_lane", "membership_support"
 if lane=="legacy-team" {
  if inStoreReviewContext(ctx){return false,nil}
  field,permission="legacy_team_lane","legacy_team_support"
 }
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM pg_attribute
  WHERE attrelid=to_regclass('support_tickets') AND attname=$1 AND NOT attisdropped)
  AND EXISTS(SELECT 1 FROM support_staff WHERE enabled
   AND coalesce((to_jsonb(support_staff)->>$2)::boolean,false))`,field,permission).Scan(&ready)
 return ready,err
}
// Optional optimistic-concurrency revision, not an authorization token.
// Do not let another ticket, viewer or staff-mode observation confirm it.
func supportCloseReview(t supportTicket,actor string,staff bool) string {
 key:=strings.Join([]string{t.ID,actor,strconv.FormatBool(staff),strconv.FormatInt(t.UpdatedAt.UnixMicro(),10)},"\x00")
 digest:=sha256.Sum256([]byte(key));return "v1."+hex.EncodeToString(digest[:])
}
const supportPageSize=30
const supportThreadMessageLimit=100

type supportPage struct { cursor,key string; at time.Time }
func parseSupportPage(raw string)(supportPage,error){
 page:=supportPage{cursor:raw,at:time.Unix(0,0).UTC()}
 if raw==""{return page,nil}
 if len(raw)>150{return page,fail(400,"Invalid support page.")}
 stamp,key,ok:=strings.Cut(raw,".")
 n,err:=strconv.ParseInt(stamp,10,64)
 if !ok||err!=nil||n<=0||n>time.Now().AddDate(1,0,0).UnixMicro()||strconv.FormatInt(n,10)!=stamp||!nativeCursorID.MatchString(key){return page,fail(400,"Invalid support page.")}
 page.key=key;page.at=time.UnixMicro(n).UTC();return page,nil
}

func supportSnapshot(ctx context.Context,tx *sql.Tx,actor string,staff bool,id string,page supportPage,lane string)(map[string]any,error){
 role,err:=supportStaff(ctx,tx,actor);if err!=nil{return nil,err}
 if (staff&&!role.staff)||(lane=="membership"&&(!staff||!role.membership))||
  (lane=="legacy-team"&&(!staff||!role.legacyTeam)){return nil,fail(403,"Support staff access required.")}
 out:=map[string]any{"ownerId":actor,"canStaff":role.staff,"staff":staff,"messageReceiptVersion":1,"recoveryVersion":1,"tickets":[]supportTicket{},"ticket":nil,"messages":[]supportMessage{}}
 if !staff&&id==""{
  m,e:=membershipAt(ctx,tx,actor);if e!=nil{return nil,e}
  if oneOf(m.Tier,"elite","legacy"){
   ready,e:=supportLaneAvailable(ctx,tx,"membership");if e!=nil{return nil,e}
   if ready{out["membershipSupport"]=true}
  }
  if m.Tier=="legacy"{
   ready,e:=supportLaneAvailable(ctx,tx,"legacy-team");if e!=nil{return nil,e}
   if ready{out["legacyTeamSupport"]=true}
  }
 }
 if id!=""{
  t,err:=scanSupport(tx.QueryRowContext(ctx,"SELECT "+supportColumns+" FROM support_tickets WHERE "+supportTicketScope,id,staff,actor,role.membership,role.legacyTeam));if errors.Is(err,sql.ErrNoRows){return nil,fail(404,"Ticket unavailable.")};if err!=nil{return nil,err}
  if t.State=="open"{t.CloseReview=supportCloseReview(t,actor,staff)}
  if t.LegacyTeamLane&&!staff{
   m,e:=membershipAt(ctx,tx,actor);if e!=nil{return nil,e}
   canReply:=false
   if m.Tier=="legacy"&&t.State=="open"{
    canReply,e=supportLaneAvailable(ctx,tx,"legacy-team");if e!=nil{return nil,e}
   }
   out["legacyTeamCanReply"]=canReply
  }
  rows,err:=tx.QueryContext(ctx,"SELECT id,author_role,body,created_at FROM support_messages WHERE ticket_id=$1 ORDER BY created_at,id LIMIT $2",id,supportThreadMessageLimit);if err!=nil{return nil,err};defer rows.Close();messages:=[]supportMessage{}
  for rows.Next(){var m supportMessage;if err=rows.Scan(&m.ID,&m.Role,&m.Body,&m.CreatedAt);err!=nil{return nil,err};messages=append(messages,m)};if err=rows.Err();err!=nil{return nil,err};out["ticket"]=t;out["messages"]=messages;out["threadMessageLimit"]=supportThreadMessageLimit;return out,nil
 }
 var rows *sql.Rows
 if lane=="membership"{
  ready,e:=supportLaneAvailable(ctx,tx,lane);if e!=nil{return nil,e};if !ready{return out,nil}
  rows,err=tx.QueryContext(ctx,"SELECT "+supportColumns+" FROM support_tickets WHERE state='open' AND membership_lane ORDER BY priority DESC,updated_at,id LIMIT 30")
 }else if lane=="legacy-team"{
  ready,e:=supportLaneAvailable(ctx,tx,lane);if e!=nil{return nil,e};if !ready{return out,nil}
  rows,err=tx.QueryContext(ctx,"SELECT "+supportColumns+" FROM support_tickets WHERE state='open' AND legacy_team_lane ORDER BY updated_at,id LIMIT 30")
 }else if staff{
  rows,err=tx.QueryContext(ctx,"SELECT "+supportColumns+" FROM support_tickets WHERE state='open' AND ($1 OR NOT "+supportLane+") AND ($2 OR NOT "+supportLegacyLane+") ORDER BY priority DESC,updated_at,id LIMIT 30",role.membership,role.legacyTeam)
 }else{
  // Preserve the existing mixed sort and the database timestamp's exact resolution.
  rows,err=tx.QueryContext(ctx,"SELECT "+supportColumns+" FROM support_tickets WHERE owner_id=$1 AND ($2='' OR updated_at<$3 OR (updated_at=$3 AND id>$2)) ORDER BY updated_at DESC,id LIMIT $4",actor,page.key,page.at,supportPageSize+1)
 }
 if err!=nil{return nil,err};defer rows.Close();tickets:=[]supportTicket{}
 for rows.Next(){t,e:=scanSupport(rows);if e!=nil{return nil,e};tickets=append(tickets,t)};if err=rows.Err();err!=nil{return nil,err}
 if !staff{
  if page.cursor!=""{out["pageCursor"]=page.cursor}
  if len(tickets)>supportPageSize{
   tickets=tickets[:supportPageSize];last:=tickets[len(tickets)-1]
   out["nextCursor"]=strconv.FormatInt(last.UpdatedAt.UnixMicro(),10)+"."+last.ID
  }
 }
 out["tickets"]=tickets;return out,nil
}
func(s *server) supportRead(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 actor,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,actor);err!=nil{return err}
 q:=r.URL.Query();staff,id,raw:=q.Get("staff")=="1",q.Get("ticketId"),q.Get("cursor")
 lane:=q.Get("lane")
 if lane!=""&&(!staff||id!=""||!oneOf(lane,"membership","legacy-team")){return fail(400,"Invalid support queue.")}
 if raw!=""&&(staff||id!=""){return fail(400,"Support paging is only available in your request list.")}
 page,err:=parseSupportPage(raw);if err!=nil{return err}
 out,err:=supportSnapshot(ctx,tx,actor,staff,id,page,lane);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};w.Header().Set("Cache-Control","private, no-store");respond(w,200,out);return nil
}
type supportInput struct{Action string `json:"action"`; TicketID string `json:"ticketId"`; ClientID string `json:"clientId"`; Subject string `json:"subject"`; Category string `json:"category"`; Body string `json:"body"`; Staff bool `json:"staff"`; CloseReview *string `json:"closeReview"`; MessageReceiptVersion int `json:"messageReceiptVersion"`; MembershipLane bool `json:"membershipLane"`; LegacyTeamLane bool `json:"legacyTeamLane"`}
func(s *server) supportWrite(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 actor,err:=s.actor(r);if err!=nil{return err};var b supportInput;if err=decode(w,r,&b);err!=nil{return err}
 b.Body=strings.TrimSpace(b.Body);b.Subject=strings.TrimSpace(b.Subject)
 if !oneOf(b.Action,"create","reply","close")||b.Action!="close"&&(len(b.ClientID)<16||len(b.ClientID)>128||b.Body==""||utf8.RuneCountInString(b.Body)>2000){return fail(400,"Invalid support request.")}
 if b.CloseReview!=nil&&(b.Action!="close"||len(*b.CloseReview)!=67||len(b.ClientID)<16||len(b.ClientID)>128){return fail(400,"Invalid support close review.")}
 if b.MembershipLane&&b.LegacyTeamLane||(b.MembershipLane||b.LegacyTeamLane)&&(b.Action!="create"||b.Staff||b.MessageReceiptVersion!=1){
  return fail(400,"Invalid support destination.")
 }
 if b.MessageReceiptVersion!=0&&(b.MessageReceiptVersion!=1||b.Action=="close"){return fail(400,"Invalid support receipt version.")}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{Isolation:sql.LevelSerializable});if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,actor);err!=nil{return err}
 if err=validSession(ctx,tx,r,actor);err!=nil{return err}
 staff,err:=supportStaff(ctx,tx,actor);if err!=nil{return err};if b.Staff&&!staff.staff{return fail(403,"Support staff access required.")}
 id:=b.TicketID;var acceptedMessage string;role:="user";if b.Staff{role="staff"}
 if b.Action=="create"{
  if b.Staff||b.Subject==""||utf8.RuneCountInString(b.Subject)>120||!oneOf(b.Category,"help","issue","account","billing"){return fail(400,"Invalid ticket.")}
  var oldSubject,oldCategory,oldBody string
  var priorLane,priorLegacy bool
  err=tx.QueryRowContext(ctx,"SELECT t.id,t.subject,t.category,m.body,m.id,coalesce((to_jsonb(t)->>'membership_lane')::boolean,false),coalesce((to_jsonb(t)->>'legacy_team_lane')::boolean,false) FROM support_tickets t JOIN support_messages m ON m.ticket_id=t.id AND m.author_id=t.owner_id AND m.client_id=t.client_id WHERE t.owner_id=$1 AND t.client_id=$2",actor,b.ClientID).Scan(&id,&oldSubject,&oldCategory,&oldBody,&acceptedMessage,&priorLane,&priorLegacy)
  if err==nil{if oldSubject!=b.Subject||oldCategory!=b.Category||oldBody!=b.Body||priorLane!=b.MembershipLane||priorLegacy!=b.LegacyTeamLane{return fail(409,"Request ID already used.")}}else if errors.Is(err,sql.ErrNoRows){
   var n int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM support_tickets WHERE owner_id=$1 AND (state='open' OR created_at>now()-interval '1 day')",actor).Scan(&n);err!=nil{return err};if n>=10{return fail(429,"Too many recent or open tickets.")}
   m,e:=membershipAt(ctx,tx,actor);if e!=nil{return e};priority:=0;if m.Tier=="elite"{priority=1};if m.Tier=="legacy"{priority=2}
   id,err=randomHex(16);if err!=nil{return err}
   if b.LegacyTeamLane{
    if m.Tier!="legacy"{return fail(403,"Legacy membership required.")}
    ready,e:=supportLaneAvailable(ctx,tx,"legacy-team");if e!=nil{return e}
    if !ready{return fail(409,"The Legacy team channel is unavailable.")}
    _,err=tx.ExecContext(ctx,"INSERT INTO support_tickets(id,owner_id,client_id,subject,category,priority,legacy_team_lane) VALUES($1,$2,$3,$4,$5,$6,true)",id,actor,b.ClientID,b.Subject,b.Category,priority)
   }else if b.MembershipLane{
    if !oneOf(m.Tier,"elite","legacy"){return fail(403,"Elite membership required.")}
    ready,e:=supportLaneAvailable(ctx,tx,"membership");if e!=nil{return e}
    if !ready{return fail(409,"Membership support is unavailable.")}
    _,err=tx.ExecContext(ctx,"INSERT INTO support_tickets(id,owner_id,client_id,subject,category,priority,membership_lane) VALUES($1,$2,$3,$4,$5,$6,true)",id,actor,b.ClientID,b.Subject,b.Category,priority)
   }else{
    _,err=tx.ExecContext(ctx,"INSERT INTO support_tickets(id,owner_id,client_id,subject,category,priority) VALUES($1,$2,$3,$4,$5,$6)",id,actor,b.ClientID,b.Subject,b.Category,priority)
   }
   if err!=nil{return err}
   mid,e:=randomHex(16);if e!=nil{return e};if _,err=tx.ExecContext(ctx,"INSERT INTO support_messages(id,ticket_id,author_id,author_role,client_id,body) VALUES($1,$2,$3,'user',$4,$5)",mid,id,actor,b.ClientID,b.Body);err!=nil{return err}
   acceptedMessage=mid
  }else{return err}
 }else{
  t,e:=scanSupport(tx.QueryRowContext(ctx,"SELECT "+supportColumns+" FROM support_tickets WHERE "+supportTicketScope+" FOR UPDATE",id,b.Staff,actor,staff.membership,staff.legacyTeam));if errors.Is(e,sql.ErrNoRows){return fail(404,"Ticket unavailable.")};if e!=nil{return e}
  if b.Action=="close"{
   // Older clients may omit the revision. A reviewed native request never
   // falls back to legacy behavior or treats an unrelated close as its own.
   if b.CloseReview!=nil&&(t.State!="open"||*b.CloseReview!=supportCloseReview(t,actor,b.Staff)){return fail(409,"Request changed. Refresh and review before closing.")}
   changed,e:=tx.ExecContext(ctx,"UPDATE support_tickets SET state='closed',updated_at=GREATEST(clock_timestamp(),updated_at+interval '1 microsecond') WHERE id=$1 AND state='open'",id);if e!=nil{return e}
   if b.CloseReview!=nil{n,e:=changed.RowsAffected();if e!=nil{return e};if n!=1{return fail(409,"Request changed. Refresh and review before closing.")} }
  }else{
   var previous,oldRole string;err=tx.QueryRowContext(ctx,"SELECT body,author_role,id FROM support_messages WHERE ticket_id=$1 AND author_id=$2 AND client_id=$3",id,actor,b.ClientID).Scan(&previous,&oldRole,&acceptedMessage)
   if err==nil{if previous!=b.Body||oldRole!=role{return fail(409,"Request ID already used.")}}else if errors.Is(err,sql.ErrNoRows){
    if t.State!="open"{return fail(409,"Ticket closed.")}
    if t.LegacyTeamLane&&!b.Staff{
     m,e:=membershipAt(ctx,tx,actor);if e!=nil{return e}
     if m.Tier!="legacy"||inStoreReviewContext(ctx){return fail(403,"A current Legacy membership is required to reply here.")}
     ready,e:=supportLaneAvailable(ctx,tx,"legacy-team");if e!=nil{return e}
     if !ready{return fail(409,"The Legacy team channel is unavailable.")}
    }
    var n int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM support_messages WHERE ticket_id=$1",id).Scan(&n);err!=nil{return err};if n>=supportThreadMessageLimit{return fail(409,"Thread limit reached.")}
    mid,e:=randomHex(16);if e!=nil{return e};if _,err=tx.ExecContext(ctx,"INSERT INTO support_messages(id,ticket_id,author_id,author_role,client_id,body) VALUES($1,$2,$3,$4,$5,$6)",mid,id,actor,role,b.ClientID,b.Body);err!=nil{return err}
    acceptedMessage=mid
    if _,err=tx.ExecContext(ctx,"UPDATE support_tickets SET updated_at=GREATEST(clock_timestamp(),updated_at+interval '1 microsecond') WHERE id=$1",id);err!=nil{return err}
   }else{return err}
  }
 }
 out,err:=supportSnapshot(ctx,tx,actor,b.Staff,id,supportPage{},"");if err!=nil{return err}
 if b.MessageReceiptVersion==1{
  if acceptedMessage==""{return errors.New("missing accepted support message")}
  // Only the actor who supplied this ID receives the receipt; ordinary
  // snapshots never expose stored client identifiers.
  out["acceptedMessageId"]=acceptedMessage;out["messageClientId"]=b.ClientID
 }
 if b.CloseReview!=nil{out["closedFromReview"]=*b.CloseReview;out["closeClientId"]=b.ClientID}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");respond(w,200,out);return nil
}


type supportOperation struct {
 Action string `json:"action"`
 ClientID string `json:"clientId"`
 TicketID string `json:"ticketId"`
}

// Read-only exact operation check. A missing row in this snapshot never
// means the prior request cannot still commit. The opaque ID is in the body,
// not the URL, and neither the referenced message nor subject is returned.
func (s *server) supportOperationReceipt(w http.ResponseWriter,r *http.Request) error {
 actor,err:=s.actor(r);if err!=nil{return err}
 var b supportOperation;if err=decode(w,r,&b);err!=nil{return err}
 if !oneOf(b.Action,"create","reply")||len(b.ClientID)!=36||!nativeCursorID.MatchString(b.ClientID)||
  b.Action=="create"&&b.TicketID!=""||b.Action=="reply"&&(len(b.TicketID)!=32||!nativeCursorID.MatchString(b.TicketID)){
  return fail(400,"Invalid support receipt query.")
 }
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,actor);err!=nil{return err}
 var ticket,message string
 if b.Action=="create" {
  err=tx.QueryRowContext(ctx,`SELECT t.id,m.id FROM support_tickets t JOIN support_messages m ON m.ticket_id=t.id
   WHERE t.owner_id=$1 AND t.client_id=$2 AND m.author_id=$1 AND m.author_role='user' AND m.client_id=$2`,actor,b.ClientID).Scan(&ticket,&message)
 } else {
  err=tx.QueryRowContext(ctx,`SELECT t.id,m.id FROM support_tickets t JOIN support_messages m ON m.ticket_id=t.id
   WHERE t.owner_id=$1 AND m.author_id=$1 AND m.author_role='user' AND t.id=$2 AND m.client_id=$3 AND t.client_id<>$3`,actor,b.TicketID,b.ClientID).Scan(&ticket,&message)
 }
 state:="accepted"
 if errors.Is(err,sql.ErrNoRows){state="notObserved"}else if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 out:=map[string]any{"version":1,"ownerId":actor,"action":b.Action,"clientId":b.ClientID,"requestTicketId":b.TicketID,"state":state}
 if state=="accepted"{out["ticketId"]=ticket;out["messageId"]=message}
 w.Header().Set("Cache-Control","private, no-store");respond(w,200,out);return nil
}
