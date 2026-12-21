package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateActivityDetail
import app.pulse.protocol.UpdateActivityEvent
import app.pulse.protocol.UpdateNote
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.isActive

@Composable
internal fun UpdatesActivityDialog(reader:PulseRepository,onClose:()->Unit){
    val session=reader.attachmentSessionKey() ?: return
    var unread by remember(reader,session){mutableStateOf(false)}
    var cursors by remember(reader,session){mutableStateOf(emptyList<String>())}
    var openedEvent by remember(reader,session){mutableStateOf<UpdateActivityEvent?>(null)}
    val event=openedEvent
    Dialog(onDismissRequest={if(openedEvent!=null)openedEvent=null else onClose()}) {
        BoxWithConstraints(Modifier.fillMaxWidth()){
            // A short native sheet should neither fill a phone nor clip title ink into a pill corner.
            Surface(shape=RoundedCornerShape(24.dp),modifier=Modifier.fillMaxWidth().heightIn(max=(maxHeight*.84f).coerceAtMost(700.dp))){
                if(event!=null)key(reader,session,event.eventId){ActivityEvidence(reader,session,event){openedEvent=null}}
                else key(reader,session,unread,cursors.lastOrNull()){ActivityWindow(reader,session,unread,cursors.lastOrNull(),
                    setFilter={unread=it;cursors=emptyList()},older={cursors=cursors+it},newer={cursors=cursors.dropLast(1)},onEvent={openedEvent=it},close=onClose)}
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ActivityWindow(reader:PulseRepository,session:String,unread:Boolean,before:String?,setFilter:(Boolean)->Unit,older:(String)->Unit,newer:()->Unit,onEvent:(UpdateActivityEvent)->Unit,close:()->Unit){
    val scope=rememberCoroutineScope()
    var rows by remember{mutableStateOf(emptyList<UpdateActivityEvent>())}
    var selected by remember{mutableStateOf(emptySet<String>())}
    var next by remember{mutableStateOf<String?>(null)}
    var busy by remember{mutableStateOf(false)}
    var writing by remember{mutableStateOf(false)}
    var loaded by remember{mutableStateOf(false)}
    var message by remember{mutableStateOf<String?>(null)}
    var loadFailed by remember{mutableStateOf(false)}
    fun load(){
        if(busy || writing || reader.attachmentSessionKey()!=session)return
        busy=true
        scope.launch{
            val result=reader.readUpdateActivity(unread,before)
            if(!isActive)return@launch
            busy=false
            if(reader.attachmentSessionKey()!=session){rows=emptyList();next=null;selected=emptySet();loaded=false;return@launch}
            result.onSuccess{window->
                if(loadFailed){message=null;loadFailed=false}
                rows=window.items;next=window.nextBefore;loaded=true
                selected=selected.intersect(rows.filter{it.readAt==null}.map{it.eventId}.toSet())
            }.onFailure{rows=emptyList();next=null;selected=emptySet();loaded=false;loadFailed=true;message="Activity is unavailable. Refresh to check again."}
        }
    }
    fun mark(){
        val wanted=selected.toSet()
        if(busy || writing || wanted.isEmpty() || reader.attachmentSessionKey()!=session)return
        writing=true
        scope.launch{
            val result=reader.markUpdateActivityRead(wanted)
            if(!isActive)return@launch
            writing=false;selected=emptySet();rows=emptyList();next=null;loaded=false
            if(reader.attachmentSessionKey()!=session)return@launch
            message=result.fold({ids->if(ids.size==wanted.size)"Selected activity marked read." else "Some selected activity is no longer available."},
                {"The change wasn’t confirmed. Check the current activity."})
            load()
        }
    }
    LaunchedEffect(reader,unread,before){load();while(true){delay(30_000);load()}}
    LazyColumn(Modifier.fillMaxWidth(),contentPadding=PaddingValues(horizontal=20.dp,vertical=18.dp),
        verticalArrangement=Arrangement.spacedBy(12.dp)){
        item("title"){
            Column(verticalArrangement=Arrangement.spacedBy(6.dp)){
                Text("Activity on your updates",style=MaterialTheme.typography.titleLarge,modifier=Modifier.semantics{heading()})
                Text("Replies, quotes and reposts from the last 30 days. Opening an event doesn’t mark it read.",
                    style=MaterialTheme.typography.bodySmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        item("filter"){
            val shape=RoundedCornerShape(14.dp)
            Row(Modifier.fillMaxWidth().heightIn(min=48.dp).clip(shape).background(MaterialTheme.colorScheme.surfaceContainerLow)
                .toggleable(value=unread,enabled=!writing,role=Role.Checkbox,onValueChange={
                    if(!writing && reader.attachmentSessionKey()==session)setFilter(it)
                }).padding(end=8.dp),verticalAlignment=Alignment.CenterVertically){
                Box(Modifier.size(48.dp),contentAlignment=Alignment.Center){
                    Checkbox(checked=unread,enabled=!writing,onCheckedChange=null)
                }
                Text("Unread only",Modifier.weight(1f),style=MaterialTheme.typography.labelLarge)
            }
        }
        if(busy || writing)item("progress"){LinearProgressIndicator(Modifier.fillMaxWidth())}
        message?.let{v->item("notice"){Text(v,Modifier.semantics{liveRegion=LiveRegionMode.Polite},style=MaterialTheme.typography.bodySmall)}}
        if(loaded && rows.isEmpty())item("empty"){
            Text(if(unread)"No unread activity on this page." else "No activity on this page.",style=MaterialTheme.typography.bodyMedium)
        }
        items(rows,key={"event:"+it.eventId}){row->
            val verb=row.actor.name+" "+row.actionLabel
            val shape=RoundedCornerShape(14.dp)
            Row(Modifier.fillMaxWidth().clip(shape).background(MaterialTheme.colorScheme.surfaceContainerLow),
                verticalAlignment=Alignment.CenterVertically){
                if(row.readAt==null)Checkbox(checked=row.eventId in selected,enabled=!writing,
                    modifier=Modifier.size(48.dp).semantics{contentDescription="Select unread event: "+verb},
                    onCheckedChange={on->if(!writing && reader.attachmentSessionKey()==session){
                        selected=if(on)selected+row.eventId else selected-row.eventId
                    }})
                Column(Modifier.weight(1f).heightIn(min=48.dp)
                    .clickable(enabled=!writing,role=Role.Button,onClickLabel="Open activity detail"){
                        if(!writing && rows.any{it.eventId==row.eventId} && reader.attachmentSessionKey()==session)onEvent(row)
                    }.padding(start=if(row.readAt==null)8.dp else 12.dp,end=12.dp,top=10.dp,bottom=10.dp),
                    verticalArrangement=Arrangement.spacedBy(2.dp)){
                    Text(row.actor.name,fontWeight=FontWeight.SemiBold,style=MaterialTheme.typography.titleSmall)
                    Text(row.actionLabel,style=MaterialTheme.typography.bodyMedium)
                    Text((if(row.readAt==null)"Unread · " else "")+activityStamp(row.createdAt),
                        style=MaterialTheme.typography.labelSmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
        }
        item("controls"){
            ActivityActions {
                if(selected.isNotEmpty())Button(enabled=!busy && !writing,onClick={mark()}){Text("Mark selected read ("+selected.size+")")}
                TextButton(onClick=close){Text("Close")}
                TextButton(enabled=!busy && !writing,onClick={message=null;load()}){Text("Refresh")}
                if(before!=null)TextButton(enabled=!busy && !writing,onClick=newer){Text("Newer")}
                next?.let{cursor->TextButton(enabled=!busy && !writing,onClick={older(cursor)}){Text("Older")}}
            }
        }
    }

}

private fun activityStamp(raw:String):String=runCatching{
    val time=java.time.OffsetDateTime.parse(raw).toInstant()
    java.text.DateFormat.getDateTimeInstance(java.text.DateFormat.MEDIUM,java.text.DateFormat.SHORT).format(java.util.Date.from(time))
}.getOrDefault("")

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ActivityEvidence(reader:PulseRepository,session:String,row:UpdateActivityEvent,back:()->Unit){
    val scope=rememberCoroutineScope();var value by remember{mutableStateOf<UpdateActivityDetail?>(null)}
    var busy by remember{mutableStateOf(false)};var problem by remember{mutableStateOf(false)}
    fun load(){
        if(busy || reader.attachmentSessionKey()!=session)return
        busy=true
        scope.launch{
            val result=reader.readUpdateActivityDetail(row)
            if(!isActive)return@launch
            busy=false
            if(reader.attachmentSessionKey()!=session){value=null;problem=true;return@launch}
            value=result.getOrNull();problem=result.isFailure
        }
    }
    LaunchedEffect(reader,row.eventId){load();while(true){delay(20_000);load()}}
    LazyColumn(Modifier.fillMaxWidth(),contentPadding=PaddingValues(horizontal=20.dp,vertical=18.dp),
        verticalArrangement=Arrangement.spacedBy(12.dp)){
        item("title"){Text("Activity detail",style=MaterialTheme.typography.titleLarge,modifier=Modifier.semantics{heading()})}
        if(busy)item("progress"){LinearProgressIndicator(Modifier.fillMaxWidth())}
        if(problem)item("notice"){
            Text("This activity couldn’t be confirmed. Its content is not shown.",
                Modifier.semantics{liveRegion=LiveRegionMode.Polite})
        }
        value?.let{v->
            item("event"){
                Column(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(4.dp)){
                    Text(v.event.author.name,fontWeight=FontWeight.SemiBold,style=MaterialTheme.typography.titleSmall)
                    Text(row.actionLabel,style=MaterialTheme.typography.bodyMedium)
                    Text(activityStamp(v.event.createdAt),style=MaterialTheme.typography.labelSmall,color=MaterialTheme.colorScheme.onSurfaceVariant)
                    if(v.event.kind!="repost")ActivityContent(reader,v.event,false)
                }
            }
            item("subject"){
                Surface(Modifier.fillMaxWidth(),shape=RoundedCornerShape(14.dp),color=MaterialTheme.colorScheme.surfaceContainerLow){
                    Column(Modifier.fillMaxWidth().padding(12.dp)){
                        Text("Your update",style=MaterialTheme.typography.labelMedium)
                        ActivityContent(reader,v.subject,true)
                    }
                }
            }
        }
        item("controls"){
            ActivityActions {
                TextButton(onClick=back){Text("Back to activity")}
                if(problem)TextButton(enabled=!busy,onClick={load()}){Text("Retry")}
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ActivityActions(content:@Composable FlowRowScope.()->Unit){
    FlowRow(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp),
        verticalArrangement=Arrangement.spacedBy(2.dp),content=content)
}

@Composable
private fun ActivityContent(reader:PulseRepository,note:UpdateNote,showQuote:Boolean){
    Column(Modifier.fillMaxWidth().padding(vertical=6.dp),verticalArrangement=Arrangement.spacedBy(5.dp)){
        if(note.body.isNotEmpty())Text(note.body)
        if(note.media.isNotEmpty())ReaderMedia(reader,note.media)
        if(showQuote && note.kind=="quote"){
            val original=note.original
            if(original==null)Text("Original unavailable.",style=MaterialTheme.typography.bodySmall)
            else {Text(original.author.name,fontWeight=FontWeight.Bold);if(original.body.isNotEmpty())Text(original.body)}
        }
    }
}
