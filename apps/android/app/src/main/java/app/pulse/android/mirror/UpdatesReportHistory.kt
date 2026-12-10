package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateReportHistory
import app.pulse.protocol.UpdateReportReviewPage
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive

private fun reportStamp(value:String)=runCatching{
    DateTimeFormatter.ofLocalizedDateTime(FormatStyle.MEDIUM,FormatStyle.SHORT).withZone(ZoneId.systemDefault()).format(Instant.parse(value))
}.getOrElse{"Date unavailable"}

@Composable
internal fun UpdatesReportHistoryView(reader:PulseRepository,onClose:()->Unit){
    val sessionKey=reader.attachmentSessionKey() ?: return
    var trail by remember(reader,sessionKey){mutableStateOf(listOf(UpdateReportReviewPage()))}
    var refresh by remember(reader,sessionKey){mutableIntStateOf(0)}
    val request=trail.last()
    key(reader,sessionKey,request,refresh){
        var page by remember{mutableStateOf<UpdateReportHistory?>(null)}
        var note by remember{mutableStateOf<String?>(null)};var busy by remember{mutableStateOf(true)}
        var expanded by remember{mutableStateOf<String?>(null)}
        LaunchedEffect(Unit){
            val result=reader.readUpdateReportHistory(request)
            if(!isActive || reader.attachmentSessionKey()!=sessionKey)return@LaunchedEffect
            busy=false
            result.onSuccess{page=it}.onFailure{
                note=when((it as? PulseApiException)?.status){
                    409->"This page expired. Open the first page."
                    else->"Your reports could not be checked. No saved copy is shown."
                }
            }
            if(page!=null){delay(60_000);page=null;expanded=null;note="Refresh to see the current status of your reports."}
        }
        AlertDialog(onDismissRequest=onClose,title={Text("Reports I filed")},text={
            LazyColumn(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(8.dp)){
                item{Text("These are your private receipts. Reviewed means the report was examined; it doesn’t tell you what action was taken.",style=MaterialTheme.typography.bodySmall)}
                if(busy)item{LinearProgressIndicator(Modifier.fillMaxWidth())}
                note?.let{message->item{Text(message,Modifier.semantics{liveRegion=LiveRegionMode.Polite})}}
                page?.let{p->
                    if(p.items.isEmpty())item{Text("No retained reports on this page.")}
                    items(p.items,key={it.postId}){item->
                        Column{
                            Text(if(item.status=="reviewed")"Reviewed" else "Received",style=MaterialTheme.typography.titleSmall)
                            Text("Filed: "+reportStamp(item.submittedAt),style=MaterialTheme.typography.bodySmall)
                            item.reviewedAt?.let{Text("Reviewed: "+reportStamp(it),style=MaterialTheme.typography.bodySmall)}
                            TextButton(onClick={expanded=if(expanded==item.postId)null else item.postId}){
                                Text(if(expanded==item.postId)"Hide update reference" else "Update ending "+item.postId.takeLast(8))
                            }
                            if(expanded==item.postId)Text(item.postId,style=MaterialTheme.typography.bodySmall)
                        }
                    }
                    p.older?.let{next->item{TextButton(onClick={trail=(trail+next).takeLast(32)}){Text("Older reports")}}}
                }
                if(trail.size>1)item{TextButton(onClick={trail=trail.dropLast(1)}){Text("Previous page")}}
                if(request.cursor.isNotEmpty())item{TextButton(onClick={trail=listOf(UpdateReportReviewPage())}){Text("First page")}}
            }
        },dismissButton={TextButton(onClick=onClose){Text("Close")}},confirmButton={
            TextButton(enabled=!busy,onClick={refresh++}){Text("Refresh")}
        })
    }
}
