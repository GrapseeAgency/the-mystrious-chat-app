package app.pulse.android.mirror

import android.os.SystemClock
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.NativePaidChatTheme
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull

internal enum class PaidChatLook(val wire: String, val label: String, val start: Color, val end: Color, val ink: Color) {
    Aurora("aurora", "Aurora", Color(0xFF173C42), Color(0xFF2C2852), Color(0xFFE2FFF5)),
    Neon("neon", "Neon", Color(0xFF192D46), Color(0xFF102438), Color(0xFF92F3FF)),
    Ember("ember", "Ember", Color(0xFF48271D), Color(0xFF37243B), Color(0xFFFFE6CB));

    fun brush() = Brush.linearGradient(listOf(start, end))
    companion object { fun from(wire: String?) = entries.firstOrNull { it.wire == wire } }
}

private data class ChatLookReceipt(val state: NativePaidChatTheme, val deadline: Long) {
    fun active() = state.canCustomize && deadline > SystemClock.elapsedRealtime()
}

@Composable
internal fun currentPaidChatLook(repository: PulseRepository, viewer: String, visible: Boolean): PaidChatLook? {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, epoch, viewer) { repository.boundMembership() }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val active = visible && phase.isAtLeast(Lifecycle.State.RESUMED) && epoch != null && bound?.attachmentSessionKey() == epoch
    var receipt by remember(bound, active) { mutableStateOf<ChatLookReceipt?>(null) }
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && bound?.attachmentSessionKey() == epoch &&
        bound?.viewerId == viewer && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    LaunchedEffect(bound, active) {
        if (!active || bound == null) return@LaunchedEffect
        while (current()) {
            val start = SystemClock.elapsedRealtime()
            val fresh = withTimeoutOrNull(4_000) { bound.nativePaidChatTheme().getOrNull() }
            if (!current()) break
            receipt = fresh?.let { ChatLookReceipt(it, start + it.displayForMillis) }
            delay(if (fresh?.canCustomize == true) 15_000 else 60_000)
        }
        receipt = null
    }
    LaunchedEffect(receipt, active) {
        val accepted = receipt ?: return@LaunchedEffect
        delay((accepted.deadline - SystemClock.elapsedRealtime()).coerceAtLeast(0))
        if (receipt === accepted) receipt = null
    }
    return if (active && current() && receipt?.active() == true)
        PaidChatLook.from(receipt?.state?.theme) else null
}

@Composable
internal fun NativePaidChatAppearancePanel(repository: PulseRepository, viewer: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, epoch, viewer) { repository.boundMembership() } ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val resumed = phase.isAtLeast(Lifecycle.State.RESUMED)
    val scope = rememberCoroutineScope()
    var receipt by remember(bound, resumed) { mutableStateOf<ChatLookReceipt?>(null) }
    var busy by remember(bound) { mutableStateOf(false) }
    var requested by remember(bound, resumed) { mutableStateOf<Pair<String,Long>?>(null) }
    var error by remember(bound) { mutableStateOf<String?>(null) }
    var refresh by remember(bound) { mutableStateOf(0) }
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && bound.attachmentSessionKey() == epoch &&
        bound.viewerId == viewer && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    LaunchedEffect(bound, resumed, busy, refresh) {
        if (!resumed || busy) return@LaunchedEffect
        while (current()) {
            val start = SystemClock.elapsedRealtime()
            val state = withTimeoutOrNull(4_000) { bound.nativePaidChatTheme().getOrNull() }
            if (!current()) return@LaunchedEffect
            receipt = state?.let { ChatLookReceipt(it, start + it.displayForMillis) }
            delay(15_000)
        }
    }
    LaunchedEffect(receipt) {
        val accepted = receipt ?: return@LaunchedEffect
        if (accepted.state.canCustomize) {
            delay((accepted.deadline - SystemClock.elapsedRealtime()).coerceAtLeast(0))
            if (receipt === accepted) receipt = null
        }
    }
    val reviewed = receipt?.takeIf { it.active() }
    if (!current() || (reviewed == null && error == null && !busy)) return
    Column(modifier.fillMaxWidth().profileSeasonalPanel().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Paid chat looks", style = MaterialTheme.typography.titleSmall, color = BotanicalChrome.text)
        Text("Only you see this look. Your chat wallpaper and tint stay as they are.",
            style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
        if (reviewed != null) {
            val selected = requested?.takeIf { it.second == reviewed.state.revision }
            val choice = selected?.first ?: reviewed.state.theme
            if (requested != null && selected == null) {
                Text("Chat appearance changed elsewhere. Choose your look again.", color = BotanicalChrome.muted)
            }
            (listOf("standard" to "Default") + PaidChatLook.entries.map { it.wire to it.label }).forEach { (wire, label) ->
                FilterChip(selected = choice == wire, onClick = { requested = wire to reviewed.state.revision },
                    enabled = !busy, label = { Text(label) }, colors = profileBotanicalChipColors())
            }
            PaidChatLook.from(choice)?.let { look ->
                val raisedContrast = app.pulse.ui.LocalPulseHighContrast.current
                Text("Message preview", color = if (raisedContrast) Color.White else look.ink, modifier = Modifier
                    .then(if (raisedContrast) Modifier.background(Color(0xFF191919), RoundedCornerShape(12.dp))
                          else Modifier.background(look.brush(), RoundedCornerShape(12.dp)))
                    .padding(horizontal = 12.dp, vertical = 8.dp))
            }
            Button(enabled = !busy && choice != reviewed.state.theme, onClick = {
                if (busy || !current() || !reviewed.active()) return@Button
                busy = true; error = null
                scope.launch {
                    try {
                        val started = SystemClock.elapsedRealtime()
                        val result = withTimeoutOrNull(6_000) {
                            bound.saveNativePaidChatTheme(choice, reviewed.state.revision).getOrNull()
                        }
                        if (!current()) return@launch
                        if (result == null) {
                            receipt = null
                            error = "Change not confirmed. Review the current look before saving again."
                        } else {
                            receipt = ChatLookReceipt(result, started + result.displayForMillis)
                            requested = null
                        }
                    } finally {
                        busy = false
                    }
                }
            }) { Text(if (busy) "Saving…" else "Apply look") }
        }
        error?.let {
            Text(it, color = MaterialTheme.colorScheme.error)
            TextButton(onClick = { requested = null; error = null; refresh++ }) { Text("Reload look") }
        }
    }
}
