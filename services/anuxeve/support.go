package main

import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode/utf8"
)
type supportTicket struct{
 ID string `json:"id"`; OwnerID string `json:"ownerId"`; Subject string `json:"subject"`; Category string `json:"category"`; State string `json:"state"`; Priority int `json:"priority"`; UpdatedAt time.Time `json:"updatedAt"`
}
type supportMessage struct{
 ID string `json:"id"`; Role string `json:"role"`; Body string `json:"body"`; CreatedAt time.Time `json:"createdAt"`
}
const supportColumns="id,owner_id,subject,category,state,priority,updated_at"
func scanSupport(r interface{Scan(...any)error})(supportTicket,error){var t supportTicket;err:=r.Scan(&t.ID,&t.OwnerID,&t.Subject,&t.Category,&t.State,&t.Priority,&t.UpdatedAt);return t,err}
func supportStaff(ctx context.Context,tx *sql.Tx,actor string)(bool,error){
 var allowed bool;err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM support_staff WHERE account_id=$1 AND enabled)",actor).Scan(&allowed);return allowed,err
}
func supportSnapshot(ctx context.Context,tx *sql.Tx,actor string,staff bool,id string)(map[string]any,error){
 allowed,err:=supportStaff(ctx,tx,actor);if err!=nil{return nil,err};if staff&&!allowed{return nil,fail(403,"Support staff access required.")}
 out:=map[string]any{"ownerId":actor,"canStaff":allowed,"staff":staff,"tickets":[]supportTicket{},"ticket":nil,"messages":[]supportMessage{}}
 if id!=""{
  t,err:=scanSupport(tx.QueryRowContext(ctx,"SELECT "+supportColumns+" FROM support_tickets WHERE id=$1 AND ($2 OR owner_id=$3)",id,staff,actor));if errors.Is(err,sql.ErrNoRows){return nil,fail(404,"Ticket unavailable.")};if err!=nil{return nil,err}
  rows,err:=tx.QueryContext(ctx,"SELECT id,author_role,body,created_at FROM support_messages WHERE ticket_id=$1 ORDER BY created_at,id LIMIT 100",id);if err!=nil{return nil,err};defer rows.Close();messages:=[]supportMessage{}
  for rows.Next(){var m supportMessage;if err=rows.Scan(&m.ID,&m.Role,&m.Body,&m.CreatedAt);err!=nil{return nil,err};messages=append(messages,m)};if err=rows.Err();err!=nil{return nil,err};out["ticket"]=t;out["messages"]=messages;return out,nil
 }
 query:="SELECT "+supportColumns+" FROM support_tickets WHERE owner_id=$1 ORDER BY updated_at DESC,id LIMIT 30";if staff{query="SELECT "+supportColumns+" FROM support_tickets WHERE state='open' AND $1<>'' ORDER BY priority DESC,updated_at,id LIMIT 30"}
 rows,err:=tx.QueryContext(ctx,query,actor);if err!=nil{return nil,err};defer rows.Close();tickets:=[]supportTicket{}
 for rows.Next(){t,e:=scanSupport(rows);if e!=nil{return nil,e};tickets=append(tickets,t)};if err=rows.Err();err!=nil{return nil,err};out["tickets"]=tickets;return out,nil
}
func(s *server) supportRead(w http.ResponseWriter,r *http.Request)error{
 actor,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 out,err:=supportSnapshot(ctx,tx,actor,r.URL.Query().Get("staff")=="1",r.URL.Query().Get("ticketId"));if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,out);return nil
}
type supportInput struct{Action string `json:"action"`; TicketID string `json:"ticketId"`; ClientID string `json:"clientId"`; Subject string `json:"subject"`; Category string `json:"category"`; Body string `json:"body"`; Staff bool `json:"staff"`}
func(s *server) supportWrite(w http.ResponseWriter,r *http.Request)error{
 actor,err:=s.actor(r);if err!=nil{return err};var b supportInput;if err=decode(w,r,&b);err!=nil{return err}
 b.Body=strings.TrimSpace(b.Body);b.Subject=strings.TrimSpace(b.Subject)
 if !oneOf(b.Action,"create","reply","close")||b.Action!="close"&&(len(b.ClientID)<16||len(b.ClientID)>128||b.Body==""||utf8.RuneCountInString(b.Body)>2000){return fail(400,"Invalid support request.")}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{Isolation:sql.LevelSerializable});if err!=nil{return err};defer tx.Rollback()
 var account string;if err=tx.QueryRowContext(ctx,"SELECT id FROM accounts WHERE id=$1 FOR UPDATE",actor).Scan(&account);err!=nil{return err}
 staff,err:=supportStaff(ctx,tx,actor);if err!=nil{return err};if b.Staff&&!staff{return fail(403,"Support staff access required.")}
 id:=b.TicketID;role:="user";if b.Staff{role="staff"}
 if b.Action=="create"{
  if b.Staff||b.Subject==""||utf8.RuneCountInString(b.Subject)>120||!oneOf(b.Category,"help","issue","account","billing"){return fail(400,"Invalid ticket.")}
  var oldSubject,oldCategory,oldBody string
  err=tx.QueryRowContext(ctx,"SELECT t.id,t.subject,t.category,m.body FROM support_tickets t JOIN support_messages m ON m.ticket_id=t.id AND m.author_id=t.owner_id AND m.client_id=t.client_id WHERE t.owner_id=$1 AND t.client_id=$2",actor,b.ClientID).Scan(&id,&oldSubject,&oldCategory,&oldBody)
  if err==nil{if oldSubject!=b.Subject||oldCategory!=b.Category||oldBody!=b.Body{return fail(409,"Request ID already used.")}}else if errors.Is(err,sql.ErrNoRows){
   var n int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM support_tickets WHERE owner_id=$1 AND (state='open' OR created_at>now()-interval '1 day')",actor).Scan(&n);err!=nil{return err};if n>=10{return fail(429,"Too many recent or open tickets.")}
   m,e:=membershipAt(ctx,tx,actor);if e!=nil{return e};priority:=0;if m.Tier=="elite"{priority=1};if m.Tier=="legacy"{priority=2}
   id,err=randomHex(16);if err!=nil{return err}
   if _,err=tx.ExecContext(ctx,"INSERT INTO support_tickets(id,owner_id,client_id,subject,category,priority) VALUES($1,$2,$3,$4,$5,$6)",id,actor,b.ClientID,b.Subject,b.Category,priority);err!=nil{return err}
   mid,e:=randomHex(16);if e!=nil{return e};if _,err=tx.ExecContext(ctx,"INSERT INTO support_messages(id,ticket_id,author_id,author_role,client_id,body) VALUES($1,$2,$3,'user',$4,$5)",mid,id,actor,b.ClientID,b.Body);err!=nil{return err}
  }else{return err}
 }else{
  t,e:=scanSupport(tx.QueryRowContext(ctx,"SELECT "+supportColumns+" FROM support_tickets WHERE id=$1 AND ($2 OR owner_id=$3) FOR UPDATE",id,b.Staff,actor));if errors.Is(e,sql.ErrNoRows){return fail(404,"Ticket unavailable.")};if e!=nil{return e}
  if b.Action=="close"{if _,err=tx.ExecContext(ctx,"UPDATE support_tickets SET state='closed',updated_at=now() WHERE id=$1 AND state='open'",id);err!=nil{return err}}else{
   var previous,oldRole string;err=tx.QueryRowContext(ctx,"SELECT body,author_role FROM support_messages WHERE ticket_id=$1 AND author_id=$2 AND client_id=$3",id,actor,b.ClientID).Scan(&previous,&oldRole)
   if err==nil{if previous!=b.Body||oldRole!=role{return fail(409,"Request ID already used.")}}else if errors.Is(err,sql.ErrNoRows){
    if t.State!="open"{return fail(409,"Ticket closed.")};var n int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM support_messages WHERE ticket_id=$1",id).Scan(&n);err!=nil{return err};if n>=100{return fail(409,"Thread limit reached.")}
    mid,e:=randomHex(16);if e!=nil{return e};if _,err=tx.ExecContext(ctx,"INSERT INTO support_messages(id,ticket_id,author_id,author_role,client_id,body) VALUES($1,$2,$3,$4,$5,$6)",mid,id,actor,role,b.ClientID,b.Body);err!=nil{return err}
    if _,err=tx.ExecContext(ctx,"UPDATE support_tickets SET updated_at=now() WHERE id=$1",id);err!=nil{return err}
   }else{return err}
  }
 }
 out,err:=supportSnapshot(ctx,tx,actor,b.Staff,id);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,out);return nil
}
