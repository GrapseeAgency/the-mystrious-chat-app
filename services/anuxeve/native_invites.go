package main

import (
 "context"
 "crypto/hmac"
 "crypto/sha256"
 "database/sql"
 "encoding/base32"
 "errors"
 "net/http"
 "regexp"
 "strings"
 "time"
)

var nativeGroupInviteCode = regexp.MustCompile("^[A-Z2-7]{16}$")

type nativeGroupInvite struct {
 room, issuer, nonce, digest string
 expires time.Time
 revision int64
}

func (s *server) deriveGroupInvite(room, nonce string) string {
 mac := hmac.New(sha256.New, s.secret)
 _, _ = mac.Write([]byte("native-group-invite-v1\x00" + room + "\x00" + nonce))
 // Eighty bits of entropy in the existing native 16-character link format.
 return base32.StdEncoding.WithPadding(base32.NoPadding).EncodeToString(mac.Sum(nil)[:10])
}

func nativeGroupInviteReady(ctx context.Context, tx *sql.Tx) (bool,error) {
 var ready bool
 err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_group_invites') IS NOT NULL").Scan(&ready)
 return ready,err
}

func requireNativeGroupInvites(ctx context.Context, tx *sql.Tx) error {
 ready,err := nativeGroupInviteReady(ctx,tx)
 if err!=nil{return err}
 if !ready{return fail(503,"Group links are not available on this server yet.")}
 return nil
}

// A current link belongs to a current group administrator, not a token that
// follows the old admin after demotion, departure, group retirement or expiry.
const activeGroupInvite = ` FROM native_group_invites i JOIN rooms r ON r.id=i.room_id
 JOIN native_group_members g ON g.room_id=i.room_id AND g.account_id=i.issued_by
 WHERE i.expires_at>clock_timestamp() AND r.retired_at IS NULL AND r.group_name IS NOT NULL
 AND g.left_at IS NULL AND g.role='admin' AND `

func scanNativeGroupInvite(row *sql.Row)(nativeGroupInvite,error){
 var i nativeGroupInvite
 err:=row.Scan(&i.room,&i.issuer,&i.nonce,&i.digest,&i.expires,&i.revision)
 return i,err
}

func nativeInviteForCode(ctx context.Context,tx *sql.Tx,code string)(nativeGroupInvite,error){
 return scanNativeGroupInvite(tx.QueryRowContext(ctx,`SELECT i.room_id,i.issued_by,i.nonce,i.code_hash,i.expires_at,i.revision`+
 activeGroupInvite+"i.code_hash=$1",hashToken(code)))
}

func(s *server) groupInviteCodeForAdmin(ctx context.Context,tx *sql.Tx,owner,room string)(string,*time.Time,error){
 var admin bool
 err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_group_members
 WHERE room_id=$1 AND account_id=$2 AND role='admin' AND left_at IS NULL)`,room,owner).Scan(&admin)
 if err!=nil||!admin{return "",nil,err}
 ready,err:=nativeGroupInviteReady(ctx,tx)
 if err!=nil||!ready{return "",nil,err}
 i,err:=scanNativeGroupInvite(tx.QueryRowContext(ctx,`SELECT i.room_id,i.issued_by,i.nonce,i.code_hash,i.expires_at,i.revision`+
 activeGroupInvite+"i.room_id=$1",room))
 if errors.Is(err,sql.ErrNoRows){return "",nil,nil};if err!=nil{return "",nil,err}
 code:=s.deriveGroupInvite(i.room,i.nonce)
 if !hmac.Equal([]byte(hashToken(code)),[]byte(i.digest)){return "",nil,nil}
 return code,&i.expires,nil
}

func(s *server) nativeGroupInviteManage(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 ctx:=r.Context();room:=r.PathValue("room")
 if !nativeGroupID(room)||!nativeHistoryID(room){return fail(404,"Group unavailable.")}
 var body struct{
  RequesterID string `json:"requesterId"`
  Regenerate bool `json:"regenerate"`
  ExpiresInDays *int `json:"expiresInDays"`
  ExpectedCode *string `json:"expectedCode"`
 }
 if err=decode(w,r,&body);err!=nil{return err}
 if body.RequesterID!=owner{return fail(403,"Account mismatch.")}
 if body.ExpiresInDays!=nil&&(*body.ExpiresInDays<1||*body.ExpiresInDays>365){
  return fail(400,"Invite expiry must be from 1 through 365 days.")
 }
 if err=s.throttle(ctx,"native-group-link-management",owner,24,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockNativeGroup(ctx,tx,r,owner,room,false);err!=nil{return err}
 var role string
 if err=tx.QueryRowContext(ctx,"SELECT role FROM native_group_members WHERE room_id=$1 AND account_id=$2 AND left_at IS NULL",room,owner).Scan(&role);err!=nil{return err}
 if role!="admin"{return fail(403,"Group admin required.")}
 if err=requireNativeGroupInvites(ctx,tx);err!=nil{return err}
 current,expires,err:=s.groupInviteCodeForAdmin(ctx,tx,owner,room);if err!=nil{return err}
 if body.ExpectedCode!=nil&&!hmac.Equal([]byte(*body.ExpectedCode),[]byte(current)){
  return fail(409,"This invite changed. Refresh group info to review the current link.")
 }
 if r.Method==http.MethodDelete{
  result,err:=tx.ExecContext(ctx,"DELETE FROM native_group_invites WHERE room_id=$1",room);if err!=nil{return err}
  n,err:=result.RowsAffected();if err!=nil{return err}
  if err=tx.Commit();err!=nil{return err}
  respond(w,200,map[string]any{"inviteVersion":1,"ownerId":owner,"conversationId":room,"ok":true,"revoked":n!=0});return nil
 }
 if current==""||body.Regenerate||body.ExpiresInDays!=nil{
  nonce,err:=randomHex(20);if err!=nil{return err}
  current=s.deriveGroupInvite(room,nonce)
  days:=30;if body.ExpiresInDays!=nil{days=*body.ExpiresInDays}
  var expiry time.Time
  err=tx.QueryRowContext(ctx,`INSERT INTO native_group_invites(room_id,issued_by,nonce,code_hash,expires_at)
  VALUES($1,$2,$3,$4,clock_timestamp()+make_interval(days=>$5))
  ON CONFLICT(room_id) DO UPDATE SET issued_by=excluded.issued_by,nonce=excluded.nonce,
  code_hash=excluded.code_hash,expires_at=excluded.expires_at,revision=native_group_invites.revision+1 RETURNING expires_at`,
   room,owner,nonce,hashToken(current),days).Scan(&expiry)
  if err!=nil{return err};expires=&expiry
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"inviteVersion":1,"ownerId":owner,"conversationId":room,"inviteCode":current,"inviteExpiresAt":expires});return nil
}

// Joining via a link uses the same privacy policy as native member addition.
// The code is an invitation, not a grant to bypass blocks or a departed seat.
func nativeGroupLinkAudience(ctx context.Context,tx *sql.Tx,owner,room string)(bool,error){
 var retired bool
 err:=tx.QueryRowContext(ctx,`SELECT left_at IS NOT NULL FROM native_group_members WHERE room_id=$1 AND account_id=$2`,
  room,owner).Scan(&retired)
 if err!=nil&&!errors.Is(err,sql.ErrNoRows){return false,err}
 if err==nil&&retired{return false,fail(409,"This account has already left the group and cannot rejoin by link.")}
 existing:=err==nil
 var denied bool
 err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_group_members g JOIN blocks b
 ON (b.blocker=$2 AND b.blocked=g.account_id) OR (b.blocked=$2 AND b.blocker=g.account_id) WHERE g.room_id=$1)`,
  room,owner).Scan(&denied)
 if err!=nil{return false,err};if denied{return false,fail(404,"Invite unavailable.")}
 if existing{return true,nil}
 var connected bool
 err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_group_members g JOIN connections c
 ON (c.low_id=$2 AND c.high_id=g.account_id) OR (c.high_id=$2 AND c.low_id=g.account_id)
 WHERE g.room_id=$1 AND g.role='admin' AND g.left_at IS NULL AND c.state='accepted')`,room,owner).Scan(&connected)
 if err!=nil{return false,err};if !connected{return false,fail(403,"An accepted connection with a group admin is required.")}
 return false,nil
}

func(s *server) nativeGroupInviteOpen(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 ctx:=r.Context();code:=strings.ToUpper(r.PathValue("code"))
 if !nativeGroupInviteCode.MatchString(code){return fail(404,"Invite unavailable.")}
 joining:=r.Method==http.MethodPost
 var expected string
 if joining{
  var b struct{UserID string `json:"userId"`;ExpectedRoomID string `json:"expectedRoomId"`}
  if err=decode(w,r,&b);err!=nil{return err}
  if b.UserID!=owner{return fail(403,"Account mismatch.")}
  expected=b.ExpectedRoomID
  if expected!=""&&(!nativeGroupID(expected)||!nativeHistoryID(expected)){return fail(400,"Review the current group invite.")}
 }else if named:=r.URL.Query().Get("userId");named!=""&&named!=owner{return fail(403,"Account mismatch.")}
 bucket:="native-group-link-preview";cap:=60
 if joining{bucket="native-group-link-join";cap=20}
 if err=s.throttle(ctx,bucket,owner,cap,time.Minute);err!=nil{return err}
 var options *sql.TxOptions
 if !joining{options=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}}
 tx,err:=s.db.BeginTx(ctx,options);if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=requireNativeGroupInvites(ctx,tx);err!=nil{return err}
 invite,err:=nativeInviteForCode(ctx,tx,code)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Invite unavailable.")};if err!=nil{return err}
 if !hmac.Equal([]byte(s.deriveGroupInvite(invite.room,invite.nonce)),[]byte(code)){return fail(404,"Invite unavailable.")}
 if expected!=""&&invite.room!=expected{return fail(409,"This link does not match the group you reviewed.")}
 if joining{
  // Same account-before-room ordering used for native group roster writes.
  if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
  if err=validSession(ctx,tx,r,owner);err!=nil{return err}
  var locked string
  err=tx.QueryRowContext(ctx,`SELECT id FROM rooms WHERE id=$1 AND retired_at IS NULL AND group_name IS NOT NULL FOR UPDATE`,invite.room).Scan(&locked)
  if errors.Is(err,sql.ErrNoRows){return fail(404,"Invite unavailable.")};if err!=nil{return err}
  latest,err:=nativeInviteForCode(ctx,tx,code)
  if errors.Is(err,sql.ErrNoRows){return fail(404,"Invite unavailable.")};if err!=nil{return err}
  if latest.room!=invite.room||latest.revision!=invite.revision||latest.nonce!=invite.nonce{return fail(404,"Invite unavailable.")}
 }
 member,err:=nativeGroupLinkAudience(ctx,tx,owner,invite.room);if err!=nil{return err}
 var name string;var total int
 if err=tx.QueryRowContext(ctx,`SELECT r.group_name,(SELECT count(*) FROM native_group_members g
 WHERE g.room_id=r.id AND g.left_at IS NULL) FROM rooms r WHERE r.id=$1`,invite.room).Scan(&name,&total);err!=nil{return err}
 if !joining{
  if err=tx.Commit();err!=nil{return err}
  respond(w,200,map[string]any{"invite":map[string]any{"inviteVersion":1,"ownerId":owner,"code":code,"conversationId":invite.room,
   "isGroup":true,"name":name,"memberCount":total,"alreadyMember":member,"expiresAt":invite.expires}});return nil
 }
 if !member{
  if total>=250{return fail(409,"Group member limit reached.")}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_group_members(room_id,account_id,role) VALUES($1,$2,'member')`,invite.room,owner);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`UPDATE rooms SET changed_at=clock_timestamp(),retirement_revision=retirement_revision+1 WHERE id=$1`,invite.room);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"inviteVersion":1,"ownerId":owner,"code":code,"conversationId":invite.room,"alreadyMember":member});return nil
}
