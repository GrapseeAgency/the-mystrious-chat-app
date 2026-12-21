package app.pulse.feature.voice.ui

import app.pulse.ui.pulseAuthoredChromeDp
import app.pulse.ui.pulseAuthoredChromeSp
import app.pulse.ui.pulseAuthoredChromeStyle
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.heightIn
import androidx.compose.ui.text.style.TextOverflow
import app.pulse.ui.PulseIcons
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.feature.voice.VoiceRoomsEngine
import app.pulse.feature.voice.engine.VoiceRoomStateMachine
import app.pulse.feature.voice.vm.VoiceRoomsViewModel
import app.pulse.ui.PulsePalette
import app.pulse.ui.initialsOf

/**
 * Wave 5 - the voice room surface (walkie-talkie PTT, spec §1.1 VR-1..VR-10):
 * roster tiles with speaking glow, the big hold/tap PTT button, mute gate +
 * banner, live captions (persisted toggle), honest connection/error states
 * and the "never recorded or stored" footer contract.
 */
@Composable
fun VoiceRoomScreen(
    conversationId: String,
    vm: VoiceRoomsViewModel,
    onClose: () -> Unit,
    audioIssue: String? = null,
) {
    val state by vm.voiceState.collectAsStateWithLifecycle()
    val captions by vm.captions.collectAsStateWithLifecycle()
    val captionsOn by vm.captionsEnabled.collectAsStateWithLifecycle()
    val relayConnected by vm.connected.collectAsStateWithLifecycle()

    val micEnabled by vm.microphoneEnabled.collectAsStateWithLifecycle()
    val stage by vm.stageState.collectAsStateWithLifecycle()
    val maySpeak = !stage.joined || stage.canTransmit

    VoiceSurfaceViewport("Voice room", audioIssue) { scrollAll, _ ->
        Spacer(Modifier.height(12.dp))
        Row(verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onClose) {
                Icon(PulseIcons.ChevronLeft, contentDescription = "Close voice room")
            }
            Spacer(Modifier.width(6.dp))
            Column(Modifier.weight(1f)) {
                Text("Voice room", style = pulseAuthoredChromeStyle(MaterialTheme.typography.titleMedium),
                    softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis, fontWeight = FontWeight.SemiBold)
                Text(
                    connectionLine(state, relayConnected),
                    style = pulseAuthoredChromeStyle(MaterialTheme.typography.labelMedium),
                    softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
                    color = if (relayConnected) PulsePalette.Emerald else MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        Spacer(Modifier.height(16.dp))

        when {
            state.status == VoiceRoomStateMachine.Status.ERROR -> {
                ErrorPanel(
                    message = state.error ?: "The room is unreachable right now.",
                    onRetry = { vm.joinVoice(conversationId) },
                    modifier = if (scrollAll) Modifier else Modifier.weight(1f),
                )
            }

            !state.joined || state.status == VoiceRoomStateMachine.Status.JOINING -> {
                Column(
                    (if (scrollAll) Modifier else Modifier.weight(1f)).fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    if (state.status == VoiceRoomStateMachine.Status.JOINING) {
                        Text("Syncing roster…", color = MaterialTheme.colorScheme.onSurfaceVariant)
                    } else {
                        Text(
                            "Talk in real time - hold to speak, release to listen.",
                            textAlign = TextAlign.Center,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        Spacer(Modifier.height(20.dp))
                        Button(
                            onClick = { vm.joinVoice(conversationId) },
                            modifier = Modifier
                                .height(48.dp)
                                .semantics { contentDescription = "Join the voice room" },
                        ) {
                            Icon(PulseIcons.Waveform, contentDescription = null, Modifier.size(18.dp))
                            Spacer(Modifier.width(8.dp))
                            Text("Join voice room")
                        }
                    }
                }
            }

            else -> {
                if (state.micMuted) {
                    Surface(
                        color = Color(0x1AF59E0B),
                        contentColor = PulsePalette.Amber,
                        shape = RoundedCornerShape(10.dp),
                        modifier = Modifier.fillMaxWidth().semantics { contentDescription = "Mic is muted" },
                    ) {
                        Text(
                            "Mic is muted",
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Medium,
                            modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                        )
                    }
                    Spacer(Modifier.height(12.dp))
                }

                RosterList(state, if (scrollAll) Modifier else Modifier.weight(1f, fill = false), internalScroll = !scrollAll)

                if (captionsOn) {
                    Spacer(Modifier.height(12.dp))
                    CaptionStrip(captions)
                    if (!vm.canGenerateCaptions()) {
                        Text("Listening only: show captions shared by other speakers.",
                            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }

                Spacer(Modifier.height(16.dp))
                MicrophonePermissionButton(vm, conversationId, maySpeak)
                ControlsRow(
                    state = state,
                    pttAllowed = micEnabled && maySpeak,
                    captionsOn = captionsOn,
                    onToggleMute = { vm.setMuted(!state.micMuted) },
                    onToggleCaptions = { vm.setCaptions(!captionsOn) },
                    onPttDown = vm::pttDown,
                    onPttUp = vm::pttUp,
                    onPttCancel = vm::cancelPtt,
                )
                Spacer(Modifier.height(16.dp))
                OutlinedButton(
                    onClick = vm::leaveVoice,
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(48.dp)
                        .semantics { contentDescription = "Leave the voice room" },
                ) { Text("Leave voice room") }
                Spacer(Modifier.height(12.dp))
            }
        }

        if (!scrollAll) Spacer(Modifier.weight(1f))
        Text(
            "Hold to talk · tap to latch · audio is streamed live and not saved",
            fontSize = 11.sp,
            textAlign = TextAlign.Center,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.fillMaxWidth().padding(bottom = 24.dp),
        )
    }
}

@Composable
private fun RosterList(state: VoiceRoomStateMachine.State, modifier: Modifier = Modifier, internalScroll: Boolean = true) {
    Column(
        modifier
            .fillMaxWidth()
            .then(if (internalScroll) Modifier.verticalScroll(rememberScrollState()) else Modifier),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        if (state.roster.isEmpty()) {
            Text(
                "Syncing roster…",
                fontSize = 13.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.fillMaxWidth().padding(vertical = 18.dp),
                textAlign = TextAlign.Center,
            )
        }
        for (peer in state.roster) {
            val speaking = peer.id in state.speakingIds
            val tileDescription = "${peer.name} ${if (speaking) "is speaking" else "is silent"}"
            Row(
                Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(14.dp))
                    .background(MaterialTheme.colorScheme.surface)
                    .border(
                        width = if (speaking) 2.dp else 1.dp,
                        color = if (speaking) PulsePalette.Emerald else MaterialTheme.colorScheme.outline.copy(alpha = 0.25f),
                        shape = RoundedCornerShape(14.dp),
                    )
                    .padding(horizontal = 12.dp, vertical = 10.dp)
                    .semantics { contentDescription = tileDescription },
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Box(
                    Modifier
                        .size(36.dp)
                        .background(if (speaking) PulsePalette.Emerald else MaterialTheme.colorScheme.surfaceVariant, CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        initialsOf(peer.name).uppercase().take(2),
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = Color.White,
                    )
                }
                Spacer(Modifier.width(10.dp))
                Text(peer.name, Modifier.weight(1f), maxLines = 1)
                if (speaking) {
                    Box(
                        Modifier
                            .size(10.dp)
                            .background(PulsePalette.Emerald, CircleShape),
                    )
                }
            }
        }
    }
}

@Composable
private fun CaptionStrip(captions: List<VoiceRoomsEngine.VoiceCaption>) {
    Surface(
        color = MaterialTheme.colorScheme.surface,
        shape = RoundedCornerShape(12.dp),
        modifier = Modifier.fillMaxWidth().semantics { contentDescription = "Live captions" },
    ) {
        Column(Modifier.padding(horizontal = 12.dp, vertical = 10.dp)) {
            Text(
                "Live captions",
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.height(6.dp))
            if (captions.isEmpty()) {
                Text(
                    "Captions appear as people talk.",
                    fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            } else {
                for (caption in captions.takeLast(3)) {
                    Text(
                        text = "${caption.name}: ${caption.text}",
                        fontSize = 13.sp,
                        maxLines = 1,
                        modifier = Modifier.padding(vertical = 2.dp),
                    )
                }
            }
        }
    }
}

@Composable
private fun ControlsRow(
    state: VoiceRoomStateMachine.State,
    captionsOn: Boolean,
    pttAllowed: Boolean,
    onToggleMute: () -> Unit,
    onToggleCaptions: () -> Unit,
    onPttDown: () -> Unit,
    onPttUp: (Long) -> Unit,
    onPttCancel: () -> Unit,
) {
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val button = maxOf(48.dp, pulseAuthoredChromeDp(112f))
        val scroll = maxWidth < 96.dp + button
        Row(Modifier.fillMaxWidth().then(if (scroll) Modifier.horizontalScroll(rememberScrollState()) else Modifier),
            verticalAlignment = Alignment.CenterVertically) {
        IconButton(
            onClick = onToggleMute,
            modifier = Modifier
                .size(48.dp)
                .semantics {
                    contentDescription = if (state.micMuted) "Unmute microphone" else "Mute microphone"
                },
        ) {
            Icon(
                if (state.micMuted) PulseIcons.MicOff else PulseIcons.Mic,
                contentDescription = null,
                tint = if (state.micMuted) PulsePalette.Rose else MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Spacer(if (scroll) Modifier.width(pulseAuthoredChromeDp(4f)) else Modifier.weight(1f))
        PttButton(state = state, enabled = state.pttEnabled && pttAllowed, onDown = onPttDown, onUp = onPttUp, onCancel = onPttCancel)
        Spacer(if (scroll) Modifier.width(pulseAuthoredChromeDp(4f)) else Modifier.weight(1f))
        Surface(
            shape = RoundedCornerShape(999.dp),
            color = if (captionsOn) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant,
            contentColor = if (captionsOn) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier
                .size(48.dp)
                .clickable(onClick = onToggleCaptions)
                .semantics {
                    contentDescription = if (captionsOn) "Turn captions off" else "Turn captions on"
                    stateDescription = if (captionsOn) "Captions on" else "Captions off"
                },
        ) {
            Box(contentAlignment = Alignment.Center) {
                Text("CC", fontSize = 13.sp, fontWeight = FontWeight.Bold)
            }
        }
        }
    }
}

/**
 * The PTT button - hold ≥260ms talks (stop on release), a tap LATCHES (and a
 * latched tap stops). Disabled honestly when muted / not joined / offline.
 * The aria-equivalent [stateDescription] mirrors the transmit state (VR-3).
 */
@Composable
private fun PttButton(
    state: VoiceRoomStateMachine.State,
    enabled: Boolean,
    onDown: () -> Unit,
    onUp: (Long) -> Unit,
    onCancel: () -> Unit,
) {
    val label = when {
        state.transmitting -> "Release to stop"
        !enabled -> "Push to talk unavailable"
        else -> "Hold to talk"
    }
    Box(
        modifier = Modifier
            .size(maxOf(48.dp, pulseAuthoredChromeDp(112f)))
            .clip(CircleShape)
            .background(if (state.transmitting) PulsePalette.Rose else PulsePalette.EmeraldDeep)
            .then(Modifier.pttHoldGesture(enabled, onDown, onUp, onCancel))
            .semantics {
                contentDescription = "Push to talk"
                stateDescription = if (state.transmitting) "Transmitting" else "Silent"
            },
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Icon(
                PulseIcons.Waveform,
                contentDescription = null,
                tint = Color.White,
                modifier = Modifier.size(pulseAuthoredChromeDp(28f)),
            )
            Spacer(Modifier.height(4.dp))
            Text(label, color = Color.White, fontSize = pulseAuthoredChromeSp(12f), lineHeight = pulseAuthoredChromeSp(16f), fontWeight = FontWeight.Medium, textAlign = TextAlign.Center)
        }
    }
}

@Composable
private fun ErrorPanel(message: String, onRetry: () -> Unit, modifier: Modifier = Modifier) {
    Column(
        modifier.fillMaxWidth(),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center,
    ) {
        Surface(color = Color(0x1AE11D48), shape = RoundedCornerShape(12.dp)) {
            Text(
                message,
                color = Color(0xFFE11D48),
                fontSize = 13.sp,
                modifier = Modifier.padding(12.dp),
            )
        }
        Spacer(Modifier.height(16.dp))
        Button(
            onClick = onRetry,
            modifier = Modifier.height(48.dp).semantics { contentDescription = "Try again" },
        ) {
            Icon(PulseIcons.Refresh, contentDescription = null, Modifier.size(18.dp))
            Spacer(Modifier.width(8.dp))
            Text("Try again")
        }
    }
}

/** Honest connection line (VR-8): connected / connecting / reconnecting / standby.
 *  Precedence parity with iOS: the FIRST dial says "Connecting…", only an
 *  established seat with a dropped relay says "Reconnecting…". */
internal fun connectionLine(state: VoiceRoomStateMachine.State, relayConnected: Boolean): String = when {
    state.status == VoiceRoomStateMachine.Status.ERROR -> "Connection problem"
    state.status == VoiceRoomStateMachine.Status.JOINING -> "Connecting…"
    !relayConnected && state.joined -> "Reconnecting…"
    !relayConnected -> "Standby"
    state.status == VoiceRoomStateMachine.Status.JOINED -> "Connected"
    else -> "Standby"
}
