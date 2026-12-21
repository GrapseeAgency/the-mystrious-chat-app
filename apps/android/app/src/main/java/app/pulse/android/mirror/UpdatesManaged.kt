package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateManagedAccount
import app.pulse.protocol.UpdateManagedPage
import app.pulse.protocol.UpdateRelationKind
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
internal fun UpdatesManagedDialog(reader:PulseRepository,onClose:(Boolean)->Unit){
    var kind by remember(reader){mutableStateOf(UpdateRelationKind.Following)}
    var history by remember(reader){mutableStateOf(emptyList<Pair<String,Long>>())}
    var epoch by remember{mutableIntStateOf(0)}
    var refreshHome by remember{mutableStateOf(false)}
    var notice by remember{mutableStateOf<String?>(null)}
    var locked by remember{mutableStateOf(false)}
    fun start(note:String?){history=emptyList();notice=note;epoch++}
    Dialog(onDismissRequest={if(!locked)onClose(refreshHome)}){
        Surface(shape=UpdatesReaderPanelShape,modifier=Modifier.fillMaxWidth().fillMaxHeight(.85f)){
            key(reader,kind,history.lastOrNull(),epoch){
                val anchor=history.lastOrNull()
                ManagedWindow(reader,kind,anchor?.first,anchor?.second,notice,onKind={kind=it;start(null)},older={id,rev->history=history+(id to rev)},
                    newer={history=history.dropLast(1)},restart={start(it)},lock={locked=it},touched={refreshHome=true},close={onClose(refreshHome)})
            }
        }
    }
}
@Composable
private fun ManagedWindow(reader:PulseRepository,kind:UpdateRelationKind,after:String?,revision:Long?,notice:String?,onKind:(UpdateRelationKind)->Unit,
    older:(String,Long)->Unit,newer:()->Unit,restart:(String?)->Unit,lock:(Boolean)->Unit,touched:()->Unit,close:()->Unit){
    val scope=rememberCoroutineScope()
    var value by remember{mutableStateOf<UpdateManagedPage?>(null)}
    var selected by remember{mutableStateOf<UpdateManagedAccount?>(null)}
    var busy by remember{mutableStateOf(false)};var failure by remember{mutableStateOf<String?>(null)}
    fun fetch(forId:String?=null){
        if(busy)return
        busy=true;selected=null
        scope.launch{
            val result=reader.readUpdateManaged(kind,after,revision)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            result.onSuccess{page->value=page;failure=null
                if(forId!=null){selected=page.items.firstOrNull{it.authorId==forId};if(selected==null)failure="That entry is no longer on this page."}
            }.onFailure{value=null;failure="This list is unavailable or has changed. Open its first page to check again."}
        }
    }
    fun remove(){
        val page=value?:return;val entry=selected?:return
        if(busy)return
        selected=null;busy=true;lock(true);touched()
        scope.launch{
            val r=reader.removeUpdateManaged(kind,page,entry)
            if(reader.attachmentSessionKey()==null)return@launch
            lock(false);busy=false;value=null
            restart(r.fold({if(kind==UpdateRelationKind.Following)"No longer in Following." else "No longer on your Updates mute list."},
                {"Removal wasn’t confirmed. The list has been reloaded; nothing will be retried automatically."}))
        }
    }
    LaunchedEffect(reader,kind,after,revision){fetch();while(true){delay(30_000);if(selected==null)fetch()}}
    Column(Modifier.fillMaxSize().padding(16.dp)){
        Text("Following and muted accounts",style=MaterialTheme.typography.titleLarge)
        ManagedRelationTabs(kind, busy, onKind)
        Text(if(kind==UpdateRelationKind.Following)"People you follow in Updates. This is separate from your connections." else "Accounts you muted in Updates. Your blocks are separate.",style=MaterialTheme.typography.bodySmall)
        notice?.let{Text(it,style=MaterialTheme.typography.bodySmall)};failure?.let{Text(it)}
        if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
        value?.let{if(it.items.isEmpty())Text("No accounts on this page.")}
        LazyColumn(Modifier.weight(1f)){items(value?.items.orEmpty(),key={it.authorId}){entry->
            val label=entry.profile?.let{it.name.ifBlank{it.username.orEmpty().ifBlank{"Updates account"}}} ?: "Unavailable account"
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween){
                Text(label,modifier=Modifier.weight(1f).padding(vertical=12.dp))
                TextButton(enabled=!busy,onClick={fetch(entry.authorId)}){Text(if(kind==UpdateRelationKind.Following)"Unfollow" else "Unmute")}
            };HorizontalDivider()
        }}
        Row{TextButton(enabled=!busy,onClick=close){Text("Done")};TextButton(enabled=!busy,onClick={restart(null)}){Text("First page")}}
        Row{if(after!=null)TextButton(enabled=!busy,onClick=newer){Text("Previous")};value?.let{v->v.nextAfter?.let{next->TextButton(enabled=!busy,onClick={older(next,v.revision)}){Text("Next")}}}}
    }
    selected?.let{entry->val label=entry.profile?.let{it.name.ifBlank{it.username.orEmpty().ifBlank{"this account"}}} ?: "this unavailable account"
        AlertDialog(onDismissRequest={selected=null},title={Text(if(kind==UpdateRelationKind.Following)"Unfollow "+label+"?" else "Unmute "+label+"?")},
            text={Text(if(kind==UpdateRelationKind.Following)"This only removes this entry from your Updates follows." else "Their eligible updates may appear again. Blocks and private audiences still apply.")},
            dismissButton={TextButton(onClick={selected=null}){Text("Cancel")}},confirmButton={TextButton(enabled=!busy,onClick={remove()}){Text(if(kind==UpdateRelationKind.Following)"Unfollow in Updates" else "Unmute in Updates")}})
    }
}

/** The visible list is selected, not unavailable; busy alone disables interaction. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ManagedRelationTabs(
    kind: UpdateRelationKind,
    busy: Boolean,
    onKind: (UpdateRelationKind) -> Unit,
) {
    val colors = MaterialTheme.colorScheme
    val highContrast = app.pulse.ui.LocalPulseHighContrast.current
    val shape = RoundedCornerShape(24.dp)
    FlowRow(
        Modifier.fillMaxWidth().selectableGroup(),
        horizontalArrangement = Arrangement.spacedBy(6.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        UpdateRelationKind.entries.forEach { tab ->
            val active = kind == tab
            val highlighted = active && !highContrast
            Box(
                Modifier.defaultMinSize(minWidth = 48.dp, minHeight = 48.dp)
                    .clip(shape)
                    .background(if (highlighted) colors.secondaryContainer else Color.Transparent)
                    .then(if (active && highContrast) Modifier.border(1.dp, colors.outline, shape) else Modifier)
                    .selectable(selected = active, enabled = !busy, role = Role.Tab) {
                        if (!busy && !active) onKind(tab)
                    }
                    .padding(horizontal = 12.dp, vertical = 8.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    if (tab == UpdateRelationKind.Following) "Following" else "Muted",
                    color = if (highlighted) colors.onSecondaryContainer else colors.onSurface,
                    fontWeight = if (active) FontWeight.SemiBold else FontWeight.Medium,
                    style = MaterialTheme.typography.labelLarge,
                )
            }
        }
    }
}
