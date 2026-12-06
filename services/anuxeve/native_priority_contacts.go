package main

import(
 "database/sql"
 "errors"
 "math"
 "net/http"
 "strings"
 "unicode/utf8"
)

// Only the receiving account chooses priority contacts. An override is
// tied to the current accepted relationship, not just a peer identifier.
func(s *server) nativePriorityContact(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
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
 var storedEnabled bool
 var revision,boundRevision int64
 err=tx.QueryRowContext(ctx,`SELECT enabled,revision,connection_revision FROM native_priority_contacts WHERE account_id=$1 AND peer_id=$2`,owner,peer).
 Scan(&storedEnabled,&revision,&boundRevision)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return err}
 enabled:=storedEnabled&&eligible&&boundRevision==relation.Revision
 operation,err:=readPriorityOperation(ctx,tx,owner,peer,eligible,enabled,revision,relation.Revision)
 if err!=nil{return err}
 if write{
  var b struct{Owner string `json:"userId"`;Enabled *bool `json:"enabled"`;Expected *int64 `json:"expectedRevision"`;Connection *int64 `json:"expectedConnectionRevision"`; Operation string `json:"operationId,omitempty"`; Cancel bool `json:"cancel,omitempty"`}
  if err=decode(w,r,&b);err!=nil{return err}
  if b.Owner!=owner{return fail(403,"Account mismatch.")}
  if b.Enabled==nil||b.Expected==nil||*b.Expected<0{return fail(400,"Choose a priority state and its current revision.")}
  if b.Cancel&&b.Operation==""{return fail(400,"Choose an exact priority operation to cancel.")}
  if *b.Enabled&&!eligible{return fail(403,"Only active connections can be priority contacts.")}
  if *b.Enabled&&b.Connection==nil{return fail(400,"Refresh the connection before giving it priority.")}
  if b.Connection!=nil&&(!eligible||*b.Connection<=0||*b.Connection!=relation.Revision){
   return fail(409,"The connection changed. Refresh and review before updating priority.")
  }
  if b.Operation!="" {
   if !priorityOperationID.MatchString(b.Operation)||b.Connection==nil {
    return fail(400,"Choose a reviewed connection and an operation identity.")
   }
   if operation!=nil&&operation.Operation==b.Operation {
    if operation.Expected!=*b.Expected||operation.desire()!=*b.Enabled||operation.ConnectionRevision!=*b.Connection {
     return fail(409,"This priority operation has different instructions.")
    }
    if err=tx.Commit();err!=nil{return err}
    respond(w,200,nativePriorityContactReceipt(owner,peer,revision,relation.Revision,eligible,enabled,operation))
    return nil
   }
   if *b.Expected!=revision{return fail(409,"The priority setting changed. Refresh and review.")}
  }else if *b.Expected!=revision {
   // The previous revision's same-state retry can read the current state,
   // but never consumes another revision or rewrites its authorization time.
   if *b.Enabled!=enabled||revision<=0||*b.Expected!=revision-1 {
    return fail(409,"The priority setting changed. Refresh and retry.")
   }
   if err=tx.Commit();err!=nil{return err}
   respond(w,200,nativePriorityContactReceipt(owner,peer,revision,relation.Revision,eligible,enabled,operation))
   return nil
  }
  if !eligible&&!storedEnabled {
   // A disconnected peer has no live grant to revoke. Do not create
   // preference rows for arbitrary accounts from a legacy "off" request.
   if err=tx.Commit();err!=nil{return err}
   respond(w,200,nativePriorityContactReceipt(owner,peer,revision,relation.Revision,false,false,nil))
   return nil
  }
  if revision>=math.MaxInt64-1{return fail(409,"This priority revision cannot be advanced.")}
  if b.Cancel {
   revision++
   // Invalidate the delayed reviewed write without altering effective
   // priority, its relationship binding or the original enabled timestamp.
   if _,err=tx.ExecContext(ctx,`INSERT INTO native_priority_contacts(account_id,peer_id,enabled,revision,connection_revision)
    VALUES($1,$2,false,$3,$4) ON CONFLICT(account_id,peer_id) DO UPDATE SET revision=excluded.revision`,
    owner,peer,revision,relation.Revision);err!=nil{return err}
   operation=&priorityOperationReceipt{Operation:b.Operation,Expected:*b.Expected,Revision:revision,
    ConnectionRevision:*b.Connection,Enabled:enabled,Requested:b.Enabled,Cancelled:true}
   if err=writePriorityOperation(ctx,tx,owner,peer,*operation);err!=nil{return err}
   if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
   if err=tx.Commit();err!=nil{return err}
   respond(w,200,nativePriorityContactReceipt(owner,peer,revision,relation.Revision,eligible,enabled,operation))
   return nil
  }
  var stamped bool
  if *b.Enabled||storedEnabled{
   if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM pg_attribute
      WHERE attrelid=to_regclass('native_priority_contacts') AND attname='enabled_since'
      AND attnum>0 AND NOT attisdropped)`).Scan(&stamped);err!=nil{return err}
   // Removal must still work on an older database. A new exception cannot
   // be confirmed there because we cannot prove when it was granted.
   if *b.Enabled&&!stamped{return fail(503,"Priority Contacts cannot be enabled right now. Try again later.")}
  }
  // An explicit choice consumes the reviewed revision even if the value
  // already matches. Otherwise a delayed opposite edit of that same
  // revision could undo the newer choice after its success receipt.
  revision++
  enabled=*b.Enabled
  statement := `INSERT INTO native_priority_contacts(account_id,peer_id,enabled,revision,connection_revision)
   VALUES($1,$2,$3,$4,$5) ON CONFLICT(account_id,peer_id) DO UPDATE
   SET enabled=excluded.enabled,revision=excluded.revision,connection_revision=excluded.connection_revision`
  if stamped {
   statement = `INSERT INTO native_priority_contacts(account_id,peer_id,enabled,revision,connection_revision,enabled_since)
    VALUES($1,$2,$3,$4,$5,CASE WHEN $3 THEN clock_timestamp() ELSE NULL END) ON CONFLICT(account_id,peer_id) DO UPDATE
    SET enabled=excluded.enabled,revision=excluded.revision,connection_revision=excluded.connection_revision,
     enabled_since=CASE WHEN excluded.enabled AND native_priority_contacts.enabled
      AND native_priority_contacts.connection_revision=excluded.connection_revision
      THEN coalesce(native_priority_contacts.enabled_since,excluded.enabled_since) ELSE excluded.enabled_since END`
  }
  if _,err=tx.ExecContext(ctx,statement,owner,peer,enabled,revision,relation.Revision);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
  operation=nil
  if b.Operation!="" {
   operation=&priorityOperationReceipt{Operation:b.Operation,Expected:*b.Expected,Revision:revision,ConnectionRevision:*b.Connection,Enabled:enabled}
   if err=writePriorityOperation(ctx,tx,owner,peer,*operation);err!=nil{return err}
  }
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,nativePriorityContactReceipt(owner,peer,revision,relation.Revision,eligible,enabled,operation))
 return nil
}

func nativePriorityContactReceipt(owner,peer string,revision,connection int64,eligible,enabled bool,operation *priorityOperationReceipt)map[string]any{
 out:=map[string]any{"priorityVersion":1,"priorityOperationVersion":1,"priorityRecoveryVersion":1,"userId":owner,"peerId":peer,"revision":revision,"eligible":eligible,"enabled":enabled}
 if eligible{out["connectionRevision"]=connection}
 if operation!=nil{out["operation"]=operation}
 return out
}

type nativePriorityListEntry struct {
 PeerID string `json:"peerId"`
 Name string `json:"name"`
 Username string `json:"username"`
 Revision int64 `json:"revision"`
 ConnectionRevision int64 `json:"connectionRevision"`
}

func(s *server) nativePriorityContacts(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 after:=r.URL.Query().Get("after")
 search:=r.URL.Query().Get("q")
 if len(search)>256||!utf8.ValidString(search)||strings.ContainsRune(search,0){return fail(400,"Search is too long or invalid.")}
 match:=strings.TrimSpace(search)
 mode:=r.URL.Query().Get("view")
 if mode!=""&&mode!="available"{return fail(400,"Invalid priority contacts view.")}
 available:=mode=="available"
 if after!=""&&!nativeCursorID.MatchString(after){return fail(400,"Invalid priority contact page.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 const pageSize=30
 const matchContact=` AND ($4::text='' OR
  (left($4,1) <> '@' AND strpos(lower(a.name),lower($4))>0)
  OR (length(ltrim($4,'@'))>0 AND strpos(lower(a.username),lower(ltrim($4,'@')))>0))`
 query:=`SELECT p.peer_id,a.name,a.username,p.revision,p.connection_revision
  FROM native_priority_contacts p JOIN accounts a ON a.id=p.peer_id
  WHERE p.account_id=$1 AND p.enabled AND ($2='' OR p.peer_id>$2)
   AND EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND c.revision=p.connection_revision
    AND ((c.low_id=$1 AND c.high_id=p.peer_id) OR (c.high_id=$1 AND c.low_id=p.peer_id)))
   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=p.peer_id)
    OR (b.blocked=$1 AND b.blocker=p.peer_id))
  `+matchContact+` ORDER BY p.peer_id LIMIT $3`
 if available{
  // Return only current accepted contacts, carrying the exact state reviewed
  // by the owner. Never include blocked, pending or already-priority accounts.
  query=`WITH peers AS (
   SELECT CASE WHEN low_id=$1 THEN high_id ELSE low_id END AS peer_id,revision
   FROM connections WHERE state='accepted' AND (low_id=$1 OR high_id=$1)
  )
  SELECT c.peer_id,a.name,a.username,coalesce(p.revision,0),c.revision
  FROM peers c JOIN accounts a ON a.id=c.peer_id
  LEFT JOIN native_priority_contacts p ON p.account_id=$1 AND p.peer_id=c.peer_id
  WHERE ($2='' OR c.peer_id>$2) AND NOT coalesce(p.enabled AND p.connection_revision=c.revision,false)
   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=c.peer_id)
    OR (b.blocked=$1 AND b.blocker=c.peer_id))
  `+matchContact+` ORDER BY c.peer_id LIMIT $3`
 }
 rows,err:=tx.QueryContext(ctx,query,owner,after,pageSize+1,match)
 if err!=nil{return err};defer rows.Close()
 entries:=make([]nativePriorityListEntry,0,pageSize+1)
 for rows.Next(){
  var item nativePriorityListEntry
  if err=rows.Scan(&item.PeerID,&item.Name,&item.Username,&item.Revision,&item.ConnectionRevision);err!=nil{return err}
  entries=append(entries,item)
 }
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 var next any
 if len(entries)>pageSize{entries=entries[:pageSize];next=entries[len(entries)-1].PeerID}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"priorityVersion":1,"priorityOperationVersion":1,"priorityRecoveryVersion":1,"userId":owner,"after":after,"search":search,"entries":entries,"next":next,"available":available})
 return nil
}
