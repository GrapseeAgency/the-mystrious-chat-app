package main
import(
 "context"
 "database/sql"
 "math"
 "net/http"
 "slices"
)
type circleState struct{
 OwnerID string `json:"ownerId"`
 Revision int64 `json:"revision"`
 Selected []string `json:"selected"`
 Receipts bool `json:"storyViewReceipts"`
 DefaultVisibility string `json:"defaultVisibility"`
}
func readCircles(ctx context.Context,tx *sql.Tx,owner string)(circleState,error){
 c:=circleState{OwnerID:owner,Selected:[]string{}}
 err:=tx.QueryRowContext(ctx,"SELECT coalesce((SELECT revision FROM circle_revisions WHERE owner_id=$1),0),story_receipts,story_default_visibility FROM accounts WHERE id=$1",owner).Scan(&c.Revision,&c.Receipts,&c.DefaultVisibility)
 if err!=nil{return c,err}
 rows,err:=tx.QueryContext(ctx,"SELECT f.peer_id FROM close_friends f WHERE f.owner_id=$1 AND EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND ((c.low_id=$1 AND c.high_id=f.peer_id) OR (c.high_id=$1 AND c.low_id=f.peer_id))) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=f.peer_id) OR (b.blocked=$1 AND b.blocker=f.peer_id)) ORDER BY f.peer_id",owner)
 if err!=nil{return c,err};defer rows.Close()
 for rows.Next(){var id string;if err=rows.Scan(&id);err!=nil{return c,err};c.Selected=append(c.Selected,id)}
 return c,rows.Err()
}
func (s *server) circles(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 c,err:=readCircles(ctx,tx,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};w.Header().Set("Cache-Control","private, no-store");respond(w,200,c);return nil
}
func (s *server) saveCircles(w http.ResponseWriter,r *http.Request)error{return s.updateCircles(w,r,false)}
func (s *server) nativeSaveCircles(w http.ResponseWriter,r *http.Request)error{return s.updateCircles(w,r,true)}
func (s *server) updateCircles(w http.ResponseWriter,r *http.Request,native bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var b struct{Revision *int64 `json:"revision"`;Selected []string `json:"selected"`;Receipts *bool `json:"storyViewReceipts,omitempty"`;DefaultVisibility string `json:"defaultVisibility,omitempty"`;Mode string `json:"mode,omitempty"`;PeerIDs []string `json:"peerIds,omitempty"`; Operation string `json:"operationId,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if native{if b.Revision==nil||b.PeerIDs==nil||!oneOf(b.Mode,"peers","close","private"){return fail(400,"Review the audience and selected friends before saving.")};b.Selected=b.PeerIDs;b.DefaultVisibility=b.Mode;if b.Mode=="peers"{b.DefaultVisibility="connections"}}
 if b.Operation!=""&&(!native||!connectionOperationID.MatchString(b.Operation)||b.Receipts!=nil){return fail(400,"Invalid reviewed Circle operation.")}
 if b.DefaultVisibility!=""&&!oneOf(b.DefaultVisibility,"connections","close","private"){return fail(400,"Invalid default audience.")}
 var revision int64;if b.Revision!=nil{revision=*b.Revision}
 if revision<0||len(b.Selected)>100{return fail(400,"Choose up to 100 close friends.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 old,err:=readCircles(ctx,tx,owner);if err!=nil{return err}
 if b.Operation!=""{
  op,e:=readCircleOperation(ctx,tx,old);if e!=nil{return e}
  if op!=nil&&op.Operation==b.Operation{
   if op.Reviewed!=revision||op.Mode!=b.Mode||!slices.Equal(op.Selected,normalizedCirclePeers(b.Selected)){
    return fail(409,"This Circle operation has different instructions.")
   }
   payload,e:=nativeCirclePayload(ctx,tx,old,"","");if e!=nil{return e}
   if e=tx.Commit();e!=nil{return e};w.Header().Set("Cache-Control","private, no-store");respond(w,200,payload);return nil
  }
 }
 if old.Revision!=revision||old.Revision==math.MaxInt64{return fail(409,"Circle changed. Refresh and retry.")}
 receipts:=old.Receipts;if b.Receipts!=nil{receipts=*b.Receipts};visibility:=old.DefaultVisibility;if b.DefaultVisibility!=""{visibility=b.DefaultVisibility}
 seen:=map[string]bool{}
 for _,id:=range b.Selected{
  if seen[id]{return fail(400,"Duplicate friend.")};seen[id]=true
  low,high,e:=pair(owner,id);if e!=nil{return e};c,e:=getConnection(ctx,tx,low,high);if e!=nil{return e}
  denied,e:=blocked(ctx,tx,owner,id);if e!=nil{return e};if denied||c.State!="accepted"{return fail(409,"Choose accepted connections only.")}
 }
 // Compare the actual rows as well as the authorized projection: stranded
 // legacy grants must be removed, not revived on a later acceptance.
 rows,err:=tx.QueryContext(ctx,"SELECT peer_id FROM close_friends WHERE owner_id=$1",owner);if err!=nil{return err}
 existing:=make(map[string]bool)
 for rows.Next(){var id string;if err=rows.Scan(&id);err!=nil{rows.Close();return err};existing[id]=true}
 err=rows.Err();rows.Close();if err!=nil{return err}
 membershipChanged:=false
 for id:=range existing{if !seen[id]{
  if _,err=tx.ExecContext(ctx,"DELETE FROM close_friends WHERE owner_id=$1 AND peer_id=$2",owner,id);err!=nil{return err}
  membershipChanged=true
 }}
 for _,id:=range b.Selected{if !existing[id]{
  if _,err=tx.ExecContext(ctx,"INSERT INTO close_friends(owner_id,peer_id) VALUES($1,$2)",owner,id);err!=nil{return err}
  membershipChanged=true
 }}
 if receipts!=old.Receipts||visibility!=old.DefaultVisibility{
  if _,err=tx.ExecContext(ctx,"UPDATE accounts SET story_receipts=$2,story_default_visibility=$3 WHERE id=$1",owner,receipts,visibility);err!=nil{return err}
 }
 if _,err=tx.ExecContext(ctx,"INSERT INTO circle_revisions(owner_id,revision) VALUES($1,$2) ON CONFLICT(owner_id) DO UPDATE SET revision=excluded.revision",owner,revision+1);err!=nil{return err}
 // Membership triggers already invalidate the owner; preference-only edits
 // still need an owner event for their new audience/revision.
 if !membershipChanged{if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}}
 if receipts!=old.Receipts{if err=stampWebSettings(ctx,tx,owner,[]string{"storyViewReceipts"});err!=nil{return err}}
 next,err:=readCircles(ctx,tx,owner);if err!=nil{return err}
 if b.Operation!=""{
  op:=circleOperationReceipt{Operation:b.Operation,Reviewed:revision,Revision:next.Revision,Mode:b.Mode,Selected:normalizedCirclePeers(b.Selected)}
  if err=writeCircleOperation(ctx,tx,owner,op);err!=nil{return err}
 }
 var payload any=next;if native{payload,err=nativeCirclePayload(ctx,tx,next,"","");if err!=nil{return err}}
 if err=tx.Commit();err!=nil{return err};w.Header().Set("Cache-Control","private, no-store");respond(w,200,payload);return nil
}

func (s *server) nativeCircles(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 search,after:=r.URL.Query().Get("search"),r.URL.Query().Get("after");if len(search)>256||(after!=""&&!nativeCursorID.MatchString(after)){return fail(400,"Invalid contact page.")}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 c,err:=readCircles(ctx,tx,owner);if err!=nil{return err}
 p,err:=nativeCirclePayload(ctx,tx,c,search,after);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};w.Header().Set("Cache-Control","private, no-store");respond(w,200,p);return nil
}
func nativeCirclePayload(ctx context.Context,tx *sql.Tx,c circleState,search,after string)(map[string]any,error){
 selected:=[]map[string]string{}
 for _,id:=range c.Selected{var name,username string;if err:=tx.QueryRowContext(ctx,"SELECT name,username FROM accounts WHERE id=$1",id).Scan(&name,&username);err!=nil{return nil,err};selected=append(selected,map[string]string{"id":id,"name":name,"username":username})}
 rows,err:=tx.QueryContext(ctx,"SELECT a.id,a.name,a.username FROM connections c JOIN accounts a ON a.id=CASE WHEN c.low_id=$1 THEN c.high_id ELSE c.low_id END WHERE (c.low_id=$1 OR c.high_id=$1) AND c.state='accepted' AND a.id COLLATE \"C\">$2 AND ($3='' OR strpos(lower(a.name),lower($3))>0 OR strpos(a.username,lower($3))>0) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id)) ORDER BY a.id COLLATE \"C\" LIMIT 51",c.OwnerID,after,search)
 if err!=nil{return nil,err};defer rows.Close();candidates:=[]map[string]string{}
 for rows.Next(){var id,name,username string;if err=rows.Scan(&id,&name,&username);err!=nil{return nil,err};candidates=append(candidates,map[string]string{"id":id,"name":name,"username":username})}
 if err=rows.Err();err!=nil{return nil,err};var next any;if len(candidates)>50{candidates=candidates[:50];next=candidates[49]["id"]}
 op,err:=readCircleOperation(ctx,tx,c);if err!=nil{return nil,err}
 payload:=map[string]any{"viewerId":c.OwnerID,"mode":nativeCircleMode(c.DefaultVisibility),"revision":c.Revision,"selected":selected,
  "candidates":candidates,"nextCursor":next,"maxFriends":100,"candidateSearch":search,"candidateAfter":after,"operationVersion":1}
 if op!=nil{payload["operation"]=op}
 return payload,nil
}
