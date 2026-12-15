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
internal fun AnuxeveDmDeletionPanel(repository:PulseRepository,owner:String,room:String,onDeleted:()->Unit,onReturnToChat:()->Unit){
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,owner,epoch){repository.boundDmDeletion()} ?: return
    var status by remember(bound,room){mutableStateOf<AnuxeveDmDeletion?>(null)}
    var armed by remember(bound,room){mutableStateOf<AnuxeveDmDeletion?>(null)}
    var error by remember(bound,room){mutableStateOf<String?>(null)}
    var reviewNotice by remember(bound,room){mutableStateOf<String?>(null)}
    var readFinished by remember(bound,room){mutableStateOf(false)}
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
                error=null; readFinished=true
                status=next
                if(next?.state=="deleted"){onDeleted();return@fold}
                if(armed!=null&&(armed?.updatedAt!=next?.updatedAt||armed?.metadataRev!=next?.metadataRev||next?.eligible!=true)){
                    armed=null
                    reviewNotice="The chat changed. Review the latest history before deleting."
                }
            },onFailure={
                status=null; armed=null; readFinished=true
                error=it.message ?: "Could not confirm deletion status."
            })
            if(status?.state=="deleted")return@LaunchedEffect
            delay(15000)
        }
    }
    if(!owns())return
    val current=status
    if(current==null){
        if (busy) Text("Checking whether the chat was deleted…")
        else if (!readFinished) Text("Checking deletion eligibility…")
        else {
            Text(error ?: reviewNotice ?: "Shared deletion is unavailable for this chat.",
                color=MaterialTheme.colorScheme.onSurfaceVariant)
            TextButton(onClick={retry++}){Text("Check again")}
            if (reviewNotice != null) TextButton(onClick=onReturnToChat){Text("Back to chat")}
        }
        return
    }
    if(current.state=="deleted")return
    Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
        Text("Delete chat for both",style=MaterialTheme.typography.titleMedium,color=MaterialTheme.colorScheme.error)
        Text("Permanently removes the server chat history for both participants. Exported copies and already-delivered device notifications cannot be recalled.",style=MaterialTheme.typography.bodySmall)
        if(current.eligible!=true)Text(current.reason?:"Deletion unavailable",style=MaterialTheme.typography.bodySmall)
        else OutlinedButton(onClick={if (canReview()) { armed=current; error=null; reviewNotice=null }},
            enabled=!busy && canReview(),modifier=Modifier.fillMaxWidth()){
            Text(if (busy) "Confirming deletion…" else "Review deletion")
        }
        (error ?: reviewNotice)?.let{Text(it,color=MaterialTheme.colorScheme.error,style=MaterialTheme.typography.bodySmall)}
        if (reviewNotice != null) TextButton(onClick=onReturnToChat,enabled=!busy){Text("Back to chat")}
    }
    armed?.let { target ->
        AlertDialog(
            onDismissRequest={if(!busy)armed=null},
            title={Text("Permanently delete this chat?")},
            text={Text("Both people lose access to this conversation and its history. Exported copies and notifications already delivered are not recalled.")},
            dismissButton={TextButton(onClick={armed=null},enabled=!busy){Text("Keep chat")}},
            confirmButton={
                Button(onClick={
                    val snapshot=armed?:return@Button
                    if(!canReview()||busy||target != snapshot||status != snapshot)return@Button
                    busy=true;error=null
                    scope.launch{
                        try{
                            val result=bound.anuxeveDeleteDm(snapshot){
                                canReview()&&busy&&armed==snapshot&&status==snapshot
                            }
                            currentCoroutineContext().ensureActive()
                            if(!canReview())return@launch
                            result.fold(onSuccess={armed=null;status=it;onDeleted()},onFailure={
                                reviewNotice=it.message ?: "Deletion wasn’t confirmed. Check again before deleting."
                                armed=null;status=null
                            })
                        }catch(cancelled:kotlinx.coroutines.CancellationException){
                            throw cancelled
                        }catch(failure:Exception){
                            if(owns()){reviewNotice="Deletion wasn’t confirmed. Check again before deleting.";armed=null;status=null}
                        }finally{if(owns())busy=false}
                    }
                },enabled=!busy,colors=ButtonDefaults.buttonColors(containerColor=MaterialTheme.colorScheme.error),modifier=Modifier){Text(if(busy)"Deleting…" else "Delete for both")}
            }
        )
    }
}
