package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveCircles
import app.pulse.protocol.AnuxeveCirclePeer
import kotlinx.coroutines.*

@Composable
internal fun AnuxeveCirclesPanel(repository:PulseRepository,owner:String,modifier:Modifier=Modifier){
 val epoch=repository.attachmentSessionKey()
 val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
 fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
 var expanded by remember(bound,epoch){mutableStateOf(false)}
 var data by remember(bound,epoch){mutableStateOf<AnuxeveCircles?>(null)}
 var mode by remember(bound,epoch){mutableStateOf("peers")}
 var selected by remember(bound,epoch){mutableStateOf<List<AnuxeveCirclePeer>>(emptyList())}
 var search by remember(bound,epoch){mutableStateOf("")}
 var after by remember(bound,epoch){mutableStateOf("")}
 var request by remember(bound,epoch){mutableStateOf(0)}
 var busy by remember(bound,epoch){mutableStateOf(false)}
 var error by remember(bound,epoch){mutableStateOf<String?>(null)}
 val scope=rememberCoroutineScope()
 LaunchedEffect(bound,epoch,expanded,request){
  if(!expanded||!current())return@LaunchedEffect
  val result=bound.anuxeveCircles(search,after)
  currentCoroutineContext().ensureActive();if(!current())return@LaunchedEffect
  result.fold(onSuccess={r->
   if(r==null)error="Story circles unavailable."
   else if(data!=null&&data?.revision!=r.revision)error="Settings changed elsewhere. Reload saved settings."
   else{if(data==null){mode=r.mode;selected=r.selected};data=r;error=null}
  },onFailure={error=it.message?:"Could not load circles."})
 }
 Column(modifier.fillMaxWidth().padding(vertical=8.dp).profileSeasonalPanel().padding(12.dp)){
  TextButton(onClick={expanded=!expanded}){Text("Story audience & close friends", color = BotanicalChrome.accent)}
  if(expanded){
   val r=data
   if(r==null&&error==null)CircularProgressIndicator(color=BotanicalChrome.accent)
   if(r!=null){
    Text("The default applies to new stories. Changes to your close friends list also affect active close-friends stories.",color=MirrorArt.TextSoft)
    listOf("peers" to "Connections","close" to "Close friends","private" to "Only me").forEach{(key,label)->
     Row{RadioButton(selected=mode==key,onClick={mode=key},enabled=!busy,colors=RadioButtonDefaults.colors(selectedColor=BotanicalChrome.accent,unselectedColor=BotanicalChrome.muted));Text(label,modifier=Modifier.padding(top=14.dp),color=MirrorArt.Text)}
    }
    Text("Close friends · ${selected.size}/100",color=MirrorArt.Text)
    selected.forEach{p->Row{Text(p.name,modifier=Modifier.weight(1f).padding(top=12.dp),color=MirrorArt.Text);TextButton(onClick={selected=selected.filterNot{it.id==p.id}},enabled=!busy){Text("Remove")}}}
    OutlinedTextField(value=search,onValueChange={search=it.take(64)},singleLine=true,label={Text("Search accepted connections")},modifier=Modifier.fillMaxWidth(),enabled=!busy)
    TextButton(onClick={after="";request++},enabled=!busy){Text("Search")}
    r.candidates.filter{p->selected.none{it.id==p.id}}.forEach{p->
     Row{Text(p.name,modifier=Modifier.weight(1f).padding(top=12.dp),color=MirrorArt.Text);TextButton(onClick={if(selected.size<100)selected=selected+p},enabled=!busy&&selected.size<100){Text("Add")}}
    }
    r.nextCursor?.let{cursor->TextButton(onClick={after=cursor;request++},enabled=!busy){Text("More connections")}}
    Button(onClick={
     if(!current()||busy)return@Button
     busy=true;error=null
     val requestedMode=mode;val ids=selected.map{it.id}
     scope.launch{try{
      val result=bound.anuxeveCirclesSave(requestedMode,r.revision,ids)
      currentCoroutineContext().ensureActive();if(!current())return@launch
      result.fold(onSuccess={data=it;mode=it.mode;selected=it.selected;after="";search=""},onFailure={error=it.message?:"Save not confirmed."})
     }finally{busy=false}}
    },enabled=!busy&&error==null){Text(if(busy)"Saving…" else "Save audience")}
   }
   error?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   TextButton(onClick={data=null;after="";error=null;request++},enabled=!busy){Text("Reload saved settings")}
  }
 }
}
