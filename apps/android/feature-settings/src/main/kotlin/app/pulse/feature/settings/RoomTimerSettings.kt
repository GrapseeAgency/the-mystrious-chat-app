package app.pulse.feature.settings

import androidx.compose.foundation.clickable
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.RoomTimerReview
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import kotlinx.coroutines.delay
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import android.os.SystemClock

private const val TIMER_REVIEW_MILLIS = 30_000L
private val timerLabels = linkedMapOf(0 to "Off", 86_400 to "24 hours", 604_800 to "7 days", 2_592_000 to "30 days")

@Composable
fun RoomTimerSettingsEntry(repository: PulseRepository, owner: String?) {
    val epoch = repository.attachmentSessionKey()
    var target by remember(repository, owner, epoch) { mutableStateOf<PulseRepository?>(null) }
    var opening by remember(repository, owner, epoch) { mutableStateOf(Any()) }
    var unavailable by remember(repository, owner, epoch) { mutableStateOf(false) }
    TextButton(onClick = {
        if (repository.viewerId != owner || repository.attachmentSessionKey() != epoch) return@TextButton
        opening = Any()
        target = repository.boundRoomTimerSettings()
        unavailable = target == null
    }, enabled = owner != null && epoch != null) {
        Text("Auto-delete timer")
    }
    if (unavailable) Text("Sign in to review chat timers.", style = MaterialTheme.typography.bodySmall)
    val scoped = target
    if (scoped != null && owner != null && epoch != null) {
        val ticket = opening
        androidx.compose.runtime.key(ticket) {
            RoomTimerSettingsDialog(scoped, owner, epoch) { if (opening === ticket && target === scoped) target = null }
        }
    }
}

@Composable
private fun RoomTimerSettingsDialog(repository: PulseRepository, owner: String, epoch: String, dismiss: () -> Unit) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    var conversations by remember { mutableStateOf<List<Conversation>?>(null) }
    var listRead by remember { mutableStateOf<Any?>(null) }
    var listTicket by remember { mutableStateOf<Any?>(null) }
    var roomTicket by remember { mutableStateOf<Any?>(null) }
    var timerTicket by remember { mutableStateOf<Any?>(null) }
    var present by remember { mutableStateOf(true) }
    var room by remember { mutableStateOf<Conversation?>(null) }
    var query by remember { mutableStateOf("") }
    var draft by remember { mutableStateOf<Int?>(null) }
    var success by remember { mutableStateOf<String?>(null) }
    var review by remember { mutableStateOf<RoomTimerReview?>(null) }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var retry by remember { mutableIntStateOf(0) }
    var listRetry by remember { mutableIntStateOf(0) }
    var listBusy by remember { mutableStateOf(true) }
    var listError by remember { mutableStateOf<String?>(null) }
    var listUntil by remember { mutableLongStateOf(0L) }
    var reviewUntil by remember { mutableLongStateOf(0L) }
    val scope = rememberCoroutineScope()
    fun owns() = present && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        repository.viewerId == owner && repository.attachmentSessionKey() == epoch
    fun forgetList() { listRead = null; listTicket = null; listUntil = 0; conversations = null }
    fun retire() {
        present = false; forgetList(); roomTicket = null; timerTicket = null; room = null; review = null; draft = null; query = ""
    }
    fun close() { if (present) { retire(); dismiss() } }
    fun currentList(ticket: Any) = owns() && room == null && listTicket === ticket && SystemClock.elapsedRealtime() < listUntil
    fun withinFilterBudget(needle: String) = needle.length <= 240 && needle.codePointCount(0, needle.length) <= 120
    fun matches(item: Conversation, needle: String) = item.title.ifBlank { "Chat" }.contains(needle, ignoreCase = true)

    DisposableEffect(lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) close()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); retire() }
    }

    LaunchedEffect(phase) {
        while (owns()) delay(500)
        close()
    }

    LaunchedEffect(listTicket, roomTicket) {
        val ticket = listTicket ?: return@LaunchedEffect
        if (room != null) return@LaunchedEffect
        delay((listUntil - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (listTicket !== ticket || room != null) return@LaunchedEffect
        forgetList()
        listError = "Refresh to review your current chats."
    }

    LaunchedEffect(timerTicket, busy) {
        val ticket = timerTicket ?: return@LaunchedEffect
        if (reviewUntil == 0L || busy) return@LaunchedEffect
        delay((reviewUntil - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (timerTicket !== ticket) return@LaunchedEffect
        timerTicket = null; review = null
        draft = null
        success = null
        error = "Refresh to review the current timer."
    }

    LaunchedEffect(listRetry, phase, roomTicket) {
        if (room != null) return@LaunchedEffect
        if (!owns()) { close(); return@LaunchedEffect }
        listBusy = true; listError = null; forgetList()
        val request = Any(); listRead = request
        val deadline = SystemClock.elapsedRealtime() + TIMER_REVIEW_MILLIS
        val result = repository.roomTimerChoices()
        currentCoroutineContext().ensureActive()
        if (!owns() || listRead !== request || room != null) return@LaunchedEffect
        result.onSuccess {
            if (deadline > SystemClock.elapsedRealtime() && it.map { row -> row.id }.toSet().size == it.size) {
                conversations = it.toList(); listUntil = deadline; listTicket = request
            }
            else listError = "Refresh to review your current chats."
        }
            .onFailure { listError = it.message ?: "Couldn't load chats." }
        listBusy = false
    }

    LaunchedEffect(roomTicket, retry) {
        val visit = roomTicket ?: return@LaunchedEffect
        val chosen = room ?: return@LaunchedEffect
        if (!owns()) { close(); return@LaunchedEffect }
        error = null; timerTicket = null; review = null; draft = null; success = null; busy = true; reviewUntil = 0
        val deadline = SystemClock.elapsedRealtime() + TIMER_REVIEW_MILLIS
        val result = repository.roomTimerReview(chosen.id)
        currentCoroutineContext().ensureActive()
        if (!owns() || roomTicket !== visit || room?.id != chosen.id) return@LaunchedEffect
        result.onSuccess {
            if (deadline > SystemClock.elapsedRealtime()) { review = it; reviewUntil = deadline; timerTicket = Any() }
            else error = "Refresh to review the current timer."
        }
            .onFailure { error = it.message ?: "Couldn't load the timer." }
        busy = false
    }

    AlertDialog(onDismissRequest = ::close,
        title = { Text(if (owns()) room?.title?.ifBlank { "Chat" } ?: "Auto-delete timer" else "Auto-delete timer") },
        text = {
            val chosen = room
            if (!owns()) { Text("The original timer session ended.") }
            else if (chosen == null) {
                val shownList = listTicket?.takeIf { currentList(it) }
                val eligible = if (shownList != null) conversations.orEmpty() else emptyList()
                if (eligible.isEmpty()) Column {
                    when {
                        listBusy -> {
                            LinearProgressIndicator(Modifier.fillMaxWidth())
                            Text("Loading chats…")
                        }
                        listError != null || (listTicket != null && shownList == null) -> {
                            Text(listError ?: "Refresh to review your current chats.", color = MaterialTheme.colorScheme.error)
                            TextButton(onClick = { listRetry++ }) { Text("Reload chats") }
                        }
                        else -> Text("No chats available.")
                    }
                } else if (shownList != null) Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    OutlinedTextField(query, { if (currentList(shownList)) query = it }, singleLine = true,
                        label = { Text("Search chats") }, modifier = Modifier.fillMaxWidth())
                    val needle = query.trim(); val filterReady = withinFilterBudget(needle)
                    val filtered = if (filterReady) eligible.filter { matches(it, needle) } else emptyList()
                    if (!filterReady) Text("Shorten the chat filter to see matches. Nothing was removed from your text.")
                    else if (filtered.isEmpty()) Text("No matching chats.")
                    else LazyColumn(Modifier.heightIn(max = 270.dp)) {
                        items(filtered, key = { it.id }) { chat ->
                            ListItem(headlineContent = { Text(chat.title.ifBlank { "Chat" }) },
                                supportingContent = {
                                    Text(when (chat.kind) {
                                        Conversation.Kind.CHANNEL -> "Channel"
                                        Conversation.Kind.GROUP -> "Group chat"
                                        else -> "Direct chat"
                                    })
                                }, modifier = Modifier.clickable(role = Role.Button) {
                                    if (!currentList(shownList)) return@clickable
                                    val currentNeedle = query.trim()
                                    if (!withinFilterBudget(currentNeedle)) return@clickable
                                    val exact = conversations?.singleOrNull { it.id == chat.id && matches(it, currentNeedle) } ?: return@clickable
                                    forgetList(); query = ""; review = null; timerTicket = null; draft = null
                                    success = null; error = null; busy = true; roomTicket = Any(); room = exact
                                })
                        }
                    }
                }
            } else Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("New messages use the saved timer. Earlier messages keep their original expiration, if any.")
                if (busy) {
                    LinearProgressIndicator(Modifier.fillMaxWidth())
                    Text(if (review == null) "Loading current timer…" else "Saving timer…",
                        modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                }
                error?.let { Text(it, color = MaterialTheme.colorScheme.error,
                    modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite }) }
                success?.let { Text(it, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite }) }
                val visit = roomTicket; val proof = timerTicket
                val reviewed = review?.takeIf { SystemClock.elapsedRealtime() < reviewUntil && owns() }
                if (reviewed != null && visit != null && proof != null) {
                    val current = reviewed.seconds
                    Text("Current timer: " + timerLabels.getValue(current), style = MaterialTheme.typography.labelLarge)
                    Column(Modifier.selectableGroup()) {
                        timerLabels.forEach { (seconds, label) ->
                            val selected = (draft ?: current) == seconds
                            Row(Modifier.fillMaxWidth().heightIn(min = 48.dp)
                                .selectable(selected = selected, enabled = !busy, role = Role.RadioButton) {
                                    if (owns() && roomTicket === visit && timerTicket === proof && !busy && review == reviewed && SystemClock.elapsedRealtime() < reviewUntil) {
                                        draft = seconds.takeUnless { it == current }; success = null
                                    }
                                }.padding(horizontal = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                                RadioButton(selected, onClick = null, enabled = !busy)
                                Text(if (current == seconds) "$label (current)" else label, modifier = Modifier.padding(start = 8.dp))
                            }
                        }
                    }
                    draft?.let { seconds ->
                        Text(if (seconds == 0) "New messages won't have an auto-delete timer."
                            else "New messages will auto-delete after ${timerLabels.getValue(seconds)}.")
                        TextButton(enabled = !busy, onClick = {
                            if (!owns() || roomTicket !== visit || timerTicket !== proof || busy || draft != seconds || review != reviewed || seconds == current ||
                                SystemClock.elapsedRealtime() >= reviewUntil) return@TextButton
                            busy = true; error = null; success = null
                            val deadline = SystemClock.elapsedRealtime() + TIMER_REVIEW_MILLIS
                            scope.launch {
                                try {
                                    if (!owns() || roomTicket !== visit || timerTicket !== proof || draft != seconds ||
                                        room?.id != chosen.id || SystemClock.elapsedRealtime() >= reviewUntil) return@launch
                                    val result = repository.setDisappearingTtl(chosen.id, seconds, reviewed)
                                    if (!owns() || roomTicket !== visit || timerTicket !== proof || room?.id != chosen.id) return@launch
                                    draft = null
                                    result.onSuccess { confirmed ->
                                        if (deadline > SystemClock.elapsedRealtime()) {
                                            review = confirmed; reviewUntil = deadline; timerTicket = Any()
                                            success = "Saved: " + timerLabels.getValue(confirmed.seconds)
                                        } else {
                                            review = null; reviewUntil = 0L; timerTicket = null
                                            success = "Timer saved. Reload to review the current setting."
                                        }
                                    }.onFailure {
                                        review = null; reviewUntil = 0L; timerTicket = null
                                        error = "Couldn't confirm the timer change. Reload before trying again."
                                    }
                                } catch (cancelled: CancellationException) { throw cancelled }
                                finally { if (owns() && roomTicket === visit && room?.id == chosen.id) busy = false }
                            }
                        }) { Text("Save timer") }
                    }
                } else if (!busy) TextButton(onClick = { retry++ }) { Text("Reload timer") }
            }
        },
        confirmButton = { TextButton(onClick = ::close) { Text("Done") } },
        dismissButton = {
            if (room != null) TextButton(enabled = !busy, onClick = {
                forgetList(); listBusy = true; query = ""; roomTicket = null; timerTicket = null
                room = null; review = null; draft = null; success = null; error = null; reviewUntil = 0
            }) {
                Text("Choose another chat")
            }
        },
    )
}
