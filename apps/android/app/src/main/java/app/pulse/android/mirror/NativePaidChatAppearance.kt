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

private data class CommunityPreviewReview(
    val state: app.pulse.protocol.NativeFeaturePreview,
    val deadline: Long,
)

@Composable
internal fun NativeCommunityPreviewPanel(repository: PulseRepository, viewer: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, epoch, viewer) { repository.boundMembership() } ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val foreground = phase.isAtLeast(Lifecycle.State.RESUMED)
    val scope = rememberCoroutineScope()
    var review by remember(bound, foreground) { mutableStateOf<CommunityPreviewReview?>(null) }
    var decision by remember(bound, foreground) { mutableStateOf<CommunityPreviewReview?>(null) }
    var busy by remember(bound) { mutableStateOf(false) }
    var notice by remember(bound, foreground) { mutableStateOf<String?>(null) }
    var refresh by remember(bound) { mutableStateOf(0) }
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch &&
        bound.attachmentSessionKey() == epoch && bound.viewerId == viewer &&
        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    LaunchedEffect(bound, foreground, busy, refresh) {
        if (!foreground || busy) return@LaunchedEffect
        while (current()) {
            val began = SystemClock.elapsedRealtime()
            val state = withTimeoutOrNull(4_000) { bound.nativeCommunityPreview().getOrNull() }
            if (!current()) return@LaunchedEffect
            review = state?.takeIf { it.feature != null }?.let { CommunityPreviewReview(it, began + it.displayForMillis) }
            delay(if (review == null) 60_000 else 12_000)
        }
    }
    LaunchedEffect(review?.deadline) {
        val deadline = review?.deadline ?: return@LaunchedEffect
        delay((deadline - SystemClock.elapsedRealtime()).coerceAtLeast(0))
        if (review?.deadline == deadline) { review = null; decision = null }
    }
    val fresh = review?.takeIf { it.deadline > SystemClock.elapsedRealtime() }
    if (!current() || (fresh == null && notice == null && !busy)) return
    Column(modifier.fillMaxWidth().profileSeasonalPanel().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Feature previews", style = MaterialTheme.typography.titleSmall, color = BotanicalChrome.text)
        if (fresh != null) {
            val stage = if (fresh.state.stage == "alpha") "Alpha" else "Early access"
            Text("$stage · Community mentions", color = BotanicalChrome.text)
            Text(if (fresh.state.enabled && fresh.state.eligible) "Preview on. Open a community and select Mentions."
                else if (fresh.state.enabled) "Preview access is paused for your tier. You can still leave it."
                else "See mentions of you in Communities before general release. This does not turn on alerts.",
                style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
            Button(enabled = !busy && (fresh.state.enabled || fresh.state.eligible), onClick = { decision = fresh }) {
                Text(if (busy) "Saving…" else if (fresh.state.enabled) "Leave preview" else "Join preview")
            }
        }
        notice?.let {
            Text(it, style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
            TextButton(onClick = { notice = null; refresh++ }) { Text("Refresh previews") }
        }
    }
    val chosen = decision
    if (chosen != null) {
        val enabling = !chosen.state.enabled
        AlertDialog(onDismissRequest = { decision = null },
            title = { Text(if (enabling) "Join Community mentions preview?" else "Leave Community mentions preview?") },
            text = { Text(if (enabling) "Mentions stay private to you. The preview may change or end, and it won’t add notifications."
                else "You’ll lose preview access to Mentions. Your messages and alert preferences won’t change.") },
            confirmButton = {
                TextButton(enabled = !busy && fresh?.state == chosen.state, onClick = {
                    decision = null
                    if (!current() || review?.state != chosen.state ||
                        SystemClock.elapsedRealtime() >= (review?.deadline ?: 0)) return@TextButton
                    busy = true; notice = null
                    scope.launch {
                        try {
                            val began = SystemClock.elapsedRealtime()
                            val result = withTimeoutOrNull(6_000) {
                                bound.saveNativeCommunityPreview(chosen.state, enabling).getOrNull()
                            }
                            if (current()) {
                                review = result?.let { CommunityPreviewReview(it, began + it.displayForMillis) }
                                if (result == null) notice = "Choice not confirmed. Refresh previews before trying again."
                            }
                        } finally { busy = false }
                    }
                }) { Text(if (enabling) "Join preview" else "Leave preview") }
            }, dismissButton = { TextButton(onClick = { decision = null }) { Text("Cancel") } })
    }
}

private data class LegacyInviteOffer(val invitation: app.pulse.protocol.NativeLegacyInvitation, val deadline: Long)
private data class LegacyInviteChoice(val invitation: app.pulse.protocol.NativeLegacyInvitation, val action: String, val nonce: String)

@Composable
internal fun NativeLegacyInvitationPanel(repository: PulseRepository, viewer: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, viewer, epoch) { repository.boundMembership() } ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val foreground = phase.isAtLeast(Lifecycle.State.RESUMED)
    val scope = rememberCoroutineScope()
    var offer by remember(bound, foreground) { mutableStateOf<LegacyInviteOffer?>(null) }
    var choice by remember(bound, foreground) { mutableStateOf<LegacyInviteChoice?>(null) }
    var lastChoice by remember(bound) { mutableStateOf<LegacyInviteChoice?>(null) }
    var busy by remember(bound) { mutableStateOf(false) }
    var notice by remember(bound) { mutableStateOf<String?>(null) }
    var refresh by remember(bound) { mutableStateOf(0) }
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && bound.attachmentSessionKey() == epoch &&
        bound.viewerId == viewer && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    LaunchedEffect(bound, foreground, busy, refresh) {
        if (!foreground || busy) return@LaunchedEffect
        while (current()) {
            val began = SystemClock.elapsedRealtime()
            val value = withTimeoutOrNull(4_000) { bound.nativeLegacyInvitation().getOrNull() }
            if (!current()) return@LaunchedEffect
            offer = value?.invitation?.let { LegacyInviteOffer(it, began + it.displayForMillis) }
            delay(if (offer == null) 60_000 else 12_000)
        }
    }
    LaunchedEffect(offer?.deadline) {
        val due = offer?.deadline ?: return@LaunchedEffect
        delay((due - SystemClock.elapsedRealtime()).coerceAtLeast(0))
        if (offer?.deadline == due) { offer = null; choice = null }
    }
    if (!current()) return
    val reviewed = offer?.takeIf { it.deadline > SystemClock.elapsedRealtime() }
    if (reviewed == null && notice == null && !busy) return
    Column(modifier.fillMaxWidth().profileSeasonalPanel().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Legacy invitation", style = MaterialTheme.typography.titleSmall, color = BotanicalChrome.text)
        if (reviewed != null) {
            Text("You’ve been invited to Legacy, a lifetime tier with no purchase.", color = BotanicalChrome.text)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf("accept" to "Accept Legacy", "decline" to "Decline").forEach { (operation, label) ->
                    OutlinedButton(enabled = !busy, onClick = {
                        val prior = lastChoice?.takeIf {
                            it.invitation.id == reviewed.invitation.id && it.invitation.revision == reviewed.invitation.revision &&
                                it.action == operation
                        }
                        choice = prior ?: LegacyInviteChoice(reviewed.invitation, operation, java.util.UUID.randomUUID().toString())
                    }) { Text(label) }
                }
            }
        }
        if (busy) LinearProgressIndicator(Modifier.fillMaxWidth())
        notice?.let {
            Text(it, color = BotanicalChrome.muted, style = MaterialTheme.typography.bodySmall)
            TextButton(enabled = !busy, onClick = { notice = null; refresh++ }) { Text("Refresh invitation") }
        }
    }
    val requested = choice ?: return
    val accept = requested.action == "accept"
    AlertDialog(onDismissRequest = { choice = null },
        title = { Text(if (accept) "Accept Legacy membership?" else "Decline this invitation?") },
        text = { Text(if (accept) "Legacy has no charge. Accepting won’t cancel any existing store subscription."
            else "This invitation can’t be accepted after you decline it.") },
        confirmButton = {
            val fresh = reviewed?.invitation?.let { it.id == requested.invitation.id && it.revision == requested.invitation.revision } == true
            TextButton(enabled = !busy && fresh, onClick = {
                choice = null
                if (!current() || !fresh || SystemClock.elapsedRealtime() >= (offer?.deadline ?: 0)) return@TextButton
                busy = true; notice = null; lastChoice = requested
                scope.launch {
                    try {
                        val accepted = withTimeoutOrNull(6_000) {
                            bound.decideNativeLegacyInvitation(requested.invitation, requested.action, requested.nonce)
                        }?.isSuccess == true
                        if (current()) {
                            offer = null
                            notice = if (!accepted) "Decision not confirmed. Refresh Account and check your membership before retrying."
                                else if (accept) "Legacy membership confirmed." else "Invitation declined."
                            if (accepted) lastChoice = null
                        }
                    } finally { busy = false }
                }
            }) { Text(if (accept) "Accept Legacy" else "Decline invitation") }
        }, dismissButton = { TextButton(onClick = { choice = null }) { Text("Cancel") } })
}
