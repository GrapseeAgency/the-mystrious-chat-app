package main

import(
 "context"
 "database/sql"
 "encoding/json"
 "errors"
 "math"
 "net/http"
 "strconv"
 "time"
)
type worldExtras struct{TreeOverride *string;MusicVisibility,SceneVisibility,Atmosphere string}
func readWorldExtras(ctx context.Context,tx *sql.Tx,owner,visibility string)(worldExtras,error){
 var x worldExtras
 err:=tx.QueryRowContext(ctx,"SELECT (SELECT tree_override FROM profile_expression WHERE account_id=$1),coalesce((SELECT music_visibility FROM profile_expression WHERE account_id=$1),$2),coalesce((SELECT scene_visibility FROM profile_expression WHERE account_id=$1),$2),coalesce((SELECT to_jsonb(profile_expression)->>'scene_atmosphere' FROM profile_expression WHERE account_id=$1),'natural')",owner,visibility).Scan(&x.TreeOverride,&x.MusicVisibility,&x.SceneVisibility,&x.Atmosphere)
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
type nativeStyleData struct{Mood string `json:"mood"`;Aura string `json:"aura"`;BioStyle string `json:"bioStyle"`;Visibility string `json:"visibility"`;Revision int64 `json:"revision"`;Layout string `json:"layout,omitempty"`;NameMotion *bool `json:"nameMotion,omitempty"`;StatusMotion *string `json:"statusMotion,omitempty"`;AvatarExpression *bool `json:"avatarExpression,omitempty"`;AvatarMotion *bool `json:"avatarMotion,omitempty"`;BioFont *string `json:"bioFont,omitempty"`;BioGradient *bool `json:"bioGradient,omitempty"`;BioAnimated *bool `json:"bioAnimated,omitempty"`;Operation string `json:"operationId,omitempty"`}
func styleReceipt(owner,subject,bio string,e expression,m membershipView,motionReady,avatarReady,bioFontReady,bioTreatmentReady,statusReady bool)map[string]any{
 e=effectiveExpression(e,m)
 style:=nativeStyleData{Mood:e.Mood,Aura:e.Aura,BioStyle:e.BioStyle,Visibility:e.Visibility,Revision:e.Revision,Layout:e.Layout}
 if motionReady{style.NameMotion=&e.NameMotion}
 if statusReady{
  motion:="still"
  if oneOf(m.Tier,"elite","legacy")&&oneOf(e.StatusMotion,"glimmer","bloom"){motion=e.StatusMotion}
  style.StatusMotion=&motion
 }
 if bioFontReady{style.BioFont=&e.BioFont}
 if bioTreatmentReady{
  // Old rows keep their original appearance until the owner explicitly sets a treatment.
  gradient:=e.BioStyle=="gradient"
  animated:=gradient
  if e.BioGradient!=nil{gradient=*e.BioGradient}
  if e.BioAnimated!=nil{animated=*e.BioAnimated}
  animated=animated&&m.Premium
  style.BioGradient=&gradient;style.BioAnimated=&animated
 }
 if avatarReady{
  style.AvatarExpression=&e.AvatarExpression
  animated:=e.AvatarExpression&&e.Mood!="none"&&m.Premium
  style.AvatarMotion=&animated
 }
 receipt:=map[string]any{"viewerId":owner,"subjectId":subject,"style":style,"bio":bio}
 if owner==subject{
  aura:=[]string{"none","amber","jade","moon","rose"};bios:=[]string{"plain","serif","mono"};layouts:=[]string{"classic"}
  if m.Premium{aura=append(aura,"pulse");bios=append(bios,"gradient");layouts=append(layouts,"dynamic")}
  if oneOf(m.Tier,"elite","legacy"){aura=append(aura,"diamond");layouts=append(layouts,"immersive")}
  options:=map[string]any{"moods":[]string{"none","calm","joyful","reflective","focused","dreamy","vibrant","dark","dreamcore"},"auras":aura,"bios":bios,"layouts":layouts,"nameMotion":motionReady&&m.Premium,"avatarExpression":avatarReady}
  if statusReady&&oneOf(m.Tier,"elite","legacy"){options["statusMotions"]=[]string{"still","glimmer","bloom"}}
  if bioFontReady{options["bioFonts"]=[]string{"modern","minimal","pixel","calligraphy","legacy"}}
  if bioTreatmentReady{options["bioTreatment"]=true;options["bioAnimation"]=m.Premium}
  receipt["options"]=options
 }
 return receipt
}
func(s *server) nativeStyle(w http.ResponseWriter,r *http.Request)error{return s.nativeStyleAction(w,r,false)}
func(s *server) nativeSaveStyle(w http.ResponseWriter,r *http.Request)error{return s.nativeStyleAction(w,r,true)}
func(s *server) nativeStyleAction(w http.ResponseWriter,r *http.Request,write bool)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();subject:=r.PathValue("subject");if named:=r.URL.Query().Get("ownerId");named!=""&&named!=owner{return fail(403,"Account mismatch.")};if write&&owner!=subject{return fail(403,"Only the owner can edit this profile.")}
 var opts *sql.TxOptions
 if !write{opts=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}}
 tx,err:=s.db.BeginTx(ctx,opts);if err!=nil{return err};defer tx.Rollback()
 if write{if err=lockAccounts(ctx,tx,owner);err!=nil{return err}}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=expressionAudience(ctx,tx,owner,subject);err!=nil{return err}
 var bio string;if err=tx.QueryRowContext(ctx,"SELECT about FROM accounts WHERE id=$1",subject).Scan(&bio);err!=nil{return err}
 e,err:=readExpression(ctx,tx,subject);if err!=nil{return err};m,err:=membershipAt(ctx,tx,subject);if err!=nil{return err}
 if !write&&owner!=subject&&e.Visibility!="connections"{return fail(404,"Profile expression unavailable.")}
 var motionReady,avatarReady,bioFontReady,bioTreatmentReady,statusReady bool
 if err=tx.QueryRowContext(ctx,`SELECT count(*) FILTER(WHERE attname='name_motion')=1,
  count(*) FILTER(WHERE attname='avatar_expression')=1,
  count(*) FILTER(WHERE attname='bio_font')=1,
  count(*) FILTER(WHERE attname IN ('bio_gradient','bio_animated'))=2,
  count(*) FILTER(WHERE attname='status_motion')=1 FROM pg_attribute
  WHERE attrelid=to_regclass('profile_expression') AND NOT attisdropped
  AND attname IN ('name_motion','avatar_expression','bio_font','bio_gradient','bio_animated','status_motion')`).Scan(&motionReady,&avatarReady,&bioFontReady,&bioTreatmentReady,&statusReady);err!=nil{return err}
 operationReady,operation,err:=currentNativeProfileSave(ctx,tx,owner,subject,nativeStyleSaveKey,e.Revision)
 if err!=nil{return err}
 if write{
  var b nativeStyleData
  if err=decode(w,r,&b);err!=nil{return err}
  if b.Operation!=""{
   if !operationReady{return fail(503,"Profile expression save confirmation is unavailable.")}
   if !connectionOperationID.MatchString(b.Operation){return fail(400,"Invalid profile expression operation.")}
   if operation!=nil&&operation.Operation==b.Operation{return fail(409,"This profile expression operation already has a receipt.")}
  }
  if b.Revision!=e.Revision||e.Revision>=math.MaxInt64-1{return fail(409,"Profile changed. Refresh and retry.")}
  x,err:=readWorldExtras(ctx,tx,subject,e.Visibility);if err!=nil{return err}
  stored:=e
  active:=effectiveExpression(stored,m)
  e=active;e.Mood=b.Mood;e.Aura=b.Aura;e.BioStyle=b.BioStyle;e.Visibility=b.Visibility;e.Revision++
  if b.Layout!=""{e.Layout=b.Layout}
  if b.NameMotion!=nil{
   if !motionReady{return fail(409,"Username motion is unavailable.")}
   e.NameMotion=*b.NameMotion
  }
  if b.StatusMotion!=nil{
   if !statusReady{return fail(409,"Status motion is unavailable.")}
   if !oneOf(*b.StatusMotion,"still","glimmer","bloom"){return fail(400,"Invalid status motion.")}
   if !oneOf(m.Tier,"elite","legacy"){return fail(403,"Elite membership required.")}
   e.StatusMotion=*b.StatusMotion
  }
  if b.BioFont!=nil{
   if !bioFontReady{return fail(409,"Bio typefaces are unavailable.")}
   if !oneOf(*b.BioFont,"legacy","modern","minimal","pixel","calligraphy"){return fail(400,"Invalid bio typeface.")}
   e.BioFont=*b.BioFont
  }
  if b.BioGradient!=nil||b.BioAnimated!=nil{
   if !bioTreatmentReady{return fail(409,"Bio treatments are unavailable.")}
   if b.BioAnimated!=nil&&*b.BioAnimated&&!m.Premium{return fail(403,"Membership required.")}
   if b.BioGradient!=nil{e.BioGradient=b.BioGradient}
   if b.BioAnimated!=nil{e.BioAnimated=b.BioAnimated}
  }
  if b.AvatarMotion!=nil{return fail(400,"Avatar animation is managed by the server.")}
  if b.AvatarExpression!=nil{
   if !avatarReady{return fail(409,"Avatar expression is unavailable.")}
   e.AvatarExpression=*b.AvatarExpression
  }
  if !e.valid(){return fail(400,"Invalid profile style.")};if !e.allowed(m){return fail(403,"Membership required.")}
  // The native editor submits an effective projection. A change to mood
  // or visibility must not replace unrelated, dormant authored choices.
  e.Theme=stored.Theme // Scene theme belongs to the world editor.
  if e.Aura==active.Aura{e.Aura=stored.Aura}
  if e.BioStyle==active.BioStyle{e.BioStyle=stored.BioStyle}
  if e.Layout==active.Layout{e.Layout=stored.Layout}
  if e.NameMotion==active.NameMotion{e.NameMotion=stored.NameMotion}
  if err=expressionWrite(ctx,tx,owner,e,x);err!=nil{return err}
  if motionReady{
   if _,err=tx.ExecContext(ctx,`UPDATE profile_expression SET name_motion=$2 WHERE account_id=$1`,owner,e.NameMotion);err!=nil{return err}
  }
  if b.StatusMotion!=nil{
   if _,err=tx.ExecContext(ctx,`UPDATE profile_expression SET status_motion=$2 WHERE account_id=$1`,owner,e.StatusMotion);err!=nil{return err}
  }
  if b.BioGradient!=nil || b.BioAnimated!=nil{
   if _,err=tx.ExecContext(ctx,`UPDATE profile_expression
    SET bio_gradient=coalesce($2,bio_gradient),bio_animated=coalesce($3,bio_animated) WHERE account_id=$1`,owner,b.BioGradient,b.BioAnimated);err!=nil{return err}
  }
  if b.BioFont!=nil{
   if _,err=tx.ExecContext(ctx,`UPDATE profile_expression SET bio_font=$2 WHERE account_id=$1`,owner,e.BioFont);err!=nil{return err}
  }
  if avatarReady{
   if _,err=tx.ExecContext(ctx,`UPDATE profile_expression SET avatar_expression=$2 WHERE account_id=$1`,owner,e.AvatarExpression);err!=nil{return err}
  }
  operation=nil
  if b.Operation!=""{
   operation=&nativeProfileSaveOperation{Operation:b.Operation,ReviewedRevision:b.Revision,Revision:e.Revision}
   if err=writeNativeProfileSave(ctx,tx,owner,nativeStyleSaveKey,*operation);err!=nil{return err}
  }
 }
 if err=tx.Commit();err!=nil{return err}
 payload:=styleReceipt(owner,subject,bio,e,m,motionReady,avatarReady,bioFontReady,bioTreatmentReady,statusReady)
 addNativeProfileSave(payload,operationReady,operation)
 respond(w,200,payload);return nil
}
type nativeScene struct{Theme string `json:"theme"`;Visibility string `json:"visibility"`;Atmosphere *string `json:"atmosphere,omitempty"`}
type nativeWorldInput struct{TreeOverride *string `json:"treeOverride"`;Music string `json:"music"`;MusicVisibility string `json:"musicVisibility"`;Revision int64 `json:"revision"`;Scene *nativeScene `json:"scene,omitempty"`;AdaptiveMusic *bool `json:"adaptiveMusic,omitempty"`; Operation string `json:"operationId,omitempty"`}
type nativeProfileSaveOperation struct{
 Operation string `json:"operationId"`
 ReviewedRevision int64 `json:"reviewedRevision"`
 Revision int64 `json:"revision"`
}
const nativeWorldSaveKey="profile-world.v1:latest"
const nativeStyleSaveKey="profile-style.v1:latest"

func currentNativeProfileSave(ctx context.Context,tx *sql.Tx,owner,subject,key string,revision int64)(bool,*nativeProfileSaveOperation,error){
 if owner!=subject{return false,nil,nil}
 var available bool
 if err:=tx.QueryRowContext(ctx,"SELECT to_regclass('native_settings_operations') IS NOT NULL").Scan(&available);err!=nil{return false,nil,err}
 if !available{return false,nil,nil}
 op,err:=readNativeProfileSave(ctx,tx,owner,key,revision)
 return available,op,err
}

func addNativeProfileSave(payload map[string]any,available bool,operation *nativeProfileSaveOperation){
 if available{payload["saveOperationVersion"]=1}
 if operation!=nil{payload["saveOperation"]=operation}
}

func readNativeProfileSave(ctx context.Context,tx *sql.Tx,owner,key string,revision int64)(*nativeProfileSaveOperation,error){
 var raw []byte
 err:=tx.QueryRowContext(ctx,`SELECT receipt FROM native_settings_operations WHERE account_id=$1 AND client_id=$2`,owner,key).Scan(&raw)
 if errors.Is(err,sql.ErrNoRows){return nil,nil}
 if err!=nil{return nil,err}
 var op nativeProfileSaveOperation
 if err=json.Unmarshal(raw,&op);err!=nil{return nil,err}
 if !connectionOperationID.MatchString(op.Operation)||op.ReviewedRevision<0||op.Revision<=op.ReviewedRevision||op.Revision-op.ReviewedRevision!=1{
  return nil,errors.New("invalid profile save receipt")
 }
 if op.Revision!=revision{return nil,nil}
 return &op,nil
}
func writeNativeProfileSave(ctx context.Context,tx *sql.Tx,owner,key string,op nativeProfileSaveOperation)error{
 raw,err:=json.Marshal(op)
 if err!=nil{return err}
 _,err=tx.ExecContext(ctx,`INSERT INTO native_settings_operations(account_id,client_id,digest,receipt) VALUES($1,$2,$3,$4::jsonb)
 ON CONFLICT(account_id,client_id) DO UPDATE SET digest=excluded.digest,receipt=excluded.receipt`,owner,key,op.Operation,string(raw))
 return err
}

func(s *server) nativeWorld(w http.ResponseWriter,r *http.Request)error{return s.nativeWorldAction(w,r,false)}
func(s *server) nativeSaveWorld(w http.ResponseWriter,r *http.Request)error{return s.nativeWorldAction(w,r,true)}
func(s *server) ambientMusicReview(r *http.Request,viewer,subject,music,audience,atmosphere string,adaptive bool,revision int64)string{
 return s.digest("native-ambient-music-v1",viewer,hashToken(bearer(r)),subject,music,audience,atmosphere,
   strconv.FormatBool(adaptive),strconv.FormatInt(revision,10))
}
func(s *server) nativeWorldAction(w http.ResponseWriter,r *http.Request,write bool)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context();subject:=r.PathValue("subject");if write&&owner!=subject{return fail(403,"Only the owner can edit this profile.")}
 var opts *sql.TxOptions
 if !write{opts=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}}
 tx,err:=s.db.BeginTx(ctx,opts);if err!=nil{return err};defer tx.Rollback()
 if write{if err=lockAccounts(ctx,tx,owner);err!=nil{return err}}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=expressionAudience(ctx,tx,owner,subject);err!=nil{return err}
 e,err:=readExpression(ctx,tx,subject);if err!=nil{return err};x,err:=readWorldExtras(ctx,tx,subject,e.Visibility);if err!=nil{return err};m,err:=membershipAt(ctx,tx,subject);if err!=nil{return err}
 var atmosphereReady bool
 if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('profile_expression')
  AND attname='scene_atmosphere' AND NOT attisdropped)`).Scan(&atmosphereReady);err!=nil{return err}
 mayArrangeAtmosphere:=atmosphereReady&&m.Premium&&oneOf(m.Tier,"elite","legacy")
 var adaptiveReady,adaptiveMusic bool
 if err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM pg_attribute WHERE
  attrelid=to_regclass('profile_expression') AND attname='adaptive_music' AND NOT attisdropped)`).Scan(&adaptiveReady);err!=nil{return err}
 canAdaptMusic:=adaptiveReady&&m.Premium&&oneOf(m.Tier,"elite","legacy")
 if canAdaptMusic{
  if err=tx.QueryRowContext(ctx,`SELECT coalesce((SELECT adaptive_music FROM profile_expression WHERE account_id=$1),false)`,subject).Scan(&adaptiveMusic);err!=nil{return err}
 }
 if !write&&r.URL.Query().Get("musicAccess")=="1"{
  if !oneOf(e.Music,"dawn","tide","starlight")||(owner!=subject&&x.MusicVisibility!="connections"){return fail(404,"Profile music unavailable.")}
  atmosphere:="natural"
  if mayArrangeAtmosphere&&(owner==subject||x.SceneVisibility=="connections"){atmosphere=x.Atmosphere}
  var deadline time.Time
  if adaptiveMusic||atmosphere!="natural"{
   deadline,err=nativeProfileAudioDeadline(ctx,tx,owner,hashToken(bearer(r)),subject,true)
  }else{
   deadline,err=nativeAudioSessionDeadline(ctx,tx,owner,hashToken(bearer(r)))
  }
  if err!=nil{return err}
  if err=tx.Commit();err!=nil{return err}
  remaining:=min(int64(6000),time.Until(deadline).Milliseconds())
  if remaining<=0{return fail(404,"Profile music unavailable.")}
  respond(w,200,map[string]any{"viewerId":owner,"subjectId":subject,"music":e.Music,"adaptiveMusic":adaptiveMusic,
   "sceneAtmosphere":atmosphere,"validForMs":remaining,
   "musicReview":s.ambientMusicReview(r,owner,subject,e.Music,x.MusicVisibility,atmosphere,adaptiveMusic,e.Revision)})
  return nil
 }
 var signup string;if err=tx.QueryRowContext(ctx,"SELECT tree_style FROM accounts WHERE id=$1",subject).Scan(&signup);err!=nil{return err}
 operationReady,operation,err:=currentNativeProfileSave(ctx,tx,owner,subject,nativeWorldSaveKey,e.Revision)
 if err!=nil{return err}
 if write{
  var b nativeWorldInput;if err=decode(w,r,&b);err!=nil{return err}
  if b.Operation!=""{
   if !operationReady{return fail(503,"Profile world save confirmation is unavailable.")}
   if !connectionOperationID.MatchString(b.Operation){return fail(400,"Invalid profile world operation.")}
   if operation!=nil&&operation.Operation==b.Operation{return fail(409,"This profile world operation already has a receipt.")}
  }
  if b.Revision!=e.Revision||e.Revision>=math.MaxInt64-1{return fail(409,"Profile changed. Refresh and retry.")}
  if b.AdaptiveMusic!=nil&&!canAdaptMusic{return fail(403,"Adaptive profile music is unavailable.")}
  if !oneOf(b.Music,"none","dawn","tide","starlight")||!oneOf(b.MusicVisibility,"private","connections")||b.TreeOverride!=nil&&!oneOf(*b.TreeOverride,"oak","willow","pine"){return fail(400,"Invalid profile world.")}
  if b.Scene!=nil&&(!oneOf(b.Scene.Theme,"classic","forest","ocean","city")||!oneOf(b.Scene.Visibility,"private","connections")){return fail(400,"Invalid scene.")}
  if !m.Premium{
   // Reject an old paid editor's changes rather than clear choices on downgrade.
   if (b.TreeOverride==nil)!=(x.TreeOverride==nil)||
      b.TreeOverride!=nil&&x.TreeOverride!=nil&&*b.TreeOverride!=*x.TreeOverride||
      b.Scene!=nil&&b.Scene.Theme!=e.Theme{return fail(403,"Custom tree and scenes require membership.")}
  }else{x.TreeOverride=b.TreeOverride}
  x.MusicVisibility=b.MusicVisibility;e.Music=b.Music
  var chosen *string
  if b.Scene!=nil{
   e.Theme=b.Scene.Theme;x.SceneVisibility=b.Scene.Visibility;chosen=b.Scene.Atmosphere
   if chosen!=nil{
    if !mayArrangeAtmosphere{return fail(403,"Custom atmosphere is unavailable for this profile.")}
    if !oneOf(*chosen,"natural","mist","honey","moonlit"){return fail(400,"Choose a supported atmosphere.")}
    x.Atmosphere=*chosen
   }
  };e.Revision++
  if err=expressionWrite(ctx,tx,owner,e,x);err!=nil{return err}
  if b.AdaptiveMusic!=nil{
   adaptiveMusic=*b.AdaptiveMusic
   if _,err=tx.ExecContext(ctx,`UPDATE profile_expression SET adaptive_music=$2 WHERE account_id=$1`,owner,adaptiveMusic);err!=nil{return err}
  }
  if chosen!=nil{
   if _,err=tx.ExecContext(ctx,`UPDATE profile_expression SET scene_atmosphere=$2 WHERE account_id=$1`,owner,x.Atmosphere);err!=nil{return err}
  }
  operation=nil
  if b.Operation!=""{
   operation=&nativeProfileSaveOperation{Operation:b.Operation,ReviewedRevision:b.Revision,Revision:e.Revision}
   if err=writeNativeProfileSave(ctx,tx,owner,nativeWorldSaveKey,*operation);err!=nil{return err}
  }
 }
 theme:=effectiveExpression(e,m).Theme;music:=e.Music;var settings any;var growth *nativeSharedGrowth
 var projectedAtmosphere *string
 if mayArrangeAtmosphere&&(owner==subject||x.SceneVisibility=="connections"){projectedAtmosphere=&x.Atmosphere}
 if owner==subject{
  options:=map[string]any{"treeOverride":x.TreeOverride,"music":music,"musicVisibility":x.MusicVisibility,"revision":e.Revision,"canCustomizeTree":m.Premium,"signupTree":signup,"hasInactiveAtmosphere":atmosphereReady&&!mayArrangeAtmosphere&&x.Atmosphere!="natural","scene":nativeScene{Theme:e.Theme,Visibility:x.SceneVisibility,Atmosphere:projectedAtmosphere}}
  if canAdaptMusic{options["adaptiveMusic"]=adaptiveMusic}
  settings=options
 }else{
  if x.MusicVisibility!="connections"{music="none"}
  if x.SceneVisibility!="connections"{theme="classic"}else{
   growth,err=readSharedGrowth(ctx,tx,owner,subject,signup,x,m)
   if err!=nil{return err}
  }
  if music=="none"&&theme=="classic"&&growth==nil{return fail(404,"Profile world unavailable.")}
 }
 if err=tx.Commit();err!=nil{return err}
 payload:=map[string]any{"viewerId":owner,"subjectId":subject,"music":music,"scene":theme,"sceneAtmosphere":projectedAtmosphere,"settings":settings,"growth":growth,"adaptiveMusic":adaptiveMusic&&music!="none"}
 if oneOf(music,"dawn","tide","starlight"){
  atmosphere:="natural"
  if projectedAtmosphere!=nil{atmosphere=*projectedAtmosphere}
  payload["musicReview"]=s.ambientMusicReview(r,owner,subject,music,x.MusicVisibility,atmosphere,adaptiveMusic,e.Revision)
 }
 addNativeProfileSave(payload,operationReady,operation)
 respond(w,200,payload);return nil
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
