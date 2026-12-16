package app.pulse.android.mirror

import android.os.SystemClock
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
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
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.ProfileTrackLink
import app.pulse.protocol.ProfileTrackReceipt
import kotlinx.coroutines.*
import java.util.UUID

private const val TrackVerificationFailed = "Couldn’t verify this link. Refresh to try again."

private enum class ProfileTrackEdit { SAVE, KEEP_PRIVATE, REMOVE }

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
    var rejectedAddress by remember(bound, subject) { mutableStateOf(false) }
    var shared by remember(bound, subject) { mutableStateOf(false) }
    var confirmingRemoval by remember(bound, subject) { mutableStateOf(false) }
    var notice by remember(bound, subject) { mutableStateOf<String?>(null) }
    var error by remember(bound, subject) { mutableStateOf<String?>(null) }
    var action by remember(bound, subject) { mutableStateOf<Job?>(null) }
    var activeProfile by remember(bound, subject) { mutableStateOf(false) }
    var fence by remember(bound, subject) { mutableStateOf(UUID.randomUUID()) }

    fun adopt(value: ProfileTrackReceipt?, began: Long) {
        val until = if (!own && value?.visibilityReceipt != null) value.displayForMillis?.let { began + it } ?: 0L else 0L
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
                            if (reviewed != null && value?.settings != reviewed) {
                                reviewed = null
                                confirmingRemoval = false
                            }
                            if (value?.settings?.revision != receipt?.settings?.revision) notice = null
                            adopt(value, began)
                            if (receipt != null && error == TrackVerificationFailed) error = null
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
                notice = null
                confirmingRemoval = false
                draft = ""
                rejectedAddress = false
                shared = false
                val obsolete = action
                action = null
                obsolete?.cancel()
            }
        }
    }
    DisposableEffect(bound, subject, lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                fence = UUID.randomUUID()
                val obsolete = action
                action = null
                obsolete?.cancel()
            }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            fence = UUID.randomUUID()
            action?.cancel()
        }
    }

    fun save(edit: ProfileTrackEdit) {
        val review = reviewed ?: return
        val original = receipt ?: return
        if (!active() || !own || action != null || original.settings != review) return
        val expected = when (edit) {
            ProfileTrackEdit.SAVE -> {
                if (!review.canLink || confirmingRemoval || rejectedAddress) return
                ProfileTrackLink.normalize(draft) ?: return
            }
            ProfileTrackEdit.KEEP_PRIVATE -> original.track?.takeIf { review.visibility == "connections" } ?: return
            ProfileTrackEdit.REMOVE -> { if (!confirmingRemoval || original.track == null) return; null }
        }
        val publish = edit == ProfileTrackEdit.SAVE && shared
        val desiredVisibility = if (publish) "connections" else "private"
        val token = UUID.randomUUID()
        fence = token
        notice = null
        fun ownsReview() = active() && fence == token
        fun settle(saved: ProfileTrackReceipt, requestConfirmed: Boolean = true) {
            receipt = saved
            reviewed = null
            confirmingRemoval = false
            error = null
            notice = if (!requestConfirmed) {
                val observed = when {
                    saved.track == null -> "No profile track is currently saved."
                    saved.settings?.canLink != true -> "A track is saved but currently hidden."
                    saved.settings?.visibility == "connections" -> "This track is currently shared with connections."
                    else -> "This track is currently private."
                }
                "$observed This change wasn’t confirmed."
            } else when (edit) {
                ProfileTrackEdit.KEEP_PRIVATE -> "Track kept. Only you can see it."
                ProfileTrackEdit.REMOVE -> "Track removed."
                ProfileTrackEdit.SAVE -> if (publish) "Shared with connections." else "Saved for you only."
            }
        }
        action = scope.launch(start = CoroutineStart.LAZY) {
            try {
                if (!ownsReview()) return@launch
                error = null
                val result = bound.saveProfileTrack(expected?.url.orEmpty(), publish, review.revision)
                ensureActive()
                if (!ownsReview()) return@launch
                val saved = result.getOrNull()
                if (saved != null) {
                    settle(saved)
                } else {
                    val refreshed = bound.profileTrack(subject).getOrNull()
                    ensureActive()
                    if (!ownsReview()) return@launch
                    val state = refreshed?.settings
                    if (refreshed != null && state != null &&
                        state.revision in review.revision..(review.revision + 1) &&
                        refreshed.track == expected && state.visibility == desiredVisibility) {
                        // GET notices the current value; it cannot acknowledge this operation.
                        settle(refreshed, requestConfirmed = false)
                    } else {
                        receipt = refreshed
                        error = result.exceptionOrNull()?.message ?: "The change wasn’t confirmed."
                        if (state != review) { reviewed = null; confirmingRemoval = false }
                    }
                }
            } finally {
                if (action === currentCoroutineContext()[Job]) action = null
            }
        }
        action?.start()
    }

    // A refresh only reloads the signed link. Only an explicit Open carries a destination.
    fun verifyTrack(original: ProfileTrackReceipt? = null) {
        if (!active() || action != null) return
        val target = original?.track
        if (original != null) {
            val showing = receipt ?: return
            if (target == null || showing.track != target || showing.settings != original.settings ||
                showing.visibilityReceipt != original.visibilityReceipt ||
                (!own && receiptUntil <= SystemClock.elapsedRealtime())) return
        } else if (receipt != null) return

        val token = UUID.randomUUID()
        fence = token
        action = scope.launch(start = CoroutineStart.LAZY) {
            try {
                if (!active() || fence != token) return@launch
                error = null
                val began = SystemClock.elapsedRealtime()
                val lookup = withTimeoutOrNull(8_000L) { bound.profileTrack(subject) }
                ensureActive()
                if (!active() || fence != token) return@launch
                if (lookup == null || lookup.isFailure) {
                    adopt(null, began)
                    error = TrackVerificationFailed
                    return@launch
                }
                adopt(lookup.getOrNull(), began)
                if (original == null || target == null) {
                    if (receipt == null) error = "No profile link is available right now."
                    return@launch
                }
                val destination = receipt?.takeIf {
                    (own || (original.visibilityReceipt != null && receiptUntil > SystemClock.elapsedRealtime())) &&
                        it.settings?.canLink != false && it.settings?.revision == original.settings?.revision &&
                        it.visibilityReceipt == original.visibilityReceipt
                }?.track?.takeIf { it == target }?.url
                if (destination != null) {
                    try { uriHandler.openUri(destination) }
                    catch (_: IllegalArgumentException) { error = "Couldn’t open ${target.serviceName}." }
                } else error = "The link changed or is no longer available. Tap the current link if shown."
            } finally {
                if (action === currentCoroutineContext()[Job]) action = null
            }
        }
        action?.start()
    }

    if (!activeProfile || !active()) return
    val visible = receipt ?: run {
        error?.let {
            Text(it, modifier = Modifier.padding(start = 12.dp, top = 8.dp), color = MaterialTheme.colorScheme.error)
            TextButton(enabled = action == null, onClick = { verifyTrack() }) { Text("Refresh track") }
        }
        return
    }
    val track = visible.track
    val canLink = visible.settings?.canLink != false
    val candidate = remember(draft, rejectedAddress) {
        if (rejectedAddress) null else ProfileTrackLink.normalize(draft)
    }
    if (!canLink && track == null && notice == null) return
    Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("Profile track", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text)
        if (track != null && canLink) {
            TextButton(enabled = action == null, onClick = { verifyTrack(visible) }) {
                Text("Open in ${track.serviceName} ↗")
            }
        }
        visible.settings?.takeIf { it.canLink || track != null }?.let { state ->
            Row {
                TextButton(enabled = action == null, onClick = {
                    if (!active() || receipt?.settings != state || receipt?.track != track) return@TextButton
                    draft = track?.url.orEmpty()
                    rejectedAddress = false
                    shared = state.visibility == "connections"
                    error = null
                    notice = null
                    confirmingRemoval = false
                    reviewed = state
                }) { Text(if (track == null) "Add a track" else if (canLink) "Edit track" else "Manage track") }
                if (track != null) Text(
                    if (!canLink) "Hidden" else if (state.visibility == "connections") "Connections" else "Only me",
                    Modifier.padding(top = 14.dp), style = MaterialTheme.typography.labelMedium,
                    color = BotanicalChrome.text
                )
            }
        }
        if (reviewed == null) {
            notice?.let { Text(it, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite }) }
            error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        }
    }
    if (reviewed != null) AlertDialog(
        onDismissRequest = { if (action == null) reviewed = null },
        title = { Text("Pin a profile track") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                if (!canLink) Text("Membership no longer includes this track. You can keep it private or remove it.")
                else Text("Paste a Spotify track or YouTube link. It opens in that service and never plays automatically.")
                if (canLink) OutlinedTextField(
                    value = draft, onValueChange = { input ->
                        if (active() && action == null && reviewed != null && !confirmingRemoval) {
                            shared = false
                            error = null
                            rejectedAddress = input.length > 2_048 || input.toByteArray(Charsets.UTF_8).size > 2_048
                            if (!rejectedAddress) draft = input
                        }
                    },
                    enabled = action == null && !confirmingRemoval, label = { Text("Track link") }, singleLine = true
                )
                if (canLink && rejectedAddress) {
                    Text("The pasted link was too long and wasn’t used. Enter a shorter direct link.", color = MaterialTheme.colorScheme.error)
                } else if (canLink && draft.isNotBlank()) {
                    if (candidate == null) Text("Use a direct Spotify track or YouTube video link.", color = MaterialTheme.colorScheme.error)
                    else Text("${candidate.serviceName} · link tracking parameters removed")
                }
                if (canLink) TextButton(enabled = action == null && candidate != null && !confirmingRemoval, onClick = { shared = !shared }) {
                    Text(if (shared) "Audience: Connections" else "Audience: Only me")
                }
                error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
                if (track != null && reviewed?.visibility == "connections") TextButton(
                    enabled = action == null && !confirmingRemoval, onClick = { save(ProfileTrackEdit.KEEP_PRIVATE) }
                ) { Text("Keep saved, stop sharing") }
                if (track != null) {
                    if (confirmingRemoval) {
                        Text("Remove this saved link from your Anuxeve profile?")
                        TextButton(enabled = action == null, onClick = { save(ProfileTrackEdit.REMOVE) }) { Text("Yes, remove track") }
                        TextButton(enabled = action == null, onClick = { confirmingRemoval = false }) { Text("Keep track") }
                    } else TextButton(enabled = action == null, onClick = { confirmingRemoval = true }) { Text("Remove track…") }
                }
            }
        },
        confirmButton = {
            if (canLink) TextButton(enabled = action == null && candidate != null && !confirmingRemoval, onClick = { save(ProfileTrackEdit.SAVE) }) { Text("Save") }
        },
        dismissButton = { TextButton(enabled = action == null, onClick = { reviewed = null }) { Text("Cancel") } }
    )
}
