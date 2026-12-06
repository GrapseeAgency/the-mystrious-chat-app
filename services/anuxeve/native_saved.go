package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "regexp"
 "strconv"
 "time"
)

type nativeSavedReceipt struct{
 Version int `json:"savedReceiptVersion"`
 UserID string `json:"userId"`
 MessageID string `json:"messageId"`
 Saved bool `json:"saved"`
 At *time.Time `json:"savedAt"`
 Revision string `json:"revision"`
 Visible bool `json:"visible"`
 ClientID string `json:"clientId,omitempty"`
 Outcome string `json:"outcome,omitempty"`
}

type nativeSavedInput struct{
 Owner string `json:"userId"`
 Saved *bool `json:"saved"`
 ClientID *string `json:"clientId,omitempty"`
 Expected *string `json:"expectedRevision,omitempty"`
 Predecessor *string `json:"predecessorClientId,omitempty"`
}

// Saved is a detached library, not an alternate reveal player or a way
// to preserve content intended to disappear. Replies need the same live,
// non-disappearing original root as their native room presentation.
const nativeSavedLive = `NOT m.native_view_once AND m.deleted_at IS NULL AND m.expires_at IS NULL
 AND m.effect NOT IN ('magic','explosive','whisperline')
 AND (m.native_parent_id IS NULL OR EXISTS(
   SELECT 1 FROM messages root WHERE root.id=m.native_parent_id AND root.room_id=m.room_id
    AND root.native_parent_id IS NULL AND root.deleted_at IS NULL AND root.expires_at IS NULL
 ))`

var nativeSavedRevision=regexp.MustCompile("^(0|[1-9][0-9]{0,39})$")

func nativeSavedSnapshot(ctx context.Context,tx *sql.Tx,owner,id string)(nativeSavedReceipt,error){
 state:=nativeSavedReceipt{Version:2,UserID:owner,MessageID:id,Revision:"0"}
 var revision int64
 err:=tx.QueryRowContext(ctx,"SELECT revision,saved_at FROM native_saved_state WHERE account_id=$1 AND message_id=$2",owner,id).Scan(&revision,&state.At)
 if errors.Is(err,sql.ErrNoRows){return state,nil}
 if err!=nil{return state,err}
 state.Revision=strconv.FormatInt(revision,10)
 state.Saved=state.At!=nil
 if state.Saved{
  err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM messages m JOIN rooms r ON r.id=m.room_id WHERE m.id=$2 AND "+nativeRoomVisible("$1")+" AND "+nativeSavedLive+")",owner,id).Scan(&state.Visible)
 }
 return state,err
}

func(s *server) nativeSavedStates(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 if owner!=r.PathValue("peer"){return fail(http.StatusForbidden,"Account mismatch.")}
 var input struct{IDs *[]string `json:"ids"`}
 if err=decode(w,r,&input);err!=nil{return err}
 if input.IDs==nil||len(*input.IDs)>100{return fail(http.StatusBadRequest,"Request at most 100 distinct message identities.")}
 seen:=make(map[string]bool,len(*input.IDs))
 for _,id:=range *input.IDs{
  if seen[id]||!nativeCursorID.MatchString(id){return fail(http.StatusBadRequest,"Invalid saved-state message identities.")}
  seen[id]=true
 }
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 states:=make([]nativeSavedReceipt,0,len(*input.IDs))
 for _,id:=range *input.IDs{
  state,err:=nativeSavedSnapshot(ctx,tx,owner,id);if err!=nil{return err}
  states=append(states,state)
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,http.StatusOK,map[string]any{"savedStateVersion":2,"userId":owner,"states":states})
 return nil
}

// A put needs the room lock, making access and lifetime checks serialize
// with retirement and posting. A removal affects only the owner's bookmark.
func lockSavedWrite(ctx context.Context,tx *sql.Tx,r *http.Request,owner,id string,want bool)(bool,error){
 if want{
  var room string
  err:=tx.QueryRowContext(ctx,"SELECT room_id FROM messages WHERE id=$1",id).Scan(&room)
  if err!=nil&&!errors.Is(err,sql.ErrNoRows){return false,err}
  if err==nil{
   err=lockRoom(ctx,tx,r,owner,room,false)
   if err==nil{
    var available string
    err=tx.QueryRowContext(ctx,"SELECT m.id FROM messages m WHERE m.id=$1 AND m.room_id=$2 AND "+nativeSavedLive+" FOR UPDATE",id,room).Scan(&available)
    if errors.Is(err,sql.ErrNoRows){return false,nil}
    return err==nil,err
   }
   var verdict apiError
   if !errors.As(err,&verdict)||verdict.Status!=http.StatusNotFound{return false,err}
  }
 }
 if err:=lockAccounts(ctx,tx,owner);err!=nil{return false,err}
 if err:=validSession(ctx,tx,r,owner);err!=nil{return false,err}
 return !want,nil
}

func(s *server) nativeMutateSaved(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 id:=r.PathValue("message")
 var input nativeSavedInput
 if err=decode(w,r,&input);err!=nil{return err}
 if input.Owner!=owner{return fail(http.StatusForbidden,"Account mismatch.")}
 if input.Saved==nil||!nativeCursorID.MatchString(id){return fail(http.StatusBadRequest,"Specify a message and desired saved state.")}
 want:=*input.Saved
 v2:=input.ClientID!=nil||input.Expected!=nil||input.Predecessor!=nil
 var clientID,expected,predecessor,digest string
 if v2{
  if input.ClientID==nil||!nativeCursorID.MatchString(*input.ClientID)||(input.Expected==nil)==(input.Predecessor==nil){
   return fail(http.StatusBadRequest,"A stable action identity and one revision or predecessor are required.")
  }
  clientID=*input.ClientID
  if input.Expected!=nil{
   expected=*input.Expected
   if !nativeSavedRevision.MatchString(expected){return fail(http.StatusBadRequest,"Invalid bookmark revision.")}
  }else{
   predecessor=*input.Predecessor
   if !nativeCursorID.MatchString(predecessor)||predecessor==clientID{return fail(http.StatusBadRequest,"Invalid bookmark predecessor.")}
  }
  digest=s.digest("native-saved-operation-v1",id,strconv.FormatBool(want),expected,predecessor)
 }

 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 available,err:=lockSavedWrite(ctx,tx,r,owner,id,want);if err!=nil{return err}
 current,err:=nativeSavedSnapshot(ctx,tx,owner,id);if err!=nil{return err}
 finish:=func(state nativeSavedReceipt)error{
  if err:=tx.Commit();err!=nil{return err}
  respond(w,http.StatusOK,state)
  return nil
 }
 record:=func(state nativeSavedReceipt,outcome string)error{
  revision,err:=strconv.ParseInt(state.Revision,10,64)
  if err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"INSERT INTO native_saved_operations(account_id,client_id,message_id,digest,revision,outcome) VALUES($1,$2,$3,$4,$5,$6)",owner,clientID,id,digest,revision,outcome);err!=nil{return err}
  state.ClientID,state.Outcome=clientID,outcome
  return finish(state)
 }
 if v2{
  var storedID,storedDigest,priorOutcome string
  var priorRevision int64
  err=tx.QueryRowContext(ctx,"SELECT message_id,digest,revision,outcome FROM native_saved_operations WHERE account_id=$1 AND client_id=$2",owner,clientID).Scan(&storedID,&storedDigest,&priorRevision,&priorOutcome)
  if err==nil{
   if storedID!=id||storedDigest!=digest{return fail(http.StatusConflict,"Bookmark action identity already used.")}
   if priorOutcome=="applied"&&(current.Saved!=want||current.Revision!=strconv.FormatInt(priorRevision,10)){priorOutcome="superseded"}
   current.ClientID,current.Outcome=clientID,priorOutcome
   return finish(current)
  }
  if !errors.Is(err,sql.ErrNoRows){return err}
  if predecessor!=""{
   err=tx.QueryRowContext(ctx,"SELECT message_id,revision,outcome FROM native_saved_operations WHERE account_id=$1 AND client_id=$2",owner,predecessor).Scan(&storedID,&priorRevision,&priorOutcome)
   if errors.Is(err,sql.ErrNoRows){return fail(http.StatusConflict,"The preceding bookmark action must finish first.")}
   if err!=nil{return err}
   if storedID!=id{return fail(http.StatusBadRequest,"Bookmark predecessor belongs to another message.")}
   if priorOutcome!="conflict"{expected=strconv.FormatInt(priorRevision,10)}
  }
  if expected!=current.Revision{return record(current,"conflict")}
  if !available{return record(current,"rejected")}
 }else if !available{return fail(http.StatusNotFound,"Message unavailable.")}

 // Saving an already saved item keeps its original saved timestamp.
 _,err=tx.ExecContext(ctx,`INSERT INTO native_saved_state(account_id,message_id,revision,saved_at)
  VALUES($1,$2,1,CASE WHEN $3 THEN clock_timestamp() ELSE NULL END)
  ON CONFLICT(account_id,message_id) DO UPDATE SET
   revision=native_saved_state.revision+1,
   saved_at=CASE WHEN $3 THEN coalesce(native_saved_state.saved_at,excluded.saved_at) ELSE NULL END`,owner,id,want)
 if err!=nil{return err}
 next,err:=nativeSavedSnapshot(ctx,tx,owner,id);if err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
 if v2{return record(next,"applied")}
 next.Version=1
 return finish(next)
}

type nativeSavedHit struct{
 ID,Room,Title string
 Group bool
 At time.Time
 Revision int64
}

func(s *server) nativeSavedLibrary(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 if owner!=r.PathValue("peer"){return fail(http.StatusForbidden,"Account mismatch.")}
 q:=r.URL.Query()
 limit:=100
 if q.Has("limit"){
  limit,err=strconv.Atoi(q.Get("limit"));if err!=nil||limit<1||limit>100{return fail(http.StatusBadRequest,"Choose a page size from 1 to 100.")}
 }
 scope:=s.digest("native-saved-list-v1",owner)
 cursor:=nativeSearchCursor{Version:1,Scope:scope,Expires:time.Now().UTC().Add(20*time.Minute)}
 if q.Has("cursor"){
  cursor,err=s.readNativeSearchCursor(q.Get("cursor"),scope)
  if err!=nil{return fail(http.StatusBadRequest,"Invalid saved-library cursor. Start a new refresh.")}
 }
 ctx,cancel:=context.WithTimeout(r.Context(),12*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,`SELECT s.message_id,r.id,s.saved_at,s.revision,r.group_name IS NOT NULL,
  coalesce(nullif(r.group_name,''),peer.name,'Direct message')
  FROM native_saved_state s JOIN messages m ON m.id=s.message_id JOIN rooms r ON r.id=m.room_id
  LEFT JOIN accounts peer ON peer.id=CASE WHEN r.low_id=$1 THEN r.high_id WHEN r.high_id=$1 THEN r.low_id END
  WHERE s.account_id=$1 AND s.saved_at IS NOT NULL AND `+nativeRoomVisible("$1")+" AND "+nativeSavedLive+`
  AND ($2::text='' OR (s.saved_at,s.message_id COLLATE "C")<($3::timestamptz,$2::text COLLATE "C"))
  ORDER BY s.saved_at DESC,s.message_id COLLATE "C" DESC LIMIT $4`,owner,cursor.Before.ID,cursor.Before.CreatedAt,limit+1)
 if err!=nil{return err};defer rows.Close()
 hits:=make([]nativeSavedHit,0,limit+1)
 for rows.Next(){
  var hit nativeSavedHit
  if err=rows.Scan(&hit.ID,&hit.Room,&hit.At,&hit.Revision,&hit.Group,&hit.Title);err!=nil{return err}
  hits=append(hits,hit)
 }
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 more:=len(hits)>limit
 if more{hits=hits[:limit]}
 type savedRendered struct{ row map[string]any; expires *time.Time }
 rendered:=[]savedRendered{}
 for _,hit:=range hits{
  msg,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE id=$1 AND room_id=$2",hit.ID,hit.Room))
  if err!=nil{return err}
  if msg.DeletedAt!=nil||(msg.ExpiresAt!=nil&&!msg.ExpiresAt.After(time.Now())){continue}
  wire,err:=nativeMessage(ctx,tx,hit.Room,owner,msg);if err!=nil{return err}
  rendered=append(rendered,savedRendered{row:map[string]any{"message":wire,"conversation":map[string]any{"id":hit.Room,"name":hit.Title,"isGroup":hit.Group},
   "savedAt":nativeStamp(hit.At),"revision":strconv.FormatInt(hit.Revision,10)},expires:msg.ExpiresAt})
 }
 var next any
 if more{
  tail:=hits[len(hits)-1]
  cursor.Before=nativeHistoryPosition{ID:tail.ID,CreatedAt:tail.At.UTC()}
  next,err=s.nativeSearchToken(cursor);if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 items:=[]map[string]any{}
 at:=time.Now()
 for _,item:=range rendered{if item.expires==nil||item.expires.After(at){items=append(items,item.row)}}
 respond(w,http.StatusOK,map[string]any{"feedPageVersion":1, "savedPageScopeVersion":1,"savedContentPolicyVersion":1,"ownerId":owner,"requestCursor":q.Get("cursor"),"items":items,"nextCursor":next,"hasMore":more})
 return nil
}
