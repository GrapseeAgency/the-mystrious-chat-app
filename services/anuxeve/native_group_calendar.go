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

var nativeGroupCalendarEventID = regexp.MustCompile(`^ge_[a-f0-9]{32}$`)

type nativeCalendarRSVP struct {
	ID string `json:"id"`
	Event string `json:"eventId"`
	Owner string `json:"userId"`
	Name string `json:"name"`
	Status string `json:"status"`
	CheckedInAt *time.Time `json:"checkedInAt"`
}
type nativeCalendarEvent struct {
	ID string `json:"id"`
	Room string `json:"conversationId"`
	Creator *string `json:"createdById"`
	CreatorName *string `json:"createdByName"`
	Title string `json:"title"`
	Description string `json:"description"`
	Location string `json:"location"`
	StartsAt time.Time `json:"startsAt"`
	CreatedAt time.Time `json:"-"`
	RSVPs []nativeCalendarRSVP `json:"rsvps"`
	Counts map[string]int `json:"counts"`
	MyStatus *string `json:"myStatus"`
}

func nativeCalendarAvailable(ctx context.Context, tx *sql.Tx) error {
	var ready bool
	if err := tx.QueryRowContext(ctx, `SELECT to_regclass('native_group_calendar_events') IS NOT NULL
 AND to_regclass('native_group_calendar_operations') IS NOT NULL
 AND to_regclass('native_group_calendar_rsvps') IS NOT NULL
 AND to_regclass('native_group_calendar_revisions') IS NOT NULL`).Scan(&ready); err != nil {
		return err
	}
	if !ready {
		return fail(503,"Group calendar is not available yet.")
	}
	return nil
}

func nativeCalendarRevision(ctx context.Context, tx *sql.Tx, room string) (int64,error) {
	var rev int64
	err := tx.QueryRowContext(ctx, `SELECT coalesce((SELECT rev FROM native_group_calendar_revisions WHERE room_id=$1),0)`, room).Scan(&rev)
	return rev,err
}

// The projection never leaks former-member attendance. RSVP tallies use the
// same currently eligible roster as the serialized entries, including on action
// receipts. The enclosing transaction holds a consistent read or room lock.
const nativeCalendarProjection = `SELECT e.id,e.room_id,e.title,e.description,e.location,e.starts_at,e.created_at,
 a.id,a.name,coalesce(v.rsvps,'[]'::jsonb)
 FROM native_group_calendar_events e
 LEFT JOIN native_group_members creator ON creator.room_id=e.room_id AND creator.account_id=e.creator_id AND creator.left_at IS NULL
 LEFT JOIN accounts a ON a.id=creator.account_id
 LEFT JOIN LATERAL (
 SELECT jsonb_agg(jsonb_build_object('id',p.id,'eventId',p.event_id,'userId',p.account_id,'name',u.name,
  'status',p.status,'checkedInAt',to_char(p.checked_in_at AT TIME ZONE 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US"Z"')) ORDER BY p.created_at,p.id) AS rsvps
 FROM native_group_calendar_rsvps p
 JOIN native_group_members m ON m.room_id=e.room_id AND m.account_id=p.account_id AND m.left_at IS NULL
 JOIN accounts u ON u.id=p.account_id
 WHERE p.event_id=e.id
 ) v ON true`

type nativeCalendarScanner interface { Scan(...any) error }

func readNativeCalendarEvent(row nativeCalendarScanner, owner string) (nativeCalendarEvent,error) {
	var event nativeCalendarEvent
	var payload []byte
	err := row.Scan(&event.ID,&event.Room,&event.Title,&event.Description,&event.Location,&event.StartsAt,&event.CreatedAt,
		&event.Creator,&event.CreatorName,&payload)
	if err != nil {
		return event,err
	}
	if err = json.Unmarshal(payload,&event.RSVPs); err != nil {
		return event,err
	}
	event.Counts = map[string]int{"going":0,"maybe":0,"no":0}
	for _, rsvp := range event.RSVPs {
		event.Counts[rsvp.Status]++
		if rsvp.Owner == owner {
			status := rsvp.Status
			event.MyStatus = &status
		}
	}
	return event,nil
}

func (s *server) nativeGroupCalendar(w http.ResponseWriter, r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err != nil {
		return err
	}
	q,room := r.URL.Query(),r.PathValue("room")
	if q.Get("userId") != owner {
		return fail(403,"Calendar owner mismatch.")
	}
	if !groupCallRoom(room) {
		return fail(404,"Group unavailable.")
	}
	paged := q.Has("limit")
	limit := 50
	if paged {
		limit,err = strconv.Atoi(q.Get("limit"))
		if err != nil || limit < 1 || limit > 60 {
			return fail(400,"Choose a page size from 1 to 60.")
		}
	}
	var edgeTime any
	edgeID := ""
	if q.Has("cursor") {
		at,id,ok := strings.Cut(q.Get("cursor"),".")
		n,e := strconv.ParseInt(at,10,64)
		if !paged || !ok || e != nil || n <= 0 || !nativeGroupCalendarEventID.MatchString(id) {
			return fail(400,"Invalid calendar continuation.")
		}
		edgeTime,edgeID = time.UnixMicro(n).UTC(),id
	}
	ctx := r.Context()
	tx,err := s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx,tx,r,owner); err != nil {
		return err
	}
	var allowed bool
	if err = tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND r.group_name IS NOT NULL AND `+
		nativeRoomVisible("$2")+`)`, room,owner).Scan(&allowed); err != nil {
		return err
	}
	if !allowed {
		return fail(404,"Group unavailable.")
	}
	if err = nativeCalendarAvailable(ctx,tx); err != nil {
		return err
	}
	var admin bool
	if err = tx.QueryRowContext(ctx,`SELECT role='admin' FROM native_group_members
 WHERE room_id=$1 AND account_id=$2 AND left_at IS NULL`,room,owner).Scan(&admin); err != nil {
		return err
	}
	rev,err := nativeCalendarRevision(ctx,tx,room)
	if err != nil {
		return err
	}
	var rows *sql.Rows
	if paged {
		rows,err = tx.QueryContext(ctx,nativeCalendarProjection+`
 WHERE e.room_id=$1 AND ($2::timestamptz IS NULL OR (e.created_at,e.id)<($2::timestamptz,$3::text))
 ORDER BY e.created_at DESC,e.id DESC LIMIT $4`,room,edgeTime,edgeID,limit+1)
	} else {
		rows,err = tx.QueryContext(ctx,nativeCalendarProjection+`
 WHERE e.room_id=$1
 ORDER BY (e.starts_at<now()),CASE WHEN e.starts_at>=now() THEN e.starts_at END ASC,
 CASE WHEN e.starts_at<now() THEN e.starts_at END DESC,e.id ASC LIMIT $2`,room,limit)
	}
	if err != nil {
		return err
	}
	defer rows.Close()
	events := make([]nativeCalendarEvent,0,limit)
	for rows.Next() {
		row,err := readNativeCalendarEvent(rows,owner)
		if err != nil {
			return err
		}
		events = append(events,row)
	}
	if err = rows.Err(); err != nil {
		return err
	}
	rows.Close()
	var next *string
	if paged && len(events)>limit {
		events = events[:limit]
		last := events[limit-1]
		token := strconv.FormatInt(last.CreatedAt.UnixMicro(),10)+"."+last.ID
		next = &token
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w,200,map[string]any{"calendarVersion":1,"ownerId":owner,"conversationId":room,
		"events":events,"eventsRev":rev,"canManageEvents":admin,"hasMore":next != nil,"nextCursor":next})
	return nil
}

type nativeCalendarCreateInput struct {
	Owner string `json:"userId"`
	Title string `json:"title"`
	StartsAt string `json:"startsAt"`
	Description string `json:"description"`
	Location string `json:"location"`
	ClientID string `json:"clientId"`
}

func bumpNativeCalendarRevision(ctx context.Context, tx *sql.Tx, room string) (int64,error) {
	var rev int64
	err := tx.QueryRowContext(ctx,`INSERT INTO native_group_calendar_revisions(room_id,rev) VALUES($1,1)
 ON CONFLICT(room_id) DO UPDATE SET rev=native_group_calendar_revisions.rev+1 RETURNING rev`,room).Scan(&rev)
	return rev,err
}

func (s *server) createNativeGroupCalendarEvent(w http.ResponseWriter,r *http.Request) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err != nil { return err }
	room := r.PathValue("room")
	if !groupCallRoom(room) { return fail(404,"Group unavailable.") }
	var b nativeCalendarCreateInput
	if err = decode(w,r,&b); err != nil { return err }
	if b.Owner != owner { return fail(403,"Calendar owner mismatch.") }
	b.Title,b.Description,b.Location = strings.TrimSpace(b.Title),strings.TrimSpace(b.Description),strings.TrimSpace(b.Location)
	at,err := time.Parse(time.RFC3339Nano,strings.TrimSpace(b.StartsAt))
	if err != nil || at.Year()<1 || at.Year()>9999 || !clientIDRE.MatchString(b.ClientID) ||
		b.Title=="" || utf8.RuneCountInString(b.Title)>120 || utf8.RuneCountInString(b.Description)>1000 ||
		utf8.RuneCountInString(b.Location)>200 || strings.ContainsRune(b.Title+b.Description+b.Location,0) {
		return fail(400,"Invalid title, date, description, location or operation identity.")
	}
	at = at.UTC().Truncate(time.Millisecond)
	canonical,_ := json.Marshal([]string{room,b.Title,at.Format(time.RFC3339Nano),b.Description,b.Location})
	digest := fmt.Sprintf("%x",sha256.Sum256(canonical))
	ctx := r.Context()
	if err = s.throttle(ctx,"native-calendar-create",owner,20,time.Minute); err != nil { return err }
	tx,err := s.db.BeginTx(ctx,nil)
	if err != nil { return err }
	defer tx.Rollback()
	if err = lockNativeGroup(ctx,tx,r,owner,room,false); err != nil { return err }
	if err = nativeCalendarAvailable(ctx,tx); err != nil { return err }
	var id, previousRoom, previousDigest string
	err = tx.QueryRowContext(ctx,`SELECT event_id,room_id,request_digest FROM native_group_calendar_operations
 WHERE account_id=$1 AND client_id=$2`,owner,b.ClientID).Scan(&id,&previousRoom,&previousDigest)
	replay := err==nil
	if replay {
		if previousRoom!=room { return fail(409,"Calendar operation already used.") }
		if previousDigest=="" {
			if err = tx.Commit(); err != nil { return err }
			respond(w,410,map[string]any{"error":"This event was deleted.","code":"calendar_creation_gone",
				"calendarVersion":1,"ownerId":owner,"conversationId":room,"clientId":b.ClientID})
			return nil
		}
		if previousDigest!=digest { return fail(409,"Calendar operation already used for different details.") }
	} else {
		if !errors.Is(err,sql.ErrNoRows) { return err }
		var count int
		if err = tx.QueryRowContext(ctx,`SELECT count(*) FROM (
 SELECT 1 FROM native_group_calendar_events WHERE room_id=$1 AND starts_at>=now() LIMIT 200
 ) pending`,room).Scan(&count); err != nil { return err }
		if count>=200 && !at.Before(time.Now()) { return fail(409,"This group has too many upcoming events.") }
		key,err := randomHex(16)
		if err != nil { return err }
		id = "ge_"+key
		if _,err = tx.ExecContext(ctx,`INSERT INTO native_group_calendar_events(id,room_id,creator_id,title,description,location,starts_at)
 VALUES($1,$2,$3,$4,$5,$6,$7)`,id,room,owner,b.Title,b.Description,b.Location,at); err != nil { return err }
		if _,err = tx.ExecContext(ctx,`INSERT INTO native_group_calendar_operations(account_id,client_id,room_id,event_id,request_digest)
 VALUES($1,$2,$3,$4,$5)`,owner,b.ClientID,room,id,digest); err != nil { return err }
		if _,err = bumpNativeCalendarRevision(ctx,tx,room); err != nil { return err }
	}
	row,err := readNativeCalendarEvent(tx.QueryRowContext(ctx,nativeCalendarProjection+" WHERE e.id=$1 AND e.room_id=$2",id,room),owner)
	if errors.Is(err,sql.ErrNoRows) { return fail(409,"This calendar operation is not available.") }
	if err != nil { return err }
	rev,err := nativeCalendarRevision(ctx,tx,room)
	if err != nil { return err }
	if err = tx.Commit(); err != nil { return err }
	status := 201
	if replay { status = 200 }
	respond(w,status,map[string]any{"calendarVersion":1,"ownerId":owner,"conversationId":room,"clientId":b.ClientID,
		"event":row,"eventsRev":rev,"replayed":replay})
	return nil
}

type nativeCalendarActionInput struct {
	Owner string `json:"userId"`
	Status string `json:"status,omitempty"`
}

func (s *server) nativeGroupCalendarAction(w http.ResponseWriter,r *http.Request,action string) error {
	w.Header().Set("Cache-Control","private, no-store")
	owner,err := s.actor(r)
	if err != nil { return err }
	id := r.PathValue("event")
	if !nativeGroupCalendarEventID.MatchString(id) { return fail(404,"Event unavailable.") }
	var b nativeCalendarActionInput
	if action=="delete" {
		b.Owner = r.URL.Query().Get("userId")
	} else if err = decode(w,r,&b); err != nil { return err }
	if b.Owner!=owner { return fail(403,"Calendar owner mismatch.") }
	if (action=="rsvp" && !oneOf(b.Status,"going","maybe","no")) || (action=="checkin" && b.Status!="") {
		return fail(400,"Invalid RSVP status.")
	}
	ctx := r.Context()
	if err = s.throttle(ctx,"native-calendar-action",owner,90,time.Minute); err != nil { return err }
	tx,err := s.db.BeginTx(ctx,nil)
	if err != nil { return err }
	defer tx.Rollback()
	if err = nativeCalendarAvailable(ctx,tx); err != nil { return err }
	var room string
	err = tx.QueryRowContext(ctx,"SELECT room_id FROM native_group_calendar_events WHERE id=$1",id).Scan(&room)
	if errors.Is(err,sql.ErrNoRows) { return fail(404,"Event unavailable.") }
	if err != nil { return err }
	if !groupCallRoom(room) { return fail(404,"Event unavailable.") }
	if err = lockNativeGroup(ctx,tx,r,owner,room,false); err != nil { return err }
	var creator *string
	var starts time.Time
	err = tx.QueryRowContext(ctx,`SELECT creator_id,starts_at FROM native_group_calendar_events
 WHERE id=$1 AND room_id=$2 FOR UPDATE`,id,room).Scan(&creator,&starts)
	if errors.Is(err,sql.ErrNoRows) { return fail(404,"Event unavailable.") }
	if err != nil { return err }
	receipt := map[string]any{"eventReceiptVersion":1,"eventId":id,"userId":owner,"conversationId":room}
	var changed bool
	switch action {
	case "delete":
		var role string
		if err = tx.QueryRowContext(ctx,`SELECT role FROM native_group_members WHERE room_id=$1 AND account_id=$2 AND left_at IS NULL`,room,owner).Scan(&role); err != nil { return err }
		if (creator==nil || *creator!=owner) && role!="admin" { return fail(403,"Only the creator or a group admin can delete this event.") }
		if _,err = tx.ExecContext(ctx,"DELETE FROM native_group_calendar_events WHERE id=$1 AND room_id=$2",id,room); err != nil { return err }
		if _,err = tx.ExecContext(ctx,"UPDATE native_group_calendar_operations SET request_digest='' WHERE event_id=$1 AND room_id=$2",id,room); err != nil { return err }
		changed,receipt["ok"] = true,true
	case "rsvp","checkin":
		var checked *time.Time
		var status string
		err = tx.QueryRowContext(ctx,`SELECT status,checked_in_at FROM native_group_calendar_rsvps
 WHERE event_id=$1 AND account_id=$2`,id,owner).Scan(&status,&checked)
		if err!=nil && !errors.Is(err,sql.ErrNoRows) { return err }
		if action=="rsvp" && status!=b.Status {
			key,err := randomHex(16)
			if err != nil { return err }
			if _,err = tx.ExecContext(ctx,`INSERT INTO native_group_calendar_rsvps(event_id,account_id,id,status)
 VALUES($1,$2,$3,$4) ON CONFLICT(event_id,account_id) DO UPDATE SET status=excluded.status`,id,owner,"rsvp_"+key,b.Status); err != nil { return err }
			changed = true
		}
		if action=="checkin" {
			prior := checked!=nil
			if !prior {
				if !oneOf(status,"going","maybe") { return fail(409,"RSVP Going or Maybe before checking in.") }
				var now time.Time
				if err = tx.QueryRowContext(ctx,"SELECT clock_timestamp()").Scan(&now); err != nil { return err }
				if now.Before(starts.Add(-15*time.Minute)) || now.After(starts.Add(2*time.Hour)) {
					return fail(409,"Check-in is open from 15 minutes before start until two hours after.")
				}
				res,err := tx.ExecContext(ctx,`UPDATE native_group_calendar_rsvps SET checked_in_at=$3
 WHERE event_id=$1 AND account_id=$2 AND checked_in_at IS NULL AND status IN ('going','maybe')`,id,owner,now)
				if err != nil { return err }
				n,err := res.RowsAffected()
				if err != nil { return err }
				if n!=1 { return fail(409,"Attendance changed. Refresh and try again.") }
				changed = true
			}
			// The native service has no account XP economy. Version 2 confirms
			// real attendance without promising a legacy-only reward.
			receipt["eventReceiptVersion"],receipt["alreadyCheckedIn"],receipt["xpAwarded"] = 2,prior,false
		}
		event,err := readNativeCalendarEvent(tx.QueryRowContext(ctx,nativeCalendarProjection+" WHERE e.id=$1 AND e.room_id=$2",id,room),owner)
		if err != nil { return err }
		var mine *nativeCalendarRSVP
		checkedCount := 0
		for _,row := range event.RSVPs {
			if row.Owner==owner { actual := row; mine = &actual }
			if row.CheckedInAt!=nil { checkedCount++ }
		}
		if mine==nil { return fail(409,"Your event action was not confirmed.") }
		if action=="rsvp" { receipt["rsvp"],receipt["counts"] = mine,event.Counts } else { receipt["checkIn"],receipt["checkedInCount"] = mine,checkedCount }
	default:
		return fail(404,"Event action unavailable.")
	}
	var rev int64
	if changed { rev,err = bumpNativeCalendarRevision(ctx,tx,room) } else { rev,err = nativeCalendarRevision(ctx,tx,room) }
	if err != nil { return err }
	receipt["eventsRev"] = rev
	if err = tx.Commit(); err != nil { return err }
	respond(w,200,receipt)
	return nil
}

func (s *server) deleteNativeGroupCalendarEvent(w http.ResponseWriter,r *http.Request) error {
	return s.nativeGroupCalendarAction(w,r,"delete")
}
func (s *server) rsvpNativeGroupCalendarEvent(w http.ResponseWriter,r *http.Request) error {
	return s.nativeGroupCalendarAction(w,r,"rsvp")
}
func (s *server) checkinNativeGroupCalendarEvent(w http.ResponseWriter,r *http.Request) error {
	return s.nativeGroupCalendarAction(w,r,"checkin")
}
