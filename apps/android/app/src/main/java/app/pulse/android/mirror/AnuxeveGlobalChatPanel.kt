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
 val epoch=repository.attachmentSessionKey()
 val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
 var open by remember(bound,epoch){mutableStateOf(false)}
 var page by remember(bound,epoch){mutableStateOf<AnuxeveGlobalPage?>(null)}
 var before by remember(bound,epoch){mutableStateOf("")}
 var error by remember(bound,epoch){mutableStateOf<String?>(null)}
 var busy by remember(bound,epoch){mutableStateOf(false)}
 var draft by remember(bound,epoch){mutableStateOf("")}
 var sendKey by remember(bound,epoch){mutableStateOf<String?>(null)}
 var report by remember(bound,epoch){mutableStateOf<String?>(null)}
 var revision by remember(bound,epoch){mutableStateOf(0)}
 var notice by remember(bound,epoch){mutableStateOf<String?>(null)}
 val scope=rememberCoroutineScope()
 fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
 LaunchedEffect(bound,epoch,open,before,revision,busy){
  if(!open||busy)return@LaunchedEffect
  while(current()){
   val r=bound.anuxeveGlobalPage(before)
   currentCoroutineContext().ensureActive()
   if(!current())return@LaunchedEffect
   page=r.getOrNull();error=r.exceptionOrNull()?.message
   if(page==null&&error==null)error="Global Chat is not available."
   delay(5000)
  }
 }
 fun act(action:AnuxeveGlobalAction){
  if(busy||!current())return
  busy=true;notice=null;error=null
  scope.launch{
   try{
    val r=bound.anuxeveGlobalAction(action)
    currentCoroutineContext().ensureActive()
    if(!current())return@launch
    r.fold(onSuccess={
     when(action.action){
      "send"->{draft="";sendKey=null;before=""}
      "leave"->{page=null;draft="";sendKey=null;before=""}
      "join"->{before=""}
      "report"->{notice="Report received.";report=null}
     }
     revision++
    },onFailure={error=it.message?:"Action not confirmed."})
   }finally{busy=false}
  }
 }
 Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
  OutlinedButton(onClick={open=!open;if(!open){page=null;before="";report=null}},modifier=Modifier.fillMaxWidth()){Text(if(open)"Close Global Chat" else "Global Chat")}
  if(open){
   error?.let{Text(it,color=MaterialTheme.colorScheme.error)}
   notice?.let{Text(it)}
   val p=page
   if(p==null){if(error==null)CircularProgressIndicator() else TextButton(onClick={revision++}){Text("Retry")}}
   else if(!p.joined){
    Text("Global Chat",style=MaterialTheme.typography.titleLarge)
    Text("Your display name, username and messages are visible to joined members. Do not share private information, harass others or post spam. Leaving does not erase published messages.")
    Button(onClick={act(AnuxeveGlobalAction("join",rulesVersion=p.rulesVersion))},enabled=!busy&&!p.suspended){Text("Accept rules and join")}
    if(p.suspended)Text("Your access is suspended.")
   }else{
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){Text("Global Chat",modifier=Modifier.weight(1f));TextButton(onClick={act(AnuxeveGlobalAction("leave"))},enabled=!busy){Text("Leave")}}
    if(before.isNotEmpty())TextButton(onClick={before=""},enabled=!busy){Text("Latest")}
    Column(Modifier.fillMaxWidth().heightIn(max=360.dp).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
     if(p.messages.isEmpty())Text("No visible messages yet.")
     p.messages.reversed().forEach{m->
      Column(Modifier.fillMaxWidth().padding(vertical=4.dp)){
       Text(m.name+(m.username?.let{" · @"+it}?:""),style=MaterialTheme.typography.labelMedium)
       Text(m.content,style=MaterialTheme.typography.bodyMedium)
       if(m.authorId!=owner)TextButton(onClick={report=m.id},enabled=!busy){Text("Report")}
       HorizontalDivider()
      }
     }
    }
    p.nextCursor?.let{cursor->TextButton(onClick={before=cursor},enabled=!busy){Text("Older messages")}}
    if(p.suspended)Text("Sending is suspended.")
    else{
     OutlinedTextField(value=draft,onValueChange={draft=it.take(1000);sendKey=null},enabled=!busy,label={Text("Public message")},modifier=Modifier.fillMaxWidth())
     Button(onClick={val key=sendKey?:UUID.randomUUID().toString().also{sendKey=it};act(AnuxeveGlobalAction("send",content=draft.trim(),clientId=key))},enabled=!busy&&draft.isNotBlank(),modifier=Modifier.fillMaxWidth()){Text(if(busy)"Confirming…" else "Send")}
    }
   }
  }
 }
 report?.let{id->
  AlertDialog(onDismissRequest={if(!busy)report=null},title={Text("Report public message")},text={
   Column{listOf("spam","harassment","unsafe","other").forEach{reason->TextButton(onClick={act(AnuxeveGlobalAction("report",messageId=id,reason=reason))},enabled=!busy){Text(reason.replaceFirstChar{it.uppercase()})}}}
  },confirmButton={},dismissButton={TextButton(onClick={report=null},enabled=!busy){Text("Cancel")}})
 }
}
