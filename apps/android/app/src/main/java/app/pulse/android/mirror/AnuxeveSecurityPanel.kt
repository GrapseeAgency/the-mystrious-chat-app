package app.pulse.android.mirror
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveSecurityReceipt
import kotlinx.coroutines.launch
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive

@Composable
internal fun AnuxeveSecurityPanel(repository:PulseRepository,owner:String,modifier:Modifier=Modifier){
 val epoch=repository.attachmentSessionKey()
 val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
 val scope=rememberCoroutineScope()
 var data by remember(bound,epoch){mutableStateOf<AnuxeveSecurityReceipt?>(null)}
 var busy by remember(bound,epoch){mutableStateOf(false)}
 var armed by remember(bound,epoch){mutableStateOf(false)}
 var notice by remember(bound,epoch){mutableStateOf<String?>(null)}
 fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
 suspend fun request(revoke:Boolean){
  if(!current()||busy)return
  busy=true;notice=null
  try{
   val result=bound.anuxeveSecurity(revoke)
   currentCoroutineContext().ensureActive()
   if(!current())return
   data=result.getOrNull();armed=false
   notice=if(result.isFailure)"Session state not confirmed. Refresh to retry." else if(revoke)"Other credentials revoked." else null
  }finally{if(current())busy=false}
 }
 LaunchedEffect(bound,epoch){request(false)}
 if(!current())return
 val shape = RoundedCornerShape(16.dp)
 Column(
  modifier.fillMaxWidth().background(BotanicalChrome.panel, shape).border(1.dp, BotanicalChrome.border, shape).padding(12.dp),
  verticalArrangement=Arrangement.spacedBy(8.dp),
 ){
  Text("Account security",color=BotanicalChrome.text,style=MaterialTheme.typography.titleMedium)
  if (busy) {
   LinearProgressIndicator(Modifier.fillMaxWidth(), color=BotanicalChrome.accent, trackColor=BotanicalChrome.field)
   Text("Updating session status…",color=BotanicalChrome.muted)
  } else {
   Text(data?.let{"${it.otherSessions} other accepted credentials"}?:"Session count unavailable",color=BotanicalChrome.muted)
  }
  Text("Counts sign-in credentials, not unique devices. Revocation keeps this credential active.",color=BotanicalChrome.muted,style=MaterialTheme.typography.bodySmall)
  OutlinedButton(onClick={scope.launch{request(false)}},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("Refresh")}
  if((data?.otherSessions?:0)>0){
   OutlinedButton(onClick={if(armed)scope.launch{request(true)} else armed=true},enabled=!busy,modifier=Modifier.fillMaxWidth(),colors=ButtonDefaults.outlinedButtonColors(contentColor=MaterialTheme.colorScheme.error)){
    Text(if(armed)"Confirm revoke other sessions" else "Revoke other sessions")
   }
   if(armed)TextButton(onClick={armed=false},enabled=!busy){Text("Cancel")}
  }
  notice?.let{Text(it,color=BotanicalChrome.muted)}
 }
}
