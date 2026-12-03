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
import app.pulse.protocol.AnuxeveConnectionsDto
import kotlinx.coroutines.*

@Composable
internal fun MirrorNotifications(repository:PulseRepository,owner:String,conversations:List<Conversation>,onOpenRoom:(String)->Unit,onOpenProfile:(String)->Unit){
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
    var page by remember(bound,epoch){mutableStateOf<AnuxeveConnectionsDto?>(null)}
    var after by remember(bound,epoch){mutableStateOf("")}
    var loading by remember(bound,epoch){mutableStateOf(true)}
    var error by remember(bound,epoch){mutableStateOf<String?>(null)}
    var actionError by remember(bound,epoch){mutableStateOf<String?>(null)}
    var pending by remember(bound,epoch){mutableStateOf<Pair<String,String>?>(null)}
    val busy = pending != null
    var retry by remember(bound,epoch){mutableStateOf(0)}
    val scope=rememberCoroutineScope()
    fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&bound.viewerId==owner
    LaunchedEffect(bound,epoch,after,retry,busy){
        if(busy)return@LaunchedEffect
        while(current()){
            val result=bound.anuxeveIncomingSparks(after)
            currentCoroutineContext().ensureActive()
            if(!current())return@LaunchedEffect
            result.fold(onSuccess={page=it;error=null},onFailure={page=null;error=it.message?:"Could not load Spark requests."})
            loading=false
            delay(15000)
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
        item { Text("Unread conversations", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text) }
        if (unread.isEmpty()) item {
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
        item { Text("Spark requests", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text) }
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
                Text(if (page == null) "Spark requests are unavailable on this server." else "No pending requests on this page.", color = supporting)
            }
        }
        items(page?.connections.orEmpty(), key = { "spark:" + it.peerId }) { entry ->
            NotificationCard {
                TextButton(onClick = { if (current()) onOpenProfile(entry.peerId) }) {
                    Text(entry.name, color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
                }
                entry.username?.let { Text("@$it", color = supporting) }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("accept" to "Accept Spark", "decline" to "Decline").forEach { (action, label) ->
                        val sending = pending == (entry.peerId to action)
                        val accept = action == "accept"
                        val foreground = if (accept) accent else SubPageInk.Rose400
                        OutlinedButton(
                            enabled = !busy,
                            modifier = Modifier.heightIn(min = 48.dp),
                            colors = ButtonDefaults.outlinedButtonColors(contentColor = foreground),
                            border = BorderStroke(1.dp, if (sending) foreground else BotanicalChrome.border),
                            onClick = {
                                if (!current() || busy) return@OutlinedButton
                                pending = entry.peerId to action
                                actionError = null
                                scope.launch {
                                    try {
                                        val result = bound.anuxeveChange(entry.peerId, action, entry.revision)
                                        currentCoroutineContext().ensureActive()
                                        if (!current()) return@launch
                                        result.fold(
                                            onSuccess = {
                                                page = page?.let { existing ->
                                                    existing.copy(connections = existing.connections.filterNot { it.peerId == entry.peerId })
                                                }
                                            },
                                            onFailure = { actionError = it.message ?: "Request change was not confirmed." },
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
            }
        }
        item {
            if (actionError != null) Text(actionError.orEmpty(), color = SubPageInk.Rose400)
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
    }
}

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
