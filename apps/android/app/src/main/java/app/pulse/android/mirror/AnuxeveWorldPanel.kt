package app.pulse.android.mirror

import android.content.Context
import android.media.AudioManager
import android.media.AudioTrack
import android.media.AudioFormat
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
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.LifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveWorldReceipt
import app.pulse.protocol.AnuxeveWorldSettings
import kotlinx.coroutines.*
import kotlin.math.*

private val trackNames=mapOf("none" to "No music","dawn" to "Dawn","tide" to "Tide","starlight" to "Starlight")
private fun ambientSamples(track:String):ShortArray{
 val notes=when(track){"dawn"->doubleArrayOf(130.8128,164.8138,195.9977,261.6256);"tide"->doubleArrayOf(110.0,146.8324,164.8138,220.0);else->doubleArrayOf(146.8324,185.0,220.0,293.6648)}
 val rate=24000
 return ShortArray(rate*15){i->
  val t=i.toDouble()/rate
  val envelope=min(1.0,t/1.2)*min(1.0,(15-t)/1.8)
  var sum=0.0
  notes.forEachIndexed{n,f->sum+=sin(2*PI*f*t+0.16*sin(2*PI*(.12+n*.04)*t))*(.65+.35*sin(2*PI*(.10+n*.035)*t+n))}
  val signal=sum/notes.size
  (signal*envelope*32767*.22).roundToInt().coerceIn(-32767,32767).toShort()
 }
}

@Composable
internal fun AnuxeveWorldPanel(repository:PulseRepository,viewer:String,subject:String,modifier:Modifier=Modifier,onScene:((String)->Unit)?=null){
 val epoch=repository.attachmentSessionKey()
 val bound=remember(repository,viewer,epoch){repository.boundToCurrentAccount()}
 val context=LocalContext.current
 var receipt by remember(bound,subject,epoch){mutableStateOf<AnuxeveWorldReceipt?>(null)}
 var draft by remember(bound,subject,epoch){mutableStateOf<AnuxeveWorldSettings?>(null)}
 var error by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
 var busy by remember(bound,subject,epoch){mutableStateOf(false)}
 var retry by remember(bound,subject,epoch){mutableStateOf(0)}
 var playing by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
 val scope=rememberCoroutineScope()
 val own=viewer==subject
 fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==viewer
 DisposableEffect(context){
  val lifecycle=(context as? LifecycleOwner)?.lifecycle
  val observer=LifecycleEventObserver{_,event->if(event==Lifecycle.Event.ON_STOP)playing=null}
  lifecycle?.addObserver(observer)
  onDispose{lifecycle?.removeObserver(observer)}
 }
 LaunchedEffect(bound,subject,epoch,retry,busy){
  if(busy)return@LaunchedEffect
  while(current()){
   val response=bound.anuxeveWorld(subject)
   currentCoroutineContext().ensureActive();if(!current())return@LaunchedEffect
   receipt=response.getOrNull()
   if(receipt?.music!=playing)playing=null
   if(response.isFailure)error=response.exceptionOrNull()?.message
   delay(15000)
  }
 }
 LaunchedEffect(playing,bound,epoch){
  val selected=playing?:return@LaunchedEffect
  if(!current()||receipt?.music!=selected)return@LaunchedEffect
  val manager=context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
  val listener=AudioManager.OnAudioFocusChangeListener{change->if(change<0)scope.launch{playing=null}}
  @Suppress("DEPRECATION")
  val focus=manager.requestAudioFocus(listener,AudioManager.STREAM_MUSIC,AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
  if(focus!=AudioManager.AUDIOFOCUS_REQUEST_GRANTED){playing=null;error="Audio is not available.";return@LaunchedEffect}
  var audio:AudioTrack?=null
  try{
   val samples=withContext(Dispatchers.Default){ambientSamples(selected)}
   currentCoroutineContext().ensureActive();if(!current()||receipt?.music!=selected)return@LaunchedEffect
   @Suppress("DEPRECATION")
   val player=AudioTrack(AudioManager.STREAM_MUSIC,24000,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT,samples.size*2,AudioTrack.MODE_STATIC)
   audio=player
   check(player.state==AudioTrack.STATE_INITIALIZED&&player.write(samples,0,samples.size)==samples.size)
   player.play()
   delay(15000)
   playing=null
  }catch(cancelled:CancellationException){throw cancelled}
  catch(failure:Exception){playing=null;error="Could not play the preview."}
  finally{audio?.let{runCatching{it.stop()};it.release()};@Suppress("DEPRECATION") manager.abandonAudioFocus(listener)}
 }
 LaunchedEffect(receipt?.scene,bound,epoch){if(current())onScene?.invoke(receipt?.scene?:"classic")}
 if(!current())return
 val loaded=receipt
 if(loaded==null){if(own&&error!=null)TextButton(onClick={retry++}){Text("Profile world unavailable · Retry",color=BotanicalChrome.accent)};return}
 if (!own && loaded.scene == "classic" && loaded.growth == null && loaded.music == "none") return
 val shape = RoundedCornerShape(16.dp)
 Column(
  modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape).padding(12.dp),
  verticalArrangement=Arrangement.spacedBy(8.dp),
 ){
  if(loaded.scene!="classic")Box(Modifier.fillMaxWidth().height(116.dp).clip(RoundedCornerShape(12.dp))){AnuxeveProfileScene(loaded.scene)}
  loaded.growth?.let { growth ->
   Text("Living tree",style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
   AnuxeveTreeDrawing(growth.treeStyle,growth.stage,growth.blossoms,growth.birds,growth.foliage)
   Text("The tree reflects stories shared with you.",color=BotanicalChrome.muted)
  }
  if(own||loaded.music!="none")Text("Profile music",style=MaterialTheme.typography.titleMedium,color=BotanicalChrome.text)
  if(loaded.music!="none"){
   Row(verticalAlignment=androidx.compose.ui.Alignment.CenterVertically){
    Text(trackNames[loaded.music].orEmpty()+" · 15 sec",modifier=Modifier.weight(1f),color=BotanicalChrome.text)
    OutlinedButton(onClick={playing=if(playing==loaded.music)null else loaded.music}){Text(if(playing==loaded.music)"Stop" else "Play")}
   }
   if(playing!=null)LinearProgressIndicator(Modifier.fillMaxWidth(),color=BotanicalChrome.accent,trackColor=BotanicalChrome.field)
  }else if(own) Text("No music selected.",color=BotanicalChrome.muted)
  val settings=loaded.settings
  if(own&&settings!=null){
   TextButton(onClick={draft=if(draft==null)settings else null;error=null},enabled=!busy){Text(if(draft==null)"Customize music and tree" else "Cancel")}
   val d=draft
   if(d!=null){
    Text("Original ambient tracks",color=BotanicalChrome.muted)
    WorldChoices(trackNames.keys.toList(),d.music,!busy,{trackNames[it].orEmpty()}){draft=d.copy(music=it)}
    Text("Music visibility",color=BotanicalChrome.muted)
    WorldChoices(listOf("private","connections"),d.musicVisibility,!busy,{it.replaceFirstChar{c->c.uppercase()}}){draft=d.copy(musicVisibility=it)}
    d.scene?.let{scene->
     Text("Time-based scene",color=BotanicalChrome.muted)
     val options=if(settings.canCustomizeTree)listOf("classic","forest","ocean","city") else listOf("classic",scene.theme).distinct()
     WorldChoices(options,scene.theme,!busy,{it.replaceFirstChar{c->c.uppercase()}}){draft=d.copy(scene=scene.copy(theme=it))}
     Text("Scene and tree visibility",color=BotanicalChrome.muted)
     WorldChoices(listOf("private","connections"),scene.visibility,!busy,{it.replaceFirstChar{c->c.uppercase()}}){draft=d.copy(scene=scene.copy(visibility=it))}
    }
    Text("Living tree",color=BotanicalChrome.muted)
    if(settings.canCustomizeTree)WorldChoices(listOf("signup","oak","willow","pine"),d.treeOverride?:"signup",!busy,{it.replaceFirstChar{c->c.uppercase()}}){draft=d.copy(treeOverride=it.takeUnless{x->x=="signup"})}
    else Text("Signup tree: "+settings.signupTree+". Changing it requires Pro, Elite or Legacy.",color=BotanicalChrome.muted)
    Button(onClick={
     if(!current()||busy)return@Button
     busy=true;error=null;playing=null
     scope.launch{
      try{
       val result=bound.anuxeveWorldSave(d)
       currentCoroutineContext().ensureActive();if(!current())return@launch
       result.fold(onSuccess={receipt=it;draft=null},onFailure={error=it.message?:"Settings not confirmed."})
      }finally{busy=false}
     }
    },enabled=!busy,modifier=Modifier.fillMaxWidth()){Text(if(busy)"Saving…" else "Save profile world")}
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
