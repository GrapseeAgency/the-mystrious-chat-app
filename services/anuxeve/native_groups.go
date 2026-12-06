package main

import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "sort"
 "strconv"
 "strings"
 "unicode/utf8"
 "fmt"
)
func nativeGroupID(id string)bool{return strings.HasPrefix(id,"g_")}
func nativeRoomVisible(p string)string{
 return "r.retired_at IS NULL AND ((r.group_name IS NULL AND "+p+" IN(r.low_id,r.high_id) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=r.low_id AND b.blocked=r.high_id) OR (b.blocker=r.high_id AND b.blocked=r.low_id))) OR (r.group_name IS NOT NULL AND EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id="+p+" AND g.left_at IS NULL) AND NOT EXISTS(SELECT 1 FROM native_group_members g JOIN blocks b ON (b.blocker="+p+" AND b.blocked=g.account_id) OR (b.blocked="+p+" AND b.blocker=g.account_id) WHERE g.room_id=r.id)))"
}
func lockNativeGroup(ctx context.Context,tx *sql.Tx,r *http.Request,owner,room string,allowBlocked bool)error{
 if err:=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err:=validSession(ctx,tx,r,owner);err!=nil{return err}
 return lockNativeGroupRow(ctx,tx,owner,room,allowBlocked)
}
func lockNativeGroupRow(ctx context.Context,tx *sql.Tx,owner,room string,allowBlocked bool)error{
 var id string
 err:=tx.QueryRowContext(ctx,"SELECT r.id FROM rooms r JOIN native_group_members g ON g.room_id=r.id AND g.account_id=$2 AND g.left_at IS NULL WHERE r.id=$1 AND r.group_name IS NOT NULL AND r.retired_at IS NULL FOR UPDATE OF r,g",room,owner).Scan(&id)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Group unavailable.")};if err!=nil{return err}
 if !allowBlocked{var ok bool;if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")",room,owner).Scan(&ok);err!=nil{return err};if !ok{return fail(404,"Group unavailable because of current privacy restrictions.")}}
 return nil
}
func groupIDs(owner string,input []string)([]string,error){
 seen:=map[string]bool{owner:true};ids:=[]string{owner}
 if len(input)>250{return nil,fail(400,"Group member limit exceeded.")}
 for _,id:=range input{if id==""||len(id)>128{return nil,fail(400,"Invalid member.")};if !seen[id]{ids=append(ids,id);seen[id]=true}}
 sort.Strings(ids);if len(ids)>250{return nil,fail(400,"Group member limit exceeded.")};return ids,nil
}
func groupSpark(ctx context.Context,tx *sql.Tx,owner,peer string)error{
 if owner==peer{return nil};lo,hi,err:=pair(owner,peer);if err!=nil{return err}
 c,err:=getConnection(ctx,tx,lo,hi);if err!=nil{return err};denied,err:=blocked(ctx,tx,owner,peer);if err!=nil{return err}
 if c.State!="accepted"||denied{return fail(403,"Only accepted connections can be added.")};return nil
}
func groupPairCheck(ctx context.Context,tx *sql.Tx,ids []string)error{
 // Check the entire proposed roster in one bounded query. No blocked pair
 // is silently put into a new group together.
 var denied bool
 if err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM blocks WHERE blocker=ANY($1::text[]) AND blocked=ANY($1::text[]))",ids).Scan(&denied);err!=nil{return err}
 if denied{return fail(409,"Group members have incompatible privacy settings.")};return nil
}
type nativeRoomCreate struct{CreatorID string `json:"creatorId"`;MemberIDs []string `json:"memberIds"`;IsGroup bool `json:"isGroup"`;Name *string `json:"name,omitempty"`;ClientID string `json:"clientId,omitempty"`}
func(s *server) nativeCreateGroup(w http.ResponseWriter,r *http.Request,owner string,b nativeRoomCreate)error{
 ctx:=r.Context();ids,err:=groupIDs(owner,b.MemberIDs);if err!=nil{return err};if len(ids)<3{return fail(400,"Choose at least two connections.")}
 if !clientIDRE.MatchString(b.ClientID){return fail(400,"Durable group creation identity required.")}
 name:="";if b.Name!=nil{name=strings.TrimSpace(*b.Name)};if name==""{name=fmt.Sprintf("Group of %d",len(ids))}
 if utf8.RuneCountInString(name)>60{return fail(400,"Group name is too long.")}
 digest:=s.digest(append([]string{"native-group-v1",name},ids...)...)
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,ids...);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var id,old string
 err=tx.QueryRowContext(ctx,"SELECT room_id,digest FROM native_group_creations WHERE owner_id=$1 AND client_id=$2",owner,b.ClientID).Scan(&id,&old)
 replay:=err==nil
 if replay{if old!=digest{return fail(409,"Creation identity already used.")}}else{
  if !errors.Is(err,sql.ErrNoRows){return err}
  for _,peer:=range ids{if err=groupSpark(ctx,tx,owner,peer);err!=nil{return err}}
  if err=groupPairCheck(ctx,tx,ids);err!=nil{return err}
  key,e:=randomHex(16);if e!=nil{return e};id="g_"+key
  if _,err=tx.ExecContext(ctx,"INSERT INTO rooms(id,group_name) VALUES($1,$2)",id,name);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,"INSERT INTO native_group_creations(owner_id,client_id,room_id,digest) VALUES($1,$2,$3,$4)",owner,b.ClientID,id,digest);err!=nil{return err}
  for _,peer:=range ids{role:="member";if peer==owner{role="admin"};if _,err=tx.ExecContext(ctx,"INSERT INTO native_group_members(room_id,account_id,role) VALUES($1,$2,$3)",id,peer,role);err!=nil{return err}}
 }
 v,err:=nativeSummary(ctx,tx,id,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err};status:=201;if replay{status=200}
 respond(w,status,map[string]any{"conversation":v,"clientId":b.ClientID,"replayed":replay});return nil
}
func(s *server) nativeGroupMembers(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();room:=r.PathValue("room");peer:=r.PathValue("peer")
 if !nativeGroupID(room){return fail(404,"Group unavailable.")}
 var b struct{RequesterID string `json:"requesterId"`;UserIDs []string `json:"userIds,omitempty"`;UserID string `json:"userId,omitempty"`;Role string `json:"role,omitempty"`;Action string `json:"action,omitempty"`;ExpectedRole *string `json:"expectedRole,omitempty"`;ReviewVersion *int `json:"reviewVersion,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err};if b.RequesterID!=owner{return fail(403,"Account mismatch.")}
 if peer==""{peer=b.UserID}
 if b.ReviewVersion!=nil{
  if *b.ReviewVersion!=1||!(r.Method=="POST"||r.Method=="DELETE"&&peer==""){return fail(400,"Review the exact group membership change.")}
  if r.Method=="POST"{
   seen:=map[string]bool{owner:true}
   if len(b.UserIDs)==0||len(b.UserIDs)>250{return fail(400,"Choose group members.")}
   for _,target:=range b.UserIDs{
    if seen[target]||!nativeHistoryID(target){return fail(400,"Review the selected group members.")}
    seen[target]=true
   }
  }
 }
 if b.ExpectedRole!=nil&&(!oneOf(*b.ExpectedRole,"admin","member")||
  !oneOf(r.Method,"PATCH","DELETE")||peer==""||peer==owner){
  return fail(400,"Review the target member and their current role.")
 }
 lockIDs:=[]string{owner};if r.Method=="POST"{lockIDs,err=groupIDs(owner,b.UserIDs)}else if peer!=""&&peer!=owner{lockIDs,err=groupIDs(owner,[]string{peer})}
 if err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,lockIDs...);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 // Leaving and removing a member remain possible under a block restriction.
 if err=lockNativeGroupRow(ctx,tx,owner,room,r.Method=="DELETE");err!=nil{return err}
 var role string;if err=tx.QueryRowContext(ctx,"SELECT role FROM native_group_members WHERE room_id=$1 AND account_id=$2",room,owner).Scan(&role);err!=nil{return err}
 var count int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_group_members WHERE room_id=$1 AND left_at IS NULL",room).Scan(&count);err!=nil{return err}
 added:=[]string{};var promoted *string
 var reviewedChange map[string]any
 confirmMember:=func(previous,current string,active bool){
  if b.ExpectedRole==nil{return}
  reviewedChange=map[string]any{"version":1,"ownerId":owner,"roomId":room,"memberId":peer,
   "previousRole":previous,"role":current,"active":active}
 }
 switch r.Method{
 case "POST":
  if role!="admin"{return fail(403,"Group admin required.")}
  for _,id:=range lockIDs{if id==owner{continue};if err=groupSpark(ctx,tx,owner,id);err!=nil{return err}
   var existing *bool
   err=tx.QueryRowContext(ctx,"SELECT left_at IS NOT NULL FROM native_group_members WHERE room_id=$1 AND account_id=$2",room,id).Scan(&existing)
   if err==nil{if existing!=nil&&*existing{return fail(409,"A departed member cannot be re-added to this group.")};continue}
   if !errors.Is(err,sql.ErrNoRows){return err};if count>=250{return fail(409,"Group member limit reached.")}
   var denied bool
   if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM native_group_members g JOIN blocks b ON (b.blocker=$2 AND b.blocked=g.account_id) OR (b.blocked=$2 AND b.blocker=g.account_id) WHERE g.room_id=$1)",room,id).Scan(&denied);err!=nil{return err}
   if denied{return fail(409,"Group members have incompatible privacy settings.")}
   if _,err=tx.ExecContext(ctx,"INSERT INTO native_group_members(room_id,account_id,role) VALUES($1,$2,'member')",room,id);err!=nil{return err};added=append(added,id);count++
  }
 case "PATCH":
  if role!="admin"||peer==""{return fail(403,"Group admin required.")}
  next:=b.Role;if b.Action=="promote"{next="admin"}else if b.Action=="demote"{next="member"}
  if !oneOf(next,"admin","member"){return fail(400,"Invalid role.")}
  var old string;if err=tx.QueryRowContext(ctx,"SELECT role FROM native_group_members WHERE room_id=$1 AND account_id=$2 AND left_at IS NULL",room,peer).Scan(&old);errors.Is(err,sql.ErrNoRows){return fail(404,"Member unavailable.")};if err!=nil{return err}
  if b.ExpectedRole!=nil&&(old!=*b.ExpectedRole||old==next){return fail(409,"The member's role changed. Review the current group roster.")}
  if old=="admin"&&next=="member"{var admins int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_group_members WHERE room_id=$1 AND role='admin' AND left_at IS NULL",room).Scan(&admins);err!=nil{return err};if admins<=1{return fail(409,"Keep at least one admin.")}}
  if _,err=tx.ExecContext(ctx,"UPDATE native_group_members SET role=$3 WHERE room_id=$1 AND account_id=$2",room,peer,next);err!=nil{return err}
  confirmMember(old,next,true)
 case "DELETE":
  leave:=peer==""
  if leave{peer=owner}else if peer==owner||role!="admin"{return fail(403,"Use Leave group or request an admin.")}
  var targetRole string;var gone bool
  err=tx.QueryRowContext(ctx,"SELECT role,left_at IS NOT NULL FROM native_group_members WHERE room_id=$1 AND account_id=$2",room,peer).Scan(&targetRole,&gone)
  if errors.Is(err,sql.ErrNoRows){return fail(404,"Member unavailable.")};if err!=nil{return err}
  if b.ExpectedRole!=nil&&(gone||targetRole!=*b.ExpectedRole){return fail(409,"This membership changed. Review the current group roster.")}
  if !gone{
   if leave&&targetRole=="admin"{if err=protectNativeChannelAdmin(ctx,tx,room);err!=nil{return err}}
   if !leave&&targetRole=="admin"{return fail(403,"Demote the member first.")}
   if _,err=tx.ExecContext(ctx,"UPDATE native_group_members SET left_at=now() WHERE room_id=$1 AND account_id=$2",room,peer);err!=nil{return err};count--
   confirmMember(targetRole,"",false)
   for _,q:=range []string{"DELETE FROM room_reads WHERE room_id=$1 AND account_id=$2","DELETE FROM room_typing WHERE room_id=$1 AND account_id=$2","DELETE FROM room_attention WHERE room_id=$1 AND account_id=$2","DELETE FROM room_pins WHERE room_id=$1 AND account_id=$2","DELETE FROM native_room_screen_privacy WHERE room_id=$1 AND account_id=$2"}{if _,err=tx.ExecContext(ctx,q,room,peer);err!=nil{return err}}
   if count==0{
    if _,err=tx.ExecContext(ctx,"DELETE FROM native_group_photos WHERE room_id=$1",room);err!=nil{return err}
    if _,err=tx.ExecContext(ctx,"UPDATE rooms SET retired_at=now() WHERE id=$1",room);err!=nil{return err}
   }else if targetRole=="admin"{
    var admins int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_group_members WHERE room_id=$1 AND role='admin' AND left_at IS NULL",room).Scan(&admins);err!=nil{return err}
    if admins==0{var chosen string;if err=tx.QueryRowContext(ctx,"SELECT account_id FROM native_group_members WHERE room_id=$1 AND left_at IS NULL ORDER BY joined_at,account_id LIMIT 1",room).Scan(&chosen);err!=nil{return err};if _,err=tx.ExecContext(ctx,"UPDATE native_group_members SET role='admin' WHERE room_id=$1 AND account_id=$2",room,chosen);err!=nil{return err};promoted=&chosen}
   }
  }
 default:return fail(405,"Unsupported membership action.")
 }
 if _,err=tx.ExecContext(ctx,"UPDATE rooms SET changed_at=now(),retirement_revision=retirement_revision+1 WHERE id=$1",room);err!=nil{return err}
 result:=map[string]any{"ok":true,"added":added,"remainingMembers":count,"promotedUserId":promoted}
 if reviewedChange!=nil{result["memberChange"]=reviewedChange}
 if b.ReviewVersion!=nil {
  proof:=map[string]any{"version":1,"ownerId":owner,"roomId":room}
  if r.Method=="POST"{proof["operation"]="add";proof["requested"]=b.UserIDs;proof["added"]=added}
  if r.Method=="DELETE"{proof["operation"]="leave";proof["memberId"]=owner;proof["active"]=false}
  result["groupTransition"]=proof
 }
 if r.Method!="DELETE"{v,e:=nativeSummary(ctx,tx,room,owner);if e!=nil{return e};result["conversation"]=v}
 if err=tx.Commit();err!=nil{return err};respond(w,200,result);return nil
}

// setNativeGroupPhoto runs under the same room and session locks as metadata updates.
// A room avatar is private group media. Verify the session, current room
// membership, group privacy and exact current image in the same snapshot.
func (s *server) nativeGroupPhotoRead(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 ctx:=r.Context();room,file:=r.PathValue("room"),r.PathValue("file")
 if !nativeGroupID(room)||!nativeHistoryID(room)||!nativeMediaRE.MatchString(file){return fail(404,"Group photo unavailable.")}
 id,ext,_:=strings.Cut(file,".")
 kind:=map[string]string{"jpg":"image/jpeg","png":"image/png","webp":"image/webp"}[ext]
 if kind==""{return fail(404,"Group photo unavailable.")}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var bytes []byte
 var length int
 var ownSelection bool
 headersOnly:=r.Method==http.MethodHead
 err=tx.QueryRowContext(ctx,`SELECT CASE WHEN $5::boolean THEN NULL ELSE p.payload END,octet_length(p.payload),p.owner_id=$1
 FROM native_group_photos p JOIN rooms r ON r.id=p.room_id
 WHERE r.id=$2 AND r.group_name IS NOT NULL AND p.id=$3 AND p.media_type=$4
 AND octet_length(p.payload) BETWEEN 1 AND 10485760 AND `+nativeRoomVisible("$1"),
 owner,room,id,kind,headersOnly).Scan(&bytes,&length,&ownSelection)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Group photo unavailable.")};if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Content-Type",kind)
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Set("Vary","Authorization")
 w.Header().Set("X-Content-Type-Options","nosniff")
 w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox")
 w.Header().Set("X-Anuxeve-Group-Photo-Room",room)
 w.Header().Set("X-Anuxeve-Group-Photo-File",file)
 w.Header().Set("X-Anuxeve-Group-Photo-Review","1")
 w.Header().Set("X-Anuxeve-Group-Photo-Viewer",owner)
 if headersOnly && r.Header.Get("X-Anuxeve-Group-Photo-Selection")=="1" && ownSelection {
  w.Header().Set("X-Anuxeve-Group-Photo-Own-Selection","1")
 }
 w.Header().Set("Content-Length",strconv.Itoa(length))
 if headersOnly{w.WriteHeader(http.StatusOK);return nil}
 _,_=w.Write(bytes);return nil
}
// The caller holds the authenticated room lock used by all group photo writes.
func currentNativeGroupPhoto(ctx context.Context,tx *sql.Tx,room string)(string,error){
 var id,kind string
 err:=tx.QueryRowContext(ctx,"SELECT id,media_type FROM native_group_photos WHERE room_id=$1",room).Scan(&id,&kind)
 if errors.Is(err,sql.ErrNoRows){return "",nil};if err!=nil{return "",err}
 extension:=nativeMediaExt(kind)
 if !oneOf(extension,"jpg","png","webp"){return "",fail(409,"Group photo could not be reviewed.")}
 return "/api/uploads/"+id+"."+extension,nil
}
func setNativeGroupPhoto(ctx context.Context, tx *sql.Tx, room, owner, path string) (bool, error) {
 if path == "" {
  result, err := tx.ExecContext(ctx, "DELETE FROM native_group_photos WHERE room_id=$1", room)
  if err != nil {
   return false, err
  }
  changed, err := result.RowsAffected()
  return changed != 0, err
 }
 id, ok := nativeUploadID(path)
 if !ok || !strings.HasPrefix(path, "/api/uploads/") {
  return false, fail(http.StatusBadRequest, "Choose an uploaded group photo.")
 }
 var currentID, kind string
 err := tx.QueryRowContext(ctx, "SELECT id,media_type FROM native_group_photos WHERE room_id=$1", room).Scan(&currentID, &kind)
 if err != nil && !errors.Is(err, sql.ErrNoRows) {
  return false, err
 }
 if currentID == id {
  if path != "/api/uploads/"+id+"."+nativeMediaExt(kind) {
   return false, fail(http.StatusBadRequest, "Photo path mismatch.")
  }
  return false, nil
 }
 var data []byte
 err = tx.QueryRowContext(ctx, `SELECT media_type,payload FROM native_story_uploads
  WHERE id=$1 AND owner_id=$2 AND expires_at>now() AND story_id IS NULL
   AND message_id IS NULL AND payload IS NOT NULL FOR UPDATE`, id, owner).Scan(&kind, &data)
 if errors.Is(err, sql.ErrNoRows) {
  return false, fail(http.StatusNotFound, "Photo unavailable.")
 }
 if err != nil {
  return false, err
 }
 if !oneOf(kind, "image/jpeg", "image/png", "image/webp") {
  return false, fail(http.StatusUnsupportedMediaType, "Choose a photo.")
 }
 if path != "/api/uploads/"+id+"."+nativeMediaExt(kind) {
  return false, fail(http.StatusBadRequest, "Photo path mismatch.")
 }
 if _, err = tx.ExecContext(ctx, `INSERT INTO native_group_photos(room_id,id,owner_id,media_type,payload)
  VALUES($1,$2,$3,$4,$5) ON CONFLICT(room_id) DO UPDATE SET
   id=EXCLUDED.id,owner_id=EXCLUDED.owner_id,media_type=EXCLUDED.media_type,payload=EXCLUDED.payload`, room, id, owner, kind, data); err != nil {
  return false, err
 }
 if _, err = tx.ExecContext(ctx, "UPDATE native_story_uploads SET payload=NULL WHERE id=$1", id); err != nil {
  return false, err
 }
 return true, nil
}
