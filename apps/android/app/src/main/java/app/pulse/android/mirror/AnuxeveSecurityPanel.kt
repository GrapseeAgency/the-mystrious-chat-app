package app.pulse.android.mirror
import androidx.compose.foundation.layout.*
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
 Column(modifier.fillMaxWidth().padding(vertical=12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
  Text("Account security",color=MirrorArt.Text,style=MaterialTheme.typography.titleMedium)
  Text(data?.let{"${it.otherSessions} other accepted credentials"}?:"Session count unavailable",color=MirrorArt.TextSoft)
  Text("Counts sign-in credentials, not unique devices. Revocation keeps this credential active.",color=MirrorArt.TextSoft,style=MaterialTheme.typography.bodySmall)
  OutlinedButton(onClick={scope.launch{request(false)}},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text("Refresh")}
  if((data?.otherSessions?:0)>0){
   OutlinedButton(onClick={if(armed)scope.launch{request(true)} else armed=true},enabled=!busy,modifier=Modifier.fillMaxWidth()){Text(if(armed)"Confirm revoke other sessions" else "Revoke other sessions")}
   if(armed)TextButton(onClick={armed=false},enabled=!busy){Text("Cancel")}
  }
  notice?.let{Text(it,color=MirrorArt.TextSoft)}
 }
}
