package main
import(
 "context"
 "database/sql"
 "errors"
 "math"
 "net/http"
 "regexp"
 "strings"
 "time"
 "unicode"
 "unicode/utf8"
)
var uuidRE=regexp.MustCompile("^[a-f0-9-]{36}$")
func randomUUID()(string,error){
 h,err:=randomHex(16);if err!=nil{return "",err}
 // RFC 4122 version and variant bits.
 h=h[:12]+"4"+h[13:16]+"8"+h[17:]
 return h[:8]+"-"+h[8:12]+"-"+h[12:16]+"-"+h[16:20]+"-"+h[20:],nil
}
func (s *server) authStatus(w http.ResponseWriter,r *http.Request)error{
 if err:=s.db.PingContext(r.Context());err!=nil{respond(w,503,map[string]bool{"enabled":true,"available":false});return nil}
 respond(w,200,map[string]bool{"enabled":true,"available":true});return nil
}
func normalizeDiscoveryRegion(v string)string{return strings.ToLower(strings.Join(strings.Fields(v)," "))}
func validRegion(v string)bool{
 if utf8.RuneCountInString(v)<2||utf8.RuneCountInString(v)>64{return false}
 for i,r:=range v{if i==0&&!unicode.IsLetter(r){return false};if !unicode.IsLetter(r)&&!unicode.IsMark(r)&&!strings.ContainsRune(" .,'-",r){return false}}
 return true
}
type discoveryPreference struct{Visibility string `json:"visibility"`;Region *string `json:"region"`;Revision int64 `json:"revision"`;WorldwideRegion *string `json:"worldwideRegion"`}
func scanDiscovery(row scanner)(discoveryPreference,error){
 var p discoveryPreference;err:=row.Scan(&p.Visibility,&p.Region,&p.Revision,&p.WorldwideRegion);return p,err
}
const nativeDiscoverySaveKey="explore-privacy.v1:latest"

func (s *server) discoveryRead(w http.ResponseWriter,r *http.Request)error{
 if r.URL.Query().Has("scope"){return s.discover(w,r)}
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 p,err:=scanDiscovery(tx.QueryRowContext(ctx,`SELECT CASE WHEN private_account THEN 'off' ELSE discovery END,
  CASE WHEN NOT private_account AND discovery='region' THEN region END,discovery_revision,
  CASE WHEN NOT private_account AND discovery='global' THEN worldwide_region END FROM accounts WHERE id=$1`,owner));if err!=nil{return err}
 operationReady,operation,err:=currentNativeProfileSave(ctx,tx,owner,owner,nativeDiscoverySaveKey,p.Revision)
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 payload:=map[string]any{"ownerId":owner,"preference":p,"canShareWorldwideRegion":true,"resultProofVersion":1}
 addNativeProfileSave(payload,operationReady,operation)
 respond(w,200,payload);return nil
}
func (s *server) discoverySave(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var input struct{
  Visibility string `json:"visibility"`
  Region *string `json:"region"`
  Revision int64 `json:"revision"`
  WorldwideRegion *string `json:"worldwideRegion"`
  Operation string `json:"operationId,omitempty"`
 }
 if err=decode(w,r,&input);err!=nil{return err}
 p:=discoveryPreference{Visibility:input.Visibility,Region:input.Region,Revision:input.Revision,WorldwideRegion:input.WorldwideRegion}
 if !oneOf(p.Visibility,"off","region","global")||p.Revision<0||p.Revision>=math.MaxInt64-1{return fail(400,"Invalid discovery preference.")}
 if p.Visibility=="region"{if p.Region==nil{return fail(400,"Enter a broad region.")};v:=normalizeDiscoveryRegion(*p.Region);if !validRegion(v){return fail(400,"Enter a broad region.")};p.Region=&v}else{p.Region=nil}
 var worldwideRegion *string
 changeWorldwide:=p.WorldwideRegion!=nil
 if changeWorldwide {
  clean:=normalizeDiscoveryRegion(*p.WorldwideRegion)
  if clean!="" {
   if p.Visibility!="global"||!validRegion(clean){return fail(400,"Choose a broad region to share in Worldwide discovery.")}
   worldwideRegion=&clean
  }
 }
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var private bool
 var currentMode string
 var currentRevision int64
 if err=tx.QueryRowContext(ctx,"SELECT private_account,discovery,discovery_revision FROM accounts WHERE id=$1",owner).Scan(&private,&currentMode,&currentRevision);err!=nil{return err}
 if private&&p.Visibility!="off"{return fail(403,"Turn off private account before enabling discovery.")}
 operationReady,priorOperation,err:=currentNativeProfileSave(ctx,tx,owner,owner,nativeDiscoverySaveKey,currentRevision)
 if err!=nil{return err}
 if input.Operation!=""{
  if !operationReady{return fail(503,"Discovery save confirmation is unavailable.")}
  if !connectionOperationID.MatchString(input.Operation){return fail(400,"Invalid discovery operation.")}
  if priorOperation!=nil&&priorOperation.Operation==input.Operation{return fail(409,"This discovery operation already has a receipt.")}
 }
 next,err:=scanDiscovery(tx.QueryRowContext(ctx,`UPDATE accounts SET discovery=$2,region=$3,
  worldwide_region=CASE WHEN $2<>'global' THEN NULL WHEN $5 THEN $6 WHEN discovery='global' AND NOT private_account THEN worldwide_region ELSE NULL END,
  discovery_revision=discovery_revision+1,revision=revision+1
  WHERE id=$1 AND discovery_revision=$4 RETURNING discovery,region,discovery_revision,worldwide_region`,
   owner,p.Visibility,p.Region,p.Revision,changeWorldwide,worldwideRegion))
 if errors.Is(err,sql.ErrNoRows){return fail(409,"Discovery changed. Refresh and retry.")};if err!=nil{return err}
 if private||currentMode!="global"||next.Visibility!="global"{
  if err=retireDiscoveryBoost(ctx,tx,owner,private||currentMode!="global");err!=nil{return err}
 }
 var operation *nativeProfileSaveOperation
 if input.Operation!=""{
  operation=&nativeProfileSaveOperation{Operation:input.Operation,ReviewedRevision:p.Revision,Revision:next.Revision}
  if err=writeNativeProfileSave(ctx,tx,owner,nativeDiscoverySaveKey,*operation);err!=nil{return err}
 }
 if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 payload:=map[string]any{"ownerId":owner,"preference":next,"canShareWorldwideRegion":true,"resultProofVersion":1,"worldwideRegionInput":p.WorldwideRegion}
 addNativeProfileSave(payload,operationReady,operation)
 respond(w,200,payload);return nil
}
// Profile-only verification assertion with the same expiring grant
// precedence as chat. No collectible or account update occurs on this read.
func(s *server) nativeProfileVerification(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};subject:=r.PathValue("subject");ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=expressionAudience(ctx,tx,owner,subject);err!=nil{return err}
 user,err:=nativeSender(ctx,tx,subject)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Profile unavailable.")};if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 respond(w,200,map[string]any{"viewerId":owner,"subjectId":subject,"assertion":user["verificationBadge"]})
 return nil
}
func (s *server) nativeMembership(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();subject:=r.PathValue("subject")
 var options *sql.TxOptions
 if owner!=subject{options=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}}
 tx,err:=s.db.BeginTx(ctx,options);if err!=nil{return err};defer tx.Rollback()
 // The owner's established collectible materialization is a write, so
 // serialize it with account security changes. Visitor reads never write.
 if owner==subject{if err=lockAccounts(ctx,tx,owner);err!=nil{return err}}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var joined time.Time
 err=tx.QueryRowContext(ctx,"SELECT created_at FROM accounts WHERE id=$1",subject).Scan(&joined)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Membership unavailable.")};if err!=nil{return err}
 if owner!=subject{
  low,high,e:=pair(owner,subject);if e!=nil{return e}
  b,e:=blocked(ctx,tx,owner,subject);if e!=nil{return e};c,e:=getConnection(ctx,tx,low,high);if e!=nil{return e}
  if b||c.State!="accepted"{return fail(404,"Membership unavailable.")}
 }
 m,err:=membershipAt(ctx,tx,subject);if err!=nil{return err}
 list:=[]map[string]any{};var progress,benefits any
 if owner==subject{
  conversations,messages:=pinLimits(m)
  var paidSince *time.Time
  if !inStoreReviewContext(ctx)&&(m.Tier=="pro"||m.Tier=="elite"){
   if err=tx.QueryRowContext(ctx,`SELECT min(issued_at) FROM membership_grants
    WHERE account_id=$1 AND source='billing' AND kind IN('pro','elite') AND issued_at<=now()
    AND expires_at>now() AND (revoked_at IS NULL OR revoked_at>now())`,owner).Scan(&paidSince);err!=nil{return err}
  }
  participation,e:=ownCommunityParticipation(ctx,tx,owner,m);if e!=nil{return e}
  allowance,e:=readPremiumCommunityAllowance(ctx,tx,owner,m);if e!=nil{return e}
  benefits=map[string]any{"version":1,"paidSince":paidSince,"editDeleteSeconds":int(membershipEditWindow(m)/time.Second),
   "pinnedChats":conversations,"pinnedMessages":messages,"communityParticipation":participation,"premiumCommunityAllowance":allowance}
  var friends int
  if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM connections c WHERE c.state='accepted' AND (c.low_id=$1 OR c.high_id=$1) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=c.low_id AND b.blocked=c.high_id) OR (b.blocked=c.low_id AND b.blocker=c.high_id))",owner).Scan(&friends);err!=nil{return err}
  target:=loyaltyTarget(joined)
  for kind,earned:=range map[string]bool{"connections-100":friends>=100,"loyalty-6-months":!time.Now().Before(target)}{
   if earned{if _,err=tx.ExecContext(ctx,"INSERT INTO collectibles(account_id,kind) VALUES($1,$2) ON CONFLICT DO NOTHING",owner,kind);err!=nil{return err}}
  }
  rows,err:=tx.QueryContext(ctx,"SELECT kind,earned_at FROM collectibles WHERE account_id=$1 ORDER BY kind",owner);if err!=nil{return err}
  for rows.Next(){var kind string;var at time.Time;if err=rows.Scan(&kind,&at);err!=nil{rows.Close();return err};list=append(list,map[string]any{"kind":kind,"earnedAt":at})}
  err=rows.Err();rows.Close();if err!=nil{return err}
  progress=map[string]any{"connections":min(100,friends),"loyaltyTarget":target,"communityAccountAge30Days":time.Since(joined)>=30*24*time.Hour}
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"viewerId":owner,"subjectId":subject,"tier":m.Tier,"verification":map[string]bool{"premium":m.Premium,"community":m.Community,"standard":m.Standard},"badge":m.Badge,"collectibles":list,"ownProgress":progress,"ownBenefits":benefits});return nil
}
func loyaltyTarget(joined time.Time)time.Time{
 j:=joined.UTC();start:=time.Date(j.Year(),j.Month(),1,j.Hour(),j.Minute(),j.Second(),j.Nanosecond(),time.UTC).AddDate(0,6,0)
 last:=start.AddDate(0,1,-1).Day()
 return start.AddDate(0,0,min(j.Day(),last)-1)
}
// Keep owner-query assertions on native routes rather than accept a caller's
// requested account as authority.
func requireNativeOwner(ctx context.Context,tx *sql.Tx,r *http.Request,owner string)error{
 if named:=r.URL.Query().Get("ownerId");named!=""&&named!=owner{return fail(403,"Account mismatch.")}
 return validSession(ctx,tx,r,owner)
}
