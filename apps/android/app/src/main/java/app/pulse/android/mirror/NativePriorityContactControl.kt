package app.pulse.android.mirror

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.material3.TextButton
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.size
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseEvent
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.NativePriorityContact
import app.pulse.protocol.NativePriorityList
import app.pulse.protocol.NativePriorityListEntry
import app.pulse.protocol.PriorityRecoveryIntent
import app.pulse.protocol.PriorityRecoveryOutcome
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.filter
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.merge

private const val PRIORITY_REVIEW_MS = 22_000L
private fun priorityElapsed() = android.os.SystemClock.elapsedRealtime()

@Composable
private fun PriorityRecovery(
    bound:PulseRepository, active:Boolean, peer:String?, revision:Long, onReload:()->Unit, onPending:(Boolean)->Unit,
) {
    var pending by remember(bound,peer){mutableStateOf<PriorityRecoveryIntent?>(null)}
    var message by remember(bound,peer){mutableStateOf<String?>(null)}
    var running by remember(bound,peer){mutableStateOf(false)}
    val scope=rememberCoroutineScope()
    val allowed by rememberUpdatedState(active)
    val reload by rememberUpdatedState(onReload)
    val reportPending by rememberUpdatedState(onPending)
    suspend fun resolve(intent:PriorityRecoveryIntent,retry:Boolean,cancel:Boolean) {
        val outcome=bound.resolvePriorityRecovery(intent,retry,cancel){allowed}.getOrNull()
        currentCoroutineContext().ensureActive()
        if(!allowed)return
        message=when(outcome){
            PriorityRecoveryOutcome.APPLIED -> if(intent.cancelRequested||cancel)"The change had already been applied." else "Priority Contacts change confirmed."
            PriorityRecoveryOutcome.CANCELLED -> "Pending Priority Contacts change cancelled."
            PriorityRecoveryOutcome.SUPERSEDED -> "This contact changed. Review the current setting."
            PriorityRecoveryOutcome.PENDING -> "The earlier change hasn’t been confirmed."
            null -> "Couldn’t check the earlier change."
        }
        if(outcome!=null&&outcome!=PriorityRecoveryOutcome.PENDING)reload()
    }
    suspend fun load(){
        val saved=bound.pendingPriorityRecovery()
        currentCoroutineContext().ensureActive()
        if(!allowed)return
        pending=saved.getOrNull()?.takeIf{peer==null||it.peer==peer}
        reportPending(saved.isFailure||saved.getOrNull()!=null)
        if(saved.isFailure)message="Couldn’t read Priority Contacts recovery."
        else if(saved.getOrNull()!=null&&pending==null)message="Check the earlier change in Priority Contacts settings."
    }
    LaunchedEffect(bound,active,peer,revision){
        if(!active){pending=null;message=null;running=false;reportPending(false);return@LaunchedEffect}
        running=true
        try{load();pending?.let{resolve(it,false,false);load()}}finally{running=false}
    }
    fun request(retry:Boolean,cancel:Boolean) {
        val intent=pending ?: return
        if(!allowed||running)return
        running=true
        scope.launch{try{resolve(intent,retry,cancel);load()}finally{running=false}}
    }
    if(active){
        message?.let{Text(it,style=MaterialTheme.typography.bodySmall)}
        pending?.let{choice->
            TextButton(onClick={request(false,false)},enabled=!running){Text("Check earlier change")}
            if(choice.cancelRequested){
                TextButton(onClick={request(true,false)},enabled=!running){Text("Retry cancellation")}
            }else{
                TextButton(onClick={request(true,false)},enabled=!running){Text("Retry same choice")}
                TextButton(onClick={request(false,true)},enabled=!running){Text("Cancel pending change")}
            }
        }
    }
}

@Composable
internal fun NativePriorityContactControl(repository: PulseRepository, owner: String, peer: String) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, owner, epoch) { repository.boundPriorityContacts() } ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    var receipt by remember(bound, peer, epoch) { mutableStateOf<NativePriorityContact?>(null) }
    var receiptDeadline by remember(bound, peer, epoch) { mutableLongStateOf(0L) }
    var recoveryPending by remember(bound,peer,epoch){mutableStateOf(false)}
    var recoveryRevision by remember(bound,peer,epoch){mutableLongStateOf(0L)}
    var profileRefresh by remember(bound,peer,epoch){mutableLongStateOf(0L)}
    var error by remember(bound, peer, epoch) { mutableStateOf(false) }
    var job by remember(bound, peer, epoch) { mutableStateOf<Job?>(null) }
    var generation by remember(bound, peer, epoch) { mutableLongStateOf(0L) }
    var foreground by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    fun owns() = epoch != null && repository.attachmentSessionKey() == epoch && bound.attachmentSessionKey() == epoch && bound.viewerId == owner

    fun adopt(next: NativePriorityContact?, started: Long) {
        val deadline = started + PRIORITY_REVIEW_MS
        receipt = next?.takeIf { deadline > priorityElapsed() }
        receiptDeadline = if (receipt == null) 0L else deadline
    }
    LaunchedEffect(bound, peer, epoch, receiptDeadline) {
        val deadline = receiptDeadline
        if (deadline == 0L) return@LaunchedEffect
        delay((deadline - priorityElapsed()).coerceAtLeast(0L))
        if (receiptDeadline == deadline) { receipt = null; receiptDeadline = 0L }
    }
    LaunchedEffect(bound, peer, epoch, foreground,profileRefresh) {
        while (owns() && foreground) {
            if (job == null && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                val ticket = generation
                val started = priorityElapsed()
                val next = bound.nativePriorityContact(peer).getOrNull()
                currentCoroutineContext().ensureActive()
                if (owns() && foreground && ticket == generation && job == null) adopt(next, started)
            }
            delay(15_000)
        }
    }
    DisposableEffect(bound, peer, epoch, lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_STOP) {
                foreground = false
                generation++
                job?.cancel()
                job = null
                receipt = null; receiptDeadline = 0L
                error = false
            } else if (event == Lifecycle.Event.ON_RESUME) {
                foreground = true
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); job?.cancel() }
    }
    PriorityRecovery(bound,foreground&&owns(),peer,recoveryRevision,{profileRefresh++},{recoveryPending=it})
    val state = receipt?.takeIf { owns() && foreground && receiptDeadline > priorityElapsed() && it.eligible && it.userId == owner && it.peerId == peer } ?: return
    Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text("Priority contact", color = MirrorArt.Text, style = MaterialTheme.typography.titleSmall)
            Text("Direct alerts can come through Quiet Hours. Chat mute and Do Not Disturb still apply.",
                color = MirrorArt.TextSoft, style = MaterialTheme.typography.bodySmall)
            if (state.connectionRevision == null) Text("This server can show priority settings but cannot change them.",
                color = MirrorArt.TextSoft, style = MaterialTheme.typography.bodySmall)
            if (error) Text("The priority setting wasn’t confirmed.", color = MaterialTheme.colorScheme.error)
        }
        val canChange = job == null && !recoveryPending && state.connectionRevision != null
        val change: (Boolean) -> Unit = change@ { enabled ->
                val connectionRevision = state.connectionRevision ?: return@change
                if (owns() && receiptDeadline > priorityElapsed() && receipt == state && enabled != state.enabled && job == null && !recoveryPending &&
                    lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                    generation++
                    val ticket = generation
                    error = false
                    job = scope.launch {
                        try {
                            if (!owns() || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@launch
                            val started = priorityElapsed()
                            val accepted = bound.setNativePriorityContact(peer, enabled, state.revision, connectionRevision, state.priorityOperationVersion==1,state.priorityRecoveryVersion==1){
                                owns()&&ticket==generation&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
                            }.getOrThrow()
                            if (owns() && ticket == generation) adopt(accepted, started)
                        } catch (cancelled: CancellationException) {
                            throw cancelled
                        } catch (_: Exception) {
                            if (owns() && ticket == generation) {
                                error = true
                                val started = priorityElapsed()
                                val fresh = bound.nativePriorityContact(peer).getOrNull()
                                if (owns() && ticket == generation) adopt(fresh, started)
                            }
                        } finally {
                            if (owns() && ticket == generation) { job=null;recoveryRevision++ }
                        }
                    }
                }
        }
        Box(Modifier.heightIn(min = 48.dp).widthIn(min = 48.dp)
            .toggleable(value = state.enabled, enabled = canChange, role = Role.Switch, onValueChange = change)
            .semantics { contentDescription = "Priority contact" }, contentAlignment = Alignment.Center) {
            app.pulse.ui.SettingsJewelSwitch(state.enabled, canChange, BotanicalChrome.accent, BotanicalChrome.field,
                MirrorArt.Text, BotanicalChrome.control(MirrorArt.Hairline, 0x3EC9A6BF, 0x43AAC8BE))
        }
    }
}

@Composable
internal fun NativePriorityContactsPanel(repository:PulseRepository,owner:String,modifier:Modifier=Modifier){
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,owner,epoch){repository.boundPriorityContacts()} ?: return
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    key(bound,owner,epoch){
        val scope=rememberCoroutineScope()
        var expanded by remember{mutableStateOf(false)}
        var adding by remember{mutableStateOf(false)}
        var searchDraft by remember{mutableStateOf("")}
        var search by remember{mutableStateOf("")}
        var page by remember{mutableStateOf<NativePriorityList?>(null)}
        var previousCursors by remember { mutableStateOf(emptyList<String>()) }
        var requestedCursor by remember { mutableStateOf("") }
        var confirmation by remember { mutableStateOf<String?>(null) }
        var pageDeadline by remember{mutableLongStateOf(0L)}
        var recoveryRevision by remember{mutableLongStateOf(0L)}
        var recoveryPending by remember{mutableStateOf(false)}
        var busy by remember{mutableStateOf(false)}
        var error by remember{mutableStateOf<String?>(null)}
        var reviewed by remember{mutableStateOf<NativePriorityListEntry?>(null)}
        var foreground by remember{mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))}
        var visibility by remember{mutableLongStateOf(0)}
        var pageRequest by remember{mutableLongStateOf(0)}
        DisposableEffect(lifecycle){
            val observer=LifecycleEventObserver{_,event->
                if(event==Lifecycle.Event.ON_PAUSE||event==Lifecycle.Event.ON_STOP){
                    foreground=false;visibility++;page=null;pageDeadline=0L;reviewed=null;error=null
                    search="";searchDraft="";previousCursors=emptyList();requestedCursor="";confirmation=null
                }else if(event==Lifecycle.Event.ON_RESUME){foreground=true}
            }
            lifecycle.addObserver(observer)
            onDispose{lifecycle.removeObserver(observer)}
        }
        fun owns()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.attachmentSessionKey()==epoch&&bound.viewerId==owner
        fun active()=owns()&&expanded&&foreground&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        fun freshPage()=page?.takeIf{active()&&pageDeadline>priorityElapsed()&&it.search.orEmpty()==search}
        fun adoptPage(next:NativePriorityList,started:Long){
            val deadline=started+PRIORITY_REVIEW_MS
            if(deadline>priorityElapsed()){page=next;pageDeadline=deadline;error=null}
            else {page=null;pageDeadline=0L;reviewed=null;error="Refresh priority contacts before continuing."}
        }
        LaunchedEffect(pageDeadline){
            val deadline=pageDeadline
            if(deadline==0L)return@LaunchedEffect
            delay((deadline-priorityElapsed()).coerceAtLeast(0L))
            if(pageDeadline==deadline&&active()){
                page=null;pageDeadline=0L;reviewed=null
                error="Refresh priority contacts before continuing."
            }
        }
        suspend fun fetch(after:String?,ticket:Long){
            val available=adding
            val requested=search
            val started=priorityElapsed()
            val result=bound.nativePriorityContacts(after,available,requested)
            currentCoroutineContext().ensureActive()
            if(active()&&visibility==ticket&&adding==available&&search==requested){
                result.onSuccess{adoptPage(it,started)}.onFailure{page=null;pageDeadline=0L;error="Couldn’t load priority contacts."}
            }
        }
        fun load(after: String?, previous: List<String> = emptyList(), keepConfirmation: Boolean = false) {
            if (!active() || busy) return
            val cursor = after.orEmpty()
            requestedCursor = cursor
            previousCursors = previous
            if (!keepConfirmation) confirmation = null
            pageRequest++;busy=true;error=null;page=null;pageDeadline=0L;reviewed=null
            val ticket=visibility
            scope.launch { try { fetch(cursor.ifEmpty { null }, ticket) } finally { busy=false } }
        }
        fun submitSearch(value:String){
            if(!active()||busy)return
            search=value.trim()
            searchDraft=search
            visibility++
            load(null)
        }
        fun apply(entry:NativePriorityListEntry){
            val enabled=adding
            val connectionRevision=entry.connectionRevision ?: return
            val shown=freshPage() ?: return
            if(!active()||busy||recoveryPending||searchDraft.trim()!=search||!shown.entries.contains(entry))return
            val modern=shown.priorityOperationVersion==1
            pageRequest++;busy=true;error=null;reviewed=null;page=null;pageDeadline=0L
            confirmation=null;requestedCursor="";previousCursors=emptyList()
            val ticket=visibility
            scope.launch{
                try{
                    if(!active()||visibility!=ticket)return@launch
                    val result=bound.setNativePriorityContact(entry.peerId,enabled,entry.revision,connectionRevision,modern,shown.priorityRecoveryVersion==1){active()&&visibility==ticket}
                    currentCoroutineContext().ensureActive()
                    if(active()&&visibility==ticket){
                        val confirmed = result.isSuccess
                        if (confirmed) confirmation = if (enabled) "Priority contact added." else "Priority contact removed."
                        fetch(null,ticket)
                        if (active() && visibility == ticket) {
                            error = when {
                                !confirmed && freshPage() != null -> "The change wasn’t confirmed. Review the current list."
                                !confirmed -> "The change wasn’t confirmed. Refresh before trying again."
                                freshPage() == null -> "Couldn’t reload the list. Refresh contacts."
                                else -> null
                            }
                        }
                    }
                }finally{busy=false;recoveryRevision++}
            }
        }
        LaunchedEffect(expanded,foreground,busy,adding){
            if(active()&&!busy&&page==null&&error==null)load(null)
        }
        LaunchedEffect(expanded,foreground,adding) {
            if (!active()) return@LaunchedEffect
            // Re-use account invalidation, without moving the selection or
            // clearing a visible page for unrelated events.
            val heartbeat=flow { while(true){ delay(15_000);emit(Unit) } }
            merge(heartbeat,bound.events().filter { it == PulseEvent.PrivateFeedsChanged }.map { Unit }).conflate().collect {
                delay(2_000)
                if (!active() || busy) return@collect
                val shown = freshPage() ?: return@collect
                val ticket = visibility
                val request = pageRequest
                val available = adding
                val requested=search
                val started=priorityElapsed()
                val refreshed = bound.nativePriorityContacts(shown.after.ifEmpty { null }, available,requested).getOrNull()
                currentCoroutineContext().ensureActive()
                if (refreshed == null || !active() || busy || visibility != ticket ||
                    request != pageRequest || adding != available || search!=requested || (page != null && page !== shown)) return@collect
                adoptPage(refreshed,started)
                if (reviewed?.let { it !in refreshed.entries } == true) {
                    reviewed = null
                    error = "This contact changed. Review the updated list."
                }
            }
        }
        if(owns())Column(modifier.fillMaxWidth()){
            Text("Manage which contacts can reach you during Quiet Hours. Chat mute and Do Not Disturb still apply.",
                color=MirrorArt.TextSoft,style=MaterialTheme.typography.bodySmall)
            TextButton(enabled=!busy,onClick={
                expanded=!expanded;visibility++
                if(!expanded){adding=false;page=null;pageDeadline=0L;error=null;reviewed=null;search="";searchDraft=""
                    previousCursors=emptyList();requestedCursor="";confirmation=null}
            }){Text(if(expanded)"Hide priority contacts" else "Manage priority contacts")}
            if(expanded&&foreground){
                PriorityRecovery(bound,active(),null,recoveryRevision,{load(null)},{recoveryPending=it})
                TextButton(enabled=!busy,onClick={
                    adding=!adding;searchDraft=search;visibility++;page=null;pageDeadline=0L;reviewed=null;error=null
                    previousCursors=emptyList();requestedCursor="";confirmation=null
                }){Text(if(adding)"Back to priority contacts" else "Add a priority contact")}
                val queryChanged=searchDraft.trim()!=search
                OutlinedTextField(value=searchDraft,onValueChange={value->
                    val safe=value.filterNot{it.isISOControl()}
                    searchDraft=safe.substring(0,safe.offsetByCodePoints(0,safe.codePointCount(0,safe.length).coerceAtMost(64)))
                    reviewed=null
                },modifier=Modifier.fillMaxWidth(),enabled=!busy,singleLine=true,label={Text("Name or @username")},
                    keyboardOptions=KeyboardOptions(imeAction=ImeAction.Search),
                    keyboardActions=KeyboardActions(onSearch={if(queryChanged)submitSearch(searchDraft)}))
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    TextButton(enabled=!busy&&queryChanged,onClick={submitSearch(searchDraft)}){Text("Search")}
                    if(search.isNotEmpty()||searchDraft.isNotEmpty())TextButton(enabled=!busy,onClick={submitSearch("")}){Text("Clear search")}
                }
                if(search.isNotEmpty())Text("Results for “$search”",color=MirrorArt.TextSoft,style=MaterialTheme.typography.bodySmall)
                if(busy)Text("Updating priority contacts…",color=MirrorArt.TextSoft)
                confirmation?.let { receipt ->
                    Row(Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                        horizontalArrangement = Arrangement.spacedBy(7.dp), verticalAlignment = Alignment.CenterVertically) {
                        MirrorLucideIcon("LCheck", tint = BotanicalChrome.accent, modifier = Modifier.size(14.dp))
                        Text(receipt, color = MirrorArt.Text, style = MaterialTheme.typography.bodySmall)
                    }
                }
                error?.let{Text(it,color=MaterialTheme.colorScheme.error)}
                freshPage()?.let{snapshot->
                    if(snapshot.entries.isEmpty())Text(
                        if(snapshot.after.isNotEmpty())"No more contacts."
                        else if(search.isNotEmpty())"No matching contacts."
                        else if(adding)"No other eligible contacts." else "No priority contacts.",
                        color=MirrorArt.TextSoft)
                    snapshot.entries.forEach{entry->
                        val label=entry.name.ifBlank{entry.username.takeIf{it.isNotBlank()}?.let{"@$it"}?:"Contact"}
                        TextButton(enabled=!busy&&!queryChanged&&!recoveryPending&&entry.connectionRevision!=null,onClick={if(freshPage()?.entries?.contains(entry)==true)reviewed=entry}){Text(if(adding)"Add $label" else "Remove $label")}
                    }
                    snapshot.next?.let { next ->
                        TextButton(enabled = !busy && !queryChanged, onClick = {
                            val current = freshPage()
                            if (current?.next == next) load(next, (previousCursors + current.after).takeLast(32))
                        }) { Text("Next contacts") }
                    }
                }
                previousCursors.lastOrNull()?.let { previous ->
                    TextButton(enabled = !busy && !queryChanged, onClick = {
                        load(previous, previousCursors.dropLast(1))
                    }) { Text("Previous contacts") }
                }
                if (!busy && !queryChanged) TextButton(onClick = {
                    load(requestedCursor, previousCursors, keepConfirmation = true)
                }) { Text("Refresh contacts") }
            }
        }
        reviewed?.takeIf{freshPage()?.entries?.contains(it)==true}?.let{entry->
            val label=entry.name.ifBlank{entry.username.takeIf{it.isNotBlank()}?.let{"@$it"}?:"Contact"}
            AlertDialog(onDismissRequest={reviewed=null},title={Text(if(adding)"Add priority contact?" else "Remove priority contact?")},
                text={Text(if(adding)"Direct alerts from $label can come through Quiet Hours."
                    else "$label can still message you. Quiet Hours will apply normally.")},
                dismissButton={TextButton(onClick={reviewed=null}){Text("Cancel")}},
                confirmButton={TextButton(onClick={apply(entry)}){Text(if(adding)"Add" else "Remove")}})
        }
    }
}
