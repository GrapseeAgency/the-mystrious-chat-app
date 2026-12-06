package app.pulse.feature.settings

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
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
import android.os.SystemClock

@Composable
fun RoomTimerSettingsEntry(repository: PulseRepository, owner: String?) {
    val epoch = repository.attachmentSessionKey()
    var target by remember(repository, owner, epoch) { mutableStateOf<PulseRepository?>(null) }
    var unavailable by remember(repository, owner, epoch) { mutableStateOf(false) }
    TextButton(onClick = {
        target = repository.boundRoomTimerSettings()
        unavailable = target == null
    }, enabled = owner != null && epoch != null) {
        Text("Auto-delete timer")
    }
    if (unavailable) Text("Sign in to review chat timers.", style = MaterialTheme.typography.bodySmall)
    val scoped = target
    if (scoped != null && owner != null && epoch != null) {
        RoomTimerSettingsDialog(scoped, owner, epoch) { target = null }
    }
}

@Composable
private fun RoomTimerSettingsDialog(repository: PulseRepository, owner: String, epoch: String, dismiss: () -> Unit) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    var conversations by remember { mutableStateOf<List<Conversation>?>(null) }
    var room by remember { mutableStateOf<Conversation?>(null) }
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
    fun owns() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        repository.viewerId == owner && repository.attachmentSessionKey() == epoch

    DisposableEffect(lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) dismiss()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }

    LaunchedEffect(phase) {
        while (owns()) delay(500)
        dismiss()
    }

    LaunchedEffect(listUntil, room?.id) {
        if (listUntil == 0L || room != null) return@LaunchedEffect
        delay((listUntil - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        conversations = null
        listError = "Refresh to review your current chats."
    }

    LaunchedEffect(reviewUntil, busy) {
        if (reviewUntil == 0L || busy) return@LaunchedEffect
        delay((reviewUntil - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        review = null
        error = "Refresh to review the current timer."
    }

    LaunchedEffect(listRetry, phase, room?.id) {
        if (room != null) return@LaunchedEffect
        if (!owns()) { dismiss(); return@LaunchedEffect }
        listBusy = true; listError = null; conversations = null; listUntil = 0
        val result = repository.roomTimerChoices()
        if (!owns()) return@LaunchedEffect
        result.onSuccess { conversations = it; listUntil = SystemClock.elapsedRealtime() + 30_000L }
            .onFailure { listError = it.message ?: "Couldn't load chats." }
        listBusy = false
    }

    LaunchedEffect(room?.id, retry) {
        val chosen = room ?: return@LaunchedEffect
        if (!owns()) { dismiss(); return@LaunchedEffect }
        error = null; review = null; busy = true; reviewUntil = 0
        val result = repository.roomTimerReview(chosen.id)
        if (!owns() || room?.id != chosen.id) return@LaunchedEffect
        result.onSuccess { review = it; reviewUntil = SystemClock.elapsedRealtime() + 30_000L }
            .onFailure { error = it.message ?: "Couldn't load the timer." }
        busy = false
    }

    AlertDialog(onDismissRequest = dismiss,
        title = { Text(room?.title ?: "Auto-delete timer") },
        text = {
            val chosen = room
            if (chosen == null) {
                val eligible = conversations.orEmpty()
                if (eligible.isEmpty()) Column {
                    when {
                        listBusy -> LinearProgressIndicator(Modifier.fillMaxWidth())
                        listError != null -> {
                            Text(listError.orEmpty(), color = MaterialTheme.colorScheme.error)
                            TextButton(onClick = { listRetry++ }) { Text("Reload chats") }
                        }
                        else -> Text("No chats available.")
                    }
                } else LazyColumn(Modifier.heightIn(max = 360.dp)) {
                    items(eligible, key = { it.id }) { chat ->
                        ListItem(headlineContent = { Text(chat.title) },
                            modifier = Modifier.clickable {
                                if (owns() && SystemClock.elapsedRealtime() < listUntil) {
                                    review = null; error = null; busy = true; room = chat
                                }
                            })
                    }
                }
            } else Column {
                Text("Changes apply only to new messages in this chat.")
                if (busy) LinearProgressIndicator(Modifier.fillMaxWidth().padding(vertical = 8.dp))
                error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
                val reviewed = review
                if (reviewed != null) {
                    listOf(0 to "Off", 86_400 to "24 hours", 604_800 to "7 days", 2_592_000 to "30 days")
                        .forEach { (seconds, label) ->
                            TextButton(enabled = !busy && reviewed.seconds != seconds, onClick = {
                                if (!owns() || busy || review != reviewed ||
                                    SystemClock.elapsedRealtime() >= reviewUntil) return@TextButton
                                busy = true; error = null
                                scope.launch {
                                    try {
                                        val result = repository.setDisappearingTtl(chosen.id, seconds, reviewed)
                                        if (!owns() || room?.id != chosen.id) return@launch
                                        result.onSuccess { review = it; reviewUntil = SystemClock.elapsedRealtime() + 30_000L }
                                            .onFailure {
                                                review = null; reviewUntil = 0
                                                error = it.message ?: "Couldn't confirm the timer change. Reload before trying again."
                                            }
                                    } catch (cancelled: CancellationException) { throw cancelled }
                                    finally { if (owns() && room?.id == chosen.id) busy = false }
                                }
                            }) { Text(if (reviewed.seconds == seconds) "$label (current)" else label) }
                        }
                } else if (!busy) TextButton(onClick = { retry++ }) { Text("Reload timer") }
            }
        },
        confirmButton = { TextButton(onClick = dismiss) { Text("Done") } },
        dismissButton = {
            if (room != null) TextButton(enabled = !busy, onClick = {
                conversations = null; listBusy = true; listUntil = 0
                room = null; review = null; error = null; reviewUntil = 0
            }) {
                Text("Choose another chat")
            }
        },
    )
}
