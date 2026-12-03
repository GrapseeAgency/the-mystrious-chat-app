package main

import(
 "database/sql"
 "errors"
 "math"
 "net/http"
)

// Only the receiving account chooses priority contacts. An override is
// tied to the current accepted relationship, not just a peer identifier.
func(s *server) nativePriorityContact(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r)
 if err!=nil{return err}
 peer,ctx:=r.PathValue("peer"),r.Context()
 if !nativeCursorID.MatchString(peer)||peer==owner{return fail(400,"Choose another contact.")}
 low,high,err:=pair(owner,peer)
 if err!=nil{return err}
 write:=r.Method==http.MethodPatch
 var opts *sql.TxOptions
 if !write{opts=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}}
 tx,err:=s.db.BeginTx(ctx,opts)
 if err!=nil{return err}
 defer tx.Rollback()
 if write{if err=lockAccounts(ctx,tx,low,high);err!=nil{return err}}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 relation,err:=getConnection(ctx,tx,low,high)
 if err!=nil{return err}
 denied,err:=blocked(ctx,tx,owner,peer)
 if err!=nil{return err}
 eligible:=!denied&&relation.State=="accepted"
 var enabled bool
 var revision,boundRevision int64
 err=tx.QueryRowContext(ctx,`SELECT enabled,revision,connection_revision FROM native_priority_contacts WHERE account_id=$1 AND peer_id=$2`,owner,peer).
 Scan(&enabled,&revision,&boundRevision)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
 enabled=enabled&&eligible&&boundRevision==relation.Revision
 if write{
  var b struct{Owner string `json:"userId"`;Enabled *bool `json:"enabled"`;Expected *int64 `json:"expectedRevision"`}
  if err=decode(w,r,&b);err!=nil{return err}
  if b.Owner!=owner{return fail(403,"Account mismatch.")}
  if b.Enabled==nil||b.Expected==nil||*b.Expected<0{return fail(400,"Choose a priority state and its current revision.")}
  if *b.Enabled&&!eligible{return fail(403,"Only active connections can be priority contacts.")}
  if *b.Enabled!=enabled{
   if *b.Expected!=revision||revision>=math.MaxInt64-1{return fail(409,"The priority setting changed. Refresh and retry.")}
   revision++
   enabled=*b.Enabled
   if _,err=tx.ExecContext(ctx,`INSERT INTO native_priority_contacts(account_id,peer_id,enabled,revision,connection_revision)
    VALUES($1,$2,$3,$4,$5) ON CONFLICT(account_id,peer_id) DO UPDATE
    SET enabled=excluded.enabled,revision=excluded.revision,connection_revision=excluded.connection_revision`,
    owner,peer,enabled,revision,relation.Revision);err!=nil{return err}
   if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
  }
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"priorityVersion":1,"userId":owner,"peerId":peer,"revision":revision,
  "eligible":eligible,"enabled":enabled})
 return nil
}
