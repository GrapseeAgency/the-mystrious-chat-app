package app.pulse.feature.calls

import app.pulse.ui.PulseIcons
import app.pulse.ui.seasonalModalBase
import app.pulse.ui.pulseInkOnAccent
import app.pulse.ui.seasonalCallSelection
import app.pulse.ui.seasonalControlSurface
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.background
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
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
        modifier = Modifier
            .fillMaxSize()
            .background(seasonalModalBase(Color(0xE6121212)))
            .semantics { contentDescription = "Call screen" },
    ) {
        // Remote video - full-bleed behind everything (web object-cover parity);
        // renders only when the peer's video track actually arrives.
        if (isVideoCall &&
            (snapshot.state == CallState.CONNECTING || snapshot.state == CallState.CONNECTED)
        ) {
            RemoteVideoSurface(vm.engine, Modifier.fillMaxSize())
        }
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(horizontal = 24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Spacer(Modifier.height(96.dp))
            PeerAvatar(snapshot.peer?.name)
            Spacer(Modifier.height(20.dp))
            Text(
                text = snapshot.peer?.name ?: "Unknown",
                color = Color.White,
                style = MaterialTheme.typography.headlineSmall,
                textAlign = TextAlign.Center,
            )
            Spacer(Modifier.height(8.dp))
            Text(
                text = statusLine(snapshot, micMuted),
                color = Color(0xFFB9B9C0),
                style = MaterialTheme.typography.bodyMedium,
                textAlign = TextAlign.Center,
            )
            // Honest one-shot notice when a wanted video call degraded to
            // voice (web toast 'Camera unavailable - starting a voice call').
            if (videoNotice != null && snapshot.state != CallState.ENDED) {
                Spacer(Modifier.height(10.dp))
                Text(
                    text = videoNotice.orEmpty(),
                    color = Color(0xFFFBBF24),
                    style = MaterialTheme.typography.bodySmall,
                    textAlign = TextAlign.Center,
                    modifier = Modifier
                        .background(Color(0x33FBBF24), RoundedCornerShape(12.dp))
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                )
            }
            Spacer(Modifier.weight(1f))

            when (snapshot.state) {
                CallState.INCOMING_RINGING -> {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(bottom = 72.dp),
                        horizontalArrangement = Arrangement.SpaceEvenly,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        // Decline
                        CallButton(
                            icon = PulseIcons.PhoneDown,
                            description = "Decline call",
                            container = Color(0xFFE11D48),
                        ) { vm.decline() }
                        // Accept - the mic permission must be live to answer;
                        // video offers prompt the camera too (single prompt).
                        CallButton(
                            icon = PulseIcons.Phone,
                            description = "Accept call",
                            container = Color(0xFFFF9F0A), // EMB-B ember accept
                        ) {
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
                }

                CallState.ENDED -> {
                    CallButton(
                        icon = PulseIcons.PhoneDown,
                        description = "Dismiss",
                        container = Color(0xFF3F3F46),
                    ) { vm.dismiss() }
                    Spacer(Modifier.height(72.dp))
                }

                else -> {
                    // Video controls (only when a camera is REALLY attached):
                    // camera toggle + flip - web toggleCamera parity + native flip.
                    if (videoCaptureActive) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(bottom = 18.dp),
                            horizontalArrangement = Arrangement.SpaceEvenly,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            CallButton(
                                icon = if (cameraEnabled) PulseIcons.Video else PulseIcons.VideoSlash,
                                description = if (cameraEnabled) "Turn camera off" else "Turn camera on",
                                container = Color(0xFF3F3F46),
                                selected = !cameraEnabled,
                            ) { vm.toggleVideo() }
                            CallButton(
                                icon = PulseIcons.FlipCamera,
                                description = "Switch camera",
                                container = Color(0xFF3F3F46),
                            ) { vm.switchCamera() }
                        }
                    }
                    Text(
                        text = audioRoute.output.title,
                        color = Color.White.copy(alpha=0.82f),
                        fontSize = 13.sp,
                        modifier = Modifier.padding(bottom=8.dp),
                    )
                    // Active call controls: mute, hangup, and the observed audio route.
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(bottom = 72.dp),
                        horizontalArrangement = Arrangement.SpaceEvenly,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        CallButton(
                            icon = if (micMuted) PulseIcons.MicOff else PulseIcons.Mic,
                            description = if (micMuted) "Unmute microphone" else "Mute microphone",
                            container = Color(0xFF3F3F46),
                                selected = micMuted,
                        ) { vm.toggleMute() }
                        CallButton(
                            icon = PulseIcons.PhoneDown,
                            description = "End call",
                            container = Color(0xFFE11D48),
                        ) {
                            if (snapshot.direction == CallDirection.OUTGOING &&
                                (snapshot.state == CallState.OUTGOING_RINGING)
                            ) {
                                vm.cancel()
                            } else {
                                vm.hangup()
                            }
                        }
                        CallButton(
                            icon = PulseIcons.VolumeUp,
                            description = audioRoute.description,
                            container = Color(0xFF3F3F46),
                            selected = audioRoute.output==CallOutput.SPEAKER,
                            enabled = audioRoute.canToggleSpeaker,
                        ) { vm.toggleSpeaker() }
                    }
                }
            }
        }

        // Local camera PiP - mirrored self-view tile above the controls
        // (web bottom-28 end-4 parity). Hidden when the camera toggle is off.
        if (isVideoCall && videoCaptureActive &&
            (snapshot.state == CallState.CONNECTING || snapshot.state == CallState.CONNECTED)
        ) {
            Box(
                modifier = Modifier
                    .align(Alignment.BottomEnd)
                    .padding(end = 16.dp, bottom = 210.dp),
            ) {
                LocalVideoPip(vm.engine)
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
            .size(112.dp)
            .background(seasonalControlSurface(Color(0xFF2A2A30)), CircleShape),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = initialsOf(name ?: "?").uppercase().take(2).ifBlank { "?" },
            color = seasonalCallSelection(Color(0xFFFFB86B)),
            style = MaterialTheme.typography.headlineMedium,
        )
    }
}

@Composable
private fun CallButton(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    description: String,
    container: Color,
    selected: Boolean = false,
    tint: Color = Color.White,
    enabled:Boolean=true,
    onClick: () -> Unit,
) {
    val neutral = container == Color(0xFF3F3F46)
    val surface = when {
        selected -> seasonalCallSelection(Color.White)
        neutral -> seasonalControlSurface(container)
        else -> container
    }
    val iconInk = if (selected || container == Color(0xFFFF9F0A)) pulseInkOnAccent(surface) else tint
    IconButton(
        onClick = onClick,
        enabled = enabled,
        modifier = Modifier
            .size(72.dp)
            .background(surface, CircleShape)
            .semantics {
                contentDescription = description
                if (selected) this.selected = true
            },
    ) {
        Icon(icon, contentDescription = null, tint = iconInk)
    }
}
