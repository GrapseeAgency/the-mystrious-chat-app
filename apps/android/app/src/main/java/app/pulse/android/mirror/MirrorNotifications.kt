package app.pulse.android.mirror

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.ui.unit.Dp
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.Conversation
import app.pulse.domain.repository.PulseRepository
import app.pulse.domain.repository.PulseEvent
import app.pulse.protocol.AnuxeveConnectionsDto
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.filter
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.merge
import kotlinx.coroutines.flow.takeWhile

@Composable
internal fun ConnectionRecoveryControls(bound:PulseRepository,peer:String?,active:Boolean,revision:Long,onOpenProfile:((String)->Unit)?=null,onResolved:()->Unit){
    var pending by remember(bound,peer){mutableStateOf<app.pulse.protocol.ConnectionRecoveryIntent?>(null)}
    var message by remember(bound,peer){mutableStateOf<String?>(null)}
    var working by remember(bound,peer){mutableStateOf(false)}
    var verifiedPeer by remember(bound,peer){mutableStateOf<String?>(null)}
    var nextChoice by remember(bound,peer){mutableStateOf<app.pulse.protocol.ConnectionRecoveryIntent?>(null)}
    val scope=rememberCoroutineScope()
    val canWork by rememberUpdatedState(active)
    val notify by rememberUpdatedState(onResolved)
    suspend fun load(){
        val result=bound.pendingConnectionRecovery(peer)
        currentCoroutineContext().ensureActive()
        val hasSelection=pending
        if(canWork){
            pending=result.getOrNull()?.takeIf{hasSelection==null||it.peer==hasSelection.peer}
                ?:hasSelection?.let{bound.pendingConnectionRecovery(it.peer).getOrNull()}
                ?:result.getOrNull()
            if(result.isFailure)message="Couldn’t recover the earlier request."
            nextChoice=if(peer==null)pending?.let{bound.pendingConnectionRecovery(afterPeer=it.peer).getOrNull()} else null
        }
    }
    suspend fun resolve(choice:app.pulse.protocol.ConnectionRecoveryIntent,retry:Boolean,cancel:Boolean){
        val result=bound.resolveConnectionRecovery(choice,retry,cancel){canWork}.getOrNull()
        currentCoroutineContext().ensureActive()
        if(!canWork)return
        verifiedPeer=if(result==app.pulse.protocol.ConnectionRecoveryOutcome.PENDING)choice.peer else null
        message=when(result){
            app.pulse.protocol.ConnectionRecoveryOutcome.APPLIED -> if(choice.cancelRequested||cancel)
                "The connection change had already been applied." else "Earlier connection change confirmed."
            app.pulse.protocol.ConnectionRecoveryOutcome.CANCELLED -> "Pending connection change cancelled."
            app.pulse.protocol.ConnectionRecoveryOutcome.SUPERSEDED -> "The connection changed. Review its current state."
            app.pulse.protocol.ConnectionRecoveryOutcome.PENDING -> "The earlier change hasn’t been confirmed."
            null -> "Couldn’t confirm the earlier change."
        }
        if(result!=null&&result!=app.pulse.protocol.ConnectionRecoveryOutcome.PENDING)notify()
        load()
    }
    LaunchedEffect(bound,peer,active,revision){
        if(!active){pending=null;message=null;verifiedPeer=null;nextChoice=null;working=false;return@LaunchedEffect}
        working=true
        try{load();pending?.let{resolve(it,false,false)}}finally{working=false}
    }
    fun request(retry:Boolean,cancel:Boolean){
        val choice=pending?:return
        if(working||!canWork)return
        working=true
        scope.launch{try{resolve(choice,retry,cancel)}finally{working=false}}
    }
    if(active){
        message?.let{Text(it,style=MaterialTheme.typography.bodySmall)}
        pending?.let{choice->
            TextButton(onClick={request(false,false)},enabled=!working){Text("Check earlier change")}
            if(peer!=null){
                if(choice.cancelRequested){TextButton(onClick={request(true,false)},enabled=!working){Text("Retry cancellation")}}
                else{
                    TextButton(onClick={request(true,false)},enabled=!working){Text("Retry same choice")}
                    TextButton(onClick={request(false,true)},enabled=!working){Text("Cancel pending change")}
                }
            }else{
                if(onOpenProfile!=null&&verifiedPeer==choice.peer){
                    TextButton(onClick={if(canWork)onOpenProfile(choice.peer)},enabled=!working){Text("Review on their profile")}
                }
                nextChoice?.let{next->
                    TextButton(onClick={
                        if(canWork&&!working){
                            pending=next;verifiedPeer=null;message=null;working=true
                            scope.launch{try{resolve(next,false,false)}finally{working=false}}
                        }
                    },enabled=!working){Text("Next pending change")}
                }
            }
        }
    }
}

private data class AcceptedInboxPair(
    val peer: String, val revision: Long, val kind: String?, val operation: String?, val received: Long,
) {
    fun stillCurrent(owner: String, pair: app.pulse.protocol.AnuxevePairDto?): Boolean =
        pair != null && pair.ownerId == owner && pair.peerId == peer && pair.revision == revision &&
            pair.state == "connected" && pair.signalKind == kind
}
private data class InboxConfirmation(val text: String, val accepted: AcceptedInboxPair? = null)

@Composable
@OptIn(ExperimentalLayoutApi::class)
internal fun MirrorNotifications(repository:PulseRepository,owner:String,conversations:List<Conversation>,
    inboxConfirmed:Boolean?,retryInbox:()->Unit,onOpenRoom:(String)->Unit,onOpenProfile:(String)->Unit,dockFootprint:Dp?=null){
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
    var page by remember(bound,epoch){mutableStateOf<AnuxeveConnectionsDto?>(null)}
    var after by remember(bound,epoch){mutableStateOf("")}
    var outgoing by remember(bound,epoch){mutableStateOf(false)}
    var loading by remember(bound,epoch){mutableStateOf(true)}
    var error by remember(bound,epoch){mutableStateOf<String?>(null)}
    var actionError by remember(bound,epoch){mutableStateOf<Pair<String,String>?>(null)}
    var confirmed by remember(bound,epoch){mutableStateOf<InboxConfirmation?>(null)}
    var inspect by remember(bound,epoch){mutableStateOf<Any?>(null)}
    var inspectInfo by remember(confirmed){mutableStateOf<String?>(null)}
    val noticeWindow=androidx.compose.ui.platform.LocalWindowInfo.current
    var pending by remember(bound,epoch){mutableStateOf<Pair<String,String>?>(null)}
    val busy = pending != null
    var retry by remember(bound,epoch){mutableStateOf(0)}
    var recoveryRevision by remember(bound,epoch){mutableLongStateOf(0L)}
    val scope=rememberCoroutineScope()
    val lifecycleOwner=androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycle by lifecycleOwner.currentStateFlow.collectAsState()
    var foregroundStamp by remember(bound,epoch) { mutableLongStateOf(0L) }
    androidx.compose.runtime.DisposableEffect(lifecycleOwner,bound,epoch) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                foregroundStamp++
                confirmed = null
                actionError = null
                page = null
                loading = true
            }
        }
        lifecycleOwner.addObserver(observer)
        onDispose { lifecycleOwner.removeObserver(observer) }
    }
    fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
    LaunchedEffect(noticeWindow.isWindowFocused){
        if (!noticeWindow.isWindowFocused) { foregroundStamp++; inspect=null; confirmed=null }
    }
    fun inspectAccepted(notice: InboxConfirmation) {
        val accepted = notice.accepted ?: return
        val stamp = foregroundStamp
        fun here() = current() && confirmed === notice && stamp == foregroundStamp && noticeWindow.isWindowFocused &&
            lifecycleOwner.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
        if (inspect != null || busy || !here()) return
        val ticket = Any()
        inspect = ticket; inspectInfo = null
        scope.launch {
            try {
                val pair = bound.anuxevePair(accepted.peer)
                currentCoroutineContext().ensureActive()
                if (inspect !== ticket || !here()) return@launch
                pair.fold(
                    { result -> if (accepted.stillCurrent(owner,result)) onOpenProfile(accepted.peer)
                        else inspectInfo = "This connection has changed. Open Contacts for its current status." },
                    { inspectInfo = "Couldn’t confirm this connection. Try again." }
                )
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (inspect === ticket && here()) inspectInfo = "Couldn’t confirm this connection. Try again." }
            finally { if (inspect === ticket) inspect = null }
        }
    }

    LaunchedEffect(bound,epoch,after,retry,busy,lifecycle,outgoing){
        if(busy || lifecycle != androidx.lifecycle.Lifecycle.State.RESUMED)return@LaunchedEffect
        val cursor = after
        val sent = outgoing
        val stamp = foregroundStamp
        bound.connectionRefreshes().takeWhile { current() && cursor == after && sent == outgoing }.collect {
            val result = if (sent) bound.anuxeveOutgoingSparks(cursor) else bound.anuxeveIncomingSparks(cursor)
            currentCoroutineContext().ensureActive()
            if (!current() || cursor != after || sent != outgoing || pending != null || stamp != foregroundStamp ||
                !lifecycleOwner.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) return@collect
            result.fold(onSuccess={page=it;error=null},onFailure={error="Could not refresh connection requests."})
            loading=false
            delay(1500)
        }
    }
    val unread = conversations.filter { !it.isSelf && (it.unreadCount > 0 || it.myManualUnread) }
    val accent = BotanicalChrome.accent
    val supporting = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)
    val base = app.pulse.ui.seasonalModalBase(SubPageInk.Page)
    LazyColumn(
        Modifier.fillMaxSize()
            .then(botanicalSurface(app.pulse.ui.LocalPulseUiTheme.current, Modifier.background(base)))
            .shellDestinationViewport(dockFootprint).nativePhoneStage(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 20.dp, bottom = 12.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            Text("Notifications", style = authoredChromeTextStyle(MaterialTheme.typography.headlineMedium),
                softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis, color = BotanicalChrome.text)
            Text("Unread conversations and pending requests", color = supporting)
        }
        item {
            Text("Spark and Flare requests", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text)
            ConnectionRecoveryControls(bound,null,current()&&lifecycle==androidx.lifecycle.Lifecycle.State.RESUMED&&!busy,
                recoveryRevision,onOpenProfile){retry++}
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f))) {
                listOf(false to "Received", true to "Sent").forEach { (sent, title) ->
                    FilterChip(
                        selected = outgoing == sent,
                        enabled = !busy,
                        onClick = {
                            if (outgoing != sent) {
                                page = null; after = ""; loading = true; error = null
                                actionError = null; confirmed = null; outgoing = sent
                            }
                        },
                        label = { Text(title, style = authoredChromeTextStyle(MaterialTheme.typography.labelLarge),
                            softWrap = false, maxLines = 1) },
                        colors = profileBotanicalChipColors(),
                    )
                }
            }
        }
        confirmed?.let { notice ->
            item(key="confirmed-request") { NotificationCard {
                Row(Modifier.semantics(mergeDescendants=true) { liveRegion=LiveRegionMode.Polite },
                    verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    notice.accepted?.let { pair -> ConnectionSignalMark(pair.kind,"connected",accent,
                        Modifier.size(24.dp), receiptCue=pair.operation,receiptAtUptimeMs=pair.received) }
                    Text(notice.text,color=accent)
                }
                if (notice.accepted != null) {
                    TextButton(onClick={inspectAccepted(notice)},enabled=inspect==null&&!busy) {
                        Text(if(inspect==null) "View connection" else "Checking connection…")
                    }
                    inspectInfo?.let { Text(it,color=supporting,modifier=Modifier.semantics { liveRegion=LiveRegionMode.Polite }) }
                }
            } }
        }
        actionError?.let { (peer, message) ->
            if (page?.connections?.none { it.peerId == peer } != false) {
                item { NotificationCard { Text(message, color = SubPageInk.Rose400) } }
            }
        }
        if (loading) item {
            NotificationCard {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(modifier = Modifier.size(18.dp), color = accent, strokeWidth = 2.dp)
                    Text("Loading connection requests…", color = supporting)
                }
            }
        }
        if (error != null) item {
            NotificationCard {
                Text(error.orEmpty(), color = supporting)
                TextButton(onClick = { retry++ }) { Text("Retry connection requests", color = accent) }
            }
        }
        if (!loading && error == null && page?.connections.isNullOrEmpty()) item {
            NotificationCard {
                Text(if (page == null) "Connection requests are unavailable on this server." else if (outgoing) "No sent requests awaiting a response on this page." else "No received requests on this page.", color = supporting)
            }
        }
        items(page?.connections.orEmpty(), key = { "spark:" + it.peerId }) { entry ->
            NotificationCard {
                TextButton(onClick = { if (current()) onOpenProfile(entry.peerId) }) {
                    Text(entry.name, color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
                }
                entry.username?.let { Text("@$it", color = supporting) }
                if (outgoing) Text("${connectionSignalName(entry.signalKind)} sent · Waiting for a response", color = supporting)
                else Text("${connectionSignalName(entry.signalKind)} received", color = supporting)
                actionError?.takeIf { it.first == entry.peerId }?.let { Text(it.second, color = SubPageInk.Rose400) }
                val stack = androidx.compose.ui.platform.LocalDensity.current.fontScale >= 1.3f
                val actions: @Composable () -> Unit = {
                    val choices = if (outgoing) listOf("cancel" to "Withdraw ${connectionSignalName(entry.signalKind)}")
                        else listOf("accept" to "Accept ${connectionSignalName(entry.signalKind)}", "decline" to "Decline")
                    choices.forEach { (action, label) ->
                        val sending = pending == (entry.peerId to action)
                        val accept = action == "accept"
                        val foreground = if (accept) accent else SubPageInk.Rose400
                        OutlinedButton(
                            enabled = !busy && error == null,
                            modifier = Modifier.heightIn(min = 48.dp),
                            colors = ButtonDefaults.outlinedButtonColors(contentColor = foreground),
                            border = BorderStroke(1.dp, if (sending) foreground else BotanicalChrome.border),
                            onClick = {
                                if (!current() || pending != null || error != null ||
                                    !lifecycleOwner.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) ||
                                    page?.connections?.none { it.peerId==entry.peerId && it.revision==entry.revision } != false) return@OutlinedButton
                                val reviewedCursor=after
                                val reviewedSent=outgoing
                                val stamp=foregroundStamp
                                val modern=page?.connectionOperationVersion==1
                                fun ownsReview() = current() && after==reviewedCursor && outgoing==reviewedSent &&
                                    stamp==foregroundStamp && noticeWindow.isWindowFocused &&
                                    lifecycleOwner.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
                                pending = entry.peerId to action
                                actionError = null
                                confirmed = null
                                scope.launch {
                                    try {
                                        if(!ownsReview()||
                                            page?.connections?.none{it.peerId==entry.peerId&&it.revision==entry.revision} != false)return@launch
                                        val result = bound.anuxeveChange(entry.peerId, action, entry.revision, modern, ::ownsReview)
                                        currentCoroutineContext().ensureActive()
                                        if (!ownsReview()) return@launch
                                        result.fold(
                                            onSuccess = { receipt ->
                                                val signal = connectionSignalName(entry.signalKind)
                                                val accepted = if (accept && receipt.ownerId == owner && receipt.peerId == entry.peerId &&
                                                    receipt.state == "connected" && receipt.signalKind == entry.signalKind &&
                                                    app.pulse.protocol.AnuxeveSocialWire.confirmsTransition(receipt,"accept",entry.revision)) {
                                                    val operation = receipt.operation?.takeIf { proof -> modern && !proof.cancelled &&
                                                        receipt.confirmsOperation(proof.operationId,"accept",entry.revision) }?.operationId
                                                    AcceptedInboxPair(entry.peerId,receipt.revision,receipt.signalKind,operation,
                                                        android.os.SystemClock.uptimeMillis())
                                                } else null
                                                val text = if (accept && accepted != null)
                                                    "${connectionAcceptedName(receipt.signalKind)}: you accepted ${entry.name}’s ${signal}."
                                                    else if (accept) "The request changed. Review the current connection in Contacts." else if (action == "cancel") "$signal withdrawn." else "$signal declined."
                                                confirmed = InboxConfirmation(text, accepted)
                                                page = page?.let { existing ->
                                                    existing.copy(connections = existing.connections.filterNot { it.peerId == entry.peerId })
                                                }
                                            },
                                            onFailure = { failure ->
                                                if (current()) {
                                                    actionError = entry.peerId to (connectionActionMessage(failure)
                                                        ?: "Change not confirmed. The inbox is checking the latest request.")
                                                    error = "Checking the request…"
                                                }
                                            },
                                        )
                                    } finally { pending = null; recoveryRevision++ }
                                }
                            },
                        ) {
                            if (sending) {
                                CircularProgressIndicator(modifier = Modifier.size(14.dp), color = foreground, strokeWidth = 2.dp)
                                Spacer(Modifier.width(6.dp))
                            }
                            Text(if (sending) "Saving…" else label)
                        }
                    }
                }
                if (stack) Column(verticalArrangement = Arrangement.spacedBy(4.dp)) { actions() }
                else Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { actions() }
            }
        }
        item {
            Row {
                if (after.isNotEmpty()) TextButton(enabled = !busy, onClick = { page = null; loading = true; after = "" }) {
                    Text("First page", color = accent)
                }
                page?.nextCursor?.let { cursor ->
                    TextButton(enabled = !busy, onClick = { page = null; loading = true; after = cursor }) {
                        Text("Next page", color = accent)
                    }
                }
            }
        }
        item { Text("Unread conversations", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text) }
        if(inboxConfirmed==null){
            item { NotificationCard {
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp),verticalAlignment=Alignment.CenterVertically){
                    CircularProgressIndicator(Modifier.size(18.dp),color=accent)
                    Text("Checking unread conversations…",color=supporting)
                }
            } }
        } else if(inboxConfirmed==false){
            item { NotificationCard {
                Text(if(unread.isEmpty()) "Couldn’t confirm unread conversations."
                    else "Couldn’t refresh. Showing saved unread conversations.",color=supporting)
                TextButton(onClick=retryInbox){Text("Retry conversations",color=accent)}
            } }
        } else if (unread.isEmpty()) item {
            NotificationCard {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                    MirrorLucideIcon("LCheck", tint = accent, modifier = Modifier.size(18.dp))
                    Text("You’re caught up.", color = supporting)
                }
            }
        }
        items(unread, key = { "room:" + it.id }) { room ->
            OutlinedButton(
                onClick = { if (current()) onOpenRoom(room.id) },
                modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp),
                colors = ButtonDefaults.outlinedButtonColors(
                    containerColor = BotanicalChrome.panel,
                    contentColor = BotanicalChrome.text,
                ),
                border = BorderStroke(1.dp, BotanicalChrome.border),
                shape = RoundedCornerShape(16.dp),
            ) {
                Column(Modifier.weight(1f)) {
                    Text(room.title, fontWeight = FontWeight.SemiBold)
                    Text(
                        (if (room.unreadCount > 0) "${room.unreadCount} unread" else "Marked unread") +
                            (if (room.isArchived) " · Archived" else ""),
                        color = supporting,
                        style = MaterialTheme.typography.bodySmall,
                    )
                }
                MirrorLucideIcon("LChevronRight", tint = accent, modifier = Modifier.size(16.dp))
            }
        }
    }
}

/** Rare catch-up if a gateway has no invalidation stream; coalesce bursts. */
internal fun PulseRepository.connectionRefreshes(): Flow<Unit> = merge(
    flow {
        while (true) {
            emit(Unit)
            delay(15_000)
        }
    },
    events().filter { it == PulseEvent.PrivateFeedsChanged }.map { Unit },
).conflate()

@Composable
private fun NotificationCard(content: @Composable ColumnScope.() -> Unit) {
    Surface(
        color = BotanicalChrome.panel,
        shape = RoundedCornerShape(16.dp),
        border = BorderStroke(1.dp, BotanicalChrome.border),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp), content = content)
    }
}
