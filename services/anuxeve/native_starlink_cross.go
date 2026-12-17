package main

import (
	"context"
	"crypto/hmac"
	"database/sql"
	"encoding/base64"
	"encoding/json"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

const crossStarlinkPageSize = 24
const crossStarlinkPendingLimit = 8

func crossStarlinkUnavailable() error { return fail(http.StatusNotFound, "Shared constellation unavailable.") }

func crossStarlinkReady(ctx context.Context, tx *sql.Tx) (bool, error) {
	var ready bool
	err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_story_cross_links') IS NOT NULL AND "+
        "to_regprocedure('anuxeve_account_erasure_in_progress(text)') IS NOT NULL").Scan(&ready)
	return ready, err
}

// The aliases and SQL expressions below are internal constants, never request
// data. Reuse the exact Story audience predicate instead of granting access
// through an edge. A cross edge also requires reciprocal author access.
func crossStoryAllowed(alias, viewer string) string {
	return strings.NewReplacer("s.", alias+".", "$1", viewer).Replace(storyAllowed)
}

func crossStoryMedia(alias string) string {
	return "(" + alias + ".media_type IS NULL OR " + alias + ".media_type IN ('image/jpeg','image/png','image/webp','video/mp4'))"
}

func crossEffective(left, right string) string {
	return left + ".author_id<>" + right + ".author_id AND (" +
		crossStoryAllowed(left, right+".author_id") + ") AND (" +
		crossStoryAllowed(right, left+".author_id") + ") AND " +
		left + ".expires_at>clock_timestamp() AND " + right + ".expires_at>clock_timestamp() AND " +
		"NOT anuxeve_account_erasure_in_progress(" + left + ".author_id) AND " +
		"NOT anuxeve_account_erasure_in_progress(" + right + ".author_id) AND " +
		crossStoryMedia(left) + " AND " + crossStoryMedia(right)
}

func crossAudience(left, right string) string {
	return crossEffective(left, right) + " AND (" + crossStoryAllowed(left, "$1") +
		") AND (" + crossStoryAllowed(right, "$1") + ")"
}

type crossStarlinkNode struct {
	ID          string    `json:"id"`
	AuthorID    string    `json:"authorId"`
	AuthorName  string    `json:"authorName"`
	AuthorColor *string   `json:"authorColor"`
	Label       string    `json:"label"`
	ExpiresAt   time.Time `json:"expiresAt"`
	Revision    int64     `json:"revision"`
	State       string    `json:"state"`
	createdAt   time.Time
}

const crossStarlinkNodeColumns = "s.id,s.author_id,a.name,a.color,s.caption,s.media_type,s.expires_at,s.created_at"

func readCrossStarlinkNode(rows *sql.Rows) (crossStarlinkNode, error) {
	var n crossStarlinkNode
	var media *string
	err := rows.Scan(&n.ID, &n.AuthorID, &n.AuthorName, &n.AuthorColor, &n.Label, &media, &n.ExpiresAt, &n.createdAt, &n.Revision, &n.State)
	n.Label = strings.TrimSpace(n.Label)
	for utf8.RuneCountInString(n.Label) > 40 {
		_, size := utf8.DecodeLastRuneInString(n.Label)
		n.Label = n.Label[:len(n.Label)-size]
	}
	if n.Label == "" {
		n.Label = "Story"
		if media != nil && strings.HasPrefix(*media, "image/") { n.Label = "Photo story" }
		if media != nil && *media == "video/mp4" { n.Label = "Video story" }
	}
	return n, err
}

type crossStarlinkCursor struct {
	ID string `json:"i"`
	At int64 `json:"a"`
	Until int64 `json:"u"`
}

func (s *server) signCrossStarlinkPage(r *http.Request, viewer, root, author, body string) string {
	return s.digest("native-story-cross-candidate-v1", viewer, hashToken(bearer(r)), root, author, body)
}

func (s *server) readCrossStarlinkPage(r *http.Request, viewer, root, author, cursor string) (crossStarlinkCursor, error) {
	var page crossStarlinkCursor
	if cursor == "" { return page, nil }
	if len(cursor)>512 { return page, fail(http.StatusBadRequest,"Invalid constellation page.") }
	body, sig, ok := strings.Cut(cursor, ".")
	if !ok || !hmac.Equal([]byte(sig), []byte(s.signCrossStarlinkPage(r,viewer,root,author,body))) {
		return page, fail(http.StatusBadRequest,"Invalid constellation page.")
	}
	data,err:=base64.RawURLEncoding.DecodeString(body)
	if err!=nil || json.Unmarshal(data,&page)!=nil || !nativeCursorID.MatchString(page.ID) || page.At<=0 {
		return page, fail(http.StatusBadRequest,"Invalid constellation page.")
	}
	if page.Until<=time.Now().Unix(){ return page, fail(http.StatusGone,"Constellation page expired. Reopen the story.") }
	return page,nil
}

func (s *server) nativeCrossStarlinkList(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	viewer,err:=s.actor(r);if err!=nil{return err}
	if err=nativeIdentity(r,viewer,"");err!=nil{return err}
	root,author,after:=r.PathValue("story"),r.URL.Query().Get("authorId"),r.URL.Query().Get("after")
	if !nativeCursorID.MatchString(root)||!nativeCursorID.MatchString(author){return crossStarlinkUnavailable()}
	manage:=viewer==author
	if after!=""&&!manage{return crossStarlinkUnavailable()}
	page,err:=s.readCrossStarlinkPage(r,viewer,root,author,after);if err!=nil{return err}
	ctx,cancel:=context.WithTimeout(r.Context(),4*time.Second);defer cancel()
	tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
	if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
	ready,err:=crossStarlinkReady(ctx,tx);if err!=nil{return err};if !ready{return crossStarlinkUnavailable()}
	var expires time.Time
	err=tx.QueryRowContext(ctx,"SELECT s.expires_at FROM stories s WHERE s.id=$2 AND s.author_id=$3 AND "+storyAllowed+" AND "+crossStoryMedia("s"),viewer,root,author).Scan(&expires)
	if errors.Is(err,sql.ErrNoRows){return crossStarlinkUnavailable()};if err!=nil{return err}

	links,requests,candidates:=[]crossStarlinkNode{},[]crossStarlinkNode{},[]crossStarlinkNode{}
	children,err:=tx.QueryContext(ctx,`SELECT `+crossStarlinkNodeColumns+`,l.revision,
	 CASE WHEN l.state='active' THEN 'linked' WHEN l.proposer_id=$1 THEN 'outgoing' ELSE 'incoming' END
	 FROM stories src JOIN native_story_cross_links l ON
	  (l.low_id=src.id AND l.low_author_id=src.author_id) OR (l.high_id=src.id AND l.high_author_id=src.author_id)
	 JOIN stories s ON s.id=CASE WHEN l.low_id=src.id THEN l.high_id ELSE l.low_id END
	  AND s.author_id=CASE WHEN l.low_id=src.id THEN l.high_author_id ELSE l.low_author_id END
	 JOIN accounts a ON a.id=s.author_id
	 WHERE src.id=$2 AND src.author_id=$3 AND (l.state='active' OR ($4 AND l.state='pending'))
	 AND `+crossAudience("src","s")+`
	 ORDER BY (l.state='active') DESC,s.created_at DESC,s.id COLLATE "C" LIMIT 12`,viewer,root,author,manage)
	if err!=nil{return err}
	for children.Next(){
		n,e:=readCrossStarlinkNode(children);if e!=nil{children.Close();return e}
		if n.State=="linked"{links=append(links,n)}else{requests=append(requests,n)}
		if n.ExpiresAt.Before(expires){expires=n.ExpiresAt}
	}
	children.Close();if err=children.Err();err!=nil{return err}
	var next any
	if manage {
		rows,e:=tx.QueryContext(ctx,`SELECT `+crossStarlinkNodeColumns+`,0::bigint,'candidate'
		 FROM stories src JOIN connections peer ON peer.state='accepted'
		  AND (peer.low_id=src.author_id OR peer.high_id=src.author_id)
		 JOIN stories s ON s.author_id=CASE WHEN peer.low_id=src.author_id THEN peer.high_id ELSE peer.low_id END
		 JOIN accounts a ON a.id=s.author_id
		 WHERE src.id=$2 AND src.author_id=$1
		 AND `+crossEffective("src","s")+`
		 AND NOT EXISTS(SELECT 1 FROM native_story_cross_links l WHERE
		   (l.low_id=src.id AND l.high_id=s.id) OR (l.high_id=src.id AND l.low_id=s.id))
		 AND ($3='' OR s.created_at<$4 OR (s.created_at=$4 AND s.id COLLATE "C">$3))
		 ORDER BY s.created_at DESC,s.id COLLATE "C" LIMIT 25`,viewer,root,page.ID,time.UnixMicro(page.At).UTC())
		if e!=nil{return e}
		for rows.Next(){
			n,e:=readCrossStarlinkNode(rows);if e!=nil{rows.Close();return e};candidates=append(candidates,n)
		}
		rows.Close();if e=rows.Err();e!=nil{return e}
		if len(candidates)>crossStarlinkPageSize{
			candidates=candidates[:crossStarlinkPageSize]
			last:=candidates[len(candidates)-1]
			data,e:=json.Marshal(crossStarlinkCursor{ID:last.ID,At:last.createdAt.UnixMicro(),Until:time.Now().Add(5*time.Minute).Unix()})
			if e!=nil{return e}
			body:=base64.RawURLEncoding.EncodeToString(data)
			next=body+"."+s.signCrossStarlinkPage(r,viewer,root,author,body)
		}
		for _,row:=range candidates{if row.ExpiresAt.Before(expires){expires=row.ExpiresAt}}
	}
	if err=tx.Commit();err!=nil{return err}
	valid:=min(int64(15_000),time.Until(expires).Milliseconds())
	if valid<=0{return crossStarlinkUnavailable()}
	respond(w,http.StatusOK,map[string]any{
		"version":1,"viewerId":viewer,"storyId":root,"authorId":author,"canManage":manage,
		"links":links,"requests":requests,"candidates":candidates,"nextCursor":next,"displayForMs":valid,
	})
	return nil
}

type crossStarlinkConsent struct {
	Proposer, State, Actor, Operation, Action string
	Revision int64
}

// Each exact pair can be offered once during the lives of these two Story
// IDs. A declined/revoked request cannot be revived by replay or another
// offer. The other owner, not the proposer, can provide the second approval.
func crossStarlinkTransition(row *crossStarlinkConsent, actor, action, operation string, expected int64) (string,bool) {
	if row==nil {
		if action=="offer"&&expected==0{return "pending",false}
		return "",false
	}
	if row.Operation==operation {
		if row.Actor==actor&&row.Action==action&&row.Revision==expected+1{return row.State,true}
		return "",false
	}
	if row.Revision!=expected{return "",false}
	if action=="accept"&&row.State=="pending"&&actor!=row.Proposer{return "active",false}
	if action=="revoke"&&(row.State=="pending"||row.State=="active"){return "revoked",false}
	return "",false
}

func crossStoredPair(ctx context.Context,tx *sql.Tx,low,high,lowAuthor,highAuthor string)(*crossStarlinkConsent,error){
	var row crossStarlinkConsent
	err:=tx.QueryRowContext(ctx,`SELECT proposer_id,state,last_actor,last_operation,last_action,revision
	 FROM native_story_cross_links WHERE low_id=$1 AND high_id=$2 AND low_author_id=$3 AND high_author_id=$4`,
	 low,high,lowAuthor,highAuthor).Scan(&row.Proposer,&row.State,&row.Actor,&row.Operation,&row.Action,&row.Revision)
	if errors.Is(err,sql.ErrNoRows){return nil,nil}
	if err!=nil{return nil,err}
	return &row,nil
}

func crossOwnersCanReview(ctx context.Context,tx *sql.Tx,root,author,target,peer string)(bool,error){
	var ok bool
	err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM stories src JOIN stories s ON s.id=$3
	 WHERE src.id=$1 AND src.author_id=$2 AND s.author_id=$4 AND `+crossEffective("src","s")+")",
	 root,author,target,peer).Scan(&ok)
	return ok,err
}

// Temporarily hidden, unexpired consent still occupies a slot. Otherwise
// restoring a changed audience could resurrect a fourth active edge.
func countNativeCrossLinks(ctx context.Context,tx *sql.Tx,id,state string)(int,error){
	var count int
	err:=tx.QueryRowContext(ctx,`SELECT count(*) FROM native_story_cross_links l
	 JOIN stories lo ON lo.id=l.low_id AND lo.author_id=l.low_author_id
	 JOIN stories hi ON hi.id=l.high_id AND hi.author_id=l.high_author_id
	 WHERE (l.low_id=$1 OR l.high_id=$1) AND l.state=$2
	  AND lo.expires_at>clock_timestamp() AND hi.expires_at>clock_timestamp()`,id,state).Scan(&count)
	return count,err
}

// Callers hold the applicable owner lock(s). A concurrent same-author write
// through an older client therefore competes for the same three slots.
func combinedActiveStoryLinks(ctx context.Context,tx *sql.Tx,id string,crossReady bool)(int,error){
	var count int
	err:=tx.QueryRowContext(ctx,`SELECT count(*) FROM story_links l JOIN stories a ON a.id=l.low_id JOIN stories b ON b.id=l.high_id
	 WHERE (l.low_id=$1 OR l.high_id=$1) AND a.expires_at>now() AND b.expires_at>now()`,id).Scan(&count)
	if err!=nil||!crossReady{return count,err}
	added,err:=countNativeCrossLinks(ctx,tx,id,"active")
	return count+added,err
}

func (s *server) nativeCrossStarlinkChange(w http.ResponseWriter,r *http.Request)error{
	privateNativeMessageResponse(w)
	viewer,err:=s.actor(r);if err!=nil{return err}
	if err=nativeIdentity(r,viewer,"");err!=nil{return err}
	root:=r.PathValue("story")
	var b struct{
		Author string `json:"authorId"`
		PeerStory string `json:"peerStoryId"`
		PeerAuthor string `json:"peerAuthorId"`
		Action string `json:"action"`
		Operation string `json:"operationId"`
		Expected *int64 `json:"expectedRevision"`
	}
	if err=decode(w,r,&b);err!=nil{return err}
	if b.Author!=viewer||b.PeerAuthor==viewer||b.PeerStory==root||!nativeCursorID.MatchString(root)||
	  !nativeCursorID.MatchString(b.PeerStory)||!nativeCursorID.MatchString(b.PeerAuthor){
		return crossStarlinkUnavailable()
	}
	if !oneOf(b.Action,"offer","accept","revoke")||b.Expected==nil||*b.Expected<0||*b.Expected>3||!starlinkOperationID.MatchString(b.Operation){
		return fail(http.StatusBadRequest,"Review this exact Story pair before changing it.")
	}
	low,high,err:=pair(root,b.PeerStory);if err!=nil{return crossStarlinkUnavailable()}
	lowAuthor,highAuthor:=viewer,b.PeerAuthor
	if low!=root{lowAuthor,highAuthor=highAuthor,lowAuthor}
	ctx,cancel:=context.WithTimeout(r.Context(),4*time.Second);defer cancel()
	tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
	if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
	ready,err:=crossStarlinkReady(ctx,tx);if err!=nil{return err};if !ready{return crossStarlinkUnavailable()}
	eligible:=func()error{
		if b.Action=="revoke"{
			// Revocation of a known exact pair is safe even after the other
			// Story stops being visible. This path never projects its content.
			row,e:=crossStoredPair(ctx,tx,low,high,lowAuthor,highAuthor)
			if e!=nil{return e};if row==nil{return crossStarlinkUnavailable()};return nil
		}
		ok,e:=crossOwnersCanReview(ctx,tx,root,viewer,b.PeerStory,b.PeerAuthor)
		if e!=nil{return e};if !ok{return crossStarlinkUnavailable()};return nil
	}
	if err=eligible();err!=nil{return err}
	if err=lockAccounts(ctx,tx,viewer,b.PeerAuthor);err!=nil{return err}
	if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
	if err=eligible();err!=nil{return err}
	row,err:=crossStoredPair(ctx,tx,low,high,lowAuthor,highAuthor);if err!=nil{return err}
	next,replay:=crossStarlinkTransition(row,viewer,b.Action,b.Operation,*b.Expected)
	if next=="" {return fail(http.StatusConflict,"Shared constellation changed. Review the exact pair again.")}
	revision:=*b.Expected+1
	if !replay {
		if next=="active"||next=="pending" {
			for _,id:=range []string{low,high}{
				count,e:=combinedActiveStoryLinks(ctx,tx,id,true);if e!=nil{return e}
				if count>=3{return fail(http.StatusConflict,"Each story can have three active links.")}
				if next=="pending" {
					pending,e:=countNativeCrossLinks(ctx,tx,id,"pending");if e!=nil{return e}
					if pending>=crossStarlinkPendingLimit{return fail(http.StatusConflict,"This story has too many open requests.")}
				}
			}
		}
		if row==nil{
			_,err=tx.ExecContext(ctx,`INSERT INTO native_story_cross_links(low_id,high_id,low_author_id,high_author_id,proposer_id,
			  state,revision,last_actor,last_operation,last_action) VALUES($1,$2,$3,$4,$5,'pending',1,$5,$6,'offer')`,
			  low,high,lowAuthor,highAuthor,viewer,b.Operation)
			if err!=nil{return err}
		}else{
			res,e:=tx.ExecContext(ctx,`UPDATE native_story_cross_links SET state=$3,revision=$4,last_actor=$5,last_operation=$6,last_action=$7
			 WHERE low_id=$1 AND high_id=$2 AND low_author_id=$8 AND high_author_id=$9 AND revision=$10`,low,high,next,revision,viewer,b.Operation,b.Action,lowAuthor,highAuthor,*b.Expected)
			if e!=nil{return e};n,e:=res.RowsAffected();if e!=nil{return e};if n!=1{return fail(http.StatusConflict,"Shared constellation changed. Review the exact pair again.")}
		}
	}
	if err=tx.Commit();err!=nil{return err}
	respond(w,http.StatusOK,map[string]any{"version":1,"viewerId":viewer,"storyId":root,"authorId":viewer,
	 "peerStoryId":b.PeerStory,"peerAuthorId":b.PeerAuthor,"operationId":b.Operation,"action":b.Action,"revision":revision,"state":next})
	return nil
}

func (s *server) nativeCrossStarlinkOpen(w http.ResponseWriter,r *http.Request) error {
	privateNativeMessageResponse(w)
	viewer,err:=s.actor(r);if err!=nil{return err};if err=nativeIdentity(r,viewer,"");err!=nil{return err}
	root,target:=r.PathValue("story"),r.PathValue("target")
	author,targetAuthor:=r.URL.Query().Get("authorId"),r.URL.Query().Get("targetAuthorId")
	revision,err:=strconv.ParseInt(r.URL.Query().Get("revision"),10,64)
	if err!=nil||revision!=2||root==target||author==targetAuthor||!nativeCursorID.MatchString(root)||!nativeCursorID.MatchString(target)||
	 !nativeCursorID.MatchString(author)||!nativeCursorID.MatchString(targetAuthor){
		return crossStarlinkUnavailable()
	}
	ctx,cancel:=context.WithTimeout(r.Context(),4*time.Second);defer cancel()
	tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
	if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
	ready,err:=crossStarlinkReady(ctx,tx);if err!=nil{return err};if !ready{return crossStarlinkUnavailable()}
	low,high,err:=pair(root,target);if err!=nil{return crossStarlinkUnavailable()}
	lowAuthor,highAuthor:=author,targetAuthor
	if low!=root{lowAuthor,highAuthor=highAuthor,lowAuthor}
	var sourceExpiry time.Time
	var color string
	data:=tx.QueryRowContext(ctx,"SELECT "+storyColumns+`,src.expires_at,a.color
	 FROM stories s JOIN accounts a ON a.id=s.author_id JOIN stories src ON src.id=$2 AND src.author_id=$3
	 JOIN native_story_cross_links l ON l.low_id=$6 AND l.high_id=$7 AND l.low_author_id=$8 AND l.high_author_id=$9
	 WHERE s.id=$4 AND s.author_id=$5 AND l.state='active' AND l.revision=$10 AND `+crossAudience("src","s"),
	 viewer,root,author,target,targetAuthor,low,high,lowAuthor,highAuthor,revision)
	v,err:=scanStory(crossStarlinkStoryScanner{row:data,expiry:&sourceExpiry,color:&color})
	if errors.Is(err,sql.ErrNoRows){return crossStarlinkUnavailable()};if err!=nil{return err}
	count,seen,err:=nativeCount(ctx,tx,target,viewer);if err!=nil{return err}
	if err=tx.Commit();err!=nil{return err}
	valid:=min(int64(8_000),time.Until(sourceExpiry).Milliseconds(),time.Until(v.ExpiresAt).Milliseconds())
	if valid<=0{return crossStarlinkUnavailable()}
	respond(w,http.StatusOK,map[string]any{"version":1,"viewerId":viewer,"storyId":root,"authorId":author,
	 "targetStoryId":target,"targetAuthorId":targetAuthor,"revision":revision,"validForMs":valid,
	 "targetAuthor":map[string]any{"id":v.AuthorID,"name":v.Name,"color":color},"story":nativeStoryItem(v,count,seen)})
	return nil
}

type crossStarlinkStoryScanner struct{ row scanner; expiry *time.Time; color *string }
func (r crossStarlinkStoryScanner) Scan(dest ...any) error {
	return r.row.Scan(append(dest,r.expiry,r.color)...)
}
