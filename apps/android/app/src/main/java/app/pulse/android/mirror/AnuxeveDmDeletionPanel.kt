package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveDmDeletion
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.launch

@Composable
internal fun AnuxeveDmDeletionPanel(repository:PulseRepository,owner:String,room:String,onDeleted:()->Unit){
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,owner,epoch){repository.boundDmDeletion()} ?: return
    var status by remember(bound,room){mutableStateOf<AnuxeveDmDeletion?>(null)}
    var armed by remember(bound,room){mutableStateOf<AnuxeveDmDeletion?>(null)}
    var error by remember(bound,room){mutableStateOf<String?>(null)}
    var busy by remember(bound,room){mutableStateOf(false)}
    var retry by remember(bound,room){mutableStateOf(0)}
    val scope=rememberCoroutineScope()
    val host = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycle by host.currentStateFlow.collectAsState()
    fun owns()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.attachmentSessionKey()==epoch&&bound.viewerId==owner
    fun canReview()=owns() && host.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    LaunchedEffect(bound,room,retry,busy,lifecycle){
        if(lifecycle!=androidx.lifecycle.Lifecycle.State.RESUMED){
            armed=null
            if(!busy)status=null
            return@LaunchedEffect
        }
        if(busy)return@LaunchedEffect
        while(owns()){
            val result=bound.anuxeveDmDeletion(room)
            currentCoroutineContext().ensureActive()
            if(!canReview()||busy)return@LaunchedEffect
            result.fold(onSuccess={next->
                error=null
                status=next
                if(next?.state=="deleted"){onDeleted();return@fold}
                if(armed!=null&&(armed?.updatedAt!=next?.updatedAt||armed?.metadataRev!=next?.metadataRev||next?.eligible!=true))armed=null
            },onFailure={status=null;armed=null;error=it.message})
            if(status?.state=="deleted")return@LaunchedEffect
            delay(15000)
        }
    }
    if(!owns())return
    val current=status
    if(current==null){
        error?.let{Text(it,color=MaterialTheme.colorScheme.error);TextButton(onClick={retry++}){Text("Retry")}}
        return
    }
    if(current.state=="deleted")return
    Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
        Text("Delete chat for both",style=MaterialTheme.typography.titleMedium,color=MaterialTheme.colorScheme.error)
        Text("Permanently removes the server chat history for both participants. Exported copies and already-delivered device notifications cannot be recalled.",style=MaterialTheme.typography.bodySmall)
        if(current.eligible!=true)Text(current.reason?:"Deletion unavailable",style=MaterialTheme.typography.bodySmall)
        else if(armed==null)OutlinedButton(onClick={if (canReview()) { armed=current; error=null }},
            enabled=!busy && canReview(),modifier=Modifier.fillMaxWidth()){Text("Review deletion")}
        else{
            Text("This cannot be undone.",color=MaterialTheme.colorScheme.error)
            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                OutlinedButton(onClick={armed=null},enabled=!busy,modifier=Modifier.weight(1f)){Text("Cancel")}
                Button(onClick={
                    val snapshot=armed?:return@Button
                    if(!canReview()||busy||status != snapshot)return@Button
                    busy=true;error=null
                    scope.launch{
                        try{
                            val result=bound.anuxeveDeleteDm(snapshot){
                                canReview()&&busy&&armed==snapshot&&status==snapshot
                            }
                            currentCoroutineContext().ensureActive()
                            if(!canReview())return@launch
                            result.fold(onSuccess={status=it;onDeleted()},onFailure={error=it.message;armed=null;status=null})
                        }catch(cancelled:kotlinx.coroutines.CancellationException){
                            throw cancelled
                        }catch(failure:Exception){
                            if(owns()){error="Deletion status couldn’t be confirmed. Refresh before retrying.";armed=null;status=null}
                        }finally{if(owns())busy=false}
                    }
                },enabled=!busy,colors=ButtonDefaults.buttonColors(containerColor=MaterialTheme.colorScheme.error),modifier=Modifier.weight(1f)){Text(if(busy)"Deleting…" else "Delete for both")}
            }
        }
        error?.let{Text(it,color=MaterialTheme.colorScheme.error,style=MaterialTheme.typography.bodySmall)}
    }
}
