package app.pulse.android.mirror

// R70-b - the web's CLASSIC group manager (src/components/chat/group-info-sheet.tsx)
// + the full leaderboard drawer (leaderboard-sheet.tsx), rebuilt 1:1 as native
// Compose over the REAL PulseRepository gateway:
//   - hero gradient card (initials avatar, member/admin counts, announcements
//     badge + explainer for broadcast rooms),
//   - action tiles (admin Add member / Rename, always Leave group),
//   - Webhooks section (list + copy URL + admin create/delete + the Section 12
//     capability rotation on the real /api/webhooks contract, honest
//     loading/error/empty states),
//   - Leaderboard section (top-3 preview + full drawer with XP bars and
//     per-row mini-stats, 20s refresh while open),
//   - Tournament section (season list + running/finished pills + launcher for
//     the existing MirrorTournamentSheet surface),
//   - Members card (admins first, presence, @handle enrichment, kebab with
//     promote/demote/remove) and the rename/add/leave/promote/demote/remove
//     confirm dialogs,
//   - DM fallback body (About card) per the web DmInfoBody.
// All copy is verbatim web truth; every repository call rides Dispatchers.IO
// and UI state flips on Main. Version frozen surfaces (release APK) untouched.

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.compose.ui.window.SecureFlagPolicy
import androidx.compose.ui.unit.sp
import app.pulse.core.PulseEndpoints
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.GroupMeta
import app.pulse.domain.model.User
import app.pulse.domain.model.Webhook
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.LeaderboardPageDto
import app.pulse.protocol.LeaderboardRowDto
import java.time.Instant
import java.time.ZoneId
import java.time.ZonedDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

// Private ink - mirrors the shared artboard tokens without touching MirrorArt.
private object MgrInk {
    val Glass = Color(0x14FFFFFF) // glass-deep card fill
    val GlassTile = Color(0x0FFFFFFF) // inner row fill
    val Press = Color(0x12FFFFFF) // white 7% press tint
    val AmberSoft = Color(0x1AFFB86B) // amber 10% pill fill
    val Rose = Color(0xFFF8717B) // rose-400 copy
    val RoseStrong = Color(0xFFF43F5E) // rose-500 destructive
    val Rose10 = Color(0x1AF43F5E) // rose-500/10 fills
    val Bronze = Color(0xFFFFB454) // leaderboard rank 1
    val Orange = Color(0xFFFB923C) // leaderboard rank 3
    val Panel = Color(0xFF1C1610) // modal card fill
    val Scrim = Color(0x80000000) // dialog scrim
    val White15 = Color(0x26FFFFFF)
    val White25 = Color(0x40FFFFFF)
    val White40 = Color(0x66FFFFFF)
    val White85 = Color(0xD9FFFFFF)
    val White75 = Color(0xBFFFFFFF)
    val Black10 = Color(0x1A000000)
    val Black25 = Color(0x40000000)
}

private val MGR_HM = DateTimeFormatter.ofPattern("h:mm a", Locale.US)
private val MGR_DAY_MONTH = DateTimeFormatter.ofPattern("MMM d", Locale.US)

/** web formatListStamp (pulse-utils.ts), en-US truth. */
private fun mgrStamp(iso: String?): String {
    if (iso.isNullOrBlank()) return ""
    val at = runCatching { Instant.parse(iso).atZone(ZoneId.systemDefault()) }.getOrNull() ?: return ""
    val now = ZonedDateTime.now()
    return when (at.toLocalDate()) {
        now.toLocalDate() -> MGR_HM.format(at)
        now.minusDays(1).toLocalDate() -> "Yesterday"
        else -> MGR_DAY_MONTH.format(at)
    }
}

private suspend fun <T> mgrRepositoryResult(work: suspend () -> Result<T>): Result<T> = try {
    val result = withContext(Dispatchers.IO) { work() }
    currentCoroutineContext().ensureActive()
    (result.exceptionOrNull() as? CancellationException)?.let { throw it }
    result
} catch (cancelled: CancellationException) {
    throw cancelled
} catch (error: Exception) {
    Result.failure(error)
}

private const val GROUP_NAME_MAX = 48 // web GROUP_NAME_MAX (serializers.ts)
private const val WEBHOOK_NAME_MAX = 32 // web WEBHOOK_NAME_MAX (webhooks route)

/** Modal identity - mirrors the web SheetModalKind discriminator. */
private sealed interface MgrModal {
    data object None : MgrModal
    data object Rename : MgrModal
    data object Add : MgrModal
    data object Leave : MgrModal
    data class Promote(val userId: String) : MgrModal
    data class Demote(val userId: String) : MgrModal
    data class Remove(val userId: String) : MgrModal
}

@Composable
internal fun MirrorGroupManagerSheet(
    conversationId: String,
    viewerId: String,
    viewerName: String,
    repository: PulseRepository,
    presence: Set<String>,
    onChanged: () -> Unit,
    onDismiss: () -> Unit,
    onLeft: () -> Unit,
    // R72 - the web #/user/:id page (member row tap = openProfileForUser)
    onOpenUser: (String) -> Unit = {},
) {
    val scope = rememberCoroutineScope()
    val clipboard = LocalClipboardManager.current
    val clipboardContext = LocalContext.current

    val membershipEpoch = repository.attachmentSessionKey()
    val membership = remember(repository, conversationId, viewerId, membershipEpoch) {
        repository.boundReviewedGroupMembers()
    }
    fun ownsRoster() = membershipEpoch != null && membership != null && membership.viewerId == viewerId &&
        membership.attachmentSessionKey() == membershipEpoch && repository.attachmentSessionKey() == membershipEpoch

    // live server truth - groupMeta on open, after every mutation, 30s beat
    var meta by remember { mutableStateOf<GroupMeta?>(null) }
    var loadError by remember { mutableStateOf(false) }
    var metaTicket by remember { mutableStateOf(0L) }
    var actionPending by remember { mutableStateOf(false) }
    var directory by remember { mutableStateOf<Map<String, User>>(emptyMap()) }
    var modal by remember { mutableStateOf<MgrModal>(MgrModal.None) }
    var memberAction by remember { mutableStateOf<app.pulse.domain.model.ConversationMember?>(null) }
    var note by remember { mutableStateOf("") }
    var actionError by remember { mutableStateOf("") }
    var leaderboardsOpen by remember { mutableStateOf(false) }
    var tournamentOpen by remember { mutableStateOf(false) }

    val conversations by repository.observeConversations("").collectAsState(initial = emptyList<Conversation>())
    val liveConvo = conversations.firstOrNull { it.id == conversationId }
    // groupMeta upserts the Room cache on every refresh, so the members list
    // (roles included) rides the conversations flow - no extra fetch.
    val members = liveConvo?.members ?: emptyList()

    suspend fun reloadMeta() {
        val ticket = ++metaTicket
        val result = mgrRepositoryResult { repository.groupMeta(conversationId) }
        if (ticket != metaTicket) return
        meta = result.getOrNull()
        loadError = result.isFailure
    }

    fun refresh() {
        if (actionPending) return
        scope.launch {
            reloadMeta()
            val ticket = metaTicket
            val result = mgrRepositoryResult { repository.users() }
            if (ticket == metaTicket) result.onSuccess { directory = it.associateBy { user -> user.id } }
        }
    }

    LaunchedEffect(conversationId) {
        refresh()
        while (true) {
            delay(30_000)
            refresh()
        }
    }

    // inline notes auto-clear (web toast parity)
    LaunchedEffect(note) {
        if (note.isNotEmpty()) {
            delay(2_500)
            note = ""
        }
    }

    fun <T> act(onSuccess: (T) -> Unit, refreshAfterSuccess: Boolean = true, work: suspend () -> Result<T>) {
        if (actionPending) return
        actionPending = true
        metaTicket++
        actionError = ""
        val submittedModal = modal
        scope.launch {
            try {
                val result = mgrRepositoryResult(work)
                metaTicket++
                result.fold(
                    onSuccess = {
                        if (modal == submittedModal) modal = MgrModal.None
                        onSuccess(it)
                    },
                    onFailure = { actionError = it.message ?: "The change couldn't be confirmed. Refresh before retrying." },
                )
                if (result.isSuccess && !refreshAfterSuccess) return@launch
                onChanged()
                reloadMeta()
            } finally {
                actionPending = false
            }
        }
    }

    val isGroup = meta?.isGroup ?: (liveConvo?.isGroupish ?: true)
    val isChannel = meta?.broadcastMode ?: (liveConvo?.isChannel ?: false)
    val isAdmin = meta?.isAdmin ?: false
    val title = if (isGroup) {
        liveConvo?.title?.takeIf { it.isNotBlank() } ?: "Group"
    } else {
        otherNameOf(members, viewerId) ?: "Chat"
    }

    val reviewedModalVisible = meta != null && isGroup && modal != MgrModal.None
    LaunchedEffect(meta, isGroup, actionPending) {
        if (!actionPending && (meta == null || !isGroup)) {
            modal = MgrModal.None
            memberAction = null
        }
    }
    val coveredByManagerOverlay = reviewedModalVisible || memberAction != null || leaderboardsOpen || tournamentOpen
    val managerScroll = rememberScrollState()
    BoxWithConstraints(
        Modifier.fillMaxSize()
            .then(botanicalSurface(app.pulse.ui.LocalPulseUiTheme.current, Modifier.background(MirrorArt.Bg)))
            .windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime)),
    ) {
        // Keep the existing header on ordinary screens; a short viewport can
        // scroll the header and feedback away instead of leaving the body at 0px.
        val scrollHeader = maxHeight < maxOf(authoredChromeDp(190f), with(LocalDensity.current) { 110.sp.toDp() })
        val stage = Modifier.align(Alignment.TopCenter).widthIn(max = authoredChromeDp(NativePhoneDesign.stageMax.value)).fillMaxWidth()
        Column(stage.then(if (scrollHeader) Modifier.verticalScroll(managerScroll) else Modifier.fillMaxHeight())
            .then(if (coveredByManagerOverlay) Modifier.clearAndSetSemantics {} else Modifier)
            .semantics { paneTitle = if (isGroup) "Group manager" else "Chat info" }) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .heightIn(min = maxOf(48.dp, authoredChromeDp(56f)))
                    .padding(horizontal = authoredChromeDp(8f)),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                MgrIconButton("Back to chat", onClick = { onDismiss() }) {
                    MirrorLucideIcon(if (LocalLayoutDirection.current == LayoutDirection.Rtl) "LChevronRight" else "LChevronLeft",
                        tint = MirrorArt.TextSoft, modifier = Modifier.size(authoredChromeDp(22f)))
                }
                Text(
                    if (isGroup) "Group info" else "Chat info",
                    color = MirrorArt.Text,
                    fontSize = authoredChromeSp(18f), lineHeight = authoredChromeSp(24f), fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.semantics { heading() },
                )
            }

            Column(Modifier.fillMaxWidth()
                .then(if (scrollHeader) Modifier else Modifier.weight(1f).verticalScroll(managerScroll))
            ) {
                if (actionPending) {
                    Text("Updating group…", color = BotanicalChrome.muted, fontSize = 13.sp,
                        modifier = Modifier.padding(horizontal = 16.dp, vertical = 6.dp).semantics { liveRegion = LiveRegionMode.Polite })
                }
                if (actionError.isNotEmpty() && !reviewedModalVisible) {
                    Text(actionError, color = MgrInk.Rose, fontSize = 12.sp,
                        modifier = Modifier.padding(16.dp).semantics { liveRegion = LiveRegionMode.Polite })
                }
                if (meta == null && !loadError) {
                    MgrSkeleton()
                } else if (loadError && meta == null) {
                    MgrLoadError(onRetry = { refresh() })
                } else if (!isGroup) {
                    MgrDmBody(members, directory, viewerId)
                } else {
                    Column(
                        Modifier.fillMaxWidth().padding(horizontal = authoredChromeDp(16f)),
                    ) {
                        MgrHero(
                            name = title.ifBlank { "Group" },
                            memberCount = members.size,
                            adminCount = members.count { it.role == "admin" },
                            isChannel = isChannel,
                            groupId = conversationId,
                            photo = (meta?.photo ?: liveConvo?.avatar).takeIf { conversationId.startsWith("g_") },
                        )
                        Spacer(Modifier.height(12.dp))
                        MgrActionTiles(
                            isAdmin = isAdmin, enabled = !actionPending && ownsRoster(), channel = isChannel,
                            onAdd = { if (!actionPending) { actionError = ""; modal = MgrModal.Add } },
                            onRename = { if (!actionPending) { actionError = ""; modal = MgrModal.Rename } },
                            onLeave = { if (!actionPending) { actionError = ""; modal = MgrModal.Leave } },
                        )
                        Spacer(Modifier.height(12.dp))
                        MgrWebhooksSection(
                            repository = repository,
                            conversationId = conversationId,
                            isAdmin = isAdmin,
                            clipboard = clipboard,
                            onNote = { note = it },
                        )
                        Spacer(Modifier.height(12.dp))
                        MgrLeaderboardSection(
                            repository = repository,
                            conversationId = conversationId,
                            viewerId = viewerId,
                            onOpenFull = { leaderboardsOpen = true },
                        )
                        Spacer(Modifier.height(12.dp))
                        MgrTournamentSection(
                            repository = repository,
                            conversationId = conversationId,
                            onStart = { tournamentOpen = true },
                        )
                        Spacer(Modifier.height(12.dp))
                        MgrMembersCard(
                            members = members,
                            directory = directory,
                            presence = presence,
                            viewerId = viewerId,
                            isAdmin = isAdmin,
                            canManage = !actionPending && ownsRoster(),
                            onManage = { if (!actionPending && ownsRoster()) { actionError = ""; memberAction = it } },
                            onOpenUser = onOpenUser,
                        )
                        Spacer(Modifier.height(24.dp))
                        if (note.isNotEmpty()) {
                            Text(
                                note,
                                color = MirrorArt.Accent2,
                                fontSize = 12.sp,
                                modifier = Modifier.padding(start = 8.dp, end = 8.dp, bottom = 8.dp),
                            )
                        }
                    }
                }
            }
        }

        // confirm + input modals (web SheetModal layer)
        val currentMeta = meta
        if (currentMeta != null && isGroup) {
            when (val m = modal) {
                is MgrModal.Rename -> {
                    val reviewedName = remember(conversationId, membershipEpoch) { title }
                    MgrRenameModal(
                    currentName = reviewedName,
                    pending = actionPending, error = actionError,
                    onClose = { modal = MgrModal.None },
                    onConfirm = { name ->
                        act(onSuccess = { note = "Group renamed" }) {
                            if (!ownsRoster()) Result.failure(IllegalStateException("Review the current group name in this account."))
                            else if (conversationId.startsWith("g_")) checkNotNull(membership).reviewedGroupRename(conversationId, reviewedName, name)
                            else repository.renameGroup(conversationId, name)
                        }
                    },
                    )
                }
                is MgrModal.Add -> MgrAddModal(
                    repository = repository,
                    conversationId = conversationId,
                    existingIds = members.map { it.id }.toSet(),
                    pending = actionPending,
                    error = actionError,
                    onClose = { modal = MgrModal.None },
                    onAdd = { selected ->
                        act(onSuccess = { added: List<String> ->
                            note = when (added.size) {
                                0 -> "No new members were added"
                                1 -> "1 member added"
                                else -> "${added.size} members added"
                            }
                        }) {
                            if (ownsRoster()) checkNotNull(membership).addGroupMembers(conversationId, selected)
                            else Result.failure(IllegalStateException("Reopen group info to review the current roster."))
                        }
                    },
                )
                is MgrModal.Leave -> MgrConfirmModal(
                    title = "Leave \"${title.ifBlank { "this group" }}\"?",
                    body = if (isChannel) "You'll stop receiving channel messages. A channel must keep an admin." else
                        "You'll stop receiving messages. If you're the last admin, the longest-standing member is promoted automatically.",
                    confirmLabel = if (isChannel) "Leave channel" else "Leave group",
                    destructive = true,
                    pending = actionPending, error = actionError,
                    onClose = { modal = MgrModal.None },
                    onConfirm = {
                        act(onSuccess = { _: app.pulse.domain.model.GroupLeave -> onLeft() }, refreshAfterSuccess = false) {
                            if (ownsRoster()) checkNotNull(membership).leaveGroup(conversationId)
                            else Result.failure(IllegalStateException("Reopen group info in this account."))
                        }
                    },
                )
                is MgrModal.Promote -> {
                    val target = members.firstOrNull { it.id == m.userId }
                    MgrConfirmModal(
                        title = "Make ${target?.name ?: "member"} an admin?",
                        body = "Admins can rename the group, add and remove members, and toggle announcement mode.",
                        confirmLabel = "Promote",
                        destructive = false,
                        pending = actionPending, error = actionError,
                        onClose = { modal = MgrModal.None },
                        onConfirm = {
                            act(onSuccess = { note = "Member promoted" }) {
                                if (!ownsRoster()) Result.failure(IllegalStateException("Reopen group info to review the current roster."))
                                else if (conversationId.startsWith("g_"))
                                    checkNotNull(membership).reviewedGroupMemberChange(conversationId, m.userId, "member", "admin")
                                else repository.setMemberRole(conversationId, m.userId, true)
                            }
                        },
                    )
                }
                is MgrModal.Demote -> {
                    val target = members.firstOrNull { it.id == m.userId }
                    MgrConfirmModal(
                        title = "Demote ${target?.name ?: "member"}?",
                        body = "They lose admin powers. A group always keeps at least one admin.",
                        confirmLabel = "Demote",
                        destructive = false,
                        pending = actionPending, error = actionError,
                        onClose = { modal = MgrModal.None },
                        onConfirm = {
                            act(onSuccess = { note = "Member demoted" }) {
                                if (!ownsRoster()) Result.failure(IllegalStateException("Reopen group info to review the current roster."))
                                else if (conversationId.startsWith("g_"))
                                    checkNotNull(membership).reviewedGroupMemberChange(conversationId, m.userId, "admin", "member")
                                else repository.setMemberRole(conversationId, m.userId, false)
                            }
                        },
                    )
                }
                is MgrModal.Remove -> {
                    val target = members.firstOrNull { it.id == m.userId }
                    MgrConfirmModal(
                        title = "Remove ${target?.name ?: "member"} from the group?",
                        body = if (conversationId.startsWith("g_")) "They lose access and cannot rejoin with a link." else "They lose access to this chat.",
                        confirmLabel = "Remove",
                        destructive = true,
                        pending = actionPending, error = actionError,
                        onClose = { modal = MgrModal.None },
                        onConfirm = {
                            act(onSuccess = { note = "Removed from the group" }) {
                                if (!ownsRoster()) Result.failure(IllegalStateException("Reopen group info to review the current roster."))
                                else if (conversationId.startsWith("g_"))
                                    checkNotNull(membership).reviewedGroupMemberChange(conversationId, m.userId, "member", null)
                                else repository.kickMember(conversationId, m.userId)
                            }
                        },
                    )
                }
                MgrModal.None -> Unit
            }
        }
        // member kebab actions ride the established sheet chrome (web dropdown parity)
        memberAction?.let { target ->
            val targetIsAdmin = target.role == "admin"
            MirrorSheet(title = "Manage ${target.name}", onDismiss = { memberAction = null }) {
                Column {
                    if (!targetIsAdmin) {
                        MgrSheetAction("LCrown", "Promote to admin", MirrorArt.Accent2) {
                            memberAction = null
                            modal = MgrModal.Promote(target.id)
                        }
                        MgrSheetAction("LLogOut", "Remove from group", MgrInk.RoseStrong) {
                            memberAction = null
                            modal = MgrModal.Remove(target.id)
                        }
                    } else {
                        MgrSheetAction("LUsersRound", "Demote to member", MirrorArt.TextSoft) {
                            memberAction = null
                            modal = MgrModal.Demote(target.id)
                        }
                    }
                    Spacer(Modifier.height(4.dp))
                }
            }
        }

        // nested sheets
        if (leaderboardsOpen) {
            MgrLeaderboardDrawer(
                repository = repository,
                conversationId = conversationId,
                viewerId = viewerId,
                onDismiss = { leaderboardsOpen = false },
            )
        }
        if (tournamentOpen) {
            MirrorTournamentSheet(
                repository = repository,
                conversationId = conversationId,
                viewerId = viewerId,
                onDismiss = { tournamentOpen = false },
            )
        }
    }
}

private fun otherNameOf(
    members: List<app.pulse.domain.model.ConversationMember>,
    viewerId: String,
): String? {
    val other = members.firstOrNull { it.id != viewerId } ?: members.firstOrNull() ?: return null
    return other.name
}

// hero =====================================================================

@Composable
private fun MgrHero(
    name: String,
    memberCount: Int,
    adminCount: Int,
    isChannel: Boolean,
    groupId: String,
    photo: String?,
) {
    val shape = RoundedCornerShape(20.dp)
    Column(Modifier.fillMaxWidth().clip(shape).background(BotanicalChrome.groupSurface)
        .padding(14.dp), verticalArrangement = Arrangement.spacedBy(9.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(13.dp)) {
            MirrorAvatar(name = name, color = null, isGroup = true, groupId = groupId, online = false,
                showPresence = false, sizeDp = 62, cornerDp = 20, photo = photo, opticalChrome = true,
                modifier = Modifier.clearAndSetSemantics {})
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text(name, color = BotanicalChrome.text, fontSize = 21.sp, lineHeight = 26.sp,
                    fontWeight = FontWeight.SemiBold, maxLines = 3, overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.semantics { heading() })
                Text("$memberCount ${if (memberCount == 1) "member" else "members"} · $adminCount ${if (adminCount == 1) "admin" else "admins"}",
                    color = BotanicalChrome.muted, fontSize = 13.sp, lineHeight = 18.sp)
            }
        }
        if (isChannel) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                MirrorLucideIcon("LMegaphone", tint = BotanicalChrome.accent, modifier = Modifier.size(17.dp))
                Text("Announcements only · only admins can send messages", color = BotanicalChrome.muted,
                    fontSize = 13.sp, lineHeight = 18.sp)
            }
        }
    }
}

@Composable
private fun MgrActionTiles(
    isAdmin: Boolean, enabled: Boolean, channel: Boolean,
    onAdd: () -> Unit, onRename: () -> Unit, onLeave: () -> Unit,
) {
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val stacked = maxWidth < (310f * androidx.compose.ui.platform.LocalDensity.current.fontScale.coerceAtLeast(1f)).dp
        val leave = if (channel) "Leave channel" else "Leave group"
        if (stacked && isAdmin) Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
            MgrTile("Add member", "LUserRoundPlus", onAdd, enabled, Modifier.fillMaxWidth())
            MgrTile("Rename", "LPencilLine", onRename, enabled, Modifier.fillMaxWidth())
            MgrTile(leave, "LLogOut", onLeave, enabled, Modifier.fillMaxWidth(), destructive = true)
        } else Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(7.dp)) {
            if (isAdmin) {
                MgrTile("Add member", "LUserRoundPlus", onAdd, enabled, Modifier.weight(1f))
                MgrTile("Rename", "LPencilLine", onRename, enabled, Modifier.weight(1f))
            }
            MgrTile(leave, "LLogOut", onLeave, enabled, Modifier.weight(1f), destructive = true)
        }
    }
}

@Composable
private fun MgrTile(
    label: String, icon: String, onClick: () -> Unit, enabled: Boolean, modifier: Modifier,
    destructive: Boolean = false,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val focused by interaction.collectIsFocusedAsState()
    val shape = RoundedCornerShape(14.dp)
    val ink = if (!enabled) BotanicalChrome.muted else if (destructive) Color(0xFFF9B3AE) else BotanicalChrome.text
    Row(modifier.heightIn(min = 52.dp).clip(shape)
        .background(if (pressed || focused) BotanicalChrome.pressedSurface else BotanicalChrome.groupSurface)
        .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
        .clickable(interactionSource = interaction, indication = null, enabled = enabled, role = Role.Button, onClick = onClick)
        .padding(horizontal = 9.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(7.dp, Alignment.CenterHorizontally)) {
        MirrorLucideIcon(icon, tint = ink, modifier = Modifier.size(17.dp))
        Text(label, color = ink, fontSize = 13.sp, lineHeight = 17.sp, fontWeight = FontWeight.Medium)
    }
}

// webhooks =================================================================

@Composable
private fun MgrWebhooksSection(
    repository: PulseRepository,
    conversationId: String,
    isAdmin: Boolean,
    clipboard: androidx.compose.ui.platform.ClipboardManager,
    onNote: (String) -> Unit,
) {
    val clipboardContext = androidx.compose.ui.platform.LocalContext.current
    if (!isAdmin) {
        Text("Webhook credentials are available to admins only.", color = MirrorArt.TextSoft, fontSize = 12.sp)
        return
    }
    var webhooks by remember { mutableStateOf<List<Webhook>?>(null) }
    var loadError by remember { mutableStateOf(false) }
    var createOpen by remember { mutableStateOf(false) }
    var deleteTarget by remember { mutableStateOf<Webhook?>(null) }
    // Section 12 item 7 - capability rotation (fresh token, old URL dies).
    var rotateTarget by remember { mutableStateOf<Webhook?>(null) }
    var pending by remember { mutableStateOf(false) }
    var revision by remember { mutableStateOf(0L) }
    val scope = rememberCoroutineScope()

    fun load() {
        if (pending) return
        revision += 1
        val ticket = revision
        val epoch = repository.attachmentSessionKey()
        loadError = false
        scope.launch {
            val result = mgrRepositoryResult { repository.webhooks(conversationId) }
            if (ticket != revision || epoch != repository.attachmentSessionKey()) return@launch
            result.fold(
                onSuccess = { webhooks = it; loadError = false },
                onFailure = { webhooks = null; loadError = true },
            )
        }
    }
    LaunchedEffect(conversationId) { load() }

    Column(Modifier.fillMaxWidth()) {
        MgrSectionHeader(icon = "LWebhook", label = "Webhooks", count = webhooks?.size?.toString() ?: "")
        when {
            webhooks == null && !loadError -> MgrSkeletonRows(rows = 2, circle = true)
            loadError -> MgrInlineError("Could not load webhooks.", onRetry = { load() })
            webhooks!!.isEmpty() -> Column(
                Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(16.dp))
                    .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(16.dp))
                    .padding(vertical = 20.dp, horizontal = 16.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                MirrorLucideIcon("LWebhook", tint = MirrorArt.Faint, modifier = Modifier.size(24.dp))
                Spacer(Modifier.height(8.dp))
                Text("No webhooks yet", color = MirrorArt.TextSoft, fontSize = 12.sp, fontWeight = FontWeight.Medium)
                Text(
                    if (isAdmin) "Create one to let outside services post into this chat." else "Admins can add Discord-style integrations here.",
                    color = MirrorArt.Faint,
                    fontSize = 11.sp,
                    textAlign = TextAlign.Center,
                    lineHeight = 15.sp,
                )
            }
            else -> Column(
                Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(16.dp))
                    .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535))
                    .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(16.dp))
                    .padding(6.dp),
            ) {
                for (webhook in webhooks!!) {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .heightIn(min = 52.dp)
                            .clip(RoundedCornerShape(12.dp))
                            .padding(horizontal = 8.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        Box(
                            Modifier
                                .size(12.dp)
                                .clip(CircleShape)
                                .background(MirrorArt.avatarBrush(webhook.avatarColor)),
                        )
                        Column(Modifier.weight(1f)) {
                            Text(
                                webhook.name,
                                color = MirrorArt.Text,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            // Section 12 item 7 - the rotation receipt is honest
                            // truth on the row (fresh token + rotatedAt stamp).
                            val stamp = buildString {
                                append("/api/webhooks/${webhook.token}")
                                append(" · added ${mgrStamp(webhook.createdAtIso)}")
                                val rotated = mgrStamp(webhook.rotatedAtIso)
                                if (rotated.isNotEmpty()) append(" · rotated $rotated")
                            }
                            Text(
                                stamp,
                                color = MirrorArt.Faint,
                                fontSize = 11.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                        MgrIconButton(
                            "Copy ${webhook.name} webhook URL",
                            onClick = {
                                val url = webhook.url
                                val origin = PulseEndpoints.gatewayHttpUrl.trimEnd('/')
                                val absolute = when {
                                    origin.isBlank() -> url
                                    url.startsWith("http://") || url.startsWith("https://") -> url
                                    else -> origin.removeSuffix("/api") + url
                                }
                                app.pulse.ui.text.SensitiveClipboard.copy(clipboardContext, "webhook url", absolute)
                                onNote("Webhook URL copied")
                            },
                        ) {
                            MirrorLucideIcon("LCopy", tint = MirrorArt.Dim, modifier = Modifier.size(16.dp))
                        }
                        if (isAdmin) {
                            MgrIconButton("Rotate ${webhook.name} webhook URL", onClick = { if (!pending) rotateTarget = webhook }) {
                                MirrorLucideIcon("LRefreshCw", tint = MirrorArt.Dim, modifier = Modifier.size(16.dp))
                            }
                            MgrIconButton("Delete ${webhook.name}", onClick = { if (!pending) deleteTarget = webhook }) {
                                MirrorLucideIcon("LTrash2", tint = MirrorArt.Dim, modifier = Modifier.size(16.dp))
                            }
                        }
                    }
                }
            }
        }
        if (isAdmin && webhooks != null && !loadError) {
            Spacer(Modifier.height(8.dp))
            MgrWideButton(label = "Create webhook", leading = "LPlus", onClick = { createOpen = true })
        }
    }

    if (createOpen) {
        MgrCreateWebhookModal(
            pending = pending,
            onClose = { if (!pending) createOpen = false },
            onConfirm = create@ { name ->
                if (pending) return@create
                revision += 1
                val epoch = repository.attachmentSessionKey()
                pending = true
                scope.launch {
                    try {
                        val result = mgrRepositoryResult { repository.createWebhook(conversationId, name) }
                        if (epoch != repository.attachmentSessionKey()) return@launch
                        result.fold(
                            onSuccess = { created ->
                                revision += 1
                                webhooks = (webhooks.orEmpty().filterNot { it.id == created.id }) + created
                                loadError = false
                                onNote("Webhook \"${created.name}\" created")
                                createOpen = false
                            },
                            onFailure = { e -> onNote(e.message ?: "Could not create the webhook") },
                        )
                    } finally { pending = false }
                }
            },
        )
    }
    deleteTarget?.let { target ->
        MgrConfirmModal(
            title = "Delete \"${target.name}\"?",
            body = "Its URL stops working immediately. Messages it already posted stay in the chat.",
            confirmLabel = "Delete",
            destructive = true,
            pending = pending,
            onClose = { if (!pending) deleteTarget = null },
            onConfirm = remove@ {
                if (pending) return@remove
                revision += 1
                val epoch = repository.attachmentSessionKey()
                pending = true
                scope.launch {
                    try {
                        val result = mgrRepositoryResult { repository.deleteWebhook(target.token) }
                        if (epoch != repository.attachmentSessionKey()) return@launch
                        result.fold(
                            onSuccess = {
                                revision += 1
                                webhooks = webhooks.orEmpty().filterNot { it.id == target.id }
                                loadError = false
                                onNote("Webhook deleted")
                                deleteTarget = null
                            },
                            onFailure = { e -> onNote(e.message ?: "Could not delete the webhook") },
                        )
                    } finally { pending = false }
                }
            },
        )
    }
    // Section 12 item 7 - rotate confirms BEFORE the old capability dies; the
    // row updates IN PLACE (fresh token/url, rotatedAt stamp, same slot).
    rotateTarget?.let { target ->
        MgrConfirmModal(
            title = "Rotate \"${target.name}\"?",
            body = "It gets a fresh URL and the current one stops working immediately.",
            confirmLabel = "Rotate",
            destructive = false,
            pending = pending,
            onClose = { if (!pending) rotateTarget = null },
            onConfirm = rotate@ {
                if (pending) return@rotate
                revision += 1
                val epoch = repository.attachmentSessionKey()
                pending = true
                scope.launch {
                    try {
                        val result = mgrRepositoryResult { repository.rotateWebhook(target.token) }
                        if (epoch != repository.attachmentSessionKey()) return@launch
                        result.fold(
                            onSuccess = { rotated ->
                                revision += 1
                                webhooks = webhooks.orEmpty().map { if (it.id == rotated.id) rotated else it }
                                loadError = false
                                onNote("Webhook URL rotated - the old one is dead")
                                rotateTarget = null
                            },
                            onFailure = { e -> onNote(e.message ?: "Could not rotate the webhook") },
                        )
                    } finally { pending = false }
                }
            },
        )
    }
}

@Composable
private fun MgrCreateWebhookModal(
    pending: Boolean,
    onClose: () -> Unit,
    onConfirm: (String) -> Unit,
) {
    var name by remember { mutableStateOf("") }
    val trimmed = name.trim()
    val valid = trimmed.isNotEmpty() && trimmed.length <= WEBHOOK_NAME_MAX
    MgrModalShell(title = "Create webhook", onClose = onClose, dismissEnabled = !pending) {
        Text("Create webhook", color = MirrorArt.Text, fontSize = 16.sp, fontWeight = FontWeight.Bold)
        Spacer(Modifier.height(4.dp))
        Text(
            "Outside services POST to its URL and drop messages into this chat as a named sender.",
            color = MirrorArt.Faint,
            fontSize = 12.sp,
            lineHeight = 16.sp,
        )
        Spacer(Modifier.height(12.dp))
        MgrTextField(
            value = name,
            onValue = { if (!pending && it.length <= WEBHOOK_NAME_MAX) name = it },
            placeholder = "e.g. Deploys · CI · Weather",
        )
        Text(
            "${trimmed.length}/$WEBHOOK_NAME_MAX",
            color = MirrorArt.Faint,
            fontSize = 10.sp,
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 4.dp),
            textAlign = TextAlign.End,
        )
        Spacer(Modifier.height(12.dp))
        MgrModalActions {
            MgrModalButton(label = "Cancel", destructive = false, enabled = !pending, pending = false, onClick = onClose, modifier = Modifier.weight(1f))
            MgrModalButton(
                label = "Create",
                destructive = false,
                enabled = valid && !pending,
                pending = pending,
                onClick = { onConfirm(trimmed) },
                modifier = Modifier.weight(1f),
            )
        }
    }
}

// leaderboard ==============================================================

@Composable
private fun MgrLeaderboardSection(
    repository: PulseRepository,
    conversationId: String,
    viewerId: String,
    onOpenFull: () -> Unit,
) {
    val epoch = repository.attachmentSessionKey()
    var rows by remember(repository, conversationId, viewerId, epoch) { mutableStateOf<List<LeaderboardRowDto>?>(null) }
    var loadError by remember(repository, conversationId, viewerId, epoch) { mutableStateOf(false) }
    val scope = rememberCoroutineScope()

    fun load() {
        scope.launch(Dispatchers.IO) {
            val result = mgrRepositoryResult { repository.leaderboard(conversationId) }
            withContext(Dispatchers.Main) {
                if (epoch == null || repository.viewerId != viewerId || repository.attachmentSessionKey() != epoch) return@withContext
                result.fold(
                    onSuccess = {
                        rows = it.rows
                        loadError = false
                    },
                    onFailure = { rows = null; loadError = true },
                )
            }
        }
    }
    LaunchedEffect(conversationId, epoch) { load() }

    Column(Modifier.fillMaxWidth()) {
        MgrSectionHeader(icon = "LBarChart3", label = "Leaderboard", count = rows?.size?.toString() ?: "")
        Column(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(16.dp))
                .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535))
                .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(16.dp))
                .padding(6.dp),
        ) {
            when {
                rows == null && !loadError -> MgrSkeletonRows(rows = 3, circle = true)
                loadError -> Text(
                    "Could not load the leaderboard.",
                    color = MirrorArt.TextSoft,
                    fontSize = 12.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 12.dp),
                    textAlign = TextAlign.Center,
                )
                rows!!.isEmpty() -> Text(
                    "No ranked members yet.",
                    color = MirrorArt.TextSoft,
                    fontSize = 12.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 12.dp),
                    textAlign = TextAlign.Center,
                )
                else -> for ((index, row) in rows!!.take(3).withIndex()) {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .heightIn(min = 44.dp)
                            .clip(RoundedCornerShape(12.dp))
                            .padding(horizontal = 8.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        Text(
                            "${index + 1}",
                            color = when (index) {
                                0 -> MgrInk.Bronze
                                1 -> MirrorArt.Dim
                                else -> MgrInk.Orange
                            },
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.width(24.dp),
                            textAlign = TextAlign.Center,
                        )
                        Box(
                            Modifier
                                .size(28.dp)
                                .clip(CircleShape)
                                .background(MirrorArt.avatarBrush(row.color)),
                            contentAlignment = Alignment.Center,
                        ) {
                            Text(
                                row.name.take(1).uppercase(),
                                color = Color.White,
                                fontSize = 10.sp,
                                fontWeight = FontWeight.Bold,
                            )
                        }
                        Text(
                            row.name + if (row.userId == viewerId) " · you" else "",
                            color = MirrorArt.Text,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier.weight(1f),
                        )
                        Text(
                            "${row.gameWins} wins",
                            color = MirrorArt.Accent2,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        MgrWideButton(label = "View full leaderboard", leading = "LBarChart3", onClick = onOpenFull)
    }
}

/** web leaderboard-sheet.tsx - the full drawer with confirmed room activity. */
@Composable
private fun MgrLeaderboardDrawer(
    repository: PulseRepository,
    conversationId: String,
    viewerId: String,
    onDismiss: () -> Unit,
) {
    val accent = BotanicalChrome.accent
    val secondaryInk = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)
    val epoch = repository.attachmentSessionKey()
    var page by remember(repository, conversationId, viewerId, epoch) { mutableStateOf<LeaderboardPageDto?>(null) }
    var loadError by remember(repository, conversationId, viewerId, epoch) { mutableStateOf(false) }
    val scope = rememberCoroutineScope()

    fun load() {
        scope.launch(Dispatchers.IO) {
            val result = mgrRepositoryResult { repository.leaderboard(conversationId) }
            withContext(Dispatchers.Main) {
                if (epoch == null || repository.viewerId != viewerId || repository.attachmentSessionKey() != epoch) return@withContext
                result.fold(
                    onSuccess = {
                        page = it
                        loadError = false
                    },
                    onFailure = { page = null; loadError = true },
                )
            }
        }
    }
    LaunchedEffect(conversationId, epoch) {
        load()
        while (true) {
            delay(20_000)
            load()
        }
    }

    MgrLeaderboardViewport(onDismiss = onDismiss, header = { showTrophy ->
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(10f))) {
            if (showTrophy) Box(
                Modifier.size(authoredChromeDp(40f)).clip(RoundedCornerShape(authoredChromeDp(14f)))
                    .background(accent.copy(alpha = 0.16f)),
                contentAlignment = Alignment.Center,
            ) {
                MirrorLucideIcon("LTrophy", tint = accent, modifier = Modifier.size(authoredChromeDp(20f)))
            }
            Column(Modifier.weight(1f)) {
                Text("Leaderboard", color = MirrorArt.Text, fontSize = 15.sp, fontWeight = FontWeight.Bold,
                    maxLines = 2, overflow = TextOverflow.Ellipsis, modifier = Modifier.semantics { heading() })
                Text("Room points · wins · posts", color = secondaryInk, fontSize = 11.sp,
                    maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
            MgrIconButton("Close leaderboard", onClick = onDismiss) {
                MirrorLucideIcon("LX", tint = MirrorArt.Dim, modifier = Modifier.size(authoredChromeDp(18f)))
            }
        }
    }) {
        val rows = page?.rows
        when {
            page == null && !loadError -> Row(
                Modifier.fillMaxWidth().padding(vertical = authoredChromeDp(32f)),
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                MirrorLucideIcon("LLoaderCircle", tint = accent, modifier = Modifier.size(authoredChromeDp(18f)))
                Spacer(Modifier.width(authoredChromeDp(8f)))
                Text("Ranking the room…", color = secondaryInk, fontSize = 13.sp, modifier = Modifier.weight(1f, fill = false))
            }
            loadError -> Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text("Could not load the leaderboard.", color = MirrorArt.TextSoft, fontSize = 13.sp)
                Spacer(Modifier.height(authoredChromeDp(8f)))
                Box(
                    Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp).clip(CircleShape)
                        .clickable(role = Role.Button, onClick = { load() }),
                    contentAlignment = Alignment.Center,
                ) {
                    Text("Try again", color = BotanicalChrome.text, fontSize = 12.sp, fontWeight = FontWeight.Bold,
                        modifier = Modifier.clip(CircleShape).background(BotanicalChrome.field)
                            .border(1.dp, BotanicalChrome.border, CircleShape)
                            .padding(horizontal = authoredChromeDp(16f), vertical = authoredChromeDp(6f)))
                }
            }
            rows != null && rows.isEmpty() -> Text(
                "No members to rank yet.",
                color = secondaryInk,
                fontSize = 13.sp,
                modifier = Modifier.fillMaxWidth().padding(vertical = authoredChromeDp(32f)),
                textAlign = TextAlign.Center,
            )
            rows != null -> {
                val maxPosts = rows.maxOfOrNull { it.messageCount } ?: 0L
                Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(authoredChromeDp(4f))) {
                    rows.forEachIndexed { index, row ->
                        MgrLeaderboardRow(row, index, maxPosts, viewerId)
                    }
                }
            }
        }
    }
}

/** Tall windows can keep the title anchored; in a short safe area or with larger
 * text, the same title, Retry/empty state and ranks share one bounded scroll. */
@Composable
private fun MgrLeaderboardViewport(
    onDismiss: () -> Unit,
    header: @Composable (showTrophy: Boolean) -> Unit,
    content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit,
) {
    val scroll = rememberScrollState()
    val corner = authoredChromeDp(24f)
    val shape = RoundedCornerShape(topStart = corner, topEnd = corner)
    Box(Modifier.fillMaxSize().background(MgrInk.Scrim)) {
        Box(Modifier.matchParentSize().clickable(onClick = onDismiss).clearAndSetSemantics {})
        BoxWithConstraints(Modifier.matchParentSize()
            .windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime)).clipToBounds()) {
            val side = minOf(authoredChromeDp(16f), maxWidth / 10)
            val vertical = minOf(authoredChromeDp(12f), maxHeight / 10)
            val bodyWindow = (maxHeight - vertical * 2).coerceAtLeast(0.dp)
            val gap = authoredChromeDp(12f)
            val headerBudget = maxOf(48.dp, with(LocalDensity.current) { 62.sp.toDp() })
            val fixedTitle = bodyWindow >= headerBudget + gap + 48.dp
            val showTrophy = maxWidth - side * 2 >= 48.dp + authoredChromeDp(112f)
            Column(
                Modifier.align(Alignment.BottomCenter).widthIn(max = authoredChromeDp(620f)).fillMaxWidth()
                    .clip(shape).background(BotanicalChrome.sheet).border(1.dp, BotanicalChrome.border, shape)
                    .semantics { paneTitle = "Leaderboard" }
                    .pointerInput(Unit) { awaitPointerEventScope { while (true) awaitPointerEvent() } }
                    .padding(horizontal = side, vertical = vertical),
            ) {
                if (fixedTitle) {
                    Box(Modifier.fillMaxWidth().heightIn(max = bodyWindow - gap - 48.dp)) { header(showTrophy) }
                    Spacer(Modifier.height(gap))
                    Column(Modifier.fillMaxWidth().heightIn(max = authoredChromeDp(420f))
                        .verticalScroll(scroll), content = content)
                } else {
                    Column(Modifier.fillMaxWidth().heightIn(max = bodyWindow).verticalScroll(scroll)) {
                        header(showTrophy)
                        Spacer(Modifier.height(gap))
                        content()
                    }
                }
            }
        }
    }
}

@Composable
private fun MgrLeaderboardRow(row: LeaderboardRowDto, index: Int, maxPosts: Long, viewerId: String) {
    val accent = BotanicalChrome.accent
    val isMe = row.userId == viewerId
    val pct = if (maxPosts > 0) ((row.messageCount * 100L) / maxPosts).toInt().coerceIn(4, 100) else 0
    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(if (isMe) accent.copy(alpha = 0.14f) else BotanicalChrome.field)
            .border(1.dp, if (isMe) accent.copy(alpha = 0.42f) else BotanicalChrome.border, RoundedCornerShape(16.dp))
            .padding(horizontal = 12.dp, vertical = 10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Text(
                "${index + 1}",
                color = when (index) {
                    0 -> MgrInk.Bronze
                    1 -> MirrorArt.Dim
                    2 -> MgrInk.Orange
                    else -> MirrorArt.Faint
                },
                fontSize = 13.sp,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.width(24.dp),
                textAlign = TextAlign.Center,
            )
            Box(
                Modifier
                    .size(36.dp)
                    .clip(CircleShape)
                    .background(MirrorArt.avatarBrush(row.color)),
                contentAlignment = Alignment.Center,
            ) {
                Text(row.name.take(1).uppercase(), color = Color.White, fontSize = 12.sp, fontWeight = FontWeight.Bold)
            }
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(
                        row.name,
                        color = MirrorArt.Text,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    if (isMe) {
                        Text(
                            "You",
                            color = accent,
                            fontSize = 9.sp,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier
                                .clip(RoundedCornerShape(50))
                                .background(accent.copy(alpha = 0.20f))
                                .padding(horizontal = 6.dp, vertical = 2.dp),
                        )
                    }
                }
                Spacer(Modifier.height(4.dp))
                Box(
                    Modifier
                        .fillMaxWidth()
                        .height(6.dp)
                        .clip(CircleShape)
                        .background(Color(0x1AFFFFFF)),
                ) {
                    Box(
                        Modifier
                            .fillMaxWidth(pct / 100f)
                            .height(6.dp)
                            .clip(CircleShape)
                            .background(Brush.horizontalGradient(listOf(Color(0xFFFBBF24), Color(0xFFD97706)))),
                    )
                }
            }
            Spacer(Modifier.width(8.dp))
            Column(horizontalAlignment = Alignment.End) {
                Text("${row.messageCount}", color = accent, fontSize = 14.sp, fontWeight = FontWeight.ExtraBold)
                Text("POSTS", color = MirrorArt.Faint, fontSize = 9.sp, fontWeight = FontWeight.Bold, letterSpacing = 0.6.sp)
            }
        }
        Spacer(Modifier.height(6.dp))
        Text(
            "${row.gameWins} win${if (row.gameWins == 1L) "" else "s"} · ${row.tournamentPoints} pt${if (row.tournamentPoints == 1L) "" else "s"}",
            color = MirrorArt.Faint,
            fontSize = 10.sp,
            fontWeight = FontWeight.SemiBold,
            modifier = Modifier.padding(start = 34.dp),
        )
    }
}

// tournaments ==============================================================

@Composable
private fun MgrTournamentSection(
    repository: PulseRepository,
    conversationId: String,
    onStart: () -> Unit,
) {
    var seasons by remember { mutableStateOf<List<app.pulse.protocol.TournamentSummaryDto>?>(null) }
    var loadError by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()

    fun load() {
        scope.launch(Dispatchers.IO) {
            val result = mgrRepositoryResult { repository.tournaments(conversationId) }
            withContext(Dispatchers.Main) {
                result.fold(
                    onSuccess = {
                        seasons = it.tournaments
                        loadError = false
                    },
                    onFailure = { loadError = true; if (it is app.pulse.domain.sync.PrivateGameUnavailableException) seasons = null },
                )
            }
        }
    }
    LaunchedEffect(conversationId) { load() }

    Column(Modifier.fillMaxWidth()) {
        MgrSectionHeader(icon = "LTrophy", label = "Tournament", count = seasons?.size?.toString() ?: "")
        Column(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(16.dp))
                .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535))
                .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(16.dp))
                .padding(6.dp),
        ) {
            when {
                seasons == null && !loadError -> MgrSkeletonRows(rows = 2, circle = true)
                loadError -> Text(
                    "Could not load tournaments.",
                    color = MirrorArt.TextSoft,
                    fontSize = 12.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 12.dp),
                    textAlign = TextAlign.Center,
                )
                seasons!!.isEmpty() -> Text(
                    "No seasons yet - start one below.",
                    color = MirrorArt.TextSoft,
                    fontSize = 12.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 12.dp),
                    textAlign = TextAlign.Center,
                )
                else -> for (season in seasons!!.take(5)) {
                    val running = season.status == "running"
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .heightIn(min = 52.dp)
                            .clip(RoundedCornerShape(12.dp))
                            .padding(horizontal = 8.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        Box(
                            Modifier
                                .size(32.dp)
                                .clip(RoundedCornerShape(10.dp))
                                .background(Brush.linearGradient(listOf(Color(0xFFFBBF24), Color(0xFFD97706)))),
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LTrophy", tint = Color.White, modifier = Modifier.size(16.dp))
                        }
                        Column(Modifier.weight(1f)) {
                            Text(
                                season.name,
                                color = MirrorArt.Text,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Text(
                                "Tic-tac-toe · ${season.playerCount ?: 0} ${if ((season.playerCount ?: 0) == 1) "player" else "players"} · ${mgrStamp(season.createdAt)}".trimEnd(),
                                color = MirrorArt.Faint,
                                fontSize = 11.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                        Row(
                            Modifier
                                .clip(CircleShape)
                                .background(if (running) MgrInk.AmberSoft else Color(0x1A9B8C7B))
                                .padding(horizontal = 8.dp, vertical = 3.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(4.dp),
                        ) {
                            if (running) {
                                val pulse = rememberInfiniteTransition(label = "seasonPulse")
                                val dot by pulse.animateFloat(
                                    initialValue = 1f,
                                    targetValue = 0.35f,
                                    animationSpec = infiniteRepeatable(tween(800), RepeatMode.Reverse),
                                    label = "seasonDot",
                                )
                                Box(
                                    Modifier
                                        .size(6.dp)
                                        .alpha(dot)
                                        .clip(CircleShape)
                                        .background(MirrorArt.Accent),
                                )
                            } else {
                                Box(
                                    Modifier
                                        .size(6.dp)
                                        .clip(CircleShape)
                                        .background(MirrorArt.Dim),
                                )
                            }
                            Text(
                                if (running) "Running" else "Finished",
                                color = if (running) MirrorArt.Accent2 else MirrorArt.Dim,
                                fontSize = 9.sp,
                                fontWeight = FontWeight.Bold,
                                letterSpacing = 0.6.sp,
                            )
                        }
                    }
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        MgrWideButton(label = "Start tournament", leading = "LPlus", onClick = onStart)
    }
}

// members ==================================================================

@Composable
private fun MgrMembersCard(
    members: List<app.pulse.domain.model.ConversationMember>,
    directory: Map<String, User>,
    presence: Set<String>,
    viewerId: String,
    isAdmin: Boolean,
    canManage: Boolean,
    onManage: (app.pulse.domain.model.ConversationMember) -> Unit,
    onOpenUser: (String) -> Unit,
) {
    val sorted = remember(members) {
        members.sortedWith(
            compareBy<app.pulse.domain.model.ConversationMember> { if (it.role == "admin") 0 else 1 }
                .thenBy { it.name.lowercase(Locale.US) },
        )
    }
    Column(Modifier.fillMaxWidth()) {
        Row(
            Modifier
                .fillMaxWidth()
                .padding(horizontal = 4.dp)
                .padding(bottom = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                "Members",
                color = MirrorArt.Faint,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                letterSpacing = 0.8.sp,
                modifier = Modifier.weight(1f),
            )
            Text("${members.size}", color = MirrorArt.Dim, fontSize = 11.sp, fontWeight = FontWeight.Medium)
        }
        Column(
            Modifier
                .fillMaxWidth()
                .heightIn(max = 320.dp)
                .clip(RoundedCornerShape(16.dp))
                .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535))
                .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(16.dp))
                .padding(6.dp)
                .verticalScroll(rememberScrollState()),
        ) {
            if (sorted.isEmpty()) {
                Text(
                    "No members yet.",
                    color = MirrorArt.TextSoft,
                    fontSize = 12.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 24.dp),
                    textAlign = TextAlign.Center,
                )
            }
            for (member in sorted) {
                val isMe = member.id == viewerId
                val user = directory[member.id]
                MgrMemberRow(
                    member = member,
                    handle = user?.handle?.takeIf { it.isNotBlank() },
                    lastSeenIso = user?.lastSeen,
                    isMe = isMe,
                    online = presence.contains(member.id),
                    isAdmin = isAdmin,
                    canManage = canManage,
                    isTargetAdmin = member.role == "admin",
                    onOpenUser = { onOpenUser(member.id) },
                    onManage = { onManage(member) },
                )
            }
        }
    }
}

@Composable
private fun MgrMemberRow(
    member: app.pulse.domain.model.ConversationMember,
    handle: String?,
    lastSeenIso: String?,
    isMe: Boolean,
    online: Boolean,
    isAdmin: Boolean,
    canManage: Boolean,
    isTargetAdmin: Boolean,
    onOpenUser: () -> Unit,
    onManage: () -> Unit,
) {

    val profile = remember(member.id) { MutableInteractionSource() }
    val focused by profile.collectIsFocusedAsState()
    val shape = RoundedCornerShape(14.dp)
    Row(Modifier.fillMaxWidth().heightIn(min = 58.dp).padding(horizontal = 3.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(2.dp)) {
        Row(Modifier.weight(1f).heightIn(min = 52.dp).clip(shape)
            .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
            .clickable(interactionSource = profile, indication = null, role = Role.Button,
                onClickLabel = "Open member profile", onClick = onOpenUser).padding(horizontal = 6.dp, vertical = 6.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(9.dp)) {
            MirrorAvatar(name = member.name, color = member.color, isGroup = false, groupId = "",
                online = online, showPresence = true, sizeDp = 40, cornerDp = 20, modifier = Modifier.clearAndSetSemantics {})
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                    Text(if (isMe) "${member.name} (you)" else member.name,
                        color = BotanicalChrome.text, fontSize = 15.sp, lineHeight = 19.sp,
                        fontWeight = FontWeight.SemiBold, maxLines = 2, overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f, fill = false))
                    MirrorVerifiedMark(member.verificationBadge)
                }
                val details = listOfNotNull(
                    "Admin".takeIf { isTargetAdmin },
                    handle?.trim()?.takeIf { it.isNotEmpty() }?.let { "@${it.trimStart('@')}" },
                    if (lastSeenIso.isNullOrBlank()) "Last seen hidden" else "Active ${mgrStamp(lastSeenIso)}",
                )
                Text(details.joinToString(" · "), color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp,
                    maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
        }
        if (isAdmin && !isMe) {
            MgrIconButton("Manage ${member.name}", onClick = onManage.takeIf { canManage }) {
                MirrorLucideIcon("LKebab", tint = BotanicalChrome.muted, modifier = Modifier.size(18.dp))
            }
        }
    }
}

@Composable
private fun MgrSheetAction(icon: String, label: String, tint: Color, onClick: () -> Unit) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    Row(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(if (pressed) Color.White.copy(alpha = 0.07f) else Color.Transparent)
            .clickable(interactionSource = interaction, indication = null, onClick = onClick)
            .padding(horizontal = 12.dp, vertical = 11.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        MirrorLucideIcon(icon, tint = tint, modifier = Modifier.size(18.dp))
        Text(label, color = if (tint == MgrInk.RoseStrong) tint else MirrorArt.Text, fontSize = 13.5.sp, fontWeight = FontWeight.Medium)
    }
}

// DM body ==================================================================

@Composable
private fun MgrDmBody(
    members: List<app.pulse.domain.model.ConversationMember>,
    directory: Map<String, User>,
    viewerId: String,
) {
    val other = members.firstOrNull { it.id != viewerId } ?: members.firstOrNull()
    if (other == null) {
        Text(
            "This chat has no other members yet.",
            color = MirrorArt.TextSoft,
            fontSize = 13.sp,
            modifier = Modifier.padding(32.dp),
            textAlign = TextAlign.Center,
        )
        return
    }
    val user = directory[other.id]
    Column(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = authoredChromeDp(16f)),
    ) {
        Box(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(24.dp))
                .background(Brush.verticalGradient(MirrorArt.avatarGradient(other.color)))
                .padding(20.dp),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                MirrorAvatar(
                    name = other.name,
                    color = other.color,
                    isGroup = false,
                    groupId = "",
                    online = false,
                    showPresence = false,
                    sizeDp = 72,
                    cornerDp = 22,
                )
                Column(Modifier.weight(1f)) {
                    Text(
                        other.name,
                        color = Color.White,
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    if (!user?.handle.isNullOrBlank()) {
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                            MirrorLucideIcon("LAtSign", tint = MgrInk.White85, modifier = Modifier.size(12.dp))
                            Text(user?.handle.orEmpty(), color = MgrInk.White85, fontSize = 13.sp, fontWeight = FontWeight.Medium)
                        }
                    }
                    if (!user?.statusText.isNullOrBlank()) {
                        Text(user?.statusText.orEmpty(), color = MgrInk.White75, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                }
            }
        }
        Spacer(Modifier.height(16.dp))
        Column(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(16.dp))
                .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535))
                .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(16.dp))
                .padding(14.dp),
        ) {
            Text(
                "About",
                color = MirrorArt.Faint,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                letterSpacing = 0.8.sp,
            )
            Spacer(Modifier.height(4.dp))
            Text(
                user?.bio?.takeIf { it.isNotBlank() } ?: "-",
                color = MirrorArt.TextSoft,
                fontSize = 14.sp,
                lineHeight = 20.sp,
            )
            Spacer(Modifier.height(8.dp))
            Text(
                if (user?.lastSeen.isNullOrBlank()) "Last seen hidden" else "Last active ${mgrStamp(user?.lastSeen)}",
                color = MirrorArt.Faint,
                fontSize = 11.sp,
            )
        }
    }
}

// shared chrome ============================================================

@Composable
private fun MgrIconButton(
    label: String,
    onClick: (() -> Unit)? = null,
    content: @Composable () -> Unit,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val focused by interaction.collectIsFocusedAsState()
    val shape = RoundedCornerShape(14.dp)
    Box(Modifier.size(48.dp).clip(shape)
        .background(if (pressed || focused) BotanicalChrome.pressedSurface else Color.Transparent)
        .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
        .clickable(interactionSource = interaction, indication = null, enabled = onClick != null,
            role = Role.Button, onClick = { onClick?.invoke() }).semantics { contentDescription = label },
        contentAlignment = Alignment.Center) {
        Box(Modifier.clearAndSetSemantics {}) { content() }
    }
}

@Composable
private fun MgrSectionHeader(icon: String, label: String, count: String) {
    Row(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 4.dp)
            .padding(bottom = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        MirrorLucideIcon(icon, tint = MirrorArt.Faint, modifier = Modifier.size(13.dp))
        Spacer(Modifier.width(6.dp))
        Text(
            label.uppercase(Locale.US),
            color = MirrorArt.Faint,
            fontSize = 11.sp,
            fontWeight = FontWeight.SemiBold,
            letterSpacing = 0.8.sp,
            modifier = Modifier.weight(1f),
        )
        Text(count, color = MirrorArt.Dim, fontSize = 11.sp, fontWeight = FontWeight.Medium)
    }
}

@Composable
private fun MgrWideButton(label: String, leading: String, onClick: () -> Unit) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    Row(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 44.dp)
            .clip(RoundedCornerShape(12.dp))
            .background(if (pressed) MgrInk.AmberSoft else Color.Transparent)
            .border(1.dp, Color(0x66FFB454), RoundedCornerShape(12.dp))
            .clickable(interactionSource = interaction, indication = null, onClick = onClick)
            .padding(horizontal = 16.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.Center,
    ) {
        MirrorLucideIcon(leading, tint = MirrorArt.Accent2, modifier = Modifier.size(16.dp))
        Spacer(Modifier.width(8.dp))
        Text(label, color = MirrorArt.Accent2, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
    }
}

@Composable
private fun MgrPillButton(label: String, amber: Boolean, onClick: () -> Unit) {
    Text(
        label,
        color = if (amber) Color(0xFF20150C) else BotanicalChrome.text,
        fontSize = 12.sp,
        fontWeight = FontWeight.Bold,
        modifier = Modifier
            .clip(CircleShape)
            .background(if (amber) BotanicalChrome.control(MirrorArt.Accent, 0xFFF2AAC8, 0xFFB7D6C6) else BotanicalChrome.field)
            .border(1.dp, if (amber) Color.Transparent else BotanicalChrome.border, CircleShape)
            .clickable(onClick = onClick)
            .padding(horizontal = 16.dp, vertical = 6.dp),
    )
}

@Composable
private fun MgrTextField(
    value: String, onValue: (String) -> Unit, placeholder: String,
    enabled: Boolean = true, label: String = placeholder,
) {
    var focused by remember { mutableStateOf(false) }
    val shape = RoundedCornerShape(14.dp)
    BasicTextField(
        value = value, onValueChange = onValue, enabled = enabled, singleLine = true,
        textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 14.sp, lineHeight = 19.sp),
        cursorBrush = SolidColor(BotanicalChrome.accent),
        modifier = Modifier.fillMaxWidth().onFocusChanged { focused = it.hasFocus }
            .semantics { contentDescription = label.trimEnd('…', '.') },
        decorationBox = { inner ->
            Box(Modifier.fillMaxWidth().heightIn(min = 48.dp).clip(shape).background(BotanicalChrome.field)
                .border(1.dp, if (focused) BotanicalChrome.accent else BotanicalChrome.border, shape)
                .padding(horizontal = 12.dp, vertical = 8.dp), contentAlignment = Alignment.CenterStart) {
                if (value.isEmpty()) Text(placeholder, color = BotanicalChrome.muted, fontSize = 14.sp,
                    maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.clearAndSetSemantics {})
                inner()
            }
        },
    )
}

@Composable
private fun MgrModalShell(
    title: String, onClose: () -> Unit, dismissEnabled: Boolean = true,
    content: @Composable androidx.compose.foundation.layout.ColumnScope.(Dp) -> Unit,
) {
    // Webhook editors are mounted inside the group's scroll. A bounded
    // window keeps the same modal reachable there as well as at the root.
    Dialog(
        onDismissRequest = { if (dismissEnabled) onClose() },
        properties = DialogProperties(dismissOnBackPress = dismissEnabled, dismissOnClickOutside = false,
            securePolicy = SecureFlagPolicy.Inherit, usePlatformDefaultWidth = false, decorFitsSystemWindows = false),
    ) {
        BoxWithConstraints(Modifier.fillMaxSize().background(MgrInk.Scrim)
            .windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime)), contentAlignment = Alignment.Center) {
            Box(Modifier.matchParentSize().clickable(enabled = dismissEnabled, onClick = onClose).clearAndSetSemantics {})
            val safeHeight = maxHeight
            val shape = RoundedCornerShape(authoredChromeDp(21f))
            Column(Modifier.padding(horizontal = minOf(authoredChromeDp(12f), maxWidth / 10),
                vertical = minOf(authoredChromeDp(7f), safeHeight / 10))
                .widthIn(max = authoredChromeDp(420f)).fillMaxWidth().heightIn(max = safeHeight)
                .clip(shape).background(BotanicalChrome.sheet)
                .then(if (app.pulse.ui.LocalPulseHighContrast.current) Modifier.border(1.dp, BotanicalChrome.border, shape) else Modifier)
                .semantics { paneTitle = title }
                .pointerInput(Unit) { awaitPointerEventScope { while (true) awaitPointerEvent() } }
                .verticalScroll(rememberScrollState()).padding(authoredChromeDp(15f))) { content(safeHeight) }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun MgrModalActions(content: @Composable RowScope.() -> Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val gap = authoredChromeDp(8f)
        val minLane = maxOf(96.dp, with(LocalDensity.current) { 14.sp.toDp() * 7 })
        FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(gap),
            verticalArrangement = Arrangement.spacedBy(gap),
            maxItemsInEachRow = if (maxWidth < minLane * 2 + gap) 1 else 2) { content() }
    }
}

@Composable
private fun MgrConfirmModal(
    title: String,
    body: String,
    confirmLabel: String,
    destructive: Boolean,
    pending: Boolean,
    onClose: () -> Unit,
    onConfirm: () -> Unit,
    error: String = "",
) {
    MgrModalShell(title = title, onClose = onClose, dismissEnabled = !pending) {
        Text(title, color = BotanicalChrome.text, fontSize = 18.sp, lineHeight = 23.sp, fontWeight = FontWeight.SemiBold,
            modifier = Modifier.semantics { heading() })
        Spacer(Modifier.height(6.dp))
        Text(body, color = BotanicalChrome.muted, fontSize = 14.sp, lineHeight = 20.sp)
        if (error.isNotBlank()) Text(error, color = Color(0xFFF9B3AE), fontSize = 13.sp, lineHeight = 18.sp,
            modifier = Modifier.padding(top = 6.dp).semantics { liveRegion = LiveRegionMode.Polite })
        Spacer(Modifier.height(16.dp))
        MgrModalActions {
            MgrModalButton(label = "Cancel", destructive = false, enabled = !pending, pending = false, onClick = onClose, modifier = Modifier.weight(1f))
            MgrModalButton(label = confirmLabel, destructive = destructive, enabled = !pending, pending = pending, onClick = onConfirm, modifier = Modifier.weight(1f))
        }
    }
}

@Composable
private fun MgrModalButton(
    label: String,
    destructive: Boolean,
    enabled: Boolean,
    pending: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val still = app.pulse.ui.LocalPulseReducedMotion.current
    val bg by animateColorAsState(
        targetValue = when {
            !enabled -> BotanicalChrome.groupSurface
            destructive -> Color(0xFFF9B3AE)
            else -> BotanicalChrome.accent
        },
        animationSpec = if (still) androidx.compose.animation.core.snap() else androidx.compose.animation.core.tween(130),
        label = "mgrModalBtn",
    )
    val ink = if (enabled) app.pulse.ui.pulseInkOnAccent(bg) else BotanicalChrome.muted
    Row(
        modifier
            .heightIn(min = 48.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(bg)
            .clickable(enabled = enabled, role = Role.Button, onClick = onClick)
            .then(if (pending) Modifier.semantics { contentDescription = "$label, in progress" } else Modifier)
            .padding(horizontal = 10.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.Center,
    ) {
        if (pending) {
            MirrorLucideIcon("LLoaderCircle", tint = ink, modifier = Modifier.size(14.dp))
        } else {
            Text(
                label,
                color = ink,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold,
                textAlign = TextAlign.Center,
            )
        }
    }
}

@Composable
private fun MgrAddModal(
    repository: PulseRepository,
    conversationId: String,
    existingIds: Set<String>,
    onClose: () -> Unit,
    pending: Boolean,
    error: String,
    onAdd: (List<String>) -> Unit,
) {
    var users by remember { mutableStateOf<List<User>?>(null) }
    var loadError by remember { mutableStateOf(false) }
    var query by remember { mutableStateOf("") }
    var selected by remember { mutableStateOf<Set<String>>(emptySet()) }

    LaunchedEffect(Unit) {
        val result = mgrRepositoryResult { repository.users() }
        withContext(Dispatchers.Main) {
            result.fold(
                onSuccess = { users = it },
                onFailure = { loadError = true },
            )
        }
    }

    MgrModalShell(title = "Add members", onClose = onClose, dismissEnabled = !pending) { safeHeight ->
        Text("Add members", color = BotanicalChrome.text, fontSize = 18.sp, fontWeight = FontWeight.SemiBold,
            modifier = Modifier.semantics { heading() })
        Spacer(Modifier.height(4.dp))
        Text(
            "Pick people already on this Pulse. They start with no unread backlog.",
            color = MirrorArt.Faint,
            fontSize = 12.sp,
            lineHeight = 16.sp,
        )
        Spacer(Modifier.height(12.dp))
        MgrTextField(value = query, onValue = { if (it.length <= 40) query = it }, placeholder = "Search people…")
        Spacer(Modifier.height(8.dp))
        val candidateHeight = minOf(authoredChromeDp(260f), maxOf(safeHeight * .55f, minOf(48.dp, safeHeight)))
        Column(
            Modifier
                .fillMaxWidth()
                .heightIn(min = minOf(authoredChromeDp(120f), candidateHeight), max = candidateHeight)
                .clip(RoundedCornerShape(12.dp))
                .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535))
                .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(12.dp))
                .padding(6.dp)
                .verticalScroll(rememberScrollState()),
        ) {
            val q = query.trim().lowercase(Locale.US)
            val candidates = (users ?: emptyList())
                .filter { it.id !in existingIds }
                .filter { u ->
                    q.isEmpty() || u.name.lowercase(Locale.US).contains(q) || u.handle.lowercase(Locale.US).contains(q)
                }
            when {
                users == null && !loadError -> MgrSkeletonRows(rows = 4, circle = true)
                loadError -> Text(
                    "Could not load people. Close and try again.",
                    color = MirrorArt.TextSoft,
                    fontSize = 12.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 24.dp),
                    textAlign = TextAlign.Center,
                )
                candidates.isEmpty() -> Text(
                    if (q.isNotEmpty()) "No one matches that search." else "Everyone on this Pulse is already here.",
                    color = MirrorArt.TextSoft,
                    fontSize = 12.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 24.dp),
                    textAlign = TextAlign.Center,
                )
                else -> for (user in candidates) {
                    val checked = user.id in selected
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .heightIn(min = 52.dp)
                            .clip(RoundedCornerShape(10.dp))
                            .toggleable(value = checked, enabled = !pending, role = Role.Checkbox) { selectedNow ->
                                selected = if (selectedNow) selected + user.id else selected - user.id
                            }
                            .padding(horizontal = 8.dp, vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        Box(
                            Modifier
                                .size(22.dp)
                                .clip(CircleShape)
                                .background(if (checked) MirrorArt.Accent else Color.Transparent)
                                .border(1.dp, if (checked) MirrorArt.Accent else Color(0x33FFFFFF), CircleShape),
                            contentAlignment = Alignment.Center,
                        ) {
                            if (checked) {
                                MirrorLucideIcon("LCheck", tint = Color.White, modifier = Modifier.size(14.dp))
                            }
                        }
                        MirrorAvatar(
                            name = user.name,
                            color = user.color,
                            isGroup = false,
                            groupId = "",
                            online = false,
                            showPresence = false,
                            sizeDp = 36,
                            cornerDp = 18,
                        )
                        Column(Modifier.weight(1f)) {
                            Text(
                                user.name,
                                color = MirrorArt.Text,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            if (user.handle.isNotBlank()) {
                                Text("@${user.handle}", color = MirrorArt.Faint, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            }
                        }
                    }
                }
            }
        }
        if (error.isNotEmpty()) {
            Spacer(Modifier.height(8.dp))
            Text(error, color = MgrInk.Rose, fontSize = 12.sp)
        }
        Spacer(Modifier.height(12.dp))
        MgrModalActions {
            MgrModalButton(label = "Cancel", destructive = false, enabled = !pending, pending = false, onClick = onClose, modifier = Modifier.weight(1f))
            MgrModalButton(
                label = if (selected.isEmpty()) "Add" else "Add ${selected.size}",
                destructive = false,
                enabled = selected.isNotEmpty() && !pending,
                pending = pending,
                onClick = { if (!pending) onAdd(selected.toList()) },
                modifier = Modifier.weight(1.4f),
            )
        }
    }
}

@Composable
private fun MgrRenameModal(
    currentName: String,
    pending: Boolean,
    onClose: () -> Unit,
    onConfirm: (String) -> Unit,
    error: String = "",
) {
    var name by remember(currentName) { mutableStateOf(currentName) }
    val trimmed = name.trim()
    val valid = trimmed.isNotEmpty() && trimmed.length <= GROUP_NAME_MAX && trimmed != currentName
    MgrModalShell(title = "Rename group", onClose = onClose, dismissEnabled = !pending) {
        Text("Rename group", color = BotanicalChrome.text, fontSize = 18.sp, fontWeight = FontWeight.SemiBold,
            modifier = Modifier.semantics { heading() })
        Spacer(Modifier.height(4.dp))
        Text(
            "Visible to every member. 1-$GROUP_NAME_MAX characters.",
            color = MirrorArt.Faint,
            fontSize = 12.sp,
        )
        Spacer(Modifier.height(12.dp))
        MgrTextField(value = name, onValue = { if (!pending && it.length <= GROUP_NAME_MAX) name = it }, placeholder = "Group name", enabled = !pending)
        Text(
            "${trimmed.length}/$GROUP_NAME_MAX",
            color = MirrorArt.Faint,
            fontSize = 10.sp,
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 4.dp),
            textAlign = TextAlign.End,
        )
        if (error.isNotBlank()) Text(error, color = Color(0xFFF9B3AE), fontSize = 13.sp, lineHeight = 18.sp,
            modifier = Modifier.padding(top = 6.dp).semantics { liveRegion = LiveRegionMode.Polite })
        Spacer(Modifier.height(12.dp))
        MgrModalActions {
            MgrModalButton(label = "Cancel", destructive = false, enabled = !pending, pending = false, onClick = onClose, modifier = Modifier.weight(1f))
            MgrModalButton(
                label = "Save name",
                destructive = false,
                enabled = valid && !pending,
                pending = pending,
                onClick = { onConfirm(trimmed) },
                modifier = Modifier.weight(1f),
            )
        }
    }
}

// skeletons + errors =======================================================

@Composable
private fun MgrInlineError(message: String, onRetry: () -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(MgrInk.Rose10)
            .padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(message, color = BotanicalChrome.glyph(MirrorArt.TextSoft), fontSize = 12.sp, fontWeight = FontWeight.Medium)
        Spacer(Modifier.height(8.dp))
        MgrPillButton(label = "Try again", amber = false, onClick = onRetry)
    }
}

@Composable
private fun MgrSkeleton() {
    val pulse = rememberInfiniteTransition(label = "mgrSkeleton")
    val alpha by pulse.animateFloat(
        initialValue = 0.5f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(tween(700), RepeatMode.Reverse),
        label = "mgrSkeletonAlpha",
    )
    Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            Box(
                Modifier
                    .alpha(alpha)
                    .size(72.dp)
                    .clip(RoundedCornerShape(22.dp))
                    .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)),
            )
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Box(Modifier.alpha(alpha).fillMaxWidth(0.66f).height(20.dp).clip(RoundedCornerShape(8.dp)).background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)))
                Box(Modifier.alpha(alpha).fillMaxWidth(0.33f).height(14.dp).clip(RoundedCornerShape(7.dp)).background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)))
            }
        }
        Spacer(Modifier.height(16.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            repeat(3) {
                Box(
                    Modifier
                        .alpha(alpha)
                        .weight(1f)
                        .height(72.dp)
                        .clip(RoundedCornerShape(16.dp))
                        .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)),
                )
            }
        }
        Spacer(Modifier.height(16.dp))
        repeat(5) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Box(Modifier.alpha(alpha).size(44.dp).clip(CircleShape).background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)))
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Box(Modifier.alpha(alpha).fillMaxWidth(0.5f).height(14.dp).clip(RoundedCornerShape(7.dp)).background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)))
                    Box(Modifier.alpha(alpha).fillMaxWidth(0.33f).height(12.dp).clip(RoundedCornerShape(6.dp)).background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)))
                }
            }
        }
    }
}

@Composable
private fun MgrSkeletonRows(rows: Int, circle: Boolean) {
    val pulse = rememberInfiniteTransition(label = "mgrRows")
    val alpha by pulse.animateFloat(
        initialValue = 0.5f,
        targetValue = 1f,
        animationSpec = infiniteRepeatable(tween(700), RepeatMode.Reverse),
        label = "mgrRowsAlpha",
    )
    Column(Modifier.fillMaxWidth().padding(6.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        repeat(rows) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Box(
                    Modifier
                        .alpha(alpha)
                        .size(if (circle) 30.dp else 36.dp)
                        .clip(if (circle) CircleShape else RoundedCornerShape(10.dp))
                        .background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)),
                )
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Box(Modifier.alpha(alpha).fillMaxWidth(0.5f).height(13.dp).clip(RoundedCornerShape(6.dp)).background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)))
                    Box(Modifier.alpha(alpha).fillMaxWidth(0.33f).height(11.dp).clip(RoundedCornerShape(6.dp)).background(BotanicalChrome.control(MgrInk.Glass, 0x9E322438, 0x9E243535)))
                }
            }
        }
    }
}

@Composable
private fun MgrLoadError(onRetry: () -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = authoredChromeDp(32f), vertical = authoredChromeDp(64f)),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        MirrorLucideIcon("LUsersRound", tint = MirrorArt.Faint, modifier = Modifier.size(30.dp))
        Spacer(Modifier.height(12.dp))
        Text("Could not load the conversation info.", color = BotanicalChrome.glyph(MirrorArt.TextSoft), fontSize = 13.sp, fontWeight = FontWeight.Medium, textAlign = TextAlign.Center)
        Spacer(Modifier.height(12.dp))
        MgrPillButton(label = "Try again", amber = false, onClick = onRetry)
    }
}
