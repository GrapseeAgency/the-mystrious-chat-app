package app.pulse.android.mirror

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.NativePriorityContact
import kotlinx.coroutines.*

@Composable
internal fun NativePriorityContactControl(repository: PulseRepository, owner: String, peer: String) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, owner, epoch) { repository.boundToCurrentAccount() }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    var receipt by remember(bound, peer, epoch) { mutableStateOf<NativePriorityContact?>(null) }
    var error by remember(bound, peer, epoch) { mutableStateOf(false) }
    var job by remember(bound, peer, epoch) { mutableStateOf<Job?>(null) }
    var generation by remember(bound, peer, epoch) { mutableLongStateOf(0L) }
    fun owns() = epoch != null && repository.attachmentSessionKey() == epoch && bound.viewerId == owner

    LaunchedEffect(bound, peer, epoch) {
        while (owns()) {
            if (job == null && lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) {
                val ticket = generation
                val next = bound.nativePriorityContact(peer).getOrNull()
                currentCoroutineContext().ensureActive()
                if (owns() && ticket == generation && job == null) receipt = next
            }
            delay(15_000)
        }
    }
    DisposableEffect(bound, peer, epoch) { onDispose { job?.cancel() } }
    val state = receipt?.takeIf { owns() && it.eligible && it.userId == owner && it.peerId == peer } ?: return
    Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text("Priority contact", color = MirrorArt.Text, style = MaterialTheme.typography.titleSmall)
            Text("Direct alerts can come through Quiet Hours. Chat mute and Do Not Disturb still apply.",
                color = MirrorArt.TextSoft, style = MaterialTheme.typography.bodySmall)
            if (error) Text("The priority setting wasn’t confirmed.", color = MaterialTheme.colorScheme.error)
        }
        Switch(
            checked = state.enabled,
            enabled = job == null,
            modifier = Modifier.semantics { contentDescription = "Priority contact" },
            onCheckedChange = { enabled ->
                if (owns() && enabled != state.enabled && job == null) {
                    generation++
                    val ticket = generation
                    error = false
                    job = scope.launch {
                        try {
                            val accepted = bound.setNativePriorityContact(peer, enabled, state.revision).getOrThrow()
                            if (owns() && ticket == generation) receipt = accepted
                        } catch (cancelled: CancellationException) {
                            throw cancelled
                        } catch (_: Exception) {
                            if (owns() && ticket == generation) {
                                error = true
                                val fresh = bound.nativePriorityContact(peer).getOrNull()
                                if (owns() && ticket == generation) receipt = fresh
                            }
                        } finally {
                            if (owns() && ticket == generation) job = null
                        }
                    }
                }
            },
        )
    }
}
