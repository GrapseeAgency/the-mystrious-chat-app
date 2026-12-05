package main

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"time"
)

type nativeBoardStroke struct {
	ID string `json:"id"`
	Owner string `json:"userId"`
	Color string `json:"color"`
	Width float64 `json:"width"`
	Points json.RawMessage `json:"points"`
	CreatedAt time.Time `json:"createdAt"`
	ClientID *string `json:"clientId,omitempty"`
	version int64
}

func nativeBoardReady(ctx context.Context, tx *sql.Tx) error {
	var ready bool
	if err := tx.QueryRowContext(ctx,`SELECT to_regclass('native_whiteboards') IS NOT NULL
 AND to_regclass('native_whiteboard_strokes') IS NOT NULL AND to_regclass('native_whiteboard_operations') IS NOT NULL`).Scan(&ready); err != nil {
		return err
	}
	if !ready { return fail(503,"The group whiteboard is not available yet.") }
	return nil
}

func (s *server) nativeWhiteboard(w http.ResponseWriter,r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err != nil { return err }
	room,q := r.PathValue("room"),r.URL.Query()
	if q.Get("requesterId")!=owner { return fail(403,"Whiteboard owner mismatch.") }
	if !nativeHistoryID(room) { return fail(404,"Whiteboard unavailable.") }
	var since any
	if q.Has("since") {
		n,e := strconv.ParseInt(q.Get("since"),10,64)
		if e!=nil || n<0 { return fail(400,"Invalid whiteboard watermark.") }
		since = time.UnixMilli(n).UTC()
	}
	limit := 300
	paged := q.Has("limit")
	var cursor []int64
	var knownVersion *int64
	if q.Has("knownVersion") {
		known,e:=strconv.ParseInt(q.Get("knownVersion"),10,64)
		if e!=nil || known<0 || q.Has("cursor") || since!=nil { return fail(400,"Invalid known board revision.") }
		knownVersion=&known
	}
	if paged {
		limit,err = strconv.Atoi(q.Get("limit"))
		if err!=nil || limit<1 || limit>500 || since!=nil { return fail(400,"Invalid whiteboard page.") }
	}
	if q.Has("cursor") {
		fields := strings.Split(q.Get("cursor"),".")
		if !paged || len(fields)!=3 { return fail(400,"Invalid whiteboard cursor.") }
		for _,field := range fields {
			n,e := strconv.ParseInt(field,10,64)
			if e!=nil || n<0 { return fail(400,"Invalid whiteboard cursor.") }
			cursor = append(cursor,n)
		}
		if cursor[2]>cursor[1] { return fail(400,"Invalid whiteboard cursor.") }
	}
	ctx := r.Context()
	tx,err := s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
	if err!=nil { return err }
	defer tx.Rollback()
	if err = validSession(ctx,tx,r,owner); err!=nil { return err }
	var allowed,canClear,announcement bool
	err = tx.QueryRowContext(ctx,`SELECT `+nativeRoomVisible("$2")+`,
 CASE WHEN r.group_name IS NULL THEN true ELSE EXISTS (
 SELECT 1 FROM native_group_members m WHERE m.room_id=r.id AND m.account_id=$2 AND m.left_at IS NULL AND m.role='admin'
 ) END,coalesce(r.group_broadcast,false) FROM rooms r WHERE id=$1`,room,owner).Scan(&allowed,&canClear,&announcement)
	if err==sql.ErrNoRows || err==nil && !allowed { return fail(404,"Whiteboard unavailable.") }
	if err!=nil { return err }
	if err = nativeBoardReady(ctx,tx);err!=nil { return err }
	var reset,version,last int64
	var now time.Time
	err = tx.QueryRowContext(ctx,`SELECT coalesce(b.reset_at_ms,0),coalesce(b.version,0),transaction_timestamp()
 FROM rooms r LEFT JOIN native_whiteboards b ON b.room_id=r.id WHERE r.id=$1`,room).Scan(&reset,&version,&now)
	if err!=nil { return err }
	if knownVersion!=nil && *knownVersion==version {
		if err=tx.Commit();err!=nil{return err}
		respond(w,200,map[string]any{"boardVersion":version,"operationsVersion":1,"ownerId":owner,"conversationId":room,
			"canClear":canClear,"canDraw":!announcement||canClear,"strokes":[]nativeBoardStroke{},"resetAt":reset,
			"serverTime":now.UnixMilli(),"hasMore":false,"complete":true,"unchanged":true})
		return nil
	}
	if len(cursor)!=0 {
		if cursor[0]!=reset || cursor[1]!=version { return fail(409,"The whiteboard changed; reopen its current snapshot.") }
		last = cursor[2]
	}
	rows,err := tx.QueryContext(ctx,`SELECT s.id,s.account_id,s.color,s.width,s.points,s.created_at,s.version,op.client_id
 FROM native_whiteboard_strokes s LEFT JOIN native_whiteboard_operations op ON op.stroke_id=s.id AND op.account_id=$7
 WHERE s.room_id=$1 AND s.reset_at_ms=$2 AND s.version>$3 AND s.version<=$4
 AND ($5::timestamptz IS NULL OR s.created_at>=$5::timestamptz)
 ORDER BY s.version LIMIT $6`,room,reset,last,version,since,limit+1,owner)
	if err!=nil { return err }
	defer rows.Close()
	items := make([]nativeBoardStroke,0,limit)
	for rows.Next() {
		var row nativeBoardStroke
		if err = rows.Scan(&row.ID,&row.Owner,&row.Color,&row.Width,&row.Points,&row.CreatedAt,&row.version,&row.ClientID);err!=nil { return err }
		items = append(items,row)
	}
	if err=rows.Err();err!=nil { return err }
	rows.Close()
	more := len(items)>limit
	var next *string
	if more {
		if !paged { return fail(409,"This board needs a paged snapshot.") }
		items = items[:limit]
		edge := strconv.FormatInt(reset,10)+"."+strconv.FormatInt(version,10)+"."+strconv.FormatInt(items[limit-1].version,10)
		next = &edge
	}
	if err=tx.Commit();err!=nil { return err }
	respond(w,200,map[string]any{"boardVersion":version,"operationsVersion":1,"ownerId":owner,"conversationId":room,
		"canClear":canClear,"canDraw":!announcement||canClear,"strokes":items,"resetAt":reset,"serverTime":now.UnixMilli(),"hasMore":more,"nextCursor":next,"complete":true})
	return nil
}

type nativeBoardPost struct {
	Requester string `json:"requesterId"`
	Action string `json:"action,omitempty"`
	Strokes []nativeBoardInput `json:"strokes,omitempty"`
	ExpectedStroke string `json:"expectedStrokeId,omitempty"`
	ExpectedReset *int64 `json:"expectedResetAt,omitempty"`
}

type nativeBoardInput struct {
	ClientID string `json:"clientId"`
	BaseResetAt *int64 `json:"baseResetAt"`
	Color string `json:"color"`
	Width float64 `json:"width"`
	Points [][]float64 `json:"points"`
}

var nativeBoardInk = regexp.MustCompile(`^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$`)
var nativeBoardStrokeID = regexp.MustCompile(`^ws_[0-9a-f]{32}$`)

func nativeDecodeBoardPost(w http.ResponseWriter,r *http.Request,b *nativeBoardPost) error {
	reader := http.MaxBytesReader(w,r.Body,1024*1024)
	decoder := json.NewDecoder(reader)
	decoder.DisallowUnknownFields()
	if err := decoder.Decode(b);err!=nil { return fail(400,"Invalid whiteboard request.") }
	if err := decoder.Decode(new(any));err!=io.EOF { return fail(400,"Invalid whiteboard request.") }
	return nil
}

func nativeLockBoard(ctx context.Context,tx *sql.Tx,room string) (int64,int64,error) {
	var reset,version int64
	if _,err := tx.ExecContext(ctx,`INSERT INTO native_whiteboards(room_id) VALUES($1) ON CONFLICT DO NOTHING`,room);err!=nil {
		return 0,0,err
	}
	err := tx.QueryRowContext(ctx,`SELECT reset_at_ms,version FROM native_whiteboards WHERE room_id=$1 FOR UPDATE`,room).Scan(&reset,&version)
	return reset,version,err
}

func nativeBoardWriteAllowed(ctx context.Context,tx *sql.Tx,room,owner string,clear bool) (bool,error) {
	if !nativeGroupID(room) { return true,nil }
	var allowed bool
	err := tx.QueryRowContext(ctx,`SELECT g.role='admin' OR (NOT $3::boolean AND NOT r.group_broadcast)
 FROM rooms r JOIN native_group_members g ON g.room_id=r.id AND g.account_id=$2 AND g.left_at IS NULL
 WHERE r.id=$1`,room,owner,clear).Scan(&allowed)
	return allowed,err
}

func (s *server) writeNativeWhiteboard(w http.ResponseWriter,r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err!=nil { return err }
	room := r.PathValue("room")
	if !nativeHistoryID(room) { return fail(404,"Whiteboard unavailable.") }
	var b nativeBoardPost
	if err = nativeDecodeBoardPost(w,r,&b);err!=nil { return err }
	if b.Requester!=owner { return fail(403,"Whiteboard owner mismatch.") }
	digests := make([]string,len(b.Strokes))
	if b.Action=="undo" {
		if len(b.Strokes)!=0 || b.ExpectedReset==nil || *b.ExpectedReset<0 || !nativeBoardStrokeID.MatchString(b.ExpectedStroke) {
			return fail(400,"Review your latest stroke before undoing it.")
		}
	} else {
		if b.Action!="" || b.ExpectedStroke!="" || b.ExpectedReset!=nil || len(b.Strokes)==0 || len(b.Strokes)>40 {
			return fail(400,"Invalid whiteboard stroke batch.")
		}
		seen,total := make(map[string]bool,len(b.Strokes)),0
		for i,stroke := range b.Strokes {
			if !clientIDRE.MatchString(stroke.ClientID) || seen[stroke.ClientID] || stroke.BaseResetAt==nil || *stroke.BaseResetAt<0 ||
				!nativeBoardInk.MatchString(stroke.Color) || stroke.Width<0.5 || stroke.Width>40 ||
				len(stroke.Points)<2 || len(stroke.Points)>500 {
				return fail(400,"A stroke is missing its drawing or reviewed canvas identity.")
			}
			seen[stroke.ClientID] = true
			total += len(stroke.Points)
			for _,point := range stroke.Points {
				if len(point)!=2 || point[0]<0 || point[0]>1 || point[1]<0 || point[1]>1 {
					return fail(400,"Stroke points must be normalized coordinates.")
				}
			}
			b.Strokes[i].Color = strings.ToLower(stroke.Color)
			packed,_ := json.Marshal(b.Strokes[i])
			digests[i] = fmt.Sprintf("%x",sha256.Sum256(packed))
		}
		if total>12000 { return fail(400,"Too many points in one batch.") }
	}
	ctx := r.Context()
	if err=s.throttle(ctx,"native-whiteboard-write",owner,90,time.Minute);err!=nil { return err }
	tx,err := s.db.BeginTx(ctx,nil)
	if err!=nil { return err }
	defer tx.Rollback()
	if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil { return err }
	if err=nativeBoardReady(ctx,tx);err!=nil { return err }
	if allowed,e := nativeBoardWriteAllowed(ctx,tx,room,owner,false);e!=nil { return e } else if !allowed {
		return fail(403,"Only a group admin can edit this announcement board.")
	}
	reset,version,err := nativeLockBoard(ctx,tx,room)
	if err!=nil { return err }
	receipt := map[string]any{"boardReceiptVersion":1,"ownerId":owner,"conversationId":room,"resetAt":reset}
	status := 200
	if b.Action=="undo" {
		if *b.ExpectedReset!=reset { return fail(409,"The board was cleared. Review it before undoing.") }
		var latest string
		err=tx.QueryRowContext(ctx,`SELECT id FROM native_whiteboard_strokes
 WHERE room_id=$1 AND account_id=$2 AND reset_at_ms=$3 ORDER BY version DESC LIMIT 1`,room,owner,reset).Scan(&latest)
		if errors.Is(err,sql.ErrNoRows) || err==nil && latest!=b.ExpectedStroke {
			return fail(409,"Your latest stroke changed. Review the current board.")
		}
		if err!=nil { return err }
		if _,err=tx.ExecContext(ctx,`DELETE FROM native_whiteboard_strokes WHERE id=$1 AND room_id=$2 AND account_id=$3`,latest,room,owner);err!=nil{return err}
		if _,err=tx.ExecContext(ctx,`UPDATE native_whiteboard_operations SET digest='' WHERE stroke_id=$1`,latest);err!=nil{return err}
		version++
		if _,err=tx.ExecContext(ctx,`UPDATE native_whiteboards SET version=$2 WHERE room_id=$1`,room,version);err!=nil{return err}
		receipt["success"],receipt["removedId"] = true,latest
	} else {
		newCount := 0
		ids := make([]string,len(b.Strokes))
		operations := make([]string,len(b.Strokes))
		retired := []string{}
		for i,stroke := range b.Strokes {
			operations[i] = stroke.ClientID
			if *stroke.BaseResetAt!=reset { return fail(409,"The board was cleared. Those strokes were not sent.") }
			var original string
			var operationReset int64
			err=tx.QueryRowContext(ctx,`SELECT stroke_id,digest,reset_at_ms FROM native_whiteboard_operations
 WHERE room_id=$1 AND account_id=$2 AND client_id=$3`,room,owner,stroke.ClientID).Scan(&ids[i],&original,&operationReset)
			if err==nil {
				if operationReset!=reset { return fail(409,"This stroke belongs to a cleared board.") }
				if original=="" { retired=append(retired,stroke.ClientID); continue }
				if original!=digests[i] { return fail(409,"A stroke identity already has different drawing data.") }
			} else if !errors.Is(err,sql.ErrNoRows) { return err } else { newCount++ }
		}
		if newCount>0 {
			var activeCount int
			if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM native_whiteboard_strokes WHERE room_id=$1 AND reset_at_ms=$2`,room,reset).Scan(&activeCount);err!=nil{return err}
			if activeCount+newCount>1200 { return fail(409,"This board is full. Clear it before adding strokes.") }
		}
		for i,stroke := range b.Strokes {
			if ids[i]!="" { continue }
			key,e := randomHex(16)
			if e!=nil { return e }
			ids[i] = "ws_"+key
			points,e := json.Marshal(stroke.Points)
			if e!=nil { return e }
			version++
			if _,err=tx.ExecContext(ctx,`INSERT INTO native_whiteboard_strokes(id,room_id,account_id,reset_at_ms,version,color,width,points)
 VALUES($1,$2,$3,$4,$5,$6,$7,$8::jsonb)`,ids[i],room,owner,reset,version,stroke.Color,stroke.Width,string(points));err!=nil{return err}
			if _,err=tx.ExecContext(ctx,`INSERT INTO native_whiteboard_operations(room_id,account_id,client_id,stroke_id,reset_at_ms,digest)
 VALUES($1,$2,$3,$4,$5,$6)`,room,owner,stroke.ClientID,ids[i],reset,digests[i]);err!=nil{return err}
		}
		if newCount>0 {
			if _,err=tx.ExecContext(ctx,`UPDATE native_whiteboards SET version=$2 WHERE room_id=$1`,room,version);err!=nil{return err}
			status = 201
		}
		receipt["ids"],receipt["clientIds"],receipt["created"],receipt["retiredClientIds"] = ids,operations,newCount,retired
	}
	receipt["boardVersion"],receipt["serverTime"] = version,time.Now().UnixMilli()
	if err=tx.Commit();err!=nil { return err }
	respond(w,status,receipt)
	return nil
}

func (s *server) clearNativeWhiteboard(w http.ResponseWriter,r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err!=nil{return err}
	room,q := r.PathValue("room"),r.URL.Query()
	if q.Get("requesterId")!=owner{return fail(403,"Whiteboard owner mismatch.")}
	if !nativeHistoryID(room){return fail(404,"Whiteboard unavailable.")}
	expected,err := strconv.ParseInt(q.Get("expectedVersion"),10,64)
	expectedReset,e := strconv.ParseInt(q.Get("expectedResetAt"),10,64)
	if err!=nil || e!=nil || expected<0 || expectedReset<0{return fail(400,"Review the board before clearing it.")}
	ctx := r.Context()
	tx,err := s.db.BeginTx(ctx,nil)
	if err!=nil{return err}
	defer tx.Rollback()
	if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
	if err=nativeBoardReady(ctx,tx);err!=nil{return err}
	if allowed,e:=nativeBoardWriteAllowed(ctx,tx,room,owner,true);e!=nil{return e}else if !allowed{
		return fail(403,"Only a group admin can clear this board.")
	}
	reset,version,err := nativeLockBoard(ctx,tx,room)
	if err!=nil{return err}
	if reset!=expectedReset || version!=expected{return fail(409,"The board changed. Review it before clearing.")}
	now := time.Now().UnixMilli()
	next := now
	if next<=reset {next=reset+1}
	res,err:=tx.ExecContext(ctx,`DELETE FROM native_whiteboard_strokes WHERE room_id=$1`,room)
	if err!=nil{return err}
	count,err:=res.RowsAffected()
	if err!=nil{return err}
	// Retain the old operation identities, but not their drawing digests.
	if _,err=tx.ExecContext(ctx,`UPDATE native_whiteboard_operations SET digest='' WHERE room_id=$1 AND digest<>''`,room);err!=nil{return err}
	if _,err=tx.ExecContext(ctx,`UPDATE native_whiteboards SET reset_at_ms=$2,version=version+1 WHERE room_id=$1`,room,next);err!=nil{return err}
	if err=tx.Commit();err!=nil{return err}
	respond(w,200,map[string]any{"boardReceiptVersion":1,"ownerId":owner,"conversationId":room,"success":true,
		"reset":true,"previousResetAt":reset,"previousVersion":version,"boardVersion":version+1,"at":next,"cleared":count,"serverTime":now})
	return nil
}
