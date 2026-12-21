package app.pulse.android.mirror

import android.os.SystemClock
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

private enum class SavedCopyWork { Reading, Ready, Clearing }

// Each signed read creates a new identity, even if its numeric revision is unchanged.
private class ReviewedSavedCopy(val receipt:UpdateDraftWindow,val owner:String,val until:Long)

@Composable
internal fun UpdatesSavedCopyReview(reader:PulseRepository,onClose:()->Unit,onAbsent:(Boolean)->Unit) {
    val scope=rememberCoroutineScope()
    var review by remember(reader){mutableStateOf<ReviewedSavedCopy?>(null)}
    var confirm by remember(reader){mutableStateOf<ReviewedSavedCopy?>(null)}
    var work by remember(reader){mutableStateOf(SavedCopyWork.Reading)}
    var problem by remember(reader){mutableStateOf<String?>(null)}
    var refresh by remember(reader){mutableIntStateOf(0)}
    var left by remember(reader){mutableStateOf(false)}
    val busy=work!=SavedCopyWork.Ready
    fun current(item:ReviewedSavedCopy)=!left && review===item && reader.attachmentSessionKey()==item.owner && SystemClock.elapsedRealtime()<item.until
    fun expire(){
        review=null;confirm=null;problem="This review expired. Check the saved copy again."
    }
    fun close(){if(!left && work!=SavedCopyWork.Clearing){left=true;onClose()}}
    LaunchedEffect(reader,refresh){
        review=null;confirm=null;work=SavedCopyWork.Reading;problem=null
        val owner=reader.attachmentSessionKey()
        if(owner==null){work=SavedCopyWork.Ready;expire();return@LaunchedEffect}
        val read=reader.readUpdateDraft()
        if(!isActive || left)return@LaunchedEffect
        work=SavedCopyWork.Ready
        if(reader.attachmentSessionKey()!=owner){expire();return@LaunchedEffect}
        read.onSuccess{if(it.draft==null)onAbsent(false) else review=ReviewedSavedCopy(it,owner,SystemClock.elapsedRealtime()+60_000)}
            .onFailure{problem="The saved copy could not be checked. Your editor is unchanged."}
    }
    LaunchedEffect(review,work){
        val item=review ?: return@LaunchedEffect
        if(work==SavedCopyWork.Ready){
            delay((item.until-SystemClock.elapsedRealtime()).coerceAtLeast(0))
            if(review===item)expire()
        }
    }
    fun clearConfirmed(item:ReviewedSavedCopy){
        if(work!=SavedCopyWork.Ready || confirm!==item)return
        confirm=null
        if(!current(item)){expire();return}
        work=SavedCopyWork.Clearing
        scope.launch{
            val pending=reader.pendingUpdatePublication()
            if(!isActive)return@launch
            if(!current(item)){work=SavedCopyWork.Ready;expire();return@launch}
            if(pending.isFailure || pending.getOrNull()!=null){
                work=SavedCopyWork.Ready;review=null
                problem="Return to the editor and check the pending send before changing a saved copy."
                return@launch
            }
            val result=reader.clearReviewedUpdateDraft(item.receipt.revision)
            if(!isActive)return@launch
            work=SavedCopyWork.Ready;review=null
            if(reader.attachmentSessionKey()!=item.owner){expire();return@launch}
            result.onSuccess{onAbsent(true)}.onFailure{
                problem=if((it as? PulseApiException)?.status==409)"The saved copy changed. Check it again; your editor is unchanged."
                        else "Clearance was not confirmed. Check the saved copy before trying again."
            }
        }
    }
    val choice=confirm
    if(choice!=null){
        AlertDialog(onDismissRequest={confirm=null},title={Text("Delete the saved copy?")},text={
            Text("This removes the saved copy from your account. The open editor and published updates stay as they are.")
        },dismissButton={TextButton(onClick={confirm=null}){Text("Keep saved copy")}},
            confirmButton={TextButton(onClick={clearConfirmed(choice)}){Text("Delete saved copy",color=MaterialTheme.colorScheme.error)}})
        return
    }
    val proof=review?.receipt
    AlertDialog(onDismissRequest={close()},title={Text("Review saved copy")},text={
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
            val entry=proof?.draft
            if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
            if(entry!=null){
                Text(if(entry.audience=="public")"Audience: Public" else "Audience: Connections",style=MaterialTheme.typography.labelMedium)
                Text(entry.body.ifEmpty{"No draft text"})
                if(!entry.language.isNullOrEmpty())Text("Language: "+entry.language)
                if(!entry.topics.isNullOrEmpty())Text("Topics: "+entry.topics.orEmpty().joinToString())
                entry.media.orEmpty().forEachIndexed{i,m->
                    val status=if(m.id in proof.unavailableMediaIds)" · Unavailable" else ""
                    Text("Attachment "+(i+1)+status+(if(m.description.isBlank())"" else ": "+m.description),style=MaterialTheme.typography.bodySmall)
                }
                Text("Deleting this saved copy will not change the open editor or a published update.",style=MaterialTheme.typography.bodySmall)
            }
            problem?.let{Text(it)}
        }
    },dismissButton={TextButton(enabled=work!=SavedCopyWork.Clearing,onClick={close()}){Text("Close")}},confirmButton={
        val item=review
        if(item==null){if(!busy)TextButton(onClick={if(work==SavedCopyWork.Ready){work=SavedCopyWork.Reading;refresh++}}){Text("Check saved copy")}}
        else TextButton(enabled=!busy,onClick={
            if(work==SavedCopyWork.Ready && confirm==null){if(current(item))confirm=item else expire()}
        }){Text("Delete saved copy",color=MaterialTheme.colorScheme.error)}
    })
}
