package main

import (
 "context"
 "crypto/hmac"
 "database/sql"
 "encoding/base64"
 "encoding/json"
 "errors"
 "net/http"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
)

type profile struct{
 user
 Private bool `json:"privateAccount"`
 Presence string `json:"presence"`
 Discovery string `json:"discovery"`
 Region *string `json:"region"`
 Revision int64 `json:"revision"`
}
func readProfile(row scanner)(profile,error){
 var p profile
 fields:=append(userScanDest(&p.user),&p.Private,&p.Presence,&p.Discovery,&p.Region,&p.Revision)
 err:=row.Scan(fields...);p.Bio=p.About;return p,err
}
const profileColumns=userColumns+",private_account,presence,discovery,region,revision"
func (s *server) profile(w http.ResponseWriter,r *http.Request)error{
 token:=bearer(r);if token==""{return fail(401,"Sign in.")}
 p,err:=readProfile(s.db.QueryRowContext(r.Context(),"SELECT "+profileColumns+` FROM accounts a
  JOIN sessions se ON se.account_id=a.id
  WHERE se.token_hash=$1 AND se.revoked_at IS NULL AND se.expires_at>now()`,hashToken(token)))
 if errors.Is(err,sql.ErrNoRows){return fail(401,"Sign in again.")};if err!=nil{return err}
 respond(w,200,p);return nil
}
func oneOf(s string,values ...string)bool{for _,v:=range values{if s==v{return true}};return false}
func (s *server) updateProfile(w http.ResponseWriter,r *http.Request)error{
 id,err:=s.actor(r);if err!=nil{return err}
 var b struct{Name string `json:"name"`;About string `json:"about"`;Private bool `json:"privateAccount"`;Presence string `json:"presence"`;Discovery string `json:"discovery"`;Region *string `json:"region"`;Revision int64 `json:"revision"`}
 if err=decode(w,r,&b);err!=nil{return err}
 b.Name=strings.TrimSpace(b.Name);b.About=strings.TrimSpace(b.About)
 if utf8.RuneCountInString(b.Name)<1||utf8.RuneCountInString(b.Name)>60||utf8.RuneCountInString(b.About)>280||!oneOf(b.Presence,"available","away","dnd","invisible")||!oneOf(b.Discovery,"off","region","global")||b.Revision<0{return fail(400,"Invalid profile settings.")}
 if b.Discovery=="region"{if b.Region==nil{return fail(400,"Choose a broad region.")};v:=strings.ToLower(strings.Join(strings.Fields(*b.Region)," "));if !validRegion(v){return fail(400,"Choose a broad region.")};b.Region=&v}else{b.Region=nil}
 if b.Private{b.Discovery="off";b.Region=nil}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,id);err!=nil{return err};if err=validSession(ctx,tx,r,id);err!=nil{return err}
 old,err:=readProfile(tx.QueryRowContext(ctx,"SELECT "+profileColumns+" FROM accounts WHERE id=$1",id));if err!=nil{return err}
 if old.Private{b.Discovery="off";b.Region=nil}
 p,err:=readProfile(tx.QueryRowContext(ctx,`UPDATE accounts SET name=$2,about=$3,private_account=$4,presence=$5,
  last_active_at=CASE WHEN presence='invisible' OR $5='invisible' THEN NULL ELSE last_active_at END,
  discovery=$6,region=$7,
  worldwide_region=CASE WHEN discovery='global' AND $6='global' AND NOT private_account AND NOT $4 THEN worldwide_region END,
  discovery_revision=discovery_revision+CASE WHEN discovery IS DISTINCT FROM $6 OR region IS DISTINCT FROM $7
   OR (worldwide_region IS NOT NULL AND (discovery<>'global' OR $6<>'global' OR private_account OR $4)) THEN 1 ELSE 0 END,
  revision=revision+1 WHERE id=$1 AND revision=$8 RETURNING `+profileColumns,id,b.Name,b.About,b.Private,b.Presence,b.Discovery,b.Region,b.Revision))
 if errors.Is(err,sql.ErrNoRows){return fail(409,"Profile changed. Refresh and retry.")};if err!=nil{return err}
 if old.Private||old.Discovery!="global"||p.Private||p.Discovery!="global"{
  if err=retireDiscoveryBoost(ctx,tx,id,old.Private||old.Discovery!="global");err!=nil{return err}
 }
 fields:=[]string{};if old.Private!=p.Private{fields=append(fields,"privateAccount")};if old.Presence!=p.Presence{fields=append(fields,"presenceMode")}
 if err=stampWebSettings(ctx,tx,id,fields);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,p);return nil
}
type discoveryCursor struct {
 After string `json:"a"`
 Until int64 `json:"u"`
 Rank *int `json:"r,omitempty"`
}

type discoveryRankScanner struct{ row scanner; rank *int }
func (r discoveryRankScanner) Scan(args ...any) error { return r.row.Scan(append(args,r.rank)...) }

type discoveryCard struct {
 ID string `json:"id"`
 Name string `json:"name"`
 Username string `json:"username"`
 Color string `json:"color"`
 Avatar *string `json:"avatar"`
 About string `json:"about"`
}

func discoveryCards(rows []user) []discoveryCard {
 cards:=make([]discoveryCard,0,len(rows))
 for _,row:=range rows {
  cards=append(cards,discoveryCard{ID:row.ID,Name:row.Name,Username:row.Username,Color:row.Color,Avatar:row.Avatar})
 }
 return cards
}

func (s *server) discover(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 id,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 scope:=r.URL.Query().Get("scope");if scope==""{scope="global"}
 params:=r.URL.Query()
 after:=params.Get("after");requestedQuery:=params.Get("q");rawQuery:=strings.TrimSpace(requestedQuery)
 version:=params.Get("cursorVersion")
 if len(params["cursorVersion"])>1 || len(params["after"])>1 || (version!=""&&version!="2"){
  return fail(400,"Invalid discovery cursor version.")
 }
 limit:=128;if version=="2"{limit=512}
 handlesOnly:=strings.HasPrefix(rawQuery,"@")
 q:=strings.ToLower(strings.TrimSpace(strings.TrimPrefix(rawQuery,"@")))
 // New native clients request a distinct exact lookup. Existing @prefix
 // clients can still paginate; exact search cannot paginate or use boosts.
 handleMatch:=params.Get("handleMatch")
 exactHandle:=handleMatch=="exact-v1"
 if len(params["handleMatch"])>1 || (handleMatch!=""&&!exactHandle) ||
  (exactHandle&&(!handlesOnly||!usernameRE.MatchString(q)||after!="")){
  return fail(400,"Enter one complete username after @.")
 }
 ranked:=version=="2"&&params.Get("rankPaid")=="1"&&scope=="global"&&q!=""&&!handlesOnly
 rawRegion:=r.URL.Query().Get("inRegion");filterRegion:=normalizeDiscoveryRegion(rawRegion)
 rawRevision:=r.URL.Query().Get("expectedDiscoveryRevision")
 expectedRevision:=int64(-1)
 if rawRevision!=""{
  expected,parseErr:=strconv.ParseInt(rawRevision,10,64)
  if parseErr!=nil||expected<0{return fail(400,"Invalid discovery revision.")}
  expectedRevision=expected
 }
 if !oneOf(scope,"global","region")||len(after)>limit||len(requestedQuery)>512||len(q)>128||
   (version=="2"&&expectedRevision<0)||
   (filterRegion!=""&&(scope!="global"||!validRegion(filterRegion))){return fail(400,"Invalid discovery query.")}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,id);err!=nil{return err}
 var mode string;var region *string;var private bool;var revision int64
 if err=tx.QueryRowContext(ctx,"SELECT discovery,region,private_account,discovery_revision FROM accounts WHERE id=$1",id).Scan(&mode,&region,&private,&revision);err!=nil{return err}
 if expectedRevision>=0&&(expectedRevision!=revision||mode!=scope){return fail(409,"Discovery settings changed. Refresh before continuing.")}
 if private||mode=="off"||(scope=="region"&&mode!="region"){return fail(403,"Enable the matching discovery setting.")}
 scanAfter:=after
 scanRank:=-1
 // Bind the keyset to the exact signed account, query, broad region and
 // reviewed discovery setting. Neither the bearer nor its hash is returned.
 signCursor:=func(body string)string{
  namespace:="native-discovery-page-v2"
  if ranked{namespace="native-discovery-paid-search-page-v1"}
  return s.digest(namespace,id,hashToken(bearer(r)),scope,requestedQuery,filterRegion,
   strconv.FormatInt(revision,10),body)
 }
 if version=="2"&&after!=""{
  bad:=func()error{
   respond(w,http.StatusGone,map[string]any{"error":"Discovery page expired. Open the first page.","code":"discovery_cursor_unavailable"})
   return nil
  }
  parts:=strings.Split(after,".")
  if len(parts)!=3||parts[0]!="d2"||!hmac.Equal([]byte(parts[2]),[]byte(signCursor(parts[1]))){return bad()}
  raw,decodeErr:=base64.RawURLEncoding.DecodeString(parts[1]);if decodeErr!=nil{return bad()}
  var cursor discoveryCursor
  if json.Unmarshal(raw,&cursor)!=nil||cursor.After==""||len(cursor.After)>128||cursor.Until<=time.Now().Unix(){return bad()}
  if ranked{
   if cursor.Rank==nil||*cursor.Rank<0||*cursor.Rank>3{return bad()}
   scanRank=*cursor.Rank
  }else if cursor.Rank!=nil{return bad()}
  scanAfter=cursor.After
 }
 legacy:=`EXISTS(SELECT 1 FROM membership_grants g WHERE g.account_id=a.id AND g.kind='legacy' AND g.issued_at<=now()
  AND (g.expires_at IS NULL OR g.expires_at>now()) AND (g.revoked_at IS NULL OR g.revoked_at>now()))`
 elite:=`EXISTS(SELECT 1 FROM membership_grants g WHERE g.account_id=a.id AND g.kind='elite' AND g.issued_at<=now()
  AND g.expires_at>now() AND (g.revoked_at IS NULL OR g.revoked_at>now()))`
 if ranked&&inStoreReviewContext(ctx){
  if err=requireStoreReviewDatabase(ctx,tx);err!=nil{return err}
  elite=`EXISTS(SELECT 1 FROM native_store_review_memberships g WHERE g.account_id=a.id AND g.tier='elite' AND g.expires_at>now())`
 }
 // Relevance and consent come before paid placement. Exact names/handles
 // never move behind paid partial matches; neither @ search uses paid ranking.
 rows,err:=tx.QueryContext(ctx,`WITH matches AS (
  SELECT a.*,CASE WHEN NOT $8 THEN 3 WHEN username=$5 OR lower(name)=$5 THEN 0
   WHEN `+legacy+` THEN 1 WHEN `+elite+` THEN 2 ELSE 3 END AS relevance
  FROM accounts a WHERE id<>$1 AND NOT private_account AND discovery=$2
   AND ($2='global' OR a.region=$3 OR CASE
    -- Keep the exact comparison fast; only Nearby's different UTF-8
    -- spellings need a canonical comparison. This is not a place alias.
    WHEN $2='region' AND a.region<>$3 AND current_setting('server_encoding')='UTF8'
    THEN normalize(a.region, NFC) COLLATE "C" =
         normalize(CASE WHEN current_setting('server_encoding')='UTF8' THEN $3::text END, NFC) COLLATE "C"
    ELSE false END)
   AND ($6='' OR ($2='global' AND (a.worldwide_region=$6 OR CASE
    -- Worldwide's separate shared label is also a spelling comparison,
    -- not a place alias. Never fall back to the private Nearby label.
    WHEN a.worldwide_region IS NOT NULL AND a.worldwide_region<>$6
      AND current_setting('server_encoding')='UTF8'
    THEN normalize(a.worldwide_region, NFC) COLLATE "C" =
         normalize(CASE WHEN current_setting('server_encoding')='UTF8' THEN $6::text END, NFC) COLLATE "C"
    ELSE false END)))
   AND (($10 AND username=$5)
    OR (NOT $10 AND (($7 AND $5<>'' AND strpos(username,$5)=1)
      OR (NOT $7 AND ($5='' OR strpos(lower(name),$5)>0 OR strpos(username,$5)>0)))))
   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id))
 ) SELECT `+userColumns+`,relevance FROM matches
 WHERE (NOT $8 AND id COLLATE "C">$4) OR ($8 AND (relevance>$9 OR (relevance=$9 AND id COLLATE "C">$4)))
 ORDER BY relevance,id COLLATE "C" LIMIT 31`,id,scope,region,scanAfter,q,filterRegion,handlesOnly,ranked,scanRank,exactHandle)
 if err!=nil{return err};defer rows.Close();people:=[]user{};ranks:=[]int{}
 for rows.Next(){var rank int;u,e:=scanUser(discoveryRankScanner{rows,&rank});if e!=nil{return e};people=append(people,u);ranks=append(ranks,rank)}
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 var next *string
 if len(people)>30{
  key:=people[29].ID
  if version=="2"{
   var rank *int
   if ranked{rank=&ranks[29]}
   raw,e:=json.Marshal(discoveryCursor{After:key,Until:time.Now().Add(10*time.Minute).Unix(),Rank:rank});if e!=nil{return e}
   body:=base64.RawURLEncoding.EncodeToString(raw)
   key="d2."+body+"."+signCursor(body)
  }
  next=&key;people=people[:30];ranks=ranks[:30]
 }
 var liveSpotlights []discoverySpotlight
 if scope=="global"&&after==""&&q==""&&!handlesOnly&&filterRegion==""{
  liveSpotlights,err=discoverSpotlights(ctx,tx,id);if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 spotlights:=make([]user,0,len(liveSpotlights))
 displayFor:=make(map[string]int64,len(liveSpotlights))
 for _,row:=range liveSpotlights{
  if row.remainingMs<=0{continue}
  spotlights=append(spotlights,row.person)
  // A client refreshes before this cap. A suspended or stalled refresh
  // may not keep advertising a profile even if the boost lasts longer.
  displayFor[row.person.ID]=min(row.remainingMs,int64(20_000))
 }
 w.Header().Set("Cache-Control","private, no-store")
 var appliedRegion any;if filterRegion!=""{appliedRegion=rawRegion}
 proof:=map[string]any{"version":1,"query":requestedQuery,"after":after,"revision":revision,"displayForMs":20_000}
 if exactHandle{proof["handleMatch"]="exact-v1"}
 if version=="2"{
  proof["cursorVersion"]=2
  if ranked{proof["relevanceRanks"]=ranks}
  respond(w,200,map[string]any{"ownerId":id,"scope":scope,"people":discoveryCards(people),"nextCursor":next,
   "regionQuery":appliedRegion,"spotlights":discoveryCards(spotlights),"spotlightDisplayForMs":displayFor,"proof":proof})
 }else{
  respond(w,200,map[string]any{"ownerId":id,"scope":scope,"people":people,"nextCursor":next,
   "regionQuery":appliedRegion,"spotlights":spotlights,"spotlightDisplayForMs":displayFor,"proof":proof})
 }
 return nil
}
func pair(a,b string)(string,string,error){if a==b||a==""||b==""||len(b)>128{return "","",fail(400,"Choose another account.")};if a>b{return b,a,nil};return a,b,nil}
func lockAccounts(ctx context.Context,tx *sql.Tx,ids ...string)error{
 if len(ids)==2&&ids[0]>ids[1]{ids[0],ids[1]=ids[1],ids[0]}
 for _,id:=range ids{var actual string;err:=tx.QueryRowContext(ctx,"SELECT id FROM accounts WHERE id=$1 FOR UPDATE",id).Scan(&actual);if errors.Is(err,sql.ErrNoRows){return fail(404,"Account unavailable.")};if err!=nil{return err}}
 return nil
}
func validSession(ctx context.Context,tx *sql.Tx,r *http.Request,owner string)error{
 var ok bool;err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM sessions WHERE token_hash=$1 AND account_id=$2 AND revoked_at IS NULL AND expires_at>now())",hashToken(bearer(r)),owner).Scan(&ok);if err!=nil{return err};if !ok{return fail(401,"Sign in again.")};return nil
}
func blocked(ctx context.Context,tx *sql.Tx,a,b string)(bool,error){
 var yes bool;err:=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM blocks WHERE (blocker=$1 AND blocked=$2) OR (blocked=$1 AND blocker=$2))",a,b).Scan(&yes);return yes,err
}
type connectionRow struct{State string;Requester *string;Revision int64;SignalKind string}
func getConnection(ctx context.Context,tx *sql.Tx,low,high string)(connectionRow,error){
 var c connectionRow;err:=tx.QueryRowContext(ctx,"SELECT state,requester,revision,signal_kind FROM connections WHERE low_id=$1 AND high_id=$2",low,high).Scan(&c.State,&c.Requester,&c.Revision,&c.SignalKind)
 if errors.Is(err,sql.ErrNoRows){return connectionRow{State:"none"},nil};return c,err
}
func (c connectionRow) view(owner string)string{
 if c.State=="accepted"{return "connected"};if c.State=="none"{return "none"};if c.Requester!=nil&&*c.Requester==owner{return "outgoing"};return "incoming"
}
func connectionReceipt(owner,peer string,c connectionRow)map[string]any{
 result:=map[string]any{"ownerId":owner,"peerId":peer,"state":c.view(owner),"revision":c.Revision,"supportsFlare":true}
 if c.State!="none"{result["signalKind"]=c.SignalKind}
 return result
}
func connectionOwner(r *http.Request,owner string)error{
 if values,ok:=r.URL.Query()["ownerId"];ok&&(len(values)!=1||values[0]!=owner){return fail(403,"Account mismatch.")}
 return nil
}
func (s *server) connection(w http.ResponseWriter,r *http.Request)error{return s.connectionAction(w,r,false)}
func (s *server) changeConnection(w http.ResponseWriter,r *http.Request)error{return s.connectionAction(w,r,true)}
func (s *server) connectionAction(w http.ResponseWriter,r *http.Request,change bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=connectionOwner(r,owner);err!=nil{return err};peer:=r.PathValue("peer");low,high,err:=pair(owner,peer);if err!=nil{return err}
 var b struct{Action string `json:"action"`;Revision int64 `json:"revision"`;Operation string `json:"operationId,omitempty"`;Fence string `json:"reviewedFence,omitempty"`;CancelPending bool `json:"cancelPending,omitempty"`;TreeReview *profileTreeResidentReview `json:"treeResidentReview,omitempty"`}
 if change{
  if err=decode(w,r,&b);err!=nil{return err}
  if b.Revision<0||!oneOf(b.Action,"spark","flare","accept","decline","cancel","remove")||
   (b.Operation!=""&&!connectionOperationID.MatchString(b.Operation)) ||
   (b.Fence!=""&&(!connectionFenceRE.MatchString(b.Fence)||b.Operation=="")) || (b.CancelPending&&b.Fence==""){return fail(400,"Invalid connection action.")}
 }
 ctx:=r.Context()
 var options *sql.TxOptions
 if !change { options=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead} }
 tx,err:=s.db.BeginTx(ctx,options);if err!=nil{return err};defer tx.Rollback()
 if change{
  if err=lockAccounts(ctx,tx,low,high);err!=nil{return err}
 }else{
  // Profile refreshes must not acquire write locks on either account.
  // Read existence, authentication and the pair at one consistent snapshot.
  var exists bool
  if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM accounts WHERE id=$1)",peer).Scan(&exists);err!=nil{return err}
  if !exists{return fail(404,"Connection unavailable.")}
 }
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 yes,err:=blocked(ctx,tx,owner,peer);if err!=nil{return err};if yes{return fail(404,"Connection unavailable.")}
 c,err:=getConnection(ctx,tx,low,high);if err!=nil{return err}
 prior:=c
 operation,err:=readConnectionOperation(ctx,tx,owner,peer,c);if err!=nil{return err}
 autoSupported:=r.URL.Query().Get("autoAcceptReceipt")=="1"
 fence:="0"
 if operation!=nil&&operation.Fence!=""{fence=operation.Fence}
 replay:=change&&b.Operation!=""&&operation!=nil&&operation.Operation==b.Operation
 if replay&&(operation.Action!=b.Action||operation.Reviewed!=b.Revision||operation.AutoAccept!=autoSupported||operation.ReviewedFence!=b.Fence){
  return fail(409,"This connection operation has different instructions.")
 }
 if change&&!replay&&b.Fence!=""&&(b.Fence!=fence||b.Revision!=c.Revision){
  return fail(409,"The request changed. Review the current connection.")
 }
 if change&&!replay&&b.CancelPending{
  fence,err=randomHex(16);if err!=nil{return err}
  operation=&connectionOperationReceipt{Operation:b.Operation,Action:b.Action,Reviewed:b.Revision,Revision:c.Revision,
   AutoAccept:autoSupported,State:c.view(owner),Signal:connectionSignal(c),Fence:fence,ReviewedFence:b.Fence,Cancelled:true}
  if err=writeConnectionOperation(ctx,tx,owner,peer,*operation);err!=nil{return err}
 }
 if change&&!replay&&!b.CancelPending{
  c,err=connectionTransition(c,owner,b.Action,b.Revision)
  if err!=nil{return err}
  if oneOf(b.Action,"spark","flare"){
   recipient,readErr:=readConnectionPreferences(ctx,tx,peer);if readErr!=nil{return readErr}
   if !recipient.allowsNewRequest(b.Action){return fail(409,"This connection request is unavailable.")}
   if autoSupported{
    auto,capErr:=mayAutoAccept(ctx,tx,owner,peer,b.Action);if capErr!=nil{return capErr}
    if auto{c.State="accepted"}
   }
  }
  if b.Action=="accept"{if err=checkConnectionCapacity(ctx,tx,owner,peer);err!=nil{return err}}
  if oneOf(c.State,"accepted","none"){if err=retireConnectionRuleWindow(ctx,tx,low,high,c.State=="accepted");err!=nil{return err}}
  if _,err=tx.ExecContext(ctx,"INSERT INTO connections(low_id,high_id,state,requester,revision,signal_kind) VALUES($1,$2,$3,$4,$5,$6) ON CONFLICT(low_id,high_id) DO UPDATE SET state=excluded.state,requester=excluded.requester,revision=excluded.revision,signal_kind=excluded.signal_kind",low,high,c.State,c.Requester,c.Revision,c.SignalKind);err!=nil{return err}
  operation=nil
  if b.Operation!=""{
   operation=&connectionOperationReceipt{Operation:b.Operation,Action:b.Action,Reviewed:b.Revision,Revision:c.Revision,
    AutoAccept:autoSupported,State:c.view(owner),Signal:connectionSignal(c)}
   if b.Fence!=""{
    fence,err=randomHex(16);if err!=nil{return err}
    operation.Fence,operation.ReviewedFence=fence,b.Fence
   }else{fence="0"}
   if err=writeConnectionOperation(ctx,tx,owner,peer,*operation);err!=nil{return err}
  }else{fence="0"}
 }
 result:=connectionReceipt(owner,peer,c)
 result["connectionOperationVersion"]=1
 result["recoveryFence"]=fence
 if operation!=nil&&(!operation.Cancelled||b.Fence!=""||r.URL.Query().Get("recovery")=="1"){result["operation"]=operation}
 preferences,err:=readConnectionPreferences(ctx,tx,owner);if err!=nil{return err}
 result["preferredSignal"]=preferences.Preferred
 ownRule,err:=readConnectionRule(ctx,tx,owner,peer);if err!=nil{return err}
 ruleOp,err:=readConnectionRuleOperation(ctx,tx,owner,peer,ownRule);if err!=nil{return err}
 result["autoAcceptRule"]=connectionRulePayload(ownRule,ruleOp)
 if err=tx.Commit();err!=nil{return err}
 if change&&!replay&&!b.CancelPending&&b.TreeReview!=nil {
  if cause:=s.profileTreeResidentCauseFor(ctx,owner,peer,hashToken(bearer(r)),prior,operation,b.TreeReview);cause!=nil{result["treeResidentReceipt"]=cause}
 }
 w.Header().Set("Cache-Control","private, no-store");respond(w,200,result);return nil
}
func (s *server) connections(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=connectionOwner(r,owner);err!=nil{return err};after:=r.URL.Query().Get("after");filter:=r.URL.Query().Get("filter");if filter==""{filter="all"};if len(after)>128||!oneOf(filter,"all","incoming","outgoing"){return fail(400,"Invalid page.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT a.id,a.name,a.username,c.state,c.requester,c.revision,c.signal_kind FROM connections c JOIN accounts a ON a.id=CASE WHEN c.low_id=$1 THEN c.high_id ELSE c.low_id END WHERE (c.low_id=$1 OR c.high_id=$1) AND c.state<>'none' AND a.id COLLATE \"C\">$2 AND ($3='all' OR (c.state='pending' AND (($3='incoming' AND c.requester<>$1) OR ($3='outgoing' AND c.requester=$1)))) AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id)) ORDER BY a.id COLLATE \"C\" LIMIT 51",owner,after,filter)
 if err!=nil{return err};defer rows.Close()
 items:=[]map[string]any{}
 for rows.Next(){var id,name,username string;var c connectionRow;if err=rows.Scan(&id,&name,&username,&c.State,&c.Requester,&c.Revision,&c.SignalKind);err!=nil{return err};items=append(items,map[string]any{"peerId":id,"name":name,"username":username,"state":c.view(owner),"revision":c.Revision,"signalKind":c.SignalKind})}
 if err=rows.Err();err!=nil{return err};var next any;if len(items)>50{items=items[:50];next=items[49]["peerId"]}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 receipt:=map[string]any{"version":1,"filter":filter,"after":after}
 respond(w,200,map[string]any{"ownerId":owner,"connections":items,"nextCursor":next,"pageProof":receipt,"connectionOperationVersion":1});return nil
}
// Only the recipient gets a count, with the same block filtering as the inbox.
func (s *server) incomingConnectionCount(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err};if err=connectionOwner(r,owner);err!=nil{return err}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var count int64
 err=tx.QueryRowContext(ctx,`SELECT count(*) FROM (
  SELECT high_id AS peer FROM connections WHERE low_id=$1 AND state='pending' AND requester=high_id
  UNION ALL
  SELECT low_id AS peer FROM connections WHERE high_id=$1 AND state='pending' AND requester=low_id
 ) incoming WHERE NOT EXISTS (
  SELECT 1 FROM blocks b WHERE (b.blocker=$1 AND b.blocked=incoming.peer) OR (b.blocked=$1 AND b.blocker=incoming.peer)
 )`,owner).Scan(&count)
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 respond(w,200,map[string]any{"ownerId":owner,"pendingCount":count});return nil
}
func (s *server) block(w http.ResponseWriter,r *http.Request)error{return s.setBlock(w,r,true)}
func (s *server) unblock(w http.ResponseWriter,r *http.Request)error{return s.setBlock(w,r,false)}
func (s *server) setBlock(w http.ResponseWriter,r *http.Request,value bool)error{
 return s.applyBlock(w,r,&value,false)
}
