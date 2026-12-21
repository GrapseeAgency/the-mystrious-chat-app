package app.pulse.android.mirror


import app.pulse.protocol.StoryVideoSticker
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import app.pulse.feature.stories.PhotoFilter
import app.pulse.feature.stories.PhotoSticker
import app.pulse.feature.stories.StickerPlacement
import app.pulse.feature.stories.renderStoryFilter
import androidx.compose.foundation.gestures.Orientation
import androidx.compose.foundation.gestures.draggable
import androidx.compose.foundation.gestures.rememberDraggableState
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.navigationBarsPadding
import app.pulse.feature.stories.ComposerState
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.Text
import android.os.SystemClock
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.feature.stories.StoryViewerInput
import app.pulse.feature.stories.StoryViewerStateMachine
import kotlinx.coroutines.isActive
import kotlinx.coroutines.ensureActive
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.model.CallLogEntry
import app.pulse.domain.model.Channel
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.ConversationMember
import app.pulse.domain.model.FolderSummary
import app.pulse.domain.model.StoryGroup
import app.pulse.domain.model.User
import app.pulse.domain.repository.PulseRepository
import app.pulse.feature.stories.confirmLinkedPresentation
import app.pulse.core.PulseEndpoints
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/**
 * R62 - the REAL mirror pages behind every dock tab and header icon:
 * Calls (live call log), Updates (channel directory with real subscribe),
 * the New-chat sheet (createDm), the home kebab menu, the story viewer and
 * the text-story composer. Every tap does something against the gateway -
 * zero dead controls, zero mock data.
 */

/**
 * Absolute gateway URL for a stored upload path. The wire stores photos as
 * "/api/uploads/<file>" (web uploads) or a bare "<file>" (older rows), so
 * the prefix is applied only when missing - the old double-prefix made every
 * web-uploaded photo render blank inside the app.
 */
internal fun mirrorUploadHttp(path: String): String =
    PulseEndpoints.http(if (path.startsWith("/api/uploads/")) path else "/api/uploads/$path")

/** New chat sheet: real user directory + createDm on tap. */
@Composable
internal fun MirrorNewChatSheet(
    repository: PulseRepository,
    onDismiss: () -> Unit,
    onOpened: (String) -> Unit,
) {
    val actionRepository = repository.boundToCurrentAccount()
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    var directoryError by remember { mutableStateOf<String?>(null) }
    var directoryRetry by remember { mutableStateOf(0) }
    var directoryLoading by remember { mutableStateOf(false) }
    var directoryTicket by remember { mutableStateOf(0L) }
    var actionError by remember { mutableStateOf<String?>(null) }
    var users by remember { mutableStateOf<List<User>>(emptyList()) }
    var query by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf<String?>(null) }
    // R73 - the web NewChatSheet carries THREE modes (dm/group/channel,
    // main-shell.tsx:529). The mirror had DM only - channel creation rides
    // the real POST /api/channels + subscribe chain here.
    var mode by remember { mutableStateOf("dm") }
    var channelName by remember { mutableStateOf("") }
    var channelDesc by remember { mutableStateOf("") }
    var channelError by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(actionRepository, query, directoryRetry) {
        directoryTicket++
        val ticket = directoryTicket
        directoryLoading = true
        directoryError = null
        try {
            delay(250)
            app.pulse.domain.sync.confirmedAction({ actionRepository.users(query) }) { loaded ->
                if (ticket == directoryTicket) users = loaded.filter { it.id != actionRepository.viewerId }
            }.getOrThrow()
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: Exception) {
            if (ticket == directoryTicket) directoryError = "People couldn't be loaded. Tap to retry."
        } finally { if (ticket == directoryTicket) directoryLoading = false }
    }

    val accent = BotanicalChrome.accent
    val inkOnAccent = app.pulse.ui.pulseInkOnAccent(accent)
    val secondary = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)
    MirrorSheet(title = if (mode == "dm") "New chat" else "New channel", onDismiss = onDismiss) {
        Row(
            Modifier
                .fillMaxWidth()
                .padding(bottom = 8.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            for ((value, label) in listOf("dm" to "Direct message", "channel" to "Channel")) {
                Box(
                    Modifier
                        .clip(CircleShape)
                        .background(if (mode == value) accent.copy(alpha = 0.18f) else BotanicalChrome.field)
                        .semantics { this.selected = mode == value }
                        .border(1.dp, if (mode == value) MirrorArt.Hairline else Color.Transparent, CircleShape)
                        .mirrorPressClick(onClick = { if (busy == null) mode = value })
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                ) {
                    Text(
                        label,
                        color = if (mode == value) MirrorArt.Text else secondary,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.SemiBold,
                    )
                }
            }
        }
        if (mode == "channel") {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("The name and description appear in the channel directory. Only subscribers can see posts.",
                    color = secondary, fontSize = 12.sp)
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(BotanicalChrome.field)
                        .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(12.dp))
                        .padding(horizontal = 12.dp, vertical = 10.dp),
                ) {
                    Box(Modifier.weight(1f)) {
                        if (channelName.isBlank()) Text("Channel name", color = secondary, fontSize = 13.sp)
                        BasicTextField(
                            value = channelName,
                            onValueChange = { if (it.length <= 48) channelName = it },
                            singleLine = true,
                            textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 13.sp),
                            cursorBrush = SolidColor(accent),
                            modifier = Modifier.fillMaxWidth(),
                        )
                    }
                }
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(BotanicalChrome.field)
                        .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(12.dp))
                        .padding(horizontal = 12.dp, vertical = 10.dp),
                ) {
                    Box(Modifier.weight(1f)) {
                        if (channelDesc.isBlank()) Text("Purpose (optional)", color = secondary, fontSize = 13.sp)
                        BasicTextField(
                            value = channelDesc,
                            onValueChange = { if (it.length <= 140) channelDesc = it },
                            textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 13.sp),
                            cursorBrush = SolidColor(accent),
                            maxLines = 2,
                            modifier = Modifier.fillMaxWidth(),
                        )
                    }
                }
                channelError?.let { Text(it, color = MirrorArt.Red, fontSize = 12.sp) }
                Box(
                    Modifier
                        .align(Alignment.End)
                        .clip(CircleShape)
                        .background(accent)
                        .mirrorPressClick(enabled = busy == null, onClick = {
                            if (channelName.isBlank()) {
                                channelError = "Give the channel a name"
                            } else {
                                busy = "channel"
                                val name = channelName.trim()
                                val description = channelDesc.trim().ifBlank { null }
                                actionScope.launch {
                                    try {
                                        app.pulse.domain.sync.confirmedAction({ actionRepository.createChannel(name, description, null) }) {
                                            onOpened(it.id)
                                        }.getOrThrow()
                                    } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                        throw cancelled
                                    } catch (failure: Exception) {
                                        channelError = failure.message ?: "Couldn't confirm channel creation. Check Channels before retrying."
                                    } finally { busy = null }
                                }
                            }
                        })
                        .padding(horizontal = 18.dp, vertical = 9.dp),
                ) {
                    Text(
                        if (busy == "channel") "Creating..." else "Create channel",
                        color = inkOnAccent,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold,
                    )
                }
            }
        } else {
        Row(
            Modifier
                .fillMaxWidth()
                .height(40.dp)
                .clip(CircleShape)
                .background(BotanicalChrome.field)
                .border(1.dp, MirrorArt.Hairline, CircleShape)
                .padding(horizontal = 16.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            MirrorLucideIcon("LSearch", tint = secondary, modifier = Modifier.size(16.dp))
            Box(Modifier.weight(1f)) {
                if (query.isBlank()) Text("Search people…", color = secondary, fontSize = 14.sp)
                BasicTextField(
                    value = query,
                    onValueChange = { query = it },
                    singleLine = true,
                    textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 14.sp),
                    cursorBrush = SolidColor(accent),
                    modifier = Modifier.fillMaxWidth(),
                )
            }
        }
        Spacer(Modifier.height(8.dp))
        if (directoryLoading) Text("Loading people…", color = secondary, fontSize = 12.sp)
        directoryError?.let { Text(it, color = accent, fontSize = 12.sp,
            modifier = Modifier.clickable { directoryRetry++ }.padding(8.dp)) }
        actionError?.let { Text(it, color = accent, fontSize = 12.sp, modifier = Modifier.padding(8.dp)) }
        if (users.isEmpty() && !directoryLoading && directoryError == null) {
            MirrorEmptyState("No people found", "Invite someone to Pulse and they will appear here.")
        }
        Column(
            Modifier
                .fillMaxWidth()
                .height(320.dp),
        ) {
            LazyColumn {
                items(users, key = { it.id }) { user ->
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(14.dp))
                            .clickable(enabled = busy == null) {
                                busy = user.id
                                actionError = null
                                actionScope.launch {
                                    try {
                                        app.pulse.domain.sync.confirmedAction({ actionRepository.createDm(user.id) }) { onOpened(it.id) }.getOrThrow()
                                    } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                        throw cancelled
                                    } catch (failure: Exception) {
                                        actionError = failure.message ?: "Couldn't open this chat. Try again."
                                    } finally { busy = null }
                                }
                            }
                            .padding(horizontal = 4.dp, vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        MirrorAvatar(
                            name = user.name,
                            color = user.color,
                            isGroup = false,
                            groupId = "",
                            online = false,
                            showPresence = false,
                            sizeDp = 44,
                            cornerDp = 22,
                        )
                        Column(Modifier.weight(1f)) {
                            Text(
                                if (busy == user.id) "Opening chat…" else user.name,
                                color = BotanicalChrome.text,
                                fontSize = 15.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            if (user.handle.isNotBlank()) {
                                Text("@${user.handle}", color = secondary, fontSize = 12.sp)
                            }
                        }
                    }
                }
            }
        }
        }
    }
}

/** Home kebab menu - web KEBAB_CONTENT_CLS language, real actions only. */
@Composable
/**
 * R64 - the home kebab menu as the web's chats-tab R54-c dropdown: three
 * labelled sections (ACTIONS / BROWSE / SYSTEM) with trailing counts, every
 * row wired to a real gateway-backed action. Dark ember dropdown (#1c1610/95,
 * rounded-16, hairline border, 240dp min width) exactly like KEBAB_CONTENT_CLS.
 * R68 - the web menu is scrollable (`max-h-[min(70vh,560px)] overflow-y-auto`)
 * and carries 15 rows; the column now clamps to min(70vh, 560dp) and scrolls,
 * and the Appearance row (Sun + "Dark") closes the gap to the web's full set.
 */
internal fun MirrorKebabMenu(
    archivedCount: Int,
    selfOpen: Boolean,
    mentionCount: Int,
    channelCount: Int,
    archivedUnread: Int = 0,
    onNotifications: () -> Unit,
    pendingRequests: Int,
    onSearch: () -> Unit,
    onNewChat: () -> Unit,
    onNewGroup: () -> Unit,
    onJoinCode: () -> Unit,
    onContacts: () -> Unit,
    onCalls: () -> Unit,
    onArchived: () -> Unit,
    onNoteToSelf: () -> Unit,
    onMentions: () -> Unit,
    onChannels: () -> Unit,
    onFolders: () -> Unit,
    onSaved: () -> Unit,
    onStories: () -> Unit,
    onSettings: () -> Unit,
    onAppearance: () -> Unit,
    onDismiss: () -> Unit,
) {
    Box(
        Modifier
            .fillMaxSize()
            .clickable(onClick = onDismiss),
    ) {
        Column(
            Modifier
                .align(Alignment.TopEnd)
                .statusBarsPadding()
                .padding(top = 62.dp, end = 12.dp)
                // web KEBAB_CONTENT_CLS min-w-[240px] shrink-wraps to exactly
                // 240px (content is narrower) - a FIXED 240dp card, never the
                // fillMaxWidth blowout that stretched the menu edge to edge.
                .width(240.dp)
                // web KEBAB_CONTENT_CLS: max-h-[min(70vh,560px)] overflow-y-auto
                .heightIn(max = minOf(LocalConfiguration.current.screenHeightDp * 0.7f, 560f).dp)
                .clip(RoundedCornerShape(16.dp))
                .background(BotanicalChrome.sheet)
                .border(1.dp, BotanicalChrome.border, RoundedCornerShape(16.dp))
                .verticalScroll(rememberScrollState())
                .padding(6.dp)
                .clickable(enabled = false) {},
        ) {
            MirrorKebabLabel("Actions")
            MirrorKebabItem("LSearch", "Search", onClick = { onDismiss(); onSearch() })
            // web icon: PulseCompose = bold(PencilSimple)
            MirrorKebabItem("PPencilSimpleBold", "New chat", onClick = { onDismiss(); onNewChat() })
            MirrorKebabItem("LUsers", "New group", onClick = { onDismiss(); onNewGroup() })
            MirrorKebabItem("LTicket", "Join with code", onClick = { onDismiss(); onJoinCode() })
            Spacer(Modifier.height(1.dp).fillMaxWidth().background(BotanicalChrome.border))
            MirrorKebabLabel("Browse")
            MirrorKebabItem("LBell", "Notifications", trailing = pendingRequests.takeIf { it > 0 }?.toString().orEmpty(),
                onClick = { onDismiss(); onNotifications() })
            MirrorKebabItem("LBookUser", "Contacts", onClick = { onDismiss(); onContacts() })
            MirrorKebabItem("LPhone", "Calls", onClick = { onDismiss(); onCalls() })
            // web: Archived trailing shows the unread sum when one exists
            MirrorKebabItem(
                "LArchive",
                "Archived",
                trailing = when {
                    archivedUnread > 0 -> "${if (archivedUnread > 99) 99 else archivedUnread} unread"
                    archivedCount > 0 -> archivedCount.toString()
                    else -> ""
                },
                onClick = { onDismiss(); onArchived() },
            )
            MirrorKebabItem("LNotebookPen", "Note to Self", trailing = if (selfOpen) "Open" else "New", onClick = { onDismiss(); onNoteToSelf() })
            MirrorKebabItem("LAtSign", "Mentions", trailing = if (mentionCount > 0) (if (mentionCount > 99) "99+" else mentionCount.toString()) else "", onClick = { onDismiss(); onMentions() })
            MirrorKebabItem("LRadio", "Channels", trailing = channelCount.toString(), onClick = { onDismiss(); onChannels() })
            MirrorKebabItem("LFolderPlus", "Folders", onClick = { onDismiss(); onFolders() })
            Spacer(Modifier.height(1.dp).fillMaxWidth().background(BotanicalChrome.border))
            MirrorKebabLabel("System")
            MirrorKebabItem("LBookmark", "Saved", onClick = { onDismiss(); onSaved() })
            MirrorKebabItem("LCircleDashed", "Stories", onClick = { onDismiss(); onStories() })
            MirrorKebabItem("LSettings", "Settings", onClick = { onDismiss(); onSettings() })
            // web: Sun/Moon + KebabTrailing(isDarkTheme ? 'Dark' : 'Light'); the
            // native mirror is dark-locked, so the row renders the web's dark state.
            MirrorKebabItem("LSun", "Appearance", trailing = "Dark", onClick = { onDismiss(); onAppearance() })
        }
    }
}

/** Section label (web KEBAB_LABEL_CLS): 10px bold uppercase art-faint. */
@Composable
private fun MirrorKebabLabel(text: String) {
    Text(
        text.uppercase(),
        color = MirrorArt.Faint,
        fontSize = 10.sp,
        fontWeight = FontWeight.Bold,
        letterSpacing = 1.4.sp,
        modifier = Modifier.padding(start = 12.dp, end = 12.dp, top = 10.dp, bottom = 4.dp),
    )
}

@Composable
private fun MirrorKebabItem(
    glyph: String,
    label: String,
    trailing: String = "",
    onClick: () -> Unit,
) {
    // web KEBAB_ITEM_CLS data-[highlighted]:bg-white/[0.07] - the row lights up
    // while pressed, no ripple (the web has no ripples, only bg tints).
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    Row(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(if (pressed) BotanicalChrome.accent.copy(alpha = 0.13f) else Color.Transparent)
            .clickable(interactionSource = interaction, indication = null, onClick = onClick)
            .padding(horizontal = 12.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        if (glyph.startsWith("P")) {
            MirrorPhosphorIcon(glyph, tint = BotanicalChrome.accent, modifier = Modifier.size(18.dp))
        } else {
            MirrorLucideIcon(glyph, tint = BotanicalChrome.accent, modifier = Modifier.size(18.dp))
        }
        Text(label, color = BotanicalChrome.text, fontSize = 13.5.sp, fontWeight = FontWeight.Medium)
        if (trailing.isNotEmpty()) {
            Spacer(Modifier.weight(1f))
            Text(
                trailing,
                color = MirrorArt.Faint,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
            )
        }
    }
}

// Each warning is one use, even if the same Story is immediately reviewed again.
private class MirrorStoryRemovalReview(
    val story: String,
    val author: String,
    val expiresAt: Long,
    val hop: StoryViewerStateMachine.StarlinkHop?,
    val focus: Any,
)

/** Full-screen story viewer: real progress bars, tap zones, view marking. */
@Composable
internal fun MirrorStoryViewer(
    group: StoryGroup?,
    author: String,
    repository: PulseRepository,
    ownsVisit: () -> Boolean,
    canPresentFeed: () -> Boolean,
    onDismiss: () -> Unit,
    playbackEnabled: Boolean = true,
    onDeleted: (String) -> Unit = {},
) {
    val owner = repository.attachmentSessionKey()
    androidx.compose.runtime.key(owner, author) {
        MirrorOwnedStoryViewer(group, author, repository, ownsVisit, canPresentFeed, onDismiss, playbackEnabled, onDeleted)
    }
}

@Composable
private fun MirrorOwnedStoryViewer(
    group: StoryGroup?,
    author: String,
    repository: PulseRepository,
    ownsVisit: () -> Boolean,
    canPresentFeed: () -> Boolean,
    onDismiss: () -> Unit,
    playbackEnabled: Boolean,
    onDeleted: (String) -> Unit,
) {
    val owner = remember { repository.attachmentSessionKey() }
    val account = remember { repository.boundToCurrentAccount() }
    val videoAccount = remember(repository, owner) { repository.boundStoryComposer() }
    val visitCurrent by androidx.compose.runtime.rememberUpdatedState(ownsVisit)
    val feedCurrent by androidx.compose.runtime.rememberUpdatedState(canPresentFeed)
    fun ownsViewer() = owner != null && repository.attachmentSessionKey() == owner && visitCurrent()
    fun ownsVideo() = ownsViewer() && feedCurrent() && videoAccount?.attachmentSessionKey() == owner
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var confirmDelete by remember(lifecycle) { mutableStateOf<MirrorStoryRemovalReview?>(null) }
    var deleteFocus by remember(lifecycle) { mutableStateOf(Any()) }
    val deleteViewOpen = remember(lifecycle) { java.util.concurrent.atomic.AtomicBoolean(true) }
    val playbackEnabledNow by androidx.compose.runtime.rememberUpdatedState(playbackEnabled)
    fun retireRemoval() {
        confirmDelete = null
        deleteFocus = Any()
    }
    fun closeViewer() {
        deleteViewOpen.set(false)
        retireRemoval()
        onDismiss()
    }
    var viewersFor by remember { mutableStateOf<String?>(null) }
    var constellationFor by remember { mutableStateOf<String?>(null) }
    var deleting by remember { mutableStateOf(false) }
    var actionError by remember { mutableStateOf<String?>(null) }
    var deletedIds by remember { mutableStateOf(emptySet<String>()) }
    val visibleGroups = listOfNotNull(group?.let { feed ->
        feed.copy(stories = feed.stories.filterNot { it.id in deletedIds })
    })
    val mayPresentFeed = group != null && feedCurrent() && ownsViewer()
    DisposableEffect(lifecycle, deleteViewOpen) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) retireRemoval()
        }
        lifecycle.addObserver(observer)
        onDispose {
            deleteViewOpen.set(false)
            lifecycle.removeObserver(observer)
        }
    }
    val machine = remember(author) { StoryViewerStateMachine(author) }
    val audioPrivacy=app.pulse.feature.stories.rememberStoryAudioPrivacy()
    val state by machine.state.collectAsStateWithLifecycle()
    val index = state.index
    val stories = state.flat.map { it.story }
    val story = state.current?.story
    val video = story?.takeIf { it.isVideo || it.kind == "video" }
    val videoAuthor = state.current?.userId
    val videoId = video?.id
    val videoPath = video?.videoPath
    var videoAttempt by remember(owner, videoId, videoAuthor, videoPath) {
        mutableStateOf(java.util.UUID.randomUUID())
    }
    var failedVideoAttempt by remember(owner, videoId, videoAuthor, videoPath) {
        mutableStateOf<java.util.UUID?>(null)
    }
    var firstFrameAttempt by remember(owner, videoId, videoAuthor, videoPath) { mutableStateOf<java.util.UUID?>(null) }
    var slowVideoAttempt by remember(owner, videoId, videoAuthor, videoPath) { mutableStateOf<java.util.UUID?>(null) }
    val videoFailed = video != null && (videoPath.isNullOrBlank() || failedVideoAttempt == videoAttempt)
    var videoProgress by remember(owner, videoId, videoAuthor, videoPath) { mutableStateOf(0f) }
    var soundtrackAudible by remember(owner, videoId, videoAuthor, videoPath) { mutableStateOf(false) }
    var listening by remember(owner, story?.id, state.current?.userId) { mutableStateOf(false) }
    var videoReadyId by remember(owner, videoId, videoAuthor, videoPath) { mutableStateOf<String?>(null) }
    val phase by lifecycle.currentStateFlow.collectAsState()
    val hop = state.starlinkHop
    val access = androidx.compose.runtime.key(hop) {
        app.pulse.feature.stories.rememberStoryPresentationAccess(story?.id, state.current?.userId, owner,
            mayPresentFeed && playbackEnabled && phase.isAtLeast(Lifecycle.State.RESUMED), owns = {
                val active = machine.state.value
                ownsVideo() && active.starlinkHop == hop && (!active.inLinkedVisit || hop != null)
            }, resolve = { id, author ->
                val signed = requireNotNull(videoAccount)
                signed.confirmLinkedPresentation(id, author, hop, signed.storyPresentationLease(id, author))
            })
    }
    fun canRemove(review: MirrorStoryRemovalReview): Boolean {
        val latest = machine.state.value
        val current = latest.current ?: return false
        return deleteViewOpen.get() && deleteFocus === review.focus &&
            lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && playbackEnabledNow &&
            ownsVideo() && access.currentNow() && !latest.dismissed && latest.starlinkHop == review.hop &&
            review.hop?.crossPair == null && current.mine && current.userId == account.viewerId &&
            current.userId == review.author && current.story.id == review.story &&
            current.story.expiresAtEpochMs == review.expiresAt && review.expiresAt > System.currentTimeMillis() &&
            viewersFor == null && constellationFor == null && actionError == null
    }
    val canPlay = access.isCurrent && playbackEnabled && confirmDelete == null && viewersFor == null &&
        constellationFor == null && !deleting && actionError == null
    fun ownsVideoAttempt(attempt: java.util.UUID): Boolean {
        val active = machine.state.value.current ?: return false
        return video != null && videoAttempt == attempt && !machine.state.value.dismissed &&
            active.userId == videoAuthor && active.story.id == videoId && active.story.videoPath == videoPath &&
            access.currentNow() && ownsVideo() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    }
    fun mayWaitForVideo(attempt: java.util.UUID): Boolean =
        playbackEnabled && ownsVideoAttempt(attempt) && !videoPath.isNullOrBlank() &&
            failedVideoAttempt != attempt && firstFrameAttempt != attempt && !machine.state.value.paused &&
            confirmDelete == null && viewersFor == null && constellationFor == null && !deleting && actionError == null
    val waitingAttempt = videoAttempt.takeIf { mayWaitForVideo(it) }
    LaunchedEffect(waitingAttempt) {
        if (slowVideoAttempt != waitingAttempt) slowVideoAttempt = null
        val attempt = waitingAttempt ?: return@LaunchedEffect
        // This only offers recovery. Slow media keeps its current decoder and can still start normally.
        delay(12_000)
        if (mayWaitForVideo(attempt)) slowVideoAttempt = attempt
    }
    fun resetVideoReadiness() {
        firstFrameAttempt = null
        slowVideoAttempt = null
        videoReadyId = null
        videoProgress = 0f
        soundtrackAudible = false
    }
    LaunchedEffect(access.isCurrent) {
        if (!access.isCurrent) {
            videoAttempt = java.util.UUID.randomUUID()
            failedVideoAttempt = null
            resetVideoReadiness()
            retireRemoval(); viewersFor = null; constellationFor = null
        }
    }
    LaunchedEffect(machine,phase,playbackEnabled) {
        if(!playbackEnabled||!phase.isAtLeast(Lifecycle.State.RESUMED))machine.on(StoryViewerInput.LeaveOffFeedStory)
    }
    val needsPhoto=story?.let{app.pulse.feature.stories.requiresStoryPhoto(it)}==true
    val photoVisible=needsPhoto&&canPlay&&phase.isAtLeast(Lifecycle.State.RESUMED)&&owner!=null&&repository.attachmentSessionKey()==owner
    var photoAttempt by remember(story?.id,story?.imagePath,owner,photoVisible){mutableStateOf(0)}
    var photoReady by remember(story?.id,story?.imagePath,owner,photoVisible,photoAttempt){mutableStateOf(false)}
    val textStory=story?.takeIf{it.kind!="video"&&!it.isVideo&&!needsPhoto}
    val textReady=app.pulse.feature.stories.storyTextFrameReady(textStory?.id,canPlay){
        access.currentNow()&&machine.state.value.current?.story?.id==textStory?.id
    }
    val playbackReady = canPlay && (!needsPhoto || photoReady) && (textStory == null || textReady)
    val autoPlay = playbackReady && !listening && !state.linkFinished

    LaunchedEffect(machine, visibleGroups) {
        machine.on(StoryViewerInput.GroupsUpdated(visibleGroups, System.currentTimeMillis()))
    }
    // Expiry continues while a modal pauses playback; privacy deadlines are not playback time.
    LaunchedEffect(machine, lifecycle, visibleGroups) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (isActive) {
                machine.on(StoryViewerInput.GroupsUpdated(visibleGroups, System.currentTimeMillis()))
                delay(1_000)
            }
        }
    }
    LaunchedEffect(machine, lifecycle, autoPlay, visibleGroups) {
        machine.on(StoryViewerInput.PlaybackBlocked(true, SystemClock.elapsedRealtime()))
        if (!autoPlay) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            machine.on(StoryViewerInput.PlaybackBlocked(false, SystemClock.elapsedRealtime()))
            try {
                while (isActive && access.currentNow() && !listening && !machine.state.value.linkFinished) {
                    val shown=machine.state.value.current?.story
                    if (shown?.isVideo != true && shown?.kind!="video") {
                        machine.on(StoryViewerInput.Tick(SystemClock.elapsedRealtime()))
                    }
                    delay(16)
                }
            } finally {
                machine.on(StoryViewerInput.PlaybackBlocked(true, SystemClock.elapsedRealtime()))
            }
        }
    }
    // A slow/failed view receipt must not freeze playback. Only mark while actually visible.
    LaunchedEffect(machine,state.pendingMark,canPlay,lifecycle,videoReadyId,photoReady,photoVisible,textReady,story?.imagePath) {
        val mark = state.pendingMark ?: return@LaunchedEffect
        val selected=story ?: return@LaunchedEffect
        val displayedExpiry=selected.expiresAtIso?.let { runCatching { java.time.Instant.parse(it).toEpochMilli() }.getOrNull() }
            ?: return@LaunchedEffect
        val video = selected.isVideo || selected.kind == "video"
        if(!canPlay||selected.id!=mark.storyId||(video && videoReadyId!=mark.storyId)||
            (needsPhoto&&(!photoVisible||!photoReady))||(!video&&!needsPhoto&&!textReady))return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            val latest=machine.state.value.current?.story
            if (owner == null || repository.attachmentSessionKey() != owner || machine.state.value.dismissed ||
                latest?.id != selected.id || latest?.imagePath != selected.imagePath || latest?.videoPath != selected.videoPath ||
                (video && (videoReadyId != selected.id || failedVideoAttempt == videoAttempt)) ||
                (selected.expiresAtEpochMs > 0 && selected.expiresAtEpochMs <= System.currentTimeMillis())) return@repeatOnLifecycle
            val markAccount = videoAccount?.takeIf { access.currentNow() && ownsVideo() } ?: return@repeatOnLifecycle
            val policy = access.receiptPolicyNow() ?: return@repeatOnLifecycle
            val result = markAccount.markDisplayedStoryViewed(mark.storyId, displayedExpiry, policy)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!access.currentNow() || !ownsVideo()) return@repeatOnLifecycle
            result.fold(
                onSuccess = { machine.on(StoryViewerInput.ViewMarkOk(mark.storyId, it)) },
                onFailure = { machine.on(StoryViewerInput.ViewMarkFailed(mark.storyId)) },
            )
        }
    }
    LaunchedEffect(story?.id, state.current?.userId, hop) { retireRemoval() }
    LaunchedEffect(story?.id) {
        if (constellationFor != story?.id) constellationFor = null
        if (viewersFor != null && viewersFor != story?.id) viewersFor = null
    }
    LaunchedEffect(state.dismissed) { if (state.dismissed) closeViewer() }
    val selectedAuthor = state.current?.userId
    LaunchedEffect(machine, story?.id, selectedAuthor, hop, access.status, phase) {
        if (story != null && selectedAuthor != null &&
            access.status == app.pulse.feature.stories.StoryAccessStatus.Unavailable &&
            machine.state.value.starlinkHop == hop && ownsVideo() && playbackEnabled &&
            lifecycle.currentState == Lifecycle.State.RESUMED) {
            machine.on(StoryViewerInput.LinkedPresentationUnavailable(story.id, selectedAuthor))
        }
    }
    state.starlinkLoss?.let { loss ->
        fun ownsInterruption() = ownsViewer() && playbackEnabled && lifecycle.currentState == Lifecycle.State.RESUMED &&
            machine.state.value.starlinkLoss == loss
        app.pulse.feature.stories.StarlinkInterruptionGate(
            mayPresentFeed && state.canRecoverStarlinkStart, mayPresentFeed && state.canContinueAfterStarlink,
            onRecover = { toStart ->
                if (ownsInterruption() && ownsVideo())
                    machine.on(StoryViewerInput.RecoverInterruptedStarlink(loss, toStart, System.currentTimeMillis()))
            },
            onClose = { if (ownsInterruption()) closeViewer() },
        )
        return
    }
    // The signed feed can disappear before the reducer processes GroupsUpdated.
    // During that frame do not render the previous author, caption, media or controls.
    if (group == null || !mayPresentFeed) {
        Box(Modifier.fillMaxSize().background(Color.Black))
        return
    }
    if (story != null && !access.isCurrent) {
        app.pulse.feature.stories.StoryAccessGate(access,
            onSkip = { machine.on(StoryViewerInput.TapNext) }, onClose = ::closeViewer)
        return
    }
    val tapZones:@Composable ()->Unit={
        Row(Modifier.fillMaxSize()) {
            Box(
                Modifier
                    .weight(1f)
                    .fillMaxSize()
                    .semantics { contentDescription = "Previous story" }
                    .clickable(enabled = canPlay, role = Role.Button) {
                        if (canPlay && access.currentNow() && machine.state.value.current?.story?.id == story?.id)
                            machine.on(StoryViewerInput.TapPrev)
                    },
            )
            Box(
                Modifier
                    .weight(1f)
                    .fillMaxSize()
                    .semantics { contentDescription = "Next story" }
                    .clickable(enabled = canPlay, role = Role.Button) {
                        if (canPlay && access.currentNow() && machine.state.value.current?.story?.id == story?.id)
                            machine.on(StoryViewerInput.TapNext)
                    },
            )
        }
    }
    Box(
        Modifier
            .fillMaxSize()
            .background(
                if (story?.imagePath != null) SolidColor(Color(0xFF17110C))
                else Brush.verticalGradient(MirrorArt.avatarGradient(story?.background ?: "emerald")),
            ),
    ) {
        if(needsPhoto)tapZones()
        if (video != null) {
            val attempt = videoAttempt
            if (!videoFailed && !videoPath.isNullOrBlank()) {
                androidx.compose.runtime.key(video.id, videoAuthor, videoPath, attempt) {
                    app.pulse.feature.stories.VideoStoryStage(
                        video, lifecycle, !canPlay || state.paused, showCaption = false,
                        showSoundtrackControl = false, soundtrackAudible = soundtrackAudible, audioPrivacy = audioPrivacy,
                        touchNavigation = tapZones,
                        owns = { ownsVideoAttempt(attempt) && failedVideoAttempt != attempt },
                        load = {
                            val bound = videoAccount?.takeIf { ownsVideoAttempt(attempt) && failedVideoAttempt != attempt }
                                ?: throw kotlinx.coroutines.CancellationException("Story playback session changed")
                            bound.downloadStoryVideo(video.id, videoPath).getOrThrow()
                        },
                        onProgress = { point, playing ->
                            if (ownsVideoAttempt(attempt) && failedVideoAttempt != attempt) {
                                videoProgress = point
                                if (playing && firstFrameAttempt == attempt) videoReadyId = video.id
                            }
                        },
                        onFirstFrame = {
                            if (ownsVideoAttempt(attempt) && failedVideoAttempt != attempt) {
                                firstFrameAttempt = attempt
                                slowVideoAttempt = null
                            }
                        },
                        onUnavailable = {
                            if (ownsVideoAttempt(attempt)) {
                                failedVideoAttempt = attempt
                                resetVideoReadiness()
                            }
                        },
                        onFinish = {
                            if (ownsVideoAttempt(attempt) && failedVideoAttempt != attempt && canPlay &&
                                !machine.state.value.paused && videoAuthor != null) {
                                machine.on(StoryViewerInput.VideoCompleted(video.id, videoAuthor))
                            }
                        },
                    )
                }
            }
            val stillOpening = waitingAttempt == attempt && slowVideoAttempt == attempt
            if (canPlay && (videoFailed || stillOpening)) {
                fun mayRecover(): Boolean = playbackEnabled && ownsVideoAttempt(attempt) && confirmDelete == null &&
                    viewersFor == null && constellationFor == null && !deleting && actionError == null &&
                    (videoPath.isNullOrBlank() || failedVideoAttempt == attempt ||
                        (slowVideoAttempt == attempt && mayWaitForVideo(attempt)))
                Column(
                    Modifier.align(Alignment.Center).padding(24.dp).widthIn(max = 320.dp)
                        .background(Color.Black, RoundedCornerShape(18.dp)).padding(18.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    Text(if (stillOpening) "Still opening video" else "Video couldn’t play", color = Color.White,
                        modifier = Modifier.semantics { liveRegion = androidx.compose.ui.semantics.LiveRegionMode.Polite })
                    if (stillOpening) Text("You can keep waiting or try again.", color = Color.White,
                        textAlign = TextAlign.Center)
                    if (!videoPath.isNullOrBlank()) androidx.compose.material3.TextButton(onClick = {
                        if (mayRecover()) {
                            resetVideoReadiness()
                            failedVideoAttempt = null
                            videoAttempt = java.util.UUID.randomUUID()
                        }
                    }) { Text("Try video again", color = Color.White) }
                    androidx.compose.material3.TextButton(onClick = {
                        if (mayRecover()) machine.on(StoryViewerInput.TapNext)
                    }) { Text("Next story", color = Color.White) }
                }
            }
        }else if(story!=null&&photoVisible){
            androidx.compose.runtime.key(story.id,story.imagePath,photoAttempt) {
                app.pulse.feature.stories.StoryPhotoStage(story.id,story.imagePath,story.caption,
                    owns = { access.currentNow() && ownsVideo() && machine.state.value.current?.story?.id == story.id },
                    load = { path ->
                        val bound = videoAccount?.takeIf { access.currentNow() && ownsVideo() } ?: throw IllegalStateException("Story playback session changed")
                        bound.downloadStoryPhoto(story.id, path).getOrThrow()
                    },
                    onDisplayed={
                        val latest=machine.state.value.current?.story
                        if(access.currentNow()&&latest?.id==story.id&&latest?.imagePath==story.imagePath&&ownsVideo()&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)&&
                            viewersFor==null&&constellationFor==null&&confirmDelete==null&&!deleting&&actionError==null)photoReady=true
                    },
                    onRetry={photoAttempt++},
                    onSkip={machine.on(StoryViewerInput.TapNext)},
                    showCaption=false)
            }
        }
        if (!needsPhoto && video == null) tapZones()
        if (story != null && story.music != null && playbackReady &&
            (!state.paused || listening || (state.linkFinished && video == null)) &&
            (video == null || (!videoFailed && videoReadyId == story.id))) {
            val author = state.current?.userId
            val video = story.isVideo || story.kind == "video"
            androidx.compose.runtime.key(story.id, author) {
                fun stillHere(): Boolean {
                    val current = machine.state.value.current
                    return lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && ownsVideo() && access.currentNow() &&
                        current?.story?.id == story.id && current?.userId == author
                }
                Box(Modifier.align(Alignment.BottomStart).padding(start = 20.dp, bottom = 106.dp)
                    .background(Color.Black.copy(alpha = 0.66f), RoundedCornerShape(20.dp))) {
                    app.pulse.feature.stories.StoryMusicPreview(story.music, mixWithVideo = video, audioPrivacy = audioPrivacy,
                        playbackAllowed = { stillHere() },
                        onListening = { engaged ->
                            if (!engaged) listening = false
                            else if (!video && stillHere()) {
                                listening = true
                                machine.on(StoryViewerInput.PlaybackBlocked(true, SystemClock.elapsedRealtime()))
                            }
                        },
                        onAudible = { soundtrackAudible = it })
                }
            }
        }
        if (story != null && canPlay && (state.canReturnFromStarlink || state.linkFinished)) {
            val visibleId = story.id
            val authorId = state.current?.userId
            fun stillShowingStar(): Boolean {
                val active = machine.state.value.current
                return authorId != null && active != null && active.story.id == visibleId && active.userId == authorId &&
                    access.currentNow() && ownsVideo() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            }
            Column(Modifier.align(Alignment.TopStart).statusBarsPadding().padding(start = 12.dp, top = 62.dp)
                .background(Color.Black.copy(alpha = 0.68f), RoundedCornerShape(20.dp))) {
                if (state.canReturnFromStarlink && authorId != null) {
                    androidx.compose.material3.TextButton(onClick = {
                        if (stillShowingStar()) {
                            machine.on(StoryViewerInput.ReturnFromStarlink(visibleId, authorId, System.currentTimeMillis()))
                        }
                    }) { Text("Return to starting story", color = Color.White) }
                }
                if (state.linkFinished) {
                    androidx.compose.material3.TextButton(onClick = {
                        if (stillShowingStar() && machine.state.value.linkFinished) machine.on(StoryViewerInput.TapNext)
                    }) { Text("Continue in feed", color = Color.White) }
                }
            }
        }
        // progress bars - one segment per story, the ACTIVE one fills with
        // the real elapsed fraction (web rAF parity)
        Row(
            Modifier
                .statusBarsPadding()
                .padding(horizontal = 12.dp, vertical = 10.dp)
                .fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            for (i in if(state.linkedOnly!=null) index..index else stories.indices) {
                Box(Modifier.weight(1f).height(2.5.dp).clip(CircleShape).background(MirrorArt.Text.copy(alpha = 0.25f))) {
                    if (i < index) {
                        Box(
                            Modifier
                                .fillMaxWidth()
                                .height(2.5.dp)
                                .background(MirrorArt.Text.copy(alpha = 0.9f)),
                        )
                    } else if (i == index) {
                        Box(
                            Modifier
                                .fillMaxWidth(if (state.linkFinished) 1f else if (video != null) videoProgress else state.progress)
                                .height(2.5.dp)
                                .background(MirrorArt.Text.copy(alpha = 0.9f)),
                        )
                    }
                }
            }
        }
        // header: avatar + name + close
        Row(
            Modifier
                .statusBarsPadding()
                .padding(start = 12.dp, top = 24.dp, end = 12.dp)
                .fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            MirrorAvatar(
                name = if (state.starlinkHop?.crossPair != null) state.current?.userName.orEmpty() else group.user?.name ?: "?",
                color = if (state.starlinkHop?.crossPair != null) state.current?.userColor else group.user?.color,
                isGroup = false,
                groupId = "",
                online = false,
                showPresence = false,
                sizeDp = 34,
                cornerDp = 17,
            )
            Text(
                if (state.starlinkHop?.crossPair != null) state.current?.userName.orEmpty() else group.user?.name ?: "Story",
                color = MirrorArt.Text,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier.weight(1f),
                maxLines = 1,
                overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis,
            )
            if (story != null && group.user?.id != null && owner != null && state.starlinkHop?.crossPair == null) {
                Box(Modifier.size(44.dp).clip(CircleShape).clickable(
                    enabled = canPlay, role = Role.Button,
                ) { retireRemoval(); constellationFor = story.id }, contentAlignment = Alignment.Center) {
                    MirrorLucideIcon("LSparkles", tint = MirrorArt.Text, modifier = Modifier.size(20.dp),
                        description = "Starlink constellation")
                }
            }
            if (group.mine && group.user?.id == account.viewerId && story != null && state.starlinkHop?.crossPair == null) {
                Text("Viewers", color = MirrorArt.Text, fontSize = 12.sp,
                    modifier = Modifier.clip(RoundedCornerShape(8.dp)).clickable(enabled = !deleting) {
                        retireRemoval(); viewersFor = story.id
                    }.padding(8.dp))
                Text(if (deleting) "Deleting…" else "Delete", color = MirrorArt.Accent, fontSize = 12.sp,
                    modifier = Modifier.clip(RoundedCornerShape(8.dp)).clickable(enabled = canPlay && !deleting) {
                        val reviewedAuthor = state.current?.userId ?: return@clickable
                        val reviewed = MirrorStoryRemovalReview(story.id, reviewedAuthor, story.expiresAtEpochMs, hop, deleteFocus)
                        if (confirmDelete == null && !deleting && canRemove(reviewed)) confirmDelete = reviewed
                    }.padding(8.dp))
            }
            Box(
                Modifier
                    .size(36.dp)
                    .clip(CircleShape)
                    .clickable(onClick = ::closeViewer),
                contentAlignment = Alignment.Center,
            ) {
                MirrorLucideIcon("LX", tint = MirrorArt.Text, modifier = Modifier.size(20.dp))
            }
        }
        if (!story?.caption.isNullOrBlank() && (video == null || (!videoFailed && videoReadyId == video.id))) {
            Text(
                story?.caption.orEmpty(),
                color = MirrorArt.Text,
                fontSize = 16.sp,
                lineHeight = 22.sp,
                textAlign = TextAlign.Center,
                modifier = Modifier
                    .align(Alignment.BottomCenter)
                    .navigationBarsPadding()
                    .padding(24.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .background(Color(0x66000000))
                    .padding(14.dp)
                    .fillMaxWidth(),
            )
        }
    }
    confirmDelete?.let { reviewed ->
        if (canRemove(reviewed)) MirrorSheet(title = "Delete this status?", onDismiss = {
            if (confirmDelete === reviewed) confirmDelete = null
        }) {
            Text("This removes the status for everyone. It stays here unless deletion is confirmed.", color = MirrorArt.Dim, fontSize = 13.sp)
            Text("Delete status", color = MirrorArt.Accent,
                modifier = Modifier.fillMaxWidth().clickable(enabled = !deleting, role = Role.Button) {
                    if (confirmDelete !== reviewed || deleting || !canRemove(reviewed)) return@clickable
                    confirmDelete = null
                    deleting = true
                    actionScope.launch {
                        try {
                            if (!canRemove(reviewed)) return@launch
                            requireNotNull(videoAccount).deleteStory(reviewed.story).getOrThrow()
                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                            if (repository.attachmentSessionKey() != owner) return@launch
                            if (machine.state.value.linkedOnly?.story?.id == reviewed.story)
                                machine.on(StoryViewerInput.LeaveOffFeedStory)
                            deletedIds = deletedIds + reviewed.story
                            onDeleted(reviewed.story)
                        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
                        } catch (_: Exception) {
                            if (canRemove(reviewed)) {
                                actionError = "Deletion wasn’t confirmed. Check this status before trying again."
                            }
                        } finally { if (repository.attachmentSessionKey() == owner) deleting = false }
                    }
                }.padding(vertical = 16.dp))
        }
    }
    if (actionError != null) MirrorSheet(title = "Status action", onDismiss = { actionError = null }) {
        Text(actionError.orEmpty(), color = MirrorArt.Text, fontSize = 13.sp)
    }
    viewersFor?.let { id ->
        if (videoAccount != null) androidx.compose.runtime.key(owner, id) {
            MirrorStoryViewersSheet(id, videoAccount, repository, owner,
                currentPresentation = { access.currentNow() }) { viewersFor = null }
        }
    }
    val anchor = constellationFor
    if (owner != null && videoAccount != null && anchor != null && story?.id == anchor) {
        app.pulse.feature.stories.StoryConstellationSheet(
            anchor, author, videoAccount, owner, stories.map { it.id }.toSet(),
            owns = { ownsVideo() },
            onClose = { constellationFor = null },
            ownsCross = {
                val active = machine.state.value
                ownsVideo() && playbackEnabled && access.currentNow() && constellationFor == anchor &&
                    active.current?.story?.id == anchor && active.current?.userId == author && !active.inLinkedVisit
            },
            onCrossOpen = { proof ->
                val active = machine.state.value
                if (ownsVideo() && playbackEnabled && access.currentNow() &&
                    lifecycle.currentState == Lifecycle.State.RESUMED && constellationFor == anchor &&
                    active.current?.story?.id == anchor && active.current?.userId == author && !active.inLinkedVisit &&
                    proof.pair.storyId == anchor && proof.pair.authorId == author && proof.viewerId == videoAccount.viewerId) {
                    audioPrivacy.stopPreview()
                    machine.on(StoryViewerInput.OpenCrossStarlink(proof, proof.viewerId, System.currentTimeMillis()))
                    if (machine.state.value.starlinkHop?.crossPair == proof.pair) constellationFor = null
                }
            },
            onOpen = { id, linked ->
                if (ownsVideo() && playbackEnabled && access.currentNow() &&
                    lifecycle.currentState == Lifecycle.State.RESUMED && constellationFor==anchor &&
                    machine.state.value.current?.userId==author && machine.state.value.current?.story?.id==anchor) {
                    if(linked!=null)machine.on(StoryViewerInput.OpenLinked(anchor,author,linked,System.currentTimeMillis()))
                    else machine.on(StoryViewerInput.JumpTo(id))
                    constellationFor = null
                }
            },
        )
    }

}

/** Reuses the bounded, foreground-only owner window in the primary native shell. */
@Composable
private fun MirrorStoryViewersSheet(storyId: String, account: PulseRepository, repository: PulseRepository, owner: String?,
    currentPresentation: () -> Boolean, onDismiss: () -> Unit) {
    if (owner == null) return
    MirrorSheet(title = "Viewers", onDismiss = onDismiss) {
        app.pulse.feature.stories.StoryViewerWindow(storyId, account, owner,
            owns = { currentPresentation() && repository.attachmentSessionKey() == owner && account.attachmentSessionKey() == owner })
    }
}

/** Mounted text/photo composer using the shared bounded preparation and state policy. */
@Composable
internal fun MirrorStoryComposer(
    repository: PulseRepository,
    photoFirst: Boolean = false,
    onDismiss: () -> Unit,
    onPosted: () -> Unit,
) {
    val owner = repository.attachmentSessionKey()
    androidx.compose.runtime.key(owner) {
        val account = remember(repository) { repository.boundStoryComposer() }
        if (account != null) {
            MirrorOwnedStoryComposer(repository, account, photoFirst, onDismiss, onPosted)
        } else {
            MirrorSheet(title = "New status", onDismiss = onDismiss) {
                Text("Open the composer from your signed-in story account.", color = MirrorArt.Text,
                    modifier = Modifier.padding(16.dp))
            }
        }
    }
}

private class MirrorDraftRemoval(
    val mode: ComposerState.Mode,
    val media: Any,
)

@Composable
private fun MirrorOwnedStoryComposer(repository: PulseRepository, account: PulseRepository, photoFirst: Boolean, onDismiss: () -> Unit, onPosted: () -> Unit) {
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    val owner = remember { repository.attachmentSessionKey() }
    val context = androidx.compose.ui.platform.LocalContext.current
    val previewAudio = app.pulse.feature.stories.rememberStoryAudioPrivacy()
    var clipSoundOpen by remember(owner) { mutableStateOf(false) }
    var cs by remember { mutableStateOf(ComposerState(mode = if (photoFirst) ComposerState.Mode.PHOTO else ComposerState.Mode.TEXT)) }
    var storyMusic by remember { mutableStateOf("none") }
    var videoSticker by remember { mutableStateOf("none") }
    var videoFilter by remember { mutableStateOf("original") }
    var draftVideo by remember { mutableStateOf<app.pulse.feature.stories.StoryVideoDraft?>(null) }
    var draftPhoto by remember { mutableStateOf<app.pulse.feature.stories.StoryPhotoDraft?>(null) }
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    val composerPhase by lifecycle.currentStateFlow.collectAsState()
    var removal by remember(owner) { mutableStateOf<MirrorDraftRemoval?>(null) }
    var originalPhoto by remember { mutableStateOf<String?>(null) }
    var photoFilter by remember { mutableStateOf(PhotoFilter.ORIGINAL) }
    var photoSticker by remember { mutableStateOf(PhotoSticker.NONE) }
    var stickerPlacement by remember { mutableStateOf(StickerPlacement()) }
    var placementDraft by remember { mutableStateOf(StickerPlacement()) }
    var photoJob by remember { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    var pickerOwner by remember { mutableStateOf<String?>(null) }
    var canPickVideo by remember { mutableStateOf(false) }
    fun ownsDraft() = owner != null && repository.attachmentSessionKey() == owner && account.attachmentSessionKey() == owner
    fun activeRemovalMedia(): Any? {
        if (!ownsDraft() || cs.posting || cs.uploading || pickerOwner != null ||
            lifecycle.currentState != Lifecycle.State.RESUMED) return null
        return when (cs.mode) {
            ComposerState.Mode.PHOTO -> draftPhoto
            ComposerState.Mode.VIDEO -> draftVideo
            ComposerState.Mode.TEXT -> null
        }
    }
    val visibleRemovalMedia = if (composerPhase == Lifecycle.State.RESUMED) activeRemovalMedia() else null
    LaunchedEffect(visibleRemovalMedia, cs.mode) {
        val intent = removal
        if (intent != null && (intent.media !== visibleRemovalMedia || intent.mode != cs.mode)) removal = null
    }
    androidx.compose.runtime.DisposableEffect(lifecycle, owner) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_STOP) removal = null
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    fun discardSelectedMedia(intent: MirrorDraftRemoval) {
        if (removal !== intent || cs.mode != intent.mode || activeRemovalMedia() !== intent.media) return
        previewAudio.stopPreview()
        when (intent.mode) {
            ComposerState.Mode.PHOTO -> {
                draftPhoto = null
                originalPhoto = null
                photoFilter = PhotoFilter.ORIGINAL
                photoSticker = PhotoSticker.NONE
                stickerPlacement = StickerPlacement()
                placementDraft = stickerPlacement
                cs = cs.copy(imagePath = null, error = null)
            }
            ComposerState.Mode.VIDEO -> {
                draftVideo = null
                videoFilter = "original"
                videoSticker = "none"
                cs = cs.copy(videoPath = null, error = null)
            }
            ComposerState.Mode.TEXT -> return
        }
        removal = null
    }
    fun hasPendingStickerPlacement() =
        cs.mode == ComposerState.Mode.PHOTO && photoSticker != PhotoSticker.NONE && placementDraft != stickerPlacement
    fun canPostDraft(): Boolean =
        removal == null && !cs.uploading && !cs.posting && pickerOwner == null &&
            cs.caption.length <= ComposerState.CAPTION_MAX && when (cs.mode) {
            ComposerState.Mode.PHOTO -> draftPhoto != null && !hasPendingStickerPlacement()
            ComposerState.Mode.VIDEO -> draftVideo != null
            ComposerState.Mode.TEXT -> cs.canPost
        }
    fun mayPreviewMusic() = removal == null && ownsDraft() && pickerOwner == null && !cs.posting && !cs.uploading &&
        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    val audience = app.pulse.feature.stories.rememberStoryAudiencePrompt(owner) {
        if (ownsDraft()) account.storyPublicationAudience()
        else Result.failure(IllegalStateException("The story session changed."))
    }
    val canPositionVideoSticker = audience.reviewed?.videoStickerPlacementVersion == 1
    val stickerReady = cs.mode != ComposerState.Mode.VIDEO || ':' !in videoSticker || canPositionVideoSticker
    val musicChoices = app.pulse.feature.stories.storySoundtrackChoices(audience.reviewed?.musicCatalogVersion)
    val soundtrackAvailable = storyMusic in musicChoices
    LaunchedEffect(owner) {
        if (ownsDraft()) {
            val supported = account.supportsVideoStories()
            if (ownsDraft()) canPickVideo = supported
        }
    }
    fun cancelPhoto() {
        previewAudio.stopPreview()
        pickerOwner = null
        photoJob?.cancel(); photoJob = null
        cs = cs.withUploading(false)
    }
    val picker = androidx.activity.compose.rememberLauncherForActivityResult(androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia()) { uri ->
        val requestedOwner = pickerOwner
        pickerOwner = null
        if (uri != null && requestedOwner == owner && ownsDraft() && !cs.posting && cs.mode == ComposerState.Mode.PHOTO) {
            photoJob?.cancel()
            cs = cs.withUploading(true).copy(error = null)
            photoJob = actionScope.launch {
                try {
                    val dataUrl = app.pulse.feature.stories.StoryMedia.imageToDataUrl(context, uri).getOrThrow()
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if (!ownsDraft()) return@launch
                    if(cs.mode!=ComposerState.Mode.PHOTO)return@launch
                    draftPhoto=app.pulse.feature.stories.StoryPhotoDraft.prepare(dataUrl,draftPhoto)
                    originalPhoto = dataUrl
                    photoFilter = PhotoFilter.ORIGINAL
                    photoSticker = PhotoSticker.NONE
                    stickerPlacement = StickerPlacement()
                    placementDraft = stickerPlacement
                    cs = cs.copy(imagePath=null,mode=ComposerState.Mode.PHOTO).withUploading(false)
                } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
                } catch (failure: Exception) {
                    if (ownsDraft()) cs = cs.withUploading(false).withError("Couldn't prepare that photo. Your previous photo and caption are kept.")
                }
            }
        }
    }
    val videoPicker = androidx.activity.compose.rememberLauncherForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia()
    ) { uri ->
        val requestedOwner = pickerOwner
        pickerOwner = null
        if (uri != null && requestedOwner == owner && ownsDraft() && !cs.posting &&
            cs.mode == ComposerState.Mode.VIDEO && canPickVideo) {
            photoJob?.cancel()
            cs = cs.withUploading(true).copy(error = null)
            photoJob = actionScope.launch {
                try {
                    val bytes = app.pulse.feature.stories.StoryMedia.videoBytes(context, uri)
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if(ownsDraft()&&cs.mode==ComposerState.Mode.VIDEO){
                        draftVideo=app.pulse.feature.stories.StoryVideoDraft(bytes)
                        cs=cs.copy(videoPath=null).withUploading(false)
                    }
                } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                catch (failure: Exception) {
                    if (ownsDraft() && cs.mode == ComposerState.Mode.VIDEO) {
                        cs = cs.withUploading(false).withError(failure.message ?: "Couldn’t prepare that video.")
                    }
                }
            }
        }
    }
    fun applyPhotoEdit(
        filter: PhotoFilter = photoFilter,
        sticker: PhotoSticker = photoSticker,
        placement: StickerPlacement? = null,
    ) {
        val source = originalPhoto ?: return
        val renderedPlacement = placement ?: stickerPlacement
        if (removal != null || !ownsDraft() || cs.mode != ComposerState.Mode.PHOTO || cs.uploading || cs.posting ||
            (filter == photoFilter && sticker == photoSticker && renderedPlacement == stickerPlacement)) return
        previewAudio.stopPreview()
        cs = cs.withUploading(true).copy(error = null)
        photoJob = actionScope.launch {
            try {
                val rendered = renderStoryFilter(source, filter, sticker, renderedPlacement)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!ownsDraft() || cs.mode != ComposerState.Mode.PHOTO || originalPhoto != source) return@launch
                draftPhoto=app.pulse.feature.stories.StoryPhotoDraft.prepare(rendered,draftPhoto)
                photoFilter = filter
                photoSticker = sticker
                stickerPlacement = renderedPlacement
                if (placement != null || sticker == PhotoSticker.NONE) placementDraft = renderedPlacement
                cs = cs.copy(imagePath=null,mode=ComposerState.Mode.PHOTO).withUploading(false)
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                if (ownsDraft() && cs.mode == ComposerState.Mode.PHOTO) {
                    cs = cs.withUploading(false).withError("Couldn’t apply that edit. Your previous photo is kept.")
                }
            }
        }
    }
    fun openMediaPicker(mode: ComposerState.Mode) {
        if (removal != null || !ownsDraft() || pickerOwner != null || cs.posting || cs.uploading || cs.mode != mode) return
        previewAudio.stopPreview()
        pickerOwner = owner
        val photo = mode == ComposerState.Mode.PHOTO
        val media = if (photo) androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia.ImageOnly
                    else androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia.VideoOnly
        try {
            val request = androidx.activity.result.PickVisualMediaRequest(media)
            if (photo) picker.launch(request) else videoPicker.launch(request)
        } catch (_: Exception) {
            pickerOwner = null
            cs = cs.withError(if (photo) "The photo picker couldn’t open. Try again." else "The video picker couldn’t open. Try again.")
        }
    }
    fun selectMode(mode: ComposerState.Mode) {
        if (removal != null || !ownsDraft() || pickerOwner != null || cs.posting || cs.mode == mode) return
        cancelPhoto()
        cs = cs.withMode(mode)
        if ((mode == ComposerState.Mode.PHOTO && draftPhoto == null) ||
            (mode == ComposerState.Mode.VIDEO && draftVideo == null)) openMediaPicker(mode)
    }
    MirrorSheet(title = "New status", onDismiss = { cancelPhoto(); onDismiss() }) {
        MirrorSheetScroll {
            app.pulse.feature.stories.StoryAudiencePrompt(audience, enabled = !cs.posting && removal == null)
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                val modes = if (canPickVideo) ComposerState.Mode.entries else
                    listOf(ComposerState.Mode.TEXT, ComposerState.Mode.PHOTO)
                modes.forEach { mode ->
                    val active = cs.mode == mode
                    Text(mode.name.lowercase().replaceFirstChar { it.uppercase() },
                        color = if (active) BotanicalChrome.accent else BotanicalChrome.muted,
                        modifier = Modifier.semantics { this.selected = active }
                            .clickable(enabled = !cs.posting && removal == null, role = Role.Button) { selectMode(mode) }
                            .padding(vertical = 12.dp))
                }
                if (cs.uploading && !cs.posting && pickerOwner == null) {
                    androidx.compose.material3.TextButton(onClick = {
                        if (ownsDraft() && cs.uploading && !cs.posting && pickerOwner == null) cancelPhoto()
                    }) { Text("Cancel preparation") }
                }
            }
            Box(Modifier.fillMaxWidth().height(180.dp).clip(RoundedCornerShape(18.dp))
                .background(if (cs.mode == ComposerState.Mode.TEXT) Brush.verticalGradient(MirrorArt.avatarGradient(cs.background)) else SolidColor(BotanicalChrome.field)),
                contentAlignment = Alignment.Center) {
                if (cs.mode == ComposerState.Mode.PHOTO) {
                    draftPhoto?.preview?.let { bytes -> coil.compose.AsyncImage(model = bytes, contentDescription = "Selected status photo",
                        contentScale = androidx.compose.ui.layout.ContentScale.Fit, modifier = Modifier.fillMaxSize()) }
                    if (cs.uploading) Text("Preparing photo…", color = Color.White,
                        modifier = Modifier.background(Color.Black.copy(alpha = 0.7f), RoundedCornerShape(8.dp)).padding(10.dp))
                    else if (draftPhoto == null) Text("Choose a photo to share", color = MirrorArt.Dim)
                } else if (cs.mode == ComposerState.Mode.VIDEO) {
                    val selectedPath = draftVideo?.localId
                    val selectedBytes = draftVideo?.bytes
                    if (removal == null && !cs.uploading && selectedPath != null && selectedBytes != null) {
                        app.pulse.feature.stories.StoryComposerVideoPreview(selectedPath, selectedBytes,
                            videoFilter, videoSticker, enabled = !cs.posting && pickerOwner == null, owns = {
                                removal == null && ownsDraft() && pickerOwner == null && !cs.posting && !cs.uploading &&
                                    cs.mode == ComposerState.Mode.VIDEO && draftVideo?.localId == selectedPath &&
                                    lifecycle.currentState == Lifecycle.State.RESUMED
                            }, modifier = Modifier.fillMaxSize(), soundtrack = storyMusic,
                            soundPreviewAllowed = soundtrackAvailable && stickerReady,
                            onSoundPreviewChanged = { active ->
                                if (active) previewAudio.stopPreview()
                                clipSoundOpen = active
                            })
                    } else {
                        Text(if (cs.uploading) "Preparing video…" else if (selectedPath != null)
                            "Video selected" else "Choose an MP4 up to 10 MiB", color = MirrorArt.Text)
                    }
                } else {
                    BasicTextField(value = cs.caption, onValueChange = { if (!cs.posting) cs = cs.withCaption(it) }, enabled = !cs.posting,
                        textStyle = TextStyle(color = Color.White, fontSize = 18.sp, fontWeight = FontWeight.SemiBold, textAlign = TextAlign.Center),
                        cursorBrush = SolidColor(Color.White), modifier = Modifier.padding(horizontal = 20.dp).fillMaxWidth())
                    if (cs.caption.isEmpty()) Text("Type your status", color = Color.White.copy(alpha = 0.7f), fontSize = 18.sp)
                }
            }
            if (cs.mode != ComposerState.Mode.TEXT && removal == null) {
                val photo = cs.mode == ComposerState.Mode.PHOTO
                val hasMedia = if (photo) draftPhoto != null else draftVideo != null
                androidx.compose.material3.TextButton(
                    enabled = !cs.posting && !cs.uploading && pickerOwner == null,
                    onClick = { openMediaPicker(if (photo) ComposerState.Mode.PHOTO else ComposerState.Mode.VIDEO) },
                ) { Text(if (photo) { if (hasMedia) "Replace photo" else "Choose photo" }
                         else { if (hasMedia) "Replace video" else "Choose video" }) }
                if (!photo && hasMedia) Text("Choose Preview with sound to hear the clip, then play the selected track to hear the mix.",
                    color = MirrorArt.Dim, fontSize = 12.sp)
            }
            if (visibleRemovalMedia != null) {
                val mode = cs.mode
                val intent = removal?.takeIf { it.mode == mode && it.media === visibleRemovalMedia }
                app.pulse.feature.stories.StoryDraftRemovalControls(
                    photo = mode == ComposerState.Mode.PHOTO,
                    reviewing = intent != null,
                    onReview = {
                        if (removal == null && cs.mode == mode && activeRemovalMedia() === visibleRemovalMedia) {
                            previewAudio.stopPreview()
                            removal = MirrorDraftRemoval(mode, visibleRemovalMedia)
                        }
                    },
                    onKeep = { if (intent != null && removal === intent) removal = null },
                    onRemove = { if (intent != null) discardSelectedMedia(intent) },
                )
            }
            Spacer(Modifier.height(12.dp))
            if (cs.mode != ComposerState.Mode.TEXT) {
                Box(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(BotanicalChrome.field).padding(12.dp)) {
                    BasicTextField(value = cs.caption, onValueChange = { if (!cs.posting) cs = cs.withCaption(it) }, enabled = !cs.posting,
                        textStyle = TextStyle(color = MirrorArt.Text, fontSize = 14.sp), cursorBrush = SolidColor(MirrorArt.Accent), modifier = Modifier.fillMaxWidth())
                    if (cs.caption.isEmpty()) Text("Add a caption (optional)", color = MirrorArt.Dim, fontSize = 14.sp)
                }
            } else Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally)) {
                for (key in ComposerState.BACKGROUNDS) Box(Modifier.size(30.dp).clip(CircleShape)
                    .then(if (cs.background == key) Modifier.border(2.dp, MirrorArt.Text, CircleShape) else Modifier)
                    .background(Brush.verticalGradient(MirrorArt.avatarGradient(key)))
                    .clickable(enabled = !cs.posting) { cs = cs.withBackground(key) })
            }
            if (!soundtrackAvailable) Text("Refresh the Story audience or choose another track.", color = MirrorArt.TextSoft)
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                musicChoices.forEach { track ->
                    androidx.compose.material3.FilterChip(selected = storyMusic == track, enabled = mayPreviewMusic(),
                        onClick = { if (storyMusic != track) { previewAudio.stopPreview(); storyMusic = track } },
                        label = { Text(if (track == "none") "No music" else track.replaceFirstChar { it.uppercase() }) })
                }
                if (!clipSoundOpen && mayPreviewMusic() && soundtrackAvailable) androidx.compose.runtime.key(storyMusic, cs.mode, draftPhoto, draftVideo) {
                    app.pulse.feature.stories.StoryMusicPreview(storyMusic, audioPrivacy = previewAudio, draftPlaybackAllowed = ::mayPreviewMusic)
                }
            }
            if (removal == null && cs.mode == ComposerState.Mode.PHOTO && originalPhoto != null) {
                val enabled = !cs.uploading && !cs.posting
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    PhotoFilter.entries.forEach { filter ->
                        androidx.compose.material3.FilterChip(selected = filter == photoFilter, enabled = enabled,
                            onClick = { applyPhotoEdit(filter = filter) }, label = { Text(filter.label) })
                    }
                }
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    PhotoSticker.entries.forEach { sticker ->
                        androidx.compose.material3.FilterChip(selected = sticker == photoSticker, enabled = enabled,
                            onClick = { applyPhotoEdit(sticker = sticker) },
                            label = { Text(if (sticker == PhotoSticker.NONE) "No sticker" else sticker.label) })
                    }
                }
                if (photoSticker != PhotoSticker.NONE) {
                    originalPhoto?.let { source ->
                        app.pulse.feature.stories.StoryStickerPlacementEditor(source, photoFilter, photoSticker,
                            placementDraft, enabled = enabled && pickerOwner == null) { next ->
                            if (ownsDraft() && pickerOwner == null && originalPhoto == source &&
                                cs.mode == ComposerState.Mode.PHOTO && !cs.posting && !cs.uploading) placementDraft = next
                        }
                    }
                    listOf(
                        Triple("Horizontal position", placementDraft.x, 0f..1f),
                        Triple("Vertical position", placementDraft.y, 0f..1f),
                        Triple("Sticker size", placementDraft.size, 0.04f..0.18f),
                    ).forEachIndexed { index, (label, value, range) ->
                        Text(label, color = MirrorArt.Dim, fontSize = 12.sp)
                        androidx.compose.material3.Slider(value = value, enabled = enabled, valueRange = range,
                            onValueChange = { valueNow ->
                                placementDraft = when (index) {
                                    0 -> placementDraft.copy(x = valueNow)
                                    1 -> placementDraft.copy(y = valueNow)
                                    else -> placementDraft.copy(size = valueNow)
                                }
                            })
                    }
                    if (hasPendingStickerPlacement()) {
                        Text("Apply or undo your placement changes before posting.", color = MirrorArt.TextSoft, fontSize = 12.sp)
                        Row {
                            androidx.compose.material3.TextButton(enabled = enabled,
                                onClick = { applyPhotoEdit(placement = placementDraft) }) { Text("Apply placement") }
                            androidx.compose.material3.TextButton(enabled = enabled,
                                onClick = { placementDraft = stickerPlacement }) { Text("Undo changes") }
                        }
                    }
                }
            }
            if (removal == null && cs.mode == ComposerState.Mode.VIDEO) {
                app.pulse.feature.stories.VideoStoryFilterSelector(videoFilter, enabled = !cs.posting, onSelect = { videoFilter = it })
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("none", "star", "heart", "moon").forEach { sticker ->
                        androidx.compose.material3.FilterChip(selected = StoryVideoSticker.design(videoSticker) == sticker, enabled = !cs.posting,
                            onClick = { videoSticker = StoryVideoSticker.style(sticker, StoryVideoSticker.placement(videoSticker)) },
                            label = { Text(if (sticker == "none") "No sticker" else sticker.replaceFirstChar { it.uppercase() }) })
                    }
                    app.pulse.feature.stories.VideoStoryStickerArtwork(StoryVideoSticker.design(videoSticker), Modifier.size(48.dp))
                }
                app.pulse.feature.stories.StoryVideoStickerPositions(videoSticker, canPositionVideoSticker, !cs.posting) {
                    videoSticker = it
                }
            }
            Text("${cs.caption.length}/${ComposerState.CAPTION_MAX}", color = MirrorArt.Dim, fontSize = 11.sp,
                modifier = Modifier.align(Alignment.End).padding(top = 6.dp))
            cs.error?.let { Text(it, color = SubPageInk.Rose400, fontSize = 12.sp, modifier = Modifier.padding(top = 10.dp)) }
            Spacer(Modifier.height(14.dp))
            Box(Modifier.fillMaxWidth().height(50.dp).clip(RoundedCornerShape(14.dp))
                .background(if (canPostDraft() && audience.canPost && soundtrackAvailable && stickerReady) BotanicalChrome.accent else BotanicalChrome.field)
                .clickable(enabled = canPostDraft() && audience.canPost && soundtrackAvailable && ownsDraft() && stickerReady) {
                    if(!canPostDraft()||!stickerReady||!ownsDraft()||!audience.canPost||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)||
                        storyMusic !in app.pulse.feature.stories.storySoundtrackChoices(audience.reviewed?.musicCatalogVersion))return@clickable
                    val reviewed = audience.reviewed
                    val submitted = cs
                    val selectedPhoto=draftPhoto.takeIf{submitted.mode==ComposerState.Mode.PHOTO}
                    val selectedVideo=draftVideo.takeIf{submitted.mode==ComposerState.Mode.VIDEO}
                    val music = storyMusic
                    val sticker = videoSticker
                    val filter = videoFilter
                    previewAudio.stopPreview()
                    cs = cs.withPosting(true).copy(error = null)
                    actionScope.launch {
                        try {
                            if(!ownsDraft()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
                            val photoPath=selectedPhoto?.upload{data,key->account.uploadStoryPhoto(data,key)}
                            val videoPath=selectedVideo?.upload{data,key->account.uploadStoryVideo(data,key)}
                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                            if(!ownsDraft())return@launch
                            if(!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)||!audience.canPost||audience.reviewed!=reviewed){
                                cs=cs.withError("Review the audience and tap Post again.")
                                return@launch
                            }
                            if (reviewed != null) {
                                account.publishStoryWithAudience(submitted.caption,
                                    if (submitted.mode == ComposerState.Mode.TEXT) submitted.background else null,
                                    photoPath, music,
                                    videoPath,
                                    if (submitted.mode == ComposerState.Mode.VIDEO) sticker else "none",
                                    if (submitted.mode == ComposerState.Mode.VIDEO) filter else "original", reviewed).getOrThrow()
                            } else if (submitted.mode == ComposerState.Mode.VIDEO) {
                                account.createVideoStoryWithStyle(submitted.caption, requireNotNull(videoPath), music, sticker, filter).getOrThrow()
                            } else {
                                account.createStoryWithMusic(submitted.caption,
                                    if (submitted.mode == ComposerState.Mode.TEXT) submitted.background else null,
                                    photoPath, music).getOrThrow()
                            }
                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                            if (ownsDraft()) onPosted()
                        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
                        } catch (failure: Exception) {
                            if (ownsDraft()) {
                                if (failure is app.pulse.domain.model.StoryUploadExpired) {
                                    selectedPhoto?.takeIf { it === draftPhoto }?.renewExpiredUpload()
                                    selectedVideo?.takeIf { it === draftVideo }?.renewExpiredUpload()
                                }
                                if (reviewed != null && failure.message?.contains("audience changed", ignoreCase = true) == true) audience.refresh()
                                cs = cs.withError(failure.message ?: "Couldn't share your status. Your draft is kept.")
                            }
                        } finally { if (ownsDraft()) cs = cs.withPosting(false) }
                    }
                }, contentAlignment = Alignment.Center) {
                Text(if (cs.posting) "Sharing…" else "Share status", color = if (canPostDraft() && audience.canPost && soundtrackAvailable && stickerReady) app.pulse.ui.pulseInkOnAccent(BotanicalChrome.accent) else BotanicalChrome.muted,
                    fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
            }
        }
    }
}

/** Shared page scaffold for dock tabs: title header + flat list on the scene. */
@Composable
private fun MirrorListScaffold(title: String, content: androidx.compose.foundation.lazy.LazyListScope.() -> Unit) {
    // Same overlay parity as the home list: viewport edge-to-edge, rows scroll
    // behind the dock glass, only the last item clears it via contentPadding.
    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
        contentPadding = PaddingValues(
            bottom = 108.dp +
                WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding(),
        ),
    ) {
        item {
            Text(
                title,
                color = MirrorArt.Text,
                fontSize = 26.sp,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(start = 16.dp, end = 12.dp, top = 18.dp, bottom = 10.dp),
            )
        }
        content()
    }
}

/** Honest empty state shared by the tab pages. */
@Composable
internal fun MirrorEmptyState(title: String, body: String) {
    val theme = app.pulse.ui.LocalPulseUiTheme.current
    val artwork = botanicalAppearance(theme)?.drawable
    Column(
        Modifier
            .fillMaxWidth()
            .padding(top = 64.dp, start = 32.dp, end = 32.dp, bottom = 24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        if (artwork != null) {
            Box(
                Modifier.size(36.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(theme.accentDark.copy(alpha = 0.11f))
                    .border(1.dp, theme.accentDark.copy(alpha = 0.27f), RoundedCornerShape(12.dp)),
                contentAlignment = Alignment.Center,
            ) {
                androidx.compose.foundation.Image(
                    painter = androidx.compose.ui.res.painterResource(artwork),
                    contentDescription = null,
                    modifier = Modifier.size(31.dp),
                    alpha = 0.88f,
                )
            }
            Spacer(Modifier.height(10.dp))
        }
        Text(title, color = BotanicalChrome.text, fontSize = 16.sp, fontWeight = FontWeight.SemiBold, textAlign = TextAlign.Center)
        Spacer(Modifier.height(6.dp))
        Text(body, color = if (artwork != null) BotanicalChrome.muted else MirrorArt.Faint, fontSize = 13.sp, textAlign = TextAlign.Center)
    }
}

/**
 * R73 - bottom sheet chrome with REAL motion (web sheets spring every where):
 * scrim fade, panel spring slide-up (web spring 380/34, stories-sheet.tsx
 * L280-287), drag-to-dismiss with the web's elastic release, and a spring
 * slide-down exit before composing out. The signature is UNCHANGED so every
 * existing call site inherits the motion.
 */
@Composable
internal fun MirrorSheet(
    title: String,
    onDismiss: () -> Unit,
    content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit,
) = MirrorMeasuredSheet(title, onDismiss, dismissEnabled = true, content = content)

/** A common native sheet: dragging the header does not steal vertical scroll
 * from its forms or lists. A committing review may temporarily retain focus. */
@Composable
internal fun MirrorMeasuredSheet(
    title: String, onDismiss: () -> Unit, dismissEnabled: Boolean,
    content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit,
) {
    val density = androidx.compose.ui.platform.LocalDensity.current
    val reduce = app.pulse.ui.LocalPulseReducedMotion.current
    val contrast = app.pulse.ui.LocalPulseHighContrast.current
    val shown = remember { androidx.compose.animation.core.Animatable(0f) }
    var leaving by remember { androidx.compose.runtime.mutableStateOf(false) }
    var dragPx by remember { androidx.compose.runtime.mutableFloatStateOf(0f) }
    val dismissNow by androidx.compose.runtime.rememberUpdatedState(onDismiss)
    val canDismissNow by androidx.compose.runtime.rememberUpdatedState(dismissEnabled)
    val requestClose: () -> Unit = { if (canDismissNow) leaving = true }
    LaunchedEffect(leaving, reduce, dismissEnabled) {
        val target = if (leaving && dismissEnabled) 0f else 1f
        if (reduce) shown.snapTo(target) else shown.animateTo(target, androidx.compose.animation.core.tween(
            durationMillis = if (leaving) 130 else 170, easing = androidx.compose.animation.core.FastOutSlowInEasing,
        ))
        if (leaving && canDismissNow) dismissNow() else if (!canDismissNow) { leaving = false; dragPx = 0f }
    }
    androidx.activity.compose.BackHandler { requestClose() }
    val shape = RoundedCornerShape(topStart = 23.dp, topEnd = 23.dp)
    Box(Modifier.fillMaxSize().background(Color.Black.copy(alpha = .36f * shown.value.coerceIn(0f, 1f)))) {
        Box(Modifier.matchParentSize().clickable(enabled = dismissEnabled, onClick = requestClose).clearAndSetSemantics {})
        Box(Modifier.matchParentSize().shellDestinationViewport(dockFootprint = null).clipToBounds()) {
            Column(
                Modifier.align(Alignment.BottomCenter).widthIn(max = 620.dp).fillMaxWidth()
                    .graphicsLayer {
                        translationY = if (reduce) 0f else (1f - shown.value) * 28.dp.toPx() + dragPx
                        alpha = shown.value.coerceIn(0f, 1f)
                    }.clip(shape).background(BotanicalChrome.sheet)
                    .then(if (contrast) Modifier.border(1.dp, BotanicalChrome.border, shape) else Modifier)
                    .semantics { paneTitle = title }
                    .pointerInput(Unit) { awaitPointerEventScope { while (true) awaitPointerEvent() } }
                    .padding(horizontal = 16.dp).padding(bottom = 12.dp),
            ) {
                Column(Modifier.fillMaxWidth().draggable(
                    enabled = dismissEnabled && !leaving, orientation = Orientation.Vertical,
                    state = rememberDraggableState { delta -> dragPx = (dragPx + delta).coerceAtLeast(0f) },
                    onDragStopped = { if (dragPx > with(density) { 76.dp.toPx() }) requestClose() else dragPx = 0f },
                )) {
                    Box(Modifier.fillMaxWidth().height(16.dp), contentAlignment = Alignment.Center) {
                        Spacer(Modifier.size(width = 30.dp, height = 3.dp)
                            .background(BotanicalChrome.muted.copy(alpha = .44f), CircleShape))
                    }
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(title, color = BotanicalChrome.text, fontSize = 19.sp, lineHeight = 24.sp,
                            fontWeight = FontWeight.SemiBold, maxLines = 2, overflow = TextOverflow.Ellipsis,
                            modifier = Modifier.weight(1f).semantics { heading() })
                        Box(Modifier.size(48.dp).clip(CircleShape)
                            .clickable(enabled = dismissEnabled, role = Role.Button, onClick = requestClose)
                            .semantics { contentDescription = "Close " + title }, contentAlignment = Alignment.Center) {
                            MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(18.dp))
                        }
                    }
                }
                Spacer(Modifier.height(6.dp))
                content()
            }
        }
    }
}

// R64 - the web kebab menu destinations, native and REAL =========================

private const val SHEET_MAX = 380

/** Scrollable sheet body wrapper so long lists never overflow the panel. */
@Composable
internal fun MirrorSheetScroll(content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit) {
    Column(
        Modifier
            .heightIn(max = SHEET_MAX.dp)
            .verticalScroll(rememberScrollState()),
        content = content,
    )
}

/** Search field used by the picker sheets (same pill language as the home). */
@Composable
private fun MirrorSheetSearch(query: String, placeholder: String, onQuery: (String) -> Unit) {
    Row(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 48.dp)
            .clip(CircleShape)
            .background(BotanicalChrome.field)
            .border(1.dp, BotanicalChrome.border, CircleShape)
            .padding(horizontal = 16.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        MirrorLucideIcon("LSearch", tint = BotanicalChrome.accent, modifier = Modifier.size(16.dp))
        Box(Modifier.weight(1f)) {
            if (query.isBlank()) {
                Text(placeholder, color = BotanicalChrome.muted, fontSize = 14.sp)
            }
            BasicTextField(
                value = query,
                onValueChange = onQuery,
                singleLine = true,
                textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 14.sp),
                cursorBrush = SolidColor(BotanicalChrome.accent),
                modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}

/** New group: real users() picker + createGroup (server needs 2+ others). */
@Composable
internal fun MirrorGroupSheet(
    repository: PulseRepository,
    onOpened: (String) -> Unit,
    onDismiss: () -> Unit,
) {
    val actionRepository = remember(repository, repository.viewerId) { repository.boundToCurrentAccount() }
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    var errorText by remember { mutableStateOf<String?>(null) }
    var directoryError by remember { mutableStateOf<String?>(null) }
    var directoryLoading by remember { mutableStateOf(false) }
    var directoryRetry by remember { mutableStateOf(0) }
    var name by remember { mutableStateOf("") }
    var query by remember { mutableStateOf("") }
    var users by remember { mutableStateOf<List<User>>(emptyList()) }
    val picked = remember { mutableStateOf(setOf<String>()) }
    var creating by remember { mutableStateOf(false) }
    LaunchedEffect(actionRepository, query, directoryRetry) {
        directoryLoading = true
        directoryError = null
        try {
            delay(180)
            app.pulse.domain.sync.confirmedAction({ actionRepository.users(query.trim()) }) { loaded ->
                users = loaded.filter { it.id != actionRepository.viewerId }
            }.getOrThrow()
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (failure: Exception) { directoryError = "People couldn't be loaded. Tap to retry." } finally { directoryLoading = false }
    }
    MirrorSheet(title = "New group", onDismiss = onDismiss) {
        MirrorSheetSearch(query, "Search people…", onQuery = { query = it })
        Spacer(Modifier.height(10.dp))
        Row(
            Modifier
                .fillMaxWidth()
                .height(40.dp)
                .clip(CircleShape)
                .background(MirrorArt.White7)
                .border(1.dp, MirrorArt.Hairline, CircleShape)
                .padding(horizontal = 16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            BasicTextField(
                value = name,
                onValueChange = { name = it },
                readOnly = creating,
                singleLine = true,
                textStyle = TextStyle(color = MirrorArt.Text, fontSize = 14.sp),
                cursorBrush = SolidColor(MirrorArt.Accent),
                modifier = Modifier.fillMaxWidth(),
                decorationBox = { inner ->
                    if (name.isBlank()) Text("Group name", color = MirrorArt.Faint, fontSize = 14.sp)
                    inner()
                },
            )
        }
        Spacer(Modifier.height(10.dp))
        if (directoryLoading) Text("Loading people…", color = MirrorArt.TextSoft, fontSize = 12.sp)
        directoryError?.let { Text(it, color = MirrorArt.Accent, fontSize = 12.sp,
            modifier = Modifier.clickable { directoryRetry++ }.padding(8.dp)) }
        errorText?.let { Text(it, color = MirrorArt.Accent, fontSize = 12.sp, modifier = Modifier.padding(8.dp)) }
        MirrorSheetScroll {
            for (user in users) {
                val checked = user.id in picked.value
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .clickable(enabled = !creating) {
                            picked.value = if (checked) picked.value - user.id else picked.value + user.id
                        }
                        .padding(horizontal = 4.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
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
                    Text(user.name, color = MirrorArt.Text, fontSize = 14.sp, fontWeight = FontWeight.Medium, modifier = Modifier.weight(1f))
                    Box(
                        Modifier
                            .size(22.dp)
                            .clip(CircleShape)
                            .background(if (checked) MirrorArt.Accent else MirrorArt.White7)
                            .border(1.dp, if (checked) Color.Transparent else MirrorArt.Hairline, CircleShape),
                        contentAlignment = Alignment.Center,
                    ) {
                        if (checked) MirrorLucideIcon("LCheck", tint = Color.White, modifier = Modifier.size(14.dp), strokeWidth = 2.6f)
                    }
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        val canCreate = name.isNotBlank() && picked.value.size >= 2 && !creating
        Box(
            Modifier
                .fillMaxWidth()
                .height(44.dp)
                .clip(CircleShape)
                .background(if (canCreate) MirrorArt.Accent else MirrorArt.White7)
                .clickable(enabled = canCreate) {
                    creating = true
                    errorText = null
                    val submittedName = name.trim()
                    val submittedMembers = picked.value.toList()
                    actionScope.launch {
                        try {
                            app.pulse.domain.sync.confirmedAction({ actionRepository.createGroup(submittedName, submittedMembers) }) {
                                onOpened(it.id)
                            }.getOrThrow()
                        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (failure: Exception) {
                            errorText = failure.message ?: "Couldn't confirm creation. Retry the same name and people to recover the same group."
                        } finally { creating = false }
                    }
                },
            contentAlignment = Alignment.Center,
        ) {
            Text(
                if (creating) "Creating…" else "Create group",
                color = if (canCreate) Color.White else MirrorArt.Faint,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold,
            )
        }
    }
}

/** Join with code: real invite join; success opens the conversation. */
@Composable
internal fun MirrorJoinSheet(
    repository: PulseRepository,
    onOpened: (String) -> Unit,
    onDismiss: () -> Unit,
) {
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    val actionRepository = remember(repository) { repository.boundToCurrentAccount() }
    var code by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf("") }
    val enabled = code.isNotBlank() && !busy
    val accent = BotanicalChrome.accent
    val actionInk = app.pulse.ui.pulseInkOnAccent(accent)
    MirrorSheet(title = "Join with code", onDismiss = onDismiss) {
        Row(
            Modifier
                .fillMaxWidth()
                .height(44.dp)
                .clip(CircleShape)
                .background(BotanicalChrome.field)
                .border(1.dp, BotanicalChrome.border, CircleShape)
                .padding(horizontal = 16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            BasicTextField(
                value = code,
                enabled = !busy,
                onValueChange = { code = it },
                singleLine = true,
                textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 15.sp),
                cursorBrush = SolidColor(accent),
                modifier = Modifier.weight(1f),
                decorationBox = { inner ->
                    if (code.isBlank()) Text("Paste an invite code or link", color = BotanicalChrome.muted, fontSize = 14.sp)
                    inner()
                },
            )
        }
        if (error.isNotEmpty()) {
            Spacer(Modifier.height(8.dp))
            Text(error, color = MirrorArt.Red, fontSize = 12.sp)
        }
        Spacer(Modifier.height(12.dp))
        Box(
            Modifier
                .fillMaxWidth()
                .height(44.dp)
                .clip(CircleShape)
                .background(if (enabled) accent else BotanicalChrome.field)
                .clickable(enabled = enabled) {
                    val clean = app.pulse.core.link.PulseDeepLink.inviteCode(code)
                    if (clean == null) {
                        error = "Paste a valid invite code or invite link"
                    } else {
                        val target = actionRepository
                        val owner = target.viewerId
                        busy = true
                        error = ""
                        actionScope.launch {
                            try {
                                if (owner.isNullOrBlank() || target.viewerId != owner) return@launch
                                app.pulse.domain.sync.confirmedAction({ target.joinInvite(clean) }) { outcome ->
                                    if (target.viewerId == owner) onOpened(outcome.conversationId)
                                }
                            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                throw cancelled
                            } catch (failure: Exception) {
                                error = failure.message ?: "Couldn't join. Check the connection and try again."
                            } finally { busy = false }
                        }
                    }
                },
            contentAlignment = Alignment.Center,
        ) {
            Text(
                if (busy) "Joining…" else "Join",
                color = if (enabled) actionInk else BotanicalChrome.muted,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold,
            )
        }
    }
}

// R92 - MirrorArchivedSheet and MirrorMentionsSheet DELETED: the web opens
// Archived (#/chats/archived, chats-tab.tsx:2083) and Mentions (#/mentions,
// chats-tab.tsx:2113) as full zinc-900 sub-pages, never bottom sheets. The
// replacements live in MirrorSubPages.kt (MirrorArchivedPage/MirrorMentionsPage).

// R92 - MirrorMentionsSheet deleted with the archived sheet; the mentions
// feed lives in MirrorSubPages.kt MirrorMentionsPage now.

/** Folders: pick a live folder filter (tap again to clear). */
@Composable
internal fun MirrorFoldersSheet(
    repository: PulseRepository,
    conversations: List<Conversation>,
    activeFolderId: String?,
    onPick: (String?) -> Unit,
    onChanged: () -> Unit,
    onDismiss: () -> Unit,
) {
    androidx.compose.runtime.key(repository, repository.viewerId) {
        MirrorOwnedFoldersSheet(repository, conversations, activeFolderId, onPick, onChanged, onDismiss)
    }
}

@Composable
private fun MirrorOwnedFoldersSheet(
    repository: PulseRepository,
    conversations: List<Conversation>,
    activeFolderId: String?,
    onPick: (String?) -> Unit,
    onChanged: () -> Unit,
    onDismiss: () -> Unit,
) {
    // R72 - the web FoldersSheet parity (folders-sheet.tsx): create with the
    // 8-icon registry, rename, delete (2-tap, chats stay), membership editor
    // (FULL ordered PUT replace) - every action on the real /api/folders wire.
    var folders by remember { mutableStateOf<List<FolderSummary>?>(null) }
    var loadFailed by remember { mutableStateOf(false) }
    var reloadKey by remember { mutableStateOf(0) }
    var createOpen by remember { mutableStateOf(false) }
    var newName by remember { mutableStateOf("") }
    var newIcon by remember { mutableStateOf("folder") }
    var notice by remember { mutableStateOf("") }
    var createBusy by remember { mutableStateOf(false) }
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    val owner = repository.viewerId
    val epoch = repository.attachmentSessionKey()
    val binding = remember(repository, owner, epoch) { repository.boundFolders() }
    fun current() = owner != null && epoch != null && repository.viewerId == owner &&
        repository.attachmentSessionKey() == epoch && binding?.attachmentSessionKey() == epoch
    var readRevision by remember { mutableStateOf(0) }
    fun mutate(action: suspend () -> Unit, confirmed: () -> Unit) {
        if (createBusy || !current()) return
        createBusy = true; readRevision++
        actionScope.launch {
            try {
                if (!current()) return@launch
                action()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!current()) return@launch
                confirmed(); reloadKey++; onChanged()
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { if (current()) notice = error.message ?: "Could not save the folder" }
            finally { if (current()) createBusy = false }
        }
    }
    var renameReview by remember { mutableStateOf<FolderSummary?>(null) }
    var deleteReview by remember { mutableStateOf<FolderSummary?>(null) }
    var renamingId by remember { mutableStateOf<String?>(null) }
    var renameDraft by remember { mutableStateOf("") }
    var confirmDeleteId by remember { mutableStateOf<String?>(null) }
    var editingFolder by remember { mutableStateOf<FolderSummary?>(null) }

    LaunchedEffect(binding, owner, epoch, reloadKey) {
        val ticket = readRevision
        loadFailed = false
        try {
            val page = requireNotNull(binding).folders().getOrThrow()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (current() && ticket == readRevision) folders = page
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
            if (current() && ticket == readRevision) {
                loadFailed = true
                notice = "Could not refresh folders - tap to retry"
            }
        }
    }

    val accent = BotanicalChrome.accent
    val inkOnAccent = app.pulse.ui.pulseInkOnAccent(accent)
    val secondary = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)
    MirrorSheet(title = "Folders", onDismiss = onDismiss) {
        MirrorSheetScroll {
            if (editingFolder != null) {
                // membership editor - checkbox list of every conversation,
                // Save runs the FULL replace PUT the web uses
                val folder = editingFolder!!
                var selected by remember(folder.id) { mutableStateOf(folder.conversationIds.toSet()) }
                Text(
                    "Chats in \u201C${folder.name}\u201D",
                    color = BotanicalChrome.text, fontSize = 13.sp, fontWeight = FontWeight.Bold,
                    modifier = Modifier.padding(horizontal = 8.dp, vertical = 6.dp),
                )
                val position = folder.position
                val folderCount = folders?.size ?: 0
                if (position != null && folderCount > 1) {
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        for ((label, target) in listOf("Move up" to position - 1, "Move down" to position + 1)) {
                            Text(
                                label, color = secondary, fontSize = 12.sp,
                                modifier = Modifier.heightIn(min = 48.dp)
                                    .clickable(enabled = !createBusy && target in 0 until folderCount, role = Role.Button) {
                                        mutate({ requireNotNull(binding).updateReviewedFolder(folder, null, null, target).getOrThrow() }) {
                                            editingFolder = null; notice = "Folder moved"
                                        }
                                    }.padding(horizontal = 8.dp, vertical = 12.dp),
                            )
                        }
                    }
                }
                for (convo in conversations.filter { !it.isSelf }) {
                    val checked = convo.id in selected
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(10.dp))
                            .background(if (checked) accent.copy(alpha = 0.16f) else Color.Transparent)
                            .heightIn(min = 48.dp)
                            .semantics { this.selected = checked }
                            .clickable(enabled = !createBusy, role = Role.Button) {
                                selected = if (checked) selected - convo.id else selected + convo.id
                            }
                            .padding(horizontal = 8.dp, vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        MirrorLucideIcon(if (checked) "LCheck" else "LFolder", tint = if (checked) accent else secondary, modifier = Modifier.size(16.dp))
                        Text(convo.title, color = BotanicalChrome.text, fontSize = 13.sp, modifier = Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(top = 8.dp)) {
                    Text(
                        "Cancel",
                        color = secondary, fontSize = 12.sp, fontWeight = FontWeight.Bold,
                        modifier = Modifier
                            .clip(RoundedCornerShape(10.dp))
                            .background(BotanicalChrome.field)
                            .clickable(enabled = !createBusy) { editingFolder = null }
                            .padding(horizontal = 14.dp, vertical = 8.dp),
                    )
                    Text(
                        if (createBusy) "Saving…" else "Save chats",
                        color = inkOnAccent, fontSize = 12.sp, fontWeight = FontWeight.Bold,
                        modifier = Modifier
                            .clip(RoundedCornerShape(10.dp))
                            .background(accent)
                            .clickable(enabled = !createBusy) {
                                val retained = folder.conversationIds.filter { it in selected }
                                val added = conversations.map { it.id }.filter { it in selected && it !in retained }
                                val payload = (retained + added).distinct()
                                mutate({ requireNotNull(binding).saveReviewedFolderMembership(folder, payload).getOrThrow() }) {
                                    folders = folders?.map { if (it.id == folder.id) it.copy(conversationIds = payload) else it }
                                    editingFolder = null; notice = "Folder chats saved"
                                }
                            }
                            .padding(horizontal = 14.dp, vertical = 8.dp),
                    )
                }
            } else {
            if (folders == null) {
                if (loadFailed) {
                    Text(
                        "Could not load folders - tap to retry",
                        color = MirrorArt.Red, fontSize = 12.sp,
                        modifier = Modifier.fillMaxWidth().clickable(enabled = !createBusy) { reloadKey++ }.padding(vertical = 12.dp),
                        textAlign = TextAlign.Center,
                    )
                } else {
                    Text("Loading...", color = secondary, fontSize = 12.sp, modifier = Modifier.fillMaxWidth().padding(vertical = 12.dp), textAlign = TextAlign.Center)
                }
            }
            val loaded = folders
            if (loaded != null && loaded.isEmpty()) {
                Text("No folders yet - create your first one below", color = secondary, fontSize = 13.sp, modifier = Modifier.padding(8.dp))
            }
            for (folder in loaded ?: emptyList()) {
                val active = folder.id == activeFolderId
                if (renamingId == folder.id) {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(12.dp))
                            .padding(horizontal = 8.dp, vertical = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        BasicTextField(
                            value = renameDraft,
                            onValueChange = { if (!createBusy && it.length <= 24) renameDraft = it },
                            singleLine = true,
                            textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 13.sp),
                            cursorBrush = SolidColor(accent),
                            modifier = Modifier
                                .weight(1f)
                                .clip(RoundedCornerShape(10.dp))
                                .background(BotanicalChrome.field)
                                .padding(horizontal = 10.dp, vertical = 8.dp),
                        )
                        Text(
                            "Save",
                            color = accent, fontSize = 12.sp, fontWeight = FontWeight.Bold,
                            modifier = Modifier
                                .clip(RoundedCornerShape(10.dp))
                                .clickable(enabled = renameDraft.isNotBlank() && !createBusy) {
                                    val name = renameDraft.trim()
                                    mutate({ requireNotNull(binding).updateReviewedFolder(renameReview ?: folder, name, null, null).getOrThrow() }) {
                                        folders = folders?.map { if (it.id == folder.id) it.copy(name = name) else it }
                                        renamingId = null; notice = "Folder renamed"
                                    }
                                }
                                .padding(horizontal = 10.dp, vertical = 8.dp),
                        )
                    }
                } else {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(12.dp))
                            .background(if (active) accent.copy(alpha = 0.16f) else Color.Transparent)
                            .semantics { this.selected = active }
                            .clickable(enabled = !createBusy, role = Role.Button) { onPick(if (active) null else folder.id) }
                            .padding(horizontal = 8.dp, vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        MirrorLucideIcon(folderGlyphName(folder.emoji) ?: "LFolder", tint = accent, modifier = Modifier.size(16.dp))
                        Text(folder.name, color = BotanicalChrome.text, fontSize = 14.sp, fontWeight = FontWeight.Medium, modifier = Modifier.weight(1f))
                        Text(folder.conversationIds.size.toString(), color = secondary, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                        // web row kebab: rename / chats / delete
                        Box(
                            Modifier
                                .size(48.dp)
                                .clip(CircleShape)
                                .clickable(enabled = !createBusy, role = Role.Button, onClickLabel = "Rename folder") { renameReview = folder; renamingId = folder.id; renameDraft = folder.name },
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LPenLine", tint = secondary, modifier = Modifier.size(14.dp))
                        }
                        Box(
                            Modifier
                                .size(48.dp)
                                .clip(CircleShape)
                                .clickable(enabled = !createBusy, role = Role.Button, onClickLabel = "Edit chats in folder") { editingFolder = folder },
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LUsers", tint = secondary, modifier = Modifier.size(14.dp))
                        }
                        Box(
                            Modifier
                                .size(48.dp)
                                .clip(CircleShape)
                                .background(if (confirmDeleteId == folder.id) MirrorArt.Red else Color.Transparent)
                                .clickable(enabled = !createBusy, role = Role.Button, onClickLabel = if (confirmDeleteId == folder.id) "Confirm folder deletion" else "Delete folder") {
                                    if (confirmDeleteId == folder.id) {
                                        confirmDeleteId = null
                                        mutate({ requireNotNull(binding).deleteReviewedFolder(deleteReview ?: folder).getOrThrow() }) {
                                            folders = folders?.filterNot { it.id == folder.id }
                                            notice = "Folder deleted - chats stay in your list"
                                        }
                                    } else {
                                        confirmDeleteId = folder.id; deleteReview = folder
                                    }
                                },
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LTrash2", tint = if (confirmDeleteId == folder.id) Color.White else MirrorArt.Red, modifier = Modifier.size(14.dp))
                        }
                    }
                }
            }
            if (!createOpen) {
                Text(
                    "+ New folder",
                    color = accent, fontSize = 13.sp, fontWeight = FontWeight.Bold,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(BotanicalChrome.field)
                        .clickable(enabled = !createBusy) { createOpen = true }
                        .padding(horizontal = 8.dp, vertical = 10.dp),
                    textAlign = TextAlign.Center,
                )
            } else {
                Column(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(BotanicalChrome.field)
                        .padding(8.dp),
                ) {
                    BasicTextField(
                        value = newName,
                        onValueChange = { if (!createBusy && it.length <= 24) newName = it },
                        singleLine = true,
                        textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 13.sp),
                        cursorBrush = SolidColor(accent),
                        modifier = Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(10.dp))
                            .background(BotanicalChrome.field)
                            .padding(horizontal = 10.dp, vertical = 8.dp),
                        decorationBox = { inner ->
                            if (newName.isBlank()) {
                                Text("Folder name (1-24 characters)", color = secondary, fontSize = 13.sp)
                            }
                            inner()
                        },
                    )
                    Text(
                        "ICON",
                        color = secondary, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.2.sp,
                        modifier = Modifier.padding(start = 2.dp, top = 8.dp, bottom = 4.dp),
                    )
                    // web FOLDER_ICON_IDS registry - the 8 designed icons
                    Row(
                        Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                    ) {
                        for (icon in listOf("folder", "briefcase", "game", "heart", "flame", "target", "music", "brain")) {
                            val active = icon == newIcon
                            Box(
                                Modifier
                                    .size(48.dp)
                                    .clip(CircleShape)
                                    .background(if (active) accent else BotanicalChrome.field)
                                    .semantics { this.selected = active }
                                    .clickable(enabled = !createBusy, role = Role.Button, onClickLabel = "Choose ${icon} icon") { newIcon = icon },
                                contentAlignment = Alignment.Center,
                            ) {
                                MirrorLucideIcon(folderGlyphName(icon) ?: "LFolder", tint = if (active) inkOnAccent else secondary, modifier = Modifier.size(15.dp))
                            }
                        }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(top = 10.dp)) {
                        Text(
                            "Cancel",
                            color = secondary, fontSize = 12.sp, fontWeight = FontWeight.Bold,
                            modifier = Modifier
                                .clip(RoundedCornerShape(10.dp))
                                .clickable(enabled = !createBusy) { createOpen = false; newName = "" }
                                .padding(horizontal = 14.dp, vertical = 8.dp),
                        )
                        Text(
                            if (createBusy) "Creating..." else "Create folder",
                            color = if (newName.isNotBlank() && !createBusy) inkOnAccent else secondary,
                            fontSize = 12.sp, fontWeight = FontWeight.Bold,
                            modifier = Modifier
                                .clip(RoundedCornerShape(10.dp))
                                .background(if (newName.isNotBlank() && !createBusy) accent else BotanicalChrome.field)
                                .clickable(enabled = newName.isNotBlank() && !createBusy) {
                                    val name = newName.trim(); val icon = newIcon
                                    var created: FolderSummary? = null
                                    mutate({ created = requireNotNull(binding).createFolder(name, icon).getOrThrow() }) {
                                        folders = (folders ?: emptyList()) + requireNotNull(created)
                                        notice = "Folder created"; newName = ""; newIcon = "folder"; createOpen = false
                                    }
                                }
                                .padding(horizontal = 14.dp, vertical = 8.dp),
                        )
                    }
                }
            }
            if (notice.isNotEmpty()) {
                Text(notice, color = secondary, fontSize = 12.sp, modifier = Modifier.clickable(enabled = loadFailed && !createBusy) { reloadKey++ }.padding(8.dp))
            }
            }
        }
    }
}

/** Folder icon id -> native lucide glyph (web FOLDER_ICON_GLYPHS mapping). */
internal fun folderGlyphName(value: String?): String? = when (value) {
    "folder" -> "LFolder"
    "briefcase" -> "LBriefcase"
    "game" -> "LGamepad2"
    "heart" -> "LHeart"
    "flame" -> "LFlame"
    "target" -> "LTarget"
    "music" -> "LMusic"
    "brain" -> "LBrain"
    else -> null
}

/**
 * Row long-press sheet - the web ChatOptionsSheet rows verbatim: pin / archive
 * / mark-unread / mute (8h/1w/Always strip) / export .txt / clear chat (own
 * messages, confirm-gated). Every action runs the real repository call.
 */
@Composable
internal fun MirrorRowOptionsSheet(
    conversationId: String,
    title: String,
    pinned: Boolean,
    archived: Boolean,
    manualUnread: Boolean,
    muted: Boolean,
    repository: PulseRepository,
    onChanged: () -> Unit,
    onDismiss: () -> Unit,
) {
    var muteStrip by remember { mutableStateOf(false) }
    var confirmClear by remember { mutableStateOf(false) }
    var note by remember { mutableStateOf("") }
    val exportContext = androidx.compose.ui.platform.LocalContext.current
    val actionRepository = repository.boundToCurrentAccount()
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    var busy by remember(conversationId, actionRepository) { mutableStateOf(false) }
    fun act(close: Boolean = true, work: suspend () -> Result<*>) {
        if (busy) return
        busy = true
        note = ""
        actionScope.launch {
            try {
                app.pulse.domain.sync.confirmedAction(request = work) { value ->
                    if (close) { onChanged(); onDismiss() }
                    else if(value is app.pulse.domain.repository.ClearOwnMessagesOutcome){onChanged();note=value.summary()}
                    else note = "Saved as $value"
                }.getOrThrow()
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (failure: Exception) {
                note = failure.message ?: "Couldn't confirm this change. Try again."
            } finally { busy = false }
        }
    }
    MirrorSheet(title = title, onDismiss = onDismiss) {
        MirrorSheetScroll {
            when {
                muteStrip -> {
                    Text(
                        "MUTE FOR",
                        color = MirrorArt.Faint,
                        fontSize = 10.sp,
                        fontWeight = FontWeight.Bold,
                        letterSpacing = 1.2.sp,
                        modifier = Modifier.padding(8.dp),
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        for (choice in listOf("8h", "1w", "Always")) {
                            Box(
                                Modifier
                                    .weight(1f)
                                    .clip(RoundedCornerShape(10.dp))
                                    .background(MirrorArt.White7)
                                    .clickable {
                                        act {
                                            // R72 fix - the /mute route ONLY accepts the
                                            // preset strings ("8h"|"1w"|"always"|null); the
                                            // old ISO timestamps were a silent 400 and the
                                            // mute never landed (same bug R70 fixed in the
                                            // room kebab strip).
                                            actionRepository.setMutedUntil(
                                                conversationId,
                                                when (choice) {
                                                    "8h" -> "8h"
                                                    "1w" -> "1w"
                                                    else -> "always"
                                                },
                                            )
                                        }
                                    }
                                    .padding(vertical = 10.dp),
                                contentAlignment = Alignment.Center,
                            ) {
                                Text(choice, color = MirrorArt.TextSoft, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                            }
                        }
                    }
                }
                confirmClear -> {
                    Text(
                        "Clear chat",
                        color = MirrorArt.Text,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                    )
                    Text(
                        "This deletes your eligible messages for everyone. Older messages and other people’s messages stay. This can’t be undone.",
                        color = MirrorArt.Dim,
                        fontSize = 12.sp,
                        modifier = Modifier.padding(horizontal = 8.dp),
                    )
                    Spacer(Modifier.height(10.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        Box(
                            Modifier
                                .weight(1f)
                                .clip(RoundedCornerShape(10.dp))
                                .background(MirrorArt.White7)
                                .clickable { confirmClear = false }
                                .padding(vertical = 10.dp),
                            contentAlignment = Alignment.Center,
                        ) {
                            Text("Keep", color = MirrorArt.TextSoft, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                        }
                        Box(
                            Modifier
                                .weight(1f)
                                .clip(RoundedCornerShape(10.dp))
                                .background(MirrorArt.Red)
                                .clickable {
                                    act(close=false) {
                                        actionRepository.clearMyMessagesWithOutcome(conversationId)
                                    }
                                },
                            contentAlignment = Alignment.Center,
                        ) {
                            Text("Clear my messages", color = Color.White, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                        }
                    }
                }
                else -> {
                    MirrorOptionRow("LPin", if (pinned) "Unpin from top" else "Pin to top") {
                        act { actionRepository.togglePin(conversationId, !pinned) }
                    }
                    MirrorOptionRow("LArchive", if (archived) "Unarchive chat" else "Archive chat") {
                        act { actionRepository.archive(conversationId, !archived) }
                    }
                    MirrorOptionRow(if (manualUnread) "LMailOpen" else "LMail", if (manualUnread) "Clear unread reminder" else "Mark as unread") {
                        act { actionRepository.markUnread(conversationId, !manualUnread) }
                    }
                    MirrorOptionRow("LMailOpen", "Mark as read") {
                        act { actionRepository.markRead(conversationId) }
                    }
                    MirrorOptionRow("LBellOff", "Mute notifications") { muteStrip = true }
                    // Export runs WITHOUT closing the sheet - the saved file
                    // name lands in the note row (web downloadTranscript feel).
                    MirrorOptionRow("LDownload", "Export chat (.txt)") {
                        act(close = false) {
                            val api = actionRepository.boundChatExports() ?: error("Sign in to export this chat.")
                            val owner = api.viewerId ?: error("Sign in to export this chat.")
                            val epoch = api.attachmentSessionKey() ?: error("Sign in to export this chat.")
                            val fileName = api.exportChat(conversationId).getOrThrow()
                            val file = java.io.File(java.io.File(exportContext.cacheDir, "exports"), fileName)
                            if (!kotlin.coroutines.coroutineContext.isActive || actionRepository.viewerId != owner ||
                                actionRepository.attachmentSessionKey() != epoch || api.attachmentSessionKey() != epoch) {
                                file.delete()
                                throw kotlinx.coroutines.CancellationException("Export owner changed")
                            }
                            exportContext.startActivity(app.pulse.feature.chat.MediaSupport.buildShareIntent(exportContext, file.absolutePath, "text/plain", null))
                            Result.success(fileName)
                        }
                    }
                    MirrorOptionRow("LEraser", "Clear chat…") { confirmClear = true }
                }
            }
            if (busy) Text("Updating…", color = MirrorArt.TextSoft, fontSize = 12.sp, modifier = Modifier.padding(8.dp))
            if (note.isNotEmpty()) {
                Text(note, color = MirrorArt.Accent2, fontSize = 12.sp, modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp))
            }
        }
    }
}

@Composable
private fun MirrorOptionRow(icon: String, label: String, onClick: () -> Unit) {
    Row(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .clickable(onClick = onClick)
            .padding(horizontal = 12.dp, vertical = 11.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        MirrorLucideIcon(icon, tint = MirrorArt.Dim, modifier = Modifier.size(18.dp))
        Text(label, color = MirrorArt.Text, fontSize = 13.5.sp, fontWeight = FontWeight.Medium)
    }
}

