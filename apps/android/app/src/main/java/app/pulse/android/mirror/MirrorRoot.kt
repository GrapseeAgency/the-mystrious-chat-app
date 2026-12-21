package app.pulse.android.mirror

import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.takeWhile
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.Text
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import app.pulse.android.SessionViewModel
import app.pulse.domain.model.Conversation
import app.pulse.domain.sync.miniChatPreview
import app.pulse.domain.model.Message
import app.pulse.domain.model.QuickPhrase
import app.pulse.domain.model.StoryGroup
import app.pulse.domain.repository.PulseEvent
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/**
 * Mirror destinations behind the artboard dock. The web CapsuleNav hard-codes
 * FOUR slots but only three are tabs: Chats / Calls(sub-page action) /
 * Updates(= the Hub tab) / Profile; Contacts rides the kebab (web '#/contacts').
 */
internal enum class MirrorTab { Chats, Hub, Contacts, Profile }

/** One typer in flight - the relay's typing event with a 4s expiry stamp. */
private data class MirrorTyper(val conversationId: String, val userId: String, val userName: String, val expiresAt: Long)

/** A reader can survive a feed withdrawal, but the visit never retains story data. */
private class MirrorStoryVisit(val author: String, val viewer: String, val epoch: String, val history: StoryHistoryTarget? = null)

private class MirrorThemeComparison(val room: String, val owner: String, val epoch: String, val draft: MirrorThemeComparisonDraft) {
    var saving by mutableStateOf(false)
}

/**
 * R64 - native mirror root with the web's LIVE WIRE: typing events from the
 * relay (4s expiry, web typersIn parity) feed the list rows + the room bubble
 * + the header label; the home kebab menu is the web's three-section dropdown
 * with every destination real; rows long-press into the web ChatOptionsSheet;
 * archived chats leave the main list and live behind the Archived menu; rooms
 * gain the kebab, native calls, mute/TTL controls and the document pipeline.
 * Data rides the same repository flows as the rest of the app - zero mock.
 */
@Composable
internal fun MirrorRoot(
    session: SessionViewModel,
    repository: PulseRepository,
    readingEnabled: Boolean = true,
    canReadGlobalChatNow: () -> Boolean = { false },
    onStartCall: ((Conversation, video: Boolean) -> Unit)? = null,
    onActiveCallRoomChanged: (Conversation?) -> Unit = {},
    onUpdatesStatusInk: (Boolean?) -> Unit = {},
    onOpenLiveRoom: (String, app.pulse.feature.voice.VoiceRoomsEngine.RoomKind) -> Unit,
    // R76 - external entry points (the retired shells owned them): launcher
    // tab shortcuts land here as tab requests; pulse://room deep links as
    // pending room ids. Both work cold and warm, both self-consume.
    tabRequest: MirrorTab? = null,
    onConsumeTabRequest: () -> Unit = {},
    pendingRoomId: String? = null,
    pendingNativeAlert:app.pulse.domain.model.NativeCallAlert?=null,
    allowNativeAlertNavigation:Boolean=true,
    onConsumeNativeAlert:()->Unit={},
    onConsumePendingRoom: () -> Unit = {},
    pendingMessageNotification: Boolean = false,
    pendingGroupedNotificationGateway: String? = null,
    /** R76 - the jump half of pulse://room/<id>?jump=<mid> reminder links. */
    pendingJumpMessageId: String? = null,
    onConsumePendingJumpMessage: () -> Unit = {},
    /** R76 - pulse://user/<id> deep links open the profile page. */
    pendingUserId: String? = null,
    onConsumePendingUser: () -> Unit = {},
    /** R76 - launcher shortcut actions (new_message / search). */
    shortcutAction: String? = null,
    onConsumeShortcutAction: () -> Unit = {},
) {
    val viewerId by session.viewerId.collectAsStateWithLifecycle()
    val callAlertLifecycle=androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val callAlertPhase by callAlertLifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val callAlertForeground=allowNativeAlertNavigation && callAlertPhase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    val viewerName by session.viewerName.collectAsStateWithLifecycle()
    val conversations by repository.observeConversations().collectAsStateWithLifecycle(initialValue = emptyList())
    val presence by repository.observePresence().collectAsStateWithLifecycle(initialValue = emptySet())
    val lifecycleOwner = LocalLifecycleOwner.current
    val sparkEpoch = repository.attachmentSessionKey()
    val sparkOwner = viewerId
    val sparkRepository = remember(repository, sparkOwner, sparkEpoch) { repository.boundToCurrentAccount() }
    var incomingSparks by remember(sparkRepository,sparkOwner,sparkEpoch){mutableStateOf(0)}
    var sparksObservedAt by remember(sparkRepository,sparkOwner,sparkEpoch){mutableStateOf<Long?>(null)}
    val dockLifecycle by lifecycleOwner.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    LaunchedEffect(sparkRepository, sparkOwner, sparkEpoch, dockLifecycle) {
        fun owns() = sparkOwner != null && sparkEpoch != null && sparkRepository.viewerId == sparkOwner &&
            repository.attachmentSessionKey() == sparkEpoch && repository.viewerId == sparkOwner
        if(dockLifecycle!=androidx.lifecycle.Lifecycle.State.RESUMED || !owns()){
            incomingSparks=0;sparksObservedAt=null;return@LaunchedEffect
        }
        sparkRepository.connectionRefreshes().takeWhile{owns()}.collect{
            val receipt=sparkRepository.anuxeveIncomingSparkCount()
            currentCoroutineContext().ensureActive()
            if(!owns()||lifecycleOwner.lifecycle.currentState!=androidx.lifecycle.Lifecycle.State.RESUMED)return@collect
            receipt.fold(onSuccess={confirmed->
                incomingSparks=confirmed ?: 0
                sparksObservedAt=confirmed?.let{android.os.SystemClock.elapsedRealtime()}
            },onFailure={failure->
                val kind=(failure as? app.pulse.domain.model.PulseApiException)?.kind
                if(kind=="AUTH"||kind=="FORBIDDEN"||kind=="NOT_FOUND"){incomingSparks=0;sparksObservedAt=null}
            })
            delay(1500)
        }
    }
    LaunchedEffect(sparksObservedAt){
        val stamp=sparksObservedAt ?: return@LaunchedEffect
        delay((stamp+30_000L-android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if(sparksObservedAt==stamp){incomingSparks=0;sparksObservedAt=null}
    }
    var tab by rememberSaveable { mutableStateOf(MirrorTab.Chats) }
    var openRoom by remember { mutableStateOf<Conversation?>(null) }
    var closingRoomId by remember(viewerId) { mutableStateOf<String?>(null) }
    var roomOpenRequest by remember(viewerId) { mutableStateOf<MirrorRoomOpenRequest?>(null) }
    var roomOpenSequence by remember(viewerId) { mutableStateOf(0L) }
    // Exit animations may keep the old room composed during a rapid reopen.
    // A real new visit must not inherit that departed reader's fence/ACK set.
    var roomVisitSequence by remember(viewerId) { mutableStateOf(0L) }
    val navigationContext = androidx.compose.ui.platform.LocalContext.current
    val currentCallRoomCallback by androidx.compose.runtime.rememberUpdatedState(onActiveCallRoomChanged)
    androidx.compose.runtime.DisposableEffect(openRoom?.id, closingRoomId) {
        currentCallRoomCallback(openRoom?.takeUnless { it.id == closingRoomId })
        onDispose { currentCallRoomCallback(null) }
    }
    // R73 - keeps the room composed while the close slide-out plays
    // (openRoom flips null immediately; the exit animation needs the convo).
    var roomShown by remember { mutableStateOf<Conversation?>(null) }
    // R76 - jump-to-message anchor: Spotlight message hits, home search hits
    // and pulse://room/<id>?jump=<mid> deep links all open the room ANCHORED
    // at one message (web jumpToMessage parity).
    var pendingJump by remember(viewerId) { mutableStateOf<MirrorRoomJump?>(null) }

    // Section 14 item 1 - the back-stack survives process death as IDs only
    // (never model objects) together with the owner that opened them. A
    // restore re-resolves through the CURRENT account binding, so a stale
    // model or a foreign owner can never come back with the composition.
    var savedOpenRoomId by rememberSaveable { mutableStateOf<String?>(null) }
    var savedJumpMessageId by rememberSaveable { mutableStateOf<String?>(null) }
    var savedNavOwner by rememberSaveable { mutableStateOf<String?>(null) }
    // The previous Activity settled its own restore, not this one.
    // Persist only owner + IDs; a font/display-size recreation gets a fresh gate.
    var restorationSettled by remember { mutableStateOf(false) }
    var roomViewportAnchor by remember(viewerId, sparkEpoch) { mutableStateOf<MirrorRoomJump?>(null) }

    val storyFeedEpoch = repository.attachmentSessionKey()
    var stories by remember(repository, viewerId, storyFeedEpoch) { mutableStateOf<List<StoryGroup>>(emptyList()) }
    var folders by remember(viewerId) { mutableStateOf<List<MirrorFolderChip>>(emptyList()) }
    val storyScope = androidx.compose.runtime.rememberCoroutineScope()
    val storyReads = remember(repository, viewerId, storyFeedEpoch) {
        app.pulse.domain.sync.RoomControlGate { repository.attachmentSessionKey() }
    }
    androidx.compose.runtime.DisposableEffect(storyReads) {
        onDispose { storyReads.invalidate() }
    }

    // R72 - the settings "Default list filter" row now DRIVES this filter
    // (web chats-tab.tsx:795 applies the persisted listFilter on load).
    var filter by remember { mutableStateOf(MirrorFilter.All) }
    var filterSeeded by remember { mutableStateOf(false) }
    val savedListFilter by session.chatsListFilter.collectAsStateWithLifecycle()
    // R74 - web prefs.reducedMotion: gates the full-screen message effects
    val reducedMotion by session.reducedMotion.collectAsStateWithLifecycle()
    // R75 - Spotlight theme action needs the RESOLVED dark state (web resolvedTheme)
    val darkOverride by session.darkOverride.collectAsStateWithLifecycle()
    val systemDark = isSystemInDarkTheme()
    val darkResolved = when (darkOverride) {
        "light" -> false
        "dark" -> true
        else -> systemDark
    }
    LaunchedEffect(savedListFilter) {
        if (!filterSeeded) {
            filterSeeded = true
            filter = when (savedListFilter) {
                "unread" -> MirrorFilter.Unread
                "groups" -> MirrorFilter.Groups
                else -> MirrorFilter.All
            }
        }
    }
    var activeFolderId by remember { mutableStateOf<String?>(null) }
    var searching by remember { mutableStateOf(false) }
    val inboxSearchFocus = remember(viewerId, sparkEpoch) { InboxSearchFocusGate() }
    var searchQuery by remember { mutableStateOf("") }
    var kebabOpen by remember { mutableStateOf(false) }
    // R75 - the web SpotlightOverlay (shell-global search palette); the home
    // kebab "Search" opens it, the header icon keeps the in-tab search mode.
    var spotlightOpen by remember { mutableStateOf(false) }
    // R69 - the web PiP mini chat window: floats over any tab, independent of
    // the open room (web startPipChat/closePipChat).
    var pipFor by remember(viewerId, sparkEpoch) { mutableStateOf<Conversation?>(null) }
    var callsOpen by remember { mutableStateOf(false) }
    var updatesOpen by remember(viewerId, sparkEpoch) { mutableStateOf(false) }
    var settingsOpen by remember(viewerId, sparkEpoch) { mutableStateOf(false) }
    // Only two public shell destinations and their opaque account owner are
    // save-state, not loaded data, auth material, drafts or a write operation.
    var savedShellPage by rememberSaveable { mutableStateOf<String?>(null) }
    var savedShellOwner by rememberSaveable { mutableStateOf<String?>(null) }
    var shellRestorationSettled by remember { mutableStateOf(false) }
    LaunchedEffect(tabRequest) {
        val request = tabRequest ?: return@LaunchedEffect
        roomOpenRequest = null
        callsOpen = false
        updatesOpen = false
        tab = request
        onConsumeTabRequest()
    }
    var channelsOpen by remember { mutableStateOf(false) }
    var newChatOpen by remember { mutableStateOf(false) }
    val storyComposeEpoch = storyFeedEpoch
    var composerOpen by remember(repository, viewerId, storyComposeEpoch) { mutableStateOf(false) }
    var viewingStory by remember(repository, viewerId, storyFeedEpoch) { mutableStateOf<MirrorStoryVisit?>(null) }
    val storyReading by androidx.compose.runtime.rememberUpdatedState(readingEnabled)
    fun ownsStoryAccount(visit: MirrorStoryVisit): Boolean =
        viewerId == visit.viewer && repository.viewerId == visit.viewer && repository.attachmentSessionKey() == visit.epoch
    fun ownsStoryVisit(visit: MirrorStoryVisit): Boolean = viewingStory === visit && ownsStoryAccount(visit)
    var historyReturn by remember(repository, viewerId, storyFeedEpoch) { mutableStateOf<StoryHistoryLane?>(null) }
    fun storyGroupFor(visit: MirrorStoryVisit): StoryGroup? {
        if (!ownsStoryVisit(visit)) return null
        // A missing or expired history item cannot silently open a different story by the same owner.
        val exact = visit.history
        if (exact != null) return exact.reviewed(stories, visit.viewer, System.currentTimeMillis())
        return stories.firstOrNull { it.user?.id == visit.author && it.stories.isNotEmpty() }
    }
    fun openHistoryStory(target: StoryHistoryTarget): Boolean {
        val owner = viewerId ?: return false
        val epoch = storyFeedEpoch ?: return false
        val visit = MirrorStoryVisit(target.author, owner, epoch, target)
        if (!storyReading || viewingStory != null || !ownsStoryAccount(visit) ||
            lifecycleOwner.lifecycle.currentState != Lifecycle.State.RESUMED ||
            target.reviewed(stories, owner, System.currentTimeMillis()) == null) return false
        historyReturn = target.lane
        viewingStory = visit
        return true
    }
    fun openStoryGroup(group: StoryGroup) {
        val author = group.user?.id?.takeIf { it.isNotBlank() } ?: return
        val owner = viewerId ?: return
        val epoch = storyFeedEpoch ?: return
        val visit = MirrorStoryVisit(author, owner, epoch)
        if (!storyReading || viewingStory != null || !ownsStoryAccount(visit) ||
            lifecycleOwner.lifecycle.currentState != Lifecycle.State.RESUMED ||
            stories.none { it.user?.id == author && it.stories.isNotEmpty() }) return
        viewingStory = visit
    }
    var startPhotoStory by remember(viewerId, storyComposeEpoch) { mutableStateOf(false) }
    fun openStoryComposer(photo: Boolean = false) {
        if (composerOpen || viewingStory != null || !readingEnabled || viewerId.isNullOrBlank() ||
            lifecycleOwner.lifecycle.currentState != Lifecycle.State.RESUMED) return
        if (!(app.pulse.android.OfflineDemoMode.enabled && !app.pulse.android.BuildConfig.PULSE_REFERENCE_QA) &&
            (storyComposeEpoch == null || repository.attachmentSessionKey() != storyComposeEpoch ||
                repository.boundStoryComposer()?.attachmentSessionKey() != storyComposeEpoch)) return
        startPhotoStory = photo
        composerOpen = true
    }

    // R64 - kebab destinations + row options (all REAL repository-backed)
    var groupOpen by remember { mutableStateOf(false) }
    var joinOpen by remember { mutableStateOf(false) }
    var archivedOpen by remember { mutableStateOf(false) }
    var mentionsOpen by remember { mutableStateOf(false) }
    var foldersOpen by remember { mutableStateOf(false) }
    val mentionBadgeFlow = remember(repository) { repository.observeMentionBadge() }
    val mentionBadge by mentionBadgeFlow.collectAsStateWithLifecycle(initialValue = null)
    val mentionCount = mentionBadge ?: 0
    var rowOptions by remember { mutableStateOf<Conversation?>(null) }
    // R70 - full room-info page + the classic group manager it hands off to
    var roomInfoFor by remember { mutableStateOf<Conversation?>(null) }
    var themeComparison by remember(repository, viewerId, sparkEpoch, roomVisitSequence) {
        mutableStateOf<MirrorThemeComparison?>(null)
    }
    var themeReveal by remember(themeComparison) { mutableStateOf(1f) }
    val comparisonWindow = androidx.compose.ui.platform.LocalWindowInfo.current
    val comparisonFocus = androidx.compose.ui.platform.LocalFocusManager.current
    val closeThemeComparison by androidx.compose.runtime.rememberUpdatedState<() -> Unit>({ themeComparison = null })
    androidx.compose.runtime.DisposableEffect(lifecycleOwner) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) closeThemeComparison()
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }
    var managerFor by remember { mutableStateOf<Conversation?>(null) }
    // R72 - the web #/user/:id profile page (member taps, contacts rows)
    var userPageFor by remember { mutableStateOf<String?>(null) }
    // R76 - pulse://user/<id> deep links open the profile page like member rows.
    LaunchedEffect(pendingUserId) {
        val id = pendingUserId ?: return@LaunchedEffect
        userPageFor = id
        onConsumePendingUser()
    }
    // R76 - launcher shortcut actions (web shell parity: new message / search).
    LaunchedEffect(shortcutAction) {
        val action = shortcutAction ?: return@LaunchedEffect
        when (action) {
            "new_message" -> newChatOpen = true
            "search" -> {
                callsOpen = false
                updatesOpen = false
                tab = MirrorTab.Chats
                searching = true
            }
        }
        onConsumeShortcutAction()
    }

    // R71 - the web SettingsScreen + profile sub-surfaces (profile-tab.tsx)
    var recoveryFromChat by remember(viewerId, sparkEpoch) { mutableStateOf(false) }
    LaunchedEffect(settingsOpen) { if (!settingsOpen) recoveryFromChat = false }

    var profileEditOpen by remember { mutableStateOf(false) }
    var offlineProfileEditRequested by remember { mutableStateOf(false) }
    var profileRefresh by remember { mutableStateOf(0) }
    var profileSavedOpen by remember(viewerId, sparkEpoch) { mutableStateOf(false) }
    var savedRoomFilter by remember(viewerId, sparkEpoch) { mutableStateOf<String?>(null) }

    // R89 - the system back contract. The phone back button must listen like
    // WhatsApp: every surface closes back to where it came from, topmost
    // first; a second press on the bare home exits (double-press guard with
    // the 2s disarm window). Before this round the app shipped ZERO
    // BackHandler - the default Activity behavior killed the app on the
    // first press from anywhere.
    val backActivity = androidx.compose.ui.platform.LocalContext.current as? android.app.Activity
    var backExitArmed by remember { mutableStateOf(false) }
    androidx.activity.compose.BackHandler {
        when {
            themeComparison != null -> themeComparison = null
            roomOpenRequest != null -> roomOpenRequest = null
            viewingStory != null -> viewingStory = null
            spotlightOpen -> spotlightOpen = false
            profileSavedOpen -> { profileSavedOpen = false; savedRoomFilter = null }
            profileEditOpen -> { profileRefresh++; profileEditOpen = false }
            settingsOpen -> settingsOpen = false
            userPageFor != null -> userPageFor = null
            managerFor != null -> managerFor = null
            roomInfoFor != null -> roomInfoFor = null
            openRoom != null -> { pendingJump = null; openRoom = null }
            rowOptions != null -> rowOptions = null
            kebabOpen -> kebabOpen = false
            archivedOpen -> archivedOpen = false
            mentionsOpen -> mentionsOpen = false
            foldersOpen -> foldersOpen = false
            newChatOpen -> newChatOpen = false
            composerOpen -> composerOpen = false
            groupOpen -> groupOpen = false
            joinOpen -> joinOpen = false
            channelsOpen -> channelsOpen = false
            callsOpen -> callsOpen = false
            updatesOpen -> updatesOpen = false
            searching -> {
                searching = false
                searchQuery = ""
            }
            tab != MirrorTab.Chats -> tab = MirrorTab.Chats
            else -> {
                if (backExitArmed) {
                    // home + nothing open: the double press exits to the
                    // launcher with the process kept warm (WhatsApp parity)
                    backActivity?.moveTaskToBack(true)
                } else {
                    backExitArmed = true
                    android.widget.Toast.makeText(
                        backActivity,
                        "Press back again to exit",
                        android.widget.Toast.LENGTH_SHORT,
                    ).show()
                }
            }
        }
    }
    LaunchedEffect(backExitArmed) {
        if (backExitArmed) {
            kotlinx.coroutines.delay(2000)
            backExitArmed = false
        }
    }

    // R64 - typing state: relay events - per-conversation typer list (4s TTL).
    var typers by remember(viewerId, repository.attachmentSessionKey()) { mutableStateOf<List<MirrorTyper>>(emptyList()) }
    LaunchedEffect(viewerId, repository.attachmentSessionKey(), lifecycleOwner) {
        lifecycleOwner.lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            typers = emptyList()
            if (viewerId == null) return@repeatOnLifecycle
            launch {
                repository.observeConnected().collect { connected ->
                    if (!connected) typers = emptyList()
                }
            }
            launch {
                repository.events().collect { event ->
                    if (event is PulseEvent.Typing && event.userId != viewerId) {
                        val now = android.os.SystemClock.elapsedRealtime()
                        val deadline = event.untilElapsed ?: (now + 4_000L)
                        val others = typers.filter { it.userId != event.userId || it.conversationId != event.conversationId }
                        typers = if (event.isTyping && deadline > now) {
                            others + MirrorTyper(event.conversationId, event.userId, event.userName, deadline)
                        } else others
                    }
                    // The repository already coalesces inbox refreshes. Do not
                    // block ephemeral typing events on a second network request.
                }
            }
        }
    }
    LaunchedEffect(typers) {
        val nearest = typers.minOfOrNull { it.expiresAt } ?: return@LaunchedEffect
        delay((nearest - android.os.SystemClock.elapsedRealtime()).coerceAtLeast(1L))
        val now = android.os.SystemClock.elapsedRealtime()
        typers = typers.filter { it.expiresAt > now }
    }

    // Refresh rhythm: conversations + stories + folders + mentions on mount and every 5s.
    // R77 - home first-load truth (web chats-skeleton.tsx parity): the chats
    // list shows skeleton rows until the FIRST refreshConversations() of
    // this account settles, and only while the inbox still renders empty.
    val inboxEpoch = repository.attachmentSessionKey()
    val inboxReview = remember(repository, viewerId, inboxEpoch) { MirrorHomeInboxReview() }
    val homeRetryScope = androidx.compose.runtime.rememberCoroutineScope()
    var inboxRetry by remember(viewerId,inboxEpoch) { mutableStateOf(0) }
    fun ownsHomeInbox(account: PulseRepository, owner: String?) =
        viewerId != null && account.viewerId == viewerId && owner != null && owner == inboxEpoch &&
            repository.attachmentSessionKey() == owner && lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)
    fun projectedHomeRows() = conversations.any { !it.isArchived && !it.isSelf }
    LaunchedEffect(viewerId, inboxEpoch, lifecycleOwner, inboxRetry) {
        val account = repository.boundToCurrentAccount()
        val owner = repository.attachmentSessionKey()
        lifecycleOwner.lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            while (true) {
                if (viewerId != null && owner != null) {
                    val storyTicket = storyReads.beginRead()
                    inboxReview.read(account, { ownsHomeInbox(account, owner) }, { projectedHomeRows() })
                    currentCoroutineContext().ensureActive()
                    if (repository.attachmentSessionKey() != owner) return@repeatOnLifecycle
                    val feed = account.stories()
                    currentCoroutineContext().ensureActive()
                    if (storyTicket != null && storyReads.isCurrent(storyTicket)) {
                        feed.getOrNull()?.let { stories = it }
                        if ((feed.exceptionOrNull() as? app.pulse.domain.model.PulseApiException)?.kind in setOf("AUTH", "FORBIDDEN", "NOT_FOUND")) stories = emptyList()
                    }
                    val loadedFolders = account.folders()
                    currentCoroutineContext().ensureActive()
                    if (repository.attachmentSessionKey() != owner) return@repeatOnLifecycle
                    loadedFolders.getOrNull()?.let { loaded ->
                        folders = loaded.map { f ->
                            MirrorFolderChip(
                                id = f.id, name = f.name, emoji = f.emoji,
                                count = f.conversationIds.count { cid -> conversations.any { it.id == cid } },
                                conversationIds = f.conversationIds,
                            )
                        }
                    }

                }
                delay(5_000)
            }
        }
    }

    // Web parity: the main list EXCLUDES archived chats (they live in the menu)
    // and the Note to Self chat (web R24-a - isSelf rows never render at home).
    val activeConversations = conversations.filter { !it.isArchived && !it.isSelf }
    val archivedConversations = conversations.filter { it.isArchived }
    LaunchedEffect(inboxReview, inboxReview.waitingForProjection, activeConversations.isNotEmpty()) {
        if (activeConversations.isNotEmpty()) inboxReview.activeProjectionArrived()
    }

    fun openById(conversationId: String, jumpId: String? = null, callAlert:app.pulse.domain.model.NativeCallAlert?=null,
        messageNotification: Boolean = false, groupedNotificationGateway: String? = null, fromInboxSearch: Boolean = false) {
        if (conversationId.isBlank()) return
        roomOpenRequest = null
        pendingJump = null
        // Use the captured account's canonical cache, not an earlier Compose
        // list emission that may belong to the preceding account activation.
        roomOpenSequence++
        val next = MirrorRoomOpenRequest(conversationId, roomOpenSequence, jumpId, tab, openRoom?.id,
            viewerId, repository.boundToCurrentAccount(), callAlert=callAlert, messageNotification=messageNotification,
            groupedNotificationGateway=groupedNotificationGateway)
        inboxSearchFocus.arm(next, fromInboxSearch)
        roomOpenRequest = next
    }

    fun openPersonalChat(peerId: String) {
        if (peerId.isBlank()) return
        pendingJump = null
        roomOpenSequence++
        roomOpenRequest = MirrorRoomOpenRequest(peerId, roomOpenSequence, null, tab, openRoom?.id,
            viewerId, repository.boundToCurrentAccount(), personal = true)
    }
    // Cold links may target a conversation outside the inbox's current page.
    // Enqueue the same exact-ID resolver used by in-app navigation; consuming
    // the launcher payload must not cancel the separately owned open request.
    LaunchedEffect(pendingNativeAlert,viewerId,callAlertForeground){
        val alert=pendingNativeAlert ?:return@LaunchedEffect
        if(!alert.validFor(viewerId,app.pulse.core.PulseEndpoints.gatewayHttpUrl)){
            onConsumeNativeAlert()
            return@LaunchedEffect
        }
        if(!callAlertForeground)return@LaunchedEffect
        openById(alert.roomId,callAlert=alert)
        onConsumeNativeAlert()
    }
    LaunchedEffect(pendingRoomId, pendingJumpMessageId, viewerId, pendingMessageNotification,
        pendingGroupedNotificationGateway, callAlertForeground) {
        val id = pendingRoomId ?: return@LaunchedEffect
        if (viewerId.isNullOrBlank()) return@LaunchedEffect
        if (pendingMessageNotification && !callAlertForeground) return@LaunchedEffect
        openById(id, pendingJumpMessageId, messageNotification = pendingMessageNotification,
            groupedNotificationGateway = pendingGroupedNotificationGateway)
        onConsumePendingRoom()
        onConsumePendingJumpMessage()
    }
    // Rehydrate the current account before using any stored route. A pending deep
    // link, call notification or tab shortcut never loses to a saved position.
    val explicitRoomIntent = pendingRoomId != null || pendingNativeAlert != null ||
        tabRequest != null || shortcutAction != null
    LaunchedEffect(viewerId, sparkEpoch, readingEnabled, dockLifecycle, explicitRoomIntent) {
        if (restorationSettled) return@LaunchedEffect
        when (val decision = roomLayoutRestoreDecision(
            savedOpenRoomId, savedJumpMessageId, savedNavOwner,
            viewerId, repository.viewerId, sparkEpoch != null, readingEnabled,
            dockLifecycle.isAtLeast(Lifecycle.State.RESUMED), openRoom?.id, explicitRoomIntent || roomOpenRequest != null,
        )) {
            RoomLayoutRestoreDecision.Wait -> Unit
            RoomLayoutRestoreDecision.Discard -> {
                savedOpenRoomId = null
                savedJumpMessageId = null
                savedNavOwner = null
                restorationSettled = true
            }
            is RoomLayoutRestoreDecision.Open -> {
                // Keep opaque save-state IDs while resolving. Another recreation
                // before the signed request finishes can try them again, not lose them.
                openById(decision.roomId, decision.messageId)
                restorationSettled = true
            }
        }
    }
    androidx.compose.runtime.SideEffect {
        if (restorationSettled && roomOpenRequest == null && viewerId == repository.viewerId &&
            sparkEpoch == repository.attachmentSessionKey()) {
            val anchored = pendingJump ?: roomViewportAnchor
            val nav = RoomNavRestoration.capture(openRoom?.id, viewerId, anchored?.conversationId, anchored?.messageId)
            savedOpenRoomId = nav?.roomId
            savedJumpMessageId = nav?.jumpId
            savedNavOwner = nav?.navOwner
        }
    }
    // Restoring Settings/Updates needs the live, same-owner repository and a
    // resumed window. A launcher route, new room, or user-chosen destination
    // wins over the old overlay; no reload is issued before the normal scene.
    val explicitShellIntent = explicitRoomIntent || pendingUserId != null || pendingMessageNotification
    LaunchedEffect(viewerId, sparkEpoch, readingEnabled, dockLifecycle, explicitShellIntent,
        roomOpenRequest, openRoom?.id, settingsOpen, updatesOpen) {
        if (shellRestorationSettled) return@LaunchedEffect
        when (val plan = shellOverlayRestoreDecision(
            savedPage = savedShellPage, savedOwner = savedShellOwner,
            viewer = viewerId, attachedViewer = repository.viewerId,
            accountAttached = sparkEpoch != null && sparkEpoch == repository.attachmentSessionKey(),
            readingEnabled = readingEnabled, foreground = dockLifecycle.isAtLeast(Lifecycle.State.RESUMED),
            roomActive = openRoom != null || roomOpenRequest != null || savedOpenRoomId != null,
            newerIntent = explicitShellIntent || settingsOpen || updatesOpen,
        )) {
            ShellOverlayRestoreDecision.Wait -> Unit
            ShellOverlayRestoreDecision.Discard -> {
                savedShellPage = null
                savedShellOwner = null
                shellRestorationSettled = true
            }
            is ShellOverlayRestoreDecision.Open -> {
                if (plan.page == SavedShellOverlay.Settings) settingsOpen = true else updatesOpen = true
                shellRestorationSettled = true
            }
        }
    }
    androidx.compose.runtime.SideEffect {
        if (shellRestorationSettled && !viewerId.isNullOrBlank() && viewerId == repository.viewerId &&
            sparkEpoch != null && sparkEpoch == repository.attachmentSessionKey() && readingEnabled) {
            val localPage = when {
                recoveryFromChat || openRoom != null || roomOpenRequest != null -> null
                settingsOpen -> SavedShellOverlay.Settings
                updatesOpen -> SavedShellOverlay.Updates
                else -> null
            }
            savedShellPage = localPage?.name
            savedShellOwner = viewerId.takeIf { localPage != null }
        }
    }

    LaunchedEffect(roomOpenRequest, closingRoomId) {
        val closing = closingRoomId ?: return@LaunchedEffect
        if (roomOpenRequest == null) {
            if (openRoom?.id == closing) openRoom = null
            closingRoomId = null
        }
    }

    val openingRequest = roomOpenRequest
    LaunchedEffect(openingRequest, repository, viewerId, tab, openRoom?.id, callAlertForeground) {
        val request = openingRequest ?: return@LaunchedEffect
        if (request.tab != tab || request.previousRoomId != openRoom?.id) {
            roomOpenRequest = null
            return@LaunchedEffect
        }
        val api = request.api
        val owner = request.ownerId
        fun ownsOwner() = owner != null && request.ownerEpoch != null && viewerId == owner && api.viewerId == owner &&
            api.attachmentSessionKey() == request.ownerEpoch && repository.attachmentSessionKey() == request.ownerEpoch
        if (!ownsOwner()) { roomOpenRequest = null; return@LaunchedEffect }
        val alert=request.callAlert
        val alertApi = alert?.let { api.boundNativeCallAlerts() }
        fun currentAlert()=alert==null || (alertApi != null && alertApi.attachmentSessionKey() == request.ownerEpoch &&
            allowNativeAlertNavigation &&
            callAlertLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
            alert.validFor(viewerId,app.pulse.core.PulseEndpoints.gatewayHttpUrl))
        val messageProofApi = if (request.messageNotification) api.boundMessageNotificationProofs() else null
        val groupedGateway = request.groupedNotificationGateway
        fun currentMessage() = !request.messageNotification || (messageProofApi != null &&
            messageProofApi.attachmentSessionKey() == request.ownerEpoch && allowNativeAlertNavigation &&
            callAlertLifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
            (groupedGateway == null || app.pulse.domain.sync.NotificationGateway.key(
                repository.pushRegistrationScope()?.gateway) == groupedGateway))
        if(!currentAlert() || !currentMessage()){roomOpenRequest=null;return@LaunchedEffect}
        val callReadDeadline = android.os.SystemClock.elapsedRealtime() + 6_000
        fun currentRequest() = ownsOwner() && currentAlert() &&
            request.stillCurrent(roomOpenRequest, viewerId, repository, tab, openRoom?.id)
        suspend fun <T : Any> readForCall(block: suspend () -> T): T {
            val boundAlert = alert ?: return block()
            val pauses = longArrayOf(300, 800)
            var retry = 0
            while (true) {
                currentCoroutineContext().ensureActive()
                if (!currentRequest()) throw CancellationException("Call alert navigation changed.")
                val remaining = minOf(callReadDeadline - android.os.SystemClock.elapsedRealtime(),
                    boundAlert.expiresMs - System.currentTimeMillis())
                if (remaining <= 0) throw app.pulse.domain.model.PulseApiException("NETWORK", "Call check timed out.")
                try {
                    val value = kotlinx.coroutines.withTimeoutOrNull(minOf(2_000L, remaining)) { block() }
                    if (!currentRequest()) throw CancellationException("Call alert navigation changed.")
                    if (value != null && android.os.SystemClock.elapsedRealtime() < callReadDeadline) return value
                    throw app.pulse.domain.model.PulseApiException("NETWORK", "Call check timed out.")
                } catch (failure: app.pulse.domain.model.PulseApiException) {
                    val transient = failure.retryAfter == null && (
                        (failure.kind == "NETWORK" && failure.status == null) || failure.status in setOf(408, 502, 503, 504)
                    )
                    if (!transient || retry >= pauses.size) throw failure
                    val pause = pauses[retry++]
                    if (callReadDeadline - android.os.SystemClock.elapsedRealtime() <= pause ||
                        boundAlert.expiresMs - System.currentTimeMillis() <= pause) throw failure
                    delay(pause)
                }
            }
        }
        try {
            if (request.messageNotification && groupedGateway == null) {
                val messageId = requireNotNull(request.jumpId)
                val unread = requireNotNull(messageProofApi).notificationMessageUnread(request.id, messageId).getOrThrow()
                currentCoroutineContext().ensureActive()
                if (!currentMessage() || !request.stillCurrent(roomOpenRequest, viewerId, repository, tab, openRoom?.id)) return@LaunchedEffect
                if (!unread) {
                    android.widget.Toast.makeText(navigationContext,
                        "This notification is no longer current.", android.widget.Toast.LENGTH_SHORT).show()
                    return@LaunchedEffect
                }
            }
            // Read the repository snapshot, not the possibly older Compose list.
            val cached = api.observeConversations().first()
            currentCoroutineContext().ensureActive()
            if (!ownsOwner()) return@LaunchedEffect
            val conversation = if (request.personal) {
                app.pulse.domain.sync.resolvePersonalConversation(requireNotNull(owner), request.id, cached, api::createSelfChat, api::createDm)
            } else readForCall { app.pulse.domain.sync.resolveConversationForOpen(request.id, cached, api::conversationDetail) }
            if(!ownsOwner()||!currentAlert())return@LaunchedEffect
            // Wrap the nullable outcome so an authoritative not-ringing
            // receipt never gets treated as a timeout and retried.
            data class RingReceipt(val until: Long?)
            val ring = alert?.let {
                readForCall { RingReceipt(requireNotNull(alertApi).nativeCallAlertState(it).getOrThrow()) }
            }
            val admittedUntil = ring?.until
            if (ring != null && admittedUntil == null) {
                if (currentRequest()) android.widget.Toast.makeText(navigationContext,
                    "This call is no longer ringing.", android.widget.Toast.LENGTH_SHORT).show()
                return@LaunchedEffect
            }
            val targetJump = if (groupedGateway != null) {
                val exact = app.pulse.android.push.PulseMessageNotifications.newestUnreadGroupChild(
                    navigationContext, requireNotNull(messageProofApi), requireNotNull(owner), request.id, groupedGateway,
                    isCurrent = { currentMessage() && currentRequest() })
                if (exact == null) {
                    if (currentMessage() && currentRequest()) android.widget.Toast.makeText(navigationContext,
                        "Couldn't find an unread message in this alert group.", android.widget.Toast.LENGTH_SHORT).show()
                    return@LaunchedEffect
                }
                exact
            } else request.jumpId
            currentCoroutineContext().ensureActive()
            if (currentAlert() && currentMessage() && (admittedUntil==null||admittedUntil>System.currentTimeMillis()) &&
                request.stillCurrent(roomOpenRequest, viewerId, repository, tab, openRoom?.id)) {
                val searchVisible = searching && tab == MirrorTab.Chats && openRoom == null &&
                    !updatesOpen && !callsOpen && !spotlightOpen && viewingStory == null &&
                    !kebabOpen && !newChatOpen && rowOptions == null && !settingsOpen
                if (!inboxSearchFocus.commit(request, searchVisible)) return@LaunchedEffect
                pendingJump = targetJump?.let { MirrorRoomJump(conversation.id, it) }
                if (request.previousRoomId != conversation.id) {
                    roomViewportAnchor = targetJump?.let { MirrorRoomJump(conversation.id, it) }
                    roomVisitSequence = request.ticket
                }
                openRoom = conversation
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: Exception) {
            if (roomOpenRequest == request && ownsOwner() && currentAlert() && currentMessage()) {
                android.widget.Toast.makeText(navigationContext,
                    when {
                        groupedGateway != null -> "Couldn't check unread alerts. Reconnect and try the group again."
                        request.messageNotification -> "Couldn't confirm this notification. Reconnect and open the chat from Chats."
                        alert != null -> "Couldn't confirm this call alert."
                        else -> "Couldn't open this chat. Reconnect and try again."
                    },
                    android.widget.Toast.LENGTH_LONG).show()
            }
        } finally {
            inboxSearchFocus.cancel(request)
            if (roomOpenRequest == request) roomOpenRequest = null
        }
    }

    // A confirmed departure closes only the matching room and pending open, not a newer destination.
    fun closeDepartedRoom(id: String, announceRetirement: Boolean = false) {
        if (announceRetirement && openRoom?.id == id && closingRoomId != id && dockLifecycle == Lifecycle.State.RESUMED) {
            android.widget.Toast.makeText(navigationContext, "Chat deleted for both", android.widget.Toast.LENGTH_SHORT).show()
        }
        if (roomInfoFor?.id == id) roomInfoFor = null
        if (managerFor?.id == id) managerFor = null
        if (pipFor?.id == id) pipFor = null
        if (roomOpenRequest?.let { !it.personal && it.id == id } == true) roomOpenRequest = null
        if (openRoom?.id == id) {
            // Do not cancel/re-dispatch a newer DM/open request just because
            // this older departure finished. Hide the departed room while
            // preserving that request's original navigation context.
            if (roomOpenRequest != null) closingRoomId = id else openRoom = null
            pendingJump = null
        }
    }

    // Listen to the same durable tombstone written by foreground confirmation
    // and authenticated reconnect. An inbox row that disappears is not a receipt.
    val retirementEpoch = repository.attachmentSessionKey()
    val retirementAccount = remember(repository, viewerId, retirementEpoch) { repository.boundToCurrentAccount() }
    val retainedDm = (openRoom ?: roomShown)?.takeUnless { it.isGroupish || it.isSelf }?.id
    val (retiredRoom, seenActiveRoom) = androidx.compose.runtime.key(retirementAccount, viewerId, retirementEpoch, retainedDm) {
        val audit = remember(retirementAccount, retainedDm) {
            retainedDm?.let(retirementAccount::observeRetiredDm) ?: kotlinx.coroutines.flow.flowOf(false)
        }
        val retired: Boolean? by audit.collectAsStateWithLifecycle(initialValue = null)
        var wasVisible by remember { mutableStateOf(false) }
        LaunchedEffect(retired, retainedDm, openRoom?.id) {
            if (retired == false && retainedDm != null && openRoom?.id == retainedDm) wasVisible = true
        }
        val id = retainedDm?.takeIf { retired == true && retirementEpoch != null && retirementAccount.viewerId == viewerId &&
            retirementAccount.attachmentSessionKey() == retirementEpoch }
        id to wasVisible
    }
    LaunchedEffect(retiredRoom, retirementEpoch, viewerId) {
        val id = retiredRoom ?: return@LaunchedEffect
        if (repository.attachmentSessionKey() != retirementEpoch || repository.viewerId != viewerId) return@LaunchedEffect
        closeDepartedRoom(id, announceRetirement = seenActiveRoom)
        if (roomShown?.id == id) roomShown = null
    }

    val contactsMayRead by androidx.compose.runtime.rememberUpdatedState(readingEnabled)
    val exactGlobalLockCheck by androidx.compose.runtime.rememberUpdatedState(canReadGlobalChatNow)
    fun canPresentContacts(): Boolean =
        contactsMayRead && tab == MirrorTab.Contacts && viewerId != null && repository.viewerId == viewerId &&
            lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
            openRoom == null && roomShown == null && roomOpenRequest == null &&
            viewingStory == null && !updatesOpen && !callsOpen && !channelsOpen && !composerOpen &&
            !kebabOpen && !newChatOpen && !groupOpen && !joinOpen && !archivedOpen && !mentionsOpen && !foldersOpen &&
            rowOptions == null && roomInfoFor == null && managerFor == null && userPageFor == null &&
            !settingsOpen && !profileEditOpen && !profileSavedOpen && !spotlightOpen && themeComparison == null
    fun canPresentExploreProfile(): Boolean = canPresentContacts() && comparisonWindow.isWindowFocused
    // Global Chat owns its own native dialogs. They do not turn an otherwise
    // current Contacts visit into a different app surface.
    fun canPresentGlobalChat(): Boolean = exactGlobalLockCheck() && canPresentContacts()

    fun canCompareRoomTheme(room: String, owner: String, epoch: String): Boolean =
        repository.viewerId == owner && viewerId == owner && repository.attachmentSessionKey() == epoch &&
            dockLifecycle.isAtLeast(Lifecycle.State.RESUMED) &&
            lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
            comparisonWindow.isWindowFocused && readingEnabled &&
            openRoom?.id == room && roomShown?.id == room && roomInfoFor?.id == room &&
            closingRoomId != room && retiredRoom != room && roomOpenRequest == null &&
            pendingJump == null && viewingStory == null && managerFor == null && userPageFor == null &&
            !settingsOpen && !profileEditOpen && !profileSavedOpen && !callsOpen && !spotlightOpen

    val latestComparisonScope by androidx.compose.runtime.rememberUpdatedState(::canCompareRoomTheme)
    val requestedComparison = themeComparison
    val comparison = requestedComparison?.takeIf { canCompareRoomTheme(it.room, it.owner, it.epoch) }
    LaunchedEffect(requestedComparison, comparison) {
        if (comparison == null && themeComparison === requestedComparison) themeComparison = null
    }

    val stillNavigation = app.pulse.ui.LocalPulseReducedMotion.current
    val shellImeOpen = mirrorViewportImeOpen()
    val shellDensity = LocalDensity.current
    val navSafeBars = mirrorViewportBars()
    val config = LocalConfiguration.current
    val direction = LocalLayoutDirection.current
    val barBottom = navSafeBars.getBottom(shellDensity)
    val barLeft = navSafeBars.getLeft(shellDensity, direction)
    val barRight = navSafeBars.getRight(shellDensity, direction)
    // Reprobe at orientation, font, density, and navigation-mode changes
    // without recreating the actual dock semantics or focus node.
    val measuredDock = remember(config.screenWidthDp, config.screenHeightDp,
        shellDensity.density, shellDensity.fontScale, barBottom, barLeft, barRight) { mutableIntStateOf(0) }
    val observeDockSize = remember(measuredDock) {
        { size:IntSize -> if (size.height > 0) measuredDock.intValue = size.height }
    }
    val authoredDockBudget = maxOf(48.dp + authoredChromeDp(18f), authoredChromeDp(76f))
    val fallbackDockFootprint = with(shellDensity) { authoredDockBudget + barBottom.toDp() }
    val dockEdgeBeforeIme = measuredDock.intValue.let {
        if (it > 0) with(shellDensity) { it.toDp() } else fallbackDockFootprint
    }
    // A visible Inbox search immediately owns the viewport. Remove the
    // dock before mounting its focused field, not after the IME animates.
    val activeDockFootprint = if (mirrorDockIsVisible(
            roomOpen = openRoom != null,
            inboxSearchActive = tab == MirrorTab.Chats && searching && !updatesOpen && !callsOpen,
            imeOpen = shellImeOpen,
        )
    ) dockEdgeBeforeIme else null
    val gentleNavigation = app.pulse.ui.LocalPulseGentleMotion.current
    MirrorRoomThemeComparisonHost(
        active = comparison != null,
        fraction = themeReveal,
        saving = comparison?.saving == true,
        reset = comparison?.draft?.value == null,
        draftCanSave = comparison?.draft?.canSave() == true,
        draftCanDiscard = comparison?.draft?.canDiscard() == true,
        onFraction = { if (comparison != null && themeComparison === comparison && !comparison.saving) themeReveal = it },
        onDismiss = { if (comparison != null && themeComparison === comparison) themeComparison = null },
        onSave = {
            if (comparison != null) {
                fun ownsChoice() = themeComparison === comparison && themeReveal == 1f &&
                    latestComparisonScope(comparison.room, comparison.owner, comparison.epoch)
                if (!comparison.saving && ownsChoice() && comparison.draft.canSave()) {
                    comparison.saving = true
                    val started = comparison.draft.save(::ownsChoice) { confirmed ->
                        comparison.saving = false
                        if (ownsChoice()) {
                            themeComparison = null
                            if (confirmed) roomInfoFor = null
                        }
                    }
                    if (!started) comparison.saving = false
                }
            }
        },
        onDiscard = {
            if (comparison != null && themeComparison === comparison && !comparison.saving &&
                canCompareRoomTheme(comparison.room, comparison.owner, comparison.epoch) &&
                comparison.draft.discard()) {
                themeComparison = null
            }
        },
    ) {
    Box(
        Modifier
            .fillMaxSize()
            .then(botanicalSurface(
                app.pulse.ui.LocalPulseUiTheme.current,
                Modifier.referenceScene(ReferenceScene.Shell),
            )),
    ) {
        // A room and its base tab stay composed for Back, privacy ownership, and
        // scroll restoration. Only the visible contact route belongs in TalkBack.
        val displayedRoomInfo = roomInfoFor?.takeUnless { it.id == retiredRoom }
        val contactCoversRoutes = viewingStory == null && comparison == null &&
            displayedRoomInfo?.let { !it.isGroupish && !it.isSelf } == true
        val roomCoversShell = viewingStory == null && openRoom != null &&
            openRoom?.id != closingRoomId && openRoom?.id != retiredRoom
        val coveredRouteSemantics = if (contactCoversRoutes) Modifier.clearAndSetSemantics {} else Modifier
        // The room is an opaque full-viewport sibling, not an intentional
        // split pane. Hide only the retained base layer's traversal while it
        // is underneath; do not hide the room or the independently shown story.
        Box(Modifier.fillMaxSize().then(if (roomCoversShell || contactCoversRoutes)
            Modifier.clearAndSetSemantics {} else Modifier)) {
        when {
            viewingStory != null -> {
                viewingStory?.let { visit ->
                    if (ownsStoryVisit(visit)) androidx.compose.runtime.key(visit) {
                        // Deliver the feed withdrawal to the same reducer rather than dropping
                        // the viewer. With no signed group the child owns no media or receipts.
                        MirrorStoryViewer(
                            group = storyGroupFor(visit), author = visit.author, repository = repository,
                            ownsVisit = { ownsStoryVisit(visit) },
                            canPresentFeed = { storyReading && storyGroupFor(visit) != null },
                            playbackEnabled = readingEnabled,
                            onDismiss = { if (viewingStory === visit) viewingStory = null },
                            onDeleted = { id ->
                                if (ownsStoryAccount(visit)) {
                                    storyReads.invalidate()
                                    stories = stories.map { it.copy(stories = it.stories.filterNot { row -> row.id == id }) }
                                        .filter { it.stories.isNotEmpty() }
                                }
                            },
                        )
                    } else {
                        LaunchedEffect(visit) { if (viewingStory === visit) viewingStory = null }
                    }
                }
            }
            else -> {
                val myGroup = stories.firstOrNull { it.mine }
                val otherGroups = stories.filter { !it.mine }
                val cards = buildList {
                    add(
                        MirrorStoryCard(
                            label = "You",
                            name = viewerName.orEmpty(),
                            color = "emerald",
                            isYou = true,
                            unseen = myGroup != null,
                            badge = 0,
                            hasActiveStory = myGroup != null,
                            background = myGroup?.stories?.firstOrNull()?.background ?: "emerald",
                            photoStory = myGroup?.stories?.lastOrNull { it.isImage },
                        ),
                    )
                    val storyAuthorPhotos = activeConversations.asSequence().filterNot { it.isGroupish }
                        .mapNotNull { room -> room.otherUserId?.let { subject -> room.avatar?.let { subject to it } } }
                        .toMap()
                    for (g in otherGroups) {
                        add(
                            MirrorStoryCard(
                                label = g.user?.name ?: "?",
                                name = g.user?.name ?: "?",
                                color = g.user?.color ?: "emerald",
                                isYou = false,
                                unseen = !g.allSeen,
                                badge = if (g.allSeen) 0 else g.stories.size,
                                hasActiveStory = g.stories.isNotEmpty(),
                                background = g.stories.firstOrNull()?.background ?: g.user?.color ?: "emerald",
                                authorId = g.user?.id,
                                authorPhoto = g.user?.id?.let(storyAuthorPhotos::get),
                                photoStory = g.stories.lastOrNull { it.isImage },
                            ),
                        )
                    }
                }
                fun openStoryCard(card: MirrorStoryCard) {
                    val group = if (card.isYou) myGroup else card.authorId?.let { id ->
                        otherGroups.firstOrNull { it.user?.id == id }
                    }
                    if (group != null) openStoryGroup(group) else if (card.isYou) openStoryComposer()
                }
                // R73 - web tab slide (main-shell.tsx:425-488): direction-aware
                // ±24px slide + fade, 0.22s swift-out, AnimatePresence custom=dir.
                if (updatesOpen) androidx.compose.runtime.key(viewerId, repository.attachmentSessionKey()) {
                    val feedOwnsStatus = readingEnabled && openRoom == null && roomShown == null && roomOpenRequest == null &&
                        !callsOpen && !channelsOpen && !composerOpen && !kebabOpen && !newChatOpen && !groupOpen &&
                        !joinOpen && !archivedOpen && !mentionsOpen && !foldersOpen && rowOptions == null &&
                        roomInfoFor == null && managerFor == null && userPageFor == null && !settingsOpen &&
                        !profileEditOpen && !profileSavedOpen && !spotlightOpen && themeComparison == null
                    UpdatesReader(
                        repository, viewerId.orEmpty(),
                        dockEdge = if (shellImeOpen) dockEdgeBeforeIme else activeDockFootprint,
                        onStatusInk = onUpdatesStatusInk.takeIf { feedOwnsStatus },
                        readStories = {
                            val bound = repository.boundToCurrentAccount()
                            val ticket = storyReads.beginRead()
                            val result = bound.liveUpdatesStories()
                            currentCoroutineContext().ensureActive()
                            if (ticket != null && storyReads.isCurrent(ticket) && storyReading &&
                                bound.viewerId == viewerId && bound.attachmentSessionKey() == storyFeedEpoch) {
                                result.onSuccess { stories = it }
                                result
                            } else Result.failure(IllegalStateException("Stories changed; refresh."))
                        },
                        openStory = ::openStoryGroup,
                        addStory = { openStoryComposer() },
                        openHistoryStory = ::openHistoryStory,
                        returningHistory = historyReturn,
                        consumeHistoryReturn = { historyReturn = null },
                    )
                } else AnimatedContent(
                    targetState = tab,
                    transitionSpec = {
                        if (stillNavigation) {
                            androidx.compose.animation.EnterTransition.None togetherWith androidx.compose.animation.ExitTransition.None
                        } else {
                            val dir = if (targetState.ordinal > initialState.ordinal) 1 else -1
                            val span = if (gentleNavigation) 70 else 34
                            (slideInHorizontally(tween(170)) { dir * it / span } + fadeIn(tween(145))) togetherWith
                                (slideOutHorizontally(tween(145)) { -dir * it / span } + fadeOut(tween(115)))
                        }
                    },
                    label = "mirrorTabSlide",
                ) { current ->
                when (current) {
                    MirrorTab.Chats -> {
                        MirrorHome(
                            conversations = activeConversations.map { it.toRow(presence, viewerId) },
                            dockFootprint = activeDockFootprint,
                            searchFocusGate = inboxSearchFocus,
                            searchOwnsForeground = !roomCoversShell && !contactCoversRoutes && tab == MirrorTab.Chats &&
                                openRoom == null && !callsOpen && !updatesOpen,
                            firstLoad = inboxReview.availability == MirrorHomeInboxReview.Availability.Awaiting ||
                                (inboxReview.waitingForProjection && activeConversations.isEmpty()),
                            inboxUnavailable = inboxReview.availability == MirrorHomeInboxReview.Availability.Unavailable,
                            retryPending = inboxReview.retryPending,
                            retryConversations = {
                                val account = repository.boundToCurrentAccount()
                                if (lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                                    ownsHomeInbox(account, inboxEpoch) && !inboxReview.retryPending) {
                                    homeRetryScope.launch { inboxReview.read(account, { ownsHomeInbox(account, inboxEpoch) },
                                        { projectedHomeRows() }, explicit = true) }
                                }
                            },
                            stories = cards,
                            folders = folders,
                            viewerName = viewerName.orEmpty(),
                            searching = searching,
                            searchQuery = searchQuery,
                            onSearchQuery = { searchQuery = it },
                            onCloseSearch = {
                                searching = false
                                searchQuery = ""
                            },
                            onOpenSearch = { searching = true },
                            onPhotoStory = { openStoryComposer(photo = true) },
                            pendingRequests = incomingSparks,
                            onKebab = { kebabOpen = true },
                            // R72 - server message search rides the same repository
                            repository = repository,
                            // R76 - hits anchor the room at the message (web jumpToMessage)
                            onOpenConversationId = { conversationId, jumpId ->
                                openById(conversationId, jumpId, fromInboxSearch = true)
                            },
                            filter = filter,
                            onFilter = {
                                filter = it
                                // R72 - persist the choice so Settings shows the live value
                                session.setChatsListFilter(
                                    when (it) {
                                        MirrorFilter.Unread -> "unread"
                                        MirrorFilter.Groups -> "groups"
                                        else -> "all"
                                    },
                                )
                            },
                            activeFolderId = activeFolderId,
                            onFolder = { activeFolderId = it },
                            onStory = ::openStoryCard,
                            onAddStory = if (storyComposeEpoch != null && readingEnabled) { { openStoryComposer() } } else null,
                            onOpenConversation = { row -> openById(row.id, fromInboxSearch = searching) },
                            onRowOptions = { row -> conversations.firstOrNull { it.id == row.id }?.let { rowOptions = it } },
                            typingIds = typers.map { it.conversationId }.toSet(),
                        )
                    }
                    MirrorTab.Hub -> {
                        MirrorNotifications(repository,viewerId.orEmpty(),conversations,inboxReview.lastRefreshSucceeded,
                            retryInbox={inboxRetry++},onOpenRoom={openById(it)},onOpenProfile={userPageFor=it},
                            dockFootprint = activeDockFootprint)
                    }
                    MirrorTab.Contacts -> {
                        MirrorContacts(
                            repository = repository,
                            // While the dock is hidden by the first IME frames, let the
                            // growing keyboard replace (not suddenly free) its edge.
                            dockFootprint = if (shellImeOpen) dockEdgeBeforeIme else activeDockFootprint,
                            viewerId = viewerId.orEmpty(),
                            onOpenConversation = { openById(it) },
                            onOpenProfile = { userPageFor = it },
                            canPresentExploreProfile = ::canPresentExploreProfile,
                            canPresentGlobalChat = ::canPresentGlobalChat,
                            onOpenExploreProfile = { peer ->
                                // A signed result verifies this peer, not permission to navigate
                                // after the Contacts visit has been covered or left.
                                if (canPresentExploreProfile()) userPageFor = peer
                            },
                            onGoProfile = { tab = MirrorTab.Profile },
                            onNewGroup = { groupOpen = true },
                            onAdd = { newChatOpen = true },
                        )
                    }
                    MirrorTab.Profile -> {
                        if ((app.pulse.android.OfflineDemoMode.enabled && !app.pulse.android.BuildConfig.PULSE_REFERENCE_QA)) {
                            androidx.compose.runtime.CompositionLocalProvider(
                                LocalMirrorProfileViewport provides MirrorProfileViewport(activeDockFootprint),
                            ) {
                                app.pulse.android.OfflineDemoMode.LocalProfile(
                                    active = readingEnabled && !settingsOpen && !profileEditOpen && !profileSavedOpen &&
                                        !callsOpen && !channelsOpen && !composerOpen && viewingStory == null && userPageFor == null &&
                                        !kebabOpen && !newChatOpen && !groupOpen,
                                    openSettings = { settingsOpen = true },
                                    leaveDemo = session::signOutCurrent,
                                    editRequested = offlineProfileEditRequested,
                                    onEditRequestConsumed = { offlineProfileEditRequested = false },
                                )
                            }
                        } else
                        androidx.compose.runtime.key(viewerId, repository.attachmentSessionKey(), profileRefresh) {
                            val profileRepository = remember(repository, viewerId, repository.attachmentSessionKey()) { repository.boundToCurrentAccount() }
                            MirrorProfile(
                                viewerId = viewerId.orEmpty(),
                                dockFootprint = activeDockFootprint,
                                repository = profileRepository,
                                onSignOut = session::signOutCurrent,
                                onOpenHub = { tab = MirrorTab.Hub },
                                onOpenSettings = { settingsOpen = true },
                                onOpenSaved = { profileSavedOpen = true },
                                onEditProfile = { profileEditOpen = true },
                                showStoryCircles = !settingsOpen,
                            )
                        }
                    }
                }
                }

                // R66 - zinc-900 sub-pages over the scene (web calls/channels pages)
                if (callsOpen) {
                    MirrorCallsPage(
                        repository = repository,
                        dockFootprint = activeDockFootprint,
                        onOpenConversation = {
                            callsOpen = false
                            openById(it)
                        },
                        onClose = { callsOpen = false },
                    )
                }
                if (channelsOpen) {
                    MirrorChannelsPage(
                        repository = repository,
                        onOpenConversation = {
                            channelsOpen = false
                            openById(it)
                        },
                        onClose = { channelsOpen = false },
                    )
                }

                if (activeDockFootprint != null) MirrorDock(
                    activeTab = tab,
                    unread = activeConversations.sumOf { it.badgeUnreadCount },
                    callsSelected = callsOpen,
                    updatesSelected = updatesOpen,
                    onTab = {
                        roomOpenRequest = null
                        tab = it
                        callsOpen = false
                        updatesOpen = false
                        channelsOpen = false
                        archivedOpen = false
                        mentionsOpen = false
                    },
                    onCalls = { updatesOpen = false; channelsOpen = false; archivedOpen = false; mentionsOpen = false; callsOpen = true },
                    onUpdates = { callsOpen = false; channelsOpen = false; archivedOpen = false; mentionsOpen = false; updatesOpen = true },
                    modifier = Modifier.align(Alignment.BottomCenter)
                        .onSizeChanged(observeDockSize)
                        .windowInsetsPadding(navSafeBars.only(WindowInsetsSides.Horizontal)),
                )

                // R69 - the web mini chat window floats over everything
                pipFor?.let { pipConvo ->
                    // The real keyboard/dock occlusion is taken once from the
                    // current viewport, not guessed by a fixed bottom spacer.
                    BoxWithConstraints(Modifier.matchParentSize().shellDestinationViewport(activeDockFootprint)) {
                        val bottomGap = minOf(authoredChromeDp(12f), (maxHeight - 96.dp).coerceAtLeast(0.dp))
                        MirrorPipChat(
                        convo = pipConvo,
                        repository = repository,
                        viewerId = viewerId.orEmpty(),
                        onOpen = {
                            pipFor = null
                            openById(pipConvo.id)
                        },
                        onClose = { if (pipFor?.id == pipConvo.id) pipFor = null },
                        modifier = Modifier
                            .align(Alignment.BottomStart)
                            .padding(start = authoredChromeDp(12f), bottom = bottomGap),
                        )
                    }
                }


                if (kebabOpen) {
                    MirrorKebabMenu(
                        archivedCount = archivedConversations.size,
                        selfOpen = conversations.any { it.isSelf },
                        mentionCount = mentionCount,
                        channelCount = activeConversations.count { it.isChannel },
                        archivedUnread = archivedConversations.sumOf { it.badgeUnreadCount },
                        onNotifications = { callsOpen = false; updatesOpen = false; tab = MirrorTab.Hub },
                        pendingRequests = incomingSparks,
                        onSearch = {
                            // R75 - kebab Search opens the SPOTLIGHT palette (the web
                            // shell overflow "Search" action opens Spotlight too); the
                            // in-tab search mode stays on the header search icon.
                            spotlightOpen = true
                        },
                        onNewChat = { newChatOpen = true },
                        onNewGroup = { groupOpen = true },
                        onJoinCode = { joinOpen = true },
                        // web kebab Contacts -> '#/contacts' (the contacts TAB)
                        onContacts = { tab = MirrorTab.Contacts },
                        onCalls = { updatesOpen = false; callsOpen = true },
                        onArchived = { archivedOpen = true },
                        onNoteToSelf = { viewerId?.let { openPersonalChat(it) } },
                        onMentions = { mentionsOpen = true },
                        onChannels = { channelsOpen = true },
                        onFolders = { foldersOpen = true },
                        // web kebab Saved opens the saved-messages library
                        onSaved = { profileSavedOpen = true },
                        // web openMyStatus: open the viewer when the viewer has
                        // an active story, otherwise the composer (You card parity)
                        onStories = {
                            val mine = stories.firstOrNull { it.mine }
                            if (mine != null) openStoryGroup(mine) else openStoryComposer()
                        },
                        // R71 - Settings + Appearance open the REAL settings screen
                        onSettings = { settingsOpen = true },
                        onAppearance = { settingsOpen = true },
                        onDismiss = { kebabOpen = false },
                    )
                }
                if (newChatOpen) {
                    MirrorNewChatSheet(
                        repository = repository,
                        onDismiss = { newChatOpen = false },
                        onOpened = { convoId ->
                            newChatOpen = false
                            openById(convoId)
                        },
                    )
                }
                if (composerOpen && (app.pulse.android.OfflineDemoMode.enabled && !app.pulse.android.BuildConfig.PULSE_REFERENCE_QA)) {
                    app.pulse.android.OfflineDemoMode.LocalStories { composerOpen = false }
                } else if (composerOpen) {
                    MirrorStoryComposer(
                        repository = repository,
                        photoFirst = startPhotoStory,
                        onDismiss = { composerOpen = false },
                        onPosted = {
                            composerOpen = false
                            val ticket = storyReads.beginRead()
                            val account = repository.boundToCurrentAccount()
                            storyScope.launch {
                                val feed = account.stories()
                                currentCoroutineContext().ensureActive()
                                if (ticket != null && storyReads.isCurrent(ticket)) feed.getOrNull()?.let { stories = it }
                            }
                        },
                    )
                }
                if (groupOpen) {
                    MirrorGroupSheet(
                        repository = repository,
                        onOpened = {
                            groupOpen = false
                            CoroutineScope(Dispatchers.IO).launch { runCatching { repository.refreshConversations() } }
                            openById(it)
                        },
                        onDismiss = { groupOpen = false },
                    )
                }
                if (joinOpen) {
                    MirrorJoinSheet(
                        repository = repository,
                        onOpened = {
                            joinOpen = false
                            CoroutineScope(Dispatchers.IO).launch { runCatching { repository.refreshConversations() } }
                            openById(it)
                        },
                        onDismiss = { joinOpen = false },
                    )
                }
                if (archivedOpen) {
                    // R92 - the web kebab Archived row opens the FULL #/chats/archived
                    // sub-page (chats-tab.tsx:1614 -> ChatsArchivedPage:2083), never a
                    // bottom sheet.
                    MirrorArchivedPage(
                        archived = archivedConversations,
                        presence = presence,
                        onOpen = {
                            archivedOpen = false
                            openById(it.id)
                        },
                        onUnarchive = { convo ->
                            CoroutineScope(Dispatchers.IO).launch {
                                repository.archive(convo.id, false)
                                runCatching { repository.refreshConversations() }
                            }
                        },
                        onClose = { archivedOpen = false },
                    )
                }
                if (mentionsOpen) {
                    // R92 - the web kebab Mentions row opens the FULL #/mentions
                    // sub-page (chats-tab.tsx:1642 -> MentionsPage:2113) with the real
                    // GET /api/mentions feed.
                    MirrorMentionsPage(
                        repository = repository,
                        onOpenConv = { conversationId, messageId ->
                            mentionsOpen = false
                            openById(conversationId, messageId)
                        },
                        onClose = { mentionsOpen = false },
                    )
                }
                if (foldersOpen) {
                    MirrorFoldersSheet(
                        repository = repository,
                        conversations = conversations,
                        activeFolderId = activeFolderId,
                        onPick = {
                            activeFolderId = it
                            foldersOpen = false
                            tab = MirrorTab.Chats
                        },
                        onChanged = {
                            // the rail rides its 5s refresh; nudge the list once for snappiness
                            CoroutineScope(Dispatchers.IO).launch { runCatching { repository.refreshConversations() } }
                        },
                        onDismiss = { foldersOpen = false },
                    )
                }
                if (rowOptions != null) {
                    val convo = rowOptions!!
                    MirrorRowOptionsSheet(
                        conversationId = convo.id,
                        title = convo.title,
                        pinned = convo.isPinned,
                        archived = convo.isArchived,
                        manualUnread = convo.myManualUnread,
                        muted = convo.isMuted,
                        repository = repository,
                        onChanged = {
                            CoroutineScope(Dispatchers.IO).launch { runCatching { repository.refreshConversations() } }
                        },
                        onDismiss = { rowOptions = null },
                    )
                }
            }
        }

        } // Base tab / story shell, still composed under the room.

        // Keep the room composed for the short exit and preserve tab scroll.
        // The visible layer is opaque; do not expose both routes to TalkBack.
        LaunchedEffect(openRoom, retiredRoom) {
            openRoom?.takeUnless { it.id == retiredRoom }?.let { roomShown = it }
        }
        AnimatedVisibility(
            modifier = coveredRouteSemantics,
            visible = roomCoversShell,
            enter = if (stillNavigation) androidx.compose.animation.EnterTransition.None
                else slideInVertically(tween(185, easing = FastOutSlowInEasing)) { it / if (gentleNavigation) 100 else 45 } + fadeIn(tween(150)),
            exit = if (stillNavigation) androidx.compose.animation.ExitTransition.None
                else slideOutVertically(tween(145)) { it / if (gentleNavigation) 100 else 45 } + fadeOut(tween(115)),
        ) {
            roomShown?.takeUnless { it.id == retiredRoom }?.let { shown ->
                val convo = conversations.firstOrNull { it.id == shown.id } ?: shown
                val roomTypers = typers
                    .filter { it.conversationId == convo.id }
                    .map { it.userName }
                val roomJump = pendingJump?.forRoom(convo.id, openRoom?.id)
                androidx.compose.runtime.key(viewerId, convo.id, repository.attachmentSessionKey(), roomVisitSequence) {
                    MirrorRoomScaffold(
                        convo = convo,
                        readingEnabled = readingEnabled && openRoom?.id == convo.id && closingRoomId != convo.id &&
                            roomOpenRequest == null && viewingStory == null &&
                            roomInfoFor == null && managerFor == null && userPageFor == null &&
                            !settingsOpen && !profileEditOpen && !profileSavedOpen && !callsOpen && !spotlightOpen,
                        accountRouter = repository,
                        visualThemePreview = comparison?.takeIf { it.room == convo.id }?.let {
                            MirrorRoomThemePreview(it.draft.value, themeReveal)
                        },
                        viewerId = viewerId.orEmpty(),
                        typers = roomTypers,
                        pipActive = pipFor?.id == convo.id,
                        onTogglePip = { pipFor = if (pipFor?.id == convo.id) null else convo },
                        onClose = { pendingJump = null; openRoom = null },
                        onRoomInfo = { roomInfoFor = convo },
                        onManageSavedSends = {
                            if (openRoom?.id == convo.id && !settingsOpen && closingRoomId != convo.id) {
                                recoveryFromChat = true; settingsOpen = true
                            }
                        },
                        onManageGroup = { managerFor = convo },
                        onStartCall = onStartCall,
                        onOpenLiveRoom = onOpenLiveRoom,
                        reducedMotion = reducedMotion,
                        jumpMessageId = roomJump?.messageId,
                        jumpRequestId = roomJump?.deliveryId,
                        onJumpConsumed = {
                            if (pendingJump == roomJump && openRoom?.id == convo.id) pendingJump = null
                        },
                        onReadingAnchorChanged = { id ->
                            if (openRoom?.id == convo.id && closingRoomId != convo.id && roomOpenRequest == null &&
                                readingEnabled && viewerId == repository.viewerId &&
                                sparkEpoch == repository.attachmentSessionKey())
                                roomViewportAnchor = id?.let { MirrorRoomJump(convo.id, it) }
                        },
                        // R77 - search-hit jump: re-anchors THIS room through the
                        // proven open-request pipeline (same path as reminders).
                        onJumpToMessage = { messageId -> openById(convo.id, messageId) },
                        onOpenReminder = { target ->
                            if (repository.viewerId == viewerId && openRoom?.id == convo.id) {
                                openById(target.conversationId, target.messageId)
                            }
                        },
                    )
                }
            }
        }

        if (displayedRoomInfo != null) {
            val convo = displayedRoomInfo
            androidx.compose.runtime.key(viewerId, convo.id, repository.attachmentSessionKey()) {
                val infoRepository = remember(repository, viewerId, convo.id, repository.attachmentSessionKey()) { repository.boundToCurrentAccount() }
                val infoScope = androidx.compose.runtime.rememberCoroutineScope()
                val compareOwner = viewerId
                val compareEpoch = repository.attachmentSessionKey()
                val inspectingThisRoom = comparison?.room == convo.id
                // Keep the original editor mounted so its reviewed choice and
                // scroll state survive Back. An unplaced page cannot receive input.
                Layout(content = {
                    Box(Modifier.fillMaxSize()) {
                        MirrorRoomInfoPage(
                            conversationId = convo.id,
                            viewerId = viewerId.orEmpty(),
                            viewerName = viewerName.orEmpty(),
                            repository = infoRepository,
                            presence = presence,
                            onChanged = {
                                infoScope.launch {
                                    try {
                                        withContext(Dispatchers.IO) { infoRepository.refreshConversations() }
                                    } catch (cancelled: CancellationException) {
                                        throw cancelled
                                    } catch (_: Exception) {
                                        // The confirmed mutation is independent of this refresh.
                                    }
                                }
                            },
                            onDismiss = { roomInfoFor = null },
                            onLeft = { closeDepartedRoom(convo.id, announceRetirement = !convo.isGroupish && !convo.isSelf) },
                            onOpenBookmarks = {
                                savedRoomFilter = convo.id
                                profileSavedOpen = true
                            },
                            onPhotoPolicy = session::setChatPhotoDownload,
                            photoPolicyFailed = session.photoDownloadSaveFailed.collectAsStateWithLifecycle().value,
                            onOpenManager = { managerFor = roomInfoFor; roomInfoFor = null },
                            onOpenUser = { roomInfoFor = null; userPageFor = it },
                            onCompareTheme = if (compareOwner != null && compareEpoch != null &&
                                canCompareRoomTheme(convo.id, compareOwner, compareEpoch)) {
                                { draft ->
                                    if (draft.canSave() && latestComparisonScope(convo.id, compareOwner, compareEpoch)) {
                                        comparisonFocus.clearFocus(force = true)
                                        themeComparison = MirrorThemeComparison(convo.id, compareOwner, compareEpoch, draft)
                                    }
                                }
                            } else null,
                        )
                    }
                }) { children, constraints ->
                    val page = children.single().measure(constraints)
                    layout(page.width, page.height) {
                        if (!inspectingThisRoom) page.placeRelative(0, 0)
                    }
                }
            }
        }
        if (managerFor != null) {
            val convo = managerFor!!
            androidx.compose.runtime.key(viewerId, convo.id) {
                val managerRepository = remember(repository, viewerId, convo.id) { repository.boundToCurrentAccount() }
                val managerScope = androidx.compose.runtime.rememberCoroutineScope()
                MirrorGroupManagerSheet(
                    conversationId = convo.id,
                    viewerId = viewerId.orEmpty(),
                    viewerName = viewerName.orEmpty(),
                    repository = managerRepository,
                    presence = presence,
                    onChanged = {
                        managerScope.launch {
                            try {
                                withContext(Dispatchers.IO) { managerRepository.refreshConversations() }
                            } catch (cancelled: CancellationException) {
                                throw cancelled
                            } catch (_: Exception) {
                                // Repository reconciliation remains independent.
                            }
                        }
                    },
                    onDismiss = { managerFor = null },
                    onLeft = { closeDepartedRoom(convo.id) },
                    onOpenUser = { managerFor = null; userPageFor = it },
                )
            }
        }
        // R72 - the web #/user/:id full-screen profile page (topmost overlay)
        if (userPageFor != null) {
            MirrorUserPage(
                userId = userPageFor!!,
                viewerId = viewerId.orEmpty(),
                repository = repository,
                presence = presence,
                onDismiss = { userPageFor = null },
                onOpenConversation = { conversationId ->
                    userPageFor = null
                    openById(conversationId)
                },
            )
        }
        // R71 - the web SettingsScreen overlay (root + 9 sections)
        if (settingsOpen) {
            MirrorSettingsScreen(
                openRecovery = recoveryFromChat,
                repository = repository,
                session = session,
                viewerId = viewerId.orEmpty(),
                onEditProfile = {
                    settingsOpen = false
                    if ((app.pulse.android.OfflineDemoMode.enabled && !app.pulse.android.BuildConfig.PULSE_REFERENCE_QA)) {
                        tab = MirrorTab.Profile
                        offlineProfileEditRequested = true
                    } else {
                        profileEditOpen = true
                    }
                },
                onOpenHub = {
                    settingsOpen = false
                    tab = MirrorTab.Hub
                },
                onClose = { settingsOpen = false },
            )
        }
        // R71 - the web Edit profile sub-page (real PATCH /api/users/:id)
        if (profileEditOpen) {
            androidx.compose.runtime.key(viewerId, repository.attachmentSessionKey()) {
                val profileRepository = remember(repository, viewerId, repository.attachmentSessionKey()) { repository.boundToCurrentAccount() }
                val profileSession = remember(profileRepository) { profileRepository.attachmentSessionKey() }
                MirrorEditProfilePage(
                    repository = profileRepository,
                    viewerId = viewerId.orEmpty(),
                    onProfileConfirmed = { confirmed, patch ->
                        session.adoptProfileMetadata(confirmed.id, profileSession,
                            confirmed.name.takeIf { patch.name != null }, confirmed.color.takeIf { patch.color != null })
                    },
                    onSaved = { profileRefresh++; profileEditOpen = false },
                    onDismiss = { profileRefresh++; profileEditOpen = false },
                )
            }
        }
        // R71 - the saved-messages library drawer (profile kebab + kebab row)
        if (profileSavedOpen) {
            MirrorSavedSheet(
                repository = repository,
                viewerId = viewerId.orEmpty(),
                conversationFilter = savedRoomFilter,
                onOpenConversation = { conversationId, messageId ->
                    profileSavedOpen = false
                    savedRoomFilter = null
                    roomInfoFor = null
                    openById(conversationId, messageId)
                },
                onDismiss = { profileSavedOpen = false; savedRoomFilter = null },
            )
        }

        // R75 - the Spotlight search palette, TOPMOST (web main-shell z-90,
        // above everything incl. the dock); People rows open real DMs.
        if (spotlightOpen) {
            MirrorSpotlightOverlay(
                conversations = conversations,
                viewerId = viewerId.orEmpty(),
                repository = repository,
                onOpenConversation = { conversationId ->
                    spotlightOpen = false
                    openById(conversationId)
                },
                // R76 - web message rows anchor the room at the hit
                // (spotlight.tsx:396 onOpenConversation(convId, null, hit.id))
                onOpenMessage = { conversationId, messageId ->
                    spotlightOpen = false
                    openById(conversationId, messageId)
                },
                onOpenDm = { userId ->
                    spotlightOpen = false
                    openPersonalChat(userId)
                },
                onNewChat = {
                    spotlightOpen = false
                    newChatOpen = true
                },
                onCheckInToHub = { tab = MirrorTab.Hub },
                darkResolved = darkResolved,
                onToggleTheme = {
                    session.setDarkOverride(if (darkResolved) "light" else "dark")
                },
                onDismiss = { spotlightOpen = false },
            )
        }
        if (roomOpenRequest != null) {
            Text("Opening chat…", color = MirrorArt.TextSoft, fontSize = 13.sp,
                modifier = Modifier.align(Alignment.TopCenter).statusBarsPadding().padding(12.dp)
                    .background(MirrorArt.BubbleIn, RoundedCornerShape(12.dp)).padding(12.dp))
        }
    }
    }
}

/**
 * One elliptical radial glow with CSS-exact stops: translate to the glow
 * center, scale a unit radial circle to (rx, ry), fade to transparent at
 * [fadeStop] (the web gradient's percentage radius).
 */
internal fun DrawScope.sceneGlow(
    core: Color,
    cx: Float,
    cy: Float,
    rx: Float,
    ry: Float,
    fadeStop: Float,
    alpha: Float = 1f,
) {
    if (rx <= 0f || ry <= 0f) return
    withTransform({
        translate(cx, cy)
        scale(scaleX = rx, scaleY = ry)
    }) {
        drawCircle(
            brush = Brush.radialGradient(
                *arrayOf(
                    0f to core.copy(alpha = core.alpha * alpha),
                    fadeStop to core.copy(alpha = 0f),
                    1f to Color.Transparent,
                ),
                center = Offset.Zero,
                radius = 1f,
            ),
            radius = 1f,
            center = Offset.Zero,
        )
    }
}

/** Room scaffold: title/avatar live from the conversation, messages from the cache. */
@Composable
private fun MirrorRoomScaffold(
    convo: Conversation,
    readingEnabled: Boolean,
    accountRouter: PulseRepository,
    visualThemePreview: MirrorRoomThemePreview? = null,
    viewerId: String,
    typers: List<String>,
    pipActive: Boolean,
    onTogglePip: () -> Unit,
    onClose: () -> Unit,
    onRoomInfo: () -> Unit,
    onManageSavedSends: () -> Unit,
    onManageGroup: () -> Unit,
    onStartCall: ((Conversation, video: Boolean) -> Unit)?,
    onOpenLiveRoom: (String, app.pulse.feature.voice.VoiceRoomsEngine.RoomKind) -> Unit,
    /** R74 - web prefs.reducedMotion gate for the full-screen effects layer. */
    reducedMotion: Boolean = false,
    /** R76 - web jumpToMessage: open anchored at one message. */
    jumpMessageId: String? = null,
    jumpRequestId: String? = null,
    /** R77 - search-hit jump (web room-search tap-to-hit): re-anchor this room. */
    onJumpToMessage: (String) -> Unit = {},
    onOpenReminder: (MirrorReminderTarget) -> Unit,
    onJumpConsumed: () -> Unit = {},
    onReadingAnchorChanged: (String?) -> Unit = {},
) {
    val repository = remember(accountRouter, viewerId, convo.id, accountRouter.attachmentSessionKey()) { accountRouter.boundToCurrentAccount() }
    // R77 - web chat-room.tsx:1412: the unread-divider anchor is the pre-open
    // first-unread id, FROZEN for the whole visit - a mid-visit summary refresh
    // (unread count dropping to 0 as reads land) must not move or drop it.
    val unreadAnchorAtOpen = remember(convo.id, viewerId) { convo.firstUnreadMessageId }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val context = androidx.compose.ui.platform.LocalContext.current
    val visible by androidx.compose.runtime.rememberUpdatedState(readingEnabled)
    val messages by repository.observeRiverMessages(convo.id).collectAsStateWithLifecycle(initialValue = emptyList<Message>())
    var phrases by remember { mutableStateOf<List<QuickPhrase>>(emptyList()) }
    var muted by remember { mutableStateOf(convo.isMuted) }
    var timerReview by remember(repository, convo.id, viewerId) {
        mutableStateOf<app.pulse.domain.model.RoomTimerReview?>(null)
    }
    var settingsBusy by remember { mutableStateOf(false) }
    var settingsRevision by remember { mutableStateOf(0L) }
    var settingsReadTicket by remember { mutableStateOf(0L) }
    // Covering/reopening the room can include a privacy mutation in room info.
    // Do not drop protection until a fresh owned detail confirms both flags off.
    var screenPrivacy by remember(repository, convo.id, readingEnabled) { mutableStateOf<Boolean?>(null) }
    val personalPrivacy by androidx.compose.runtime.key(repository, convo.id, repository.attachmentSessionKey()) {
        remember { repository.observePersonalScreenPrivacy(convo.id) }.collectAsStateWithLifecycle(
            initialValue = app.pulse.domain.model.PersonalScreenPrivacy())
    }
    val windowFocused = androidx.compose.ui.platform.LocalWindowInfo.current.isWindowFocused
    var phraseBusy by remember { mutableStateOf(false) }
    var phraseRevision by remember { mutableStateOf(0L) }
    var typingJob by remember { mutableStateOf<kotlinx.coroutines.Job?>(null) }

    fun notice(message: String) {
        if (visible) android.widget.Toast.makeText(context, message, android.widget.Toast.LENGTH_LONG).show()
    }

    suspend fun refreshSettings() {
        val revision = settingsRevision
        val readTicket = ++settingsReadTicket
        val epoch = repository.attachmentSessionKey() ?: return
        if (repository.viewerId != viewerId) return
        fun currentRead() = visible && settingsRevision == revision && settingsReadTicket == readTicket &&
            !settingsBusy && repository.viewerId == viewerId && repository.attachmentSessionKey() == epoch
        try {
            val meta = withContext(Dispatchers.IO) { repository.groupMeta(convo.id).getOrThrow() }
            currentCoroutineContext().ensureActive()
            if (currentRead()) {
                timerReview = meta.roomTimerReview
                screenPrivacy = meta.screenPrivacy
            }
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            currentCoroutineContext().ensureActive()
            // A fresh owned failure makes only the privacy verdict unknown.
            // An older off response must not disable protection while we cannot confirm.
            if (currentRead()) screenPrivacy = null
        }
    }

    fun <T> updateSetting(request: suspend () -> Result<T>, apply: (T) -> Unit, onUnconfirmed: () -> Unit = {}) {
        if (!visible || settingsBusy) return
        settingsBusy = true
        settingsRevision++ // invalidate detail fetched before this write
        scope.launch {
            try {
                val applied = withContext(Dispatchers.IO) { request().getOrThrow() }
                currentCoroutineContext().ensureActive()
                settingsRevision++
                if (visible) apply(applied)
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                settingsRevision++
                if (visible) onUnconfirmed()
                notice(error.message ?: "Couldn't confirm the change. Check room info before retrying.")
            } finally { settingsBusy = false }
            if (visible) refreshSettings()
        }
    }

    fun updatePhrase(text: String? = null, target: app.pulse.domain.model.QuickPhrase? = null,
        confirmed: () -> Unit = {}) {
        if (!visible || phraseBusy) return
        val signed = repository.boundQuickPhrases() ?: return
        val epoch = signed.attachmentSessionKey() ?: return
        phraseBusy = true
        val change = ++phraseRevision
        scope.launch {
            fun current() = visible && repository.attachmentSessionKey() == epoch && signed.attachmentSessionKey() == epoch
            try {
                withContext(Dispatchers.IO) {
                    when {
                        target != null && text != null -> signed.editPhrase(target, text).getOrThrow()
                        target != null -> signed.deleteReviewedPhrase(target).getOrThrow()
                        text != null -> signed.addPhrase(text).getOrThrow()
                        else -> Unit
                    }
                }
                currentCoroutineContext().ensureActive()
                if (current()) confirmed()
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (error: Exception) {
                if (current()) notice(error.message ?: "Couldn't confirm the quick-phrase change")
            } finally {
                if (phraseRevision == change) phraseBusy = false
            }
            if (current()) {
                val loaded = signed.phrases().getOrNull()
                if (current() && phraseRevision == change && loaded != null) phrases = loaded
            }
        }
    }

    LaunchedEffect(convo.isMuted) { muted = convo.isMuted }
    LaunchedEffect(repository, convo.id, readingEnabled) {
        if (!readingEnabled) return@LaunchedEffect
        val revision = phraseRevision
        try {
            val signed = repository.boundQuickPhrases() ?: return@LaunchedEffect
            val epoch = signed.attachmentSessionKey() ?: return@LaunchedEffect
            val loaded = withContext(Dispatchers.IO) { signed.phrases().getOrThrow() }
            currentCoroutineContext().ensureActive()
            if (visible && repository.attachmentSessionKey() == epoch && signed.attachmentSessionKey() == epoch &&
                phraseRevision == revision && !phraseBusy) phrases = loaded
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            // A failed refresh must not erase known phrases.
        }
    }

    LaunchedEffect(repository, convo.id, readingEnabled, windowFocused) {
        if (!readingEnabled || !windowFocused) return@LaunchedEffect
        while (true) {
            refreshSettings()
            kotlinx.coroutines.delay(20_000)
        }
    }

    val other = convo.members.firstOrNull { it.id != viewerId }
    val presenceEpoch=repository.attachmentSessionKey()
    val presenceLifecycle=LocalLifecycleOwner.current.lifecycle
    var peerPresence by remember(repository,convo.id,other?.id,presenceEpoch){mutableStateOf<String?>(null)}
    LaunchedEffect(repository,convo.id,other?.id,presenceEpoch,presenceLifecycle,readingEnabled){
        if(!readingEnabled){peerPresence=null;return@LaunchedEffect}
        val peer=other?.id?.takeUnless{convo.isGroupish||convo.isSelf}?:return@LaunchedEffect
        val epoch=presenceEpoch?:return@LaunchedEffect
        val account=repository.boundToCurrentAccount()
        presenceLifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
            try{
                while(repository.attachmentSessionKey()==epoch){
                    val snapshot=account.anuxeveRoomPresence(convo.id).getOrNull()
                    currentCoroutineContext().ensureActive()
                    if(repository.attachmentSessionKey()!=epoch)break
                    peerPresence=snapshot?.takeIf{it.peerId==peer}?.label()
                    kotlinx.coroutines.delay(10_000)
                }
            }finally{peerPresence=null}
        }
    }
    val subtitle = if(convo.isGroupish)convo.memberNames.filter{it.isNotBlank()}.joinToString(", ").ifBlank{"Group"}
        else peerPresence.orEmpty()

    // A different account/gateway session must not inherit a remembered
    // caption, picker callback, reply target or room-owned coroutine.
    androidx.compose.runtime.key(repository, convo.id, viewerId, repository.attachmentSessionKey()) {
        // Section 13 item 11 - the room's screen-privacy state is ALSO handed to
        // the room's content-bearing dialogs (the view-once lightbox owns a
        // separate Compose window the activity-window lease never covers).
        val roomPrivacyOn = mirrorGalleryProtectionRequired(
            confirmedEveryone = screenPrivacy,
            confirmedPersonal = personalPrivacy.on,
            writeBusy = personalPrivacy.pending,
            unconfirmed = personalPrivacy.unreadable,
        )
        MirrorRoomSecurity(enabled = roomPrivacyOn) {
            MirrorRoom(
                onOpenLiveRoom = { kind -> if (!convo.isSelf) onOpenLiveRoom(convo.id, kind) },
                readingEnabled = readingEnabled,
                visualThemePreview = visualThemePreview,
                screenPrivacyOn = roomPrivacyOn,
                title = convo.title,
                headerName = other?.name?.trim()
                    ?.takeIf{it.isNotBlank()&&!convo.isGroupish&&!convo.isSelf} ?: convo.title,
                color = convo.accentColor ?: other?.color,
                isGroup = convo.isGroupish,
                isNotebook = convo.isSelf,
                groupId = convo.id,
                subtitle = subtitle,
                typers = typers,
                messages = messages,
                viewerId = viewerId,
                viewerName = convo.members.firstOrNull { it.id == viewerId }?.name.orEmpty(),
                repository = repository,
                viewerColor = convo.members.firstOrNull { it.id == viewerId }?.color,
                memberNames = convo.members.map { it.name },
                members = convo.members,
                phrases = phrases,
                muted = muted,
                ttlSeconds = timerReview?.seconds,
                // R76 - the jump anchor flows through the scaffold into the room
                jumpMessageId = jumpMessageId,
                jumpRequestId = jumpRequestId,
                onJumpToMessage = onJumpToMessage,
                unreadAnchorId = unreadAnchorAtOpen,
                onOpenReminder = onOpenReminder,
                onJumpConsumed = onJumpConsumed,
                onReadingAnchorChanged = onReadingAnchorChanged,
                // R72 - channel truth: broadcast rooms carry the Channel pill and the
                // locked composer for non-admin viewers (web broadcastLocked parity)
                isBroadcast = convo.kind == Conversation.Kind.CHANNEL,
                avatarPath = convo.avatar,
                onBack = onClose,
                phraseBusy = phraseBusy,
                onAddPhrase = { text, confirmed -> updatePhrase(text = text, confirmed = confirmed) },
                onEditPhrase = { phrase, text, confirmed -> updatePhrase(text = text, target = phrase, confirmed = confirmed) },
                onDeletePhrase = { phrase -> updatePhrase(target = phrase) },
                onTyping = { typing ->
                    typingJob?.cancel()
                    if (!convo.isSelf) typingJob = scope.launch {
                        try {
                            repository.setTyping(convo.id, convo.members.firstOrNull { it.id == viewerId }?.name.orEmpty(), typing)
                        } catch (cancelled: CancellationException) { throw cancelled } catch (_: Exception) { /* ephemeral typing expires on the relay */ }
                    }
                },
                onCall = { video ->
                    // R64 - native calls wired through the same engines the shell uses
                    if (!convo.isSelf) onStartCall?.invoke(convo, video)
                },
                onRoomInfo = onRoomInfo,
                onManageSavedSends = onManageSavedSends,
                onManageGroup = onManageGroup,
                roomSettingsBusy = settingsBusy,
                onMuteChoice = { until ->
                    updateSetting(request = { repository.setMutedUntil(convo.id, until) }, apply = { muted = until != null })
                },
                onTtlChoice = { ttl ->
                    timerReview?.takeIf { it.seconds != ttl }?.let { reviewed ->
                        updateSetting(request = { repository.setDisappearingTtl(convo.id, ttl, reviewed) },
                            apply = { timerReview = it }, onUnconfirmed = { timerReview = null })
                    }
                },
                onUnpinMessage = { message -> repository.unpinReviewedMessage(message) },
                fetchPinned = { repository.pinnedMessages(convo.id) },
                pipActive = pipActive,
                onTogglePip = onTogglePip,
            )
        }
    }
}

/**
 * R69 - the web mini chat window (PiP): a floating compact room card that
 * lives over any tab while the kebab row keeps it open. Live messages from
 * the repository cache, send wired to the real send pipeline, expand opens
 * the room and the X closes the window (web closePipChat).
 */
@Composable
private fun MirrorPipChat(
    convo: Conversation,
    repository: PulseRepository,
    viewerId: String,
    onOpen: () -> Unit,
    onClose: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val epoch = repository.attachmentSessionKey() ?: return
    val target = remember(repository, viewerId, epoch) { repository.boundToCurrentAccount() }
    fun owns() = viewerId.isNotBlank() && target.viewerId == viewerId &&
        target.attachmentSessionKey() == epoch && repository.attachmentSessionKey() == epoch
    if (!owns()) return
    if (!convo.isGroupish && !convo.isSelf) {
        val retired by androidx.compose.runtime.key(target, convo.id, epoch) {
            remember(target, convo.id) { target.observeRetiredDm(convo.id) }
                .collectAsStateWithLifecycle(initialValue = false)
        }
        val dismiss by androidx.compose.runtime.rememberUpdatedState(onClose)
        LaunchedEffect(target, convo.id, epoch, retired) {
            if (retired && owns()) dismiss()
        }
        if (retired) return
    }
    app.pulse.ui.security.SecureWindowProtection(true)
    val messages by remember(target, convo.id) {
        target.observeRiverMessages(convo.id)
    }.collectAsStateWithLifecycle(initialValue = emptyList<Message>())
    val sendScope = androidx.compose.runtime.rememberCoroutineScope()
    var draft by remember(convo.id,viewerId,epoch) { mutableStateOf("") }
    var revision by remember(convo.id,viewerId,epoch) { mutableStateOf(0L) }
    var sending by remember(convo.id,viewerId,epoch) { mutableStateOf(false) }
    var sendError by remember(convo.id,viewerId,epoch) { mutableStateOf<String?>(null) }
    var treatmentNeedsFullRoom by remember(convo.id,viewerId,epoch) { mutableStateOf(false) }
    LaunchedEffect(convo.id,viewerId,epoch) {
        val account = repository.pushRegistrationScope()
        val canUsePlain = account != null && account.epoch == epoch && account.owner == viewerId &&
            repository.savedComposerTreatment(account, convo.id).map { it == null }.getOrDefault(false)
        if (!owns()) return@LaunchedEffect
        if (!canUsePlain) { treatmentNeedsFullRoom = true; return@LaunchedEffect }
        val captured = revision
        val local = try { target.observeDraft(convo.id).first() }
            catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { null }
        if (!owns()) return@LaunchedEffect
        if (revision == captured && local != null) draft = local
        val remote = target.refreshComposerDraft(convo.id).getOrNull()
        if (owns() && revision == captured && remote != null) draft = remote
    }
    // R72 - channel truth: the pip window cannot send into a broadcast room
    // either (the server would 403 - mirror the locked composer honestly)
    val pipLocked = convo.isGroupish &&
        convo.kind == Conversation.Kind.CHANNEL &&
        convo.members.none { it.id == viewerId && it.role == "admin" }
    Column(
        modifier
            .width(authoredChromeDp(272f))
            .heightIn(max = authoredChromeDp(336f))
            .clip(RoundedCornerShape(18.dp))
            .background(BotanicalChrome.sheet)
            .border(1.dp, BotanicalChrome.border, RoundedCornerShape(18.dp)),
    ) {
        Row(
            Modifier
                .fillMaxWidth()
                .background(BotanicalChrome.panel)
                .padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(4f)),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                convo.title,
                color = MirrorArt.Text,
                fontSize = authoredChromeSp(12.5f), lineHeight = authoredChromeSp(16f), softWrap = false,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            Text(
                "Expand",
                color = BotanicalChrome.accent,
                fontSize = authoredChromeSp(11f), lineHeight = authoredChromeSp(14f), softWrap = false, maxLines = 1,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                    .clip(RoundedCornerShape(authoredChromeDp(8f)))
                    .clickable(onClick = onOpen)
                    .wrapContentHeight(Alignment.CenterVertically)
                    .padding(horizontal = authoredChromeDp(6f)),
            )
            Text(
                "Close",
                color = MirrorArt.Faint,
                fontSize = authoredChromeSp(11f), lineHeight = authoredChromeSp(14f), softWrap = false, maxLines = 1,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                    .clip(RoundedCornerShape(authoredChromeDp(8f)))
                    .clickable(onClick = onClose)
                    .wrapContentHeight(Alignment.CenterVertically)
                    .padding(horizontal = authoredChromeDp(6f)),
            )
        }
        LazyColumn(
            Modifier
                .fillMaxWidth()
                .weight(1f, fill = false)
                .heightIn(max = authoredChromeDp(240f)),
        ) {
            if (sendError != null) item(key = "pip-send-status") {
                Text(sendError.orEmpty(), color = MirrorArt.Dim, fontSize = 11.sp, modifier = Modifier.padding(horizontal = 10.dp))
            }
            items(messages.asReversed().asSequence().mapNotNull { message ->
                message.miniChatPreview(convo.id)?.let { message to it }
            }.take(10).toList().asReversed()) { (message, line) ->
                Column(Modifier.padding(horizontal = 12.dp, vertical = 4.dp)) {
                    if (convo.isGroupish && message.authorName.isNotBlank()) {
                        Text(
                            // Section-5 anonymity audit: glance cards obey the anon mask.
                            message.displayAuthorName,
                            color = BotanicalChrome.accent,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                    Text(
                        line,
                        color = if (message.authorId == viewerId) MirrorArt.TextSoft else MirrorArt.Text,
                        fontSize = 12.sp,
                        lineHeight = 16.sp,
                        maxLines = 3,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
        Row(
            Modifier
                .fillMaxWidth()
                .padding(horizontal = 10.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp),
        ) {
            if (pipLocked) {
                Row(
                    Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(MirrorArt.White7)
                        .padding(horizontal = 10.dp, vertical = 10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                ) {
                    MirrorLucideIcon("LLock", tint = MirrorArt.Accent2, modifier = Modifier.size(14.dp))
                    Text("Only admins can post", color = MirrorArt.Dim, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                }
            } else if (treatmentNeedsFullRoom) {
                Text("Open full chat to review the saved draft", color = MirrorArt.Accent2, fontSize = 12.sp,
                    modifier = Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp))
                        .clickable { if (owns()) onOpen() }
                        .padding(vertical = 13.dp, horizontal = 8.dp))
            } else {
            BasicTextField(
                value = draft,
                onValueChange = { if (owns()) { draft = it; revision++; target.stageDraft(convo.id,it) } },
                singleLine = true,
                textStyle = TextStyle(color = MirrorArt.Text, fontSize = 12.sp),
                cursorBrush = SolidColor(MirrorArt.Accent2),
                modifier = Modifier
                    .weight(1f)
                    .clip(RoundedCornerShape(12.dp))
                    .background(MirrorArt.White7)
                    .padding(horizontal = 10.dp, vertical = 8.dp),
                decorationBox = { inner ->
                    if (draft.isBlank()) {
                        Text("Type here", color = MirrorArt.Faint, fontSize = 12.sp)
                    }
                    inner()
                },
            )
            Text(
                "Send",
                color = if (draft.isNotBlank()) MirrorArt.Accent2 else MirrorArt.Faint,
                fontSize = authoredChromeSp(12f), lineHeight = authoredChromeSp(16f), softWrap = false, maxLines = 1,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                    .clip(RoundedCornerShape(authoredChromeDp(10f)))
                    .clickable(enabled = draft.isNotBlank() && !sending) {
                        if (!owns()) return@clickable
                        val text = draft.trim()
                        val captured = revision
                        val token = target.captureDraftToken(convo.id) ?: run {
                            sendError = "The chat session needs to be reopened. Nothing was sent."
                            return@clickable
                        }
                        sending = true
                        sendScope.launch {
                            try {
                                val result = target.sendMessage(convo.id,text,draftToken=token)
                                if (!owns()) return@launch
                                result.onSuccess { if (revision == captured) draft = ""; sendError = null }
                                    .onFailure {
                                        if (it.message?.startsWith("Review the saved interactive draft") == true) {
                                            treatmentNeedsFullRoom = true
                                            sendError = null
                                        } else sendError = it.message ?: "Message was not confirmed. Your text is retained."
                                    }
                            } finally { sending = false }
                        }
                    }
                    .padding(horizontal = 8.dp, vertical = 6.dp),
            )
            }
        }
    }
}

private fun Conversation.toRow(presence: Set<String>, viewerId: String?): ConversationRow {
    val other = members.firstOrNull { it.id != viewerId }
    val prefix = when {
        lastMessageMine -> "You: "
        isGroupish && lastMessageAuthorName != null -> "$lastMessageAuthorName: "
        else -> ""
    }
    val basePreview = lastMessagePreview ?: "No messages yet"
    val preview = when {
        lastMessageDeleted -> "Message deleted"
        lastMessageIsImage -> "Photo"
        lastMessageIsAudio -> "Voice message"
        lastMessageIsFile -> lastMessageFileName ?: "File"
        else -> basePreview
    }
    return ConversationRow(
        id = id,
        title = title,
        color = accentColor ?: other?.color,
        isGroup = isGroupish,
        preview = preview,
        previewPrefix = prefix,
        previewDeleted = lastMessageDeleted,
        time = MirrorRowTime(lastActivityAt),
        unread = unreadCount,
        online = otherUserId != null && presence.contains(otherUserId),
        pinned = isPinned,
        muted = isMuted,
        streak = streakCount,
        // live typing rides MirrorHome's typingIds (row.copy below)
        typing = false,
        draft = myDraft?.takeIf { it.isNotBlank() },
        manualUnread = myManualUnread,
        verificationBadge = other?.verificationBadge?.takeUnless { isGroupish },
        groupPhoto = avatar?.takeIf { isGroupish && id.startsWith("g_") },
        avatarPath = if (!isGroupish && !isSelf) other?.avatar ?: avatar else null,
        avatarSubject = other?.id?.takeUnless { isGroupish || isSelf },
    )
}
