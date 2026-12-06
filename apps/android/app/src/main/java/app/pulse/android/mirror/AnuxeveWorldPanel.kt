package app.pulse.android.mirror

import android.content.Context
import android.media.AudioManager
import android.media.AudioTrack
import android.media.AudioFormat
import android.os.SystemClock
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveWorldReceipt
import app.pulse.protocol.AnuxeveWorldSettings
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.takeWhile
import kotlin.coroutines.CoroutineContext
import kotlin.math.*

private const val manualAmbientRepeats = 7
private val trackNames=mapOf("none" to "No music","dawn" to "Dawn","tide" to "Tide","starlight" to "Starlight")
private fun localProfileTrack(selected:String,adaptive:Boolean):String {
 if(!adaptive)return selected
 return when(java.util.Calendar.getInstance().get(java.util.Calendar.HOUR_OF_DAY)){
  in 5..9->"dawn"
  in 10..16->"tide"
  in 17..20->selected
  else->"starlight"
 }
}
private fun ambientSamples(track:String,atmosphere:String,work:CoroutineContext):ShortArray{
 // Only the already-authorized, explicitly authored scene can tint the built-in preview.
 // No personal time, activity or outside media is consulted.
 val (pace,overtones,depth)=when(atmosphere){
  "mist"->Triple(.72,.02,.11)
  "honey"->Triple(1.12,.17,.19)
  "moonlit"->Triple(.82,.07,.12)
  else->Triple(1.0,0.0,.16)
 }
 val notes=when(track){"dawn"->doubleArrayOf(130.8128,164.8138,195.9977,261.6256);"tide"->doubleArrayOf(110.0,146.8324,164.8138,220.0);else->doubleArrayOf(146.8324,185.0,220.0,293.6648)}
 val rate=24000
 return ShortArray(rate*15){i->
  if(i%2_048==0)work.ensureActive()
  val t=i.toDouble()/rate
  val envelope=min(1.0,t/1.2)*min(1.0,(15-t)/1.8)
  var sum=0.0
  notes.forEachIndexed{n,f->
   val phase=2*PI*f*t+depth*sin(2*PI*(.12+n*.04)*t*pace)
   val voice=(sin(phase)+overtones*sin(2*phase))/(1+overtones)
   sum+=voice*(.65+.35*sin(2*PI*(.10+n*.035)*t*pace+n))
  }
  val signal=sum/notes.size
  (signal*envelope*32767*.22).roundToInt().coerceIn(-32767,32767).toShort()
 }
}

@Composable
internal fun AnuxeveWorldPanel(repository:PulseRepository,viewer:String,subject:String,modifier:Modifier=Modifier,onScene:((String)->Unit)?=null,
 onAtmosphere:((String)->Unit)?=null,headerAudio:ProfileHeaderAudio?=null){
 val epoch=repository.attachmentSessionKey()
 val bound=remember(repository,viewer,subject,epoch){repository.boundProfileWorld()} ?: return
 val context=LocalContext.current
 var receipt by remember(bound,subject,epoch){mutableStateOf<AnuxeveWorldReceipt?>(null)}
 var draft by remember(bound,subject,epoch){mutableStateOf<AnuxeveWorldSettings?>(null)}
 var audition by remember(bound,subject,epoch){mutableStateOf<AnuxeveWorldSettings?>(null)}
 var error by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
 var playbackError by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
 var busy by remember(bound,subject,epoch){mutableStateOf(false)}
 var retry by remember(bound,subject,epoch){mutableStateOf(0)}
 var readFence by remember(bound,subject,epoch){mutableStateOf(0L)}
 var visitorReview by remember(bound,subject,epoch){mutableStateOf(0L)}
 var playbackRequest by remember(bound,subject,epoch){mutableStateOf(0L)}
 var playing by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
 var playbackProgress by remember(bound,subject,epoch){mutableStateOf<Float?>(null)}
 var audibleTrack by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
 var activeOutput by remember(bound,subject,epoch){mutableStateOf<ProfileAudioOutput?>(null)}
 var autoStarted by remember(bound,subject,epoch){mutableStateOf(false)}
 var softPlayback by remember(bound,subject,epoch){mutableStateOf(false)}
 var loopSelected by remember(bound,subject,epoch){mutableStateOf(false)}
 val audioPrefs=remember(context){context.getSharedPreferences("anuxeve-profile-audio", Context.MODE_PRIVATE)}
 val autoplayOrigin=repository.pushRegistrationScope()?.takeIf{it.owner==viewer&&it.epoch==epoch}?.gateway
 val autoplayKey=remember(viewer,autoplayOrigin){
  autoplayOrigin?.let{origin->
   val scope="${viewer.length}:$viewer$origin"
   val digest=java.security.MessageDigest.getInstance("SHA-256").digest(scope.encodeToByteArray())
       .joinToString(""){"%02x".format(it.toInt() and 0xff)}
   "autoplay.v2:$digest"
  }
 }
 var autoplay by remember(autoplayKey){mutableStateOf(autoplayKey?.let{audioPrefs.getBoolean(it,false)}?:false)}
 fun ownsAutoplay()=autoplayKey!=null&&repository.pushRegistrationScope()?.let{
  it.owner==viewer&&it.epoch==epoch&&it.gateway==autoplayOrigin
 }==true
 val scope=rememberCoroutineScope()
 val own=viewer==subject
 fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.attachmentSessionKey()==epoch&&bound.viewerId==viewer
 val latestScene by rememberUpdatedState(onScene)
 val latestAtmosphere by rememberUpdatedState(onAtmosphere)
 fun stopPlayback(){
  val output=activeOutput
  activeOutput=null
  playing=null;audition=null;playbackProgress=null;audibleTrack=null
  if(output!=null){headerAudio?.clear(output);output.interrupt()}
 }
 fun adopt(fresh:AnuxeveWorldReceipt?){
  receipt=fresh
  latestScene?.invoke(fresh?.scene?:"classic")
  latestAtmosphere?.invoke(fresh?.sceneAtmosphere?:"natural")
 }
 val lifecycle=LocalLifecycleOwner.current.lifecycle
 DisposableEffect(lifecycle,bound,subject,epoch){
  val observer=LifecycleEventObserver{_,event->
   if(event==Lifecycle.Event.ON_PAUSE){
    readFence++
    playbackRequest++
    stopPlayback();draft=null;playbackError=null;loopSelected=false
    adopt(null)
   }
  }
  lifecycle.addObserver(observer)
  onDispose{
   lifecycle.removeObserver(observer)
   stopPlayback()
   latestScene?.invoke("classic");latestAtmosphere?.invoke("natural")
  }
 }
 LaunchedEffect(bound,subject,epoch,retry,busy,lifecycle){
  if(busy)return@LaunchedEffect
  lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
   bound.connectionRefreshes().takeWhile{current()}.collect{
    val fence=readFence
    val response=bound.anuxeveWorld(subject)
    currentCoroutineContext().ensureActive()
    if(!current()||readFence!=fence||busy||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@collect
    val fresh=response.getOrNull()
    val local=audition
    if(local!=null){
     if(draft!=local||fresh?.settings?.let{local.forSaveAgainst(it)}!=local)stopPlayback()
    }else if(fresh?.music!=playing||fresh?.adaptiveMusic!=receipt?.adaptiveMusic||
       fresh?.musicReview!=receipt?.musicReview ||
       (fresh?.sceneAtmosphere?:"natural")!=(receipt?.sceneAtmosphere?:"natural"))stopPlayback()
    adopt(fresh)
    if (!own && fresh != null) visitorReview++
    error = response.exceptionOrNull()?.message
    delay(1500)
   }
  }
 }
 LaunchedEffect(visitorReview,bound,subject,epoch) {
  if (own || receipt == null) return@LaunchedEffect
  val reviewed=visitorReview
  delay(25_000)
  if (current() && visitorReview==reviewed) {
   stopPlayback()
   adopt(null)
  }
 }
 LaunchedEffect(receipt?.music,autoplay,bound,subject,epoch,lifecycle){
  if(own||!autoplay||!ownsAutoplay()||autoStarted||!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@LaunchedEffect
  lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
   val track=receipt?.music?.takeIf{it!="none"}?:return@repeatOnLifecycle
   if(autoStarted||playing!=null||!current()||!ownsAutoplay())return@repeatOnLifecycle
   val audio=context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
   if(audio.isMusicActive||audio.mode!=AudioManager.MODE_NORMAL)return@repeatOnLifecycle
   autoStarted=true;softPlayback=true;playbackRequest++;playing=track
   awaitCancellation()
  }
 }
 LaunchedEffect(draft,audition){
  if(audition!=null&&draft!=audition)stopPlayback()
 }
 LaunchedEffect(playing,audition,playbackRequest,bound,epoch,lifecycle){
  val request=playbackRequest
  playbackProgress=null;audibleTrack=null
  val selected=playing?:return@LaunchedEffect
  val preview=audition
  fun ownsDraft()=preview!=null&&own&&draft==preview&&audition==preview&&
      receipt?.settings?.let{preview.forSaveAgainst(it)}==preview&&preview.music==selected&&!busy
  if(!current()||(if(preview==null)receipt?.music!=selected else !ownsDraft())||
     !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@LaunchedEffect
  val manager=context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager
  if(manager==null){playing=null;audition=null;if(!softPlayback)playbackError="Audio is not available.";return@LaunchedEffect}
  val soft=softPlayback
  val repeats=if(preview==null&&!soft&&loopSelected)manualAmbientRepeats else 0
  if(soft&&(manager.isMusicActive||manager.mode!=AudioManager.MODE_NORMAL)){playing=null;return@LaunchedEffect}
  val lease=try{ProfileAudioOutput.open(context,checkNotNull(currentCoroutineContext()[Job]))}
  catch(cancelled:CancellationException){if(playbackRequest==request&&playing==selected&&audition==preview){playing=null;audition=null};throw cancelled}
  catch(failure:Exception){playing=null;audition=null;if(!soft)playbackError="Audio is in use.";return@LaunchedEffect}
  activeOutput=lease
  val listener=AudioManager.OnAudioFocusChangeListener{change->if(change<0)lease.interrupt()}
  var audio:AudioTrack?=null
  var focusGranted=false
  var renewal:Job?=null
  try{
   val atmosphere=if(preview!=null)preview.scene?.atmosphere?:"natural" else receipt?.sceneAtmosphere?:"natural"
   val adaptive=if(preview!=null)preview.adaptiveMusic==true else receipt?.adaptiveMusic==true
   val musicReview=receipt?.musicReview
   val track=localProfileTrack(selected,adaptive)
   val samples=withContext(Dispatchers.Default){ambientSamples(track,atmosphere,currentCoroutineContext())}
   currentCoroutineContext().ensureActive()
   fun reviewed()=current()&&playbackRequest==request&&playing==selected&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)&&
     (if(preview!=null)ownsDraft() else audition==null&&receipt?.music==selected&&
       receipt?.musicReview==musicReview&&receipt?.adaptiveMusic==adaptive&&(receipt?.sceneAtmosphere?:"natural")==atmosphere&&
       softPlayback==soft&&(!soft||(autoplay&&ownsAutoplay())))
   if(!reviewed())return@LaunchedEffect
   suspend fun proof()=bound.renewAmbientProfileMusic(subject,selected,adaptive,atmosphere,musicReview).getOrNull()
   var grant=if(preview==null)proof() else null
   currentCoroutineContext().ensureActive()
   if(!reviewed())return@LaunchedEffect
   if(preview==null&&(grant==null||grant<=SystemClock.elapsedRealtime())){
    if(!soft)playbackError="Couldn’t confirm access to profile music."
    playing=null;return@LaunchedEffect
   }
   if(soft&&(manager.isMusicActive||manager.mode!=AudioManager.MODE_NORMAL)){playing=null;return@LaunchedEffect}
   @Suppress("DEPRECATION")
   val focus=manager.requestAudioFocus(listener,AudioManager.STREAM_MUSIC,AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
   focusGranted=focus==AudioManager.AUDIOFOCUS_REQUEST_GRANTED
   if(!focusGranted){playing=null;if(!soft)playbackError="Audio is not available.";return@LaunchedEffect}
   @Suppress("DEPRECATION")
   val player=AudioTrack(AudioManager.STREAM_MUSIC,24000,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT,samples.size*2,AudioTrack.MODE_STATIC)
   audio=player
   check(player.state==AudioTrack.STATE_INITIALIZED&&player.write(samples,0,samples.size)==samples.size)
   if(repeats>0)check(player.setLoopPoints(0,samples.size,repeats)==AudioTrack.SUCCESS)
   if(soft||preview!=null)player.setVolume(.27f)
   fun authorized()=reviewed()&&(preview!=null||(grant?:0L)>SystemClock.elapsedRealtime())
   if(!authorized())return@LaunchedEffect
   lease.start(player,epoch.takeIf{preview==null})
   if(preview==null)renewal=launch {
    while(authorized()&&lease.playing){
     val prior=grant?:return@launch
     delay((prior-SystemClock.elapsedRealtime()-3_000).coerceAtLeast(0))
     if(!authorized()||!lease.playing)return@launch
     val fresh=proof()
     currentCoroutineContext().ensureActive()
     if(!authorized()||!lease.playing)return@launch
     if(fresh==null||fresh<=SystemClock.elapsedRealtime()){
      grant=null
      return@launch
     }
     grant=fresh
    }
   }
   val title=trackNames.getValue(track)+(if(repeats>0)" · Loop" else "")
   playbackProgress=0f
   if(preview==null){audibleTrack=track;headerAudio?.publish(lease,title,0f,::authorized)}
   val limit=samples.size*(repeats+1)
   val deadline=SystemClock.elapsedRealtime()+15_000L*(repeats+1)+1_000
   while(authorized()&&lease.playing&&SystemClock.elapsedRealtime()<deadline){
    val frames=player.playbackHeadPosition
    if(frames<0||frames>=limit)break
    val fraction=(frames%samples.size).toFloat()/samples.size
    playbackProgress=fraction
    if(preview==null)headerAudio?.publish(lease,title,fraction,::authorized)
    delay(120)
   }
   if(playbackRequest==request&&playing==selected){
    if(preview==null&&!soft&&reviewed()&&(grant?:0L)<=SystemClock.elapsedRealtime())playbackError="Profile music stopped because access couldn’t be confirmed."
    playing=null
   }
  }catch(cancelled:CancellationException){throw cancelled}
  catch(failure:Exception){if(playbackRequest==request){playing=null;if(!soft)playbackError=if(repeats>0)"Couldn’t start the loop. Try Play once." else "Could not play the preview."}}
  finally{
   renewal?.cancel()
   if(playbackRequest==request){
    playbackProgress=null;audibleTrack=null
    if(playing==selected&&audition==preview)playing=null
    if(preview!=null&&audition==preview)audition=null
   }
   if(activeOutput===lease)activeOutput=null
   headerAudio?.clear(lease)
   lease.close()
   audio?.let{runCatching{it.stop()};runCatching{it.release()}}
   if(focusGranted) {
    @Suppress("DEPRECATION")
    runCatching { manager.abandonAudioFocus(listener) }
   }
  }
 }
 if(!current())return
 val loaded=receipt
 if(loaded==null){if(own&&error!=null)TextButton(onClick={retry++}){Text("Profile world unavailable · Retry",color=BotanicalChrome.accent)};return}
 if (!own && loaded.scene == "classic" && loaded.growth == null && loaded.music == "none") return
 val shape = RoundedCornerShape(16.dp)
 Column(
  modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape).padding(12.dp),
  verticalArrangement=Arrangement.spacedBy(8.dp),
 ){
  if(loaded.scene!="classic" || (!own && loaded.growth != null)){
   Box(Modifier.fillMaxWidth().height(116.dp).clip(RoundedCornerShape(12.dp))){
    AnuxeveProfileScene(loaded.scene, allowsMotion = onScene == null, atmosphere = loaded.sceneAtmosphere ?: "natural")
   }
  }
  loaded.growth?.let { growth ->
   Text("Living tree",style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
   AnuxeveTreeDrawing(growth.treeStyle,growth.stage,growth.blossoms,growth.birds,growth.foliage)
   Text("The tree reflects stories shared with you.",color=BotanicalChrome.muted)
  }
  if(own||loaded.music!="none")Text("Profile music",style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
  if(loaded.music!="none"){
   val preparing=audition==null&&playing==loaded.music&&audibleTrack==null
   val buttonTitle=if(preparing)"Cancel" else if(audition==null&&playing==loaded.music)"Stop" else "Play"
   Row(verticalAlignment=androidx.compose.ui.Alignment.CenterVertically){
    Text(trackNames[loaded.music].orEmpty()+" · 15 sec",modifier=Modifier.weight(1f),color=BotanicalChrome.text)
    OutlinedButton(enabled=audition==null,onClick={
     if(!current()||receipt!=loaded||busy||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@OutlinedButton
     autoStarted=true;softPlayback=false;playbackError=null
     if(playing==loaded.music)stopPlayback() else {playbackRequest++;playing=loaded.music}
    },modifier=Modifier.semantics{
     contentDescription=when(buttonTitle){
      "Cancel"->"Cancel preparing profile music"
      "Stop"->"Stop profile music"
      else->"Play profile music"
     }
    }){Text(buttonTitle)}
   }
   Row(verticalAlignment=androidx.compose.ui.Alignment.CenterVertically){
    Text(if(loopSelected)"Loop · up to 2 minutes" else "Play once · 15 seconds",
     modifier=Modifier.weight(1f),color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    Switch(checked=loopSelected,enabled=playing==null&&!busy,
     modifier=Modifier.semantics{contentDescription="Loop profile music when I press Play"},
     onCheckedChange={enabled->
      if(current()&&playing==null&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)){
       loopSelected=enabled;autoStarted=true
      }
     })
   }
   if(preparing&&!softPlayback)Text("Preparing profile music…",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
   if(loaded.adaptiveMusic)Text("Track changes with the time on this device.",color=BotanicalChrome.muted,
    style=MaterialTheme.typography.bodySmall)
   loaded.sceneAtmosphere?.takeIf{it!="natural"}?.let{atmosphere->
    Text("Sound shaped by "+atmosphere.replaceFirstChar{it.uppercase()}+" atmosphere.",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
   }
   playbackProgress?.takeIf{headerAudio==null&&audition==null}?.let{fraction->
    Text("Now playing · "+audibleTrack?.let(trackNames::get).orEmpty(),color=BotanicalChrome.muted)
    LinearProgressIndicator(progress={fraction},modifier=Modifier.fillMaxWidth(),color=BotanicalChrome.accent,trackColor=BotanicalChrome.field)
   }
   playbackError?.let{Text(it,color=MaterialTheme.colorScheme.error,style=MaterialTheme.typography.bodySmall)}
   if(!own) Row(verticalAlignment=androidx.compose.ui.Alignment.CenterVertically){
    Text("Start profile music automatically on this server",modifier=Modifier.weight(1f),color=BotanicalChrome.muted)
    Switch(checked=autoplay&&ownsAutoplay(),enabled=ownsAutoplay(),
        modifier=Modifier.semantics{contentDescription="Start profile music automatically on this server"},onCheckedChange={enabled->
      val key=autoplayKey
      if(key!=null&&current()&&ownsAutoplay()){
       autoplay=enabled
       audioPrefs.edit().putBoolean(key,enabled).apply()
       if(!enabled&&softPlayback)stopPlayback()
      }
    })
   }
  }else if(own) Text("No music selected.",color=BotanicalChrome.muted)
  val settings=loaded.settings
  if(own&&settings!=null){
   TextButton(onClick={draft=if(draft==null)settings else null;error=null},enabled=!busy){Text(if(draft==null)"Customize music and tree" else "Cancel")}
   val d=draft
   if(d!=null){
    Text("Original ambient tracks",color=BotanicalChrome.muted)
    WorldChoices(trackNames.keys.toList(),d.music,!busy,{trackNames[it].orEmpty()}){draft=d.copy(music=it)}
    if(d.music!="none"){
     TextButton(enabled=!busy&&(audition!=null||(playing==null&&d.forSaveAgainst(settings)==d)),onClick={
      if(!current()||draft!=d||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@TextButton
      if(audition!=null){stopPlayback();return@TextButton}
      playbackError=null;softPlayback=false;playbackRequest++;audition=d;playing=d.music
     }){Text(if(audition==null)"Hear draft · 15 seconds" else "Stop draft preview")}
     Text("Only you can hear this. Nothing changes until you save.",
      color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
     if(audition!=null){
      val fraction=playbackProgress
      if(fraction==null)Text("Preparing draft…",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
      else LinearProgressIndicator(progress={fraction},modifier=Modifier.fillMaxWidth(),color=BotanicalChrome.accent,trackColor=BotanicalChrome.field)
     }
     if(audition==null&&loaded.music=="none")playbackError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
    }
    if(settings.adaptiveMusic!=null){
     Row(verticalAlignment=androidx.compose.ui.Alignment.CenterVertically){
      Text("Adapt music to local time",modifier=Modifier.weight(1f),color=BotanicalChrome.text)
      Switch(checked=d.adaptiveMusic==true,enabled=!busy&&d.music!="none",
       onCheckedChange={draft=d.copy(adaptiveMusic=it)})
     }
     Text("Each listener’s device chooses the track. Their time is not shared.",
      color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
    }
    Text("Music visibility",color=BotanicalChrome.muted)
    WorldChoices(listOf("private","connections"),d.musicVisibility,!busy,{it.replaceFirstChar{c->c.uppercase()}}){draft=d.copy(musicVisibility=it)}
    d.scene?.let{scene->
     Text("Time-based scene",color=BotanicalChrome.muted)
     if(settings.canCustomizeTree){
      WorldChoices(listOf("classic","forest","ocean","city"),scene.theme,!busy,{it.replaceFirstChar{c->c.uppercase()}}){
       draft=d.copy(scene=scene.copy(theme=it))
      }
     }else{
      Text(if(settings.scene?.theme?.let{it!="classic"}==true)
       "Classic is active. Your custom scene is saved but inactive." else "Classic is active. Custom scenes require Pro, Elite or Legacy.",
       color=BotanicalChrome.muted)
     }
     settings.scene?.atmosphere?.let { saved ->
      val selected=scene.atmosphere?:saved
      Text("Scene atmosphere",color=BotanicalChrome.muted)
      WorldChoices(listOf("natural","mist","honey","moonlit"),selected,!busy,{it.replaceFirstChar{c->c.uppercase()}}){
       draft=d.copy(scene=scene.copy(atmosphere=it))
      }
      Text("This is the atmosphere you choose, never an inferred mood.",color=BotanicalChrome.muted)
     }
     if(settings.hasInactiveAtmosphere)Text("Your custom atmosphere is saved but inactive.",color=BotanicalChrome.muted)
     Text("Scene and tree visibility",color=BotanicalChrome.muted)
     WorldChoices(listOf("private","connections"),scene.visibility,!busy,{it.replaceFirstChar{c->c.uppercase()}}){draft=d.copy(scene=scene.copy(visibility=it))}
    }
    Text("Living tree",color=BotanicalChrome.muted)
    if(settings.canCustomizeTree)WorldChoices(listOf("signup","oak","willow","pine"),d.treeOverride?:"signup",!busy,{it.replaceFirstChar{c->c.uppercase()}}){draft=d.copy(treeOverride=it.takeUnless{x->x=="signup"})}
    else Text("Signup tree: "+settings.signupTree+". "+(if(settings.treeOverride!=null)
     "Your custom tree is saved but inactive." else "Changing it requires Pro, Elite or Legacy."),color=BotanicalChrome.muted)
    val save=d.forSaveAgainst(settings)
    if(save==null)Text("Settings changed elsewhere. Close and reopen this editor before saving.",color=BotanicalChrome.muted)
    else if((d.canCustomizeTree&&!settings.canCustomizeTree)||(d.scene?.atmosphere!=null&&settings.scene?.atmosphere==null)){
     Text("Access changed. Saving applies only the options still available.",color=BotanicalChrome.muted)
    }
    Button(onClick={
     if(!current()||busy||save==null||receipt?.settings?.revision!=save.revision||
        !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@Button
     readFence++;val fence=readFence
     busy=true;error=null;stopPlayback()
     scope.launch{
      try{
       if(!current()||fence!=readFence||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)||
          receipt?.settings?.revision!=save.revision)return@launch
       val result=bound.anuxeveWorldSave(save,loaded.saveOperationVersion==1){
        current()&&fence==readFence&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
       }
       currentCoroutineContext().ensureActive();if(!current()||fence!=readFence)return@launch
       result.fold(onSuccess={
        draft=null
        if(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))adopt(it)
       },onFailure={
        if(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)){
         adopt(null);retry++;error="Save not confirmed. Review the latest settings before saving again."
        }
       })
      }finally{busy=false}
     }
    },enabled=!busy&&save!=null,modifier=Modifier.fillMaxWidth()){Text(if(busy)"Saving…" else "Save profile world")}
   }
  }
  if(own)error?.let{Text(it,color=MaterialTheme.colorScheme.error)}
 }
}
@Composable private fun WorldChoices(options:List<String>,selected:String,enabled:Boolean,label:(String)->String,onSelect:(String)->Unit){
 Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)){
  options.forEach{FilterChip(selected=selected==it,onClick={onSelect(it)},enabled=enabled,label={Text(label(it))},colors=profileBotanicalChipColors())}
 }
}


@Composable
internal fun profileBotanicalChipColors() = FilterChipDefaults.filterChipColors(
    containerColor = BotanicalChrome.field,
    labelColor = BotanicalChrome.muted,
    selectedContainerColor = BotanicalChrome.selectionLow,
    selectedLabelColor = BotanicalChrome.text,
)
