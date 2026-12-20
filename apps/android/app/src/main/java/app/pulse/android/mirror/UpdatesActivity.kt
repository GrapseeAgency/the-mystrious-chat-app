package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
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

@Composable
internal fun UpdatesActivityDialog(reader:PulseRepository,onClose:()->Unit){
    var unread by remember(reader){mutableStateOf(false)}
    var cursors by remember(reader){mutableStateOf(emptyList<String>())}
    var openedEvent by remember(reader){mutableStateOf<UpdateActivityEvent?>(null)}
    val event=openedEvent
    Dialog(onDismissRequest={if(openedEvent!=null)openedEvent=null else onClose()}) {
        Surface(shape=UpdatesReaderPanelShape,modifier=Modifier.fillMaxWidth().fillMaxHeight(.86f)){
            if(event!=null)key(reader,event.eventId){ActivityEvidence(reader,event){openedEvent=null}}
            else key(reader,unread,cursors.lastOrNull()){ActivityWindow(reader,unread,cursors.lastOrNull(),
                setFilter={unread=it;cursors=emptyList()},older={cursors=cursors+it},newer={cursors=cursors.dropLast(1)},onEvent={openedEvent=it},close=onClose)}
        }
    }
}

@Composable
private fun ActivityWindow(reader:PulseRepository,unread:Boolean,before:String?,setFilter:(Boolean)->Unit,older:(String)->Unit,newer:()->Unit,onEvent:(UpdateActivityEvent)->Unit,close:()->Unit){
    val scope=rememberCoroutineScope()
    var rows by remember{mutableStateOf(emptyList<UpdateActivityEvent>())}
    var selected by remember{mutableStateOf(emptySet<String>())}
    var next by remember{mutableStateOf<String?>(null)}
    var busy by remember{mutableStateOf(false)};var loaded by remember{mutableStateOf(false)}
    var message by remember{mutableStateOf<String?>(null)}
    var loadFailed by remember{mutableStateOf(false)}
    fun load(){
        if(busy)return
        busy=true
        scope.launch{
            val result=reader.readUpdateActivity(unread,before)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            result.onSuccess{window->
                if(loadFailed){message=null;loadFailed=false}
                rows=window.items;next=window.nextBefore;loaded=true
                selected=selected.intersect(rows.filter{it.readAt==null}.map{it.eventId}.toSet())
            }.onFailure{rows=emptyList();next=null;selected=emptySet();loaded=false;loadFailed=true;message="Activity is unavailable. Refresh to check again."}
        }
    }
    fun mark(){
        val wanted=selected.toSet()
        if(busy || wanted.isEmpty())return
        busy=true
        scope.launch{
            val result=reader.markUpdateActivityRead(wanted)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false;selected=emptySet();rows=emptyList();next=null;loaded=false
            message=result.fold({ids->if(ids.size==wanted.size)"Selected activity marked read." else "Some selected activity is no longer available."},
                {"The change wasn’t confirmed. Check the current activity."})
            load()
        }
    }
    LaunchedEffect(reader,unread,before){load();while(true){delay(30_000);load()}}
    Column(Modifier.fillMaxSize().padding(16.dp)){
        Text("Activity on your updates",style=MaterialTheme.typography.titleLarge)
        Text("Replies, quotes and reposts from the last 30 days. Opening an event doesn’t mark it read.",style=MaterialTheme.typography.bodySmall)
        Row(
            Modifier.fillMaxWidth().heightIn(min=48.dp)
                .toggleable(value=unread,enabled=!busy,role=Role.Checkbox,onValueChange=setFilter),
            verticalAlignment=Alignment.CenterVertically,
        ) {
            Box(Modifier.size(48.dp),contentAlignment=Alignment.Center) {
                Checkbox(checked=unread,enabled=!busy,onCheckedChange=null)
            }
            Text("Unread only",Modifier.weight(1f))
        }
        if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
        message?.let{Text(it,style=MaterialTheme.typography.bodySmall)}
        if(loaded && rows.isEmpty())Text(if(unread)"No unread activity on this page." else "No activity on this page.")
        LazyColumn(Modifier.weight(1f)){items(rows,key={it.eventId}){row->
            val verb=row.actor.name+" "+row.actionLabel
            Row(Modifier.fillMaxWidth().padding(vertical=4.dp),verticalAlignment=Alignment.CenterVertically){
                if(row.readAt==null)Checkbox(checked=row.eventId in selected,enabled=!busy,
                    modifier=Modifier.semantics{contentDescription="Select unread event: "+verb},
                    onCheckedChange={on->selected=if(on)selected+row.eventId else selected-row.eventId})
                TextButton(enabled=!busy,onClick={onEvent(row)},modifier=Modifier.weight(1f)){
                    Column(Modifier.fillMaxWidth()){
                        Text(row.actor.name,fontWeight=FontWeight.Bold);Text(row.actionLabel)
                        Text((if(row.readAt==null)"Unread · " else "")+activityStamp(row.createdAt),style=MaterialTheme.typography.labelSmall)
                    }
                }
            };HorizontalDivider()
        }}
        if(selected.isNotEmpty())Button(enabled=!busy,onClick={mark()}){Text("Mark selected read ("+selected.size+")")}
        Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){
            TextButton(onClick=close){Text("Close")}
            TextButton(enabled=!busy,onClick={message=null;load()}){Text("Refresh")}
        }
        if(before!=null || next!=null)Row{if(before!=null)TextButton(enabled=!busy,onClick=newer){Text("Newer")};next?.let{cursor->
            TextButton(enabled=!busy,onClick={older(cursor)}){Text("Older")}}}
    }
}

private fun activityStamp(raw:String):String=runCatching{
    val time=java.time.OffsetDateTime.parse(raw).toInstant()
    java.text.DateFormat.getDateTimeInstance(java.text.DateFormat.MEDIUM,java.text.DateFormat.SHORT).format(java.util.Date.from(time))
}.getOrDefault("")

@Composable
private fun ActivityEvidence(reader:PulseRepository,row:UpdateActivityEvent,back:()->Unit){
    val scope=rememberCoroutineScope();var value by remember{mutableStateOf<UpdateActivityDetail?>(null)}
    var busy by remember{mutableStateOf(false)};var problem by remember{mutableStateOf(false)}
    fun load(){
        if(busy)return
        busy=true
        scope.launch{
            val result=reader.readUpdateActivityDetail(row)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false;value=result.getOrNull();problem=result.isFailure
        }
    }
    LaunchedEffect(reader,row.eventId){load();while(true){delay(20_000);load()}}
    Column(Modifier.fillMaxSize().padding(16.dp)){
        Text("Activity detail",style=MaterialTheme.typography.titleLarge)
        if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
        if(problem)Text("This activity couldn’t be confirmed. Its content is not shown.")
        LazyColumn(Modifier.weight(1f)){value?.let{v->
            item{Text(v.event.author.name,fontWeight=FontWeight.Bold);Text(row.actionLabel);Text(activityStamp(v.event.createdAt),style=MaterialTheme.typography.labelSmall)}
            item{if(v.event.kind!="repost")ActivityContent(reader,v.event,false)}
            item{HorizontalDivider();Text("Your update",style=MaterialTheme.typography.labelMedium);ActivityContent(reader,v.subject,true)}
        }}
        Row{TextButton(onClick=back){Text("Back to activity")};if(problem)TextButton(enabled=!busy,onClick={load()}){Text("Retry")}}
    }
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
