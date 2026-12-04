package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.UserProfile
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

/**
 * R72 - the web #/user/:id route page (user-route-page.tsx) as a native
 * sub-page: palette cover (photo when set), 96dp avatar (photo/initials),
 * presence pill, name + registered badge, tap-to-copy handle chip, status
 * glyph + text, about, real activity stamps, SHARED GROUPS computed from
 * the live conversations cache, Continue-direct-chat dedupe, Message action
 * (createDm), copy account ID, block/unblock + report panel. Every value
 * rides the real repository - zero mocks.
 */

/** "Active 5m ago" - web activeAgoLabel verbatim (refreshes while open). */
private fun userActiveAgoLabel(iso: String, now: Long): String {
    val t = runCatching { Instant.parse(iso).toEpochMilli() }.getOrNull() ?: return "Active a while ago"
    val seconds = ((now - t) / 1000).coerceAtLeast(0)
    return when {
        seconds < 60 -> "Active just now"
        seconds < 3_600 -> "Active ${seconds / 60}m ago"
        seconds < 86_400 -> "Active ${seconds / 3_600}h ago"
        seconds < 7 * 86_400 -> "Active ${seconds / 86_400}d ago"
        else -> "Active " + DateTimeFormatter.ofPattern("MMM d")
            .withZone(ZoneId.systemDefault()).format(Instant.ofEpochMilli(t))
    }
}

@Composable
internal fun MirrorUserPage(
    userId: String,
    viewerId: String,
    repository: PulseRepository,
    conversations: List<Conversation>,
    presence: Set<String>,
    onDismiss: () -> Unit,
    onOpenConversation: (String) -> Unit,
) {
    val ownerEpoch = repository.attachmentSessionKey()
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    var blockKnown by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var profile by remember(repository, userId, ownerEpoch) { mutableStateOf<UserProfile?>(null) }
    var loadFailed by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var blocked by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var blockBusy by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var blockArmed by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var reportOpen by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var reportReason by remember(repository, userId, ownerEpoch) { mutableStateOf<String?>(null) }
    var reportDetails by remember(repository, userId, ownerEpoch) { mutableStateOf("") }
    var reportBusy by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var reportDone by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var dmBusy by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var handleCopied by remember(repository, userId, ownerEpoch) { mutableStateOf(false) }
    var nowTick by remember(repository, userId, ownerEpoch) { mutableStateOf(System.currentTimeMillis()) }
    val context = LocalContext.current

    // the web refreshes the relative stamps every 30s while the page is open
    LaunchedEffect(userId) {
        while (true) {
            nowTick = System.currentTimeMillis()
            delay(30_000)
        }
    }
    LaunchedEffect(repository, userId, ownerEpoch) {
        val epoch = ownerEpoch ?: return@LaunchedEffect
        val owned = repository.boundToCurrentAccount()
        loadFailed = false
        val user = owned.userProfile(userId).getOrNull()
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (repository.attachmentSessionKey() != epoch) return@LaunchedEffect
        profile = user; loadFailed = user == null
        blockBusy = true
        try {
            val result = owned.blockState(userId)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (repository.attachmentSessionKey() != epoch) return@LaunchedEffect
            result.onSuccess {
                blocked = it
                blockKnown = true
                if (it) {
                    profile = null
                    loadFailed = true
                }
            }
        } finally {
            if (repository.attachmentSessionKey() == epoch) blockBusy = false
        }
        while (repository.attachmentSessionKey()==epoch) {
            delay(15_000)
            if (blockBusy) continue
            if (blocked) {
                val state = owned.blockState(userId).getOrNull()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repository.attachmentSessionKey() != epoch) return@LaunchedEffect
                if (blockBusy || state != false) continue
                blocked = false
            }
            val fresh=owned.userProfile(userId).getOrNull()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if(repository.attachmentSessionKey()!=epoch) return@LaunchedEffect
            profile = if (blocked) null else fresh
            loadFailed = profile == null
        }
    }

    fun changeBlock(desired: Boolean?) {
        if (blockBusy) return
        val epoch = ownerEpoch ?: return
        if (repository.attachmentSessionKey() != epoch) return
        val owned = repository.boundToCurrentAccount()
        blockBusy = true; blockArmed = false
        actionScope.launch {
            try {
                val confirmed = if (desired == null) owned.blockState(userId).getOrThrow() else {
                    (if (desired) owned.block(userId) else owned.unblock(userId)).getOrThrow()
                    desired
                }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repository.attachmentSessionKey() != epoch) return@launch
                blocked = confirmed; blockKnown = true
                if (confirmed) {
                    profile = null
                    loadFailed = true
                } else if (desired == false) {
                    val fresh = owned.userProfile(userId).getOrNull()
                    if (repository.attachmentSessionKey() == epoch && !blocked) {
                        profile = fresh
                        loadFailed = profile == null
                    }
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                if (repository.attachmentSessionKey() == epoch) android.widget.Toast.makeText(context,
                    "Block status was not confirmed. Please retry.", android.widget.Toast.LENGTH_LONG).show()
            } finally {
                if (repository.attachmentSessionKey() == epoch) blockBusy = false
            }
        }
    }

    val user = profile
    val online = user?.lastSeenIso != null && presence.contains(userId)
    // groups where BOTH the viewer and this person are members (real overlap)
    val sharedGroups = conversations
        .filter { it.isGroupish && it.members.any { m -> m.id == userId } }
        .take(6)
    // existing 1:1 DM with this person, when one is already on the wire
    val existingDm = conversations.firstOrNull { convo ->
        !convo.isGroupish && !convo.isSelf && convo.members.any { it.id == userId }
    }
    val isSelf = userId == viewerId

    val profileAccent = BotanicalChrome.accent
    val inkOnAccent = app.pulse.ui.pulseInkOnAccent(profileAccent)
    val secondaryInk = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)
    Box(Modifier.fillMaxSize().then(botanicalSurface(
        app.pulse.ui.LocalPulseUiTheme.current,
        Modifier.background(app.pulse.ui.seasonalModalBase(MirrorArt.Bg)),
    ))) {
        when {
            // not found - web UserX state
            loadFailed -> {
                Column(
                    Modifier.fillMaxSize().padding(32.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Box(
                        Modifier.size(64.dp).clip(RoundedCornerShape(24.dp))
                            .background(Color(0x1AF43F5E)),
                        contentAlignment = Alignment.Center,
                    ) {
                        MirrorLucideIcon("LUserRoundMinus", tint = MirrorArt.Red, modifier = Modifier.size(32.dp))
                    }
                    Spacer(Modifier.height(12.dp))
                    Text("Profile unavailable", color = MirrorArt.Text, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                    Text(
                        if (blockKnown && blocked) "You blocked this account." else "Profile access could not be confirmed.",
                        color = secondaryInk, fontSize = 12.sp, textAlign = TextAlign.Center,
                        modifier = Modifier.padding(top = 4.dp),
                    )
                    Spacer(Modifier.height(16.dp))
                    if (blockKnown && blocked) {
                        androidx.compose.material3.TextButton(onClick = { changeBlock(false) }, enabled = !blockBusy) {
                            Text("Unblock")
                        }
                    }
                    MirrorUserBackButton(onDismiss)
                }
            }
            user == null -> {
                // loading skeleton - web skeleton shape
                Column(Modifier.fillMaxSize()) {
                    Box(Modifier.fillMaxWidth().height(176.dp).background(BotanicalChrome.field))
                    Column(Modifier.padding(horizontal = 16.dp)) {
                        Spacer(Modifier.height(12.dp))
                        Box(Modifier.size(96.dp).clip(CircleShape).background(BotanicalChrome.field))
                        Spacer(Modifier.height(16.dp))
                        Box(Modifier.fillMaxWidth(0.4f).height(22.dp).clip(RoundedCornerShape(8.dp)).background(BotanicalChrome.field))
                        Spacer(Modifier.height(10.dp))
                        Box(Modifier.fillMaxWidth(0.6f).height(32.dp).clip(RoundedCornerShape(16.dp)).background(BotanicalChrome.field))
                        Spacer(Modifier.height(22.dp))
                        Box(Modifier.fillMaxWidth().height(96.dp).clip(RoundedCornerShape(24.dp)).background(BotanicalChrome.field))
                        Spacer(Modifier.height(14.dp))
                        Box(Modifier.fillMaxWidth().height(80.dp).clip(RoundedCornerShape(24.dp)).background(BotanicalChrome.field))
                    }
                }
            }
            else -> {
                val firstName = user.name.trim().split(" ").firstOrNull() ?: user.name
                Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
                    // cover: photo over the palette gradient (web h-44)
                    Box(Modifier.fillMaxWidth().height(176.dp)) {
                        Box(Modifier.fillMaxSize().background(MirrorArt.avatarBrush(user.color, false, user.id)))
                        val coverIso = user.coverImage
                        if (!coverIso.isNullOrBlank()) {
                            AsyncImage(
                                model = mirrorUploadHttp(coverIso),
                                contentDescription = "Cover picture of ${user.name}",
                                contentScale = androidx.compose.ui.layout.ContentScale.Crop,
                                modifier = Modifier.fillMaxSize(),
                            )
                        }
                    }
                    Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp)) {
                        // avatar overlapping the cover + presence pill
                        Row(
                            Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.Bottom,
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            MirrorAvatar(
                                name = user.name,
                                color = user.color,
                                isGroup = false,
                                groupId = user.id,
                                online = online,
                                showPresence = true,
                                sizeDp = 96,
                                cornerDp = 48,
                                photo = user.avatar,
                                modifier = Modifier.offset(x = 0.dp, y = (-48).dp),
                            )
                            Row(
                                Modifier.weight(1f).clip(RoundedCornerShape(16.dp))
                                    .background(BotanicalChrome.field).padding(horizontal = 12.dp, vertical = 8.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                Box(
                                    Modifier.size(8.dp).clip(CircleShape)
                                        .background(if (online && user.availability != "offline") MirrorArt.PresenceOnline else MirrorArt.PresenceOffline),
                                )
                                Text(
                                    text = run {
                                        val seenIso = user.lastSeenIso
                                        when {
                                            seenIso != null && user.availability == "dnd" -> "Do not disturb"
                                            seenIso != null && user.availability == "away" -> "Away"
                                            online && user.availability != "offline" -> "Online now"
                                            !seenIso.isNullOrBlank() -> userActiveAgoLabel(seenIso, nowTick)
                                            user.availability == "offline" -> "Offline"
                                            else -> "Last seen hidden"
                                        }
                                    },
                                    color = secondaryInk, fontSize = 11.sp, fontWeight = FontWeight.Bold,
                                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                                )
                            }
                        }
                        Spacer(Modifier.height(12.dp))
                        // name + registered badge
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text(
                                user.name,
                                color = MirrorArt.Text, fontSize = 24.sp, fontWeight = FontWeight.Bold,
                                maxLines = 1, overflow = TextOverflow.Ellipsis,
                                modifier = Modifier.widthIn(max = 260.dp),
                            )
                            MirrorLucideIcon("LBadgeCheck", tint = profileAccent, modifier = Modifier.size(20.dp))
                        }
                        Spacer(Modifier.height(8.dp))
                        // handle chip - tap to copy (web copyHandle)
                        if (!user.handle.isNullOrBlank()) {
                            Row(
                                Modifier.clip(RoundedCornerShape(50)).background(BotanicalChrome.field)
                                    .clickable {
                                        handleCopied = true
                                        mirrorCopyText(context, "@${user.handle}", "@${user.handle} copied")
                                    }
                                    .padding(horizontal = 12.dp, vertical = 6.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                if (handleCopied) {
                                    MirrorLucideIcon("LCheck", tint = profileAccent, modifier = Modifier.size(14.dp))
                                    Text("Copied", color = profileAccent, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                } else {
                                    Text("@${user.handle}", color = profileAccent, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                    MirrorLucideIcon("LCopy", tint = profileAccent, modifier = Modifier.size(12.dp))
                                }
                            }
                        } else {
                            Text("No handle yet", color = secondaryInk, fontSize = 11.sp, fontWeight = FontWeight.Medium)
                        }
                        if (!isSelf && blockKnown && !blocked) {
                            AnuxevePeerControl(repository, viewerId, userId)
                        }
                        // status glyph + text
                        if (!user.statusEmoji.isNullOrBlank() || !user.statusText.isNullOrBlank()) {
                            Row(
                                Modifier.padding(top = 12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                mirrorStatusGlyphName(user.statusEmoji)?.let { glyph ->
                                    MirrorLucideIcon(glyph, tint = profileAccent, modifier = Modifier.size(16.dp))
                                }
                                val statusValue = user.statusText
                                if (!statusValue.isNullOrBlank()) {
                                    Text(statusValue, color = MirrorArt.TextSoft, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                                }
                            }
                        }
                        // about
                        Text(
                            text = user.about?.trim()?.ifBlank { null } ?: "No bio yet",
                            color = secondaryInk, fontSize = 13.sp, lineHeight = 19.sp,
                            modifier = Modifier.padding(top = 6.dp),
                        )
                        Spacer(Modifier.height(16.dp))
                        // activity stamps
                        Column(
                            Modifier.fillMaxWidth().clip(RoundedCornerShape(24.dp))
                                .background(BotanicalChrome.field).padding(6.dp),
                        ) {
                            MirrorUserStampRow("LCalendarDays", "Member since", memberSinceLabel(user))
                            Box(Modifier.padding(horizontal = 12.dp).height(1.dp).fillMaxWidth().background(MirrorArt.Hairline))
                            val seenIso2 = user.lastSeenIso
                            MirrorUserStampRow(
                                "LWaves", "Last seen",
                                when {
                                    online -> "Online now"
                                    !seenIso2.isNullOrBlank() -> userActiveAgoLabel(seenIso2, nowTick)
                                    else -> "Hidden"
                                },
                            )
                        }
                        Spacer(Modifier.height(12.dp))
                        // shared groups (real membership overlap)
                        Column(
                            Modifier.fillMaxWidth().clip(RoundedCornerShape(24.dp))
                                .background(BotanicalChrome.field).padding(6.dp),
                        ) {
                            Text(
                                "SHARED GROUPS",
                                color = secondaryInk, fontSize = 10.sp, fontWeight = FontWeight.Bold,
                                modifier = Modifier.padding(horizontal = 10.dp, vertical = 8.dp),
                            )
                            if (sharedGroups.isEmpty()) {
                                Text(
                                    "No shared groups yet - say hello in a room you both joined.",
                                    color = secondaryInk, fontSize = 12.sp,
                                    modifier = Modifier.padding(horizontal = 10.dp).padding(bottom = 10.dp),
                                )
                            } else {
                                for (room in sharedGroups) {
                                    Row(
                                        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp))
                                            .clickable { onOpenConversation(room.id) }
                                            .padding(horizontal = 8.dp, vertical = 6.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                                    ) {
                                        MirrorAvatar(
                                            name = room.title,
                                            color = room.accentColor,
                                            isGroup = true,
                                            groupId = room.id,
                                            online = false,
                                            showPresence = false,
                                            sizeDp = 36,
                                            cornerDp = 18,
                                            photo = room.avatar,
                                        )
                                        Column(Modifier.weight(1f)) {
                                            Text(room.title, color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                                            val n = room.members.size
                                            Text("$n ${if (n == 1) "member" else "members"}", color = secondaryInk, fontSize = 11.sp)
                                        }
                                        MirrorLucideIcon("LChevronRight", tint = secondaryInk, modifier = Modifier.size(16.dp))
                                    }
                                }
                            }
                            if (existingDm != null) {
                                Box(Modifier.padding(horizontal = 10.dp).height(1.dp).fillMaxWidth().background(MirrorArt.Hairline))
                                Row(
                                    Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp))
                                        .clickable { onOpenConversation(existingDm.id) }
                                        .padding(horizontal = 8.dp, vertical = 6.dp),
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                                ) {
                                    Box(
                                        Modifier.size(36.dp).clip(CircleShape).background(profileAccent.copy(alpha = 0.15f)),
                                        contentAlignment = Alignment.Center,
                                    ) {
                                        MirrorLucideIcon("LMessageCircle", tint = profileAccent, modifier = Modifier.size(16.dp))
                                    }
                                    Text("Continue direct chat", color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                                    MirrorLucideIcon("LChevronRight", tint = secondaryInk, modifier = Modifier.size(16.dp))
                                }
                            }
                        }
                        Spacer(Modifier.height(16.dp))
                        // actions: Message + copy ID (web actions row)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Row(
                                Modifier.weight(1f).height(48.dp).clip(RoundedCornerShape(16.dp))
                                    .background(if (dmBusy || isSelf) BotanicalChrome.field else profileAccent)
                                    .clickable(enabled = !isSelf && !dmBusy) {
                                        val epoch = ownerEpoch ?: return@clickable
                                        if (repository.attachmentSessionKey() != epoch) return@clickable
                                        val owned = repository.boundToCurrentAccount()
                                        dmBusy = true
                                        actionScope.launch {
                                            try {
                                                val target = existingDm ?: owned.createDm(userId).getOrThrow()
                                                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                                if (repository.attachmentSessionKey() == epoch) onOpenConversation(target.id)
                                            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                                throw cancelled
                                            } catch (error: Exception) {
                                                if (repository.attachmentSessionKey() == epoch) android.widget.Toast.makeText(context,
                                                    error.message ?: "Could not open chat", android.widget.Toast.LENGTH_LONG).show()
                                            } finally {
                                                if (repository.attachmentSessionKey() == epoch) dmBusy = false
                                            }
                                        }
                                    }
                                    .padding(horizontal = 12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                            ) {
                                val messageInk = if (dmBusy || isSelf) secondaryInk else inkOnAccent
                                MirrorLucideIcon("LMessageCircle", tint = messageInk, modifier = Modifier.size(16.dp))
                                Text(if (dmBusy) "Opening chat…" else "Message $firstName",
                                    color = messageInk, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                            }
                            Box(
                                Modifier.size(48.dp).clip(RoundedCornerShape(16.dp)).background(BotanicalChrome.field)
                                    .clickable(onClickLabel = "Copy account ID") {
                                        mirrorCopyText(context, user.id, "Account ID copied")
                                    },
                                contentAlignment = Alignment.Center,
                            ) {
                                MirrorLucideIcon("LCopy", tint = MirrorArt.TextSoft, modifier = Modifier.size(16.dp))
                            }
                        }
                        if (!isSelf && blockKnown && !blocked) {
                            AnuxeveMembershipPanel(repository,viewerId,userId)
                            NativePriorityContactControl(repository, viewerId, userId)
                            NativeVoiceBioPanel(repository, viewerId, userId)
                            AnuxeveWorldPanel(repository,viewerId,userId)
                            AnuxeveExpressionPanel(repository,viewerId,userId)
                        }
                        // block / unblock + report (web danger rows)
                        if (!isSelf) {
                            val blockLabel = if (blockBusy) "Checking…" else if (!blockKnown) "Retry block status" else if (blocked) "Unblock $firstName" else "Block $firstName"
                            Row(
                                Modifier.fillMaxWidth().padding(top = 8.dp).height(44.dp)
                                    .clip(RoundedCornerShape(16.dp))
                                    .border(1.dp, Color(0x40F43F5E), RoundedCornerShape(16.dp))
                                    .background(Color(0x0FF43F5E))
                                    .clickable(enabled = !blockBusy) {
                                        if (!blockKnown) changeBlock(null)
                                        else if (blocked || blockArmed) changeBlock(!blocked)
                                        else blockArmed = true
                                    }
                                    .padding(horizontal = 12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                            ) {
                                MirrorLucideIcon("LBan", tint = MirrorArt.Red, modifier = Modifier.size(16.dp))
                                Text(
                                    if (blockArmed && !blocked) "Tap again to block" else blockLabel,
                                    color = MirrorArt.Red, fontSize = 13.sp, fontWeight = FontWeight.Bold,
                                )
                            }
                            Row(
                                Modifier.fillMaxWidth().padding(top = 8.dp).height(44.dp)
                                    .clip(RoundedCornerShape(16.dp))
                                    .border(1.dp, BotanicalChrome.border, RoundedCornerShape(16.dp))
                                    .background(BotanicalChrome.field)
                                    .clickable(enabled = !reportBusy) { reportOpen = !reportOpen }
                                    .padding(horizontal = 12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                            ) {
                                MirrorLucideIcon("LFlag", tint = BotanicalChrome.accent, modifier = Modifier.size(16.dp))
                                Text("Report $firstName", color = BotanicalChrome.accent, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                            }
                            if (reportOpen) {
                                Column(
                                    Modifier.fillMaxWidth().padding(top = 8.dp)
                                        .clip(RoundedCornerShape(16.dp)).background(BotanicalChrome.field).padding(10.dp),
                                ) {
                                    if (reportDone) {
                                        Text("Report sent. Thank you for keeping Pulse safe.", color = BotanicalChrome.muted, fontSize = 12.sp)
                                    } else {
                                        val canSubmitReport = reportReason != null && !reportBusy
                                        val accent = BotanicalChrome.accent
                                        val actionInk = app.pulse.ui.pulseInkOnAccent(accent)
                                        Text(
                                            "Why are you reporting $firstName?",
                                            color = BotanicalChrome.text, fontSize = 12.sp, fontWeight = FontWeight.Bold,
                                        )
                                        Spacer(Modifier.height(6.dp))
                                        // web ReportPanel REASONS verbatim
                                        for (reason in listOf(
                                            "spam" to "Spam",
                                            "harassment" to "Harassment or bullying",
                                            "impersonation" to "Impersonation",
                                            "inappropriate" to "Inappropriate content",
                                            "scam" to "Scam or fraud",
                                            "other" to "Something else",
                                        )) {
                                            val active = reportReason == reason.first
                                            Row(
                                                Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp))
                                                    .background(if (active) BotanicalChrome.accent.copy(alpha = 0.15f) else Color.Transparent)
                                                    .selectable(selected = active, enabled = !reportBusy, role = androidx.compose.ui.semantics.Role.RadioButton) { reportReason = reason.first }
                                                    .padding(horizontal = 8.dp, vertical = 6.dp),
                                                verticalAlignment = Alignment.CenterVertically,
                                            ) {
                                                Text(reason.second, color = if (active) accent else BotanicalChrome.text, fontSize = 12.sp, fontWeight = if (active) FontWeight.Bold else FontWeight.Medium)
                                            }
                                        }
                                        androidx.compose.foundation.text.BasicTextField(
                                            value = reportDetails,
                                            enabled = !reportBusy,
                                            onValueChange = { if (it.length <= 500) reportDetails = it },
                                            textStyle = androidx.compose.ui.text.TextStyle(color = BotanicalChrome.text, fontSize = 12.sp),
                                            cursorBrush = androidx.compose.ui.graphics.SolidColor(BotanicalChrome.accent),
                                            decorationBox = { inner ->
                                                Box(
                                                    Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp))
                                                        .background(BotanicalChrome.field)
                                                        .padding(horizontal = 8.dp, vertical = 8.dp),
                                                ) {
                                                    if (reportDetails.isBlank()) {
                                                        Text("Extra details (optional)", color = BotanicalChrome.muted, fontSize = 12.sp)
                                                    }
                                                    inner()
                                                }
                                            },
                                            modifier = Modifier.fillMaxWidth().padding(top = 6.dp),
                                        )
                                        Row(
                                            Modifier.fillMaxWidth().padding(top = 8.dp).height(40.dp)
                                                .clip(RoundedCornerShape(12.dp))
                                                .background(if (canSubmitReport) accent else BotanicalChrome.field)
                                                .clickable(enabled = canSubmitReport) {
                                                    val chosen = reportReason ?: return@clickable
                                                    val epoch = ownerEpoch ?: return@clickable
                                                    if (repository.attachmentSessionKey() != epoch) return@clickable
                                                    val owned = repository.boundToCurrentAccount()
                                                    val details = reportDetails
                                                    reportBusy = true
                                                    actionScope.launch {
                                                        try {
                                                            owned.report(userId, chosen, details).getOrThrow()
                                                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                                            if (repository.attachmentSessionKey() != epoch) return@launch
                                                            reportDone = true; reportOpen = true
                                                        } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                                            throw cancelled
                                                        } catch (error: Exception) {
                                                            if (repository.attachmentSessionKey() == epoch) android.widget.Toast.makeText(context,
                                                                "Report was not confirmed. Please retry.", android.widget.Toast.LENGTH_LONG).show()
                                                        } finally {
                                                            if (repository.attachmentSessionKey() == epoch) reportBusy = false
                                                        }
                                                    }
                                                }
                                                .padding(horizontal = 12.dp),
                                            verticalAlignment = Alignment.CenterVertically,
                                            horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                                        ) {
                                            Text(
                                                if (reportBusy) "Sending..." else "Send report",
                                                color = if (canSubmitReport) actionInk else BotanicalChrome.muted,
                                                fontSize = 12.sp, fontWeight = FontWeight.Bold,
                                            )
                                        }
                                    }
                                }
                            }
                        }
                        Spacer(Modifier.height(24.dp))
                    }
                }
                // floating back - glass pill over the cover
                MirrorUserBackButton(
                    onDismiss,
                    Modifier.align(Alignment.TopStart).statusBarsPadding().padding(start = 12.dp, top = 12.dp),
                )
            }
        }
    }
}

@Composable
private fun MirrorUserBackButton(onDismiss: () -> Unit, modifier: Modifier = Modifier) {
    Box(
        modifier
            .size(48.dp)
            .clip(CircleShape)
            .background(BotanicalChrome.sheet)
            .border(1.dp, BotanicalChrome.border, CircleShape)
            .clickable(onClickLabel = "Back", onClick = onDismiss),
        contentAlignment = Alignment.Center,
    ) {
        MirrorLucideIcon("LChevronLeft", tint = BotanicalChrome.accent, modifier = Modifier.size(18.dp))
    }
}

@Composable
private fun MirrorUserStampRow(glyph: String, label: String, value: String) {
    Row(
        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        MirrorLucideIcon(glyph, tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
        Text(label, color = MirrorArt.Dim, fontSize = 13.sp, fontWeight = FontWeight.Medium)
        Text(
            value,
            color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.Bold,
            modifier = Modifier.weight(1f),
            textAlign = androidx.compose.ui.text.style.TextAlign.End,
            maxLines = 1, overflow = TextOverflow.Ellipsis,
        )
    }
}

/** Web formatMemberSince: "MMM yyyy" from the real createdAt stamp. */
private fun memberSinceLabel(user: UserProfile): String {
    val iso = user.createdAtIso ?: return ""
    return runCatching {
        DateTimeFormatter.ofPattern("MMM yyyy").withZone(ZoneId.systemDefault())
            .format(Instant.parse(iso))
    }.getOrDefault("")
}
