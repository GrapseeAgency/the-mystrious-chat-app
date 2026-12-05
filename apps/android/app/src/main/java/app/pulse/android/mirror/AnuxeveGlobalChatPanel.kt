package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.*
import kotlinx.coroutines.*
import java.util.UUID

@Composable
internal fun AnuxeveGlobalChatPanel(repository:PulseRepository,owner:String){
 val boundary=repository.globalChatScope()?.takeIf{it.owner==owner} ?: return
 val bound=remember(repository,boundary){repository.boundToCurrentAccount()}
 var open by remember(bound,boundary){mutableStateOf(false)}
 var page by remember(bound,boundary){mutableStateOf<AnuxeveGlobalPage?>(null)}
 var before by remember(bound,boundary){mutableStateOf("")}
 var newerCursors by remember(bound,boundary){mutableStateOf(emptyList<String>())}
 var pageError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var actionError by remember(bound,boundary){mutableStateOf<String?>(null)}
 var busy by remember(bound,boundary){mutableStateOf(false)}
 var draft by remember(bound,boundary){mutableStateOf("")}
 var sendKey by remember(bound,boundary){mutableStateOf<String?>(null)}
 var report by remember(bound,boundary){mutableStateOf<String?>(null)}
 var remove by remember(bound,boundary){mutableStateOf<String?>(null)}
 var revision by remember(bound,boundary){mutableStateOf(0)}
 var notice by remember(bound,boundary){mutableStateOf<String?>(null)}
 val scope=rememberCoroutineScope()
 val lifecycle by androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsState()
 fun current()=repository.globalChatScope()==boundary&&bound.globalChatScope()==boundary
 fun foreground()=lifecycle==androidx.lifecycle.Lifecycle.State.RESUMED
 LaunchedEffect(bound,boundary,open,before,revision,busy,lifecycle){
  if(!open||busy||lifecycle!=androidx.lifecycle.Lifecycle.State.RESUMED)return@LaunchedEffect
  val cursor=before
  while(current()){
   val r=bound.anuxeveGlobalPage(boundary,cursor)
   currentCoroutineContext().ensureActive()
   if(!current()||busy||before!=cursor)return@LaunchedEffect
   page=r.getOrNull()
   pageError=r.exceptionOrNull()?.message
   if(page==null&&pageError==null)pageError="Global Chat is not available."
   if(page?.joined!=true||page?.suspended==true){report=null;remove=null}
   delay(5000)
  }
 }
 fun navigate(cursor:String){before=cursor;page=null;pageError=null;report=null;remove=null}
 fun latest(){newerCursors=emptyList();navigate("")}
 fun older(cursor:String){
  if(cursor==before)return
  newerCursors=(newerCursors+before).takeLast(100)
  navigate(cursor)
 }
 fun newer(){
  val previous=newerCursors.lastOrNull()?:return latest()
  newerCursors=newerCursors.dropLast(1)
  navigate(previous)
 }
 fun act(action:AnuxeveGlobalAction){
  if(busy||!open||!foreground()||!current())return
  busy=true;notice=null;actionError=null
  scope.launch{
   try{
    if(!open||!foreground()||!current())return@launch
    val r=bound.anuxeveGlobalAction(boundary,action)
    currentCoroutineContext().ensureActive()
    if(!current()||!foreground())return@launch
    r.fold(onSuccess={
     when(action.action){
      "send"->{draft="";sendKey=null;latest();notice="Message sent."}
      "leave"->{draft="";sendKey=null;latest()}
      "join"->{latest()}
      "report"->{notice="Report received.";report=null}
      "remove"->{
       val id=action.messageId
       page=page?.let{it.copy(messages=it.messages.filterNot{message->message.id==id})}
       remove=null
       notice="Message removed from Global Chat."
      }
     }
     revision++
    },onFailure={actionError=it.message?:"Action not confirmed."})
   }finally{busy=false}
  }
 }
 Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
  OutlinedButton(onClick={open=!open;if(!open){latest();actionError=null;notice=null}},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text(if(open)"Close Global Chat" else "Global Chat")}
  if(open){
   pageError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   notice?.let{Text(it)}
   if(before.isNotEmpty())Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
    TextButton(onClick={latest()},enabled=!busy){Text("Latest")}
    if(newerCursors.isNotEmpty())TextButton(onClick={newer()},enabled=!busy){Text("Newer messages")}
   }
   val p=page
   if(p==null){if(pageError==null)CircularProgressIndicator() else TextButton(onClick={revision++}){Text("Retry feed")}}
   else if(!p.joined){
    Text("Global Chat",style=MaterialTheme.typography.titleLarge)
    Text("Your display name, username and messages are visible to joined members. Do not share private information, harass others or post spam. Leaving does not erase published messages.")
    Button(onClick={act(AnuxeveGlobalAction("join",rulesVersion=p.rulesVersion))},enabled=!busy&&!p.suspended){Text("Accept rules and join")}
    if(p.suspended)Text("Your access is suspended.")
   }else{
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){Text("Global Chat",modifier=Modifier.weight(1f));TextButton(onClick={act(AnuxeveGlobalAction("leave"))},enabled=!busy){Text("Leave")}}
    Column(Modifier.fillMaxWidth().heightIn(max=360.dp).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
     if(p.messages.isEmpty())Text("No visible messages yet.")
     p.messages.reversed().forEach{m->
      Column(Modifier.fillMaxWidth().padding(vertical=4.dp)){
       Text(m.name+(m.username?.let{" · @"+it}?:""),style=MaterialTheme.typography.labelMedium)
       Text(m.content,style=MaterialTheme.typography.bodyMedium)
       if(m.authorId!=owner)TextButton(onClick={report=m.id},enabled=!busy){Text("Report")}
       else if(p.canRemoveOwnMessages)TextButton(onClick={remove=m.id;actionError=null},enabled=!busy){Text("Remove") }
       HorizontalDivider()
      }
     }
    }
    p.nextCursor?.let{cursor->TextButton(onClick={older(cursor)},enabled=!busy){Text("Older messages")}}
    if(p.suspended)Text("Sending is suspended.")
    else{
     val content=AnuxeveGlobalText.trimmed(draft)
     OutlinedTextField(value=draft,onValueChange={
      val clipped=AnuxeveGlobalText.clip(it)
      if(AnuxeveGlobalText.trimmed(clipped)!=content){sendKey=null;actionError=null}
      draft=clipped
     },enabled=!busy,label={Text("Public message")},modifier=Modifier.fillMaxWidth(),
       supportingText={Text("${AnuxeveGlobalText.count(draft)} / ${AnuxeveGlobalText.MAX_LENGTH}")})
     Button(onClick={val key=sendKey?:UUID.randomUUID().toString().also{sendKey=it};act(AnuxeveGlobalAction("send",content=content,clientId=key))},enabled=!busy&&content.isNotEmpty(),modifier=Modifier.fillMaxWidth()){Text(if(busy)"Confirming…" else "Send")}
    }
   }
  }
 }
 remove?.let{id->
  AlertDialog(onDismissRequest={if(!busy)remove=null},title={Text("Remove your public message?")},
   text={Column{Text("It will no longer be visible in Global Chat. Existing reports are retained.")
    actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   }},
   confirmButton={TextButton(onClick={act(AnuxeveGlobalAction("remove",messageId=id))},enabled=!busy){Text("Remove")}},
   dismissButton={TextButton(onClick={remove=null},enabled=!busy){Text("Cancel")}})
 }
 report?.let{id->
  AlertDialog(onDismissRequest={if(!busy)report=null},title={Text("Report public message")},text={
   Column{actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)};listOf("spam","harassment","unsafe","other").forEach{reason->TextButton(onClick={act(AnuxeveGlobalAction("report",messageId=id,reason=reason))},enabled=!busy){Text(reason.replaceFirstChar{it.uppercase()})}}}
  },confirmButton={},dismissButton={TextButton(onClick={report=null},enabled=!busy){Text("Cancel")}})
 }
}
