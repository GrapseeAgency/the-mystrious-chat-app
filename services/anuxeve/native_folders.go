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
 "slices"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
)

var nativeFolderID=regexp.MustCompile(`^fd_[0-9a-f]{32}$`)

type nativeFolderRow struct {
 ID string `json:"id"`
 Name string `json:"name"`
 Icon string `json:"emoji"`
 Position int `json:"position"`
 Revision int64 `json:"rev"`
 Rooms []string `json:"conversationIds"`
 Truncated bool `json:"truncated"`
}

func nativeFoldersReady(ctx context.Context,tx *sql.Tx)error{
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_folder_lists') IS NOT NULL
 AND to_regclass('native_folders') IS NOT NULL AND to_regclass('native_folder_rooms') IS NOT NULL
 AND to_regclass('native_folder_create_ops') IS NOT NULL`).Scan(&ready)
 if err!=nil{return err};if !ready{return fail(503,"Chat folders are not available yet.")};return nil
}
func nativeFoldersRevision(ctx context.Context,tx *sql.Tx,owner string,bump bool)(int64,error){
 query:=`SELECT coalesce((SELECT revision FROM native_folder_lists WHERE account_id=$1),0)`
 if bump{query=`UPDATE native_folder_lists SET revision=revision+1 WHERE account_id=$1 RETURNING revision`}
 var rev int64;err:=tx.QueryRowContext(ctx,query,owner).Scan(&rev);return rev,err
}

var nativeFolderProjection=`SELECT f.id,f.name,f.icon,f.position,f.revision,coalesce(m.rooms,'[]'::jsonb)
 FROM native_folders f LEFT JOIN LATERAL (SELECT jsonb_agg(e.room_id ORDER BY e.position,e.room_id) AS rooms
 FROM native_folder_rooms e JOIN rooms r ON r.id=e.room_id
 WHERE e.folder_id=f.id AND `+nativeRoomVisible("f.account_id")+`) m ON true`

func readNativeFolder(row interface{Scan(...any)error})(nativeFolderRow,error){
 var item nativeFolderRow;var raw []byte
 if err:=row.Scan(&item.ID,&item.Name,&item.Icon,&item.Position,&item.Revision,&raw);err!=nil{return item,err}
 err:=json.Unmarshal(raw,&item.Rooms);return item,err
}

func(s *server) nativeFolders(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err}
 if r.URL.Query().Get("userId")!=owner{return fail(403,"Folders belong to the signed-in account.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeFoldersReady(ctx,tx);err!=nil{return err}
 revision,err:=nativeFoldersRevision(ctx,tx,owner,false);if err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,nativeFolderProjection+` WHERE f.account_id=$1 ORDER BY f.position,f.id LIMIT 25`,owner)
 if err!=nil{return err};defer rows.Close()
 folders:=[]nativeFolderRow{}
 for rows.Next(){row,err:=readNativeFolder(rows);if err!=nil{return err};folders=append(folders,row)}
 if err=rows.Err();err!=nil{return err};rows.Close()
 if len(folders)>24{return fail(409,"This folder list requires repair. No partial list was loaded.")}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"folderVersion":1,"nativeFolders":true,"userId":owner,"rev":revision,"folders":folders})
 return nil
}

type nativeFolderCreateInput struct { Owner string `json:"userId"`; Name string `json:"name"`; Icon string `json:"emoji"`; ClientID string `json:"clientId"` }
type nativeFolderChangeInput struct {
 Owner string `json:"userId"`
 Name *string `json:"name"`
 Icon *string `json:"emoji"`
 Position *int `json:"position"`
 Expected int64 `json:"expectedRevision"`
 ExpectedList *int64 `json:"expectedListRevision"`
 Rooms *[]string `json:"conversationIds"`
 PreviousRooms *[]string `json:"expectedConversationIds"`
}

func nativeFolderName(name string)bool{return name!="" && utf8.RuneCountInString(name)<=24 && !strings.ContainsRune(name,0)}
func nativeFolderIcon(icon string)string{
 if oneOf(icon,"folder","briefcase","game","heart","flame","target","music","brain"){return icon}
 return "folder"
}
func nativeFolderReceipt(owner string,rev int64)map[string]any{
 return map[string]any{"folderVersion":1,"nativeFolders":true,"userId":owner,"rev":rev}
}

func(s *server) createNativeFolder(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err}
 var b nativeFolderCreateInput;if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Folder owner mismatch.")}
 b.Name,b.Icon=strings.TrimSpace(b.Name),nativeFolderIcon(b.Icon)
 if !nativeFolderName(b.Name)||!clientIDRE.MatchString(b.ClientID){return fail(400,"Choose a folder name of 1 to 24 characters.")}
 packed,_:=json.Marshal([]string{b.Name,b.Icon});digest:=fmt.Sprintf("%x",sha256.Sum256(packed))
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-folder-create",owner,20,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeFoldersReady(ctx,tx);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,`INSERT INTO native_folder_lists(account_id) VALUES($1) ON CONFLICT DO NOTHING`,owner);err!=nil{return err}
 var id,oldDigest string
 err=tx.QueryRowContext(ctx,`SELECT folder_id,digest FROM native_folder_create_ops WHERE account_id=$1 AND client_id=$2`,owner,b.ClientID).Scan(&id,&oldDigest)
 replay:=err==nil
 if replay{
  if oldDigest=="" {
   if err=tx.Commit();err!=nil{return err}
   respond(w,410,map[string]any{"error":"This folder was deleted.","code":"folder_creation_gone","folderVersion":1,"userId":owner,"clientId":b.ClientID})
   return nil
  }
  if digest!=oldDigest{return fail(409,"This folder request already has different details.")}
 }else{
  if !errors.Is(err,sql.ErrNoRows){return err}
  var count int
  if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM native_folders WHERE account_id=$1`,owner).Scan(&count);err!=nil{return err}
  if count>=24{return fail(409,"You can save up to 24 chat folders.")}
  key,err:=randomHex(16);if err!=nil{return err}
  id="fd_"+key
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_folders(id,account_id,name,icon,position) VALUES($1,$2,$3,$4,$5)`,id,owner,b.Name,b.Icon,count);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_folder_create_ops(account_id,client_id,folder_id,digest) VALUES($1,$2,$3,$4)`,owner,b.ClientID,id,digest);err!=nil{return err}
 }
 row,err:=readNativeFolder(tx.QueryRowContext(ctx,nativeFolderProjection+` WHERE f.id=$1 AND f.account_id=$2`,id,owner))
 if err!=nil{return err}
 rev,err:=nativeFoldersRevision(ctx,tx,owner,!replay);if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 status:=201;if replay{status=200}
 receipt:=nativeFolderReceipt(owner,rev);receipt["folder"],receipt["clientId"],receipt["replayed"]=row,b.ClientID,replay
 respond(w,status,receipt);return nil
}

func nativeFolderSelection(values []string)bool{
 if len(values)>200{return false}
 seen:=make(map[string]bool,len(values))
 for _,id:=range values{if !nativeHistoryID(id)||seen[id]{return false};seen[id]=true}
 return true
}

func (s *server) changeNativeFolder(w http.ResponseWriter,r *http.Request,action string)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err}
 id:=r.PathValue("folder")
 if !nativeFolderID.MatchString(id){return fail(404,"Folder unavailable.")}
 var b nativeFolderChangeInput
 if action=="delete" {
  q:=r.URL.Query();b.Owner=q.Get("userId");b.Expected,_=strconv.ParseInt(q.Get("expectedRevision"),10,64)
 }else if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Folder owner mismatch.")}
 if b.Expected<1{return fail(400,"Review the current folder before changing it.")}
 if b.Name!=nil{v:=strings.TrimSpace(*b.Name);if !nativeFolderName(v){return fail(400,"Choose a folder name of 1 to 24 characters.")};b.Name=&v}
 if action=="membership"{
  if b.Rooms==nil||b.PreviousRooms==nil||!nativeFolderSelection(*b.Rooms)||!nativeFolderSelection(*b.PreviousRooms)||
   b.Name!=nil||b.Icon!=nil||b.Position!=nil||b.ExpectedList!=nil{return fail(400,"Invalid reviewed folder selection.")}
 }else if b.Rooms!=nil||b.PreviousRooms!=nil{return fail(400,"Use the folder membership endpoint.")}
 if b.Position!=nil&&(*b.Position<0||b.ExpectedList==nil||*b.ExpectedList<0){return fail(400,"Review the current folder order before moving it.")}
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-folder-change",owner,60,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeFoldersReady(ctx,tx);err!=nil{return err}
 var name,icon string;var position int;var oldRev int64
 err=tx.QueryRowContext(ctx,`SELECT name,icon,position,revision FROM native_folders
 WHERE id=$1 AND account_id=$2 FOR UPDATE`,id,owner).Scan(&name,&icon,&position,&oldRev)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Folder unavailable.")}
 if err!=nil{return err}
 if oldRev!=b.Expected{return fail(409,"The folder changed. Review it before trying again.")}
 listRev,err:=nativeFoldersRevision(ctx,tx,owner,false);if err!=nil{return err}
 changed,listChanged:=false,false
 if action=="delete" {
  if _,err=tx.ExecContext(ctx,`DELETE FROM native_folders WHERE id=$1 AND account_id=$2`,id,owner);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`UPDATE native_folder_create_ops SET digest='' WHERE folder_id=$1 AND account_id=$2`,id,owner);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`UPDATE native_folders SET position=position-1,revision=revision+1
 WHERE account_id=$1 AND position>$2`,owner,position);err!=nil{return err}
  listChanged=true
 } else if action=="membership" {
  // Only room identities are selected here; do not load any message or profile data.
  reviewed,err:=readNativeFolder(tx.QueryRowContext(ctx,nativeFolderProjection+` WHERE f.id=$1 AND f.account_id=$2`,id,owner))
  if err!=nil{return err}
  if !slices.Equal(reviewed.Rooms,*b.PreviousRooms){return fail(409,"Folder chat access changed. Review the current folder.")}
  changed=!slices.Equal(*b.Rooms,reviewed.Rooms)
  if changed {
   // Sorted room locks order the replacement against membership/retirement.
   selection,_:=json.Marshal(*b.Rooms)
   rows,err:=tx.QueryContext(ctx,`SELECT r.id FROM rooms r WHERE r.id IN(SELECT jsonb_array_elements_text($1::jsonb))
 ORDER BY r.id FOR SHARE`,string(selection));if err!=nil{return err}
   locked:=0;for rows.Next(){var room string;if err=rows.Scan(&room);err!=nil{rows.Close();return err};locked++}
   if err=rows.Err();err!=nil{rows.Close();return err};rows.Close()
   if locked!=len(*b.Rooms){return fail(404,"A selected chat is unavailable.")}
   var allowed int
   if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM rooms r WHERE r.id IN(SELECT jsonb_array_elements_text($1::jsonb))
 AND `+nativeRoomVisible("$2"),string(selection),owner).Scan(&allowed);err!=nil{return err}
   if allowed!=len(*b.Rooms){return fail(404,"A selected chat is unavailable.")}
   current,err:=readNativeFolder(tx.QueryRowContext(ctx,nativeFolderProjection+` WHERE f.id=$1 AND f.account_id=$2`,id,owner))
   if err!=nil{return err}
   if !slices.Equal(current.Rooms,*b.PreviousRooms){return fail(409,"Folder chat access changed. Review the current folder.")}
   if _,err=tx.ExecContext(ctx,`DELETE FROM native_folder_rooms WHERE folder_id=$1`,id);err!=nil{return err}
   if _,err=tx.ExecContext(ctx,`INSERT INTO native_folder_rooms(folder_id,room_id,position)
 SELECT $1,room,(ordinality-1)::integer FROM jsonb_array_elements_text($2::jsonb) WITH ORDINALITY AS x(room,ordinality)`,id,string(selection));err!=nil{return err}
   if _,err=tx.ExecContext(ctx,`UPDATE native_folders SET revision=revision+1 WHERE id=$1 AND account_id=$2`,id,owner);err!=nil{return err}
  }
 } else {
  nextName,nextIcon,nextPosition:=name,icon,position
  if b.Name!=nil{nextName=*b.Name}
  if b.Icon!=nil{nextIcon=nativeFolderIcon(*b.Icon)}
  if b.Position!=nil{
   if listRev!=*b.ExpectedList{return fail(409,"The order changed. Review the current folders.")}
   var count int
   if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM native_folders WHERE account_id=$1`,owner).Scan(&count);err!=nil{return err}
   if *b.Position>=count{return fail(400,"This position is outside the current folder list.")}
   nextPosition=*b.Position
   if position!=nextPosition{
    if _,err=tx.ExecContext(ctx,`UPDATE native_folders SET position=position + CASE WHEN $3::integer>$4::integer THEN 1 ELSE -1 END,
 revision=revision+1 WHERE account_id=$1 AND id<>$2 AND
 (($3>$4 AND position >= $4 AND position < $3) OR ($3<$4 AND position > $3 AND position <= $4))`,owner,id,position,nextPosition);err!=nil{return err}
    listChanged=true
   }
  }
  changed=nextName!=name||nextIcon!=icon||nextPosition!=position
  if changed {
   if _,err=tx.ExecContext(ctx,`UPDATE native_folders SET name=$3,icon=$4,position=$5,revision=revision+1 WHERE id=$1 AND account_id=$2`,
    id,owner,nextName,nextIcon,nextPosition);err!=nil{return err}
  }
 }
 rev,err:=nativeFoldersRevision(ctx,tx,owner,listChanged);if err!=nil{return err}
 receipt:=nativeFolderReceipt(owner,rev);receipt["folderId"],receipt["previousRevision"],receipt["previousListRevision"]=id,oldRev,listRev
 if action=="delete"{receipt["ok"],receipt["deleted"]=true,true}else{
  row,err:=readNativeFolder(tx.QueryRowContext(ctx,nativeFolderProjection+` WHERE f.id=$1 AND f.account_id=$2`,id,owner));if err!=nil{return err}
  receipt["folder"]=row
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,receipt);return nil
}

func(s *server) updateNativeFolder(w http.ResponseWriter,r *http.Request)error{return s.changeNativeFolder(w,r,"edit")}
func(s *server) deleteNativeFolder(w http.ResponseWriter,r *http.Request)error{return s.changeNativeFolder(w,r,"delete")}
func(s *server) saveNativeFolderMembership(w http.ResponseWriter,r *http.Request)error{return s.changeNativeFolder(w,r,"membership")}

func (s *server) nativeFolderMembership(w http.ResponseWriter,r *http.Request) error {
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err}
 id,q:=r.PathValue("folder"),r.URL.Query()
 if !nativeFolderID.MatchString(id){return fail(404,"Folder unavailable.")}
 limit:=200
 if q.Has("limit"){limit,err=strconv.Atoi(q.Get("limit"));if err!=nil||limit<1||limit>200{return fail(400,"Choose a page size from 1 to 200.")}}
 afterPos,afterID:=-1,q.Get("afterId")
 if q.Has("afterPosition")||q.Has("afterId") {
  afterPos,err=strconv.Atoi(q.Get("afterPosition"))
  if err!=nil||afterPos<0||!nativeHistoryID(afterID){return fail(400,"Invalid folder continuation.")}
 }
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativeFoldersReady(ctx,tx);err!=nil{return err}
 var revision int64
 err=tx.QueryRowContext(ctx,`SELECT revision FROM native_folders WHERE id=$1 AND account_id=$2`,id,owner).Scan(&revision)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Folder unavailable.")}
 if err!=nil{return err}
 if afterPos>=0&&!q.Has("expectedRevision"){return fail(400,"Refresh the folder before continuing.")}
 if q.Has("expectedRevision") {
  expected,e:=strconv.ParseInt(q.Get("expectedRevision"),10,64)
  if e!=nil||expected!=revision{return fail(409,"The folder changed. Refresh its chats.")}
 }
 rev,err:=nativeFoldersRevision(ctx,tx,owner,false);if err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,`SELECT e.room_id,e.position FROM native_folder_rooms e
 JOIN rooms r ON r.id=e.room_id WHERE e.folder_id=$1 AND (e.position,e.room_id)>($3::integer,$4::text)
 AND `+nativeRoomVisible("$2")+ ` ORDER BY e.position,e.room_id LIMIT $5`,id,owner,afterPos,afterID,limit+1)
 if err!=nil{return err};defer rows.Close()
 chats:=make([]string,0,limit);var next map[string]any;var last int
 for rows.Next(){
  var room string;var pos int
  if err=rows.Scan(&room,&pos);err!=nil{return err}
  if len(chats)==limit {next=map[string]any{"position":last,"conversationId":chats[len(chats)-1],"folderRevision":revision};break}
  chats=append(chats,room);last=pos
 }
 if err=rows.Err();err!=nil{return err};rows.Close()
 if err=tx.Commit();err!=nil{return err}
 receipt:=nativeFolderReceipt(owner,rev);receipt["folderId"],receipt["folderRevision"],receipt["conversationIds"]=id,revision,chats
 receipt["hasMore"]=next!=nil;receipt["nextCursor"]=next
 respond(w,200,receipt);return nil
}
