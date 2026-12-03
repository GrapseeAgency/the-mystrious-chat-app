package main

import (
 "database/sql"
 "context"
 "strings"
 "unicode/utf8"
 "errors"
 "math"
 "net/http"
 "time"
)

func (s *server) tree(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 if named:=r.URL.Query().Get("ownerId");named!=""&&named!=owner{return fail(403,"Account mismatch.")}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var style string;var messages,stories,friends int;var latestStory sql.NullTime;var clock time.Time
 err=tx.QueryRowContext(ctx,`SELECT a.tree_style,
 (SELECT count(*) FROM messages m JOIN rooms r ON r.id=m.room_id WHERE m.sender_id=a.id AND m.created_at>now()-interval '7 days' AND r.retired_at IS NULL AND m.deleted_at IS NULL AND (m.expires_at IS NULL OR m.expires_at>now())),
 activity.story_count,activity.latest_story,now(),
 (SELECT count(*) FROM connections c WHERE c.state='accepted' AND (c.low_id=a.id OR c.high_id=a.id) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=c.low_id AND b.blocked=c.high_id) OR (b.blocker=c.high_id AND b.blocked=c.low_id)))
 FROM accounts a CROSS JOIN LATERAL (SELECT count(*) AS story_count,max(created_at) AS latest_story FROM stories WHERE author_id=a.id AND expires_at>now()) activity WHERE a.id=$1`,owner).Scan(&style,&messages,&stories,&latestStory,&clock,&friends)
 if err!=nil{return err}
 m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err};if m.Premium{var override *string;err=tx.QueryRowContext(ctx,"SELECT (SELECT tree_override FROM profile_expression WHERE account_id=$1)",owner).Scan(&override);if err!=nil{return err};if override!=nil{style=*override}}
 if err=tx.Commit();err!=nil{return err}
 stage:=min(5,int(math.Log2(float64(1+min(100,messages)+min(10,stories)*3+min(20,friends)*2))))
 respond(w,200,map[string]any{"ownerId":owner,"treeStyle":style,"stage":stage,"blossoms":min(8,stories),"birds":min(6,friends),"recentMessages":messages,"stories":stories,"friends":friends,"foliage":treeFoliage(clock,latestStory)});return nil
}
// Foliage is independent of permanent bird count. Fade toward winter over
// a story's day and transmit only the visual state, not the post timestamp.
func treeFoliage(clock time.Time, latest sql.NullTime) int {
 if !latest.Valid { return 35 }
 age:=max(time.Duration(0),clock.Sub(latest.Time))
 // Quantize to small steps so UI updates remain stable between refreshes.
 return max(35,100-5*int(age/(2*time.Hour)))
}

type node struct{ID string `json:"id"`;Caption string `json:"caption"`;Background string `json:"background"`;ExpiresAt time.Time `json:"expiresAt"`;CreatedAt time.Time `json:"createdAt"`;MediaType *string `json:"mediaType,omitempty"`}
type edge struct{LowID string `json:"lowId"`;HighID string `json:"highId"`}
const storyAllowed=`s.expires_at>now() AND (s.author_id=$1 OR (s.visibility IN ('connections','close') AND (s.visibility='connections' OR EXISTS(SELECT 1 FROM close_friends f WHERE f.owner_id=s.author_id AND f.peer_id=$1)) AND EXISTS(SELECT 1 FROM connections c WHERE c.state='accepted' AND ((c.low_id=$1 AND c.high_id=s.author_id) OR (c.high_id=$1 AND c.low_id=s.author_id))) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=s.author_id) OR (b.blocked=$1 AND b.blocker=s.author_id))))`
type graphSnapshot struct{Author string;Nodes []node;Edges []edge;HasMore bool}
func readGraph(ctx context.Context,tx *sql.Tx,owner,root string)(graphSnapshot,error){
 g:=graphSnapshot{Nodes:[]node{},Edges:[]edge{}}
 err:=tx.QueryRowContext(ctx,"SELECT s.author_id FROM stories s WHERE s.id=$2 AND "+storyAllowed,owner,root).Scan(&g.Author)
 if errors.Is(err,sql.ErrNoRows){return g,fail(404,"Story unavailable.")};if err!=nil{return g,err}
 rows,err:=tx.QueryContext(ctx,"SELECT s.id,s.caption,s.background,s.expires_at,s.created_at,s.media_type FROM stories s WHERE s.author_id=$2 AND "+storyAllowed+" ORDER BY (s.id=$3) DESC,s.created_at DESC,s.id LIMIT 25",owner,g.Author,root)
 if err!=nil{return g,err}
 for rows.Next(){var n node;if err=rows.Scan(&n.ID,&n.Caption,&n.Background,&n.ExpiresAt,&n.CreatedAt,&n.MediaType);err!=nil{rows.Close();return g,err};g.Nodes=append(g.Nodes,n)}
 err=rows.Err();rows.Close();if err!=nil{return g,err}
 g.HasMore=len(g.Nodes)>24;if g.HasMore{g.Nodes=g.Nodes[:24]};ids:=map[string]bool{};for _,n:=range g.Nodes{ids[n.ID]=true}
 links,err:=tx.QueryContext(ctx,"SELECT l.low_id,l.high_id FROM story_links l JOIN stories a ON a.id=l.low_id JOIN stories b ON b.id=l.high_id WHERE a.author_id=$1 AND b.author_id=$1 AND a.expires_at>now() AND b.expires_at>now() ORDER BY l.low_id,l.high_id",g.Author)
 if err!=nil{return g,err}
 for links.Next(){var e edge;if err=links.Scan(&e.LowID,&e.HighID);err!=nil{links.Close();return g,err};if ids[e.LowID]&&ids[e.HighID]{g.Edges=append(g.Edges,e)}}
 err=links.Err();links.Close();return g,err
}
func graphPayload(g graphSnapshot,owner,root string,native bool)map[string]any{
 if !native{return map[string]any{"ownerId":owner,"rootId":root,"authorId":g.Author,"editable":owner==g.Author,"nodes":g.Nodes,"edges":g.Edges,"hasMore":g.HasMore}}
 nodes:=[]map[string]any{}
 for _,n:=range g.Nodes{
  label:=strings.TrimSpace(n.Caption);for utf8.RuneCountInString(label)>40{_,size:=utf8.DecodeLastRuneInString(label);label=label[:len(label)-size]}
  if label==""{label="Story";if n.MediaType!=nil{if strings.HasPrefix(*n.MediaType,"image/"){label="Photo story"}else{label="Video story"}}}
  nodes=append(nodes,map[string]any{"id":n.ID,"label":label,"createdAt":n.CreatedAt})
 }
 return map[string]any{"viewerId":owner,"authorId":g.Author,"storyId":root,"canEdit":owner==g.Author,"nodes":nodes,"edges":g.Edges,"hasMore":g.HasMore}
}
func (s *server) storyLinks(w http.ResponseWriter,r *http.Request)error{return s.graphRead(w,r,false)}
func (s *server) nativeStoryLinks(w http.ResponseWriter,r *http.Request)error{return s.graphRead(w,r,true)}
func (s *server) graphRead(w http.ResponseWriter,r *http.Request,native bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};if native{if err=nativeIdentity(r,owner,"");err!=nil{return err}}
 ctx:=r.Context();root:=r.PathValue("story");tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 g,err:=readGraph(ctx,tx,owner,root);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 respond(w,200,graphPayload(g,owner,root,native));return nil
}
func (s *server) changeStoryLink(w http.ResponseWriter,r *http.Request)error{return s.graphChange(w,r,false)}
func (s *server) nativeChangeStoryLink(w http.ResponseWriter,r *http.Request)error{return s.graphChange(w,r,true)}
func (s *server) graphChange(w http.ResponseWriter,r *http.Request,native bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();root:=r.PathValue("story")
 if native{if err=nativeIdentity(r,owner,"");err!=nil{return err}}
 var b struct{TargetID string `json:"targetId"`;Linked *bool `json:"linked"`;Expected *bool `json:"expected,omitempty"`;ExpectedLinked *bool `json:"expectedLinked,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err};if native{b.Expected=b.ExpectedLinked};if b.Expected==nil||b.Linked==nil{return fail(400,"Link and expected state required.")};low,high,err:=pair(root,b.TargetID);if err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var count int
 if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM stories WHERE author_id=$1 AND id IN ($2,$3) AND expires_at>now()",owner,low,high).Scan(&count);err!=nil{return err}
 if count!=2{return fail(404,"Choose two of your active stories.")}
 var linked bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM story_links WHERE low_id=$1 AND high_id=$2)",low,high).Scan(&linked);err!=nil{return err}
 if linked!=*b.Linked&&linked!=*b.Expected{return fail(409,"Constellation changed. Refresh and retry.")}
 if *b.Linked&&!linked{
  for _,id:=range []string{low,high}{
   if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM story_links l JOIN stories a ON a.id=l.low_id JOIN stories b ON b.id=l.high_id WHERE (l.low_id=$1 OR l.high_id=$1) AND a.expires_at>now() AND b.expires_at>now()",id).Scan(&count);err!=nil{return err}
   if count>=3{return fail(409,"Each story can have three active links.")}
  }
  if _,err=tx.ExecContext(ctx,"INSERT INTO story_links(low_id,high_id) VALUES($1,$2)",low,high);err!=nil{return err}
 }else if !*b.Linked&&linked{if _,err=tx.ExecContext(ctx,"DELETE FROM story_links WHERE low_id=$1 AND high_id=$2",low,high);err!=nil{return err}}
 var payload any=map[string]any{"ownerId":owner,"rootId":root,"targetId":b.TargetID,"linked":*b.Linked}
 if native{g,e:=readGraph(ctx,tx,owner,root);if e!=nil{return e};payload=graphPayload(g,owner,root,true)}
 if err=tx.Commit();err!=nil{return err};respond(w,200,payload);return nil
}
