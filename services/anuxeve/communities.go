package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode/utf8"
)

const premiumCommunityLimit=5

type premiumCommunityAllowance struct {
	Owned int `json:"owned"`
	Limit int `json:"limit"`
	CanCreate bool `json:"canCreate"`
}

func readPremiumCommunityAllowance(ctx context.Context, tx *sql.Tx, owner string, tier membershipView) (premiumCommunityAllowance,error){
	out:=premiumCommunityAllowance{Limit:premiumCommunityLimit}
	err:=tx.QueryRowContext(ctx,"SELECT count(*) FROM communities WHERE creator_id=$1 AND premium AND closed_at IS NULL",owner).Scan(&out.Owned)
	out.CanCreate=err==nil&&tier.Premium&&out.Owned<out.Limit
	return out,err
}


type community struct{
 ID string `json:"id"`
 Name string `json:"name"`
 CreatorID string `json:"creatorId"`
 Premium bool `json:"premium"`
 LegacyOnly bool `json:"legacyOnly,omitempty"`
 Role string `json:"role"`
 State string `json:"state"`
 Revision int64 `json:"revision"`
}
func scanCommunity(row scanner)(community,error){
 var c community
 err:=row.Scan(&c.ID,&c.Name,&c.CreatorID,&c.Premium,&c.Role,&c.State,&c.Revision,&c.LegacyOnly)
 return c,err
}
const communityProjection="c.id,c.name,c.creator_id,c.premium,m.role,m.state,m.revision,"+legacyCommunitySQL
func (s *server) communities(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 tier,err:=membershipAt(ctx,tx,owner);if err!=nil{return err}
 allowance,err:=readPremiumCommunityAllowance(ctx,tx,owner,tier);if err!=nil{return err}
 after:=r.URL.Query().Get("after");if after!=""&&!validCommunityID(after){return fail(400,"Invalid cursor.")}
 rows,err:=tx.QueryContext(ctx,"SELECT "+communityProjection+" FROM communities c JOIN community_members m ON m.community_id=c.id WHERE m.account_id=$1 AND m.state IN ('joined','invited') AND c.closed_at IS NULL AND NOT "+legacyCommunitySQL+" AND c.id COLLATE \"C\">$2 AND (NOT c.premium OR $3 OR c.creator_id=$1) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=c.creator_id) OR (b.blocked=$1 AND b.blocker=c.creator_id)) ORDER BY c.id COLLATE \"C\" LIMIT 51",owner,after,tier.Premium)
 if err!=nil{return err};items:=[]community{}
 for rows.Next(){c,e:=scanCommunity(rows);if e!=nil{rows.Close();return e};items=append(items,c)}
 err=rows.Err();rows.Close();if err!=nil{return err}
 var next any;if len(items)>50{items=items[:50];next=items[49].ID}
 var lounge *nativeLegacyLounge
 if after=="" {lounge,err=legacyLoungeOffer(ctx,tx,owner,tier);if err!=nil{return err}}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"ownerId":owner,"communities":items,"nextCursor":next,"canCreatePremium":allowance.CanCreate,"premiumOwned":allowance.Owned,"premiumLimit":allowance.Limit,"legacyLounge":lounge});return nil
}
func (s *server) createCommunity(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var b struct{Name string `json:"name"`;Premium bool `json:"premium"`;ClientID string `json:"clientId"`}
 if err=decode(w,r,&b);err!=nil{return err};b.Name=strings.TrimSpace(b.Name)
 if utf8.RuneCountInString(b.Name)<1||utf8.RuneCountInString(b.Name)>60||!clientIDRE.MatchString(b.ClientID){return fail(400,"Enter a community name.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 selectOwn:="SELECT "+communityProjection+" FROM communities c JOIN community_members m ON m.community_id=c.id AND m.account_id=c.creator_id WHERE c.creator_id=$1 AND c.client_id=$2 AND c.closed_at IS NULL"
 old,err:=scanCommunity(tx.QueryRowContext(ctx,selectOwn,owner,b.ClientID))
 if err==nil{
  if old.Name!=b.Name||old.Premium!=b.Premium{return fail(409,"Creation identity already used.")}
  if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"community":old,"clientId":b.ClientID});return nil
 }
 if !errors.Is(err,sql.ErrNoRows){return err}
 var exists bool
 if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM communities WHERE creator_id=$1 AND client_id=$2)",owner,b.ClientID).Scan(&exists);err!=nil{return err};if exists{return fail(410,"Community is closed.")}
 if b.Premium{
  m,e:=membershipAt(ctx,tx,owner);if e!=nil{return e};if !m.Premium{return fail(403,"Premium membership required.")}
  allowance,e:=readPremiumCommunityAllowance(ctx,tx,owner,m);if e!=nil{return e};if !allowance.CanCreate{return fail(409,"Active premium community limit reached.")}
 }
 id,err:=randomHex(16);if err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO communities(id,creator_id,client_id,name,premium) VALUES($1,$2,$3,$4,$5)",id,owner,b.ClientID,b.Name,b.Premium);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"INSERT INTO community_members(community_id,account_id,role,state,joined_at) VALUES($1,$2,'owner','joined',now())",id,owner);err!=nil{return err}
 c,err:=scanCommunity(tx.QueryRowContext(ctx,selectOwn,owner,b.ClientID));if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,201,map[string]any{"ownerId":owner,"community":c,"clientId":b.ClientID});return nil
}
// All mutations lock accounts first, then the community. This keeps invites,
// blocks, membership revocation and message admission on a consistent boundary.
func lockCommunity(ctx context.Context,tx *sql.Tx,r *http.Request,owner,id string,extra ...string)(community,error){
 ids:=append([]string{owner},extra...)
 if err:=lockAccounts(ctx,tx,ids...);err!=nil{return community{},err}
 if err:=validSession(ctx,tx,r,owner);err!=nil{return community{},err}
 c,err:=scanCommunity(tx.QueryRowContext(ctx,"SELECT "+communityProjection+" FROM communities c JOIN community_members m ON m.community_id=c.id WHERE c.id=$1 AND m.account_id=$2 AND c.closed_at IS NULL FOR UPDATE OF c,m",id,owner))
 if errors.Is(err,sql.ErrNoRows){return c,fail(404,"Community unavailable.")};if err!=nil{return c,err}
 if c.LegacyOnly{
  allowed,e:=legacyLoungeCheck(ctx,tx,owner,c);if e!=nil{return c,e};if !allowed{return c,fail(404,"Community unavailable.")}
 }
 if owner!=c.CreatorID{
  b,e:=blocked(ctx,tx,owner,c.CreatorID);if e!=nil{return c,e};if b{return c,fail(404,"Community unavailable.")}
 }
 return c,nil
}
func communityAccess(ctx context.Context,tx *sql.Tx,owner string,c community)error{
 if c.State!="joined"{return fail(403,"Accept the community invitation first.")}
 if c.Premium{m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err};if !m.Premium{return fail(403,"Active premium membership required.")}}
 return nil
}
func (s *server) communityMembership(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("community")
 var b struct{Action string `json:"action"`;PeerID string `json:"peerId,omitempty"`;Revision int64 `json:"revision"`;Nonce string `json:"nonce,omitempty"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if !oneOf(b.Action,"invite","remove","accept","decline","leave","close")||
  (b.Nonce!=""&&!connectionOperationID.MatchString(b.Nonce))||b.Revision<0{
  return fail(400,"Unsupported community action.")
 }
 if b.Nonce!=""&&!oneOf(b.Action,"invite","remove")&&b.PeerID!=""{return fail(400,"Unexpected community participant.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 var extra []string
 if b.Action=="invite"||b.Action=="remove"{if b.PeerID==""||b.PeerID==owner||len(b.PeerID)>128{return fail(400,"Choose another account.")};extra=[]string{b.PeerID}}
 c,err:=lockCommunity(ctx,tx,r,owner,id,extra...);if err!=nil{return err}
 if c.Revision!=b.Revision{return fail(409,"Membership changed. Refresh and retry.")}
 switch b.Action{
 case "invite","remove":
  if c.Role!="owner"||c.State!="joined"{return fail(403,"Community owner required.")}
  if b.Action=="invite"{
   if c.LegacyOnly{return fail(403,"Members join the Legacy Lounge through their own invitations.")}
   if err=communityAccess(ctx,tx,owner,c);err!=nil{return err}
   low,high,e:=pair(owner,b.PeerID);if e!=nil{return e}
   denied,e:=blocked(ctx,tx,owner,b.PeerID);if e!=nil{return e};if denied{return fail(404,"Account unavailable.")}
   connection,e:=getConnection(ctx,tx,low,high);if e!=nil{return e};if connection.State!="accepted"{return fail(403,"An accepted Spark is required.")}
   if c.Premium{m,e:=membershipAt(ctx,tx,b.PeerID);if e!=nil{return e};if !m.Premium{return fail(403,"Invitee requires an active premium membership.")}}
   var n int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM community_members WHERE community_id=$1 AND state IN ('joined','invited')",id).Scan(&n);err!=nil{return err};if n>=250{return fail(409,"Community member limit reached.")}
   if _,err=tx.ExecContext(ctx,"INSERT INTO community_members(community_id,account_id,role,state) VALUES($1,$2,'member','invited') ON CONFLICT(community_id,account_id) DO UPDATE SET state='invited',revision=community_members.revision+1,joined_at=NULL WHERE community_members.state='left'",id,b.PeerID);err!=nil{return err}
  }else{
   changed,e:=tx.ExecContext(ctx,"UPDATE community_members SET state='left',revision=revision+1,joined_at=NULL WHERE community_id=$1 AND account_id=$2 AND role='member' AND state<>'left'",id,b.PeerID);if e!=nil{return e}
   if c.LegacyOnly{
    n,e:=changed.RowsAffected();if e!=nil{return e};if n!=1{return fail(409,"Member is no longer in the Lounge.")}
    if err=recordLegacyLoungeRemoval(ctx,tx,id,b.PeerID);err!=nil{return err}
   }
  }
  if _,err=tx.ExecContext(ctx,"UPDATE community_members SET revision=revision+1 WHERE community_id=$1 AND account_id=$2",id,owner);err!=nil{return err}
 case "accept","decline","leave":
  if c.LegacyOnly&&b.Action!="leave"{return fail(403,"Use the Legacy Lounge entrance.")}
  if c.Role=="owner"{return fail(403,"The owner must close the community.")}
  if (b.Action=="leave"&&c.State!="joined")||(b.Action!="leave"&&c.State!="invited"){return fail(409,"Action unavailable.")}
  if b.Action=="accept"&&c.Premium{m,e:=membershipAt(ctx,tx,owner);if e!=nil{return e};if !m.Premium{return fail(403,"Active premium membership required.")}}
  state:="left";if b.Action=="accept"{state="joined"}
  if _,err=tx.ExecContext(ctx,"UPDATE community_members SET state=$3,revision=revision+1,joined_at=CASE WHEN $3='joined' THEN now() ELSE NULL END WHERE community_id=$1 AND account_id=$2",id,owner,state);err!=nil{return err}
 case "close":
  if c.LegacyOnly{return fail(403,"The team manages the Legacy Lounge lifecycle.")}
  if c.Role!="owner"{return fail(403,"Community owner required.")}
  if _,err=tx.ExecContext(ctx,"UPDATE communities SET closed_at=now() WHERE id=$1",id);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 response:=map[string]any{"ownerId":owner,"communityId":id,"action":b.Action}
 if b.Nonce!=""{
  response["actionVersion"]=1;response["nonce"]=b.Nonce
  response["reviewedRevision"]=b.Revision;response["peerId"]=b.PeerID
 }
 respond(w,200,response);return nil
}
func (s *server) communityMembers(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("community")
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 c,err:=lockCommunity(ctx,tx,r,owner,id);if err!=nil{return err};if err=communityAccess(ctx,tx,owner,c);err!=nil{return err}
 eligibility:="true"
 if c.LegacyOnly{
  eligibility="EXISTS(SELECT 1 FROM membership_grants g WHERE g.account_id=a.id AND g.kind='legacy' AND g.issued_at<=now() AND (g.expires_at IS NULL OR g.expires_at>now()) AND (g.revoked_at IS NULL OR g.revoked_at>now()))"
 }
 rows,err:=tx.QueryContext(ctx,"SELECT a.id,a.name,a.username,m.role,m.state FROM community_members m JOIN accounts a ON a.id=m.account_id WHERE m.community_id=$1 AND (m.state='joined' OR ($3 AND m.state='invited')) AND "+eligibility+" AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=a.id) OR (b.blocked=$2 AND b.blocker=a.id)) ORDER BY a.name,a.id LIMIT 250",id,owner,c.Role=="owner"&&!c.LegacyOnly)
 if err!=nil{return err};items:=[]map[string]any{}
 for rows.Next(){var id,name,username,role,state string;if err=rows.Scan(&id,&name,&username,&role,&state);err!=nil{rows.Close();return err};items=append(items,map[string]any{"id":id,"name":name,"username":username,"role":role,"state":state})}
 err=rows.Err();rows.Close();if err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"communityId":id,"members":items});return nil
}
type communityMessage struct{ID string `json:"id"`;SenderID string `json:"senderId"`;Name string `json:"name"`;ClientID string `json:"clientId"`;Body string `json:"body"`;CreatedAt time.Time `json:"createdAt"`}
const cmProjection="m.id,m.sender_id,a.name,m.client_id,m.body,m.created_at"
func scanCM(row scanner)(communityMessage,error){var m communityMessage;err:=row.Scan(&m.ID,&m.SenderID,&m.Name,&m.ClientID,&m.Body,&m.CreatedAt);return m,err}
func (s *server) communityMessages(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("community")
 var at time.Time;var key string
 if before:=r.URL.Query().Get("before");before!=""{parts:=strings.SplitN(before,"|",2);if len(parts)!=2||len(parts[1])!=32{return fail(400,"Invalid cursor.")};at,err=time.Parse(time.RFC3339Nano,parts[0]);if err!=nil{return fail(400,"Invalid cursor.")};key=parts[1]}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 c,err:=lockCommunity(ctx,tx,r,owner,id);if err!=nil{return err};if err=communityAccess(ctx,tx,owner,c);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT "+cmProjection+" FROM community_messages m JOIN accounts a ON a.id=m.sender_id WHERE m.community_id=$1 AND "+visibleCommunityMessage+" AND ($3='' OR (m.created_at,m.id)<($4,$3)) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=m.sender_id) OR (b.blocked=$2 AND b.blocker=m.sender_id)) ORDER BY m.created_at DESC,m.id DESC LIMIT 51",id,owner,key,at)
 if err!=nil{return err};items:=[]communityMessage{}
 for rows.Next(){m,e:=scanCM(rows);if e!=nil{rows.Close();return e};items=append(items,m)}
 err=rows.Err();rows.Close();if err!=nil{return err}
 var next any;if len(items)>50{items=items[:50];m:=items[49];next=m.CreatedAt.Format(time.RFC3339Nano)+"|"+m.ID}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"communityId":id,"messages":items,"nextCursor":next});return nil
}
func (s *server) communitySend(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();id:=r.PathValue("community")
 var b struct{Body string `json:"body"`;ClientID string `json:"clientId"`}
 if err=decode(w,r,&b);err!=nil{return err};b.Body=strings.TrimSpace(b.Body)
 if utf8.RuneCountInString(b.Body)<1||utf8.RuneCountInString(b.Body)>8000||!clientIDRE.MatchString(b.ClientID){return fail(400,"Invalid message.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 c,err:=lockCommunity(ctx,tx,r,owner,id);if err!=nil{return err};if err=communityAccess(ctx,tx,owner,c);err!=nil{return err}
 lookup:="SELECT "+cmProjection+" FROM community_messages m JOIN accounts a ON a.id=m.sender_id WHERE m.community_id=$1 AND m.sender_id=$2 AND m.client_id=$3 AND "+visibleCommunityMessage
 m,err:=scanCM(tx.QueryRowContext(ctx,lookup,id,owner,b.ClientID));status:=200
 if err==nil{if m.Body!=b.Body{return fail(409,"Send identity already used.")}}else{
  if !errors.Is(err,sql.ErrNoRows){return err}
  var removed bool
  if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM community_messages m WHERE m.community_id=$1 AND m.sender_id=$2 AND m.client_id=$3 AND NOT ("+visibleCommunityMessage+"))",id,owner,b.ClientID).Scan(&removed);err!=nil{return err}
  if removed{return fail(410,"Message is no longer available.")}
  var n int;if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM community_messages WHERE sender_id=$1 AND created_at>now()-interval '1 minute'",owner).Scan(&n);err!=nil{return err};if n>=30{return fail(429,"Slow down.")}
  mid,e:=randomHex(16);if e!=nil{return e}
  if _,err=tx.ExecContext(ctx,"INSERT INTO community_messages(id,community_id,sender_id,client_id,body) VALUES($1,$2,$3,$4,$5)",mid,id,owner,b.ClientID,b.Body);err!=nil{return err}
  m,err=scanCM(tx.QueryRowContext(ctx,lookup,id,owner,b.ClientID));if err!=nil{return err};status=201
  if err=recordCommunityParticipation(ctx,tx,owner,id,m.ID,b.Body);err!=nil{return err}
  if err=recordNativeCommunityMentions(ctx,tx,owner,c,m);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,status,map[string]any{"ownerId":owner,"communityId":id,"message":m});return nil
}
