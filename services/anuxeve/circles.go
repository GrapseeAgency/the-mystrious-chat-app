package main
import(
 "context"
 "database/sql"
 "net/http"
)
type circleState struct{
 OwnerID string `json:"ownerId"`
 Revision int64 `json:"revision"`
 Selected []string `json:"selected"`
 Receipts bool `json:"storyViewReceipts"`
}
func readCircles(ctx context.Context,tx *sql.Tx,owner string)(circleState,error){
 c:=circleState{OwnerID:owner,Selected:[]string{}}
 err:=tx.QueryRowContext(ctx,"SELECT coalesce((SELECT revision FROM circle_revisions WHERE owner_id=$1),0),story_receipts FROM accounts WHERE id=$1",owner).Scan(&c.Revision,&c.Receipts)
 if err!=nil{return c,err}
 rows,err:=tx.QueryContext(ctx,"SELECT f.peer_id FROM close_friends f WHERE f.owner_id=$1 AND EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND ((c.low_id=$1 AND c.high_id=f.peer_id) OR (c.high_id=$1 AND c.low_id=f.peer_id))) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=f.peer_id) OR (b.blocked=$1 AND b.blocker=f.peer_id)) ORDER BY f.peer_id",owner)
 if err!=nil{return c,err};defer rows.Close()
 for rows.Next(){var id string;if err=rows.Scan(&id);err!=nil{return c,err};c.Selected=append(c.Selected,id)}
 return c,rows.Err()
}
func (s *server) circles(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 c,err:=readCircles(ctx,tx,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,c);return nil
}
func (s *server) saveCircles(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var b struct{Revision int64 `json:"revision"`;Selected []string `json:"selected"`;Receipts bool `json:"storyViewReceipts"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Revision<0||len(b.Selected)>100{return fail(400,"Choose up to 100 close friends.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 old,err:=readCircles(ctx,tx,owner);if err!=nil{return err};if old.Revision!=b.Revision{return fail(409,"Circle changed. Refresh and retry.")}
 seen:=map[string]bool{}
 for _,id:=range b.Selected{
  if seen[id]{return fail(400,"Duplicate friend.")};seen[id]=true
  low,high,e:=pair(owner,id);if e!=nil{return e};c,e:=getConnection(ctx,tx,low,high);if e!=nil{return e}
  denied,e:=blocked(ctx,tx,owner,id);if e!=nil{return e};if denied||c.State!="accepted"{return fail(409,"Choose accepted connections only.")}
 }
 if _,err=tx.ExecContext(ctx,"DELETE FROM close_friends WHERE owner_id=$1",owner);err!=nil{return err}
 for _,id:=range b.Selected{if _,err=tx.ExecContext(ctx,"INSERT INTO close_friends(owner_id,peer_id) VALUES($1,$2)",owner,id);err!=nil{return err}}
 if _,err=tx.ExecContext(ctx,"UPDATE accounts SET story_receipts=$2 WHERE id=$1",owner,b.Receipts);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO circle_revisions(owner_id,revision) VALUES($1,$2) ON CONFLICT(owner_id) DO UPDATE SET revision=excluded.revision",owner,b.Revision+1);err!=nil{return err}
 next,err:=readCircles(ctx,tx,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,next);return nil
}
