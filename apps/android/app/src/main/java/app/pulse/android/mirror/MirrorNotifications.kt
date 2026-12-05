package app.pulse.android.mirror

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.text.font.FontWeight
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
internal fun MirrorNotifications(repository:PulseRepository,owner:String,conversations:List<Conversation>,
    inboxConfirmed:Boolean?,retryInbox:()->Unit,onOpenRoom:(String)->Unit,onOpenProfile:(String)->Unit){
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
    var page by remember(bound,epoch){mutableStateOf<AnuxeveConnectionsDto?>(null)}
    var after by remember(bound,epoch){mutableStateOf("")}
    var outgoing by remember(bound,epoch){mutableStateOf(false)}
    var loading by remember(bound,epoch){mutableStateOf(true)}
    var error by remember(bound,epoch){mutableStateOf<String?>(null)}
    var actionError by remember(bound,epoch){mutableStateOf<Pair<String,String>?>(null)}
    var confirmed by remember(bound,epoch){mutableStateOf<String?>(null)}
    var pending by remember(bound,epoch){mutableStateOf<Pair<String,String>?>(null)}
    val busy = pending != null
    var retry by remember(bound,epoch){mutableStateOf(0)}
    val scope=rememberCoroutineScope()
    val lifecycleOwner=androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycle by lifecycleOwner.currentStateFlow.collectAsState()
    fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
    LaunchedEffect(bound,epoch,after,retry,busy,lifecycle,outgoing){
        if(busy || lifecycle != androidx.lifecycle.Lifecycle.State.RESUMED)return@LaunchedEffect
        val cursor = after
        val sent = outgoing
        bound.connectionRefreshes().takeWhile { current() && cursor == after && sent == outgoing }.collect {
            val result = if (sent) bound.anuxeveOutgoingSparks(cursor) else bound.anuxeveIncomingSparks(cursor)
            currentCoroutineContext().ensureActive()
            if (!current() || cursor != after || sent != outgoing || busy ||
                !lifecycleOwner.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) return@collect
            result.fold(onSuccess={page=it;error=null},onFailure={error="Could not refresh Spark requests."})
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
            .statusBarsPadding(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 20.dp, bottom = 100.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            Text("Notifications", style = MaterialTheme.typography.headlineMedium, color = BotanicalChrome.text)
            Text("Unread conversations and pending requests", color = supporting)
        }
        item {
            Text("Spark requests", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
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
                        label = { Text(title) },
                        colors = profileBotanicalChipColors(),
                    )
                }
            }
        }
        confirmed?.let { message ->
            item { NotificationCard { Text(message, color = accent) } }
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
                    Text("Loading Spark requests…", color = supporting)
                }
            }
        }
        if (error != null) item {
            NotificationCard {
                Text(error.orEmpty(), color = supporting)
                TextButton(onClick = { retry++ }) { Text("Retry Spark requests", color = accent) }
            }
        }
        if (!loading && error == null && page?.connections.isNullOrEmpty()) item {
            NotificationCard {
                Text(if (page == null) "Spark requests are unavailable on this server." else if (outgoing) "No sent requests awaiting a response on this page." else "No received requests on this page.", color = supporting)
            }
        }
        items(page?.connections.orEmpty(), key = { "spark:" + it.peerId }) { entry ->
            NotificationCard {
                TextButton(onClick = { if (current()) onOpenProfile(entry.peerId) }) {
                    Text(entry.name, color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
                }
                entry.username?.let { Text("@$it", color = supporting) }
                if (outgoing) Text("${connectionPendingName(entry.signalKind)} · waiting for a response", color = supporting)
                else Text("${connectionSignalName(entry.signalKind)} received", color = supporting)
                actionError?.takeIf { it.first == entry.peerId }?.let { Text(it.second, color = SubPageInk.Rose400) }
                val stack = androidx.compose.ui.platform.LocalConfiguration.current.fontScale >= 1.3f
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
                                if (!current() || busy || error != null ||
                                    !lifecycleOwner.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) ||
                                    page?.connections?.none { it.peerId==entry.peerId && it.revision==entry.revision } != false) return@OutlinedButton
                                val reviewedCursor=after
                                val reviewedSent=outgoing
                                pending = entry.peerId to action
                                actionError = null
                                confirmed = null
                                scope.launch {
                                    try {
                                        if(!current()||after!=reviewedCursor||outgoing!=reviewedSent||
                                            !lifecycleOwner.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)||
                                            page?.connections?.none{it.peerId==entry.peerId&&it.revision==entry.revision} != false)return@launch
                                        val result = bound.anuxeveChange(entry.peerId, action, entry.revision)
                                        currentCoroutineContext().ensureActive()
                                        if (!current()) return@launch
                                        result.fold(
                                            onSuccess = {
                                                confirmed = if (accept) "${connectionAcceptedName(entry.signalKind)}: you’re connected with ${entry.name}." else if (action == "cancel") "Request withdrawn." else "Request declined."
                                                page = page?.let { existing ->
                                                    existing.copy(connections = existing.connections.filterNot { it.peerId == entry.peerId })
                                                }
                                            },
                                            onFailure = { failure ->
                                                val observed = bound.anuxevePair(entry.peerId).getOrNull()
                                                currentCoroutineContext().ensureActive()
                                                if (current() && observed != null &&
                                                    app.pulse.protocol.AnuxeveSocialWire.confirmsTransition(observed, action, entry.revision)) {
                                                    page = page?.let { existing ->
                                                        existing.copy(connections = existing.connections.filterNot { it.peerId == entry.peerId })
                                                    }
                                                    confirmed = if (accept) "${connectionAcceptedName(entry.signalKind)}: you’re connected with ${entry.name}."
                                                        else "This request is no longer pending."
                                                } else if (current()) {
                                                    actionError = entry.peerId to (connectionActionMessage(failure)
                                                        ?: "Change not confirmed. The inbox is checking the latest request.")
                                                    error = "Checking the request…"
                                                }
                                            },
                                        )
                                    } finally { pending = null }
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
