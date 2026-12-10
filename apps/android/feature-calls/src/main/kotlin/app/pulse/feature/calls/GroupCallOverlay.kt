package app.pulse.feature.calls

import app.pulse.ui.PulseIcons
import app.pulse.ui.seasonalModalBase
import app.pulse.ui.pulseInkOnAccent
import app.pulse.ui.seasonalCallSelection
import app.pulse.ui.seasonalControlSurface
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.TextButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.setValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.mutableStateOf
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.ui.platform.LocalDensity
import app.pulse.ui.LocalPulseHighContrast
import app.pulse.ui.LocalPulseUiTheme
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.model.CallKind
import app.pulse.domain.model.GroupCallMember
// R8 Task 3-c - the pure mesh kernels (duration format + banner copy).
import app.pulse.protocol.GroupCallMesh
import app.pulse.ui.PulseAvatar
import app.pulse.ui.PulsePalette
import org.webrtc.EglBase
import org.webrtc.VideoTrack

/**
 * R8 Task 3-c - the full-screen native GROUP call surface, mirroring the web
 * GroupCallOverlay + GroupCallRingBanner (group-call-overlay.tsx:745-979):
 * participant grid (avatar tiles + remote video for video calls), self tile
 * with mic/camera state, header (title · duration · member count), honest
 * error/ended cards, and the emerald ring/ongoing banners.
 */

/** Web avatar palette names → hex (web user color tokens, ui-theme tokens). */
internal fun groupColorHex(name: String?): String? = when (name?.lowercase()) {
    "emerald" -> "#10B981"
    "teal" -> "#14B8A6"
    "violet" -> "#8B5CF6"
    "rose" -> "#FB7185"
    "amber" -> "#F59E0B"
    "cyan" -> "#06B6D4"
    "sky" -> "#0EA5E9"
    "zinc" -> "#71717A"
    else -> null
}

@Composable
fun GroupCallOverlay(vm: GroupCallViewModel) {
    val audioRoute by vm.audioRoute.collectAsStateWithLifecycle()
    val snapshot by vm.snapshot.collectAsStateWithLifecycle()
    val localVideo by vm.localVideoTrack.collectAsStateWithLifecycle()
    val remoteVideos by vm.remoteVideoTracks.collectAsStateWithLifecycle()

    // Idle with no cards → nothing to render (web :755).
    if (snapshot.phase == GroupCallEngine.UiPhase.IDLE && snapshot.error == null && snapshot.summary == null) return

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(seasonalModalBase(Color(0xD9000000)))
            .semantics { contentDescription = "Group call" },
    ) {
        Column(Modifier.fillMaxSize()) {
            // header (web :775-790)
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 20.dp, vertical = 20.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(Modifier.weight(1f)) {
                    Text(
                        text = snapshot.title.ifBlank { "Group call" },
                        color = Color.White,
                        fontSize = 15.sp,
                        fontWeight = FontWeight.SemiBold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = groupStatusLine(snapshot),
                        color = Color(0x99FFFFFF),
                        fontSize = 12.sp,
                    )
                }
                // Member-count chip (web :786-789).
                Row(
                    Modifier
                        .clip(RoundedCornerShape(999.dp))
                        .background(Color(0x1AFFFFFF))
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        PulseIcons.Users,
                        contentDescription = null,
                        tint = Color(0xCCFFFFFF),
                        modifier = Modifier.size(14.dp),
                    )
                    Spacer(Modifier.width(5.dp))
                    Text(
                        text = if (snapshot.members.isEmpty()) "…" else "${snapshot.members.size}",
                        color = Color(0xCCFFFFFF),
                        fontSize = 12.sp,
                    )
                }
            }

            // body: error card / ended card / the participant grid
            Box(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 16.dp)) {
                val error = snapshot.error
                val summary = snapshot.summary
                when {
                    error != null -> HonestCard(text = error, actionLabel = "Close") { vm.dismissError() }
                    snapshot.phase == GroupCallEngine.UiPhase.ENDED && summary != null ->
                        HonestCard(text = summary, actionLabel = "Done") { vm.dismissSummary() }
                    else -> ParticipantGrid(
                        snapshot = snapshot,
                        localVideo = localVideo,
                        remoteVideos = remoteVideos,
                        eglContext = vm.engine.eglBaseContext,
                    )
                }
            }

            // controls (web :860-891): mic · leave · camera
            if (snapshot.phase != GroupCallEngine.UiPhase.ENDED && snapshot.error == null) {
                androidx.compose.material3.TextButton(
                    enabled=audioRoute.canToggleSpeaker,
                    onClick={vm.toggleSpeaker()},
                    modifier=Modifier.align(Alignment.CenterHorizontally)
                        .semantics{contentDescription=audioRoute.description},
                ){
                    Icon(PulseIcons.VolumeUp,contentDescription=null,tint=Color.White.copy(alpha=0.72f))
                    Spacer(Modifier.width(8.dp))
                    Text(audioRoute.output.title,color=Color.White.copy(alpha=0.84f))
                }
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 24.dp, vertical = 28.dp),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    GroupCallButton(
                        icon = if (snapshot.micEnabled) PulseIcons.Mic else PulseIcons.MicOff,
                        description = if (snapshot.micEnabled) "Mute mic" else "Unmute mic",
                        container = seasonalControlSurface(Color(0x26FFFFFF)),
                        selected = !snapshot.micEnabled,
                    ) { vm.toggleMic() }
                    Spacer(Modifier.width(18.dp))
                    GroupCallButton(
                        icon = PulseIcons.PhoneDown,
                        description = "Leave call",
                        container = Color(0xFFEF4444),
                        size = 64.dp,
                    ) { vm.leaveCall() }
                    Spacer(Modifier.width(18.dp))
                    GroupCallButton(
                        icon = if (snapshot.cameraEnabled) PulseIcons.Video else PulseIcons.VideoSlash,
                        description = if (snapshot.cameraEnabled) "Turn camera off" else "Turn camera on",
                        container = seasonalControlSurface(Color(0x26FFFFFF)),
                        selected = !snapshot.cameraEnabled,
                        enabled = snapshot.kind == CallKind.VIDEO,
                    ) { vm.toggleCamera() }
                }
            } else {
                Spacer(Modifier.height(84.dp))
            }
        }

        // Front ⇄ back flip (native bonus, web has no equivalent).
        if (localVideo != null && snapshot.cameraEnabled &&
            snapshot.phase == GroupCallEngine.UiPhase.ACTIVE
        ) {
            IconButton(
                onClick = { vm.switchCamera() },
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(top = 64.dp, end = 16.dp)
                    .size(40.dp)
                    .background(Color(0x26FFFFFF), CircleShape)
                    .semantics { contentDescription = "Switch camera" },
            ) {
                Icon(PulseIcons.FlipCamera, contentDescription = null, tint = Color.White)
            }
        }
    }
}

@Composable
private fun ParticipantGrid(
    snapshot: GroupCallEngine.Snapshot,
    localVideo: VideoTrack?,
    remoteVideos: Map<String, VideoTrack>,
    eglContext: EglBase.Context,
) {
    // Roster INCLUDING me (engine stamps meId); empty roster still shows the
    // honest self tile (web :758).
    val roster = snapshot.members.ifEmpty {
        listOf(GroupCallMember(id = snapshot.meId, name = "You", color = "emerald"))
    }
    val remoteMembers = roster.filter { it.id != snapshot.meId }

    LazyVerticalGrid(
        columns = GridCells.Fixed(2),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
        modifier = Modifier.fillMaxSize(),
    ) {
        // Self tile (web :816-828) - video when a camera is really attached.
        item(key = "self") {
            ParticipantTile(label = "You", micMuted = !snapshot.micEnabled) {
                if (snapshot.kind == CallKind.VIDEO && localVideo != null && snapshot.cameraEnabled) {
                    VideoRenderer(
                        track = localVideo,
                        eglBaseContext = eglContext,
                        mirrored = true,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    TileAvatar(name = "You", colorHex = null, modifier = Modifier.align(Alignment.Center))
                }
            }
        }
        // Remote tiles (audio-only members keep honest avatar tiles, web :829-849).
        items(remoteMembers, key = { it.id }) { member ->
            ParticipantTile(label = member.name, micMuted = false) {
                val track = remoteVideos[member.id]
                if (snapshot.kind == CallKind.VIDEO && track != null) {
                    VideoRenderer(
                        track = track,
                        eglBaseContext = eglContext,
                        mirrored = false,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    TileAvatar(
                        name = member.name,
                        colorHex = groupColorHex(member.color),
                        modifier = Modifier.align(Alignment.Center),
                    )
                }
            }
        }
        if (snapshot.phase == GroupCallEngine.UiPhase.JOINING) {
            item(key = "joining") {
                Box(
                    Modifier
                        .fillMaxWidth()
                        .aspectRatio(3f / 4f)
                        .clip(RoundedCornerShape(24.dp))
                        .border(1.dp, Color(0x40FFFFFF), RoundedCornerShape(24.dp))
                        .background(seasonalControlSurface(Color(0x0DFFFFFF))),
                    contentAlignment = Alignment.Center,
                ) {
                    Text("Connecting…", color = Color(0x99FFFFFF), fontSize = 12.sp)
                }
            }
        }
    }
}

@Composable
private fun TileAvatar(name: String, colorHex: String?, modifier: Modifier = Modifier) {
    PulseAvatar(name = name, colorHex = colorHex, size = 56.dp, modifier = modifier)
}

/** One participant tile - video fill or centered avatar + name strip (web :816-849). */
@Composable
private fun ParticipantTile(
    label: String,
    micMuted: Boolean,
    content: @Composable BoxScope.() -> Unit,
) {
    Box(
        Modifier
            .fillMaxWidth()
            .aspectRatio(3f / 4f)
            .clip(RoundedCornerShape(24.dp))
            .border(1.dp, Color(0x26FFFFFF), RoundedCornerShape(24.dp))
            .background(seasonalControlSurface(Color(0x0DFFFFFF))),
    ) {
        content()
        Row(
            Modifier
                .align(Alignment.BottomCenter)
                .fillMaxWidth()
                .background(
                    Brush.verticalGradient(listOf(Color.Transparent, Color(0xB3000000))),
                )
                .padding(horizontal = 12.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = label,
                color = Color.White,
                fontSize = 12.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            if (micMuted) {
                Icon(
                    PulseIcons.MicOff,
                    contentDescription = "Mic muted",
                    tint = Color(0xFFFDA4AF),
                    modifier = Modifier.size(14.dp),
                )
            }
        }
    }
}

/** Honest glass card - the error/ended surfaces (web :793-812). */
@Composable
private fun HonestCard(text: String, actionLabel: String, onAction: () -> Unit) {
    val actionFill = seasonalCallSelection(Color(0x26FFFFFF))
    val actionInk = if (actionFill.alpha < 1f) Color.White else pulseInkOnAccent(actionFill)
    Column(
        Modifier
            .fillMaxWidth()
            .padding(top = 32.dp)
            .clip(RoundedCornerShape(24.dp))
            .border(1.dp, Color(0x26FFFFFF), RoundedCornerShape(24.dp))
            .background(seasonalControlSurface(Color(0x1AFFFFFF)))
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(
            text = text,
            color = Color.White,
            fontSize = 14.sp,
            textAlign = TextAlign.Center,
        )
        Spacer(Modifier.height(20.dp))
        Box(
            Modifier
                .heightIn(min = 48.dp)
                .clip(RoundedCornerShape(999.dp))
                .background(actionFill)
                .clickable(onClick = onAction)
                .padding(horizontal = 20.dp, vertical = 10.dp)
                .semantics { contentDescription = actionLabel },
            contentAlignment = Alignment.Center,
        ) {
            Text(actionLabel, color = actionInk, fontSize = 14.sp, fontWeight = FontWeight.Medium)
        }
    }
}

@Composable
private fun GroupCallButton(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    description: String,
    container: Color,
    selected: Boolean = false,
    tint: Color = Color.White,
    size: androidx.compose.ui.unit.Dp = 56.dp,
    enabled: Boolean = true,
    onClick: () -> Unit,
) {
    val fill = if (selected) seasonalCallSelection(Color.White) else container
    IconButton(
        onClick = onClick,
        enabled = enabled,
        modifier = Modifier
            .size(size)
            .background(if (enabled) fill else fill.copy(alpha = 0.3f), CircleShape)
            .semantics {
                contentDescription = description
                if (selected) this.selected = true
            },
    ) {
        Icon(icon, contentDescription = null, tint = if (selected && enabled) pulseInkOnAccent(fill) else tint)
    }
}

/** Header status line - phase-aware (web :778-784). */
internal fun groupStatusLine(snapshot: GroupCallEngine.Snapshot): String {
    val summary = snapshot.summary
    if (snapshot.phase == GroupCallEngine.UiPhase.ENDED && !summary.isNullOrBlank()) return summary
    return when (snapshot.phase) {
        GroupCallEngine.UiPhase.JOINING -> "Connecting…"
        GroupCallEngine.UiPhase.ACTIVE ->
            "${if (snapshot.kind == CallKind.VIDEO) "Video" else "Voice"} call · " +
                GroupCallMesh.formatDuration(snapshot.durationSec)
        else -> summary.orEmpty()
    }
}

/** The incoming-ring + ongoing banners (web GroupCallRingBanner :899-979). */
@Composable
fun GroupCallBanner(vm: GroupCallViewModel, modifier: Modifier = Modifier) {
    val snapshot by vm.snapshot.collectAsStateWithLifecycle()
    val ring = snapshot.ring
    val context = androidx.compose.ui.platform.LocalContext.current
    var pendingPermission by remember { mutableStateOf<Triple<String, GroupCallEngine.Ring?, String>?>(null) }
    val permissions = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { grants ->
        val request = pendingPermission
        pendingPermission = null
        val current = vm.snapshot.value
        if (request != null && current.meId == request.first && current.phase == GroupCallEngine.UiPhase.IDLE) {
            val sameTarget = if (request.second != null) current.ring == request.second
                else current.ongoingElsewhere && vm.engine.openConversationId == request.third
            if (sameTarget) {
                if (grants[android.Manifest.permission.RECORD_AUDIO] == true) {
                    if (request.second != null) vm.joinCall() else vm.joinOngoing()
                } else android.widget.Toast.makeText(context, "Microphone permission is needed to join.", android.widget.Toast.LENGTH_SHORT).show()
            }
        }
    }
    fun requestJoin(incoming: Boolean) {
        if (pendingPermission != null) return
        pendingPermission = Triple(snapshot.meId, if (incoming) ring else null, vm.engine.openConversationId)
        val kind = if (incoming) ring?.kind else snapshot.ongoingKind
        permissions.launch(if (kind == CallKind.VIDEO) arrayOf(android.Manifest.permission.RECORD_AUDIO, android.Manifest.permission.CAMERA)
            else arrayOf(android.Manifest.permission.RECORD_AUDIO))
    }
    Box(modifier = modifier) {
        if (ring != null && snapshot.phase == GroupCallEngine.UiPhase.IDLE) {
            BannerRow(
                headline = GroupCallMesh.ringTitle(ring.title, ring.caller.name),
                subtitle = GroupCallMesh.ringSubtitle(ring.kind.wire, ring.caller.name),
                ignoreLabel = "Ignore",
                actionLabel = "Join",
                onIgnore = { vm.dismissRing() },
                onJoin = { requestJoin(incoming = true) },
                joinDescription = "Join group call",
            )
            return@Box
        }
        if (snapshot.ongoingElsewhere && snapshot.phase == GroupCallEngine.UiPhase.IDLE) {
            BannerRow(
                headline = GroupCallMesh.ongoingTitle(snapshot.ongoingMembers.size),
                // Domain roster → wire DTO shim (GroupCallMesh is pure :protocol).
                subtitle = GroupCallMesh.ongoingNames(
                    snapshot.ongoingMembers.map {
                        app.pulse.protocol.GroupCallMemberDto(id = it.id, name = it.name, color = it.color, avatar = it.avatar)
                    },
                ),
                ignoreLabel = "Ignore",
                actionLabel = "Join",
                onIgnore = { vm.ignoreOngoing() },
                onJoin = { requestJoin(incoming = false) },
                joinDescription = "Join ongoing group call",
            )
        }
    }
}

@Composable
private fun BannerRow(
    headline: String,
    subtitle: String,
    ignoreLabel: String,
    actionLabel: String,
    onIgnore: () -> Unit,
    onJoin: () -> Unit,
    joinDescription: String,
) {
    val scheme = MaterialTheme.colorScheme
    val signal = if (LocalPulseUiTheme.current.isSeasonal) scheme.primary else PulsePalette.Emerald
    val shape = RoundedCornerShape(16.dp)
    val raised = LocalPulseHighContrast.current
    val ignore: @Composable () -> Unit = {
        TextButton(onClick = onIgnore, modifier = Modifier.heightIn(min = 48.dp)) {
            Text(ignoreLabel, color = scheme.onSurface)
        }
    }
    val join: @Composable () -> Unit = {
        Button(onClick = onJoin,
            colors = ButtonDefaults.buttonColors(containerColor = signal, contentColor = pulseInkOnAccent(signal)),
            modifier = Modifier.heightIn(min = 48.dp).semantics { contentDescription = joinDescription }) {
            Text(actionLabel)
        }
    }
    Surface(modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp)
        .border(if (raised) 2.dp else 1.dp, scheme.outline, shape), shape = shape, color = scheme.surface) {
        BoxWithConstraints(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp)) {
            val fontScale = LocalDensity.current.fontScale
            val stack = maxWidth < 355.dp || fontScale > 1.15f
            val copy: @Composable (Modifier) -> Unit = { layout ->
                Row(layout, verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (fontScale <= 1.40f) {
                        Box(Modifier.size(36.dp).background(scheme.primaryContainer, CircleShape),
                            contentAlignment = Alignment.Center) {
                            Icon(PulseIcons.Phone, null, tint = scheme.onPrimaryContainer, modifier = Modifier.size(18.dp))
                        }
                    }
                    Column(Modifier.weight(1f)) {
                        Text(headline, color = scheme.onSurface, style = MaterialTheme.typography.titleSmall,
                            maxLines = 3, overflow = TextOverflow.Ellipsis)
                        if (subtitle.isNotBlank()) {
                            Text(subtitle, color = scheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall,
                                maxLines = 3, overflow = TextOverflow.Ellipsis)
                        }
                    }
                }
            }
            if (stack) {
                Column(Modifier.fillMaxWidth()) {
                    copy(Modifier.fillMaxWidth().padding(top = 7.dp))
                    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.End) { ignore(); join() }
                }
            } else {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    copy(Modifier.weight(1f))
                    ignore()
                    join()
                }
            }
        }
    }
}
