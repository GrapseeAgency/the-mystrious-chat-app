package app.pulse.android.mirror

import android.os.SystemClock
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.ProfileTrackLink
import app.pulse.protocol.ProfileTrackReceipt
import kotlinx.coroutines.*
import java.util.UUID

@Composable
internal fun NativeProfileTrackPanel(repository: PulseRepository, viewer: String, subject: String) {
    val epoch = repository.attachmentSessionKey() ?: return
    val bound = remember(repository, epoch, subject, viewer) { repository.boundProfileAudio() } ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val uriHandler = LocalUriHandler.current
    val own = viewer == subject
    fun active() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        repository.attachmentSessionKey() == epoch && bound.attachmentSessionKey() == epoch &&
        bound.viewerId == viewer

    var receipt by remember(bound, subject) { mutableStateOf<ProfileTrackReceipt?>(null) }
    var receiptUntil by remember(bound, subject) { mutableLongStateOf(0L) }
    var reviewed by remember(bound, subject) { mutableStateOf<ProfileTrackReceipt.Settings?>(null) }
    var draft by remember(bound, subject) { mutableStateOf("") }
    var shared by remember(bound, subject) { mutableStateOf(false) }
    var error by remember(bound, subject) { mutableStateOf<String?>(null) }
    var action by remember(bound, subject) { mutableStateOf<Job?>(null) }
    var activeProfile by remember(bound, subject) { mutableStateOf(false) }
    var fence by remember(bound, subject) { mutableStateOf(UUID.randomUUID()) }

    fun adopt(value: ProfileTrackReceipt?, began: Long) {
        val until = if (!own && value != null) began + (value.displayForMillis ?: 12_000L) else 0L
        receiptUntil = until
        receipt = value?.takeIf { own || until > SystemClock.elapsedRealtime() }
    }

    LaunchedEffect(receiptUntil) {
        val until = receiptUntil
        if (until == 0L) return@LaunchedEffect
        delay((until - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (receiptUntil == until) receipt = null
    }

    LaunchedEffect(bound, subject, lifecycle) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            try {
                while (active()) {
                    if (action == null) {
                        val requestFence = fence
                        val began = SystemClock.elapsedRealtime()
                        val value = withTimeoutOrNull(8_000L) { bound.profileTrack(subject).getOrNull() }
                        ensureActive()
                        if (active() && action == null && fence == requestFence) {
                            if (value?.settings?.revision != reviewed?.revision) reviewed = null
                            adopt(value, began)
                            activeProfile = true
                        }
                    }
                    delay(if (own) 15_000L else 9_000L)
                }
            } finally {
                fence = UUID.randomUUID()
                activeProfile = false
                receipt = null
                receiptUntil = 0L
                reviewed = null
                error = null
                draft = ""
                shared = false
                action?.cancel()
            }
        }
    }
    DisposableEffect(bound, subject) { onDispose { action?.cancel() } }

    fun save(remove: Boolean) {
        val review = reviewed ?: return
        val submitted = if (remove) "" else draft.trim()
        if ((!remove && submitted.isEmpty()) || !active() || !own || action != null) return
        val publish = shared && !remove
        fence = UUID.randomUUID()
        action = scope.launch {
            try {
                error = null
                val result = bound.saveProfileTrack(submitted, publish, review.revision)
                ensureActive()
                if (!active()) return@launch
                val saved = result.getOrNull()
                if (saved != null) {
                    receipt = saved
                    reviewed = null
                } else {
                    val refreshed = bound.profileTrack(subject).getOrNull()
                    ensureActive()
                    if (!active()) return@launch
                    receipt = refreshed
                    val expected = if (remove) null else ProfileTrackLink.normalize(submitted)
                    val visibleState = refreshed?.settings
                    val desiredVisibility = if (publish) "connections" else "private"
                    if ((remove || expected != null) && visibleState != null &&
                        visibleState.revision in review.revision..(review.revision + 1) &&
                        refreshed?.track == expected && visibleState.visibility == desiredVisibility) {
                        // The requested state is confirmed independently of
                        // whether our original response made it back.
                        reviewed = null
                        error = null
                    } else {
                        error = result.exceptionOrNull()?.message ?: "The change wasn’t confirmed."
                        if (visibleState?.revision != review.revision) reviewed = null
                    }
                }
            } finally {
                if (action === currentCoroutineContext()[Job]) action = null
            }
        }
    }

    if (!activeProfile || !active()) return
    val visible = receipt ?: return
    val track = visible.track
    val canLink = visible.settings?.canLink != false
    if (!canLink && track == null) return
    Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("Profile track", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text)
        if (track != null && canLink) {
            TextButton(enabled = action == null, onClick = {
                if (!active() || action != null || (!own && receiptUntil <= SystemClock.elapsedRealtime())) return@TextButton
                fence = UUID.randomUUID()
                action = scope.launch {
                    try {
                        error = null
                        val began = SystemClock.elapsedRealtime()
                        val fresh = withTimeoutOrNull(8_000L) { bound.profileTrack(subject).getOrNull() }
                        ensureActive()
                        if (!active()) return@launch
                        adopt(fresh, began)
                        val destination = receipt?.takeIf {
                            it.settings?.canLink != false &&
                                it.settings?.revision == visible.settings?.revision &&
                                it.visibilityReceipt == visible.visibilityReceipt
                        }?.track?.takeIf { it == track }?.url
                        if (destination != null) {
                            try { uriHandler.openUri(destination) }
                            catch (_: IllegalArgumentException) { error = "Couldn’t open ${track.serviceName}." }
                        } else error = "This track is no longer available."
                    } finally {
                        if (action === currentCoroutineContext()[Job]) action = null
                    }
                }
            }) { Text("Open in ${track.serviceName} ↗") }
        }
        visible.settings?.let { state ->
            Row {
                TextButton(enabled = action == null, onClick = {
                    if (!active()) return@TextButton
                    draft = track?.url.orEmpty()
                    shared = state.visibility == "connections"
                    error = null
                    reviewed = state
                }) { Text(if (track == null) "Add a track" else if (canLink) "Edit track" else "Manage track") }
                if (track != null) Text(
                    if (!canLink) "Hidden" else if (state.visibility == "connections") "Connections" else "Only me",
                    Modifier.padding(top = 14.dp), style = MaterialTheme.typography.labelMedium,
                    color = BotanicalChrome.text
                )
            }
        }
        error?.let { if (reviewed == null) Text(it, color = MaterialTheme.colorScheme.error) }
    }
    if (reviewed != null) AlertDialog(
        onDismissRequest = { if (action == null) reviewed = null },
        title = { Text("Pin a profile track") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                if (!canLink) Text("This track is hidden. You can still remove it.")
                else Text("Paste a Spotify track or YouTube link. It opens in that service and never plays automatically.")
                if (canLink) OutlinedTextField(
                    value = draft, onValueChange = { draft = it.take(2048); shared = false; error = null },
                    enabled = action == null, label = { Text("Track link") }, singleLine = true
                )
                if (canLink) TextButton(enabled = action == null && draft.isNotBlank(), onClick = { shared = !shared }) {
                    Text(if (shared) "Audience: Connections" else "Audience: Only me")
                }
                error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
                if (track != null) TextButton(enabled = action == null, onClick = { save(remove = true) }) { Text("Remove track") }
            }
        },
        confirmButton = {
            if (canLink) TextButton(enabled = action == null && draft.isNotBlank(), onClick = { save(remove = false) }) { Text("Save") }
        },
        dismissButton = { TextButton(enabled = action == null, onClick = { reviewed = null }) { Text("Cancel") } }
    )
}
