package main

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

var nativeKanbanCardID = regexp.MustCompile(`^kc_[a-f0-9]{32}$`)

type nativeKanbanCard struct {
	ID string `json:"id"`
	Room string `json:"conversationId"`
	Title string `json:"title"`
	Lane string `json:"column"`
	Position int64 `json:"position"`
	Revision int64 `json:"cardRevision"`
	Assignee *string `json:"assigneeId"`
	AssigneeName *string `json:"assigneeName"`
	Creator *string `json:"createdById"`
	CreatorName *string `json:"createdByName"`
	Source *string `json:"sourceMessageId"`
	SourceRevoked bool `json:"sourceRevoked"`
	CreatedAt time.Time `json:"createdAt"`
	UpdatedAt time.Time `json:"updatedAt"`
}

func nativeKanbanReady(ctx context.Context,tx *sql.Tx) error {
	var ready bool
	err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_kanban_boards') IS NOT NULL
 AND to_regclass('native_kanban_cards') IS NOT NULL AND to_regclass('native_kanban_operations') IS NOT NULL`).Scan(&ready)
	if err!=nil{return err}
	if !ready{return fail(503,"The native task board is not available yet.")}
	return nil
}

const nativeKanbanProjection = `SELECT k.id,k.room_id,k.title,k.lane,k.position,k.revision,
 a.id,a.name,c.id,c.name,CASE WHEN anchor.live THEN k.source_message_id ELSE NULL END,
 k.source_message_id IS NOT NULL AND NOT anchor.live,k.created_at,k.updated_at
 FROM native_kanban_cards k JOIN rooms r ON r.id=k.room_id
 LEFT JOIN accounts a ON a.id=k.assignee_id AND
 ((r.group_name IS NULL AND a.id IN(r.low_id,r.high_id)) OR EXISTS(
 SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=a.id AND g.left_at IS NULL))
 LEFT JOIN accounts c ON c.id=k.creator_id AND
 ((r.group_name IS NULL AND c.id IN(r.low_id,r.high_id)) OR EXISTS(
 SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=c.id AND g.left_at IS NULL))
 CROSS JOIN LATERAL (SELECT EXISTS(SELECT 1 FROM messages m WHERE m.id=k.source_message_id
 AND m.room_id=k.room_id AND `+nativeLiveOrdinaryAttachment+`) AS live) anchor`

func readNativeKanbanCard(row interface{Scan(...any)error}) (nativeKanbanCard,error) {
	var card nativeKanbanCard
	err:=row.Scan(&card.ID,&card.Room,&card.Title,&card.Lane,&card.Position,&card.Revision,&card.Assignee,&card.AssigneeName,
		&card.Creator,&card.CreatorName,&card.Source,&card.SourceRevoked,&card.CreatedAt,&card.UpdatedAt)
	return card,err
}

func (s *server) nativeKanbanBoard(w http.ResponseWriter,r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err:=s.actor(r)
	if err!=nil{return err}
	room,q:=r.PathValue("room"),r.URL.Query()
	if q.Get("userId")!=owner{return fail(403,"Task board owner mismatch.")}
	if !nativeHistoryID(room){return fail(404,"Task board unavailable.")}
	paged,limit:=q.Has("limit"),500
	if paged {
		limit,err=strconv.Atoi(q.Get("limit"))
		if err!=nil || limit<1 || limit>200{return fail(400,"Choose a page size from 1 to 200.")}
	}
	var edge any
	var edgeID string
	var edgeRev int64
	if q.Has("cursor") {
		fields:=strings.Split(q.Get("cursor"),".")
		if !paged || len(fields)!=3 || !nativeKanbanCardID.MatchString(fields[2]){return fail(400,"Invalid board continuation.")}
		n,e:=strconv.ParseInt(fields[1],10,64)
		edgeRev,err=strconv.ParseInt(fields[0],10,64)
		if e!=nil || err!=nil || n<=0 || edgeRev<0{return fail(400,"Invalid board continuation.")}
		edge,edgeID=time.UnixMicro(n).UTC(),fields[2]
	}
	ctx:=r.Context()
	tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
	if err!=nil{return err}
	defer tx.Rollback()
	if err=validSession(ctx,tx,r,owner);err!=nil{return err}
	var allowed bool
	if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND `+nativeRoomVisible("$2")+`)`,room,owner).Scan(&allowed);err!=nil{return err}
	if !allowed{return fail(404,"Task board unavailable.")}
	if err=nativeKanbanReady(ctx,tx);err!=nil{return err}
	people,err:=tx.QueryContext(ctx,`SELECT a.id,a.name,coalesce(g.role,'') FROM rooms r JOIN accounts a ON
 (r.group_name IS NULL AND a.id IN(r.low_id,r.high_id)) OR
 (r.group_name IS NOT NULL AND EXISTS(SELECT 1 FROM native_group_members m WHERE m.room_id=r.id AND m.account_id=a.id AND m.left_at IS NULL))
 LEFT JOIN native_group_members g ON g.room_id=r.id AND g.account_id=a.id AND g.left_at IS NULL
 WHERE r.id=$1 ORDER BY a.name,a.id LIMIT 250`,room)
	if err!=nil{return err}
	defer people.Close()
	roster:=[]map[string]string{}
	admin:=false
	for people.Next(){
		var id,name,role string
		if err=people.Scan(&id,&name,&role);err!=nil{return err}
		if id==owner && role=="admin"{admin=true}
		roster=append(roster,map[string]string{"id":id,"name":name})
	}
	if err=people.Err();err!=nil{return err}
	people.Close()
	var announcement bool
	if err=tx.QueryRowContext(ctx,`SELECT group_name IS NOT NULL AND group_broadcast FROM rooms WHERE id=$1`,room).Scan(&announcement);err!=nil{return err}
	var revision int64
	if err=tx.QueryRowContext(ctx,`SELECT coalesce((SELECT revision FROM native_kanban_boards WHERE room_id=$1),0)`,room).Scan(&revision);err!=nil{return err}
	if edge!=nil && edgeRev!=revision{return fail(409,"The task board changed. Refresh before continuing.")}
	var rows *sql.Rows
	if paged {
		rows,err=tx.QueryContext(ctx,nativeKanbanProjection+` WHERE k.room_id=$1
 AND ($2::timestamptz IS NULL OR (k.created_at,k.id)<($2::timestamptz,$3::text))
 ORDER BY k.created_at DESC,k.id DESC LIMIT $4`,room,edge,edgeID,limit+1)
	} else {
		rows,err=tx.QueryContext(ctx,nativeKanbanProjection+` WHERE k.room_id=$1
 ORDER BY CASE k.lane WHEN 'todo' THEN 1 WHEN 'doing' THEN 2 ELSE 3 END,k.position,k.created_at,k.id LIMIT $2`,room,limit+1)
	}
	if err!=nil{return err}
	defer rows.Close()
	cards:=make([]nativeKanbanCard,0,limit)
	for rows.Next(){
		row,e:=readNativeKanbanCard(rows)
		if e!=nil{return e}
		cards=append(cards,row)
	}
	if err=rows.Err();err!=nil{return err}
	rows.Close()
	var next *string
	if len(cards)>limit {
		if !paged{return fail(413,"This board needs a paged snapshot.")}
		cards=cards[:limit]
		last:=cards[limit-1]
		token:=strconv.FormatInt(revision,10)+"."+strconv.FormatInt(last.CreatedAt.UnixMicro(),10)+"."+last.ID
		next=&token
	}
	if err=tx.Commit();err!=nil{return err}
	respond(w,200,map[string]any{"boardReceiptVersion":1,"userId":owner,"conversationId":room,
		"boardRev":revision,"cards":cards,"hasMore":next!=nil,"nextCursor":next,
		"assignees":roster,"canEdit":!announcement||admin,"canModerate":admin})
	return nil
}

type nativeKanbanCreateInput struct {
	Owner string `json:"userId"`
	Title string `json:"title"`
	Lane string `json:"column"`
	Assignee string `json:"assigneeId"`
	Source string `json:"messageId"`
	ClientID string `json:"clientId"`
}

func nativeKanbanTitle(s string) bool {
	return s!="" && utf8.RuneCountInString(s)<=120 && !strings.ContainsRune(s,0)
}

func nativeKanbanRoomWrite(ctx context.Context,tx *sql.Tx,room,owner string) error {
	if !nativeGroupID(room){return nil}
	var allowed bool
	err:=tx.QueryRowContext(ctx,`SELECT g.role='admin' OR NOT r.group_broadcast
 FROM rooms r JOIN native_group_members g ON g.room_id=r.id AND g.account_id=$2 AND g.left_at IS NULL
 WHERE r.id=$1`,room,owner).Scan(&allowed)
	if err!=nil{return err}
	if !allowed{return fail(403,"Only group admins can edit this announcement task board.")}
	return nil
}

func nativeKanbanCurrentAssignee(ctx context.Context,tx *sql.Tx,room,id string) error {
	if id==""{return nil}
	if !nativeHistoryID(id){return fail(400,"Invalid assignee.")}
	var member bool
	err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM rooms r WHERE id=$1 AND
 ((r.group_name IS NULL AND $2 IN(r.low_id,r.high_id)) OR EXISTS(
 SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=$2 AND g.left_at IS NULL)))`,room,id).Scan(&member)
	if err!=nil{return err}
	if !member{return fail(409,"That person is no longer in this chat.")}
	return nil
}

func nativeKanbanAppend(ctx context.Context,tx *sql.Tx,room,lane string) (int64,error) {
	var position int64
	err:=tx.QueryRowContext(ctx,`SELECT coalesce(max(position),-1)+1 FROM native_kanban_cards WHERE room_id=$1 AND lane=$2`,room,lane).Scan(&position)
	if err==nil && position>2147483647{return 0,fail(409,"The column reached its position limit.")}
	return position,err
}

func nativeKanbanBoardRevision(ctx context.Context,tx *sql.Tx,room string,changed bool)(int64,error) {
	query:=`SELECT revision FROM native_kanban_boards WHERE room_id=$1`
	if changed { query=`UPDATE native_kanban_boards SET revision=revision+1 WHERE room_id=$1 RETURNING revision` }
	var revision int64
	err:=tx.QueryRowContext(ctx,query,room).Scan(&revision)
	return revision,err
}

func (s *server) createNativeKanbanCard(w http.ResponseWriter,r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err:=s.actor(r)
	if err!=nil{return err}
	var b nativeKanbanCreateInput
	if err=decode(w,r,&b);err!=nil{return err}
	if b.Owner!=owner{return fail(403,"Task board owner mismatch.")}
	room:=r.PathValue("room")
	b.Title,b.Lane,b.Assignee,b.Source=strings.TrimSpace(b.Title),strings.TrimSpace(b.Lane),strings.TrimSpace(b.Assignee),strings.TrimSpace(b.Source)
	if b.Lane==""{b.Lane="todo"}
	if b.Title=="" && b.Source!=""{b.Title="Follow up on message"}
	if !nativeHistoryID(room) || !nativeKanbanTitle(b.Title) || !oneOf(b.Lane,"todo","doing","done") ||
		!clientIDRE.MatchString(b.ClientID) || (b.Source!="" && !nativeHistoryID(b.Source)) {
		return fail(400,"Invalid task title, column, source or operation identity.")
	}
	packed,_:=json.Marshal([]string{room,b.Title,b.Lane,b.Assignee,b.Source})
	digest:=fmt.Sprintf("%x",sha256.Sum256(packed))
	ctx:=r.Context()
	if err=s.throttle(ctx,"native-kanban-create",owner,40,time.Minute);err!=nil{return err}
	tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
	if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
	if err=nativeKanbanReady(ctx,tx);err!=nil{return err}
	if err=nativeKanbanRoomWrite(ctx,tx,room,owner);err!=nil{return err}
	if _,err=tx.ExecContext(ctx,`INSERT INTO native_kanban_boards(room_id) VALUES($1) ON CONFLICT DO NOTHING`,room);err!=nil{return err}
	var id,priorDigest string
	err=tx.QueryRowContext(ctx,`SELECT card_id,request_digest FROM native_kanban_operations
 WHERE room_id=$1 AND account_id=$2 AND client_id=$3`,room,owner,b.ClientID).Scan(&id,&priorDigest)
	replayed:=err==nil
	if replayed {
		if priorDigest=="" {
			if err=tx.Commit();err!=nil{return err}
			respond(w,410,map[string]any{"error":"The task was deleted.","code":"kanban_creation_gone","clientId":b.ClientID,
				"boardReceiptVersion":1,"userId":owner,"conversationId":room})
			return nil
		}
		if digest!=priorDigest{return fail(409,"This task operation already has different details.")}
	} else {
		if !errors.Is(err,sql.ErrNoRows){return err}
		if err=nativeKanbanCurrentAssignee(ctx,tx,room,b.Assignee);err!=nil{return err}
		if b.Source!="" {
			var source string
			err=tx.QueryRowContext(ctx,`SELECT m.id FROM messages m WHERE m.room_id=$1 AND m.id=$2 AND `+nativeLiveOrdinaryAttachment,room,b.Source).Scan(&source)
			if errors.Is(err,sql.ErrNoRows){return fail(404,"The linked message is not available.")}
			if err!=nil{return err}
		}
		var total int
		if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM (SELECT 1 FROM native_kanban_cards WHERE room_id=$1 LIMIT 500) existing`,room).Scan(&total);err!=nil{return err}
		if total>=500{return fail(409,"This task board is full.")}
		position,err:=nativeKanbanAppend(ctx,tx,room,b.Lane);if err!=nil{return err}
		key,err:=randomHex(16);if err!=nil{return err};id="kc_"+key
		if _,err=tx.ExecContext(ctx,`INSERT INTO native_kanban_cards(id,room_id,creator_id,assignee_id,source_message_id,title,lane,position)
 VALUES($1,$2,$3,NULLIF($4,''),NULLIF($5,''),$6,$7,$8)`,id,room,owner,b.Assignee,b.Source,b.Title,b.Lane,position);err!=nil{return err}
		if _,err=tx.ExecContext(ctx,`INSERT INTO native_kanban_operations(room_id,account_id,client_id,card_id,request_digest)
 VALUES($1,$2,$3,$4,$5)`,room,owner,b.ClientID,id,digest);err!=nil{return err}
	}
	card,err:=readNativeKanbanCard(tx.QueryRowContext(ctx,nativeKanbanProjection+` WHERE k.room_id=$1 AND k.id=$2`,room,id))
	if errors.Is(err,sql.ErrNoRows){return fail(409,"The task operation is unavailable.")}
	if err!=nil{return err}
	rev,err:=nativeKanbanBoardRevision(ctx,tx,room,!replayed);if err!=nil{return err}
	if err=tx.Commit();err!=nil{return err}
	status:=201;if replayed{status=200}
	respond(w,status,map[string]any{"boardReceiptVersion":1,"userId":owner,"conversationId":room,
		"boardRev":rev,"card":card,"clientId":b.ClientID,"reviewedSourceMessageId":b.Source,"replayed":replayed})
	return nil
}

type nativeKanbanChangeInput struct {
	Owner string `json:"userId"`
	Room string `json:"conversationId"`
	Expected int64 `json:"expectedRevision"`
	Title *string `json:"title"`
	Lane *string `json:"column"`
	Position *int64 `json:"position"`
	Assignee json.RawMessage `json:"assigneeId"`
}

func (s *server) changeNativeKanbanCard(w http.ResponseWriter,r *http.Request,remove bool) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err:=s.actor(r);if err!=nil{return err}
	id:=r.PathValue("card")
	if !nativeKanbanCardID.MatchString(id){return fail(404,"Task unavailable.")}
	var b nativeKanbanChangeInput
	if remove {
		q:=r.URL.Query()
		b.Owner,b.Room=q.Get("userId"),q.Get("conversationId")
		b.Expected,_=strconv.ParseInt(q.Get("expectedRevision"),10,64)
	} else if err=decode(w,r,&b);err!=nil{return err}
	if b.Owner!=owner{return fail(403,"Task board owner mismatch.")}
	if b.Expected<1 || !nativeHistoryID(b.Room){return fail(400,"Review the current task before changing it.")}
	if b.Title!=nil { title:=strings.TrimSpace(*b.Title);if !nativeKanbanTitle(title){return fail(400,"Use a task title of 1 to 120 characters.")};b.Title=&title }
	if b.Lane!=nil && !oneOf(*b.Lane,"todo","doing","done"){return fail(400,"Invalid task column.")}
	if b.Position!=nil && (*b.Position<0 || *b.Position>2147483647){return fail(400,"Invalid task position.")}
	var assignee string
	if len(b.Assignee)!=0 {
		if err=json.Unmarshal(b.Assignee,&assignee);err!=nil{return fail(400,"Invalid assignee.")}
		assignee=strings.TrimSpace(assignee)
	}
	ctx:=r.Context()
	if err=s.throttle(ctx,"native-kanban-change",owner,80,time.Minute);err!=nil{return err}
	tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
	if err=lockRoom(ctx,tx,r,owner,b.Room,false);err!=nil{return err}
	if err=nativeKanbanReady(ctx,tx);err!=nil{return err}
	if err=nativeKanbanRoomWrite(ctx,tx,b.Room,owner);err!=nil{return err}
	var creator *string
	var title,lane,priorAssignee string
	var pos,version int64
	err=tx.QueryRowContext(ctx,`SELECT creator_id,title,lane,position,revision,coalesce(assignee_id,'')
 FROM native_kanban_cards WHERE id=$1 AND room_id=$2 FOR UPDATE`,id,b.Room).Scan(&creator,&title,&lane,&pos,&version,&priorAssignee)
	if errors.Is(err,sql.ErrNoRows){return fail(404,"Task unavailable.")}
	if err!=nil{return err}
	if b.Expected!=version{return fail(409,"The task changed. Review the current task before trying again.")}
	receipt:=map[string]any{"boardReceiptVersion":1,"userId":owner,"conversationId":b.Room,"cardId":id,"previousRevision":version}
	changed:=false
	if remove {
		admin:=false
		if nativeGroupID(b.Room){
			if err=tx.QueryRowContext(ctx,`SELECT role='admin' FROM native_group_members WHERE room_id=$1 AND account_id=$2 AND left_at IS NULL`,b.Room,owner).Scan(&admin);err!=nil{return err}
		}
		if (creator==nil || *creator!=owner) && !admin{return fail(403,"Only the creator or a group admin can delete this task.")}
		if _,err=tx.ExecContext(ctx,`DELETE FROM native_kanban_cards WHERE id=$1 AND room_id=$2`,id,b.Room);err!=nil{return err}
		if _,err=tx.ExecContext(ctx,`UPDATE native_kanban_operations SET request_digest='' WHERE card_id=$1 AND room_id=$2`,id,b.Room);err!=nil{return err}
		changed,receipt["ok"]=true,true
	} else {
		newTitle,newLane,newPosition,newAssignee:=title,lane,pos,priorAssignee
		if b.Title!=nil{newTitle=*b.Title}
		if b.Lane!=nil{newLane=*b.Lane}
		if b.Position!=nil{newPosition=*b.Position}else if newLane!=lane{
			newPosition,err=nativeKanbanAppend(ctx,tx,b.Room,newLane);if err!=nil{return err}
		}
		if len(b.Assignee)!=0{
			if err=nativeKanbanCurrentAssignee(ctx,tx,b.Room,assignee);err!=nil{return err}
			newAssignee=assignee
		}
		changed = newTitle!=title || newLane!=lane || newPosition!=pos || newAssignee!=priorAssignee
		if changed {
			if _,err=tx.ExecContext(ctx,`UPDATE native_kanban_cards SET title=$3,lane=$4,position=$5,assignee_id=NULLIF($6,''),
 revision=revision+1,updated_at=clock_timestamp() WHERE id=$1 AND room_id=$2`,id,b.Room,newTitle,newLane,newPosition,newAssignee);err!=nil{return err}
		}
		card,err:=readNativeKanbanCard(tx.QueryRowContext(ctx,nativeKanbanProjection+` WHERE k.room_id=$1 AND k.id=$2`,b.Room,id))
		if err!=nil{return err}
		receipt["card"]=card
	}
	rev,err:=nativeKanbanBoardRevision(ctx,tx,b.Room,changed);if err!=nil{return err}
	receipt["boardRev"]=rev
	if err=tx.Commit();err!=nil{return err}
	respond(w,200,receipt)
	return nil
}

func (s *server) updateNativeKanbanCard(w http.ResponseWriter,r *http.Request) error {
	return s.changeNativeKanbanCard(w,r,false)
}
func (s *server) deleteNativeKanbanCard(w http.ResponseWriter,r *http.Request) error {
	return s.changeNativeKanbanCard(w,r,true)
}
