package app.pulse.feature.voice.ui

import app.pulse.ui.pulseAuthoredChromeDp
import app.pulse.ui.pulseAuthoredChromeSp
import app.pulse.ui.pulseAuthoredChromeStyle
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.text.style.TextOverflow
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.Icon
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.feature.voice.VoiceRoomsEngine
import app.pulse.feature.voice.vm.VoiceRoomsViewModel
import app.pulse.ui.LocalPulseUiTheme
import app.pulse.ui.isPulseDarkTheme
import app.pulse.ui.pulseTabBackdrop

/**
 * Wave 5 - the single overlay host for all three room surfaces (the
 * CallOverlay hosting idiom: mounted once next to the call overlay at the
 * shell root; the [VoiceRoomsEngine] surface state selects WHICH surface
 * renders). The compact kind switcher moves between Voice/Stage/Space for
 * the SAME conversation without leaving anything: voice membership survives
 * surface switches (VR-1), stage/space leave on close (ST-7/SP-1) - the
 * engine owns all of that.
 */
@Composable
fun VoiceRoomsOverlay(vm: VoiceRoomsViewModel) {
    val surface by vm.surface.collectAsStateWithLifecycle()
    val voice by vm.voiceState.collectAsStateWithLifecycle()
    val stage by vm.stageState.collectAsStateWithLifecycle()
    val issue by vm.audioIssue.collectAsStateWithLifecycle()
    if (surface == null) {
        if (voice.joined || stage.joined) {
            Box(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing)) {
                Surface(modifier = Modifier.align(Alignment.TopCenter).padding(8.dp),
                    shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surfaceVariant) {
                    Row(Modifier.horizontalScroll(rememberScrollState()).padding(horizontal = pulseAuthoredChromeDp(8f)),
                        verticalAlignment = Alignment.CenterVertically) {
                        TextButton(onClick = {
                            if (stage.joined) vm.openStage(stage.conversationId) else vm.openVoice(voice.conversationId)
                        }, modifier = Modifier.heightIn(min = 48.dp)) {
                            Text(if (stage.joined) "Return to stage" else "Return to voice room",
                                style = pulseAuthoredChromeStyle(MaterialTheme.typography.labelLarge), softWrap = false, maxLines = 1)
                        }
                        TextButton(onClick = { vm.leaveAll() }, modifier = Modifier.heightIn(min = 48.dp)) {
                            Text("Leave", color = MaterialTheme.colorScheme.error,
                                style = pulseAuthoredChromeStyle(MaterialTheme.typography.labelLarge), softWrap = false, maxLines = 1)
                        }
                    }
                }
            }
        }
        return
    }
    val open = surface ?: return
    val dark = isPulseDarkTheme()
    BackHandler { vm.closeSurface() }

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .then(if (dark || LocalPulseUiTheme.current.isSeasonal) Modifier.pulseTabBackdrop(LocalPulseUiTheme.current, dark) else Modifier)
            .windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime))
            .semantics { contentDescription = "Voice rooms overlay" },
    ) {
        RoomKindSwitcher(open, vm)
        Box(Modifier.fillMaxWidth().weight(1f)) {
            when (open.kind) {
                VoiceRoomsEngine.RoomKind.VOICE ->
                    VoiceRoomScreen(conversationId = open.conversationId, vm = vm, onClose = vm::closeSurface, audioIssue = issue)
                VoiceRoomsEngine.RoomKind.STAGE ->
                    StageScreen(conversationId = open.conversationId, vm = vm, onClose = vm::closeSurface, audioIssue = issue)
                VoiceRoomsEngine.RoomKind.SPACE ->
                    SpaceScreen(conversationId = open.conversationId, vm = vm, onClose = vm::closeSurface, audioIssue = issue)
            }
        }
    }
}

/**
 * One bounded viewport for a live surface. When geometry is tight, the same
 * child nodes become reachable via native vertical scroll; the audio warning
 * and roster do not consume the only slot before Join, permission or Leave.
 */
@Composable
internal fun VoiceSurfaceViewport(
    label: String,
    audioIssue: String?,
    body: @Composable ColumnScope.(scrollAll: Boolean, height: Dp) -> Unit,
) {
    BoxWithConstraints(Modifier.fillMaxSize()) {
        val height = maxHeight
        val liveLine = with(LocalDensity.current) { 22.sp.toDp() }
        val scrollAll = voiceSurfaceNeedsScroll(height, pulseAuthoredChromeDp(480f), liveLine, audioIssue != null)
        val scroll = rememberScrollState()
        Column(
            Modifier.fillMaxSize()
                .then(if (scrollAll) Modifier.verticalScroll(scroll) else Modifier)
                .padding(horizontal = pulseAuthoredChromeDp(20f))
                .semantics { contentDescription = label },
        ) {
            if (audioIssue != null) {
                Surface(shape = RoundedCornerShape(pulseAuthoredChromeDp(12f)), color = MaterialTheme.colorScheme.surface,
                    modifier = Modifier.fillMaxWidth().padding(vertical = pulseAuthoredChromeDp(4f))) {
                    Row(Modifier.padding(pulseAuthoredChromeDp(10f))
                        .semantics(mergeDescendants = true) { liveRegion = LiveRegionMode.Polite },
                        horizontalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(8f))) {
                        Icon(app.pulse.ui.PulseIcons.Alert, "Room audio", tint = MaterialTheme.colorScheme.error,
                            modifier = Modifier.size(pulseAuthoredChromeDp(18f)))
                        Text(audioIssue, color = MaterialTheme.colorScheme.onSurface, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
            body(scrollAll, height)
        }
    }
}

/** Body type is native; a warning or measured shortage changes only overflow ownership. */
internal fun voiceSurfaceNeedsScroll(height: Dp, opticalBudget: Dp, nativeLine: Dp, warning: Boolean): Boolean =
    warning || height < maxOf(480.dp, opticalBudget, nativeLine * 18)

@Composable
private fun RoomKindSwitcher(open: VoiceRoomsEngine.OpenSurface, vm: VoiceRoomsViewModel) {
    BoxWithConstraints(Modifier.fillMaxWidth().padding(horizontal = pulseAuthoredChromeDp(12f), vertical = pulseAuthoredChromeDp(8f))) {
        val gap = pulseAuthoredChromeDp(6f)
        val minOptical = maxOf(48.dp, pulseAuthoredChromeDp(58f))
        val scroll = maxWidth < minOptical * 3 + gap * 2
        Row(
            Modifier.fillMaxWidth().selectableGroup()
                .then(if (scroll) Modifier.horizontalScroll(rememberScrollState()) else Modifier),
            horizontalArrangement = Arrangement.spacedBy(gap),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            for (kind in VoiceRoomsEngine.RoomKind.entries) {
                val active = kind == open.kind
                val label = when (kind) {
                    VoiceRoomsEngine.RoomKind.VOICE -> "Voice"
                    VoiceRoomsEngine.RoomKind.STAGE -> "Stage"
                    VoiceRoomsEngine.RoomKind.SPACE -> "Space"
                }
                Surface(
                    shape = RoundedCornerShape(999.dp),
                    color = if (active) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant,
                    contentColor = if (active) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = (if (scroll) Modifier.width(minOptical) else Modifier.weight(1f)).heightIn(min = 48.dp)
                        .semantics {
                            contentDescription = "Switch to the $label surface"
                            stateDescription = if (active) "Active surface" else "Inactive surface"
                        }
                        .selectable(selected = active, role = Role.Tab) {
                            if (!active) when (kind) {
                                VoiceRoomsEngine.RoomKind.VOICE -> vm.openVoice(open.conversationId)
                                VoiceRoomsEngine.RoomKind.STAGE -> vm.openStage(open.conversationId)
                                VoiceRoomsEngine.RoomKind.SPACE -> vm.openSpace(open.conversationId)
                            }
                        },
                ) {
                    Text(label, fontSize = pulseAuthoredChromeSp(12f), lineHeight = pulseAuthoredChromeSp(16f),
                        softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis, fontWeight = FontWeight.Medium,
                        modifier = Modifier.padding(horizontal = pulseAuthoredChromeDp(10f), vertical = pulseAuthoredChromeDp(12f)))
                }
            }
        }
        // Opening a switcher says nothing about a live seat.
    }
}
