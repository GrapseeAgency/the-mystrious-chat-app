package app.pulse.feature.calls

import app.pulse.ui.pulseAuthoredChromeDp
import app.pulse.ui.pulseAuthoredChromeStyle
import app.pulse.ui.PulseIcons
import app.pulse.ui.LocalPulseUiTheme
import app.pulse.ui.PulseUiTheme
import app.pulse.ui.seasonalModalBase
import app.pulse.ui.pulseInkOnAccent
import app.pulse.ui.seasonalCallSelection
import app.pulse.ui.seasonalControlSurface
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.TextStyle
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.call.CallSnapshot
import app.pulse.domain.model.CallDirection
import app.pulse.domain.model.CallKind
import app.pulse.domain.model.CallState
import app.pulse.ui.initialsOf

/**
 * Wave 3 - the full-screen native call surface. One composable covers the
 * whole machine (incoming ring → outgoing ring → connecting → connected →
 * ended), exactly like the web call-overlay. All actions flow through
 * [CallViewModel] → [CallEngine] → the pure state machine.
 *
 * Wave R1-W2D - REAL video calls: remote video renders full-bleed, the local
 * camera rides a mirrored PiP tile, and video/flip controls appear only when
 * a camera is truly attached (audio-only fallback keeps the voice UI).
 */
@Composable
internal fun callSurface(): Color =
    if (LocalPulseUiTheme.current == PulseUiTheme.GLASS) Color(0xFF181619)
    else seasonalModalBase(Color(0xFF181619))

@Composable
fun CallOverlay(vm: CallViewModel) {
    val snapshot by vm.snapshot.collectAsStateWithLifecycle()
    val micMuted by vm.micMuted.collectAsStateWithLifecycle()
    val audioRoute by vm.audioRoute.collectAsStateWithLifecycle()
    val videoCaptureActive by vm.videoCaptureActive.collectAsStateWithLifecycle()
    val cameraEnabled by vm.cameraEnabled.collectAsStateWithLifecycle()
    val videoNotice by vm.videoNotice.collectAsStateWithLifecycle()

    if (snapshot.state == CallState.IDLE) return

    val isVideoCall = snapshot.kind == CallKind.VIDEO

    var permissionCallId by remember { mutableStateOf<String?>(null) }
    // RECORD_AUDIO (+ CAMERA for video offers) gate - every call answer
    // passes through here and is honest about denial (no mic ⇒ cannot answer;
    // camera denied ⇒ the engine's audio-only fallback keeps the call alive).
    fun finishPermission(granted: Boolean) {
        val requested = permissionCallId
        permissionCallId = null
        if (!canApplyCallPermission(requested, vm.snapshot.value)) return
        if (granted) vm.accept() else vm.decline()
    }
    val micLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission(),
    ) { granted -> finishPermission(granted) }
    val videoAcceptLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions(),
    ) { grants -> finishPermission(grants[android.Manifest.permission.RECORD_AUDIO] == true) }

    Box(
        modifier = Modifier.fillMaxSize()
            .background(callSurface())
            .semantics { contentDescription = "Call screen" },
    ) {
        if (isVideoCall &&
            (snapshot.state == CallState.CONNECTING || snapshot.state == CallState.CONNECTED)
        ) {
            RemoteVideoSurface(vm.engine, Modifier.fillMaxSize())
        }
        Box(Modifier.fillMaxSize().safeDrawingPadding()) {
            Column(
                Modifier.align(Alignment.Center).widthIn(max = 560.dp).fillMaxSize()
                    .padding(horizontal = 12.dp, vertical = 12.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Column(
                    Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState())
                        .padding(horizontal = 5.dp, vertical = 16.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(7.dp),
                ) {
                    PeerAvatar(snapshot.peer?.name)
                    Column(
                        Modifier.background(Color(0xD9000000), RoundedCornerShape(15.dp))
                            .padding(horizontal = 12.dp, vertical = 8.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        Text(snapshot.peer?.name ?: "Unknown", color = Color.White,
                            style = MaterialTheme.typography.headlineSmall, textAlign = TextAlign.Center,
                            modifier = Modifier.semantics { heading() })
                        Text(statusLine(snapshot, micMuted), color = Color(0xFFE0D9D8),
                            style = MaterialTheme.typography.bodyMedium, textAlign = TextAlign.Center)
                    }
                    if (videoNotice != null && snapshot.state != CallState.ENDED) {
                        Text(videoNotice.orEmpty(), color = Color(0xFFFFDFAC), textAlign = TextAlign.Center,
                            style = MaterialTheme.typography.bodySmall,
                            modifier = Modifier.background(Color(0xE62E2019), RoundedCornerShape(12.dp))
                                .padding(horizontal = 12.dp, vertical = 6.dp))
                    }
                    if (isVideoCall && videoCaptureActive &&
                        (snapshot.state == CallState.CONNECTING || snapshot.state == CallState.CONNECTED)
                    ) {
                        LocalVideoPip(vm.engine, Modifier.align(Alignment.End).padding(end = 6.dp))
                    }
                    if (snapshot.state != CallState.INCOMING_RINGING && snapshot.state != CallState.ENDED) {
                        if (videoCaptureActive) CallControlRows {
                            CallButton(
                                icon = if (cameraEnabled) PulseIcons.Video else PulseIcons.VideoSlash,
                                label = if (cameraEnabled) "Camera off" else "Camera on",
                                description = if (cameraEnabled) "Turn camera off" else "Turn camera on",
                                selected = !cameraEnabled,
                            ) { vm.toggleVideo() }
                            CallButton(PulseIcons.FlipCamera, "Switch camera") { vm.switchCamera() }
                        }
                        CallControlRows {
                            CallButton(
                                icon = if (micMuted) PulseIcons.MicOff else PulseIcons.Mic,
                                label = if (micMuted) "Unmute" else "Mute",
                                description = if (micMuted) "Unmute microphone" else "Mute microphone",
                                selected = micMuted,
                            ) { vm.toggleMute() }
                            CallButton(
                                PulseIcons.VolumeUp, audioRoute.output.title, audioRoute.description,
                                selected = audioRoute.output == CallOutput.SPEAKER,
                                enabled = audioRoute.canToggleSpeaker,
                            ) { vm.toggleSpeaker() }
                        }
                    }
                }
                // Accept/Decline, Cancel and End are separate from the scroll above.
                when (snapshot.state) {
                    CallState.INCOMING_RINGING -> CallControlRows {
                        CallButton(PulseIcons.PhoneDown, "Decline", "Decline call", CallTone.Danger) { vm.decline() }
                        CallButton(PulseIcons.Phone, "Accept", "Accept call", CallTone.Accept) {
                            if (permissionCallId != null) return@CallButton
                            permissionCallId = snapshot.callId
                            if (isVideoCall) {
                                videoAcceptLauncher.launch(
                                    arrayOf(
                                        android.Manifest.permission.RECORD_AUDIO,
                                        android.Manifest.permission.CAMERA,
                                    ),
                                )
                            } else {
                                micLauncher.launch(android.Manifest.permission.RECORD_AUDIO)
                            }
                        }
                    }
                    CallState.ENDED -> {
                        CallButton(PulseIcons.PhoneDown, "Dismiss", "Dismiss call summary") { vm.dismiss() }
                    }
                    else -> {
                        val outgoing = snapshot.direction == CallDirection.OUTGOING &&
                            snapshot.state == CallState.OUTGOING_RINGING
                        CallButton(
                            PulseIcons.PhoneDown,
                            if (outgoing) "Cancel call" else "End call",
                            tone = CallTone.Danger,
                        ) {
                            if (snapshot.direction == CallDirection.OUTGOING &&
                                (snapshot.state == CallState.OUTGOING_RINGING)
                            ) {
                                vm.cancel()
                            } else {
                                vm.hangup()
                            }
                        }
                    }
                }
            }
        }
    }
}

private fun statusLine(snapshot: CallSnapshot, micMuted: Boolean): String {
    // Local vals - smart casts across module boundaries are not allowed.
    val error = snapshot.error
    if (!error.isNullOrBlank()) return error
    val summary = snapshot.summary
    if (!summary.isNullOrBlank() && snapshot.state == CallState.ENDED) return summary
    val isVideo = snapshot.kind == CallKind.VIDEO
    return when (snapshot.state) {
        CallState.OUTGOING_RINGING -> "Ringing…"
        // Web parity: the incoming ring says what the WIRE carried
        // (call-overlay.tsx 'Incoming video call' / 'Incoming voice call').
        CallState.INCOMING_RINGING -> if (isVideo) "Incoming video call" else "Incoming voice call"
        CallState.CONNECTING -> "Connecting…"
        CallState.CONNECTED ->
            formatDuration(snapshot.durationSec) + if (micMuted) " · muted" else ""
        else -> ""
    }
}

internal fun formatDuration(totalSec: Long): String {
    val m = totalSec / 60
    val s = totalSec % 60
    return if (m >= 60) "%d:%02d:%02d".format(m / 60, m % 60, s) else "%d:%02d".format(m, s)
}

@Composable
private fun PeerAvatar(name: String?) {
    Box(
        modifier = Modifier
            .size(pulseAuthoredChromeDp(92f))
            .background(seasonalControlSurface(Color(0xFF30282E)), CircleShape),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = initialsOf(name ?: "?").uppercase().take(2).ifBlank { "?" },
            color = seasonalCallSelection(Color(0xFFFFB86B)),
            style = authoredCallChromeStyle(MaterialTheme.typography.headlineMedium),
        )
    }
}

internal enum class CallTone { Neutral, Danger, Accept }

@Composable
internal fun CallControlRows(content: @Composable () -> Unit) {
    // Keep the same authored order and spacing. A short or very narrow phone
    // scrolls the real controls rather than creating a second control row.
    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
        Row(
            modifier = Modifier.horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(9f)),
        ) { content() }
    }
}

/** Only structure/controls use optical type sizes. Peer names and actual call state still scale in the body. */
@Composable
internal fun authoredCallChromeStyle(style: TextStyle): TextStyle = pulseAuthoredChromeStyle(style)

@Composable
internal fun CallButton(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    label: String,
    description: String = label,
    tone: CallTone = CallTone.Neutral,
    selected: Boolean = false,
    enabled: Boolean = true,
    onClick: () -> Unit,
) {
    val surface = when {
        tone == CallTone.Danger -> Color(0xFF9E263B)
        tone == CallTone.Accept -> Color(0xFF99D7B1)
        selected -> seasonalCallSelection(Color(0xFFF1BDA8))
        else -> seasonalControlSurface(Color(0xFF3B3339))
    }
    val ink = if (selected || tone == CallTone.Accept) pulseInkOnAccent(surface) else Color.White
    val shape = RoundedCornerShape(pulseAuthoredChromeDp(16f))
    val raised = app.pulse.ui.LocalPulseHighContrast.current
    Column(
        Modifier.widthIn(min = maxOf(48.dp, pulseAuthoredChromeDp(76f)),
            max = maxOf(48.dp, pulseAuthoredChromeDp(142f))).heightIn(min = 48.dp).clip(shape)
            .clickable(role = Role.Button, enabled = enabled, onClick = onClick)
            .semantics(mergeDescendants = true) {
                contentDescription = description
                if (selected) this.selected = true
            }
            .padding(horizontal = pulseAuthoredChromeDp(4f), vertical = pulseAuthoredChromeDp(3f)),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(4f)),
    ) {
        Box(
            Modifier.size(pulseAuthoredChromeDp(if (tone == CallTone.Neutral) 52f else 60f))
                .background(surface, CircleShape)
                .then(if (raised) Modifier.border(1.5.dp, ink.copy(alpha = 0.72f), CircleShape) else Modifier),
            contentAlignment = Alignment.Center,
        ) {
            Icon(icon, contentDescription = null, tint = if (enabled) ink else ink.copy(alpha = 0.68f),
                modifier = Modifier.size(pulseAuthoredChromeDp(22f)))
        }
        val opticalLabel = authoredCallChromeStyle(MaterialTheme.typography.labelMedium)
        Text(
            label, style = opticalLabel, softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
            color = Color.White.copy(alpha = if (enabled) 1f else 0.76f), textAlign = TextAlign.Center,
            modifier = Modifier.background(Color(0xD9000000), RoundedCornerShape(pulseAuthoredChromeDp(7f)))
                .padding(horizontal = pulseAuthoredChromeDp(5f), vertical = pulseAuthoredChromeDp(3f)).clearAndSetSemantics {},
        )
    }
}
