package main

import (
 "database/sql"
 "context"
 "strings"
 "strconv"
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
type starlinkCursor struct{ raw,id string; at time.Time }
func parseStarlinkCursor(raw string)(starlinkCursor,error){
 page:=starlinkCursor{raw:raw,at:time.Unix(0,0).UTC()}
 if raw==""{return page,nil}
 if len(raw)>150{return page,fail(400,"Invalid Starlink page.")}
 stamp,id,ok:=strings.Cut(raw,".")
 us,err:=strconv.ParseInt(stamp,10,64)
 if !ok||err!=nil||us<=0||us>time.Now().AddDate(1,0,0).UnixMicro()||!nativeCursorID.MatchString(id)||strconv.FormatInt(us,10)!=stamp{
  return page,fail(400,"Invalid Starlink page.")
 }
 page.id=id;page.at=time.UnixMicro(us).UTC();return page,nil
}
func readGraph(ctx context.Context,tx *sql.Tx,owner,root,receiptTarget string,page starlinkCursor,native bool)(graphSnapshot,error){
 g:=graphSnapshot{Nodes:[]node{},Edges:[]edge{}}
 err:=tx.QueryRowContext(ctx,"SELECT s.author_id FROM stories s WHERE s.id=$2 AND "+storyAllowed,owner,root).Scan(&g.Author)
 if errors.Is(err,sql.ErrNoRows){return g,fail(404,"Story unavailable.")};if err!=nil{return g,err}
 if page.raw!=""&&g.Author!=owner{return g,fail(404,"Story unavailable.")}
 // The anchor and its currently authorized direct links remain visible on
 // every owner candidate page. Only the other active stories are paged.
 rows,err:=tx.QueryContext(ctx,`WITH neighbors AS (
  SELECT high_id AS id FROM story_links WHERE low_id=$3
  UNION ALL SELECT low_id FROM story_links WHERE high_id=$3
 )
 SELECT s.id,s.caption,s.background,s.expires_at,s.created_at,s.media_type
 FROM stories s LEFT JOIN neighbors n ON n.id=s.id
 WHERE s.author_id=$2 AND `+storyAllowed+`
  AND (NOT $7 OR $1=$2 OR s.id=$3 OR n.id IS NOT NULL)
  AND ($5='' OR s.id=$3 OR n.id IS NOT NULL OR s.created_at<$6 OR (s.created_at=$6 AND s.id>$5))
 ORDER BY (s.id=$3) DESC,(n.id IS NOT NULL) DESC,(s.id=$4) DESC,s.created_at DESC,s.id LIMIT 25`,
  owner,g.Author,root,receiptTarget,page.id,page.at,native)
 if err!=nil{return g,err}
 for rows.Next(){var n node;if err=rows.Scan(&n.ID,&n.Caption,&n.Background,&n.ExpiresAt,&n.CreatedAt,&n.MediaType);err!=nil{rows.Close();return g,err};g.Nodes=append(g.Nodes,n)}
 err=rows.Err();rows.Close();if err!=nil{return g,err}
 g.HasMore=len(g.Nodes)>24;if g.HasMore{g.Nodes=g.Nodes[:24]}
 ids:=make([]string,0,len(g.Nodes));for _,n:=range g.Nodes{ids=append(ids,n.ID)}
 // Query only edges whose endpoints were authorized in the same snapshot.
 links,err:=tx.QueryContext(ctx,"SELECT low_id,high_id FROM story_links WHERE low_id=ANY($1::text[]) AND high_id=ANY($1::text[]) ORDER BY low_id,high_id",ids)
 if err!=nil{return g,err}
 for links.Next(){var e edge;if err=links.Scan(&e.LowID,&e.HighID);err!=nil{links.Close();return g,err};g.Edges=append(g.Edges,e)}
 err=links.Err();links.Close();return g,err
}
func graphPayload(g graphSnapshot,owner,root string,native bool)map[string]any{
 if !native{return map[string]any{"ownerId":owner,"rootId":root,"authorId":g.Author,"editable":owner==g.Author,"nodes":g.Nodes,"edges":g.Edges,"hasMore":g.HasMore}}
 nodes:=[]map[string]any{}
 observedAt:=time.Now()
 displayForMs:=int64(22_000)
 for _,n:=range g.Nodes{
  displayForMs=min(displayForMs,max(int64(0),n.ExpiresAt.Sub(observedAt).Milliseconds()))
  label:=strings.TrimSpace(n.Caption);for utf8.RuneCountInString(label)>40{_,size:=utf8.DecodeLastRuneInString(label);label=label[:len(label)-size]}
  if label==""{label="Story";if n.MediaType!=nil{if strings.HasPrefix(*n.MediaType,"image/"){label="Photo story"}else{label="Video story"}}}
  nodes=append(nodes,map[string]any{"id":n.ID,"label":label,"createdAt":n.CreatedAt})
 }
 return map[string]any{"viewerId":owner,"authorId":g.Author,"storyId":root,"canEdit":owner==g.Author,"nodes":nodes,"edges":g.Edges,"hasMore":g.HasMore,"displayForMs":displayForMs}
}
func (s *server) storyLinks(w http.ResponseWriter,r *http.Request)error{return s.graphRead(w,r,false)}
func (s *server) nativeStoryLinks(w http.ResponseWriter,r *http.Request)error{return s.graphRead(w,r,true)}
func (s *server) graphRead(w http.ResponseWriter,r *http.Request,native bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};if native{if err=nativeIdentity(r,owner,"");err!=nil{return err}}
 ctx:=r.Context();root:=r.PathValue("story");tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var page starlinkCursor
 if native{
  page,err=parseStarlinkCursor(r.URL.Query().Get("candidateCursor"));if err!=nil{return err}
 }else{page.at=time.Unix(0,0).UTC()}
 g,err:=readGraph(ctx,tx,owner,root,"",page,native);if err!=nil{return err}
 payload:=graphPayload(g,owner,root,native)
 if native&&g.Author==owner{
  review,e:=readStarlinkReview(ctx,tx,owner);if e!=nil{return e}
  starlinkReviewPayload(payload,review,root)
  if page.raw!=""{payload["candidateCursor"]=page.raw}
  if g.HasMore&&len(g.Nodes)>0{
   last:=g.Nodes[len(g.Nodes)-1]
   // The normal graph allows at most three neighbors. Defensively avoid
   // suggesting a non-advancing cursor if older data ever exceeds that cap.
   candidate:=last.ID!=root
   for _,e:=range g.Edges{if (e.LowID==root&&e.HighID==last.ID)||(e.HighID==root&&e.LowID==last.ID){candidate=false;break}}
   cursor:=strconv.FormatInt(last.CreatedAt.UnixMicro(),10)+"."+last.ID
   if candidate&&cursor!=page.raw{payload["nextCandidatesCursor"]=cursor}
  }
 }
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","no-store")
 respond(w,200,payload);return nil
}
func (s *server) changeStoryLink(w http.ResponseWriter,r *http.Request)error{return s.graphChange(w,r,false)}
func (s *server) nativeChangeStoryLink(w http.ResponseWriter,r *http.Request)error{return s.graphChange(w,r,true)}
func (s *server) graphChange(w http.ResponseWriter,r *http.Request,native bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();root:=r.PathValue("story")
 if native{if err=nativeIdentity(r,owner,"");err!=nil{return err}}
 var b struct{TargetID string `json:"targetId"`;Linked *bool `json:"linked"`;Expected *bool `json:"expected,omitempty"`;ExpectedLinked *bool `json:"expectedLinked,omitempty"`;Operation string `json:"operationId,omitempty"`;Reviewed string `json:"reviewedRevision,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err};if native{b.Expected=b.ExpectedLinked};if b.Expected==nil||b.Linked==nil{return fail(400,"Link and expected state required.")};low,high,err:=pair(root,b.TargetID);if err!=nil{return err}
 modern:=native&&(b.Operation!=""||b.Reviewed!="")
 if modern&&(!starlinkOperationID.MatchString(b.Operation)||!starlinkReviewRevision.MatchString(b.Reviewed)||!nativeCursorID.MatchString(root)||!nativeCursorID.MatchString(b.TargetID)){
  return fail(400,"Review the current constellation before changing it.")
 }
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 review,err:=readStarlinkReview(ctx,tx,owner);if err!=nil{return err}
 var count int
 if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM stories WHERE author_id=$1 AND id IN ($2,$3) AND expires_at>now()",owner,low,high).Scan(&count);err!=nil{return err}
 if count!=2{return fail(404,"Choose two of your active stories.")}
 var linked bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM story_links WHERE low_id=$1 AND high_id=$2)",low,high).Scan(&linked);err!=nil{return err}
 replay:=modern&&review.Operation==b.Operation
 if replay&&(review.Root!=root||review.Target!=b.TargetID||review.Reviewed!=b.Reviewed||
  review.Expected!=*b.Expected||review.Linked!=*b.Linked||linked!=*b.Linked){return fail(409,"Constellation changed. Refresh and review it.")}
 if modern&&!replay&&(review.Revision!=b.Reviewed||linked!=*b.Expected){return fail(409,"Constellation changed. Refresh and review it.")}
 if !modern&&linked!=*b.Linked&&linked!=*b.Expected{return fail(409,"Constellation changed. Refresh and retry.")}
 if !replay&&*b.Linked&&!linked{
  for _,id:=range []string{low,high}{
   if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM story_links l JOIN stories a ON a.id=l.low_id JOIN stories b ON b.id=l.high_id WHERE (l.low_id=$1 OR l.high_id=$1) AND a.expires_at>now() AND b.expires_at>now()",id).Scan(&count);err!=nil{return err}
   if count>=3{return fail(409,"Each story can have three active links.")}
  }
  if _,err=tx.ExecContext(ctx,"INSERT INTO story_links(low_id,high_id) VALUES($1,$2)",low,high);err!=nil{return err}
 }else if !replay&&!*b.Linked&&linked{if _,err=tx.ExecContext(ctx,"DELETE FROM story_links WHERE low_id=$1 AND high_id=$2",low,high);err!=nil{return err}}
 if !replay{
  next:=starlinkReview{}
  if modern{next=starlinkReview{Operation:b.Operation,Reviewed:b.Reviewed,Root:root,Target:b.TargetID,Expected:*b.Expected,Linked:*b.Linked}}
  review,err=writeStarlinkReview(ctx,tx,owner,next);if err!=nil{return err}
 }
 var payload any=map[string]any{"ownerId":owner,"rootId":root,"targetId":b.TargetID,"linked":*b.Linked}
 // Keep the changed endpoint in this bounded receipt, even if removing
 // its link removes its normal priority in the graph.
 if native{g,e:=readGraph(ctx,tx,owner,root,b.TargetID,starlinkCursor{at:time.Unix(0,0).UTC()},true);if e!=nil{return e};graph:=graphPayload(g,owner,root,true);starlinkReviewPayload(graph,review,root);payload=graph}
 if err=tx.Commit();err!=nil{return err};w.Header().Set("Cache-Control","no-store");respond(w,200,payload);return nil
}
