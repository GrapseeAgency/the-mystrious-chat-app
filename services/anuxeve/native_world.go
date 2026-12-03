package main

import(
 "context"
 "database/sql"
 "math"
 "net/http"
 "time"
)
type worldExtras struct{TreeOverride *string;MusicVisibility,SceneVisibility string}
func readWorldExtras(ctx context.Context,tx *sql.Tx,owner,visibility string)(worldExtras,error){
 var x worldExtras
 err:=tx.QueryRowContext(ctx,"SELECT (SELECT tree_override FROM profile_expression WHERE account_id=$1),coalesce((SELECT music_visibility FROM profile_expression WHERE account_id=$1),$2),coalesce((SELECT scene_visibility FROM profile_expression WHERE account_id=$1),$2)",owner,visibility).Scan(&x.TreeOverride,&x.MusicVisibility,&x.SceneVisibility)
 return x,err
}
func expressionWrite(ctx context.Context,tx *sql.Tx,owner string,e expression,x worldExtras)error{
 _,err:=tx.ExecContext(ctx,"INSERT INTO profile_expression(account_id,theme,aura,mood,bio_style,layout,music,visibility,revision,tree_override,music_visibility,scene_visibility) VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12) ON CONFLICT(account_id) DO UPDATE SET theme=excluded.theme,aura=excluded.aura,mood=excluded.mood,bio_style=excluded.bio_style,layout=excluded.layout,music=excluded.music,visibility=excluded.visibility,revision=excluded.revision,tree_override=excluded.tree_override,music_visibility=excluded.music_visibility,scene_visibility=excluded.scene_visibility",owner,e.Theme,e.Aura,e.Mood,e.BioStyle,e.Layout,e.Music,e.Visibility,e.Revision,x.TreeOverride,x.MusicVisibility,x.SceneVisibility)
 if err!=nil{return err};_,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);return err
}
func expressionAudience(ctx context.Context,tx *sql.Tx,owner,subject string)error{
 if owner==subject{return nil};low,high,err:=pair(owner,subject);if err!=nil{return err}
 c,err:=getConnection(ctx,tx,low,high);if err!=nil{return err};b,err:=blocked(ctx,tx,owner,subject);if err!=nil{return err}
 if b||c.State!="accepted"{return fail(404,"Profile unavailable.")};return nil
}
type nativeStyleData struct{Mood string `json:"mood"`;Aura string `json:"aura"`;BioStyle string `json:"bioStyle"`;Visibility string `json:"visibility"`;Revision int64 `json:"revision"`}
func styleReceipt(owner,subject,bio string,e expression,m membershipView)map[string]any{
 e=effectiveExpression(e,m)
 aura:=[]string{"none","amber","jade","moon","rose"};bios:=[]string{"plain","serif","mono"}
 if m.Premium{aura=append(aura,"pulse");bios=append(bios,"gradient")};if oneOf(m.Tier,"elite","legacy"){aura=append(aura,"diamond")}
 style:=nativeStyleData{e.Mood,e.Aura,e.BioStyle,e.Visibility,e.Revision}
 return map[string]any{"viewerId":owner,"subjectId":subject,"style":style,"bio":bio,"options":map[string]any{"moods":[]string{"none","calm","joyful","reflective","focused","dreamy","vibrant","dark","dreamcore"},"auras":aura,"bios":bios}}
}
func(s *server) nativeStyle(w http.ResponseWriter,r *http.Request)error{return s.nativeStyleAction(w,r,false)}
func(s *server) nativeSaveStyle(w http.ResponseWriter,r *http.Request)error{return s.nativeStyleAction(w,r,true)}
func(s *server) nativeStyleAction(w http.ResponseWriter,r *http.Request,write bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();subject:=r.PathValue("subject");if named:=r.URL.Query().Get("ownerId");named!=""&&named!=owner{return fail(403,"Account mismatch.")};if write&&owner!=subject{return fail(403,"Only the owner can edit this profile.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if write{if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}}
 if err=expressionAudience(ctx,tx,owner,subject);err!=nil{return err}
 var bio string;if err=tx.QueryRowContext(ctx,"SELECT about FROM accounts WHERE id=$1",subject).Scan(&bio);err!=nil{return err}
 e,err:=readExpression(ctx,tx,subject);if err!=nil{return err};m,err:=membershipAt(ctx,tx,subject);if err!=nil{return err}
 if !write&&owner!=subject&&e.Visibility!="connections"{return fail(404,"Profile expression unavailable.")}
 if write{
  var b nativeStyleData;if err=decode(w,r,&b);err!=nil{return err}
  if b.Revision!=e.Revision{return fail(409,"Profile changed. Refresh and retry.")}
  x,err:=readWorldExtras(ctx,tx,subject,e.Visibility);if err!=nil{return err}
  e=effectiveExpression(e,m);e.Mood=b.Mood;e.Aura=b.Aura;e.BioStyle=b.BioStyle;e.Visibility=b.Visibility;e.Revision++
  if !e.valid(){return fail(400,"Invalid profile style.")};if !e.allowed(m){return fail(403,"Membership required.")}
  if err=expressionWrite(ctx,tx,owner,e,x);err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,styleReceipt(owner,subject,bio,e,m));return nil
}
type nativeScene struct{Theme string `json:"theme"`;Visibility string `json:"visibility"`}
type nativeWorldInput struct{TreeOverride *string `json:"treeOverride"`;Music string `json:"music"`;MusicVisibility string `json:"musicVisibility"`;Revision int64 `json:"revision"`;Scene *nativeScene `json:"scene,omitempty"`}
func(s *server) nativeWorld(w http.ResponseWriter,r *http.Request)error{return s.nativeWorldAction(w,r,false)}
func(s *server) nativeSaveWorld(w http.ResponseWriter,r *http.Request)error{return s.nativeWorldAction(w,r,true)}
func(s *server) nativeWorldAction(w http.ResponseWriter,r *http.Request,write bool)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();subject:=r.PathValue("subject");if write&&owner!=subject{return fail(403,"Only the owner can edit this profile.")}
 var opts *sql.TxOptions
 if !write{opts=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}}
 tx,err:=s.db.BeginTx(ctx,opts);if err!=nil{return err};defer tx.Rollback()
 if write{if err=lockAccounts(ctx,tx,owner);err!=nil{return err}}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=expressionAudience(ctx,tx,owner,subject);err!=nil{return err}
 var signup string;if err=tx.QueryRowContext(ctx,"SELECT tree_style FROM accounts WHERE id=$1",subject).Scan(&signup);err!=nil{return err}
 e,err:=readExpression(ctx,tx,subject);if err!=nil{return err};x,err:=readWorldExtras(ctx,tx,subject,e.Visibility);if err!=nil{return err};m,err:=membershipAt(ctx,tx,subject);if err!=nil{return err}
 if write{
  var b nativeWorldInput;if err=decode(w,r,&b);err!=nil{return err}
  if b.Revision!=e.Revision{return fail(409,"Profile changed. Refresh and retry.")}
  if !oneOf(b.Music,"none","dawn","tide","starlight")||!oneOf(b.MusicVisibility,"private","connections")||b.TreeOverride!=nil&&!oneOf(*b.TreeOverride,"oak","willow","pine"){return fail(400,"Invalid profile world.")}
  if b.Scene!=nil&&(!oneOf(b.Scene.Theme,"classic","forest","ocean","city")||!oneOf(b.Scene.Visibility,"private","connections")){return fail(400,"Invalid scene.")}
  if !m.Premium&&(b.TreeOverride!=nil&&(x.TreeOverride==nil||*b.TreeOverride!=*x.TreeOverride)||b.Scene!=nil&&b.Scene.Theme!="classic"&&b.Scene.Theme!=e.Theme){return fail(403,"Custom tree and scenes require membership.")}
  x.TreeOverride=b.TreeOverride;x.MusicVisibility=b.MusicVisibility;e.Music=b.Music
  if b.Scene!=nil{e.Theme=b.Scene.Theme;x.SceneVisibility=b.Scene.Visibility};e.Revision++
  if err=expressionWrite(ctx,tx,owner,e,x);err!=nil{return err}
 }
 theme:=effectiveExpression(e,m).Theme;music:=e.Music;var settings any;var growth *nativeSharedGrowth
 if owner==subject{settings=map[string]any{"treeOverride":x.TreeOverride,"music":music,"musicVisibility":x.MusicVisibility,"revision":e.Revision,"canCustomizeTree":m.Premium,"signupTree":signup,"scene":nativeScene{e.Theme,x.SceneVisibility}}}else{
  if x.MusicVisibility!="connections"{music="none"}
  if x.SceneVisibility!="connections"{theme="classic"}else{
   growth,err=readSharedGrowth(ctx,tx,owner,subject,signup,x,m)
   if err!=nil{return err}
  }
  if music=="none"&&theme=="classic"&&growth==nil{return fail(404,"Profile world unavailable.")}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"viewerId":owner,"subjectId":subject,"music":music,"scene":theme,"settings":settings,"growth":growth});return nil
}

// Visitors receive visual parameters, never private chat activity or the
// subject's connection totals. One bird represents the authorized viewer link.
type nativeSharedGrowth struct{
 Style string `json:"treeStyle"`
 Stage int `json:"stage"`
 Blossoms int `json:"blossoms"`
 Birds int `json:"birds"`
 Foliage int `json:"foliage"`
}

func readSharedGrowth(ctx context.Context,tx *sql.Tx,viewer,subject,style string,x worldExtras,tier membershipView)(*nativeSharedGrowth,error){
 low,high,err:=pair(viewer,subject)
 if err!=nil{return nil,err}
 var stories,birds int
 var latest sql.NullTime
 var clock time.Time
 err=tx.QueryRowContext(ctx,`SELECT count(*),max(s.created_at),now(),
  (SELECT count(*) FROM connections c WHERE c.low_id=$3 AND c.high_id=$4 AND c.state='accepted')
  FROM stories s WHERE s.author_id=$2 AND `+storyAllowed, viewer,subject,low,high).Scan(&stories,&latest,&clock,&birds)
 if err!=nil{return nil,err}
 if tier.Premium&&x.TreeOverride!=nil{style=*x.TreeOverride}
 stage:=min(5,int(math.Log2(float64(1+min(10,stories)*3+min(1,birds)*2))))
 return &nativeSharedGrowth{Style:style,Stage:stage,Blossoms:min(8,stories),Birds:min(1,birds),Foliage:treeFoliage(clock,latest)},nil
}
