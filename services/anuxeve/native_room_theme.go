package main

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"errors"
	"net/http"
	"strings"
	"time"
)

const nativeRoomThemeStamp = "chat.convThemes:"
const nativeRoomThemeKey = "chat.convThemes"

type nativeRoomThemeValue struct {
	Wallpaper string `json:"wallpaper"`
	Tint string `json:"tint,omitempty"`
}

type nativeRoomThemeState struct {
	Version int `json:"version"`
	OwnerID string `json:"ownerId"`
	RoomID string `json:"roomId"`
	Revision int64 `json:"revision"`
	SettingsRevision int64 `json:"settingsRevision"`
	Theme *nativeRoomThemeValue `json:"theme"`
}

type nativeRoomThemeResult struct {
	nativeRoomThemeState
	ClientID string `json:"clientId"`
	ExpectedRevision int64 `json:"expectedRevision"`
	AppliedRevision int64 `json:"appliedRevision"`
	RequestedTheme *nativeRoomThemeValue `json:"requestedTheme"`
	Replayed bool `json:"replayed"`
}

func nativeRoomThemeRoom(ctx context.Context, tx *sql.Tx, owner, room string, write bool) error {
	if !themeRoomRE.MatchString(room) || oneOf(room,"constructor","prototype") {
		return fail(404, "Chat theme unavailable.")
	}
	var found string
	q := "SELECT r.id FROM rooms r WHERE r.id=$2 AND " + nativeRoomVisible("$1")
	if write { q += " FOR SHARE OF r" }
	err := tx.QueryRowContext(ctx,q,owner,room).Scan(&found)
	if errors.Is(err,sql.ErrNoRows) { return fail(404, "Chat theme unavailable.") }
	if err != nil { return err }
	if nativeNotebookID(room) { return nativeNotebookOwner(ctx,tx,owner,room) }
	return nil
}

func loadNativeRoomTheme(ctx context.Context,tx *sql.Tx,owner,room string)(nativeRoomThemeState,map[string]*nativeRoomThemeValue,error) {
	state := nativeRoomThemeState{Version:1,OwnerID:owner,RoomID:room}
	m := map[string]*nativeRoomThemeValue{}
	var raw []byte
	err := tx.QueryRowContext(ctx,`SELECT COALESCE((SELECT revision FROM native_settings_stamps WHERE account_id=$1 AND field=$2),0),
		COALESCE((SELECT revision FROM native_settings WHERE account_id=$1),0),
		COALESCE((SELECT extras->'chat.convThemes' FROM native_settings WHERE account_id=$1),'{}'::jsonb)`,
		owner,nativeRoomThemeStamp+room).Scan(&state.Revision,&state.SettingsRevision,&raw)
	if err != nil { return state,nil,err }
	if err = json.Unmarshal(raw,&m); err != nil { return state,nil,err }
	if m == nil { m = map[string]*nativeRoomThemeValue{} }
	state.Theme = m[room]
	return state,m,nil
}

func (s *server) nativeRoomTheme(w http.ResponseWriter,r *http.Request) error {
	privateNativeMessageResponse(w)
	ctx := r.Context()
	owner,err := s.actor(r)
	if err != nil { return err }
	room := r.PathValue("room")
	if r.Method == http.MethodGet {
		tx,err := s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
		if err != nil { return err }
		defer tx.Rollback()
		if err = validSession(ctx,tx,r,owner); err != nil { return err }
		if err = nativeRoomThemeRoom(ctx,tx,owner,room,false); err != nil { return err }
		state,_,err := loadNativeRoomTheme(ctx,tx,owner,room)
		if err != nil { return err }
		if err = tx.Commit(); err != nil { return err }
		respond(w,200,state)
		return nil
	}

	var in struct {
		ClientID string `json:"clientId"`
		Expected *int64 `json:"expectedRevision"`
		Reviewed json.RawMessage `json:"reviewedTheme"`
		Theme json.RawMessage `json:"theme"`
	}
	if err = decode(w,r,&in); err != nil { return err }
	if !clientIDRE.MatchString(in.ClientID) || in.Expected == nil || *in.Expected < 0 {
		return fail(400,"Review the current chat theme before saving.")
	}
	choice,err := decodeNativeRoomTheme(room,in.Theme)
	if err!=nil{return err}
	reviewed,err := decodeNativeRoomTheme(room,in.Reviewed)
	if err!=nil{return err}

	encoded,err := json.Marshal(struct{Room string; Expected int64; Theme,Reviewed *nativeRoomThemeValue}{room,*in.Expected,choice,reviewed})
	if err != nil { return err }
	hash := sha256.Sum256(encoded)
	digest := hex.EncodeToString(hash[:])
	op := nativeRoomThemeStamp+in.ClientID
	tx,err := s.db.BeginTx(ctx,nil)
	if err != nil { return err }
	defer tx.Rollback()
	if err = lockAccounts(ctx,tx,owner); err != nil { return err }
	if err = validSession(ctx,tx,r,owner); err != nil { return err }
	if err = nativeRoomThemeRoom(ctx,tx,owner,room,true); err != nil { return err }
	state,m,err := loadNativeRoomTheme(ctx,tx,owner,room)
	if err != nil { return err }
	var existingDigest string
	var record []byte
	err = tx.QueryRowContext(ctx,`SELECT digest,receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,owner,op).Scan(&existingDigest,&record)
	if err == nil {
		if existingDigest != digest { return fail(409,"Chat theme operation already used.") }
		var prior nativeRoomThemeResult
		if err = json.Unmarshal(record,&prior); err != nil { return err }
		prior.nativeRoomThemeState = state
		prior.Replayed = true
		if err = tx.Commit(); err != nil { return err }
		respond(w,200,prior)
		return nil
	}
	if !errors.Is(err,sql.ErrNoRows) { return err }
	if state.Revision != *in.Expected || !sameNativeRoomTheme(state.Theme,reviewed) {
		respond(w,409,map[string]any{"code":"room_theme_review_changed","error":"This chat theme changed. Review the current choice before saving."})
		return nil
	}
	if choice == nil { delete(m,room) } else { m[room] = choice }
	reclaimed, err := reclaimUnavailableRoomThemes(ctx, tx, owner, room, m)
	if err != nil { return err }
	if len(m)>48 { return fail(409,"You can customize 48 active chats. Reset the theme in another chat to make room.") }
	rev,err := nextSettingsRevision(ctx,tx,owner)
	if err != nil { return err }
	var priorExtras []byte
	if err=tx.QueryRowContext(ctx,`SELECT extras FROM native_settings WHERE account_id=$1`,owner).Scan(&priorExtras);err!=nil{return err}
	extras:=map[string]any{}
	if err=json.Unmarshal(priorExtras,&extras);err!=nil{return err}
	if extras==nil{extras=map[string]any{}}
	extras[nativeRoomThemeKey]=m
	raw,err := json.Marshal(extras)
	if err != nil { return err }
	if choice!=nil&&len(raw)>4096{return fail(409,"Reset another chat theme before adding this one.")}
	if _,err = tx.ExecContext(ctx,`UPDATE native_settings SET extras=$2::jsonb WHERE account_id=$1`,owner,string(raw)); err != nil { return err }
	at := time.Now().UTC()
	if err = stampSetting(ctx,tx,owner,nativeRoomThemeStamp+room,in.ClientID,at,rev); err != nil { return err }
	// An old reviewed write must not resurrect an automatically reclaimed
	// preference if the same former member later rejoins that group.
	for _, discarded := range reclaimed {
		if err = stampSetting(ctx, tx, owner, nativeRoomThemeStamp+discarded, in.ClientID, at, rev); err != nil { return err }
	}
	if err = stampSetting(ctx,tx,owner,nativeRoomThemeKey,in.ClientID,at,rev); err != nil { return err }
	state.Revision = rev
	state.SettingsRevision = rev
	state.Theme = choice
	out := nativeRoomThemeResult{nativeRoomThemeState:state,ClientID:in.ClientID,ExpectedRevision:*in.Expected,AppliedRevision:rev,RequestedTheme:choice}
	saved,err := json.Marshal(out)
	if err != nil { return err }
	if _,err = tx.ExecContext(ctx,`INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)`,owner,op,digest,string(saved)); err != nil { return err }
	if _,err = tx.ExecContext(ctx,`INSERT INTO account_events(account_id) VALUES($1)`,owner); err != nil { return err }
	if err = tx.Commit(); err != nil { return err }
	respond(w,200,out)
	return nil
}

// Only reclaim themes with no live ownership: missing/retired rooms, a
// former group membership, or an unrelated legacy room preference. A temporary
// read failure or block is not a reason to erase a saved theme. The caller
// serializes all writes for the account and stamps changes in one revision.
func reclaimUnavailableRoomThemes(ctx context.Context, tx *sql.Tx, owner, reviewedRoom string, themes map[string]*nativeRoomThemeValue) ([]string, error) {
	if len(themes) == 0 { return nil, nil }
	keys := make([]string, 0, len(themes))
	for room := range themes { if room != reviewedRoom { keys = append(keys, room) } }
	raw, err := json.Marshal(keys)
	if err != nil { return nil, err }
	rows, err := tx.QueryContext(ctx, `
		SELECT candidate.id
		FROM jsonb_array_elements_text($2::jsonb) AS candidate(id)
		LEFT JOIN rooms r ON r.id=candidate.id
		LEFT JOIN native_group_members gm ON gm.room_id=r.id AND gm.account_id=$1
		WHERE r.id IS NULL OR r.retired_at IS NOT NULL
		   OR (r.group_name IS NOT NULL AND (gm.account_id IS NULL OR gm.left_at IS NOT NULL))
		   OR (r.group_name IS NULL AND r.low_id<>$1 AND r.high_id<>$1)
		ORDER BY candidate.id`, owner, string(raw))
	if err != nil { return nil, err }
	defer rows.Close()
	var reclaimed []string
	for rows.Next() {
		var room string
		if err = rows.Scan(&room); err != nil { return nil, err }
		reclaimed = append(reclaimed, room)
	}
	if err = rows.Err(); err != nil { return nil, err }
	for _, room := range reclaimed { delete(themes, room) }
	return reclaimed, nil
}

func decodeNativeRoomTheme(room string,data json.RawMessage)(*nativeRoomThemeValue,error) {
	var out *nativeRoomThemeValue
	if len(data)==0||len(data)>100||json.Unmarshal(data,&out)!=nil{
		return nil,fail(400,"Invalid chat theme.")
	}
	if out==nil{return nil,nil}
	var raw map[string]any
	if err:=json.Unmarshal(data,&raw);err!=nil||!settingValue(nativeRoomThemeKey,map[string]any{room:raw}){
		return nil,fail(400,"Invalid chat wallpaper or accent.")
	}
	return out,nil
}

func sameNativeRoomTheme(left,right *nativeRoomThemeValue)bool {
	if left==nil||right==nil{return left==right}
	return *left==*right
}

// A full-map write from an older client cannot prove which room the person
// saw. Retain the values and resets of individually reviewed rooms, including
// rooms absent from that caller's old snapshot. Unreviewed entries retain the
// old client's existing contract.
func keepReviewedNativeRoomThemes(ctx context.Context,tx *sql.Tx,owner string,current,value any)(any,error) {
	old,_ := current.(map[string]any)
	in,ok := value.(map[string]any)
	if !ok { return nil,fail(400,"Invalid chat themes.") }
	next := make(map[string]any,len(in))
	union := make(map[string]bool,len(in)+len(old))
	for room,theme := range in { next[room]=theme; union[room]=true }
	for room := range old { union[room]=true }
	ids := make([]string,0,len(union));for room := range union { ids=append(ids,room) }
	keys,err := json.Marshal(ids);if err!=nil{return nil,err}
	rows,err := tx.QueryContext(ctx,`SELECT field FROM native_settings_stamps WHERE account_id=$1
		AND field IN (SELECT $2::text || item FROM jsonb_array_elements_text($3::jsonb) AS keys(item))`,owner,nativeRoomThemeStamp,string(keys))
	if err!=nil{return nil,err};defer rows.Close()
	for rows.Next() {
		var field string;if err=rows.Scan(&field);err!=nil{return nil,err}
		room:=strings.TrimPrefix(field,nativeRoomThemeStamp)
		if theme,ok:=old[room];ok{next[room]=theme}else{delete(next,room)}
	}
	if err=rows.Err();err!=nil{return nil,err}
	if !settingValue(nativeRoomThemeKey,next){return nil,fail(409,"Review your current chat themes before saving.")}
	return next,nil
}
