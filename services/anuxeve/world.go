package main

import (
 "database/sql"
 "errors"
 "math"
 "net/http"
 "time"
)

func (s *server) tree(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 var style string;var messages,stories,friends int
 err=tx.QueryRowContext(ctx,`SELECT a.tree_style,
 (SELECT count(*) FROM messages m JOIN rooms r ON r.id=m.room_id WHERE m.sender_id=a.id AND m.created_at>now()-interval '7 days' AND r.retired_at IS NULL AND m.deleted_at IS NULL AND (m.expires_at IS NULL OR m.expires_at>now())),
 (SELECT count(*) FROM stories s WHERE s.author_id=a.id AND s.expires_at>now()),
 (SELECT count(*) FROM connections c WHERE c.state='accepted' AND (c.low_id=a.id OR c.high_id=a.id) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=c.low_id AND b.blocked=c.high_id) OR (b.blocker=c.high_id AND b.blocked=c.low_id)))
 FROM accounts a WHERE a.id=$1`,owner).Scan(&style,&messages,&stories,&friends)
 if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 stage:=min(5,int(math.Log2(float64(1+min(100,messages)+min(10,stories)*3+min(20,friends)*2))))
 respond(w,200,map[string]any{"ownerId":owner,"treeStyle":style,"stage":stage,"blossoms":min(8,stories),"birds":min(6,friends),"recentMessages":messages,"stories":stories,"friends":friends});return nil
}
type node struct{ID string `json:"id"`;Caption string `json:"caption"`;Background string `json:"background"`;ExpiresAt time.Time `json:"expiresAt"`}
type edge struct{LowID string `json:"lowId"`;HighID string `json:"highId"`}
const storyAllowed=`s.expires_at>now() AND (s.author_id=$1 OR (s.visibility IN ('connections','close') AND (s.visibility='connections' OR EXISTS(SELECT 1 FROM close_friends f WHERE f.owner_id=s.author_id AND f.peer_id=$1)) AND EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND ((c.low_id=$1 AND c.high_id=s.author_id) OR (c.high_id=$1 AND c.low_id=s.author_id))) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=s.author_id) OR (b.blocked=$1 AND b.blocker=s.author_id))))`
func (s *server) storyLinks(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();root:=r.PathValue("story")
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 var author string
 err=tx.QueryRowContext(ctx,"SELECT s.author_id FROM stories s WHERE s.id=$2 AND "+storyAllowed,owner,root).Scan(&author)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Story unavailable.")};if err!=nil{return err}
 // Include only visible, live stories by the same author. The root is always
 // included even if it falls outside the newest 23 items.
 rows,err:=tx.QueryContext(ctx,"SELECT s.id,s.caption,s.background,s.expires_at FROM stories s WHERE s.author_id=$2 AND "+storyAllowed+" ORDER BY (s.id=$3) DESC,s.created_at DESC,s.id LIMIT 24",owner,author,root)
 if err!=nil{return err};nodes:=[]node{};ids:=map[string]bool{}
 for rows.Next(){var n node;if err=rows.Scan(&n.ID,&n.Caption,&n.Background,&n.ExpiresAt);err!=nil{rows.Close();return err};ids[n.ID]=true;nodes=append(nodes,n)};err=rows.Err();rows.Close();if err!=nil{return err}
 links,err:=tx.QueryContext(ctx,"SELECT l.low_id,l.high_id FROM story_links l JOIN stories a ON a.id=l.low_id JOIN stories b ON b.id=l.high_id WHERE a.author_id=$1 AND b.author_id=$1 AND a.expires_at>now() AND b.expires_at>now()",author)
 if err!=nil{return err};edges:=[]edge{}
 for links.Next(){var e edge;if err=links.Scan(&e.LowID,&e.HighID);err!=nil{links.Close();return err};if ids[e.LowID]&&ids[e.HighID]{edges=append(edges,e)}};err=links.Err();links.Close();if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"ownerId":owner,"rootId":root,"authorId":author,"editable":author==owner,"nodes":nodes,"edges":edges});return nil
}
func (s *server) changeStoryLink(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();root:=r.PathValue("story")
 var b struct{TargetID string `json:"targetId"`;Linked bool `json:"linked"`;Expected bool `json:"expected"`}
 if err=decode(w,r,&b);err!=nil{return err};low,high,err:=pair(root,b.TargetID);if err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var count int
 if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM stories WHERE author_id=$1 AND id IN ($2,$3) AND expires_at>now()",owner,low,high).Scan(&count);err!=nil{return err}
 if count!=2{return fail(404,"Choose two of your active stories.")}
 var linked bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM story_links WHERE low_id=$1 AND high_id=$2)",low,high).Scan(&linked);err!=nil{return err}
 if linked!=b.Expected{return fail(409,"Constellation changed. Refresh and retry.")}
 if b.Linked&&!linked{
  for _,id:=range []string{low,high}{
   if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM story_links l JOIN stories a ON a.id=l.low_id JOIN stories b ON b.id=l.high_id WHERE (l.low_id=$1 OR l.high_id=$1) AND a.expires_at>now() AND b.expires_at>now()",id).Scan(&count);err!=nil{return err}
   if count>=3{return fail(409,"Each story can have three active links.")}
  }
  if _,err=tx.ExecContext(ctx,"INSERT INTO story_links(low_id,high_id) VALUES($1,$2)",low,high);err!=nil{return err}
 }else if !b.Linked&&linked{if _,err=tx.ExecContext(ctx,"DELETE FROM story_links WHERE low_id=$1 AND high_id=$2",low,high);err!=nil{return err}}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"rootId":root,"targetId":b.TargetID,"linked":b.Linked});return nil
}
