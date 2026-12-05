package app.pulse.feature.settings

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.RoomTimerReview
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

@Composable
fun RoomTimerSettingsEntry(repository: PulseRepository, owner: String?) {
    val epoch = repository.attachmentSessionKey()
    val target = remember(repository, owner, epoch) { repository.boundToCurrentAccount() }
    var open by remember(target, owner, epoch) { mutableStateOf(false) }
    TextButton(onClick = { open = true }, enabled = owner != null && epoch != null) {
        Text("Auto-delete timer")
    }
    if (open && owner != null && epoch != null) {
        RoomTimerSettingsDialog(target, owner, epoch) { open = false }
    }
}

@Composable
private fun RoomTimerSettingsDialog(repository: PulseRepository, owner: String, epoch: String, dismiss: () -> Unit) {
    val conversations by remember(repository) { repository.observeConversations() }
        .collectAsStateWithLifecycle(initialValue = emptyList())
    var room by remember { mutableStateOf<Conversation?>(null) }
    var review by remember { mutableStateOf<RoomTimerReview?>(null) }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var retry by remember { mutableIntStateOf(0) }
    var listRetry by remember { mutableIntStateOf(0) }
    var listBusy by remember { mutableStateOf(true) }
    var listError by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()
    fun owns() = repository.viewerId == owner && repository.attachmentSessionKey() == epoch

    LaunchedEffect(listRetry) {
        if (!owns()) { dismiss(); return@LaunchedEffect }
        listBusy = true; listError = null
        val result = repository.refreshConversations()
        if (!owns()) return@LaunchedEffect
        result.onFailure { listError = it.message ?: "Couldn't load chats." }
        listBusy = false
    }

    LaunchedEffect(room?.id, retry) {
        val chosen = room ?: return@LaunchedEffect
        if (!owns()) { dismiss(); return@LaunchedEffect }
        error = null; review = null; busy = true
        val result = repository.groupMeta(chosen.id)
        if (!owns() || room?.id != chosen.id) return@LaunchedEffect
        result.onSuccess { review = RoomTimerReview(it.ttlSeconds, it.ttlRevision) }
            .onFailure { error = it.message ?: "Couldn't load the timer." }
        busy = false
    }

    AlertDialog(onDismissRequest = dismiss,
        title = { Text(room?.title ?: "Auto-delete timer") },
        text = {
            val chosen = room
            if (chosen == null) {
                val eligible = conversations.filter { !it.isSelf && it.kind in setOf(Conversation.Kind.DM, Conversation.Kind.GROUP, Conversation.Kind.CHANNEL) }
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
                                review = null; error = null; busy = true; room = chat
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
                                if (!owns() || busy || review != reviewed) return@TextButton
                                busy = true; error = null
                                scope.launch {
                                    try {
                                        val result = repository.setDisappearingTtl(chosen.id, seconds, reviewed)
                                        if (!owns() || room?.id != chosen.id) return@launch
                                        result.onSuccess { review = it }
                                            .onFailure {
                                                review = null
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
            if (room != null) TextButton(enabled = !busy, onClick = { room = null; review = null; error = null }) {
                Text("Choose another chat")
            }
        },
    )
}
