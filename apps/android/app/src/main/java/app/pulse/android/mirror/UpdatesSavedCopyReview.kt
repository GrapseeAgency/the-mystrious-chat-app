package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateDraftWindow
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

@Composable
internal fun UpdatesSavedCopyReview(reader:PulseRepository,onClose:()->Unit,onAbsent:(Boolean)->Unit) {
    val scope=rememberCoroutineScope()
    var proof by remember(reader){mutableStateOf<UpdateDraftWindow?>(null)}
    var busy by remember(reader){mutableStateOf(true)}
    var problem by remember(reader){mutableStateOf<String?>(null)}
    var refresh by remember(reader){mutableIntStateOf(0)}
    LaunchedEffect(reader,refresh){
        proof=null;busy=true;problem=null
        val read=reader.readUpdateDraft()
        if(!isActive || reader.attachmentSessionKey()==null)return@LaunchedEffect
        busy=false;read.onSuccess{if(it.draft==null)onAbsent(false) else proof=it}
            .onFailure{problem="The saved copy could not be checked. Your editor is unchanged."}
    }
    LaunchedEffect(proof?.revision,busy){
        val revision=proof?.revision ?: return@LaunchedEffect
        if(!busy){delay(60_000);if(proof?.revision==revision){proof=null;problem="This review expired. Check the saved copy again."}}
    }
    AlertDialog(onDismissRequest={if(!busy)onClose()},title={Text("Review saved copy")},text={
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
            val entry=proof?.draft
            if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
            if(entry!=null){
                Text(if(entry.audience=="public")"Audience: Public" else "Audience: Connections",style=MaterialTheme.typography.labelMedium)
                MirrorEmojiText(entry.body.ifEmpty{"No draft text"})
                if(!entry.language.isNullOrEmpty())Text("Language: "+entry.language)
                if(!entry.topics.isNullOrEmpty())Text("Topics: "+entry.topics.orEmpty().joinToString())
                entry.media.orEmpty().forEachIndexed{i,m->
                    val status=if(m.id in proof?.unavailableMediaIds.orEmpty())" · Unavailable" else ""
                    Text("Attachment "+(i+1)+status+(if(m.description.isBlank())"" else ": "+m.description),style=MaterialTheme.typography.bodySmall)
                }
                Text("Deleting this saved copy will not change the open editor or a published update.",style=MaterialTheme.typography.bodySmall)
            }
            problem?.let{Text(it)}
        }
    },dismissButton={TextButton(enabled=!busy,onClick=onClose){Text("Close")}},confirmButton={
        val revision=proof?.revision
        if(revision==null){if(!busy)TextButton(onClick={refresh++}){Text("Check saved copy")}}
        else TextButton(enabled=!busy,onClick={
            if(reader.attachmentSessionKey()!=null){
                busy=true
                scope.launch{
                    val pending=reader.pendingUpdatePublication()
                    if(!isActive || reader.attachmentSessionKey()==null)return@launch
                    if(pending.isFailure || pending.getOrNull()!=null){busy=false;proof=null;problem="Return to the editor and check the pending send before changing a saved copy.";return@launch}
                    val result=reader.clearReviewedUpdateDraft(revision)
                    if(!isActive || reader.attachmentSessionKey()==null)return@launch
                    busy=false
                    result.onSuccess{onAbsent(true)}.onFailure{
                        proof=null
                        problem=if((it as? PulseApiException)?.status==409)"The saved copy changed. Check it again; your editor is unchanged."
                                else "Clearance was not confirmed. Check the saved copy before trying again."
                    }
                }
            }
        }){Text("Delete saved copy",color=MaterialTheme.colorScheme.error)}
    })
}
