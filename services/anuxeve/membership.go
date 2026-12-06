package main
import(
 "context"
 "database/sql"
 "errors"
 "net/http"
 "time"
)
type membershipView struct{Tier string `json:"tier"`;Premium bool `json:"premium"`;Community bool `json:"community"`;Standard bool `json:"standard"`;Badge string `json:"badge"`}
func membershipAt(ctx context.Context,tx *sql.Tx,owner string)(membershipView,error){
 m:=membershipView{Tier:"basic",Badge:"none"}
 paidFilter:=""
 review:=inStoreReviewContext(ctx)
 if review{
  if err:=requireStoreReviewDatabase(ctx,tx);err!=nil{return m,err}
  paidFilter=" AND kind NOT IN ('pro','elite')"
 }
 rows,err:=tx.QueryContext(ctx,"SELECT kind FROM membership_grants WHERE account_id=$1 AND issued_at<=now() AND (expires_at IS NULL OR expires_at>now()) AND (revoked_at IS NULL OR revoked_at>now())"+paidFilter,owner)
 if err!=nil{return m,err};defer rows.Close();kinds:=map[string]bool{}
 for rows.Next(){var kind string;if err=rows.Scan(&kind);err!=nil{return m,err};kinds[kind]=true}
 if err=rows.Err();err!=nil{return m,err}
 if err=rows.Close();err!=nil{return m,err}
 if review{
  rows,err=tx.QueryContext(ctx,"SELECT DISTINCT tier FROM native_store_review_memberships WHERE account_id=$1 AND expires_at>clock_timestamp() AND tier IS NOT NULL",owner)
  if err!=nil{return m,err};defer rows.Close()
  for rows.Next(){var kind string;if err=rows.Scan(&kind);err!=nil{return m,err};kinds[kind]=true}
  if err=rows.Err();err!=nil{return m,err}
 }
 switch{case kinds["legacy"]:m.Tier="legacy";case kinds["elite"]:m.Tier="elite";case kinds["pro"]:m.Tier="pro"}
 m.Premium=m.Tier!="basic";m.Community=kinds["community"];m.Standard=kinds["identity"]
 switch{case m.Premium:m.Badge="premium";case m.Community:m.Badge="community";case m.Standard:m.Badge="standard"}
 return m,nil
}
func membershipEditWindow(m membershipView) time.Duration {
 if m.Premium{return 24*time.Hour};return 15*time.Minute
}
func (s *server) membership(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err};if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"ownerId":owner,"membership":m});return nil
}
type expression struct{
 Theme string `json:"theme"`;Aura string `json:"aura"`;Mood string `json:"mood"`;BioStyle string `json:"bioStyle"`;Layout string `json:"layout"`;Music string `json:"music"`;Visibility string `json:"visibility"`;Revision int64 `json:"revision"`
 NameMotion bool `json:"-"`
 StatusMotion string `json:"-"`
 AvatarExpression bool `json:"-"`
 BioFont string `json:"-"` // optional native-only fields; not part of the legacy contract
 BioGradient, BioAnimated *bool `json:"-"`
}
func (e expression) valid()bool{return oneOf(e.Theme,"classic","forest","ocean","city")&&oneOf(e.Aura,"none","amber","jade","moon","rose","pulse","diamond")&&oneOf(e.Mood,"none","calm","joyful","reflective","focused","dreamy","vibrant","dark","dreamcore")&&oneOf(e.BioStyle,"plain","serif","mono","gradient")&&oneOf(e.Layout,"classic","dynamic","immersive")&&oneOf(e.Music,"none","dawn","tide","starlight")&&oneOf(e.Visibility,"private","connections")&&e.Revision>=0}
func (e expression) allowed(m membershipView)bool{
 elite:=m.Tier=="elite"||m.Tier=="legacy"
 if !m.Premium&&(e.Theme!="classic"||e.Aura=="pulse"||e.Aura=="diamond"||e.BioStyle=="gradient"||e.Layout!="classic"||e.NameMotion){return false}
 if !elite&&(e.Aura=="diamond"||e.Layout=="immersive"){return false}
 return true
}
func effectiveExpression(e expression,m membershipView)expression{
 if !m.Premium{e.NameMotion=false;e.Theme="classic";if e.Aura=="pulse"||e.Aura=="diamond"{e.Aura="amber"};if e.BioStyle=="gradient"{e.BioStyle="plain"};e.Layout="classic"}
 if m.Tier!="elite"&&m.Tier!="legacy"{if e.Aura=="diamond"{e.Aura="pulse"};if e.Layout=="immersive"{e.Layout="dynamic"}}
 return e
}
func readExpression(ctx context.Context,tx *sql.Tx,id string)(expression,error){
 var e expression;err:=tx.QueryRowContext(ctx,"SELECT theme,aura,mood,bio_style,layout,music,visibility,revision,coalesce((to_jsonb(profile_expression)->>'name_motion')::boolean,false),coalesce((to_jsonb(profile_expression)->>'avatar_expression')::boolean,false),coalesce(to_jsonb(profile_expression)->>'bio_font','legacy'),(to_jsonb(profile_expression)->>'bio_gradient')::boolean,(to_jsonb(profile_expression)->>'bio_animated')::boolean,coalesce(to_jsonb(profile_expression)->>'status_motion','still') FROM profile_expression WHERE account_id=$1",id).Scan(&e.Theme,&e.Aura,&e.Mood,&e.BioStyle,&e.Layout,&e.Music,&e.Visibility,&e.Revision,&e.NameMotion,&e.AvatarExpression,&e.BioFont,&e.BioGradient,&e.BioAnimated,&e.StatusMotion)
 if errors.Is(err,sql.ErrNoRows){return expression{Theme:"classic",Aura:"amber",Mood:"calm",BioStyle:"plain",BioFont:"legacy",Layout:"classic",Music:"none",Visibility:"private"},nil}
 return e,err
}
func (s *server) expression(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();subject:=r.URL.Query().Get("subject");if subject==""{subject=owner}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 m,err:=membershipAt(ctx,tx,subject);if err!=nil{return err}
 e,err:=readExpression(ctx,tx,subject);if err!=nil{return err}
 var u user
 u,err=scanUser(tx.QueryRowContext(ctx,"SELECT "+userColumns+" FROM accounts WHERE id=$1",subject));if errors.Is(err,sql.ErrNoRows){return fail(404,"Profile unavailable.")};if err!=nil{return err}
 if subject!=owner{
  low,high,e2:=pair(owner,subject);if e2!=nil{return e2}
  c,e2:=getConnection(ctx,tx,low,high);if e2!=nil{return e2}
  b,e2:=blocked(ctx,tx,owner,subject);if e2!=nil{return e2}
  if b||c.State!="accepted"||e.Visibility!="connections"{return fail(404,"Profile expression unavailable.")}
 }
 extra,err:=readWorldExtras(ctx,tx,subject,e.Visibility);if err!=nil{return err}
 if subject!=owner{if extra.MusicVisibility!="connections"{e.Music="none"};if extra.SceneVisibility!="connections"{e.Theme="classic"}}
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"ownerId":owner,"subjectId":subject,"profile":u,"membership":m,"expression":effectiveExpression(e,m)});return nil
}
func (s *server) saveExpression(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();var e expression
 if err=decode(w,r,&e);err!=nil{return err};if !e.valid(){return fail(400,"Invalid expression settings.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 m,err:=membershipAt(ctx,tx,owner);if err!=nil{return err};if !e.allowed(m){return fail(403,"This profile option requires an active membership.")}
 old,err:=readExpression(ctx,tx,owner);if err!=nil{return err};if old.Revision!=e.Revision{return fail(409,"Profile changed. Refresh and retry.")}
 e.Revision++
 if _,err=tx.ExecContext(ctx,"INSERT INTO profile_expression(account_id,theme,aura,mood,bio_style,layout,music,visibility,revision) VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9) ON CONFLICT(account_id) DO UPDATE SET theme=excluded.theme,aura=excluded.aura,mood=excluded.mood,bio_style=excluded.bio_style,layout=excluded.layout,music=excluded.music,visibility=excluded.visibility,revision=excluded.revision",owner,e.Theme,e.Aura,e.Mood,e.BioStyle,e.Layout,e.Music,e.Visibility,e.Revision);err!=nil{return err}
 // Svelte's original visibility selector explicitly governs the whole
 // expression. Preserve native independent choices unless visibility changes.
 if old.Visibility!=e.Visibility{if _,err=tx.ExecContext(ctx,"UPDATE profile_expression SET music_visibility=$2,scene_visibility=$2 WHERE account_id=$1",owner,e.Visibility);err!=nil{return err}}
 if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"subjectId":owner,"membership":m,"expression":e});return nil
}
