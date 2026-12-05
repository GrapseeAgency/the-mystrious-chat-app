package main

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"net/http"
	"encoding/json"
	"errors"
	"fmt"
	"regexp"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

var nativeReminderID = regexp.MustCompile(`^rem_[a-f0-9]{32}$`)

type nativeReminderRow struct {
	ID string `json:"id"`
	Room string `json:"conversationId"`
	Message *string `json:"messageId"`
	Note string `json:"note"`
	RemindAt time.Time `json:"remindAt"`
	FiredAt *time.Time `json:"firedAt"`
	CreatedAt time.Time `json:"createdAt"`
	Conversation map[string]any `json:"conversation"`
	SourceAvailable *bool `json:"sourceAvailable"`
}

func nativeRemindersReady(ctx context.Context, tx *sql.Tx) error {
	var ready bool
	if err := tx.QueryRowContext(ctx,`SELECT to_regclass('native_reminders') IS NOT NULL
 AND to_regclass('native_reminder_operations') IS NOT NULL`).Scan(&ready); err != nil {
		return err
	}
	if !ready {
		return fail(503,"Reminders are not available yet.")
	}
	return nil
}

const nativeReminderProjection = `SELECT n.id,n.room_id,n.message_id,n.note,n.remind_at,n.fired_at,n.created_at,
 coalesce(r.group_name,a.name,'Chat'),r.group_name IS NOT NULL,
 scope.allowed,CASE WHEN NOT scope.allowed OR n.message_id IS NULL THEN NULL ELSE EXISTS(
 SELECT 1 FROM messages m WHERE m.id=n.message_id AND m.room_id=r.id AND `+nativeLiveOrdinaryAttachment+`
 ) END
 FROM native_reminders n
 JOIN rooms r ON r.id=n.room_id
 CROSS JOIN LATERAL (SELECT `+nativeRoomVisible("$1")+` AS allowed) scope
 LEFT JOIN accounts a ON r.group_name IS NULL AND a.id=CASE WHEN r.low_id=$1 THEN r.high_id ELSE r.low_id END`

func readNativeReminder(row interface{ Scan(...any) error }) (nativeReminderRow,error) {
	var item nativeReminderRow
	var name string
	var group,visible bool
	err := row.Scan(&item.ID,&item.Room,&item.Message,&item.Note,&item.RemindAt,&item.FiredAt,&item.CreatedAt,
		&name,&group,&visible,&item.SourceAvailable)
	if err != nil {
		return item,err
	}
	if !visible {
		item.Room,item.Message,name,group = "",nil,"Chat unavailable",false
	}
	item.Conversation = map[string]any{"id":item.Room,"name":name,"isGroup":group}
	if item.SourceAvailable != nil && !*item.SourceAvailable {
		// Keep the user's reminder but never direct it back to an expired/deleted anchor.
		item.Message = nil
	}
	return item,nil
}

func (s *server) nativeReminders(w http.ResponseWriter,r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err != nil { return err }
	q := r.URL.Query()
	if q.Get("userId") != owner { return fail(403,"Reminder owner mismatch.") }
	due := q.Get("due")
	if due != "" && due != "1" { return fail(400,"Invalid due filter.") }
	var edgeTime any
	edgeID := ""
	if q.Has("cursor") {
		epoch,key,ok := strings.Cut(q.Get("cursor"),".")
		micros,e := strconv.ParseInt(epoch,10,64)
		if !ok || e != nil || micros <= 0 || !nativeReminderID.MatchString(key) {
			return fail(400,"Invalid reminder cursor.")
		}
		edgeTime,edgeID = time.UnixMicro(micros).UTC(),key
	}
	ctx := r.Context()
	tx,err := s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
	if err != nil { return err }
	defer tx.Rollback()
	if err = validSession(ctx,tx,r,owner); err != nil { return err }
	if err = nativeRemindersReady(ctx,tx); err != nil { return err }
	const pageSize = 40
	rows,err := tx.QueryContext(ctx,nativeReminderProjection+`
 WHERE n.account_id=$1 AND n.cancelled_at IS NULL
 AND (NOT $2::boolean OR (scope.allowed AND n.fired_at IS NULL AND n.remind_at<=now()))
 AND ($3::timestamptz IS NULL OR (n.remind_at,n.id)>($3::timestamptz,$4::text))
 ORDER BY n.remind_at,n.id LIMIT $5`,owner,due=="1",edgeTime,edgeID,pageSize+1)
	if err != nil { return err }
	defer rows.Close()
	items := make([]nativeReminderRow,0,pageSize)
	for rows.Next() {
		row,err := readNativeReminder(rows)
		if err != nil { return err }
		items = append(items,row)
	}
	if err = rows.Err(); err != nil { return err }
	rows.Close()
	var next *string
	if len(items)>pageSize {
		items = items[:pageSize]
		last := items[pageSize-1]
		token := strconv.FormatInt(last.RemindAt.UnixMicro(),10)+"."+last.ID
		next = &token
	}
	if err = tx.Commit(); err != nil { return err }
	respond(w,200,map[string]any{"reminderVersion":1,"ownerId":owner,"dueOnly":due=="1","items":items,"nextCursor":next})
	return nil
}

type nativeReminderCreateInput struct {
	Owner string `json:"userId"`
	Room string `json:"conversationId"`
	Message string `json:"messageId"`
	Note string `json:"note"`
	RemindAt string `json:"remindAt"`
	ClientID string `json:"clientId"`
}

func (s *server) createNativeReminder(w http.ResponseWriter,r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err != nil { return err }
	var body nativeReminderCreateInput
	if err = decode(w,r,&body); err != nil { return err }
	if body.Owner!=owner { return fail(403,"Reminder owner mismatch.") }
	at,err := time.Parse(time.RFC3339Nano,body.RemindAt)
	body.Note = strings.TrimSpace(body.Note)
	if err != nil || !nativeHistoryID(body.Room) || !clientIDRE.MatchString(body.ClientID) ||
		(body.Message!="" && !nativeHistoryID(body.Message)) || utf8.RuneCountInString(body.Note)>280 ||
		strings.ContainsRune(body.Note,0) {
		return fail(400,"Invalid reminder request.")
	}
	at = at.UTC().Truncate(time.Millisecond)
	payload,_ := json.Marshal([]string{body.Room,body.Message,body.Note,at.Format(time.RFC3339Nano)})
	digest := fmt.Sprintf("%x",sha256.Sum256(payload))
	ctx := r.Context()
	if err = s.throttle(ctx,"native-reminder-create",owner,30,time.Minute); err != nil { return err }
	tx,err := s.db.BeginTx(ctx,nil)
	if err != nil { return err }
	defer tx.Rollback()
	if err = lockRoom(ctx,tx,r,owner,body.Room,false); err != nil { return err }
	if err = nativeRemindersReady(ctx,tx); err != nil { return err }
	var id,previousRoom,previousDigest string
	err = tx.QueryRowContext(ctx,`SELECT reminder_id,room_id,request_digest FROM native_reminder_operations
 WHERE account_id=$1 AND client_id=$2`,owner,body.ClientID).Scan(&id,&previousRoom,&previousDigest)
	replayed := err==nil
	if replayed {
		if previousRoom!=body.Room { return fail(409,"Reminder operation already used.") }
		if previousDigest=="" {
			if err = tx.Commit(); err != nil { return err }
			respond(w,410,map[string]any{"error":"This reminder was canceled.","code":"reminder_creation_gone",
				"reminderVersion":1,"ownerId":owner,"conversationId":body.Room,"clientId":body.ClientID})
			return nil
		}
		if previousDigest!=digest { return fail(409,"Reminder operation already used for different details.") }
	} else {
		if !errors.Is(err,sql.ErrNoRows) { return err }
		var now time.Time
		if err = tx.QueryRowContext(ctx,"SELECT clock_timestamp()").Scan(&now); err != nil { return err }
		if at.Before(now.Add(-time.Minute)) || at.After(now.Add(90*24*time.Hour)) {
			return fail(400,"Choose a reminder time in the next 90 days.")
		}
		if body.Message!="" {
			var anchor string
			err = tx.QueryRowContext(ctx,`SELECT m.id FROM messages m WHERE m.id=$1 AND m.room_id=$2
 AND `+nativeLiveOrdinaryAttachment,body.Message,body.Room).Scan(&anchor)
			if errors.Is(err,sql.ErrNoRows) { return fail(404,"Source message is no longer available.") }
			if err != nil { return err }
		}
		var pending int
		if err = tx.QueryRowContext(ctx,`SELECT count(*) FROM (
 SELECT 1 FROM native_reminders WHERE account_id=$1 AND fired_at IS NULL AND cancelled_at IS NULL LIMIT 250
 ) p`,owner).Scan(&pending); err != nil { return err }
		if pending>=250 { return fail(409,"Cancel or finish a reminder before adding another.") }
		key,err := randomHex(16)
		if err != nil { return err }
		id = "rem_"+key
		if _,err = tx.ExecContext(ctx,`INSERT INTO native_reminders(id,account_id,room_id,message_id,note,remind_at)
 VALUES($1,$2,$3,NULLIF($4,''),$5,$6)`,id,owner,body.Room,body.Message,body.Note,at); err != nil { return err }
		if _,err = tx.ExecContext(ctx,`INSERT INTO native_reminder_operations(account_id,room_id,client_id,reminder_id,request_digest)
 VALUES($1,$2,$3,$4,$5)`,owner,body.Room,body.ClientID,id,digest); err != nil { return err }
	}
	item,err := readNativeReminder(tx.QueryRowContext(ctx,nativeReminderProjection+`
 WHERE n.account_id=$1 AND n.id=$2 AND n.room_id=$3 AND n.cancelled_at IS NULL`,owner,id,body.Room))
	if errors.Is(err,sql.ErrNoRows) { return fail(409,"Reminder operation unavailable.") }
	if err != nil { return err }
	if err = tx.Commit(); err != nil { return err }
	status := 201
	if replayed { status = 200 }
	respond(w,status,map[string]any{"item":item,"reminderVersion":1,"ownerId":owner,"conversationId":body.Room,
		"clientId":body.ClientID,"reviewedMessageId":body.Message,"replayed":replayed})
	return nil
}

func (s *server) changeNativeReminder(w http.ResponseWriter,r *http.Request,cancel bool) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err != nil { return err }
	var body struct { Owner string `json:"userId"` }
	if err = decode(w,r,&body); err != nil { return err }
	if body.Owner!=owner { return fail(403,"Reminder owner mismatch.") }
	id := r.PathValue("reminder")
	if !nativeReminderID.MatchString(id) { return fail(404,"Reminder unavailable.") }
	ctx := r.Context()
	tx,err := s.db.BeginTx(ctx,nil)
	if err != nil { return err }
	defer tx.Rollback()
	if err = lockAccounts(ctx,tx,owner); err != nil { return err }
	if err = validSession(ctx,tx,r,owner); err != nil { return err }
	if err = nativeRemindersReady(ctx,tx); err != nil { return err }
	receipt := map[string]any{"reminderVersion":1,"ownerId":owner,"reminderId":id,"ok":true}
	if cancel {
		res,err := tx.ExecContext(ctx,`UPDATE native_reminders SET cancelled_at=coalesce(cancelled_at,clock_timestamp()),
 note='',message_id=NULL WHERE account_id=$1 AND id=$2`,owner,id)
		if err != nil { return err }
		count,err := res.RowsAffected()
		if err != nil { return err }
		if count!=1 { return fail(404,"Reminder unavailable.") }
		if _,err = tx.ExecContext(ctx,`UPDATE native_reminder_operations SET request_digest=''
 WHERE account_id=$1 AND reminder_id=$2`,owner,id); err != nil { return err }
		receipt["state"] = "cancelled"
	} else {
		var at time.Time
		err = tx.QueryRowContext(ctx,`UPDATE native_reminders SET fired_at=coalesce(fired_at,clock_timestamp())
 WHERE id=$1 AND account_id=$2 AND cancelled_at IS NULL RETURNING fired_at`,id,owner).Scan(&at)
		if errors.Is(err,sql.ErrNoRows) { return fail(404,"Reminder unavailable.") }
		if err != nil { return err }
		receipt["state"],receipt["firedAt"] = "resolved",at
	}
	if err = tx.Commit(); err != nil { return err }
	respond(w,200,receipt)
	return nil
}

func (s *server) resolveNativeReminder(w http.ResponseWriter,r *http.Request) error {
	return s.changeNativeReminder(w,r,false)
}

func (s *server) cancelNativeReminder(w http.ResponseWriter,r *http.Request) error {
	return s.changeNativeReminder(w,r,true)
}
