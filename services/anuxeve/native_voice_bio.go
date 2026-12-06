package main

import(
 "bytes"
 "strings"
 "context"
 "crypto/hmac"
 "database/sql"
 "encoding/binary"
 "encoding/json"
 "errors"
 "net/http"
 "time"
)

// Both native recorders use mono 16-bit PCM. Bound the duration using sample
// count, not a client timestamp, and strip every non-audio RIFF chunk.
const voiceBioRate = 16000
const voiceBioMinBytes = voiceBioRate
const voiceBioMaxBytes = 15*voiceBioRate*2

func normalizeVoiceBio(src []byte)([]byte,int,error){
 invalid:=fail(400,"Record between half a second and 15 seconds of audio.")
 if len(src)<44||len(src)>voiceBioMaxBytes+8192||string(src[:4])!="RIFF"||string(src[8:12])!="WAVE"||
  int(binary.LittleEndian.Uint32(src[4:8]))+8!=len(src){return nil,0,invalid}
 var payload []byte
 format:=false
 for at:=12;at<len(src);{
  if len(src)-at<8{return nil,0,invalid}
  kind:=string(src[at:at+4])
  n:=int(binary.LittleEndian.Uint32(src[at+4:at+8]))
  at+=8
  if n<0||n>len(src)-at||n%2>len(src)-at-n{return nil,0,invalid}
  field:=src[at:at+n]
  switch kind{
  case "fmt ":
   if format||n<16{return nil,0,invalid}
   encoding:=binary.LittleEndian.Uint16(field[:2])
   if encoding==0xfffe{
    pcm:=[]byte{1,0,0,0,0,0,16,0,128,0,0,170,0,56,155,113}
    if n<40||binary.LittleEndian.Uint16(field[16:18])<22||
     binary.LittleEndian.Uint16(field[18:20])!=16||!bytes.Equal(field[24:40],pcm){return nil,0,invalid}
   }else if encoding!=1{return nil,0,invalid}
   if binary.LittleEndian.Uint16(field[2:4])!=1||binary.LittleEndian.Uint32(field[4:8])!=voiceBioRate||
    binary.LittleEndian.Uint32(field[8:12])!=2*voiceBioRate||binary.LittleEndian.Uint16(field[12:14])!=2||
    binary.LittleEndian.Uint16(field[14:16])!=16{return nil,0,invalid}
   format=true
  case "data":
   if payload!=nil||n%2!=0||n<voiceBioMinBytes||n>voiceBioMaxBytes{return nil,0,invalid}
   payload=field
  }
  at+=n+n%2
 }
 if !format||payload==nil{return nil,0,invalid}
 clean:=make([]byte,44+len(payload))
 copy(clean[:4],"RIFF")
 binary.LittleEndian.PutUint32(clean[4:8],uint32(len(clean)-8))
 copy(clean[8:16],"WAVEfmt ")
 binary.LittleEndian.PutUint32(clean[16:20],16)
 binary.LittleEndian.PutUint16(clean[20:22],1)
 binary.LittleEndian.PutUint16(clean[22:24],1)
 binary.LittleEndian.PutUint32(clean[24:28],voiceBioRate)
 binary.LittleEndian.PutUint32(clean[28:32],2*voiceBioRate)
 binary.LittleEndian.PutUint16(clean[32:34],2)
 binary.LittleEndian.PutUint16(clean[34:36],16)
 copy(clean[36:40],"data")
 binary.LittleEndian.PutUint32(clean[40:44],uint32(len(payload)))
 copy(clean[44:],payload)
 return clean,len(payload)*1000/(voiceBioRate*2),nil
}

type nativeVoiceBioState struct{
 ID *string
 DurationMS *int
 Visibility string
 Revision int64
}

func readNativeVoiceBioState(ctx context.Context,tx *sql.Tx,subject string)(nativeVoiceBioState,error){
 state:=nativeVoiceBioState{Visibility:"private"}
 err:=tx.QueryRowContext(ctx,"SELECT asset_id,duration_ms,visibility,revision FROM native_voice_bios WHERE account_id=$1",subject).
 Scan(&state.ID,&state.DurationMS,&state.Visibility,&state.Revision)
 if errors.Is(err,sql.ErrNoRows){err=nil}
 return state,err
}

func(s *server) nativeVoiceBio(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r)
 if err!=nil{return err}
 subject,ctx:=r.PathValue("subject"),r.Context()
 if !nativeCursorID.MatchString(subject){return fail(404,"Voice bio unavailable.")}
 write:=r.Method==http.MethodPatch
 if write&&owner!=subject{return fail(403,"Only the owner can change this voice bio.")}
 var opts *sql.TxOptions
 if !write{opts=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}}
 tx,err:=s.db.BeginTx(ctx,opts)
 if err!=nil{return err}
 defer tx.Rollback()
 if write{if err=lockAccounts(ctx,tx,owner);err!=nil{return err}}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=expressionAudience(ctx,tx,owner,subject);err!=nil{return err}
 tier,err:=membershipAt(ctx,tx,subject)
 if err!=nil{return err}
 eligible:=oneOf(tier.Tier,"elite","legacy")
 state,err:=readNativeVoiceBioState(ctx,tx,subject)
 if err!=nil{return err}
 var shareOp *profileAudioShareOperation
 if owner==subject{
  shareOp,err=readProfileAudioShareOperation(ctx,tx,owner,"voice-bio",state.ID,state.Revision,state.Visibility)
  if err!=nil{return err}
 }
 if write{
  var b struct{
   Owner string `json:"userId"`
   File json.RawMessage `json:"filePath"`
   Visibility string `json:"visibility"`
   Expected *int64 `json:"expectedRevision"`
   Keep bool `json:"keepCurrent,omitempty"`
   Operation string `json:"operationId,omitempty"`
   Asset string `json:"expectedAssetId,omitempty"`
  }
  if err=decode(w,r,&b);err!=nil{return err}
  if b.Owner!=owner{return fail(403,"Account mismatch.")}
  if b.Expected==nil||*b.Expected<0||!oneOf(b.Visibility,"private","connections")||len(b.File)==0{
   return fail(400,"A file or null and the current revision are required.")
  }
  var file *string
  if json.Unmarshal(b.File,&file)!=nil{return fail(400,"Choose a staged recording or null.")}
  modern:=b.Operation!=""||b.Asset!=""
  if modern&&(!b.Keep||!connectionOperationID.MatchString(b.Operation)||!profileAudioStageAsset.MatchString(b.Asset)){
   return fail(400,"Review the exact voice bio before changing its audience.")
  }
  replay:=modern&&shareOp!=nil&&shareOp.Operation==b.Operation
  if replay&&(shareOp.Reviewed!=*b.Expected||shareOp.Asset!=b.Asset||shareOp.Visibility!=b.Visibility){return fail(409,"This sharing operation changed.")}
  if modern&&!replay&&(state.ID==nil||*state.ID!=b.Asset||state.Revision!=*b.Expected){
   return fail(409,"The voice bio changed. Review the current recording.")
  }
  var id *string
  if b.Keep{
   if file!=nil||state.ID==nil{return fail(400,"There is no current recording to keep.")}
   if !replay&&!eligible&&b.Visibility=="connections"{return fail(403,"Voice bio sharing requires Elite or Legacy membership.")}
   id=state.ID
  }else if file!=nil{
   if !eligible{return fail(403,"Voice bios require Elite or Legacy membership.")}
   raw:=strings.TrimPrefix(*file,"/api/uploads/")
   if !nativeMediaRE.MatchString(raw)||!strings.HasSuffix(raw,".wav"){return fail(400,"Choose an owned voice recording.")}
   asset:=strings.TrimSuffix(raw,".wav")
   id=&asset
  }
  same:=state.Visibility==b.Visibility&&(state.ID==nil&&id==nil||state.ID!=nil&&id!=nil&&*state.ID==*id)
  if !replay&&!same{
   shareOp=nil
   if *b.Expected!=state.Revision{return fail(409,"The voice bio changed. Refresh and retry.")}
   if b.Keep{
    // A visibility change never needs the recording itself.
    updated,updateErr:=tx.ExecContext(ctx,`UPDATE native_voice_bios SET visibility=$4,revision=revision+1
     WHERE account_id=$1 AND asset_id=$2 AND revision=$3`,owner,*id,state.Revision,b.Visibility)
    if updateErr!=nil{return updateErr}
    n,updateErr:=updated.RowsAffected();if updateErr!=nil{return updateErr}
    if n!=1{return fail(409,"The voice bio changed. Refresh and retry.")}
    state.Visibility=b.Visibility
    state.Revision++
   }else{
    var data []byte
    var duration *int
    if id!=nil{
     err=tx.QueryRowContext(ctx,`SELECT payload FROM native_story_uploads WHERE id=$1 AND owner_id=$2
      AND story_id IS NULL AND message_id IS NULL AND media_type='audio/wav' AND payload IS NOT NULL AND expires_at>now() FOR UPDATE`,*id,owner).Scan(&data)
     if errors.Is(err,sql.ErrNoRows){
      if expiry:=profileAudioExpiry(ctx,tx,owner,*id);expiry!=nil{return expiry}
      return fail(404,"Staged recording unavailable.")
     }
     if err!=nil{return err}
     clean,ms,err:=normalizeVoiceBio(data)
     if err!=nil{return err}
     data,duration=clean,&ms
     if _,err=tx.ExecContext(ctx,"UPDATE native_story_uploads SET payload=NULL WHERE id=$1 AND owner_id=$2",*id,owner);err!=nil{return err}
    }
    if _,err=tx.ExecContext(ctx,`INSERT INTO native_voice_bios(account_id,asset_id,payload,duration_ms,visibility,revision)
     VALUES($1,$2,$3,$4,$5,$6) ON CONFLICT(account_id) DO UPDATE SET asset_id=excluded.asset_id,payload=excluded.payload,
     duration_ms=excluded.duration_ms,visibility=excluded.visibility,revision=excluded.revision`,owner,id,data,duration,b.Visibility,state.Revision+1);err!=nil{return err}
    state=nativeVoiceBioState{ID:id,DurationMS:duration,Visibility:b.Visibility,Revision:state.Revision+1}
   }
   if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) VALUES($1)",owner);err!=nil{return err}
  }
  if modern&&!replay{
   shareOp=&profileAudioShareOperation{Operation:b.Operation,Asset:b.Asset,Reviewed:*b.Expected,Revision:state.Revision,Visibility:state.Visibility}
   if err=writeProfileAudioShareOperation(ctx,tx,owner,"voice-bio",*shareOp);err!=nil{return err}
  }
 }
 own:=owner==subject
 if !own&&(!eligible||state.ID==nil||state.Visibility!="connections"){return fail(404,"Voice bio unavailable.")}
 var clip any
 if eligible&&state.ID!=nil&&state.DurationMS!=nil{
  entry:=map[string]any{"path":"/api/uploads/voice-bio/"+subject+"/"+*state.ID,"durationMs":*state.DurationMS}
  if !own{entry["visibilityReceipt"]=s.profileAudioVisibilityReceipt(r,owner,subject,"voice-bio",*state.ID,state.Visibility,state.Revision)}
  clip=entry
 }
 result:=map[string]any{"voiceBioVersion":1,"viewerId":owner,"subjectId":subject,"clip":clip}
 if own{
  result["settings"]=map[string]any{"revision":state.Revision,"visibility":state.Visibility,"canRecord":eligible,"hasRecording":state.ID!=nil}
  profileAudioSharePayload(result,state.ID,shareOp)
 }
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Set("Vary","Authorization")
 respond(w,200,result)
 return nil
}

func(s *server) nativeVoiceBioRead(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r)
 if err!=nil{return err}
 subject,asset,ctx:=r.PathValue("subject"),r.PathValue("asset"),r.Context()
 if !nativeCursorID.MatchString(subject)||!nativeCursorID.MatchString(asset){return fail(404,"Voice bio unavailable.")}
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err}
 defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=expressionAudience(ctx,tx,owner,subject);err!=nil{return err}
 tier,err:=membershipAt(ctx,tx,subject)
 if err!=nil{return err}
 if !oneOf(tier.Tier,"elite","legacy"){return fail(404,"Voice bio unavailable.")}
 var visibility string
 var revision int64
 err=tx.QueryRowContext(ctx,"SELECT visibility,revision FROM native_voice_bios WHERE account_id=$1 AND asset_id=$2 AND ($3=$1 OR visibility='connections')",subject,asset,owner).Scan(&visibility,&revision)
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Voice bio unavailable.")}
 if err!=nil{return err}
 tag:=s.profileAudioVisibilityReceipt(r,owner,subject,"voice-bio",asset,visibility,revision)
 requested:=r.Header.Values("X-Anuxeve-Audio-Review")
 if len(requested)>1||(len(requested)==1&&(tag==""||!hmac.Equal([]byte(requested[0]),[]byte(tag)))){
  return fail(404,"Voice bio unavailable.")
 }
 deadline,err:=nativeProfileAudioDeadline(ctx,tx,owner,hashToken(bearer(r)),subject,true)
 if err!=nil{return err}
 if !deadline.After(time.Now()){return fail(404,"Voice bio unavailable.")}
 var payload []byte
 if err=tx.QueryRowContext(ctx,"SELECT payload FROM native_voice_bios WHERE account_id=$1 AND asset_id=$2",subject,asset).Scan(&payload);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 remaining:=min(int64(6000),time.Until(deadline).Milliseconds())
 if remaining<=0{return fail(404,"Voice bio unavailable.")}
 respondProfileAudioLease(w,r,owner,subject,asset,"voice-bio",payload,remaining,tag)
 return nil
}
