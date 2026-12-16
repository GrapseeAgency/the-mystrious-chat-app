package app.pulse.feature.chat

import app.pulse.domain.model.allowsDetachedInteractionBody
import app.pulse.domain.model.mayPrepareForward
import app.pulse.domain.model.mayCopyReviewedBody

import app.pulse.domain.model.hasWhisperlineMarker
import app.pulse.domain.model.unavailableInteraction
import app.pulse.domain.model.queuedInteractionLabel
import app.pulse.domain.model.mayPresentWhisperline


import app.pulse.domain.sync.interactionPreview
import app.pulse.domain.sync.magicGesturePreview
import app.pulse.domain.model.allowsOrdinaryRoomMotion
import app.pulse.ui.roomDeliveryInk
import app.pulse.domain.sync.visibleQuote
import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.provider.Settings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import app.pulse.ui.roomConfirmationInk
import app.pulse.ui.ownDeleteInk
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentWidth
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
// R6 - M5: the DM dead-end notice icon (web chat-room Ban).
// R1-W2I F-PI-03 - pop-out mini chat menu icon (web PictureInPicture2).
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.drawBehind
import app.pulse.ui.media.paintChatPaper
import app.pulse.ui.media.rememberRoomPaperArt
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.positionChange
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalClipboardManager
import app.pulse.ui.text.SensitiveClipboard
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.CustomAccessibilityAction
import androidx.compose.ui.semantics.customActions
import androidx.compose.ui.semantics.disabled
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.setProgress
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.repeatOnLifecycle
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.core.media.PulseMedia
import app.pulse.core.time.PulseTime
// R1-W2F - per-conversation themes (F-FX-05).
import app.pulse.domain.model.ConvTheme
import app.pulse.domain.model.CallKind
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.LinkPreviewInfo
import app.pulse.domain.model.Message
import app.pulse.domain.model.TEMP_MESSAGE_PREFIX
import app.pulse.domain.model.Topic
import app.pulse.protocol.REACTION_DEFAULT
import app.pulse.protocol.TOPIC_ICON_DEFAULT
import app.pulse.protocol.TOPIC_ICON_IDS
import app.pulse.protocol.reactionId
import app.pulse.protocol.topicIconId
import app.pulse.ui.pulseInfiniteFloat
import app.pulse.ui.EmberPalette
import app.pulse.ui.PulseAvatar
import app.pulse.ui.PulseIcons
import app.pulse.ui.PulseMotion
import app.pulse.ui.PulsePalette
import app.pulse.ui.pulseTabBackdrop
import app.pulse.ui.pulseReactionGlyph
import app.pulse.ui.pulseTopicGlyph
import coil.compose.AsyncImage
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/**
 * Chat room - the native rebuild of the web conversation surface, now on the
 * Wave 1 messaging engine ([ChatRoomViewModel]): paginated timeline with day
 * separators, tick states (queued clock, sent tick, seen double tick), the full message
 * action surface, pinned banner, room search + jump, staged media sends and
 * the honest offline strip. Threads open [ThreadScreen] via onOpenThread.
 */

// R7 item 2 - web swipe-to-reply constants (chat-room.tsx:7261-7263, 7357-7361):
// dragConstraints ±64 with elastic 0.12, threshold toward > 28 → beginReply,
// hint opacity fades in between 4 → 28 (all in web CSS px ≈ dp here).
private val REPLY_DRAG_LIMIT = 64.dp
private val REPLY_DRAG_THRESHOLD = 28.dp
private val REPLY_HINT_START = 4.dp

@OptIn(ExperimentalFoundationApi::class, ExperimentalMaterial3Api::class)
@Composable
fun ChatRoomScreen(
    conversationId: String,
    viewerId: String?,
    /** Global-search / notification jump - room scrolls + flashes on arrival. */
    jumpMessageId: String? = null,
    onBack: () -> Unit,
    /** The navigator must pass jumpMessageId into ThreadScreen (or its saved-state argument). */
    onOpenThread: (conversationId: String, rootId: String, jumpMessageId: String?) -> Unit,
    viewModel: ChatRoomViewModel = hiltViewModel(),
    // Wave 5 voice rooms (authorized shared plumbing only - the same
    // MainActivity-level trigger idiom the calls surface uses):
    /** True while this conversation has a joined voice room (header tint). */
    voiceJoined: Boolean = false,
    /** Live roster count for the "Voice · N live" pill (joined room). */
    voiceLiveCount: Int = 0,
    /** Opens the voice-rooms overlay for this conversation. */
    onOpenVoiceRoom: () -> Unit = {},
    // R2-A item 6/7/8/9 - the room-info surface (GroupInfoScreen) hosts the
    // automations/webhooks managers, the screen-security toggles and the
    // photo edit; groups/channels only (web room-info-page parity).
    onOpenRoomInfo: (String) -> Unit = {},
    // R7 item 4 - reminder jump for OTHER rooms (web REMINDER_JUMP_EVENT):
    // navigates to room/{id}?jump={messageId} so that room auto-flashes.
    onJumpToRoom: (conversationId: String, messageId: String) -> Unit = { _, _ -> },
    // R8 Task 3-c - group calls (mesh WebRTC): the room reports activation
    // (id + display title → the shell-level session's probe/banner identity)
    // and dials NEW group calls through the ONE shell session. The 1:1
    // header buttons dial the same way through onCall - one live call.
    onRoomActivated: (String, String) -> Unit = { _, _ -> },
    onStartGroupCall: (CallKind, String) -> Unit = { _, _ -> },
) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    val conversation by viewModel.conversation.collectAsStateWithLifecycle()
    val conversations by viewModel.conversations.collectAsStateWithLifecycle()
    val messages by viewModel.messages.collectAsStateWithLifecycle()
    val cachedThreadCounts by viewModel.replyCounts.collectAsStateWithLifecycle()
    val state by viewModel.state.collectAsStateWithLifecycle()
    val threadJump by viewModel.threadJump.collectAsStateWithLifecycle()
    val topics by viewModel.topics.collectAsStateWithLifecycle()
    val activeTopicId by viewModel.activeTopicId.collectAsStateWithLifecycle()
    val recording by viewModel.recording.collectAsStateWithLifecycle()
    val recordMs by viewModel.recordMs.collectAsStateWithLifecycle()
    val recordAmps by viewModel.recordAmps.collectAsStateWithLifecycle()
    val sendingVoice by viewModel.sendingVoice.collectAsStateWithLifecycle()
    val transcribingIds by viewModel.transcribingIds.collectAsStateWithLifecycle()
    // Wave 8 - prefs-driven room rendering (bubble corners, density, wallpaper)
    val prefs by viewModel.prefs.collectAsStateWithLifecycle()
    val magicOptions by app.pulse.ui.media.MagicGestureDeviceSettings.observe()
    val bubbleCorner = when (prefs.bubbleRadius) { "md" -> 14.dp; "pill" -> 26.dp; else -> 20.dp }
    val densityGap = if (prefs.density == "compact") 3.dp else 6.dp
    val channelRole by viewModel.channelRole.collectAsStateWithLifecycle()
    val safety by viewModel.safety.collectAsStateWithLifecycle()
    // R1-W2A - quick phrases (F-MS-29) + D34 verified badge state.
    val phrases by viewModel.phrases.collectAsStateWithLifecycle()
    val phrasesBusy by viewModel.phrasesBusy.collectAsStateWithLifecycle()
    val peerVerified by viewModel.peerVerified.collectAsStateWithLifecycle()
    // R1-W2F - translation (F-MD-06), location fix (F-MD-07), conv themes (F-FX-05).
    val translatingId by viewModel.translatingId.collectAsStateWithLifecycle()
    val translated by viewModel.translated.collectAsStateWithLifecycle()
    val convThemes by viewModel.convThemes.collectAsStateWithLifecycle()
    // R1-W2I - PiP pane focus (F-PI-03): drives the pop-out toggle in the room menu.
    val pipFocusedId by viewModel.pipFocusedConversationId.collectAsStateWithLifecycle()
    val pipOverlayOpen by viewModel.pipOverlayOpen.collectAsStateWithLifecycle()
    val readWindow = androidx.compose.ui.platform.LocalWindowInfo.current
    // R2-A item 5 - AI recap card state; item 8 - live group meta drives the veil.
    val recap by viewModel.recap.collectAsStateWithLifecycle()
    val recapLoading by viewModel.recapLoading.collectAsStateWithLifecycle()
    val groupMeta by viewModel.groupMeta.collectAsStateWithLifecycle()

    // R3-B item 3 - the scheduled sends flow now has a consumer (manager sheet
    // + composer chip); item 4 - the incognito arming; item 6 - task busy.
    val scheduledItems by viewModel.scheduled.collectAsStateWithLifecycle()
    val scheduledLoading by viewModel.scheduledLoading.collectAsStateWithLifecycle()
    val scheduledBusy by viewModel.scheduledBusy.collectAsStateWithLifecycle()
    val scheduledError by viewModel.scheduledError.collectAsStateWithLifecycle()
    // R6 - BE7 - upcoming-reminder count for the room-header badge.
    val remindersUpcoming by viewModel.remindersUpcoming.collectAsStateWithLifecycle()
    val anonNext by viewModel.anonNext.collectAsStateWithLifecycle()
    val taskPending by viewModel.taskPending.collectAsStateWithLifecycle()
    // R2-C item 5 - the R44 slow-mode countdown (armed by the 429 retryAfter;
    // the composer chip counts it down live and send/mic stay locked).
    val slowModeRemainingSec by viewModel.slowModeRemainingSec.collectAsStateWithLifecycle()
    val slowBlocked = slowModeRemainingSec > 0
    val personalPrivacy by viewModel.personalScreenPrivacy.collectAsStateWithLifecycle()
    val screenPrivacyOn = groupMeta?.screenPrivacy != false || personalPrivacy.on != false
    val roomTheme = convThemes[conversationId]
    val effectiveWallpaper = roomTheme?.wallpaper ?: prefs.wallpaper ?: "none"
    val quietPaper = app.pulse.ui.LocalPulseHighContrast.current
    val roomPaperArt = if (quietPaper) null else rememberRoomPaperArt(effectiveWallpaper, roomTheme?.tint)

    val context = LocalContext.current
    val haptics = app.pulse.ui.rememberGatedHaptics()
    val listScope = rememberCoroutineScope()
    val clipboard = LocalClipboardManager.current
    val listState = rememberLazyListState()
    val countLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val countPhase by countLifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val countRoots = signedThreadRootCandidates(messages, listState)
    val countFlow = remember(viewModel, conversationId, viewerId, countRoots, countPhase) {
        if (countPhase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED))
            viewModel.observeSignedThreadCounts(countRoots) else kotlinx.coroutines.flow.flowOf(emptyMap())
    }
    val signedThreadCounts by countFlow.collectAsStateWithLifecycle(initialValue = emptyMap())
    val snackbar = remember { SnackbarHostState() }
    // R5-B ITEM 1 - emoji appends re-focus the composer through this handle.
    val composerFocus = remember { FocusRequester() }

    val draftState = remember(conversationId, viewerId) { ReceiptOwnedDraft() }
    var draft by draftState
    val caption = state.staged?.caption.orEmpty()
    var actionTarget by remember { mutableStateOf<Message?>(null) }
    var forwardTarget by remember { mutableStateOf<Message?>(null) }
    var infoTarget by remember { mutableStateOf<Message?>(null) }
    var deleteTarget by remember { mutableStateOf<Message?>(null) }
    var lightboxTarget by remember { mutableStateOf<Message?>(null) }
    var oncePhoto by remember { mutableStateOf<app.pulse.domain.repository.ViewedOncePhoto?>(null) }
    LaunchedEffect(lightboxTarget?.id) {
        if (oncePhoto?.message?.id != lightboxTarget?.id) oncePhoto = null
    }
    var openingViewOnce by remember(conversationId, viewerId) { mutableStateOf(false) }
    LaunchedEffect(messages, lightboxTarget?.id) {
        val shown = lightboxTarget
        if (shown != null && messages.none { it.id == shown.id && !it.isDeleted }) lightboxTarget = null
    }
    var pinsOpen by remember { mutableStateOf(false) }
    var attachOpen by remember { mutableStateOf(false) }
    // R4-B item 2 - the attach sheet's Effects submenu state (web
    // trayEffectsOpen parity): the four chips route into the SAME outcome
    // machine as the /effects slash (PulseSlash.Outcome.Effect → sendEffect).
    var attachEffectsOpen by remember { mutableStateOf(false) }
    var reactionGallerySession by remember(conversationId, viewerId) { mutableStateOf<String?>(null) }
    var pollBuilderOpen by remember { mutableStateOf(false) }
    var searchQuery by remember { mutableStateOf("") }
    LaunchedEffect(state.searchOpen) { if (!state.searchOpen) searchQuery = "" }
    var wasEditing by remember { mutableStateOf(false) }
    var draftBeforeEdit by remember { mutableStateOf<String?>(null) }
    var scrolledFlash by remember(state.flashRevision) { mutableStateOf<String?>(null) }
    // R1-W2A - reaction picker / who-reacted / stickers / slash help /
    // schedule / quick-phrases hosts (D27, F-MS-24, F-MS-22, F-MS-29).
    var reactionPickerTarget by remember { mutableStateOf<Message?>(null) }
    var whoReactedFor by remember { mutableStateOf<Pair<Message, String>?>(null) }
    var stickerOpen by remember { mutableStateOf(false) }
    var scheduleOpen by remember(conversationId, viewerId) { mutableStateOf(false) }
    var schedulePresentation by remember(conversationId, viewerId) { mutableStateOf<java.util.UUID?>(null) }
    // R3-B item 3 - scheduled sends manager sheet.
    var scheduledOpen by remember { mutableStateOf(false) }
    var helpOpen by remember { mutableStateOf(false) }
    // R6 - M2: the quick-phrase manager now lives on the VM (viewModel.phrasesOpen)
    // so the rail's "manage" chip reaches it - the screen-local flag was a dead end.
    // R5-B ITEM 1 - composer emoji picker (draft-EDIT engine, distinct from stickers).
    // R1-W2F - location share sheet (F-MD-07) + theme picker (F-FX-05).
    var locationOpen by remember { mutableStateOf(false) }
    var locationReview by remember(viewModel, conversationId) { mutableStateOf<RoomPinReview?>(null) }
    fun openLocationReview() {
        locationReview = viewModel.captureRoomPin()
        locationOpen = locationReview != null
    }
    var themeOpen by remember { mutableStateOf(false) }
    // R2-A item 5 - the composer draft staged for the /schedule armer.
    var scheduleDraft by remember(conversationId, viewerId) { mutableStateOf<String?>(null) }
    // R2-A item 4 - the frozen pre-open read watermark (unread divider).
    var firstUnreadMessageId by remember(conversationId, activeTopicId) { mutableStateOf<String?>(null) }
    var unreadAnchorCaptured by remember(conversationId, activeTopicId) { mutableStateOf(false) }

    // Wave 6 - broadcast channel lock (role from the server detail).
    val isChannel = conversation?.kind == Conversation.Kind.CHANNEL
    LaunchedEffect(isChannel, conversationId) {
        if (isChannel) viewModel.loadComposerLock()
    }
    val composerLocked = isChannel && channelRole != "admin"
    // R6 - M5: DM dead-end (web chat-room.tsx:5035-5044 `dmBlocked` from the
    // conversation detail): a block in EITHER direction between the pair.
    // The server still 403-enforces sends - this is the honest UX notice.
    val dmBlocked = conversation?.kind == Conversation.Kind.DM && groupMeta?.dmBlocked == true
    // Wave 6 - DM safety entry: the only non-viewer member of a DM.
    val dmPeerId = conversation
        ?.takeIf { it.kind == Conversation.Kind.DM }
        ?.memberIds?.firstOrNull { it != viewerId }

    // Timeline rows (asc) with day separators, then reversed for the
    // reverseLayout list - index 0 is the newest row, the anchor for tails.
    // R2-A item 4 - an "unread" divider row is inserted at the first OTHER
    // person's message after the frozen watermark (web chat-room.tsx:1398-1424).
    val rows = remember(messages, firstUnreadMessageId, viewerId) {
        buildTimelineRows(messages, viewerId = viewerId, firstUnreadMessageId = firstUnreadMessageId)
    }
    val rowsReversed = remember(rows) { rows.asReversed() }
    // R7 item 1 - cluster rhythm (web chat-room.tsx:7275-7278: cozy head
    // mt-2.5 / non-head mt-0.5, compact mt-1 / mt-px). The list spacing drops
    // to the web's subtle non-head gap; HEAD rows (and day/unread dividers)
    // carry the difference as top padding so only clustered rows tighten.
    val clusterBaseGap = if (prefs.density == "compact") 1.dp else 2.dp
    val clusterHeadGap = densityGap - clusterBaseGap
    val lastMineId = remember(messages, viewerId) {
        messages.lastOrNull { it.authorId == viewerId && !it.isDeleted }?.id
    }

    // Wave 0 draft restore - the VM seeds from the local draft table (or the
    // server myDraft fallback) exactly once; never stomp live typing.
    val initialDraft by viewModel.initialDraft.collectAsStateWithLifecycle()
    var lastRestoredDraft by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(initialDraft) {
        val seed = initialDraft
        if (seed != null && viewModel.canRestoreDraft() && (draft.isEmpty() || draft == lastRestoredDraft) && state.editing == null) {
            draft = seed; lastRestoredDraft = seed
        }
    }

    // Keep the unsent composer separate from the edit buffer; errors retain
    // edited text, while success/cancel restores the draft that was there before.
    LaunchedEffect(state.editing) {
        val editing = state.editing
        if (editing != null) {
            if (!wasEditing) draftBeforeEdit = draft
            draft = state.editingDraft ?: editing.body
            wasEditing = true
        } else if (wasEditing) {
            draft = draftBeforeEdit.orEmpty()
            draftBeforeEdit = null
            wasEditing = false
        }
    }

    // Auto-scroll to the newest row when the tail grows (and near the tail).
    LaunchedEffect(rows.size) {
        if (rows.isNotEmpty() && listState.firstVisibleItemIndex <= 2) {
            listState.animateScrollToItem(0)
        }
    }

    // R2-A item 4 - freeze the viewer's pre-open read watermark from the FIRST
    // Room summary that lands (web chats-tab handlePress freezes it at tap
    // time): only when unreadCount > 0, else no divider. markRead on entry
    // zeroes the summary shortly after, so this runs exactly once.
    LaunchedEffect(conversation, activeTopicId, topics) {
        if (unreadAnchorCaptured) return@LaunchedEffect
        if (activeTopicId == null) {
            val conv = conversation ?: return@LaunchedEffect
            firstUnreadMessageId = conv.firstUnreadMessageId.takeIf { conv.unreadCount > 0 }
        } else {
            val topic = topics.firstOrNull { it.id == activeTopicId && it.unreadCount != null } ?: return@LaunchedEffect
            firstUnreadMessageId = topic.firstUnreadMessageId.takeIf { (topic.unreadCount ?: 0) > 0 }
        }
        unreadAnchorCaptured = true
    }

    // The pill counts real incoming IDs, not day separators/history rows.
    val nearTail by remember { derivedStateOf { listState.firstVisibleItemIndex <= 1 } }
    val missedCount by viewModel.missedCount.collectAsStateWithLifecycle()
    LaunchedEffect(viewModel, nearTail, activeTopicId) {
        viewModel.setReadingTail(nearTail)
    }

    // R2-A item 8 - screen security: while EITHER flag is on, FLAG_SECURE
    // keeps the room out of screenshots + the task-switcher preview (the
    // Android analogue of the web blur engagement), and the message area
    // covers while the app is backgrounded (web privacyHidden parity).
    var privacyHidden by remember { mutableStateOf(false) }
    app.pulse.ui.security.SecureWindowProtection(screenPrivacyOn)
    val lifecycleOwner = LocalLifecycleOwner.current
    val maskSessionBinding = viewModel.roomPresenceSession()
    val maskAttribution = rememberRoomMaskAttribution(
        room = conversationId, binding = maskSessionBinding,
        enabled = viewerId != null && !privacyHidden && !pipOverlayOpen && readWindow.isWindowFocused &&
            conversation?.isGroupish == true,
        rows = messages,
        visibleIds = { listState.layoutInfo.visibleItemsInfo.mapNotNull { it.key as? String }.toSet() },
    ) { refs ->
        if (viewerId == null || maskSessionBinding == null) Result.failure(IllegalStateException("Sign in to this group."))
        else viewModel.roomMaskRevealProofs(viewerId, maskSessionBinding, refs)
    }
    LaunchedEffect(lifecycleOwner, viewModel) {
        lifecycleOwner.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            viewModel.reconcileResumedRoom()
        }
    }
    val oncePresentation = rememberViewOncePresentation(conversationId to viewerId,
        viewerId != null && !privacyHidden && !pipOverlayOpen)
    fun openViewOnce(target: Message) {
        val stillPresented = oncePresentation.capture()
        if (!stillPresented() || openingViewOnce || lightboxTarget != null) return
        openingViewOnce = true
        listScope.launch {
            try {
                viewModel.consumeViewOnce(target, viewerId, stillPresented)?.let {
                    if (it.isCurrent() && lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                        oncePhoto = it; lightboxTarget = it.message
                    }
                }
            } finally { openingViewOnce = false }
        }
    }
    DisposableEffect(lifecycleOwner, screenPrivacyOn) {
        privacyHidden = !lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        val obs = LifecycleEventObserver { _, event ->
            when (event) {
                Lifecycle.Event.ON_PAUSE -> privacyHidden = true
                Lifecycle.Event.ON_RESUME -> {
                    privacyHidden = false
                    // Returning from room-info (privacy toggles/photo) re-reads
                    // the live flags so the veil + toggles stay honest.
                    viewModel.loadGroupMeta()
                }
                else -> {}
            }
        }
        lifecycleOwner.lifecycle.addObserver(obs)
        onDispose { lifecycleOwner.lifecycle.removeObserver(obs) }
    }

    val nativeReadMenus = app.pulse.ui.rememberNativeReadMenus()
    val nativeMenuRevision = nativeReadMenus.value.revision
    val readObscured = nativeReadMenus.value.obscured || actionTarget != null || forwardTarget != null || infoTarget != null || deleteTarget != null ||
        lightboxTarget != null || pinsOpen || attachOpen || pollBuilderOpen || reactionPickerTarget != null ||
        whoReactedFor != null || stickerOpen || scheduleOpen || scheduledOpen || helpOpen || locationOpen || themeOpen || state.searchOpen ||
        safety != null || viewModel.phrasesOpen || viewModel.redPacketOpen || viewModel.redPacketDetailId != null ||
        viewModel.gameOpen || viewModel.tournamentOpen || viewModel.kanbanOpen || viewModel.whiteboardOpen ||
        viewModel.eventsOpen || viewModel.remindersOpen || viewModel.leaderboardOpen
    val readRows = rememberUpdatedState(rowsReversed)
    val minimumReadPixels = with(LocalDensity.current) { 44.dp.roundToPx() }
    LaunchedEffect(lifecycleOwner, viewModel, conversation?.id, pipOverlayOpen, privacyHidden, readObscured, minimumReadPixels, nativeMenuRevision) {
        lifecycleOwner.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            try {
                snapshotFlow {
                    val layout = listState.layoutInfo
                    val visible = layout.visibleItemsInfo.filter {
                        app.pulse.domain.sync.hasReadViewportOverlap(it.offset, it.size, layout.viewportStartOffset, layout.viewportEndOffset, minimumReadPixels)
                    }.map { it.key }.toSet()
                    if (privacyHidden || readObscured || pipOverlayOpen || !readWindow.isWindowFocused) emptySet<String>()
                    else readRows.value.filterIsInstance<TimelineRow.Msg>().filter {
                        it.key in visible && !it.message.isDeleted && !it.message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)
                    }.map { it.message.id }.toSet()
                }.collect { viewModel.setReadingAnchors(it) { !nativeReadMenus.value.obscured && nativeReadMenus.value.revision == nativeMenuRevision && readWindow.isWindowFocused } }
            } finally { viewModel.setReadingAnchors(emptySet()) }
        }
    }

    // Load-older trigger - the reverseLayout list ends at the OLDEST rows;
    // the VM gates reentrancy and the hasMore/limit rules.
    LaunchedEffect(listState) {
        snapshotFlow {
            val info = listState.layoutInfo
            val lastVisible = info.visibleItemsInfo.lastOrNull()?.index ?: 0
            info.totalItemsCount - 1 - lastVisible
        }.collect { remaining ->
            if (remaining <= 6) viewModel.loadOlder()
        }
    }

    LaunchedEffect(threadJump) {
        val request = threadJump ?: return@LaunchedEffect
        onOpenThread(conversationId, request.rootId, request.replyId)
        viewModel.consumeThreadJump(request)
    }

    // The flash ring also scrolls the bubble into view (search/pins/quotes).
    LaunchedEffect(state.flashRevision, state.flashMessageId, rows) {
        val id = state.flashMessageId ?: return@LaunchedEffect
        if (scrolledFlash == id) return@LaunchedEffect
        val index = rowsReversed.indexOfFirst { it is TimelineRow.Msg && it.message.id == id }
        if (index >= 0) {
            listState.animateScrollToItem(index)
            scrolledFlash = id
        }
    }

    // One-shot room notices (edits, pins, saves, forward, OutboxDropped).
    LaunchedEffect(state.notice) {
        val notice = state.notice ?: return@LaunchedEffect
        snackbar.showSnackbar(notice.text, withDismissAction = false)
        viewModel.consumeNotice()
    }

    // Downloaded file hand-off - system viewer or share sheet (spec row 9).
    val documentLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    DisposableEffect(viewModel, documentLifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) viewModel.cancelDocumentOpen()
        }
        documentLifecycle.addObserver(observer)
        onDispose { documentLifecycle.removeObserver(observer); viewModel.cancelDocumentOpen() }
    }
    LaunchedEffect(state.openedFile) {
        val file = state.openedFile ?: return@LaunchedEffect
        if (!documentLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) {
            viewModel.cancelDocumentOpen(); return@LaunchedEffect
        }
        if (!viewModel.claimOpenedFile(file)) return@LaunchedEffect
        if (!documentLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) {
            file.copy.discard(); return@LaunchedEffect
        }
        runCatching {
            val intent = if (file.share) {
                MediaSupport.buildShareIntent(context, file.path, file.mime, null)
            } else {
                MediaSupport.buildOpenIntent(context, file.path, file.mime)
            }
            context.startActivity(intent)
        }.onFailure { file.copy.discard() }
    }

    // Each system handoff carries the originally reviewed named account and
    // routing. It is retired only on replacement or when the room leaves.
    val pickerQuality = app.pulse.ui.media.LocalChatPhotoQuality.current
    val pickerLive = remember(viewModel, conversationId) { java.util.concurrent.atomic.AtomicBoolean(true) }
    var photoReview by remember(viewModel) { mutableStateOf<ChatRoomViewModel.RoomAttachmentSelection?>(null) }
    var gifReview by remember(viewModel) { mutableStateOf<ChatRoomViewModel.RoomAttachmentSelection?>(null) }
    var audioReview by remember(viewModel) { mutableStateOf<ChatRoomViewModel.RoomAttachmentSelection?>(null) }
    var documentReview by remember(viewModel) { mutableStateOf<ChatRoomViewModel.RoomAttachmentSelection?>(null) }
    var cameraReview by remember(viewModel) { mutableStateOf<ChatRoomViewModel.RoomAttachmentSelection?>(null) }
    val photoPicker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        val review = photoReview; photoReview = null
        if (pickerLive.get() && uri != null && review != null) viewModel.onImagePicked(uri, review)
    }
    val gifPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val review = gifReview; gifReview = null
        if (pickerLive.get() && uri != null && review != null) viewModel.onGifPicked(uri, review)
    }
    val audioPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val review = audioReview; audioReview = null
        if (pickerLive.get() && uri != null && review != null) viewModel.onAudioPicked(uri, review)
    }
    val documentPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val review = documentReview; documentReview = null
        if (pickerLive.get() && uri != null && review != null) viewModel.onDocumentPicked(uri, review)
    }

    var captureUri by remember(viewModel) { mutableStateOf<Uri?>(null) }
    var cameraDenied by remember { mutableStateOf(false) }
    val cameraLauncher = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { saved ->
        val uri = captureUri; val review = cameraReview
        captureUri = null; cameraReview = null
        if (pickerLive.get() && saved && uri != null && review != null && viewModel.ownsRoomAttachmentSelection(review)) {
            viewModel.onImagePicked(uri, review, fromCamera = true)
        } else if (uri != null) runCatching { context.contentResolver.delete(uri, null, null) }
    }
    fun openReviewedRoomCamera() {
        val review = cameraReview ?: return
        if (!pickerLive.get() || !viewModel.ownsRoomAttachmentSelection(review)) { cameraReview = null; return }
        try {
            captureUri = MediaSupport.newCameraCaptureUri(context)
            cameraLauncher.launch(requireNotNull(captureUri))
        } catch (_: Exception) {
            captureUri?.let { runCatching { context.contentResolver.delete(it, null, null) } }
            captureUri = null; cameraReview = null
            viewModel.notify("Camera is unavailable.", isError = true)
        }
    }
    val cameraPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) { cameraDenied = false; openReviewedRoomCamera() }
        else { cameraReview = null; cameraDenied = true }
    }
    val onCameraCapture: () -> Unit = {
        cameraReview = viewModel.captureRoomAttachmentSelection(pickerQuality)
        if (cameraReview != null) {
            if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
                PackageManager.PERMISSION_GRANTED) openReviewedRoomCamera()
            else cameraPermission.launch(Manifest.permission.CAMERA)
        }
    }

    DisposableEffect(pickerLive, lifecycleOwner) {
        pickerLive.set(true)
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) viewModel.cancelRecording()
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose {
            lifecycleOwner.lifecycle.removeObserver(observer)
            pickerLive.set(false)
            captureUri?.let { runCatching { context.contentResolver.delete(it, null, null) } }
            captureUri = null
            viewModel.cancelRecording()
        }
    }

    // ── D31 hold-to-record: RECORD_AUDIO gate + honest inline explainer ──
    // Wave 2 mic gate - RECORD_AUDIO is requested at the UI layer; denial is
    // an inline explainer row above the composer (plus the one-shot notice)
    // pointing at Settings - the mic button itself stays usable, no crash.
    var micDenied by remember { mutableStateOf(false) }
    var voiceReview by remember(viewModel) { mutableStateOf<ChatRoomViewModel.RoomAttachmentSelection?>(null) }
    val micPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val review = voiceReview; voiceReview = null
        if (!pickerLive.get() || review == null || !viewModel.ownsRoomAttachmentSelection(review)) return@rememberLauncherForActivityResult
        if (granted) {
            micDenied = false
            listScope.launch {
                repeat(12) {
                    if (!pickerLive.get() || !viewModel.ownsRoomAttachmentSelection(review)) return@launch
                    if (lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                        viewModel.startRecording(review)
                        return@launch
                    }
                    kotlinx.coroutines.delay(50)
                }
            }
        } else {
            micDenied = true
            viewModel.notify("Microphone access was denied. You can enable it in Settings.", isError = true)
        }
    }
    val onStartVoiceHold: () -> Unit = {
        val review = viewModel.captureRoomAttachmentSelection()
        if (review != null && pickerLive.get() && lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
            val granted = ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) ==
                PackageManager.PERMISSION_GRANTED
            if (granted) viewModel.startRecording(review) else {
                voiceReview = review
                try { micPermission.launch(Manifest.permission.RECORD_AUDIO) }
                catch (_: Exception) { voiceReview = null; micDenied = true }
            }
        }
    }
    val onVoiceHoldFinish: (Boolean) -> Unit = { cancelled ->
        if (cancelled) viewModel.cancelRecording() else viewModel.stopAndSend()
    }

    // ── R8 Task 3-c - group call dial gates (contacts-screen idiom) ──
    // RECORD_AUDIO is the hard gate for BOTH kinds (the honest mic-denied
    // card inside the engine is the second net); video also asks for CAMERA
    // in one prompt - camera denial degrades to a voice call in the engine,
    // never blocking the join. The dial rides the ONE shell-level session.
    var groupCallDial by remember { mutableStateOf<Pair<CallKind, String>?>(null) }
    val groupMicLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val dial = groupCallDial
        groupCallDial = null
        if (granted && dial != null) onStartGroupCall(dial.first, dial.second)
    }
    val groupVideoLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { grants ->
        val dial = groupCallDial
        groupCallDial = null
        if (grants[Manifest.permission.RECORD_AUDIO] == true && dial != null) onStartGroupCall(dial.first, dial.second)
    }
    val dialGroupCall: (CallKind) -> Unit = { wanted ->
        val title = conversation?.title.orEmpty()
        val micGranted = ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) ==
            PackageManager.PERMISSION_GRANTED
        when {
            !micGranted -> {
                groupCallDial = wanted to title
                groupMicLauncher.launch(Manifest.permission.RECORD_AUDIO)
            }
            wanted == CallKind.VIDEO &&
                ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED -> {
                groupCallDial = wanted to title
                groupVideoLauncher.launch(arrayOf(Manifest.permission.RECORD_AUDIO, Manifest.permission.CAMERA))
            }
            else -> onStartGroupCall(wanted, title)
        }
    }

    // R8 Task 3-c - report room activation (id + display title) so the shell
    // session probes THIS conversation and banners carry the right title
    // (web openConversationId parity). Idempotent - the shell also sets the
    // bare id on room enter.
    LaunchedEffect(conversation?.id, conversation?.title) {
        if (conversation != null) onRoomActivated(conversationId, conversation?.title.orEmpty())
    }

    /**
     * R2-A item 5 - one slash machine for BOTH the palette pick and the send
     * path (web applySlash at chat-room.tsx:296-502 + runPaletteCommand:3226):
     * text outcomes send, sheet outcomes open their REAL surface, /recap runs
     * the AI recap request.
     */
    fun runPaletteCommand(command: PulseSlash.SlashCommand) {
        if (command.cmd == "/schedule") {
            val text = draft.trim().removePrefix("/schedule").trim()
            if (text.isEmpty()) viewModel.notify("Type the message first, then schedule it")
            else { scheduleDraft = text; schedulePresentation = java.util.UUID.randomUUID(); scheduleOpen = true }
            return
        }
        haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
        draft = ""
        viewModel.onDraftChanged("")
        when (val outcome = PulseSlash.applySlash(command.cmd)) {
            is PulseSlash.Outcome.Send -> viewModel.send(outcome.content)
            is PulseSlash.Outcome.Effect -> viewModel.sendEffect(outcome.effect, outcome.content)
            is PulseSlash.Outcome.Error -> viewModel.notify(outcome.message, isError = true)
            is PulseSlash.Outcome.Topic -> viewModel.createTopic(outcome.name, TOPIC_ICON_DEFAULT)
            is PulseSlash.Outcome.Remind -> viewModel.remindMe("")
            PulseSlash.Outcome.Recap -> viewModel.requestRecap()
            PulseSlash.Outcome.Help -> helpOpen = true
            is PulseSlash.Outcome.Sheet -> when (outcome.sheet) {
                "poll" -> pollBuilderOpen = true
                "schedule" -> {
                    scheduleDraft = ""
                    schedulePresentation = java.util.UUID.randomUUID(); scheduleOpen = true
                }
                "sticker" -> stickerOpen = true
                "location" -> openLocationReview()
                "whiteboard" -> viewModel.openWhiteboard()
                "redpacket" -> viewModel.openRedPacket()
                "kanban" -> viewModel.openKanban()
                "events" -> viewModel.openEvents()
                "game" -> viewModel.openGame()
                "tournament" -> if (viewModel.isGroup) viewModel.openTournament() else viewModel.notifySticky("Tournaments are for groups only")
                // /stage + /space open the live rooms overlay (voice/stage/space
                // share one engine-owned surface on Android).
                else -> onOpenVoiceRoom()
            }
        }
    }

    /** Composer send - leading-slash drafts run the command machine first. */
    fun sendCurrentDraft() {
        if (draft.isBlank()) return
        val submitted = draft
        if (viewModel.state.value.editing != null) {
            // Editing a slash-prefixed message must not execute a new command.
            viewModel.send(submitted)
            return
        }
        val restoreRejected = {
            if (draft.isBlank()) { draft = submitted; viewModel.onDraftChanged(submitted) }
        }
        val outcome = PulseSlash.applySlash(submitted)
        when (outcome) {
            is PulseSlash.Outcome.Send -> {
                // Clear before invoking: validation can reject synchronously on Main.
                if (viewModel.state.value.editing == null) draft = "" // edits clear on success
                viewModel.send(outcome.content, onRejected = restoreRejected)
            }
            is PulseSlash.Outcome.Effect -> {
                if ((outcome.effect == "whisperline" || outcome.effect == "magic" || outcome.effect == "soundword") &&
                    (!countLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) ||
                        maskSessionBinding == null || viewModel.roomPresenceSession() != maskSessionBinding)) {
                    viewModel.notify("Return to this chat before sending your note.", isError = true)
                    return
                }
                if (viewModel.state.value.editing == null) draft = ""
                viewModel.sendEffect(outcome.effect, outcome.content, expectedSession = maskSessionBinding, onRejected = restoreRejected)
            }
            else -> runPaletteCommand(
                PulseSlash.SlashCommand(
                    cmd = "/" + draft.trim().drop(1).substringBefore(' ').lowercase(),
                    args = "",
                    help = "",
                ),
            )
        }
        haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
    }

    // Wave 2 topic rail - refresh on open + every 15s while the room is open
    // (web parity tick; after-send refreshes ride the VM).
    LaunchedEffect(conversationId) {
        viewModel.refreshTopics()
        viewModel.loadPhrases()
        // R3-B item 3 - load the pending scheduled sends once on open (the
        // manager + composer chip re-arm after every schedule/cancel via the VM).
        viewModel.loadScheduled()
        // R6 - BE7 - the header badge counts upcoming reminders once per open.
        viewModel.loadRemindersUpcoming()
        while (true) {
            delay(15_000)
            viewModel.refreshTopics()
        }
    }

    // D34 - DM peer verification state for the header badge (quiet fetch;
    // tapping the badge still opens the safety sheet via onOpenSafety).
    LaunchedEffect(dmPeerId) {
        dmPeerId?.let(viewModel::loadPeerVerification)
    }

    val presenceEpoch=viewModel.roomPresenceSession()
    var peerPresence by remember(viewModel,dmPeerId,presenceEpoch){mutableStateOf<String?>(null)}
    LaunchedEffect(viewModel,dmPeerId,presenceEpoch,lifecycleOwner){
        val peer=dmPeerId?:return@LaunchedEffect
        val epoch=presenceEpoch?:return@LaunchedEffect
        lifecycleOwner.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
            try{
                while(viewModel.roomPresenceSession()==epoch){
                    peerPresence=viewModel.roomPresenceLabel(peer,epoch)
                    delay(10_000)
                }
            }finally{peerPresence=null}
        }
    }

    val acknowledgements=remember(viewModel,viewerId,presenceEpoch,activeTopicId){
        viewModel.roomAcknowledgements(viewerId,presenceEpoch,activeTopicId)
    }
    val carriers=remember(rowsReversed,viewerId){
        rowsReversed.asSequence().mapNotNull{(it as? TimelineRow.Msg)?.message}
            .filter{!it.id.startsWith(TEMP_MESSAGE_PREFIX)}.take(24).toList().asReversed().map{
                app.pulse.ui.RoomMotionRow(it.id,PulseTime.epochMs(it.createdAt),it.authorId!=viewerId&&it.allowsOrdinaryRoomMotion())
            }
    }
    val motionKey="$presenceEpoch|$conversationId|$activeTopicId"
    val ownDeletion=app.pulse.ui.rememberOwnDeletePresentation(motionKey)
    val motionPhase by lifecycleOwner.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val roomMotionActive=motionPhase.isAtLeast(Lifecycle.State.RESUMED)&&presenceEpoch!=null&&state.connected==true&&!pipOverlayOpen&&!privacyHidden&&!readObscured&&readWindow.isWindowFocused
    val deliveryMotion=app.pulse.ui.rememberRoomDeliveryMotion(
        motionKey,roomMotionActive,
        carriers,acknowledgements)

    // R53 - the room rides the warm glow backdrop full-bleed, while the
    // content column is CENTER-CAPPED at 560dp (tablets/foldables/landscape
    // keep the phone-artboard proportions the reference locks).
    Box(
        Modifier
            .fillMaxSize()
            .pulseTabBackdrop(app.pulse.ui.LocalPulseUiTheme.current, dark = true, withGlow = true),
    ) {
        Column(
            Modifier
                .align(Alignment.TopCenter)
                .fillMaxSize()
                .widthIn(max = 560.dp)
                .statusBarsPadding()
                .navigationBarsPadding()
                .imePadding(),
        ) {
        RoomHeader(
            conversation = conversation,
            peer=conversation?.members?.firstOrNull{it.id==dmPeerId},
            partnerTypingName = state.partnerTypingName,
            peerPresence = peerPresence,
            searchOpen = state.searchOpen,
            voiceJoined = voiceJoined,
            voiceLiveCount = voiceLiveCount,
            onOpenVoiceRoom = onOpenVoiceRoom,
            onBack = {
                if (state.searchOpen) viewModel.setSearchOpen(false) else onBack()
            },
            onToggleSearch = {
                if (state.searchOpen) viewModel.setSearchOpen(false) else viewModel.setSearchOpen(true)
            },
            onOpenSafety = if (dmPeerId != null) {
                { viewModel.loadSafety(dmPeerId) }
            } else null,
            onOpenLeaderboard = if (conversation?.isGroupish == true) {
                { viewModel.openLeaderboard() }
            } else null,
            // R1-W2F F-FX-05 - the overflow menu's theme picker entry.
            onOpenTheme = { themeOpen = true },
            // R1-W2I F-PI-03 - the pop-out mini-chat toggle (web header
            // PictureInPicture2 button: focused pane → close, else open).
            pipActive = pipFocusedId == conversationId,
            onTogglePip = { viewModel.togglePipPane() },
            // D34 - DM peer verification badge state (null = unknown/loading).
            peerVerified = if (dmPeerId != null) peerVerified else null,
            // R2-A item 5 - the AI-recap header entry (web chat-room.tsx:4162).
            recapBusy = recapLoading,
            onRequestRecap = viewModel::requestRecap,
            // R2-C item 1 - room info for EVERY room kind: web's header menu
            // covers DMs too (chat-room.tsx:2153-2171 · room-info-page.tsx),
            // so the gate is only "the conversation is loaded". GroupInfoScreen
            // adapts itself for DMs (partner header, no members/invite/roles).
            onOpenRoomInfo = if (conversation != null) {
                { onOpenRoomInfo(conversationId) }
            } else null,
            // R3-B item 3 - the scheduled sends manager (overflow entry).
            onOpenScheduled = { scheduledOpen = true },
            scheduledCount = scheduledItems.count { it.cancelledAtIso == null },
            // R6 - BE7 - the reminders button (web header parity) + badge.
            onOpenReminders = viewModel::openReminders,
            remindersCount = remindersUpcoming,
            // R8 Task 3-c - GROUP call dials (web chat-room header Phone/Video
            // group buttons, chat-room.tsx:4026-4053): voice always, video
            // beside it; groups only, permission gates live in the screen.
            onStartGroupVoice = if (conversation?.isGroupish == true) {
                { dialGroupCall(CallKind.VOICE) }
            } else null,
            onStartGroupVideo = if (conversation?.isGroupish == true) {
                { dialGroupCall(CallKind.VIDEO) }
            } else null,
        )

        // Wave 2 topic rail - GROUP rooms only (DMs have nothing to file into).
        if (conversation?.isGroupish == true) {
            TopicBar(
                topics = topics,
                activeTopicId = activeTopicId,
                onSelect = viewModel::setActiveTopic,
                onCreate = viewModel::createTopic,
            )
        }

        // Newest pinned message strip (tap → jump+flash; pin icon → all pins).
        state.pins.lastOrNull()?.let { newestPin ->
            PinnedBanner(
                pin = newestPin,
                onJump = { viewModel.openReviewedPin(newestPin) },
                onOpenAll = { pinsOpen = true },
            )
        }

        // Expandable signed conversation/topic search with strict page scope.
        AnimatedVisibility(
            visible = state.searchOpen,
            enter = fadeIn() + scaleIn(initialScale = 0.97f, animationSpec = PulseMotion.soft()),
            exit = fadeOut() + scaleOut(targetScale = 0.97f, animationSpec = tween(120)),
        ) {
            RoomSearchBar(
                query = searchQuery,
                results = state.searchResults,
                searching = state.searching,
                topicSelected = activeTopicId != null,
                confirmed = state.searchConfirmed,
                hasMore = state.searchMore,
                error = state.searchError,
                onMore = viewModel::loadMoreRoomSearch,
                onRetry = { viewModel.retryRoomSearch(searchQuery) },
                onQueryChange = {
                    searchQuery = it
                    viewModel.onSearchQueryChanged(it)
                },
                onClose = {
                    searchQuery = ""
                    viewModel.setSearchOpen(false)
                },
                onOpenHit = { hit ->
                    if (viewModel.openRoomSearchHit(hit)) searchQuery = ""
                },
            )
        }

        Box(
            Modifier
                .weight(1f)
                .then(
                    // R1-W2F F-FX-05 - per-conversation override ?? global default
                    // (web effectiveConvWallpaper parity).
                    app.pulse.ui.PulseWallpaper.brush(effectiveWallpaper)
                        ?.let { brush -> Modifier.background(brush) }
                        ?: Modifier,
                )
                .drawBehind { if (!quietPaper) paintChatPaper(effectiveWallpaper, roomPaperArt) }
                .then(
                    // R1-W2F F-FX-05 - the tint glow replaces the TOP gradient
                    // stop (web applyConvTint parity), visible even on `none`.
                    roomTheme?.tint?.let { tint -> convTintGlow(tint) }
                        ?.let { brush -> Modifier.background(brush) }
                        ?: Modifier,
                ),
        ) {
            LazyColumn(
                state = listState,
                reverseLayout = true,
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp),
                verticalArrangement = Arrangement.spacedBy(clusterBaseGap),
            ) {
                items(rowsReversed, key = { it.key }) { row ->
                    when (row) {
                        is TimelineRow.Day -> DaySeparator(row.label, modifier = Modifier.padding(top = clusterHeadGap))
                        is TimelineRow.Unread -> UnreadDivider(modifier = Modifier.padding(top = clusterHeadGap))
                        is TimelineRow.Msg -> {
                            val message = row.message
                            MessageRow(
                                bubbleCornerDp = bubbleCorner,
                                message = message,
                                maskAuthorName = maskAttribution.author(message),
                                maskQuoteAuthorName = maskAttribution.quoteAuthor(message),
                                confirmationScope = motionKey.takeIf { roomMotionActive },
                                ownDeleteCue = ownDeletion.cue?.takeIf { it.id==message.id },
                                deliveryCue = deliveryMotion.forMessage(message.id).takeIf{message.allowsOrdinaryRoomMotion()},
                                conversation = conversation,
                                viewerId = viewerId,
                                partnerLastReadAt = state.partnerLastReadAt,
                                isLastMine = prefs.readReceipts == true && lastMineId == message.id,
                                flashing = state.flashMessageId == message.id,
                                replyCount = signedThreadCounts[message.id] ?: if ((cachedThreadCounts[message.id] ?: 0) > 0) -1 else 0,
                                downloading = state.downloadingFileId == message.id,

                                voicePlayer = viewModel.voicePlayer,
                                transcribing = message.id in transcribingIds,
                                // R1-W2F F-MD-06 - per-message LLM translation state.
                                translating = translatingId == message.id,
                                translatedText = translated[message.id],
                                onTranscribe = viewModel::transcribeVoice,
                                onVotePoll = viewModel::votePoll,
                                onClosePoll = viewModel::closePoll,
                                onGameMove = { matchId, cell, revision -> viewModel.gameMove(matchId, cell, revision) },
                                onGameJoin = { matchId, revision -> viewModel.joinGame(matchId, revision) },
                                onGameLoad = { matchId -> viewModel.gameDetail(matchId) },
                                // R7 item 3 - rematch POSTs a fresh challenge.
                                onGameRematch = { match -> viewModel.rematch(match) },
                                onRedPacketLoad = { id -> viewModel.redPacketDetail(id) },
                                onRedPacketGrab = { id -> viewModel.grabRedPacket(id) },
                                onRedPacketOpen = { id -> viewModel.openRedPacketDetail(id) },
                                onTournamentLoad = { id -> viewModel.tournamentDetail(id) },
                                onTournamentJoin = { id, revision -> viewModel.joinTournament(id, revision) },
                                onTournamentFinish = { id, revision -> viewModel.finishTournament(id, revision) },
                                onConsumeViewOnce = { target ->
                                    openViewOnce(target)
                                },
                                onLongPress = if (!message.isDeleted && !message.id.startsWith(TEMP_MESSAGE_PREFIX)) {
                                    {
                                        haptics.performHapticFeedback(HapticFeedbackType.LongPress)
                                        actionTarget = message
                                    }
                                } else {
                                    null
                                },
                                onQuoteClick = { quoteId -> viewModel.jumpTo(quoteId) },
                                onOpenImage = { lightboxTarget = message },
                                onOpenFile = { viewModel.openFile(message, share = false) },
                                onOpenThread = { onOpenThread(conversationId, message.id, null) },
                                // D27 - long-press a reaction chip → who-reacted sheet.
                                onWhoReacted = if (!message.isDeleted && !message.id.startsWith(TEMP_MESSAGE_PREFIX)) {
                                    { emoji -> whoReactedFor = message to emoji }
                                } else {
                                    null
                                },
                                // R6 - M6 - double-tap bubble toggles the heart reaction + heart burst
                                // burst (web chat-room.tsx:7265-7268 + :7389-7394:
                                // particles only when the tap ADDS the reaction).
                                onDoubleClick = if (!message.isDeleted && !message.id.startsWith(TEMP_MESSAGE_PREFIX)) {
                                    {
                                        val addsHeart = message.reactions.none {
                                            // Wire values are reaction ids now; legacy emoji rows
                                            // normalize through reactionId on the compare.
                                            reactionId(it.emoji) == REACTION_DEFAULT && it.userId == viewerId
                                        }
                                        if (addsHeart) {
                                            haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                            app.pulse.core.fx.PulseFx.fire(
                                                app.pulse.core.fx.PulseFx.BurstKind.HEARTS,
                                                count = 28,
                                            )
                                        }
                                        viewModel.react(message, REACTION_DEFAULT)
                                    }
                                } else {
                                    null
                                },
                                head = row.head,
                                tail = row.tail,
                                // R7 item 2 - swipe the bubble toward the
                                // trailing edge to reply (web beginReply).
                                // A Magic swipe must not also drag the row into a reply.
                                onReply = if (!message.isDeleted && !message.id.startsWith(TEMP_MESSAGE_PREFIX) &&
                                    !(magicOptions.swipe && message.magicGesturePreview != null) &&
                                    !app.pulse.protocol.PulseWave7Logic.isExplosiveLettersPayload(message.payload) &&
                                    !message.mayPresentWhisperline(conversation?.takeIf { it.kind == Conversation.Kind.DM }?.id)) {
                                    {
                                        viewModel.setReplyTo(message)
                                    }
                                } else {
                                    null
                                },
                                modifier = Modifier
                                    .animateItem()
                                    .then(
                                        // R7 item 1 - head rows restore the
                                        // room's normal rhythm above the bubble.
                                        if (row.head) Modifier.padding(top = clusterHeadGap) else Modifier,
                                    ),
                            )
                        }
                    }
                }
                if (state.hasMore) {
                    item(key = "history-earlier") {
                        TextButton(onClick = viewModel::loadOlder, enabled = !state.loading && !state.loadingOlder,
                            modifier = Modifier.fillMaxWidth()) {
                            Text(if (state.loadingOlder) "Loading earlier messages…" else "Load earlier messages")
                        }
                    }
                }
            }

            // R7 item 1(c) - pinned day chip (web `sticky top-1`,
            // chat-room.tsx:4406-4417): the OLDEST visible day pins to the top
            // edge whenever its natural chip has scrolled away. LazyListScope's
            // stickyHeader pins to the reverseLayout START edge (the bottom) -
            // the wrong edge for web semantics - so the pin derives from the
            // visible window instead.
            val pinnedDayChip by remember(rowsReversed) {
                derivedStateOf {
                    var label: String? = null
                    for (info in listState.layoutInfo.visibleItemsInfo.sortedByDescending { it.index }) {
                        when (val row = rowsReversed.getOrNull(info.index)) {
                            is TimelineRow.Msg -> {
                                label = PulseTime.dayChip(row.message.createdAt)
                                break
                            }
                            is TimelineRow.Day -> {
                                label = null
                                break
                            }
                            else -> continue
                        }
                    }
                    label
                }
            }
            androidx.compose.animation.AnimatedVisibility(
                visible = pinnedDayChip != null,
                enter = fadeIn() + scaleIn(initialScale = 0.96f, animationSpec = PulseMotion.soft()),
                exit = fadeOut() + scaleOut(targetScale = 0.96f, animationSpec = tween(120)),
                modifier = Modifier
                    .align(Alignment.TopCenter)
                    .padding(top = 6.dp),
            ) {
                pinnedDayChip?.let { DaySeparator(it) }
            }

            // R2-A item 4 - jump-to-latest pill (web chat-room.tsx:4527-4565):
            // visible while scrolled away from the tail, badge = the number of
            // rows that landed off-screen; tap scrolls to the newest row.
            androidx.compose.animation.AnimatedVisibility(
                visible = !nearTail,
                enter = fadeIn() + scaleIn(initialScale = 0.85f, animationSpec = PulseMotion.snappy()),
                exit = fadeOut() + scaleOut(targetScale = 0.9f, animationSpec = tween(120)),
                modifier = Modifier
                    .align(Alignment.BottomEnd)
                    .padding(end = 12.dp, bottom = 10.dp),
            ) {
                Surface(
                    shape = RoundedCornerShape(999.dp),
                    color = Color.Transparent,
                    shadowElevation = 6.dp,
                    modifier = Modifier.semantics {
                        contentDescription = if (missedCount > 0) {
                            "Jump to newest messages - ${missedCount} new"
                        } else {
                            "Jump to newest messages"
                        }
                    },
                ) {
                    // EMB: the jump pill rides the ember gradient.
                    Row(
                        Modifier
                            .clip(RoundedCornerShape(999.dp))
                            .background(Brush.linearGradient(roomInk.gradient))
                            .clickable {
                                listScope.launch { listState.animateScrollToItem(0) }
                            }
                            .padding(start = 12.dp, end = 14.dp, top = 8.dp, bottom = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text("New messages", fontSize = 12.sp, fontWeight = FontWeight.SemiBold, color = roomInk.onAction)
                        Spacer(Modifier.width(4.dp))
                        Icon(
                            PulseIcons.ChevronDown,
                            contentDescription = null,
                            tint = roomInk.onAction,
                            modifier = Modifier.size(14.dp),
                        )
                        if (missedCount > 0) {
                            Spacer(Modifier.width(4.dp))
                            Box(
                                Modifier
                                    .size(18.dp)
                                    .clip(CircleShape)
                                    .background(Color.White),
                                contentAlignment = Alignment.Center,
                            ) {
                                Text(
                                    if (missedCount > 99) "99+" else "${missedCount}",
                                    fontSize = 10.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = Color(0xFF7A4E33),
                                )
                            }
                        }
                    }
                }
            }

            // R2-A item 8 - the veil over the message area while the app is
            // backgrounded (web screen-privacy-veil: covers ONLY the messages;
            // header + composer stay untouched).
            if (screenPrivacyOn && privacyHidden) {
                Surface(
                    color = MaterialTheme.colorScheme.surface.copy(alpha = 0.97f),
                    modifier = Modifier.fillMaxSize(),
                ) {
                    Column(
                        Modifier.fillMaxSize().padding(24.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center,
                    ) {
                        Icon(
                            PulseIcons.Shield,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(30.dp),
                        )
                        Spacer(Modifier.height(10.dp))
                        Text(
                            "Screen security is on",
                            style = MaterialTheme.typography.titleSmall,
                            fontWeight = FontWeight.SemiBold,
                            color = MaterialTheme.colorScheme.onSurface,
                        )
                        Text(
                            "Messages stay hidden until you return to Pulse.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            textAlign = androidx.compose.ui.text.style.TextAlign.Center,
                        )
                    }
                }
            }

            // Load failure - honest error card with retry (page fetch / offline).
            androidx.compose.animation.AnimatedVisibility(
                visible = state.error != null,
                enter = fadeIn() + scaleIn(initialScale = 0.9f, animationSpec = PulseMotion.soft()),
                exit = fadeOut() + scaleOut(targetScale = 0.9f),
                modifier = Modifier.align(Alignment.BottomCenter).padding(16.dp),
            ) {
                app.pulse.ui.PulseRecoveryNotice(state.error.orEmpty(), "Retry", viewModel::retry)
            }

            // Wave 0 offline core - pending outbox state is honest, neutral,
            // and self-clearing: it shows while a `local_` bubble is queued
            // and disappears the moment the flush swaps it for the real row.
            val hasPending = messages.any { it.id.startsWith(TEMP_MESSAGE_PREFIX) }
            androidx.compose.animation.AnimatedVisibility(
                visible = hasPending && state.error == null,
                enter = fadeIn() + scaleIn(initialScale = 0.9f, animationSpec = PulseMotion.soft()),
                exit = fadeOut() + scaleOut(targetScale = 0.9f),
                modifier = Modifier.align(Alignment.BottomCenter).padding(16.dp),
            ) {
                Surface(
                    shape = RoundedCornerShape(14.dp),
                    color = MaterialTheme.colorScheme.surfaceVariant,
                ) {
                    Row(Modifier.padding(horizontal = 14.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            PulseIcons.Clock,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(16.dp),
                        )
                        Spacer(Modifier.width(8.dp))
                        Text(
                            "Queued - will send when online",
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            style = MaterialTheme.typography.bodySmall,
                        )
                    }
                }
            }
        }

        // Staged media card - upload lifecycle lives in the VM (never queued).
        AnimatedVisibility(
            visible = state.staged != null,
            enter = fadeIn() + scaleIn(initialScale = 0.96f, animationSpec = PulseMotion.soft()),
            exit = fadeOut() + scaleOut(targetScale = 0.96f, animationSpec = tween(120)),
        ) {
            state.staged?.let { staged ->
                StagedMediaCard(
                    staged = staged,
                    reviewedRoute = staged.intendedTopicId?.let { id -> topics.firstOrNull { it.id == id }?.name ?: "Original topic" }
                        ?: "Main chat".takeIf { activeTopicId != null },
                    caption = caption,
                    onCaptionChange = viewModel::setAttachmentCaption,
                    onViewOnceChange = viewModel::setStagedViewOnce,
                    onSend = {
                        viewModel.sendStaged(caption)
                    },
                    onRetry = viewModel::retryStaged,
                    onRemove = {
                        viewModel.cancelStaged()
                    },
                )
            }
        }

        // Reply quote above the composer (tap jumps to the quoted message).
        AnimatedVisibility(
            visible = state.replyTo != null,
            enter = fadeIn() + scaleIn(initialScale = 0.96f, animationSpec = PulseMotion.snappy()),
            exit = fadeOut() + scaleOut(targetScale = 0.96f, animationSpec = tween(120)),
        ) {
            state.replyTo?.let { reply ->
                Surface(
                    color = roomInk.card,
                    border = androidx.compose.foundation.BorderStroke(1.dp, roomInk.rule),
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 14.dp, vertical = 4.dp)
                        .clip(RoundedCornerShape(14.dp))
                        .clickable { viewModel.jumpTo(reply.id) },
                    shape = RoundedCornerShape(14.dp),
                ) {
                    Row(Modifier.padding(10.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(PulseIcons.Reply, contentDescription = null, tint = roomInk.author, modifier = Modifier.size(16.dp))
                        Spacer(Modifier.width(8.dp))
                        Column(Modifier.weight(1f)) {
                            Text(reply.displayAuthorName, style = MaterialTheme.typography.labelMedium, color = roomInk.author, fontWeight = FontWeight.SemiBold)
                            Text(reply.interactionPreview ?: reply.body, style = MaterialTheme.typography.bodySmall, maxLines = 1, overflow = TextOverflow.Ellipsis, color = Color.White.copy(alpha = 0.55f))
                        }
                        IconButton(onClick = { viewModel.setReplyTo(null) }) {
                            Icon(PulseIcons.X, contentDescription = "Cancel reply", modifier = Modifier.size(16.dp), tint = Color.White.copy(alpha = 0.55f))
                        }
                    }
                }
            }
        }

        // Edit mode bar above the composer (PATCH on send, X cancels).
        AnimatedVisibility(
            visible = state.editing != null,
            enter = fadeIn() + scaleIn(initialScale = 0.96f, animationSpec = PulseMotion.snappy()),
            exit = fadeOut() + scaleOut(targetScale = 0.96f, animationSpec = tween(120)),
        ) {
            state.editing?.let { editing ->
                Surface(
                    color = roomInk.card,
                    border = androidx.compose.foundation.BorderStroke(1.dp, roomInk.rule),
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 4.dp),
                    shape = RoundedCornerShape(14.dp),
                ) {
                    Row(Modifier.padding(10.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(PulseIcons.Pencil, contentDescription = null, tint = roomInk.action, modifier = Modifier.size(15.dp))
                        Spacer(Modifier.width(8.dp))
                        Column(Modifier.weight(1f)) {
                            Text("Editing message", style = MaterialTheme.typography.labelMedium, color = roomInk.action, fontWeight = FontWeight.SemiBold)
                            Text(editing.body, style = MaterialTheme.typography.bodySmall, maxLines = 1, overflow = TextOverflow.Ellipsis, color = Color.White.copy(alpha = 0.55f))
                        }
                        IconButton(onClick = viewModel::cancelEdit) {
                            Icon(PulseIcons.X, contentDescription = "Cancel edit", modifier = Modifier.size(16.dp), tint = Color.White.copy(alpha = 0.55f))
                        }
                    }
                }
            }
        }

        // Offline honesty strip (spec row 7) - text queues, media won't.
        // R39 - the demo companion room is on-device by definition, so the
        // queue banner would be a lie there; sends settle instantly.
        AnimatedVisibility(visible = state.connected == false) {
            Surface(
                color = roomInk.card,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    Modifier.padding(horizontal = 14.dp, vertical = 5.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    Icon(
                        PulseIcons.Clock,
                        contentDescription = null,
                        tint = Color.White.copy(alpha = 0.55f),
                        modifier = Modifier.size(13.dp),
                    )
                    Text(
                        "Offline - messages will queue",
                        style = MaterialTheme.typography.labelSmall,
                        color = Color.White.copy(alpha = 0.55f),
                    )
                }
            }
        }

        // R2-A item 5 - AI recap card pinned above the composer (web
        // chat-room.tsx:4835-4900): loading spinner → summary with Copy, and
        // an auto-dismiss after 15 s so it never outstays its welcome.
        LaunchedEffect(recap) {
            if (recap != null) {
                delay(15_000)
                viewModel.consumeRecap()
            }
        }
        AnimatedVisibility(
            visible = recap != null || recapLoading,
            enter = fadeIn() + scaleIn(initialScale = 0.96f, animationSpec = PulseMotion.soft()),
            exit = fadeOut() + scaleOut(targetScale = 0.96f, animationSpec = tween(120)),
        ) {
            Surface(
                color = roomInk.card,
                border = androidx.compose.foundation.BorderStroke(1.dp, roomInk.rule),
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp, vertical = 4.dp)
                    .clip(RoundedCornerShape(16.dp)),
                shape = RoundedCornerShape(16.dp),
            ) {
                Column(Modifier.padding(12.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Box(
                            Modifier
                                .size(28.dp)
                                .clip(CircleShape)
                                .background(Color.White.copy(alpha = 0.10f)),
                            contentAlignment = Alignment.Center,
                        ) {
                            Icon(
                                PulseIcons.Sparkle,
                                contentDescription = null,
                                tint = roomInk.author,
                                modifier = Modifier.size(15.dp),
                            )
                        }
                        Spacer(Modifier.width(8.dp))
                        Column(Modifier.weight(1f)) {
                            Text("AI recap", fontSize = 12.sp, fontWeight = FontWeight.Bold, color = Color.White)
                            Text(
                                when {
                                    recapLoading -> "Summarizing the latest messages"
                                    recap != null -> "Based on ${recap?.basedOn ?: 0} messages"
                                    else -> ""
                                },
                                fontSize = 10.5.sp,
                                color = Color.White.copy(alpha = 0.45f),
                            )
                        }
                        if (recap != null && !recapLoading) {
                            TextButton(onClick = {
                                SensitiveClipboard.copy(context, "recap", recap?.text.orEmpty())
                                viewModel.notify("Recap copied")
                            }) {
                                Text("Copy", fontSize = 11.sp, color = roomInk.action, fontWeight = FontWeight.Bold)
                            }
                        }
                        IconButton(onClick = viewModel::consumeRecap) {
                            Icon(PulseIcons.X, contentDescription = "Dismiss recap", modifier = Modifier.size(14.dp), tint = Color.White.copy(alpha = 0.55f))
                        }
                    }
                    if (recap != null && !recapLoading) {
                        Text(
                            recap?.text.orEmpty(),
                            fontSize = 12.5.sp,
                            lineHeight = 18.sp,
                            color = Color.White.copy(alpha = 0.85f),
                        )
                    } else {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            CircularProgressIndicator(modifier = Modifier.size(13.dp), strokeWidth = 2.dp)
                            Spacer(Modifier.width(8.dp))
                            Text(
                                "Reading the room…",
                                fontSize = 12.sp,
                                color = Color.White.copy(alpha = 0.45f),
                            )
                        }
                    }
                }
            }
        }

        // R2-A item 5 - the '/'-command palette (web chat-room.tsx:5199):
        // drafts starting with '/' list the matched commands; a pick runs the
        // same outcome machine the web palette does.
        if (draft.startsWith("/") && state.editing == null) {
            SlashPalette(
                draft = draft,
                onPick = ::runPaletteCommand,
            )
        }

        // Wave 6 - @mention suggester above the composer (roster-filtered).
        val memberNames = conversation?.memberNames.orEmpty()
        val activeToken = draft.substringAfterLast(' ', "")
        val mentionQuery = activeToken.takeIf { it.startsWith("@") }?.drop(1)?.lowercase().orEmpty()
        val mentionSuggestions = if (mentionQuery.isEmpty() || state.editing != null) {
            emptyList()
        } else {
            memberNames.filter { it.lowercase().contains(mentionQuery) }.take(5)
        }
        if (mentionSuggestions.isNotEmpty()) {
            Surface(tonalElevation = 3.dp, color = MaterialTheme.colorScheme.surface) {
                Column(Modifier.fillMaxWidth()) {
                    mentionSuggestions.forEach { name ->
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .clickable {
                                    val prefix = draft.dropLast(activeToken.length)
                                    draft = prefix + "@" + name.trim() + " "
                                    viewModel.onDraftChanged(draft)
                                }
                                .padding(horizontal = 16.dp, vertical = 10.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            PulseAvatar(name = name, colorHex = null, size = 24.dp)
                            Spacer(Modifier.width(8.dp))
                            Text("@" + name.trim(), style = MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
            }
        }

        // ── R2-C item 5 - slow-mode countdown chip (web chat-room.tsx:4747-
        // 4768): appears the moment the server answers 429, counts the honest
        // wait down live (mm:ss), then collapses. Send + mic stay disabled
        // while it shows.
        if (slowBlocked) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Surface(
                    shape = RoundedCornerShape(999.dp),
                    color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f),
                    border = androidx.compose.foundation.BorderStroke(
                        1.dp,
                        MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.7f),
                    ),
                ) {
                    Row(
                        Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(
                            PulseIcons.Gauge,
                            contentDescription = null,
                            tint = PulsePalette.Emerald,
                            modifier = Modifier.size(14.dp),
                        )
                        Spacer(Modifier.width(6.dp))
                        Text(
                            "Slow mode - you can send again in " + slowCountdown(slowModeRemainingSec),
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Medium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }

        // ── R3-B item 3 - scheduled sends chip (web chat-room.tsx:4726-4741):
        // "next · N pending - tap to manage" while this room has pending rows.
        val nextScheduled = scheduledItems.filter { it.cancelledAtIso == null }.minByOrNull { PulseTime.epochMs(it.scheduledAtIso) }
        if (nextScheduled != null) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Surface(
                    shape = RoundedCornerShape(999.dp),
                    color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f),
                    border = androidx.compose.foundation.BorderStroke(
                        1.dp,
                        MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.7f),
                    ),
                    modifier = Modifier
                        .clip(RoundedCornerShape(999.dp))
                        .clickable { scheduledOpen = true }
                        .semantics { contentDescription = "Manage pending scheduled messages" },
                ) {
                    Row(
                        Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(
                            PulseIcons.Clock,
                            contentDescription = null,
                            tint = PulsePalette.Amber,
                            modifier = Modifier.size(14.dp),
                        )
                        Spacer(Modifier.width(6.dp))
                        Text(
                            PulseTime.listStamp(nextScheduled.scheduledAtIso) + " · " +
                                scheduledItems.count { it.cancelledAtIso == null } + " pending - tap to manage",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Medium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }

        // ── R3-B item 4 - the armed-incognito hint (web chat-room.tsx:4800-4825,
        // verbatim copy): tap the X to disarm before the next send.
        if (anonNext && conversation?.isGroupish == true && !recording) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Surface(
                    shape = RoundedCornerShape(999.dp),
                    color = PulsePalette.Emerald.copy(alpha = 0.14f),
                ) {
                    Row(
                        Modifier.padding(start = 12.dp, end = 4.dp, top = 4.dp, bottom = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(
                            PulseIcons.EyeOff,
                            contentDescription = null,
                            tint = PulsePalette.Emerald,
                            modifier = Modifier.size(14.dp),
                        )
                        Spacer(Modifier.width(6.dp))
                        Text(
                            "Incognito on - next message hides your name",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Medium,
                            color = PulsePalette.Emerald,
                        )
                        IconButton(onClick = viewModel::toggleIncognito) {
                            Icon(
                                PulseIcons.X,
                                contentDescription = "Turn off incognito",
                                tint = PulsePalette.Emerald,
                                modifier = Modifier.size(14.dp),
                            )
                        }
                    }
                }
            }
        }

        // ── R6 - M2: quick phrases rail (F-MS-29, web chat-room.tsx:5046-5060
        // parity): composer-adjacent chips; tap appends the phrase to the
        // draft (space-separated, then refocus - web insertQuickPhrase), the
        // tail chip opens the manage sheet. Hidden while locked/blocked/
        // recording/editing exactly like the web rail.
        if (!composerLocked && !dmBlocked && !recording && state.editing == null) {
            QuickPhrasesRail(
                phrases = phrases,
                onUse = { phrase ->
                    haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                    // Web insertQuickPhrase rule: empty → the phrase alone;
                    // trailing whitespace → direct concat; else space-separated.
                    draft = when {
                        draft.isEmpty() -> phrase
                        draft.endsWith(" ") -> draft + phrase
                        else -> "$draft $phrase"
                    }
                    viewModel.onDraftChanged(draft)
                    composerFocus.requestFocus()
                },
                onManage = {
                    haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                    viewModel.openPhrases()
                },
            )
        }

        // ── R7 item 5 - topic filing pill (web chat-room.tsx:4663-4690) ──
        // While a topic is active and not editing: persistent emerald pill
        // ABOVE the composer - MessagesSquare icon, "Filing to #<name>", X
        // stops filing and returns to General (setActiveTopicId(null)).
        val activeTopic = topics.firstOrNull { it.id == activeTopicId }
        androidx.compose.animation.AnimatedVisibility(
            visible = activeTopic != null,
            enter = fadeIn() + androidx.compose.animation.expandVertically(animationSpec = PulseMotion.soft()),
            exit = fadeOut() + androidx.compose.animation.shrinkVertically(animationSpec = tween(120)),
        ) {
            activeTopic?.let { topic ->
                Surface(
                    shape = RoundedCornerShape(999.dp),
                    color = PulsePalette.Emerald.copy(alpha = 0.14f),
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 4.dp),
                ) {
                    Row(
                        Modifier.padding(start = 12.dp, end = 4.dp, top = 4.dp, bottom = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(
                            PulseIcons.Hash,
                            contentDescription = null,
                            tint = PulsePalette.Emerald,
                            modifier = Modifier.size(14.dp),
                        )
                        Spacer(Modifier.width(6.dp))
                        Text(
                            "Filing to #${topic.name}",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Medium,
                            color = PulsePalette.Emerald,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier.weight(1f),
                        )
                        IconButton(onClick = { viewModel.setActiveTopic(null) }) {
                            Icon(
                                PulseIcons.X,
                                contentDescription = "Stop filing to this topic - back to General",
                                tint = PulsePalette.Emerald,
                                modifier = Modifier.size(14.dp),
                            )
                        }
                    }
                }
            }
        }

        // Composer - the text side swaps to the record bar while recording;
        // the right slot (HoldRecordSlot) is ALWAYS mounted so the hold
        // gesture survives. Wave 6 - broadcast channel lock: non-admins get
        // the glass notice (web parity); the server still 403s non-admin posts.
        // R6 - M5: a blocked DM pair gets the rose dead-end notice instead of
        // the composer (web chat-room.tsx:5035-5044) - mic/send are gone with
        // it; the server 403 stays the authoritative gate.
        if (dmBlocked) {
            Surface(tonalElevation = 2.dp, color = MaterialTheme.colorScheme.surface.copy(alpha = 0.94f)) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 18.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(PulseIcons.Ban, contentDescription = null, tint = PulsePalette.Rose)
                    Spacer(Modifier.width(10.dp))
                    Text(
                        "You can no longer message this account",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
            }
        } else if (composerLocked) {
            Surface(tonalElevation = 2.dp, color = MaterialTheme.colorScheme.surface.copy(alpha = 0.94f)) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 18.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(PulseIcons.Lock, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
                    Spacer(Modifier.width(10.dp))
                    Text("Only admins can post", color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
        } else Surface(color = Color.Transparent) {
            // D31 hold-to-record - the RIGHT slot is ALWAYS mounted (same node
            // across idle → recording) so the press gesture survives the state
            // change: hold the mic to record, release to send, slide LEFT past
            // the threshold to cancel (bar shows "Release to cancel").
            var cancelArmed by remember { mutableStateOf(false) }
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 8.dp),
                verticalAlignment = Alignment.Bottom,
            ) {
                Box(Modifier.weight(1f)) {
                    if (recording) {
                        RecordBarContent(
                            recordMs = recordMs,
                            amps = recordAmps,
                            sending = sendingVoice,
                            cancelArmed = cancelArmed,
                            onCancel = viewModel::cancelRecording,
                        )
                    } else {
                        AdaptiveChatInputRow(
                            modifier = Modifier.fillMaxWidth()
                                .heightIn(min = 52.dp)
                                .clip(RoundedCornerShape(22.dp))
                                .background(roomInk.composer)
                                .border(1.dp, roomInk.rule, RoundedCornerShape(22.dp))
                                .padding(horizontal = 2.dp, vertical = 2.dp),
                            leading = {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    // R3-B item 4 - the incognito arming toggle (web anonNext;
                                    // GROUPS only - the server clamps anon off on DMs).
                                    if (conversation?.isGroupish == true && !conversationId.startsWith("g_")) {
                                        IconButton(
                                            onClick = {
                                                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                                viewModel.toggleIncognito()
                                            },
                                            modifier = Modifier
                                                .clip(CircleShape)
                                                .semantics {
                                                    contentDescription = if (anonNext) {
                                                        "Turn off incognito"
                                                    } else {
                                                        "Incognito - next send hides your name"
                                                    }
                                                    stateDescription = if (anonNext) "Armed" else "Off"
                                                },
                                        ) {
                                            Icon(
                                                if (anonNext) PulseIcons.EyeOff else PulseIcons.Eye,
                                                contentDescription = null,
                                                tint = if (anonNext) EmberPalette.Online else Color.White.copy(alpha = 0.55f),
                                                modifier = Modifier.size(20.dp),
                                            )
                                        }
                                    }
                                    IconButton(
                                        onClick = {
                                            haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                            stickerOpen = true
                                        },
                                        modifier = Modifier.clip(CircleShape),
                                    ) {
                                        Icon(
                                            PulseIcons.Smile,
                                            contentDescription = "Open stamp picker",
                                            tint = Color.White.copy(alpha = 0.55f),
                                            modifier = Modifier.size(22.dp),
                                        )
                                    }
                                }
                            },
                            editor = {
                                BasicTextField(
                                    value = draft,
                                    onValueChange = {
                                        draft = it
                                        viewModel.onDraftChanged(it)
                                    },
                                    textStyle = TextStyle(fontSize = 15.sp, color = Color.White, lineHeight = 25.sp, lineHeightStyle = androidx.compose.ui.text.style.LineHeightStyle(androidx.compose.ui.text.style.LineHeightStyle.Alignment.Center, androidx.compose.ui.text.style.LineHeightStyle.Trim.None)),
                                    cursorBrush = SolidColor(roomInk.action),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .focusRequester(composerFocus)
                                        .semantics { contentDescription = "Message" }
                                        .padding(horizontal = 4.dp, vertical = 14.dp),
                                    maxLines = 5,
                                    decorationBox = { inner ->
                                        Box {
                                            if (draft.isEmpty()) {
                                                Text(
                                                    if (state.editing != null) "Edit your message" else "Type here",
                                                    fontSize = 15.sp,
                                                    color = Color.White.copy(alpha = 0.40f),
                                                )
                                            }
                                            inner()
                                        }
                                    },
                                )
                            },
                            trailing = {
                                IconButton(
                                    onClick = onCameraCapture,
                                    modifier = Modifier.clip(CircleShape),
                                ) {
                                    Icon(
                                        PulseIcons.Camera,
                                        contentDescription = "Take a photo",
                                        tint = Color.White.copy(alpha = 0.55f),
                                        modifier = Modifier.size(22.dp),
                                    )
                                }
                            },
                        )
                    }
                }
                Spacer(Modifier.width(6.dp))
                // EMB: the attach trigger as a 48dp dark-ink circle (same gate as before).
                if (!recording) {
                    IconButton(
                        onClick = {
                            if (state.staged == null && state.editing == null) attachOpen = true
                        },
                        modifier = Modifier
                            .size(48.dp)
                            .clip(CircleShape)
                            .background(roomInk.roundAction),
                    ) {
                        Icon(
                            PulseIcons.Plus,
                            contentDescription = "Attach",
                            tint = Color.White,
                            modifier = Modifier.size(22.dp),
                        )
                    }
                    Spacer(Modifier.width(6.dp))
                }
                val canSend = draft.isNotBlank() && !slowBlocked
                val slotMic = !canSend && state.editing == null && state.staged == null && !sendingVoice && !recording
                HoldRecordSlot(
                    recording = recording,
                    sending = sendingVoice,
                    micVisible = slotMic,
                    canSend = canSend,
                    // R2-C item 5 - slow mode locks the mic (web disabled-mic parity).
                    enabled = !slowBlocked,
                    onRecordStart = onStartVoiceHold,
                    onRecordArm = { armed -> cancelArmed = armed },
                    onRecordFinish = { cancelled ->
                        cancelArmed = false
                        onVoiceHoldFinish(cancelled)
                    },
                    onSend = {
                        if (!canSend) return@HoldRecordSlot
                        sendCurrentDraft()
                    },
                )
            }
        }

        // ── D30/D31 permission-denied inline explainers (graceful, no crash) ──
        if (micDenied) {
            PermissionExplainer(
                message = "Microphone access is off - voice notes need it. Hold-to-record unlocks once it's on.",
                onOpenSettings = { openAppSettings(context) },
                onDismiss = { micDenied = false },
            )
        }
        if (cameraDenied) {
            PermissionExplainer(
                message = "Camera access is off - allow it to take photos for this chat.",
                onOpenSettings = { openAppSettings(context) },
                onDismiss = { cameraDenied = false },
            )
        }

        SnackbarHost(hostState = snackbar)
        }
    }

    // ── sheets & dialogs ─────────────────────────────────────────────

    reactionGallerySession?.let { epoch ->
        ModalBottomSheet(onDismissRequest = { reactionGallerySession = null }, sheetState = rememberModalBottomSheetState()) {
            Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal = 20.dp, vertical = 8.dp)) {
                Text("Reaction objects", style = MaterialTheme.typography.titleLarge)
                Text("Send a separate reaction without replacing your draft.", style = MaterialTheme.typography.bodySmall)
                app.pulse.ui.media.ExplosiveEmojiPicker(MaterialTheme.colorScheme.onSurface,
                    enabled = !anonNext && state.editing == null && !recording && !slowBlocked) { emoji ->
                    if (reactionGallerySession == epoch &&
                        lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                        viewModel.roomPresenceSession() == epoch) viewModel.sendEmojiPop(emoji, epoch)
                    reactionGallerySession = null
                }
                app.pulse.ui.media.ReactionObject.entries.forEach { reaction ->
                    Row(Modifier.fillMaxWidth().padding(vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                        app.pulse.ui.media.ReactionObjectPoster(reaction, Modifier.size(52.dp))
                        Spacer(Modifier.width(10.dp))
                        Text(reaction.title, modifier = Modifier.weight(1f))
                        TextButton(
                            enabled = !anonNext && state.editing == null && !recording && !slowBlocked,
                            onClick = {
                                if (reactionGallerySession == epoch &&
                                    lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                                    viewModel.roomPresenceSession() == epoch) {
                                    reactionGallerySession = null
                                    viewModel.sendReactionObject(reaction, epoch)
                                } else reactionGallerySession = null
                            },
                            modifier = Modifier.semantics { contentDescription = "Send ${reaction.title}" },
                        ) { Text("Send") }
                    }
                }
            }
        }
    }
    if (attachOpen) {
        AttachSheet(
            onDismiss = { attachOpen = false; attachEffectsOpen = false },
            onAudio = {
                attachOpen = false
                audioReview = viewModel.captureRoomAttachmentSelection()
                if (audioReview != null) try { audioPicker.launch(app.pulse.core.media.AnuxeveAudioAttachment.pickerTypes) }
                catch (_: Exception) { audioReview = null; viewModel.notify("Audio picker is unavailable.", isError = true) }
            },
            onGif = {
                attachOpen = false
                gifReview = viewModel.captureRoomAttachmentSelection()
                if (gifReview != null) try { gifPicker.launch(arrayOf("image/gif")) }
                catch (_: Exception) { gifReview = null; viewModel.notify("GIF picker is unavailable.", isError = true) }
            },
            onPhoto = {
                attachOpen = false
                photoReview = viewModel.captureRoomAttachmentSelection(pickerQuality)
                if (photoReview != null) try { photoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) }
                catch (_: Exception) { photoReview = null; viewModel.notify("Photo picker is unavailable.", isError = true) }
            },
            onCamera = {
                attachOpen = false
                onCameraCapture()
            },
            onDocument = {
                attachOpen = false
                documentReview = viewModel.captureRoomAttachmentSelection()
                if (documentReview != null) try { documentPicker.launch(PulseMedia.DOCUMENT_MIME_ARRAY) }
                catch (_: Exception) { documentReview = null; viewModel.notify("Document picker is unavailable.", isError = true) }
            },
            // R1-W2F F-MD-07 - one-shot fix → confirm sheet → kind:"location" row.
            onLocation = {
                attachOpen = false
                openLocationReview()
            },
            onPoll = {
                attachOpen = false
                pollBuilderOpen = true
            },
            onWhiteboard = { attachOpen = false; viewModel.openWhiteboard() },
            onRedPacket = { attachOpen = false; viewModel.openRedPacket() },
            onEvents = { attachOpen = false; viewModel.openEvents() },
            onGame = { attachOpen = false; viewModel.openGame() },
            onTournament = {
                attachOpen = false
                if (viewModel.isGroup) viewModel.openTournament() else viewModel.notifySticky("Tournaments are for groups only")
            },
            onKanban = { attachOpen = false; viewModel.openKanban() },
            // ── R4-B item 2 - Express rows ──
            effectsOpen = attachEffectsOpen,
            whisperAvailable = conversation?.kind == Conversation.Kind.DM && !dmBlocked && state.editing == null &&
                state.staged == null && !recording && !anonNext && maskSessionBinding != null,
            onToggleEffects = { attachEffectsOpen = !attachEffectsOpen },
            onPickEffect = { effect ->
                attachOpen = false
                attachEffectsOpen = false
                if (effect == "explosive" || effect == "whisperline" || effect == "magic" || effect == "soundword") {
                    // Choosing the effect only prepares it. The send button
                    // remains the single action that submits the edited draft.
                    val command = "/effects $effect"
                    if (!draft.equals(command, ignoreCase = true) &&
                        !draft.startsWith("$command ", ignoreCase = true)) {
                        draft = "$command $draft"
                        viewModel.onDraftChanged(draft)
                    }
                } else if (draft.isNotBlank()) {
                    // The /effects outcome machine, reused verbatim: a draft
                    // rides the effect-flagged send (sendCurrentDraft's
                    // Outcome.Effect branch).
                    val submitted = draft
                    draft = ""
                    viewModel.sendEffect(effect, submitted, onRejected = {
                        if (draft.isBlank()) { draft = submitted; viewModel.onDraftChanged(submitted) }
                    })
                } else {
                    // Empty draft → stage the command; the existing slash
                    // machine sends it on the next send tap (web arms the
                    // effect - Android stages it visibly, honest parity).
                    draft = "/effects $effect "
                    viewModel.onDraftChanged(draft)
                }
            },
            onReactionObjects = {
                val epoch = viewModel.roomPresenceSession()
                if (epoch != null && !anonNext && state.editing == null && !recording) {
                    attachOpen = false
                    attachEffectsOpen = false
                    reactionGallerySession = epoch
                } else viewModel.notify("Finish the current action before choosing a reaction object.", isError = true)
            },
            onStickers = {
                attachOpen = false
                attachEffectsOpen = false
                stickerOpen = true
            },
            onScheduleSend = {
                attachOpen = false
                attachEffectsOpen = false
                val text = draft.trim()
                if (text.isEmpty()) {
                    // Web Schedule tile copy verbatim (chat-room.tsx:2615).
                    viewModel.notify("Type the message first, then schedule it")
                } else {
                    scheduleDraft = text
                    schedulePresentation = java.util.UUID.randomUUID(); scheduleOpen = true
                }
            },
            onScheduledSends = {
                attachOpen = false
                attachEffectsOpen = false
                scheduledOpen = true
            },
            // Group-gated like the composer toggle (web groupOnly parity):
            // null in DMs hides the row entirely. Both entries flip the SAME
            // VM anonNext state - one source of truth.
            onIncognito = if (conversation?.isGroupish == true && !conversationId.startsWith("g_")) {
                {
                    attachOpen = false
                    attachEffectsOpen = false
                    haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                    viewModel.toggleIncognito()
                }
            } else {
                null
            },
        )
    }

    // R2-A item 5 - the palette's sticker / schedule / help hosts (the
    // composables existed since R1-W2A; the palette pick now opens them with
    // REAL send/schedule paths).
    if (stickerOpen) {
        StickerPickerSheet(
            onDismiss = { stickerOpen = false },
            onPick = { emoji, pack ->
                stickerOpen = false
                viewModel.sendSticker(emoji, pack)
            },
        )
    }
    if (scheduleOpen) {
        ScheduleSheet(
            draft = scheduleDraft.orEmpty(),
            busy = scheduledBusy,
            onDismiss = { scheduleOpen = false; schedulePresentation = null },
            onSchedule = schedule@ { iso ->
                if (anonNext || state.replyTo != null || state.editing != null || activeTopicId != null) {
                    viewModel.notify("Scheduling supports plain named messages only. Clear anonymous mode, reply, edit or topic first.")
                    return@schedule
                }
                val submitted = scheduleDraft.orEmpty()
                val receipt = draftState.capture()
                val presentation = schedulePresentation
                viewModel.scheduleSend(submitted, iso) {
                    if (scheduleOpen && presentation != null && schedulePresentation == presentation) {
                        if (draftState.matches(receipt) && draft.trim().removePrefix("/schedule").trim() == submitted.trim()) {
                            draft = ""; viewModel.onDraftChanged("")
                        }
                        scheduleOpen = false; scheduleDraft = null; schedulePresentation = null
                    }
                }
            },
        )
    }
    // R3-B item 3 - the scheduled sends manager (consumes the VM's
    // `scheduled` StateFlow; cancel rides the existing cancelScheduled).
    if (scheduledOpen) {
        ScheduledSendsSheet(
            items = scheduledItems,
            loading = scheduledLoading,
            error = scheduledError,
            busy = scheduledBusy,
            onRetry = viewModel::loadScheduled,
            onCancel = { scheduledId -> viewModel.cancelScheduled(scheduledId) },
            onDismiss = { scheduledOpen = false },
        )
    }
    if (helpOpen) {
        SlashHelpDialog(onDismiss = { helpOpen = false })
    }

    // R6 - M2: quick-phrase manager (F-MS-29). Add/delete ride the VM funcs
    // (repo.addPhrase/deletePhrase - GET/POST/DELETE /api/users/{id}/phrases);
    // the rail refreshes through the same VM state the composer chips render.
    if (viewModel.phrasesOpen) {
        androidx.compose.runtime.key(viewerId) {
            PhrasesSheet(
                phrases = phrases,
                busy = phrasesBusy,
                onDismiss = { viewModel.closePhrases() },
                onAdd = viewModel::addPhrase,
                onEdit = viewModel::editPhrase,
                onDelete = viewModel::deletePhrase,
            )
        }
    }

    // R1-W2F F-MD-07 - location confirm sheet (fix lives in the VM; dismissal
    // detaches any still-running one-shot listener).
    locationReview?.takeIf { locationOpen }?.let { review ->
        LocationShareSheet(
            onOpenSettings = { openAppSettings(context) },
            canReview = { locationOpen && locationReview === review && viewModel.ownsRoomPin(review) },
            destination = review.topicId?.let { id -> topics.firstOrNull { it.id == id }?.name ?: "Original topic" } ?: "Main chat",
            onConfirm = { pin, label, stillPresented ->
                viewModel.sendRoomPin(review, pin, label) {
                    stillPresented() && !privacyHidden && !pipOverlayOpen &&
                        lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
                }
            },
            onDismiss = { locationOpen = false; locationReview = null },
        )
    }

    // R1-W2F F-FX-05 - per-conversation theme picker (wallpaper + tint).
    if (themeOpen) {
        ConvThemeSheet(
            globalWallpaper = prefs.wallpaper ?: "none",
            roomId = conversationId,
            review = viewModel::reviewConvTheme,
            commit = viewModel::applyReviewedConvTheme,
            retry = viewModel::retryConvTheme,
            onDismiss = { themeOpen = false },
        )
    }

    if (pollBuilderOpen) {
        val submitPoll = remember(viewModel, viewerId) { viewModel.pollSubmission() }
        PollBuilderSheet(
            onDismiss = { pollBuilderOpen = false },
            onCreate = { question, options ->
                submitPoll(question, options)
            },
        )
    }

    // ── Wave 7 sheet hosts ──────────────────────────────────────────
    if (viewModel.redPacketOpen) {
        RedPacketSheet(
            onDismiss = { viewModel.redPacketOpen = false },
            onSend = { total, count, note -> viewModel.createRedPacket(total, count, note) },
        )
    }
    if (viewModel.gameOpen) {
        GameSheet(
            members = viewModel.roomMembers().filter { it.first != viewerId },
            onDismiss = { viewModel.gameOpen = false },
            onCreate = { opponentId -> viewModel.createGame(opponentId) },
        )
    }
    if (viewModel.tournamentOpen) {
        TournamentSheet(
            onDismiss = { viewModel.tournamentOpen = false },
            onCreate = { name -> viewModel.createTournament(name) },
        )
    }
    if (viewModel.kanbanOpen) {
        androidx.compose.runtime.key(viewerId, viewModel.conversationId) {
            val binding = remember(viewModel, viewerId, viewModel.conversationId) { viewModel.bindKanbanBoard() }
            KanbanSheet(
                conversationId = viewModel.conversationId,
                viewerId = viewerId ?: "",
                isAdmin = viewModel.isAdmin(),
                prefillTitle = viewModel.kanbanSourceTitle,
                loadBoard = { binding?.kanbanBoard(viewModel.conversationId)?.getOrNull() },
                onAddCard = { title, column, assigneeId ->
                    binding?.let { viewModel.createKanbanCard(title, column, assigneeId, binding = it) } ?: false
                },
                onEditCard = { card, title, assignee, clear, lane ->
                    binding?.editReviewedKanban(card, title = title, assigneeId = assignee, clearAssignee = clear, column = lane)?.isSuccess == true
                },
                onDeleteCard = { card -> binding?.deleteReviewedKanban(card)?.isSuccess == true },
                onDismiss = { viewModel.closeKanban() },
            )
        }
    }
    if (viewModel.whiteboardOpen) {
        androidx.compose.runtime.key(viewerId, viewModel.conversationId) {
            val scope = androidx.compose.runtime.rememberCoroutineScope()
            val board = remember(viewModel, viewerId, viewModel.conversationId) {
                viewModel.whiteboardSession(scope, viewerId.orEmpty())
            }
            WhiteboardSheet(board, viewerId.orEmpty(), onDismiss = { viewModel.whiteboardOpen = false })
        }
    }
    if (viewModel.eventsOpen) {
        androidx.compose.runtime.key(viewerId, viewModel.conversationId) {
            EventsSheet(
                conversationId = viewModel.conversationId,
                viewerId = viewerId ?: "",
                isAdmin = viewModel.isAdmin(),
                load = { viewModel.events(viewModel.conversationId) },
                loadHistory = { viewModel.eventHistory(it) },
                onCreate = { title, iso, desc, loc -> viewModel.createEvent(title, iso, desc, loc) },
                onRsvp = { eventId, status -> viewModel.rsvp(eventId, status) },
                onCheckin = { eventId -> viewModel.checkin(eventId) },
                onDelete = { eventId -> viewModel.deleteEvent(eventId) },
                onDismiss = { viewModel.eventsOpen = false },
            )
        }
    }
    if (viewModel.remindersOpen) {
        androidx.compose.runtime.key(viewerId, viewModel.conversationId) {
            RemindersSheet(
                viewerId = viewerId ?: "",
                load = { viewModel.reminders() },
                onCreate = { note, iso, anchor -> viewModel.createReminder(note, iso, anchor) },
                onResolve = { id -> viewModel.resolveReminder(id) },
                onDelete = { id -> viewModel.deleteReminder(id) },
                // R7 item 4 - web REMINDER_JUMP_EVENT parity (reminders-sheet.tsx
                // jump()): dismiss the sheet, then jump to the anchored message -
                // this room's engine (flash + bounded expansion) or another room
                // via the jump-payload nav route.
                onJump = { r ->
                    viewModel.remindersOpen = false
                    val mid = r.messageId
                    when {
                        mid.isNullOrBlank() -> {}
                        r.conversationId == viewModel.conversationId -> viewModel.jumpTo(mid)
                        else -> onJumpToRoom(r.conversationId, mid)
                    }
                },
                anchoredMessageId = viewModel.reminderAnchor.value,
                onDismiss = { viewModel.remindersOpen = false },
            )
        }
    }

    if (viewModel.leaderboardOpen) {
        LeaderboardSheet(
            loadRoom = { viewModel.leaderboard(viewModel.conversationId) },
            onDismiss = { viewModel.leaderboardOpen = false },
        )
    }
    viewModel.redPacketDetailId?.let { packetId ->
        val detail = remember(packetId) { mutableStateOf<app.pulse.protocol.RedPacketDetailDto?>(null) }
        LaunchedEffect(packetId) { detail.value = viewModel.redPacketDetail(packetId) }
        detail.value?.let { d ->
            ModalBottomSheet(
                onDismissRequest = { viewModel.redPacketDetailId = null },
                sheetState = rememberModalBottomSheetState(),
            ) {
                RedPacketDetailSheetBody(detail = d)
            }
        }
    }

    actionTarget?.let { target ->
        // R3-B item 6 - web onSettled parity: the sheet stays open (row
        // spinning) while the kanban round-trip runs, then closes.
        var taskInFlight by remember { mutableStateOf(false) }
        LaunchedEffect(taskPending) {
            when {
                taskPending -> taskInFlight = true
                taskInFlight -> {
                    taskInFlight = false
                    actionTarget = null
                }
            }
        }
        MessageActionSheet(
            message = target,
            isMine = target.authorId == viewerId,
            canThread = target.threadRootId == null && !target.isDeleted,
            pinned = target.pinnedAt != null,
            onDismiss = { actionTarget = null },
            onReact = { emoji ->
                viewModel.react(target, emoji)
                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                actionTarget = null
            },
            onReply = {
                viewModel.setReplyTo(target)
                actionTarget = null
            },
            onReplyInThread = {
                actionTarget = null
                onOpenThread(conversationId, target.id, null)
            },
            onEdit = {
                viewModel.beginEdit(target)
                actionTarget = null
            },
            onCopy = {
                val live = viewModel.messages.value.firstOrNull { it.id == target.id && it.conversationId == conversationId }
                if (viewerId == viewModel.viewerId && lifecycleOwner.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                    live != null && live.mayCopyReviewedBody(target, viewerId)) {
                    SensitiveClipboard.copy(context, "message", live.body)
                    viewModel.notify("Copied to clipboard")
                } else viewModel.notify("This message can't be copied", isError = true)
                actionTarget = null
            },
            onTogglePin = {
                viewModel.toggleMessagePin(target)
                actionTarget = null
            },
            onToggleSave = {
                viewModel.saveMessage(target.id)
                actionTarget = null
            },
            onForward = {
                if (target.mayPrepareForward()) forwardTarget = target
                else viewModel.notify("This message can't be forwarded", isError = true)
                actionTarget = null
            },
            onShare = target.filePath?.takeIf { it.isNotBlank() }?.let {
                { viewModel.openFile(target, share = true) }
            },
            onDelete = if (target.authorId == viewerId && !target.isDeleted) {
                { deleteTarget = target; actionTarget = null }
            } else {
                null
            },
            onInfo = if (target.authorId == viewerId) {
                { infoTarget = target; actionTarget = null }
            } else {
                null
            },
            onAddToBoard = {
                viewModel.addMessageToBoard(target.id)
                actionTarget = null
            },
            // R3-B item 6 - web "Convert to task": one-shot POST
            // { userId, messageId } → /api/conversations/{id}/kanban.
            onConvertToTask = if (target.kind == Message.Kind.TEXT && !target.isDeleted && target.threadRootId == null) {
                {
                    viewModel.convertMessageToTask(target.id)
                }
            } else {
                null
            },
            taskPending = taskPending,
            onRemindMe = {
                viewModel.remindMe(target.id)
                actionTarget = null
            },
            // R1-W2F F-MD-06 - Translate (text rows only; the server rejects
            // the rest with its honest copy anyway).
            onTranslate = if (target.kind == Message.Kind.TEXT && target.allowsDetachedInteractionBody && !target.isDeleted && target.body.isNotBlank()) {
                {
                    viewModel.translateMessage(target.id)
                    actionTarget = null
                }
            } else {
                null
            },
            alreadyTranslated = target.id in translated,
        )
    }

    forwardTarget?.let { source ->
        val forwardScope = remember(source, viewerId, viewModel) { viewModel.bindMessageForward(source) }
        ForwardSheet(
            conversations = conversations,
            onDismiss = { forwardTarget = null },
            onSend = { targets ->
                viewModel.forwardTo(forwardScope, source, targets, viewerId)
            },
        )
    }

    infoTarget?.let { target ->
        var exactReaders by remember(target.id, viewModel, viewerId, prefs.readReceipts) { mutableStateOf<List<String>?>(null) }
        LaunchedEffect(target.id, lifecycleOwner, viewModel, viewerId, prefs.readReceipts) {
            lifecycleOwner.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
                try {
                    viewModel.messageInfoReadState(target.id).collect { proof ->
                        if (proof?.available == false && infoTarget?.id == target.id) infoTarget = null
                        exactReaders = proof?.memberships
                    }
                } finally { exactReaders = null }
            }
        }
        val current = messages.firstOrNull { it.id == target.id }
        if (current == null) {
            LaunchedEffect(target.id) { infoTarget = null }
        } else MessageInfoSheet(
            message = current,
            conversation = conversation,
            viewerId = viewerId,
            showReceipts = prefs.readReceipts == true,
            exactReaders = exactReaders,
            onDismiss = { infoTarget = null },
        )
    }

    // R6 - M1: the reaction chip tap/long-press already armed `whoReactedFor`
    // (D27); this host finally renders it. The toggle button rides the SAME
    // VM react() toggle path as the quick-reaction grid (iOS WhoReactedSheet
    // parity - the roster can toggle your own reaction from the list).
    whoReactedFor?.let { (reactedMessage, reactedEmoji) ->
        WhoReactedSheet(
            message = reactedMessage,
            conversation = conversation,
            emoji = reactedEmoji,
            viewerId = viewerId,
            onDismiss = { whoReactedFor = null },
            onToggle = { emoji ->
                viewModel.react(reactedMessage, emoji)
                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                whoReactedFor = null
            },
        )
    }

    deleteTarget?.let { target ->
        DeleteMessageDialog(
            message = target,
            onConfirm = {
                viewModel.deleteMessage(target,ownDeletion.begin(target.id))
                deleteTarget = null
            },
            onDismiss = { deleteTarget = null },
        )
    }

    lightboxTarget?.let { target ->
        ImageLightbox(message = target, secure = screenPrivacyOn, oncePhoto = oncePhoto, onDismiss = {
            lightboxTarget = null; oncePhoto = null
        })
    }

    if (pinsOpen) {
        PinsDialog(
            pins = state.pins,
            // Section 13 item 11 - pinned rows show message content inside a
            // dialog window; they ride the same room screen-privacy state.
            secure = screenPrivacyOn,
            onJump = { pin ->
                pinsOpen = false
                viewModel.openReviewedPin(pin)
            },
            onDismiss = { pinsOpen = false },
        )
    }

    // Wave 6 - DM safety-number sheet (12×5 digits, settle-confirmed verify).
    safety?.let { current ->
        SafetyNumberSheetHost(safety = current, onDismiss = viewModel::closeSafety, onVerify = viewModel::verifySafety,
            onReset = viewModel::unverifySafety, onRetry = { viewModel.loadSafety(current.peerId) })
    }
}

/** Prioritize visible thread roots, and warm a bounded newest neighborhood. */
@Composable
fun signedThreadRootCandidates(messages: List<Message>, list: androidx.compose.foundation.lazy.LazyListState, includeDeleted: Boolean = false): List<String> {
    val eligible = remember(messages, includeDeleted) {
        messages.filter { it.threadRootId == null && (includeDeleted || !it.isDeleted) && !it.id.startsWith("local_") }
    }
    val visible by remember(list) {
        androidx.compose.runtime.derivedStateOf { list.layoutInfo.visibleItemsInfo.mapNotNull { it.key as? String }.toSet() }
    }
    return remember(eligible, visible) {
        val priority = eligible.filter { it.id in visible }.map { it.id }
        (priority + eligible.takeLast(36).map { it.id }).distinct().take(48)
    }
}

// ── timeline model ───────────────────────────────────────────────────

internal sealed interface TimelineRow {
    val key: String

    /** Calendar-day separator pill. */
    data class Day(val iso: String, val label: String) : TimelineRow {
        override val key: String get() = "day-$iso"
    }

    /** R2-A item 4 - the unread divider (anchored at the first unread row). */
    object Unread : TimelineRow {
        override val key: String get() = "unread-divider"
    }

    /**
     * A river message (thread replies never reach this list).
     * R7 item 1 - [head] opens a visual cluster (sender label renders only
     * here), [tail] closes one (web chat-room.tsx:1376-1393 cluster parity).
     */
    data class Msg(
        val message: Message,
        val head: Boolean = true,
        val tail: Boolean = true,
    ) : TimelineRow {
        override val key: String get() = message.id
    }
}

/**
 * Asc rows with a centered day pill wherever the calendar date changes.
 * R2-A item 4 - [unreadAnchorMs] (the viewer's pre-open read watermark, null
 * = no divider) inserts an [TimelineRow.Unread] row before the first OTHER
 * person's non-deleted message newer than the watermark (web chat-room.tsx
 * buildTimeline unreadDividerPlaced parity).
 */
internal fun buildTimelineRows(
    messages: List<Message>,
    unreadAnchorMs: Long? = null,
    viewerId: String? = null,
    firstUnreadMessageId: String? = null,
): List<TimelineRow> {
    val rows = mutableListOf<TimelineRow>()
    var lastIso: String? = null
    var dividerPlaced = unreadAnchorMs == null && firstUnreadMessageId == null
    // R7 item 1 - the pure clustering kernel (web chat-room.tsx:1376-1393):
    // head = sender-label row, tail = closes the run. Thread replies are
    // already excluded upstream (ChatRoomViewModel filters threadRootId !=
    // null - web `parentId !== null` filter parity), deleted rows stay.
    val clusterFlags = app.pulse.protocol.PulseClusterKernel.flags(
        messages.map { m ->
            app.pulse.protocol.PulseClusterKernel.Entry(
                id = m.id,
                senderId = m.authorId,
                createdAtMs = PulseTime.epochMs(m.createdAt),
                anon = m.anon,
                anonAlias = m.anonAlias,
            )
        },
    )
    for (message in messages) {
        val t = PulseTime.parse(message.createdAt)
        val iso = t?.atZoneSameInstant(java.time.ZoneId.systemDefault())?.toLocalDate()?.toString()
        if (iso != null && iso != lastIso) {
            rows += TimelineRow.Day(iso, PulseTime.dayChip(message.createdAt))
            lastIso = iso
        }
        if (!dividerPlaced &&
            !message.isOutgoingFor(viewerId) &&
            !message.isDeleted &&
            (if (firstUnreadMessageId != null) message.id == firstUnreadMessageId else
                unreadAnchorMs != null && (PulseTime.parse(message.createdAt)?.toInstant()?.toEpochMilli() ?: 0L) > unreadAnchorMs)
        ) {
            rows += TimelineRow.Unread
            dividerPlaced = true
        }
        val flags = clusterFlags[message.id]
        rows += TimelineRow.Msg(message, head = flags?.head ?: true, tail = flags?.tail ?: true)
    }
    return rows
}

@Composable
private fun DaySeparator(label: String, modifier: Modifier = Modifier) {
    // EMB: plain centered hairline text, no chip (spec item 6).
    Box(modifier.fillMaxWidth().padding(vertical = 4.dp), contentAlignment = Alignment.Center) {
        Text(
            label,
            fontSize = 11.sp,
            fontWeight = FontWeight.Medium,
            color = Color.White.copy(alpha = 0.40f),
        )
    }
}

/** R2-A item 4 - the unread divider (web chat-room.tsx UnreadDivider). */
@Composable
internal fun UnreadDivider(modifier: Modifier = Modifier) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    Row(
        modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(
            Modifier
                .weight(1f)
                .height(1.dp)
                .background(roomInk.glassRule),
        )
        Text(
            "Unread messages",
            fontSize = 10.5.sp,
            fontWeight = FontWeight.Bold,
            color = EmberPalette.Signal,
            modifier = Modifier.padding(horizontal = 10.dp),
        )
        Box(
            Modifier
                .weight(1f)
                .height(1.dp)
                .background(roomInk.glassRule),
        )
    }
}

@Composable
private fun PinnedBanner(pin: Message, onJump: () -> Unit, onOpenAll: () -> Unit) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    Surface(
        shape = RoundedCornerShape(14.dp),
        color = roomInk.card,
        border = androidx.compose.foundation.BorderStroke(1.dp, roomInk.rule),
        modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 4.dp),
    ) {
        Row(
            Modifier
                .fillMaxWidth()
                .clickable(onClick = onJump)
                .padding(horizontal = 14.dp, vertical = 6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                PulseIcons.Pin,
                contentDescription = "Pinned message",
                tint = roomInk.action,
                modifier = Modifier.size(14.dp),
            )
            Spacer(Modifier.width(8.dp))
            Column(Modifier.weight(1f)) {
                Text(
                    pin.displayAuthorName,
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.SemiBold,
                    color = roomInk.action,
                    maxLines = 1,
                )
                Text(
                    pin.interactionPreview ?: pin.body.ifBlank { if (pin.imagePath != null) "Photo" else "Document - ${pin.fileName ?: "file"}" },
                    style = MaterialTheme.typography.bodySmall,
                    color = Color.White.copy(alpha = 0.70f),
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            IconButton(onClick = onOpenAll, modifier = Modifier.size(30.dp)) {
                Icon(
                    PulseIcons.Search,
                    contentDescription = "All pinned messages",
                    tint = roomInk.action,
                    modifier = Modifier.size(16.dp),
                )
            }
        }
    }
}

/** Expandable room search; loading, failure and confirmed results are distinct. */
@Composable
private fun RoomSearchBar(
    query: String,
    results: List<app.pulse.domain.model.MessageHit>,
    searching: Boolean,
    topicSelected: Boolean,
    confirmed: Boolean,
    hasMore: Boolean,
    error: String?,
    onMore: () -> Unit,
    onRetry: () -> Unit,
    onQueryChange: (String) -> Unit,
    onClose: () -> Unit,
    onOpenHit: (app.pulse.domain.model.MessageHit) -> Unit,
) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    Surface(
        color = roomInk.card,
        border = androidx.compose.foundation.BorderStroke(1.dp, roomInk.rule),
        shape = RoundedCornerShape(14.dp),
        modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 4.dp),
    ) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 8.dp)) {
            BasicField(
                value = query,
                onValueChange = onQueryChange,
                placeholder = if (topicSelected) "Search this topic…" else "Search this conversation…",
                leading = {
                    Icon(PulseIcons.Search, contentDescription = null, tint = Color.White.copy(alpha = 0.45f), modifier = Modifier.size(16.dp))
                },
                modifier = Modifier.fillMaxWidth(),
            )
            Row(
                Modifier.fillMaxWidth().padding(top = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    when {
                        query.isBlank() -> "Enter words or a filename."
                        searching -> "Searching…"
                        error != null -> error
                        confirmed && results.isEmpty() && !hasMore -> "No matches"
                        !confirmed -> "Enter a search to see matches."
                        else -> "${results.size} ${if (results.size == 1) "match" else "matches"}"
                    },
                    style = MaterialTheme.typography.labelSmall,
                    color = Color.White.copy(alpha = 0.45f),
                    modifier = Modifier.weight(1f),
                )
                Text(
                    "Close",
                    style = MaterialTheme.typography.labelMedium,
                    color = roomInk.action,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier
                        .clip(RoundedCornerShape(8.dp))
                        .clickable(onClick = onClose)
                        .padding(horizontal = 8.dp, vertical = 4.dp),
                )
            }
            if (results.isNotEmpty()) {
                LazyColumn(
                    Modifier
                        .fillMaxWidth()
                        .height(300.dp)
                        .padding(top = 4.dp),
                    verticalArrangement = Arrangement.spacedBy(4.dp),
                ) {
                    items(results, key = { it.id }) { hit ->
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(12.dp))
                                .clickable { onOpenHit(hit) }
                                .padding(horizontal = 10.dp, vertical = 8.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp),
                        ) {
                            PulseAvatar(name = hit.senderName, colorHex = hit.senderColor, size = 32.dp)
                            Column(Modifier.weight(1f)) {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Text(
                                        hit.senderName,
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.SemiBold,
                                        color = Color.White,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                        modifier = Modifier.weight(1f, fill = false),
                                    )
                                    Spacer(Modifier.width(6.dp))
                                    Text(
                                        PulseTime.dayChip(hit.createdAt) + " · " + PulseTime.clock(hit.createdAt),
                                        fontSize = 10.sp,
                                        color = Color.White.copy(alpha = 0.40f),
                                    )
                                }
                                Text(
                                    snippetAnnotated(
                                        hit.content.ifBlank { hit.fileName ?: "Attachment" },
                                        query,
                                    ),
                                    fontSize = 13.sp,
                                    color = Color.White.copy(alpha = 0.55f),
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                            }
                        }
                    }
                }
            }
            if (error != null && query.trim().length <= 64) {
                TextButton(onClick = onRetry, enabled = !searching) { Text("Retry") }
            } else if (hasMore) {
                TextButton(onClick = onMore, enabled = !searching) { Text("More results") }
            }
        }
    }
}

/**
 * Attach sheet - photo picker, camera capture (D30), system document or poll
 * builder (spec row 9 + Wave 2).
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun AttachSheet(
    onDismiss: () -> Unit,
    onPhoto: () -> Unit,
    onGif: () -> Unit,
    onAudio: () -> Unit,
    onCamera: () -> Unit,
    onDocument: () -> Unit,
    // R1-W2F F-MD-07 - share a live pin (one-shot fix → confirm sheet).
    onLocation: () -> Unit,
    onPoll: () -> Unit,
    onWhiteboard: () -> Unit,
    onRedPacket: () -> Unit,
    onEvents: () -> Unit,
    onGame: () -> Unit,
    onTournament: () -> Unit,
    onKanban: () -> Unit,
    // R4-B item 2 - the web tray's Express group (chat-room.tsx:2752-2800).
    // Discoverability only: every row opens/toggles an EXISTING engine.
    effectsOpen: Boolean,
    whisperAvailable: Boolean,
    onToggleEffects: () -> Unit,
    onPickEffect: (String) -> Unit,
    onReactionObjects: () -> Unit,
    onStickers: () -> Unit,
    onScheduleSend: () -> Unit,
    onScheduledSends: () -> Unit,
    /** null in DMs - group-gated exactly like the composer incognito toggle. */
    onIncognito: (() -> Unit)?,
) {
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        val seasonal = app.pulse.ui.LocalPulseUiTheme.current.isSeasonal
        val expressive = if (seasonal) MaterialTheme.colorScheme.secondary else PulsePalette.Violet
        val connectionInk = if (seasonal) MaterialTheme.colorScheme.primary else PulsePalette.Emerald
        // The final rows must remain reachable with a half sheet, landscape, or the largest text.
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState())) {
            SheetAction(PulseIcons.ImageIcon, "Photo", onPhoto)
            SheetAction(PulseIcons.ImageIcon, "GIF from device", onGif)
            SheetAction(PulseIcons.Paperclip,"Audio file",onAudio)
            // D30 - take a full-resolution shot with the system camera app; the
            // file flows through the same ≤1280px JPEG upload path as "Photo".
            SheetAction(PulseIcons.Camera, "Camera", onCamera)
            SheetAction(PulseIcons.File, "Document", onDocument)
            // R1-W2F F-MD-07 - wire kind whitelist carries "location" with the
            // payload blob {lat,lng,label} (web/iOS parity).
            SheetAction(PulseIcons.MapPin, "Location", onLocation, tint = connectionInk)
            SheetAction(PulseIcons.Poll, "Poll", onPoll, tint = connectionInk)
            // ── Wave 7 palette (web chat-room.tsx:2519-2634 order) ──
            SheetAction(PulseIcons.Pencil, "Whiteboard", onWhiteboard)
            SheetAction(PulseIcons.Gift, "Red packet", onRedPacket)
            SheetAction(PulseIcons.Calendar, "Events", onEvents)
            SheetAction(PulseIcons.Gamepad, "Game", onGame)
            SheetAction(PulseIcons.Trophy, "Tournament", onTournament)
            SheetAction(PulseIcons.Columns, "Kanban", onKanban)

            // ── R4-B item 2 - Express (web tray group verbatim label) ──
            Text(
                "EXPRESS",
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.2.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(start = 24.dp, top = 8.dp, bottom = 2.dp),
            )
            // Effects submenu - the web tray's inline effect chips
            // (chat-room.tsx:4992-5025): confetti | lasers | echo | sparkles,
            // each routing into the SAME outcome machine as the /effects slash.
            if (effectsOpen) {
                androidx.compose.foundation.layout.BoxWithConstraints(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp),
                ) {
                    val chipWidth = with(LocalDensity.current) { 58.sp.toDp() } + 32.dp
                    val columns = when {
                        maxWidth >= chipWidth * 4 + 24.dp -> 4
                        maxWidth >= chipWidth * 2 + 8.dp -> 2
                        else -> 1
                    }
                    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        listOf("confetti", "lasers", "echo", "sparkles").chunked(columns).forEach { line ->
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                line.forEach { effect ->
                                    Surface(
                                        shape = RoundedCornerShape(18.dp),
                                        color = expressive.copy(alpha = .09f),
                                        border = androidx.compose.foundation.BorderStroke(1.dp, expressive.copy(alpha = .46f)),
                                        modifier = Modifier.weight(1f),
                                    ) {
                                        Row(
                                            Modifier.clickable(role = Role.Button, onClickLabel = "Use the $effect effect",
                                                onClick = { onPickEffect(effect) })
                                                .heightIn(min = 48.dp).padding(horizontal = 6.dp, vertical = 4.dp),
                                            verticalAlignment = Alignment.CenterVertically,
                                            horizontalArrangement = Arrangement.Center,
                                        ) {
                                            Icon(PulseIcons.Sparkle, contentDescription = null,
                                                tint = expressive, modifier = Modifier.size(13.dp))
                                            Spacer(Modifier.width(4.dp))
                                            Text(effect, style = MaterialTheme.typography.labelLarge, color = expressive)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                SheetAction(PulseIcons.Sparkle, "SoundWord", { onPickEffect("soundword") }, tint = expressive)
                SheetAction(PulseIcons.Sparkle, "Magic Gesture", { onPickEffect("magic") }, tint = expressive)
                SheetAction(PulseIcons.Sparkle, "Explosive letters", { onPickEffect("explosive") }, tint = expressive)
            }
            if (whisperAvailable) SheetAction(PulseIcons.PaperPlane, "Whisperline · private note", { onPickEffect("whisperline") }, tint = expressive)
            SheetAction(PulseIcons.Sparkle, "Effects", onToggleEffects, tint = expressive)
            SheetAction(PulseIcons.Sparkle, "Explosive emoji & objects", onReactionObjects, tint = expressive)
            SheetAction(PulseIcons.Smile, "Stickers", onStickers)
            SheetAction(PulseIcons.PaperPlane, "Schedule send", onScheduleSend)
            SheetAction(PulseIcons.Calendar, "Scheduled sends", onScheduledSends)
            if (onIncognito != null) {
                SheetAction(PulseIcons.EyeOff, "Incognito", onIncognito, tint = connectionInk)
            }
            Spacer(Modifier.height(28.dp))
        }
    }
}

// ── R1-W2F - F-FX-05 per-conversation theme picker ──────────────────────

/**
 * Web CONV_TINT_META swatch colors (the bg-*-500 Tailwind classes) - shared
 * by the picker chips and the room glow so they can never drift.
 */
private fun convTintSwatch(tint: String): Color = when (tint) {
    "emerald" -> Color(0xFF10B981)
    "rose" -> Color(0xFFF43F5E)
    "amber" -> Color(0xFFF59E0B)
    "violet" -> Color(0xFF8B5CF6)
    "teal" -> Color(0xFF14B8A6)
    else -> Color.Transparent
}

/**
 * Web applyConvTint parity - the tint REPLACES the top gradient stop over the
 * wallpaper (visible even on the `none` wallpaper); alphas mirror
 * CONV_TINT_META glow values (emerald/violet 0.17, rose/amber/teal 0.16).
 */
private fun convTintGlow(tint: String): Brush? {
    val color = when (tint) {
        "emerald" -> convTintSwatch(tint).copy(alpha = 0.17f)
        "rose" -> convTintSwatch(tint).copy(alpha = 0.16f)
        "amber" -> convTintSwatch(tint).copy(alpha = 0.16f)
        "violet" -> convTintSwatch(tint).copy(alpha = 0.17f)
        "teal" -> convTintSwatch(tint).copy(alpha = 0.16f)
        else -> return null
    }
    return Brush.verticalGradient(listOf(color, Color.Transparent))
}

private fun wallpaperLabel(token: String): String =
    app.pulse.ui.PulseWallpaper.TOKENS.firstOrNull { it.first == token }?.second ?: token

/**
 * R1-W2F F-FX-05 - per-conversation theme picker (web ConvThemePicker
 * parity, iMessage-style): the SAME wallpaper swatches the Wave-8 Appearance
 * picker renders (PulseWallpaper.TOKENS) + optional tint chips + "Reset to
 * default". Every tap confirms just the reviewed room; the sheet stays open so
 * another device's newer choice can be reviewed without overwriting other chats.
 */
@Composable
@OptIn(ExperimentalMaterial3Api::class)
internal fun ConvThemeSheet(
    globalWallpaper: String,
    roomId: String,
    review: suspend () -> Result<app.pulse.domain.model.ConvThemeReview>,
    commit: suspend (ConvTheme?, app.pulse.domain.model.ConvThemeReview) -> Result<app.pulse.domain.model.ConvThemeReview>,
    retry: suspend (app.pulse.domain.model.ConvThemeReview) -> Result<app.pulse.domain.model.ConvThemeReview>,
    onDismiss: () -> Unit,
) {
    val scope = rememberCoroutineScope()
    var busy by remember(roomId) { mutableStateOf(true) }
    var basis by remember(roomId) { mutableStateOf<app.pulse.domain.model.ConvThemeReview?>(null) }
    val current = basis?.value
    val effectiveWallpaper = current?.wallpaper ?: globalWallpaper
    var error by remember(roomId) { mutableStateOf<String?>(null) }
    var reviewAttempt by remember(roomId) { mutableStateOf(0) }
    suspend fun action(block: suspend () -> Result<app.pulse.domain.model.ConvThemeReview>): Result<app.pulse.domain.model.ConvThemeReview> = try { block() }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (failure: Exception) { Result.failure(failure) }
    LaunchedEffect(roomId, reviewAttempt) {
        busy = true; basis = null; error = null
        val result = action(review)
        basis = result.getOrNull()
        error = result.exceptionOrNull()?.message
        busy = false
    }
    val enabled = basis?.unconfirmed == false && !busy
    fun recover() {
        val original = basis ?: return
        if (busy) return
        busy = true; error = null
        scope.launch {
            val outcome = action { retry(original) }
            if (outcome.isSuccess) basis = outcome.getOrNull()
            else {
                basis = action(review).getOrNull() ?: original
                error = outcome.exceptionOrNull()?.message
            }
            busy = false
        }
    }
    fun apply(next: ConvTheme?) {
        if (!enabled || next == current) return
        val reviewed = basis ?: return
        busy = true; error = null
        scope.launch {
            val result = action { commit(next, reviewed) }
            result.getOrNull()?.let { basis = it } ?: run {
                basis = action(review).getOrNull() ?: reviewed.copy(unconfirmed = true)
            }
            error = result.exceptionOrNull()?.message
            busy = false
        }
    }
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp).padding(bottom = 26.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(PulseIcons.Palette, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
                Spacer(Modifier.width(8.dp))
                Text("Chat theme", fontSize = 17.sp, fontWeight = FontWeight.Bold)
            }
            Text(
                if (basis == null) {
                    "Current chat theme unavailable"
                } else if (current == null) {
                    "Following the Appearance default · ${wallpaperLabel(globalWallpaper)}"
                } else {
                    "Custom for this chat only"
                },
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 2.dp),
            )
            if (busy) Text("Confirming chat theme…", fontSize = 12.sp)
            if (basis?.unconfirmed == true) {
                Text("An earlier change is still unconfirmed.", fontSize = 12.sp)
                TextButton(onClick = ::recover, enabled = !busy) { Text("Confirm earlier change") }
            }
            error?.let { message ->
                Text(message, color = MaterialTheme.colorScheme.error, fontSize = 12.sp)
                TextButton(onClick = { reviewAttempt++ }, enabled = !busy) { Text("Refresh current choice") }
            }
            Spacer(Modifier.height(14.dp))
            Text(
                "WALLPAPER",
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.2.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.height(8.dp))
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                app.pulse.ui.PulseWallpaper.TOKENS.forEach { (id, name) ->
                    val selected = effectiveWallpaper == id
                    val quietPaper = app.pulse.ui.LocalPulseHighContrast.current
                    val paperArt = if (quietPaper) null else rememberRoomPaperArt(id, current?.tint)
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        modifier = Modifier
                            .clip(RoundedCornerShape(10.dp))
                            .clickable(enabled = enabled) { apply(ConvTheme(id, current?.tint)) }
                            .padding(2.dp),
                    ) {
                        Box(
                            Modifier
                                .size(46.dp)
                                .clip(RoundedCornerShape(12.dp))
                                .background(
                                    app.pulse.ui.PulseWallpaper.brush(id)
                                        ?: Brush.verticalGradient(
                                            listOf(MaterialTheme.colorScheme.surface, MaterialTheme.colorScheme.surface),
                                        ),
                                )
                                .drawBehind { if (!quietPaper) paintChatPaper(id, paperArt) }
                                .then(
                                    if (selected) {
                                        Modifier.border(2.dp, MaterialTheme.colorScheme.primary, RoundedCornerShape(12.dp))
                                    } else {
                                        Modifier
                                    },
                                ),
                            contentAlignment = Alignment.Center,
                        ) {
                            if (selected) {
                                Icon(PulseIcons.Check, contentDescription = "Selected", tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(16.dp))
                            }
                        }
                        Spacer(Modifier.height(4.dp))
                        Text(name, fontSize = 10.sp, color = if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
            Spacer(Modifier.height(14.dp))
            Text(
                "TINT",
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.2.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.height(8.dp))
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                // "No tint" clear chip (web Ban-button parity).
                val noTint = current?.tint == null
                Box(
                    Modifier
                        .size(40.dp)
                        .clip(CircleShape)
                        .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.6f))
                        .then(if (noTint) Modifier.border(2.dp, MaterialTheme.colorScheme.primary, CircleShape) else Modifier)
                        .clickable(enabled = enabled) { apply(current?.copy(tint = null)) },
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(PulseIcons.X, contentDescription = "No tint", tint = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(15.dp))
                }
                ConvTheme.TINTS.forEach { tint ->
                    val selected = current?.tint == tint
                    Box(
                        Modifier
                            .size(40.dp)
                            .clip(CircleShape)
                            .background(convTintSwatch(tint))
                            .then(if (selected) Modifier.border(2.dp, MaterialTheme.colorScheme.primary, CircleShape) else Modifier)
                            .clickable(enabled = enabled) { apply(ConvTheme(effectiveWallpaper, tint)) },
                        contentAlignment = Alignment.Center,
                    ) {
                        if (selected) {
                            Icon(PulseIcons.Check, contentDescription = null, tint = Color.White, modifier = Modifier.size(15.dp))
                        }
                    }
                }
            }
            if (current != null) {
                Spacer(Modifier.height(16.dp))
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(10.dp))
                        .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f))
                        .clickable(enabled = enabled, onClick = { apply(null) })
                        .padding(vertical = 11.dp),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(PulseIcons.Refresh, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(15.dp))
                    Spacer(Modifier.width(6.dp))
                    Text(
                        "Reset to default",
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.onSurface,
                    )
                }
            }
        }
    }
}

/**
 * Staged attachment card - preview, caption, upload spinner or inline error
 * retry. Media is NEVER queued: send either delivers or surfaces the error.
 */
@Composable
private fun StagedMediaCard(
    staged: StagedMedia,
    reviewedRoute: String?,
    caption: String,
    onCaptionChange: (String) -> Unit,
    onViewOnceChange: (Boolean) -> Unit,
    onSend: () -> Unit,
    onRetry: () -> Unit,
    onRemove: () -> Unit,
) {
    val context = LocalContext.current
    val previewData by androidx.compose.runtime.produceState<Any?>(null, staged.localUri, staged.kind, staged.isGIF) {
        value = null
        if (staged.kind == StagedMedia.Kind.IMAGE && !staged.isGIF) {
            val source = staged.localUri
            value = if (source.startsWith("data:image/")) kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.Default) {
                runCatching { android.util.Base64.decode(source.substringAfter(','), android.util.Base64.DEFAULT) }.getOrNull()
            } else source.takeIf { it.isNotEmpty() }
        }
    }
    val preview = remember(previewData, context) {
        coil.request.ImageRequest.Builder(context).data(previewData)
            .diskCachePolicy(coil.request.CachePolicy.DISABLED)
            .memoryCachePolicy(coil.request.CachePolicy.DISABLED)
            .build()
    }
    Surface(
        color = MaterialTheme.colorScheme.surface,
        border = androidx.compose.foundation.BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
        modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 4.dp),
        shape = RoundedCornerShape(14.dp),
    ) {
        Column(Modifier.padding(10.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                when (staged.kind) {
                    StagedMedia.Kind.IMAGE -> if (staged.isGIF) {
                        Icon(PulseIcons.ImageIcon, contentDescription = null, modifier = Modifier.size(36.dp))
                    } else AsyncImage(
                        model = preview,
                        contentDescription = "Attached photo",
                        contentScale = ContentScale.Crop,
                        modifier = Modifier
                            .size(52.dp)
                            .clip(RoundedCornerShape(10.dp)),
                    )
                    StagedMedia.Kind.FILE, StagedMedia.Kind.AUDIO -> Box(
                        Modifier
                            .size(52.dp)
                            .clip(RoundedCornerShape(10.dp))
                            .background(MaterialTheme.colorScheme.surfaceVariant),
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(PulseIcons.Paperclip, contentDescription = "Document", tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(24.dp))
                    }
                }
                Column(Modifier.weight(1f)) {
                    Text(
                        when (staged.kind) {
                            StagedMedia.Kind.IMAGE -> if(staged.isGIF) "GIF" else "Photo"
                            StagedMedia.Kind.AUDIO -> if(staged.importedAudio) "Audio attachment" else "Audio"
                            StagedMedia.Kind.FILE -> staged.fileName ?: "Attachment"
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = FontWeight.SemiBold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    if (reviewedRoute != null) Text(reviewedRoute, style = MaterialTheme.typography.labelSmall,
                        maxLines = 1, overflow = TextOverflow.Ellipsis)
                    if (staged.intendedReplyId != null) Text("Replies to the selected message",
                        style = MaterialTheme.typography.labelSmall)
                    when {
                        staged.error != null -> app.pulse.ui.PulseRecoveryNotice(staged.error, "Retry attachment", onRetry)
                        staged.uploading || staged.sending -> Row(verticalAlignment = Alignment.CenterVertically) {
                            CircularProgressIndicator(modifier = Modifier.size(11.dp), strokeWidth = 1.6.dp, color = MaterialTheme.colorScheme.primary)
                            Spacer(Modifier.width(6.dp))
                            Text(
                                "Preparing and saving…",
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        staged.saved -> {
                            val size = PulseMedia.humanFileSize(staged.fileSize)
                            Text(
                                if (size.isEmpty()) "Saved on device — ready to send" else "Saved on device · $size",
                                style = MaterialTheme.typography.labelSmall,
                                color = EmberPalette.Online,
                            )
                        }
                    }
                }
                IconButton(onClick = onRemove, enabled = !staged.sending, modifier = Modifier.size(48.dp)) {
                    Icon(PulseIcons.X, contentDescription = "Remove attachment", modifier = Modifier.size(15.dp), tint = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            // Wave 2 view-once send toggle - IMAGE kind only (the wire
            // requires imagePath when viewOnce===true). Spec §1 row 5: this
            // tray tile is a native ADD, deliberately absent on web.
            // Section-5 REVIEW "View-once guarantees": the copy stays honest -
            // consumption acknowledgement HIDES the media after opening; it
            // cannot stop screenshots, copies, or bytes already disclosed.
            if (staged.isGIF && staged.saved && staged.localUri.startsWith("data:image/gif;base64,")) {
                app.pulse.ui.media.GifPreview(key=staged.selectionId,loadBytes={
                    app.pulse.core.media.AnuxeveGif.fromDataUrl(staged.localUri)
                })
            }
            if (staged.kind == StagedMedia.Kind.IMAGE && !staged.isGIF) {
                Row(
                    Modifier.fillMaxWidth().padding(top = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column(Modifier.weight(1f)) {
                        Text(
                            "View once",
                            style = MaterialTheme.typography.labelLarge,
                            fontWeight = FontWeight.SemiBold,
                        )
                        Text(
                            "Hides after opening - can't stop screenshots",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    Switch(checked = staged.viewOnce, onCheckedChange = onViewOnceChange, enabled = !staged.sending,
                        modifier = Modifier.semantics { contentDescription = "View once" })
                }
            }
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(top = 8.dp)
                    .background(MaterialTheme.colorScheme.surfaceVariant, RoundedCornerShape(12.dp))
                    .padding(horizontal = 12.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                BasicTextField(
                    value = caption,
                    onValueChange = onCaptionChange,
                    enabled = !staged.sending && !(staged.kind == StagedMedia.Kind.AUDIO && staged.uploading),
                    textStyle = MaterialTheme.typography.bodyMedium.copy(color = MaterialTheme.colorScheme.onSurfaceVariant, lineHeight = 25.sp, lineHeightStyle = androidx.compose.ui.text.style.LineHeightStyle(androidx.compose.ui.text.style.LineHeightStyle.Alignment.Center, androidx.compose.ui.text.style.LineHeightStyle.Trim.None)),
                    cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
                    modifier = Modifier.weight(1f),
                    decorationBox = { inner ->
                        Box {
                            if (caption.isEmpty()) {
                                Text(
                                    "Add a caption…",
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                            }
                            inner()
                        }
                    },
                )
            }
        }
    }
}

@Composable
private fun RoomHeader(
    conversation: Conversation?,
    peer:app.pulse.domain.model.ConversationMember?,
    partnerTypingName: String?,
    peerPresence: String?,
    searchOpen: Boolean,
    voiceJoined: Boolean,
    voiceLiveCount: Int,
    onOpenVoiceRoom: () -> Unit,
    onBack: () -> Unit,
    onToggleSearch: () -> Unit,
    onOpenSafety: (() -> Unit)? = null,
    onOpenLeaderboard: (() -> Unit)? = null,
    // R1-W2F F-FX-05 - the room overflow menu (chat theme entry).
    onOpenTheme: () -> Unit = {},
    // R1-W2I F-PI-03 - the pop-out mini-chat toggle (web chat-room.tsx
    // header PictureInPicture2 button, aria "Open/Close mini chat window").
    pipActive: Boolean = false,
    onTogglePip: () -> Unit = {},
    // D34 - DM peer verification state (null = unknown/loading): emerald
    // badge when verified, amber dot only when unverified (web parity).
    peerVerified: Boolean? = null,
    // R2-A item 5 - the AI-recap header entry (web chat-room.tsx:4162-4166:
    // disabled while the LLM round-trip is in flight).
    recapBusy: Boolean = false,
    onRequestRecap: () -> Unit = {},
    // R2-A item 6/7/8/9 - room info (GroupInfoScreen); null on DMs.
    onOpenRoomInfo: (() -> Unit)? = null,
    // R3-B item 3 - the scheduled sends manager (overflow row + pending count).
    onOpenScheduled: () -> Unit = {},
    scheduledCount: Int = 0,
    // R6 - BE7 - the room reminders entry (web header button + badge).
    onOpenReminders: () -> Unit = {},
    remindersCount: Int = 0,
    // R8 Task 3-c - GROUP call dials (null = not a group / no shell session).
    onStartGroupVoice: (() -> Unit)? = null,
    onStartGroupVideo: (() -> Unit)? = null,
) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    Surface(color = Color.Transparent) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 4.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            // R53 reference rebuild - the room header is the artboard: back
            // chevron, avatar + title + subtitle (the whole block opens the
            // room info), then VIDEO / PHONE / KEBAB as BARE icons. Every
            // other room action moved into the kebab menu - nothing deleted,
            // everything still active, the chrome is quiet again.
            val backLabel = if (searchOpen) "Close search" else "Back"
            Box(
                Modifier
                    .size(40.dp)
                    .clip(CircleShape)
                    .clickable(onClick = onBack),
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    PulseIcons.ChevronLeft,
                    contentDescription = backLabel,
                    tint = Color.White,
                    modifier = Modifier.size(22.dp),
                )
            }
            // Avatar + title + subtitle = ONE tap target into the info surface
            // (web room-info-page parity; "after clicking the profile they
            // can see everything").
            val infoClick: (() -> Unit)? = onOpenRoomInfo
            Row(
                Modifier
                    .weight(1f)
                    .clip(RoundedCornerShape(12.dp))
                    .then(if (infoClick != null) Modifier.clickable(onClick = infoClick) else Modifier)
                    .padding(horizontal = 6.dp, vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                val partyName=peer?.name?.takeIf{it.isNotBlank()} ?: conversation?.title ?: "…"
                val firstName=peer?.name?.trim()?.takeWhile{!it.isWhitespace()}?.takeIf{it.isNotBlank()} ?: partyName
                Box(Modifier.size(34.dp)){
                    PulseAvatar(name=partyName,colorHex=conversation?.accentColor,size=34.dp,
                        isGroup=conversation?.isGroupish==true, avatarPath=peer?.avatar ?: conversation?.avatar,
                        avatarSubject=peer?.id)
                    val path = conversation?.avatar
                    if (conversation != null && conversation.isGroupish && conversation.id.startsWith("g_") && path != null) {
                        ProtectedGroupPhoto(conversation.id, path, "Group photo", Modifier.matchParentSize().clip(RoundedCornerShape(12.dp)))
                    } else if (conversation?.isGroupish == true) {
                        val photo = MediaSupport.mediaUrl(path)
                        if (photo != null) AsyncImage(model = photo, contentDescription = null,
                            modifier = Modifier.matchParentSize().clip(RoundedCornerShape(12.dp)),
                            contentScale = ContentScale.Crop)
                    }
                }
                Spacer(Modifier.width(9.dp))
                Column(Modifier.weight(1f)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            firstName,
                            fontSize = 15.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = Color.White,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                        if (conversation != null && !conversation.isGroupish) {
                            if (peerVerified == true) {
                                Spacer(Modifier.width(4.dp))
                                Icon(PulseIcons.BadgeCheck, contentDescription = "Verified", tint = EmberPalette.Online, modifier = Modifier.size(14.dp))
                            } else if (peerVerified == false) {
                                Spacer(Modifier.width(4.dp))
                                Box(
                                    Modifier
                                        .size(6.dp)
                                        .clip(CircleShape)
                                        .background(PulsePalette.Amber),
                                )
                            }
                        }
                    }
                    AnimatedContentCompat(partnerTypingName != null) { typing ->
                        if (typing) {
                            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(5.dp)) {
                                app.pulse.ui.RoomTypingBeats(EmberPalette.Online)
                                Text("${partnerTypingName.orEmpty()} is typing",fontSize=11.sp,
                                    fontWeight=FontWeight.Medium,color=Color.White.copy(alpha=0.68f),
                                    maxLines=1,overflow=TextOverflow.Ellipsis)
                            }
                        } else {
                            Text(
                                when {
                                    conversation == null -> ""
                                    conversation.isGroupish -> conversation.memberNames.joinToString(", ").ifEmpty {
                                        "${conversation.memberNames.size} members"
                                    }
                                    else -> peerPresence.orEmpty()
                                },
                                fontSize = 11.sp,
                                color = Color.White.copy(alpha = 0.55f),
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }
                }
            }
            // Wave 5 voice room entry - tints live while this room has a
            // joined voice seat; the pill shows the live roster size. This is
            // a STATUS chip, not chrome - it only renders when the seat is on.
            if (voiceJoined && conversation?.isSelf != true) {
                Surface(
                    shape = RoundedCornerShape(999.dp),
                    color = EmberPalette.Online.copy(alpha = 0.14f),
                    contentColor = EmberPalette.Online,
                    modifier = Modifier.semantics { contentDescription = "Voice room live with $voiceLiveCount people" },
                ) {
                    Row(
                        Modifier.padding(horizontal = 9.dp, vertical = 5.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(PulseIcons.Waveform, contentDescription = null, modifier = Modifier.size(12.dp))
                        Spacer(Modifier.width(4.dp))
                        Text("Voice · $voiceLiveCount live", fontSize = 11.sp, fontWeight = FontWeight.Medium)
                    }
                }
                Spacer(Modifier.width(2.dp))
            }
            // R8 Task 3-c - the group VIDEO dial stays a header icon (the
            // reference artboard's right-hand video glyph); DMs hide it.
            if (onStartGroupVideo != null) {
                BareHeaderIcon(
                    icon = PulseIcons.Video,
                    label = "Start group video call",
                    onClick = onStartGroupVideo,
                )
            }
            // The PHONE dial covers every room kind: groups dial the group
            // voice call, DMs fall back to the live voice room (the audio
            // path that room always had).
            if (conversation?.isSelf != true) BareHeaderIcon(
                icon = PulseIcons.Phone,
                label = if (onStartGroupVoice != null) "Start group voice call" else "Open voice room",
                onClick = onStartGroupVoice ?: onOpenVoiceRoom,
            )
            // Room overflow - the quiet home for every relocated action.
            var roomMenuOpen by remember { mutableStateOf(false) }
            Box {
                BareHeaderIcon(
                    icon = PulseIcons.KebabVertical,
                    label = "Room menu",
                    onClick = { roomMenuOpen = true },
                )
                DropdownMenu(
                    expanded = roomMenuOpen,
                    onDismissRequest = { roomMenuOpen = false },
                    shape = RoundedCornerShape(16.dp),
                    containerColor = roomInk.composer,
                ) {
                    // R2-A item 6/7/8/9 - room info (automations, webhooks,
                    // screen security, photo) - every room kind (the info
                    // surface adapts itself for DMs).
                    if (onOpenRoomInfo != null) {
                        DropdownMenuItem(
                            text = { Text("Room info", color = Color.White) },
                            leadingIcon = {
                                Icon(PulseIcons.Info, contentDescription = null, modifier = Modifier.size(18.dp), tint = Color.White.copy(alpha = 0.8f))
                            },
                            onClick = {
                                roomMenuOpen = false
                                onOpenRoomInfo()
                            },
                        )
                    }
                    // Wave 5 - the voice room entry (relocated header waveform).
                    DropdownMenuItem(
                        text = { Text(if (voiceJoined) "Voice room - $voiceLiveCount live" else "Voice room", color = Color.White) },
                        leadingIcon = {
                            Icon(PulseIcons.Waveform, contentDescription = null, modifier = Modifier.size(18.dp), tint = if (voiceJoined) EmberPalette.Online else Color.White.copy(alpha = 0.8f))
                        },
                        onClick = {
                            roomMenuOpen = false
                            onOpenVoiceRoom()
                        },
                    )
                    onOpenLeaderboard?.let {
                        DropdownMenuItem(
                            text = { Text("Leaderboard", color = Color.White) },
                            leadingIcon = {
                                Icon(PulseIcons.Star, contentDescription = null, modifier = Modifier.size(18.dp), tint = roomInk.action)
                            },
                            onClick = {
                                roomMenuOpen = false
                                it()
                            },
                        )
                    }
                    // Room search (relocated header search toggle).
                    DropdownMenuItem(
                        text = { Text(if (searchOpen) "Close search" else "Search in conversation", color = Color.White) },
                        leadingIcon = {
                            Icon(if (searchOpen) PulseIcons.X else PulseIcons.Search, contentDescription = null, modifier = Modifier.size(18.dp), tint = Color.White.copy(alpha = 0.8f))
                        },
                        onClick = {
                            roomMenuOpen = false
                            onToggleSearch()
                        },
                    )
                    // R6 - BE7 - reminders (relocated header bell) + badge.
                    DropdownMenuItem(
                        text = {
                            Text(
                                if (remindersCount > 0) {
                                    "Reminders - $remindersCount upcoming"
                                } else {
                                    "Reminders"
                                },
                                color = Color.White,
                            )
                        },
                        leadingIcon = {
                            Icon(PulseIcons.Bell, contentDescription = null, modifier = Modifier.size(18.dp), tint = if (remindersCount > 0) roomInk.action else Color.White.copy(alpha = 0.8f))
                        },
                        onClick = {
                            roomMenuOpen = false
                            onOpenReminders()
                        },
                    )
                    // Wave 6 - DM safety number (relocated shield under the name).
                    onOpenSafety?.let {
                        DropdownMenuItem(
                            text = { Text("Safety number", color = Color.White) },
                            leadingIcon = {
                                Icon(PulseIcons.Shield, contentDescription = null, modifier = Modifier.size(18.dp), tint = Color.White.copy(alpha = 0.8f))
                            },
                            onClick = {
                                roomMenuOpen = false
                                it()
                            },
                        )
                    }
                    // R2-A item 5 - AI recap (web header overflow parity).
                    DropdownMenuItem(
                        text = { Text(if (recapBusy) "Summarizing…" else "AI recap", color = Color.White) },
                        leadingIcon = {
                            Icon(PulseIcons.Sparkle, contentDescription = null, modifier = Modifier.size(18.dp), tint = PulsePalette.Violet)
                        },
                        enabled = !recapBusy,
                        onClick = {
                            roomMenuOpen = false
                            onRequestRecap()
                        },
                    )
                    DropdownMenuItem(
                        text = { Text("Chat theme", color = Color.White) },
                        leadingIcon = {
                            Icon(PulseIcons.Palette, contentDescription = null, modifier = Modifier.size(18.dp), tint = Color.White.copy(alpha = 0.8f))
                        },
                        onClick = {
                            roomMenuOpen = false
                            onOpenTheme()
                        },
                    )
                    // R1-W2I F-PI-03 - pop-out mini chat (web chat-room.tsx
                    // :4023-4037: focused pane → close, else open this room).
                    DropdownMenuItem(
                        text = { Text(if (pipActive) "Close mini chat window" else "Open mini chat window", color = Color.White) },
                        leadingIcon = {
                            Icon(
                                PulseIcons.PiP,
                                contentDescription = null,
                                modifier = Modifier.size(18.dp),
                                tint = if (pipActive) PulsePalette.Emerald else Color.White.copy(alpha = 0.8f),
                            )
                        },
                        onClick = {
                            roomMenuOpen = false
                            onTogglePip()
                        },
                    )
                    // R3-B item 3 - the scheduled sends manager (web tray row
                    // "Manage N pending scheduled messages", chat-room.tsx:8650).
                    DropdownMenuItem(
                        text = {
                            Text(
                                if (scheduledCount > 0) {
                                    "Scheduled sends ($scheduledCount pending)"
                                } else {
                                    "Scheduled sends"
                                },
                                color = Color.White,
                            )
                        },
                        leadingIcon = {
                            Icon(
                                PulseIcons.Clock,
                                contentDescription = null,
                                modifier = Modifier.size(18.dp),
                                tint = if (scheduledCount > 0) PulsePalette.Amber else Color.White.copy(alpha = 0.8f),
                            )
                        },
                        onClick = {
                            roomMenuOpen = false
                            onOpenScheduled()
                        },
                    )
                }
            }
        }
    }
}

/** R53 - the bare 40dp header icon box (NO circle fill, NO border). */
@Composable
private fun BareHeaderIcon(
    icon: ImageVector,
    label: String,
    onClick: () -> Unit,
    tint: Color = Color.White,
) {
    Box(
        Modifier
            .size(40.dp)
            .clip(CircleShape)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Icon(
            icon,
            contentDescription = label,
            tint = tint,
            modifier = Modifier.size(20.dp),
        )
    }
}

/** Small crossfade helper (kept local; Compose Crossfade without key jank). */
@Composable
private fun AnimatedContentCompat(visible: Boolean, content: @Composable (Boolean) -> Unit) {
    androidx.compose.animation.Crossfade(
        targetState = visible,
        animationSpec = tween(180),
        label = "subtitle",
    ) { content(it) }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun MessageRow(
    message: Message,
    deliveryCue: app.pulse.ui.RoomMotionCue?,
    confirmationScope: String?,
    ownDeleteCue: app.pulse.ui.OwnDeleteCue?,
    conversation: Conversation?,
    viewerId: String?,
    partnerLastReadAt: Long?,
    isLastMine: Boolean,
    flashing: Boolean,
    replyCount: Int,
    downloading: Boolean,
    voicePlayer: VoicePlayer,
    transcribing: Boolean,
    // R1-W2F F-MD-06 - inline LLM translation for the text bubble.
    translating: Boolean = false,
    translatedText: String? = null,
    onTranscribe: (String) -> Unit,
    onVotePoll: (Message, String) -> Unit,
    onClosePoll: (Message) -> Unit,
    onConsumeViewOnce: (Message) -> Unit,
    onLongPress: (() -> Unit)?,
    onQuoteClick: (String) -> Unit,
    onOpenImage: () -> Unit,
    onOpenFile: () -> Unit,
    onOpenThread: () -> Unit,
    // ── Wave 7 rich-object hooks ──
    onGameMove: suspend (String, Int, Long?) -> app.pulse.protocol.GameDetailDto? = { _, _, _ -> null },
    onGameJoin: suspend (String, Long?) -> app.pulse.protocol.GameDetailDto? = { _, _ -> null },
    onGameLoad: suspend (String) -> app.pulse.protocol.GameDetailDto? = { null },
    // R7 item 3 - rematch on finished matches (web game-tictactoe-card.tsx).
    onGameRematch: suspend (app.pulse.protocol.GameMatchDto) -> Boolean = { false },
    onRedPacketLoad: suspend (String) -> app.pulse.protocol.RedPacketDetailDto? = { null },
    onRedPacketGrab: (String) -> Unit = {},
    onRedPacketOpen: (String) -> Unit = {},
    onTournamentLoad: suspend (String) -> app.pulse.protocol.TournamentSummaryDto? = { null },
    onTournamentJoin: suspend (String, Long?) -> Boolean = { _, _ -> false },
    onTournamentFinish: suspend (String, Long?) -> Boolean = { _, _ -> false },
    // D27 - long-press a reaction chip → who-reacted sheet (null = inert).
    onWhoReacted: ((String) -> Unit)? = null,
    // R6 - M6 - double-tap the bubble fires the heart quick reaction (null = inert).
    onDoubleClick: (() -> Unit)? = null,
    // R7 item 1 - cluster position (web chat-room.tsx:1376-1393): the sender
    // label renders ONLY on head rows; non-head rows tuck up tight.
    head: Boolean = true,
    tail: Boolean = true,
    // R7 item 2 - swipe-bubble-to-reply (web drag="x" onDragEnd toward > 28;
    // null = inert: deleted rows + queued local_ echoes keep web's gate).
    onReply: (() -> Unit)? = null,
    modifier: Modifier = Modifier,
    bubbleCornerDp: androidx.compose.ui.unit.Dp = 16.dp,
    maskAuthorName: String? = null,
    maskQuoteAuthorName: String? = null,
) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    val mine = message.authorId == viewerId
    val tombstoneInk=app.pulse.ui.rememberRoomConfirmationMotion(message.id,!mine && message.isDeleted,confirmationScope)
    val readMembers=conversation?.members?.filter{it.id!=viewerId}.orEmpty()
    val verifiedRead=if(mine&&isLastMine&&!message.isDeleted&&!message.hasUnrevealedMask&&!message.id.startsWith(TEMP_MESSAGE_PREFIX)){
        app.pulse.domain.sync.confirmedReaders(readMembers,viewerId,PulseTime.epochMs(message.createdAt),message.readByMembershipIds)
    }else emptyList()
    val seenInk=app.pulse.ui.rememberRoomConfirmationMotion(message.id,verifiedRead.isNotEmpty(),confirmationScope)
    val system = message.kind == Message.Kind.SYSTEM || message.authorId == "system"

    Column(modifier = modifier.fillMaxWidth().roomDeliveryInk(deliveryCue), horizontalAlignment = if (mine) Alignment.End else Alignment.Start) {
        // A mixed protected row must not mount a poll, attachment, system label or its actions.
        if (!message.isDeleted) (message.queuedInteractionLabel(viewerId) ?: message.unavailableInteraction())?.let {
            Text(it, style = MaterialTheme.typography.bodySmall)
            return@Column
        }
        if (system && !message.isDeleted) {
            // EMB: system rows are centered 11sp white 40% on the backdrop.
            Box(
                Modifier.fillMaxWidth(),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    message.body,
                    fontSize = 11.sp,
                    color = Color.White.copy(alpha = 0.40f),
                    textAlign = androidx.compose.ui.text.style.TextAlign.Center,
                )
            }
            return@Column
        }

        val integrationLabel = message.integrationLabel
        if (integrationLabel != null) {
            Text(integrationLabel, fontSize = 10.sp, color = roomInk.author, fontWeight = FontWeight.SemiBold)
        }

        // R53 reference rebuild - the group sender label moved INSIDE the
        // bubble (the artboard shows the name as the bubble's first line);
        // incognito rows (R3-B item 4) keep the server alias mask.
        // Section-5 anonymity audit: an anon row whose alias failed to arrive
        // still renders the masked fallback, never the raw account name.
        val inBubbleSender = if (integrationLabel == null && !mine && head && conversation?.isGroupish == true && !message.isDeleted) {
            maskAuthorName ?: if (message.anon || message.hasUnrevealedMask) message.displayAuthorName else message.authorName
        } else {
            null
        }

        // ── R7 item 2 - swipe-bubble-to-reply (web chat-room.tsx:7248-7373) ──
        // Horizontal drag with a ±64dp clamp, spring snap-back on release,
        // reply when the toward-trailing-edge offset (toward = mine ? -x : x)
        // passes 28dp. The static reply-arrow hint chip fades 0→1 between 4
        // and 28 at the OUTER edge (left for others' bubbles, right for mine)
        // exactly like the web's absolute motion.span. The drag detector sits
        // OUTSIDE the bubble's combinedClickable so tap / long-press /
        // double-tap keep working; vertical list scrolling is untouched
        // (horizontal-only slop).
        val haptics = app.pulse.ui.rememberGatedHaptics()
        val dragX = remember(message.id) { Animatable(0f) }
        val dragScope = rememberCoroutineScope()
        val density = LocalDensity.current
        val dragLimitPx = with(density) { REPLY_DRAG_LIMIT.toPx() }
        val thresholdPx = with(density) { REPLY_DRAG_THRESHOLD.toPx() }
        val hintStartPx = with(density) { REPLY_HINT_START.toPx() }
        Box {
            if (onReply != null) {
                Box(
                    Modifier
                        .align(if (mine) Alignment.CenterEnd else Alignment.CenterStart)
                        .graphicsLayer {
                            val toward = if (mine) -dragX.value else dragX.value
                            alpha = ((toward - hintStartPx) / (thresholdPx - hintStartPx)).coerceIn(0f, 1f)
                        }
                        .size(24.dp)
                        .clip(CircleShape)
                        .background(Color.White.copy(alpha = 0.10f))
                        .border(1.dp, roomInk.rule, CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        PulseIcons.Reply,
                        contentDescription = null,
                        tint = Color.White.copy(alpha = 0.70f),
                        modifier = Modifier.size(14.dp),
                    )
                }
            }
            Row(
                verticalAlignment = Alignment.Bottom,
                horizontalArrangement = Arrangement.spacedBy(4.dp),
                modifier = Modifier
                    .graphicsLayer { translationX = dragX.value }
                    .then(
                        if (onReply != null) {
                            Modifier.pointerInput(message.id) {
                                detectHorizontalDragGestures(
                                    onDragEnd = {
                                        val toward = if (mine) -dragX.value else dragX.value
                                        dragScope.launch {
                                            dragX.animateTo(
                                                0f,
                                                spring(stiffness = Spring.StiffnessMediumLow),
                                            )
                                        }
                                        if (toward > thresholdPx) {
                                            haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                            onReply?.invoke()
                                        }
                                    },
                                    onDragCancel = {
                                        dragScope.launch {
                                            dragX.animateTo(0f, spring(stiffness = Spring.StiffnessMediumLow))
                                        }
                                    },
                                ) { change, dragAmount ->
                                    change.consume()
                                    val next = (dragX.value + dragAmount).coerceIn(-dragLimitPx, dragLimitPx)
                                    dragScope.launch { dragX.snapTo(next) }
                                }
                            }
                        } else {
                            Modifier
                        },
                    ),
            ) {
            // R53 reference rebuild - the 24dp sender avatar rides the LEFT of
            // incoming rows (head rows carry it, clustered rows keep the
            // 24dp gutter so the column stays flush); own rows hug the edge.
            if (!mine) {
                if (head && !message.isDeleted) {
                    PulseAvatar(
                        name = integrationLabel ?: message.displayAuthorName,
                        colorHex = message.senderColor.takeUnless { message.hasUnrevealedMask },
                        size = 24.dp,
                        modifier = Modifier.align(Alignment.Bottom),
                    )
                } else {
                    Spacer(Modifier.width(24.dp))
                }
            }
            // Wave 2 view-once gate (spec §1 row 6): only the RECEIVER is
            // gated - the sender always sees their own photo normally.
            val viewOncePhoto = message.viewOnce && message.imagePath != null
            val burned = viewOncePhoto && !mine && message.viewedAt != null
            val gated = viewOncePhoto && !mine && message.viewedAt == null && !message.isDeleted
            when {
                // Tombstone - soft-deleted rows render the honest placeholder.
                message.isDeleted -> TombstoneBubble(Modifier.roomConfirmationInk(tombstoneInk, tombstone = true).ownDeleteInk(ownDeleteCue,confirmationScope!=null))
                viewOncePhoto && mine && message.imagePath == "/api/messages/${message.id}/view-once" ->
                    Text(if (message.viewedAt == null) "View-once photo sent" else "Photo opened")
                // Wave 7 - red packet carrier (payload {packetId,total,count,note}).
                message.kind == Message.Kind.RED_PACKET -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = {
                        val rp = app.pulse.protocol.PulseWave7Logic.redPacketPayload(message.payload)
                        RedPacketCard(
                            packetId = rp?.packetId ?: "",
                            total = rp?.total ?: 0,
                            count = rp?.count ?: 0,
                            note = rp?.note,
                            isMine = mine,
                            viewerId = viewerId ?: "",
                            load = { onRedPacketLoad(rp?.packetId ?: "") },
                            onGrab = { onRedPacketGrab(rp?.packetId ?: "") },
                            onOpenDetail = { onRedPacketOpen(rp?.packetId ?: "") },
                        )
                    },
                )
                // Wave 7 - tic-tac-toe carrier (payload {matchId, game}).
                message.kind == Message.Kind.GAME -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = {
                        val gp = app.pulse.protocol.PulseWave7Logic.gamePayload(message.payload)
                        TicTacToeCard(
                            matchId = gp?.matchId ?: "",
                            viewerId = viewerId ?: "",
                            initial = null,
                            load = { onGameLoad(gp?.matchId ?: "") },
                            onMove = { cell, revision -> onGameMove(gp?.matchId ?: "", cell, revision) },
                            onJoin = { revision -> onGameJoin(gp?.matchId ?: "", revision) },
                            // R7 item 3 - the loaded match drives the rematch POST.
                            onRematch = { match -> onGameRematch(match) },
                        )
                    },
                )
                // Wave 7 - tournament carrier (payload {tournamentId, name, game}).
                message.kind == Message.Kind.TOURNAMENT -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = {
                        val tp = app.pulse.protocol.PulseWave7Logic.tournamentPayload(message.payload)
                        TournamentCard(
                            tournamentId = tp?.tournamentId ?: "",
                            name = tp?.name ?: "",
                            viewerId = viewerId ?: "",
                            isAdmin = message.authorId == viewerId,
                            load = { onTournamentLoad(tp?.tournamentId ?: "") },
                            onJoin = { revision -> onTournamentJoin(tp?.tournamentId ?: "", revision) },
                            onFinish = { revision -> onTournamentFinish(tp?.tournamentId ?: "", revision) },
                        )
                    },
                )
                // Live poll - PollCard replaces the body text entirely.
                message.poll != null || message.kind == Message.Kind.POLL -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = {
                        PollCard(
                            message = message,
                            viewerId = viewerId,
                            mine = mine,
                            onVote = { _, option -> onVotePoll(message, option) },
                            onClose = { onClosePoll(message) },
                        )
                    },
                )
                // Burned (viewed) - NO image render path at all (anti-replay).
                burned -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = { BurnedPhotoBubble() },
                )
                // Gated (unopened) - blurred + overlay; tap consumes + reveals.
                gated -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = {
                        ViewOnceGateBubble(
                            imagePath = message.imagePath,
                            mine = mine,
                            onOpen = { onConsumeViewOnce(message) },
                        )
                    },
                )
                message.id.startsWith(TEMP_MESSAGE_PREFIX) && message.imagePath == null && message.audioPath == null && message.filePath == null &&
                    message.kind in setOf(Message.Kind.IMAGE, Message.Kind.VOICE, Message.Kind.FILE) -> {
                    Text(when (message.kind) {
                        Message.Kind.IMAGE -> "Photo queued"
                        Message.Kind.VOICE -> "Voice note queued"
                        else -> message.fileName ?: "Document queued"
                    }, modifier = Modifier.padding(12.dp), color = Color.White.copy(alpha = 0.7f))
                }
                message.imagePath != null -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = { ImageBubble(message = message, mine = mine, onOpen = onOpenImage) },
                )
                // R1-W2F F-MD-07 - tappable pin row (payload {lat,lng,label});
                // tap fires ACTION_VIEW geo:lat,lng. Before the imagePath/file
                // gates so a pin never falls into their paths.
                message.kind == Message.Kind.LOCATION -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = { LocationPinBubble(message = message, mine = mine) },
                )
                message.filePath != null || message.kind == Message.Kind.FILE -> MediaWithQuote(
                    quoteId = message.replyToId,
                    quoteBody = message.visibleQuote()?.content,
                    quoteAuthor = maskQuoteAuthorName ?: message.visibleQuote()?.senderName,
                    mine = mine,
                    onQuoteClick = onQuoteClick,
                    content = {
                        FileBubble(message = message, mine = mine, downloading = downloading, onOpen = onOpenFile)
                    },
                )
                else -> Bubble(
                    message = message,
                    mine = mine,
                    flashing = flashing,
                    onLongPress = onLongPress,
                    onQuoteClick = onQuoteClick,
                    // R6 - M6 - the heart double-tap rides the text bubble.
                    onDoubleClick = onDoubleClick,
                    voicePlayer = voicePlayer,
                    onTranscribe = onTranscribe,
                    transcribing = transcribing,
                    // R1-W2F F-MD-06 - inline translation line under the body.
                    translating = translating,
                    translatedText = translatedText,
                    // R3-B item 2 - the roster that drives @mention highlight.
                    memberNames = conversation?.memberNames.orEmpty(),
                    bubbleCornerDp = bubbleCornerDp,
                    // R7 item 1 - the grouped-first bubble tucks its top corner.
                    head = head,
                    // R53 - the group sender label renders INSIDE the bubble.
                    senderLabel = inBubbleSender,
                    maskQuoteAuthorName = maskQuoteAuthorName,
                    privateConversationId = conversation?.takeIf { it.kind == Conversation.Kind.DM }?.id,
                )
            }
            }
        }

        // reactions + meta
        if (message.reactions.isNotEmpty()) {
            Row(
                Modifier.padding(start = if (mine) 0.dp else 4.dp, end = if (mine) 4.dp else 0.dp, top = 2.dp),
                horizontalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                message.reactions
                    .distinctBy { reactionId(it.emoji) to it.userId }
                    .groupBy { reactionId(it.emoji) }
                    .forEach { (id, list) ->
                        val popped by animateFloatAsState(1f, animationSpec = PulseMotion.bouncy(), label = "react")
                        Surface(
                            shape = RoundedCornerShape(999.dp),
                            color = Color.White.copy(alpha = 0.10f),
                            border = androidx.compose.foundation.BorderStroke(1.dp, roomInk.rule),
                            modifier = Modifier
                                .clip(RoundedCornerShape(999.dp))
                                .combinedClickable(
                                    onClick = { onWhoReacted?.invoke(id) },
                                    onLongClick = { onWhoReacted?.invoke(id) },
                                ),
                        ) {
                            Row(
                                Modifier.padding(horizontal = 7.dp, vertical = 2.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(3.dp),
                            ) {
                                Icon(
                                    pulseReactionGlyph(id),
                                    contentDescription = null,
                                    tint = roomInk.action,
                                    modifier = Modifier.size(13.dp),
                                )
                                if (list.size > 1) {
                                    Text("${list.size}", fontSize = 10.sp, fontWeight = FontWeight.SemiBold, color = Color.White.copy(alpha = 0.60f))
                                }
                            }
                        }
                    }
            }
        }

        // Thread chip - "N replies ↳" on parents (live counts, tap opens the thread).
        if (replyCount != 0 && !message.id.startsWith(TEMP_MESSAGE_PREFIX)) {
            Surface(
                shape = RoundedCornerShape(999.dp),
                color = Color.White.copy(alpha = 0.08f),
                border = androidx.compose.foundation.BorderStroke(1.dp, roomInk.rule),
                modifier = Modifier
                    .padding(top = 2.dp)
                    .clip(RoundedCornerShape(999.dp))
                    .clickable(onClick = onOpenThread),
            ) {
                Row(
                    Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(4.dp),
                ) {
                    Icon(
                        PulseIcons.Reply,
                        contentDescription = null,
                        tint = roomInk.author,
                        modifier = Modifier
                            .size(12.dp)
                            .alpha(0.9f),
                    )
                    Text(
                        if (replyCount < 0) "View replies" else "$replyCount ${if (replyCount == 1) "reply" else "replies"}",
                        fontSize = 11.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = Color.White.copy(alpha = 0.65f),
                    )
                }
            }
        }

        // Tick line on the LAST own message: queued clock, sent tick, seen double tick.
        if (mine && isLastMine && !message.isDeleted) {
            if (message.id.startsWith(TEMP_MESSAGE_PREFIX)) {
                // Queued in the outbox - a clock, never a false "Seen".
                Row(
                    Modifier.padding(end = 4.dp, top = 1.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        PulseIcons.Clock,
                        contentDescription = "Queued",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.size(12.dp),
                    )
                }
            } else {
                val seen = verifiedRead.isNotEmpty()
                val readCount = verifiedRead.size
                val readLabel = if (conversation?.kind == Conversation.Kind.GROUP || conversation?.kind == Conversation.Kind.CHANNEL) {
                    if (readCount > 0) "Read by $readCount" else "Read"
                } else "Seen"
                Row(
                    Modifier.padding(end = 4.dp, top = 1.dp).roomConfirmationInk(seenInk),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(3.dp),
                ) {
                    if (seen) {
                        PulseCheckCheck(
                            tint = PulsePalette.Emerald,
                            modifier = Modifier.size(13.dp),
                        )
                        Text(
                            readLabel,
                            style = MaterialTheme.typography.labelSmall,
                            color = PulsePalette.Emerald,
                            fontWeight = FontWeight.SemiBold,
                        )
                    } else {
                        Icon(
                            PulseIcons.Check,
                            contentDescription = "Sent",
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(12.dp),
                        )
                        Text(
                            PulseTime.clock(message.createdAt),
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }
    }
}

/** Quote chip rendered above media cards (images/files don't use Bubble). */
@Composable
private fun MediaWithQuote(
    quoteId: String?,
    quoteBody: String?,
    quoteAuthor: String?,
    mine: Boolean,
    onQuoteClick: (String) -> Unit,
    content: @Composable () -> Unit,
) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
        if (quoteId != null && quoteBody != null) {
            Row(
                Modifier
                    .clip(RoundedCornerShape(9.dp))
                    .background(Color.White.copy(alpha = 0.08f))
                    .clickable { onQuoteClick(quoteId) }
                    .padding(horizontal = 8.dp, vertical = 5.dp),
            ) {
                Column {
                    Text(
                        quoteAuthor ?: "Reply",
                        style = MaterialTheme.typography.labelSmall,
                        color = roomInk.author,
                        fontWeight = FontWeight.SemiBold,
                    )
                    Text(
                        quoteBody,
                        style = MaterialTheme.typography.bodySmall,
                        color = Color.White.copy(alpha = 0.55f),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
        content()
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
internal fun Bubble(
    message: Message,
    mine: Boolean,
    flashing: Boolean,
    onLongPress: (() -> Unit)?,
    onQuoteClick: ((String) -> Unit)?,
    // R6 - M6: double-tap toggles the heart reaction (text bubbles; media bubbles keep their
    // own open-on-tap, matching the web interactive gate `!isImage && !isFile`).
    onDoubleClick: (() -> Unit)? = null,
    modifier: Modifier = Modifier,
    voicePlayer: VoicePlayer? = null,
    onTranscribe: ((String) -> Unit)? = null,
    transcribing: Boolean = false,
    // R1-W2F F-MD-06 - per-message LLM translation render state.
    translating: Boolean = false,
    translatedText: String? = null,
    // R3-B item 2 - the room roster; @Name tokens render as mention chips.
    memberNames: List<String> = emptyList(),
    bubbleCornerDp: androidx.compose.ui.unit.Dp = 20.dp,
    // R7 item 1 - cluster head: the grouped-first bubble tucks its near-sender
    // top corner to 6dp (ember bubble shape, spec item 3).
    head: Boolean = true,
    // R53 reference rebuild - the group sender name renders INSIDE the bubble
    // as its first line (the artboard); null on own/DM/non-head rows.
    senderLabel: String? = null,
    maskQuoteAuthorName: String? = null,
    privateConversationId: String? = null,
) {
    message.unavailableInteraction()?.let { label ->
        Text(label, style = MaterialTheme.typography.bodySmall)
        return
    }
    val isNote = message.hasWhisperlineMarker
    var stageRequested by remember(message.conversationId, message.id, message.editedAt, message.body) { mutableStateOf(false) }
    val roomStage = stageRequested && app.pulse.protocol.PulseWave7Logic.isExplosiveLettersPayload(message.payload)
    if (isNote && !message.mayPresentWhisperline(privateConversationId)) {
        Text("Private note unavailable", style = MaterialTheme.typography.bodySmall)
        return
    }
    // EMB: 20dp bubble radius; the grouped-first row pulls the top corner on
    // its own side to 6dp (incoming top-left, outgoing top-right).
    val shape = if (mine) {
        RoundedCornerShape(
            topStart = bubbleCornerDp,
            topEnd = if (head) 6.dp else bubbleCornerDp,
            bottomStart = bubbleCornerDp,
            bottomEnd = bubbleCornerDp,
        )
    } else {
        RoundedCornerShape(
            topStart = if (head) 6.dp else bubbleCornerDp,
            topEnd = bubbleCornerDp,
            bottomStart = bubbleCornerDp,
            bottomEnd = bubbleCornerDp,
        )
    }
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    val background: Brush = if (mine) {
        SolidColor(roomInk.outgoing)
    } else {
        SolidColor(roomInk.incoming)
    }
    val contentColor = roomInk.body
    val raisedContrast = app.pulse.ui.LocalPulseHighContrast.current
    val metadataColor = roomInk.metadata
    val flashAlpha by animateFloatAsState(
        targetValue = if (flashing) 1f else 0f,
        animationSpec = tween(220),
        label = "flashRing",
    )

    Surface(
        shape = shape,
        color = Color.Transparent,
        modifier = modifier
            // EMB: max width 78% of the timeline, content hugs its own side.
            .fillMaxWidth(if (roomStage) 1f else 0.78f)
            .wrapContentWidth(if (mine) Alignment.End else Alignment.Start)
            .border(2.dp, PulsePalette.Amber.copy(alpha = flashAlpha), shape)
            .then(
                // R6 - M6: double-tap toggles the heart quick reaction (web
                // chat-room.tsx:7265-7268) - long-press keeps opening the
                // action sheet, single tap stays inert exactly as before.
                if (onLongPress != null || onDoubleClick != null) {
                    Modifier.combinedClickable(
                        onClick = { },
                        onLongClick = onLongPress,
                        onDoubleClick = onDoubleClick,
                    )
                } else {
                    Modifier
                },
            ),
    ) {
        Column(
            Modifier
                .background(background, shape)
                .padding(horizontal = 13.dp, vertical = 9.dp),
        ) {
            // R53 - the in-bubble sender name (group heads): white semibold
            // 12sp as the bubble's first line, exactly like the reference.
            if (senderLabel != null) {
                Text(
                    senderLabel,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = Color.White.copy(alpha = 0.92f),
                )
                Spacer(Modifier.height(2.dp))
            }
            // reply quote - tap jumps to the quoted message (when a jump
            // surface exists; thread bubbles render it read-only).
            val replyBody = message.visibleQuote()?.content
            val quoteId = message.replyToId
            if (quoteId != null && replyBody != null) {
                Row(
                    Modifier
                        .clip(RoundedCornerShape(9.dp))
                        .background(Color.White.copy(alpha = 0.10f))
                        .clickable(enabled = onQuoteClick != null) { onQuoteClick?.invoke(quoteId) }
                        .padding(horizontal = 8.dp, vertical = 5.dp),
                ) {
                    Column {
                        Text(
                            maskQuoteAuthorName ?: message.visibleQuote()?.senderName ?: "Reply",
                            style = MaterialTheme.typography.labelSmall,
                            color = if (raisedContrast) contentColor else roomInk.author,
                            fontWeight = FontWeight.SemiBold,
                        )
                        Text(
                            replyBody,
                            style = MaterialTheme.typography.bodySmall,
                            color = if (raisedContrast) contentColor else contentColor.copy(alpha = 0.55f),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
                Spacer(Modifier.height(6.dp))
            }

            val isMagic = message.kind == Message.Kind.TEXT && !message.viewOnce &&
                message.magicGesturePreview != null
            val isExplosive = message.kind == Message.Kind.TEXT && !message.viewOnce && !message.isDeleted &&
                (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } != false) &&
                app.pulse.protocol.PulseWave7Logic.isExplosiveLettersPayload(message.payload)
            val isReactionObject = message.kind == Message.Kind.TEXT && !message.viewOnce && !message.isDeleted &&
                (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } != false) &&
                app.pulse.protocol.PulseWave7Logic.isReactionObjectPayload(message.payload)
            val isVoice = message.kind == Message.Kind.VOICE || message.audioPath != null
            if (isNote) {
                androidx.compose.runtime.key(message.id, message.editedAt) {
                    app.pulse.ui.media.AnuxeveWhisperline(message.id, message.body, contentColor, mine, message.expiresAtEpochMs)
                }
            } else if (app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(message.payload) == "soundword") {
                androidx.compose.runtime.key(message.conversationId, message.id, message.editedAt) {
                    app.pulse.ui.media.SoundWordMessage(message.body, contentColor, message.expiresAtEpochMs)
                }
            } else if (app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(message.payload) == "emoji_pop") {
                app.pulse.ui.media.ExplosiveEmoji(message.body, contentColor, message.expiresAtEpochMs)
            } else if (isReactionObject) {
                androidx.compose.runtime.key(message.conversationId, message.id, message.editedAt) {
                    app.pulse.ui.media.AnuxeveEmojiBurst(message.id, message.body, contentColor)
                }
            } else if (isMagic) {
                androidx.compose.runtime.key(message.conversationId, message.id, message.editedAt) {
                    app.pulse.ui.media.MagicGestureMessage(message.id, message.body, contentColor, message.expiresAtEpochMs)
                }
            } else if (isExplosive) {
                androidx.compose.runtime.key(message.conversationId, message.id, message.editedAt) {
                    app.pulse.ui.media.ExplosiveLetters(message.id, message.body, mine, contentColor, message.expiresAtEpochMs) {
                        stageRequested = it
                    }
                }
            } else if (isVoice && voicePlayer != null) {
                // Wave 2 interactive voice note (play/pause + waveform
                // progress + speed chip) with the transcript strip under it.
                VoiceBubble(
                    message = message,
                    contentColor = contentColor,
                    voicePlayer = voicePlayer,
                    onTranscribe = onTranscribe?.let { callback -> { callback(message.id) } },
                    transcribing = transcribing,
                )
            } else if (isVoice) {
                // Defensive: voice rows without a player (shouldn't happen -
                // both screens inject the singleton) render the static bars.
                VoiceBubbleStatic(message, contentColor)
            } else when (message.kind) {
                Message.Kind.IMAGE -> Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(PulseIcons.ImageIcon, contentDescription = null, tint = contentColor, modifier = Modifier.size(18.dp))
                    Spacer(Modifier.width(6.dp))
                    Text("Photo", color = contentColor, style = MaterialTheme.typography.bodyMedium)
                }
                else -> Column {
                    // R3-B item 1/2/3 - rich body: markdown/spoilers/mention
                    // chips via FormattedMessageBody, with the web jumbo gate
                    // (chat-room.tsx:7213/7603-7604) first - pure-emoji short
                    // rows render oversized (34sp, 1.2 line) instead.
                    val jumbo = message.poll == null && MessageTextParser.isJumboEmoji(message.body)
                    if (jumbo) {
                        Text(
                            message.body,
                            color = contentColor,
                            fontSize = 34.sp,
                            lineHeight = 40.8.sp,
                        )
                    } else {
                        FormattedMessageBody(
                            body = message.body,
                            mine = mine,
                            contentColor = contentColor,
                            memberNames = memberNames,
                        )
                    }
                    // Wave 2 link preview (spec §1 row 8): absent → plain text
                    // until the link:preview envelope lands (loading/failure
                    // states are inherent); polls never carry one.
                    val preview = message.linkPreview
                    if (preview != null && message.poll == null) {
                        Spacer(Modifier.height(6.dp))
                        LinkPreviewCard(preview, mine = mine)
                    }
                }
            }

            // ── R1-W2F F-MD-06 - inline LLM translation (web TranslationLine
            // parity: italic secondary line under the bubble content; the
            // conversationId-independent map overwrites on re-translate).
            if (!isMagic && translating) {
                Spacer(Modifier.height(5.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(11.dp),
                        strokeWidth = 1.5.dp,
                        color = contentColor.copy(alpha = 0.8f),
                    )
                    Spacer(Modifier.width(5.dp))
                    Text(
                        "Translating…",
                        style = MaterialTheme.typography.labelSmall,
                        color = contentColor.copy(alpha = 0.8f),
                    )
                }
            }
            if (!isMagic && !isExplosive && !isReactionObject && !translatedText.isNullOrBlank()) {
                Spacer(Modifier.height(5.dp))
                Text(
                    translatedText,
                    style = MaterialTheme.typography.bodyMedium.copy(fontStyle = FontStyle.Italic),
                    color = contentColor.copy(alpha = 0.82f),
                )
            }

            Spacer(Modifier.height(4.dp))
            // EMB: the meta line sits bottom-end INSIDE the bubble, 10sp white 40%.
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.End,
            ) {
                if (message.id.startsWith(TEMP_MESSAGE_PREFIX)) {
                    // Pending outbox bubble - clock marker replaces the clock text.
                    Icon(
                        PulseIcons.Clock,
                        contentDescription = "Queued",
                        tint = metadataColor,
                        modifier = Modifier.size(10.dp),
                    )
                } else {
                    Text(
                        PulseTime.clock(message.createdAt),
                        fontSize = 10.sp,
                        color = metadataColor,
                    )
                }
                if (message.editedAt != null) {
                    Spacer(Modifier.width(4.dp))
                    Text(
                        "edited",
                        fontSize = 10.sp,
                        color = metadataColor,
                    )
                }
                if (message.pinnedAt != null) {
                    Spacer(Modifier.width(4.dp))
                    Icon(PulseIcons.Pin, contentDescription = "Pinned", tint = metadataColor, modifier = Modifier.size(10.dp))
                }
            }
        }
    }
}

/** Soft-delete tombstone: plain italic "Message deleted" (web parity), no actions. */
@Composable
internal fun TombstoneBubble(modifier: Modifier = Modifier) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    val shape = RoundedCornerShape(14.dp)
    Surface(shape = shape, color = Color.Transparent, modifier=modifier) {
        Box(
            Modifier
                .background(SolidColor(roomInk.incoming), shape)
                .padding(horizontal = 13.dp, vertical = 9.dp),
        ) {
            Text(
                "Message deleted",
                style = MaterialTheme.typography.bodyMedium.copy(
                    fontStyle = androidx.compose.ui.text.font.FontStyle.Italic,
                ),
                color = Color.White.copy(alpha = 0.40f),
            )
        }
    }
}

/** There is no measured envelope on a voice row without playback. */
@Composable
private fun VoiceBubbleStatic(message: Message, contentColor: Color) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Icon(PulseIcons.Waveform, contentDescription = "Voice message", tint = contentColor, modifier = Modifier.size(18.dp))
        Spacer(Modifier.width(8.dp))
        val seconds = (message.durationMs ?: 0) / 1000
        Text(
            if (seconds > 0) "${seconds}s" else "Voice",
            style = MaterialTheme.typography.labelSmall,
            color = contentColor.copy(alpha = 0.8f),
        )
    }
}

/** Loaded, reviewed voice notes expose an accessible native position control. */
@Composable
fun VoiceNotePosition(
    source: VoicePlayer.Source, player: VoicePlayer, progress: Float, color: Color, modifier: Modifier = Modifier,
) {
    var draft by remember(source) { mutableStateOf<Float?>(null) }
    val value = (draft ?: progress).coerceIn(0f, 1f)
    androidx.compose.material3.Slider(
        value = value,
        onValueChange = { draft = it },
        onValueChangeFinished = {
            val wanted = draft
            draft = null
            if (wanted != null) player.seek(source, wanted)
        },
        colors = androidx.compose.material3.SliderDefaults.colors(
            thumbColor = color, activeTrackColor = color, inactiveTrackColor = color.copy(alpha = 0.28f),
        ),
        modifier = modifier.widthIn(max = 168.dp).semantics {
            contentDescription = "Voice note position"
            setProgress { wanted ->
                if (!player.canSeek(source)) false else {
                    player.seek(source, wanted)
                    true
                }
            }
        },
    )
}

/**
 * Voice playback shows the authorized media's 26 measured envelope windows
 * when available, otherwise a determinate track: play/pause, playback
 * progress, current/total time and the 1x→1.5x→2x speed chip (persisted pref,
 * chip hidden below API 23 where setPlaybackParams doesn't exist). The
 * transcript strip renders under the bubble row - text when present, a
 * "Transcribe" pill otherwise (never on optimistic local_ rows).
 */
@Composable
private fun VoiceBubble(
    message: Message,
    contentColor: Color,
    voicePlayer: VoicePlayer,
    onTranscribe: (() -> Unit)?,
    transcribing: Boolean,
) {
    val playback by voicePlayer.playback.collectAsStateWithLifecycle()
    val rate by voicePlayer.rate.collectAsStateWithLifecycle()
    val active = playback?.takeIf { it.messageId == message.id }
    val playing = active?.playing == true
    val loading = active?.loading == true
    val durationMs = active?.durationMs?.takeIf { it > 0 } ?: (message.durationMs ?: 0L)
    val positionMs = active?.positionMs ?: 0L
    val fraction = if (durationMs > 0) (positionMs.toFloat() / durationMs).coerceIn(0f, 1f) else 0f

    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val presentation = remember(voicePlayer, message.id, message.conversationId, message.audioPath, message.deletedAt, message.expiresAtEpochMs) {
        voicePlayer.bind(message)
    }
    val foreground = { lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) }
    DisposableEffect(presentation, lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) voicePlayer.releaseIfActive(presentation)
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); voicePlayer.releaseIfActive(presentation) }
    }

    Column {
        Row(verticalAlignment = Alignment.CenterVertically) {
            // play / pause circle
            Box(
                Modifier
                    .size(34.dp)
                    .clip(CircleShape)
                    .background(contentColor.copy(alpha = 0.18f))
                    .clickable(onClickLabel = when {
                        loading -> "Cancel loading voice note"
                        playing -> "Pause voice note"
                        else -> "Play voice note"
                    }) { voicePlayer.toggle(presentation, foreground) },
                contentAlignment = Alignment.Center,
            ) {
                if (loading) {
                    CircularProgressIndicator(modifier = Modifier.size(15.dp), strokeWidth = 2.dp, color = contentColor)
                } else {
                    Icon(
                        if (playing) PulseIcons.Pause else PulseIcons.Play,
                        contentDescription = if (playing) "Pause" else "Play voice message",
                        tint = contentColor,
                        modifier = Modifier.size(20.dp),
                    )
                }
            }
            Spacer(Modifier.width(8.dp))
            val bars = active?.waveform
            if (bars != null) {
                Row(horizontalArrangement = Arrangement.spacedBy(2.dp), verticalAlignment = Alignment.CenterVertically) {
                    bars.forEachIndexed { i, level ->
                        val lit = (i + 1f) / bars.size <= fraction
                        Box(Modifier.width(3.dp).height((3 + level * 16f).dp).clip(RoundedCornerShape(2.dp))
                            .background(contentColor.copy(alpha = if (lit) 1f else 0.4f)))
                    }
                }
            } else {
                Box(Modifier.width(96.dp).height(3.dp).clip(CircleShape).background(contentColor.copy(alpha = 0.28f))) {
                    Box(Modifier.fillMaxWidth(fraction).height(3.dp).background(contentColor))
                }
            }
            Spacer(Modifier.width(8.dp))
            Text(
                if (durationMs > 0) {
                    formatRecordTimer(positionMs) + " / " + formatRecordTimer(durationMs)
                } else {
                    "Voice"
                },
                style = MaterialTheme.typography.labelSmall,
                color = contentColor.copy(alpha = 0.8f),
            )
            // Speed chip - API 23+ only (setPlaybackParams guard).
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                Spacer(Modifier.width(6.dp))
                Surface(
                    shape = RoundedCornerShape(999.dp),
                    color = contentColor.copy(alpha = 0.16f),
                    modifier = Modifier.clickable { voicePlayer.cycleRate() },
                ) {
                    Text(
                        if (rate % 1f == 0f) "${rate.toInt()}x" else "${rate}x",
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = FontWeight.SemiBold,
                        color = contentColor,
                        modifier = Modifier.padding(horizontal = 7.dp, vertical = 2.dp),
                    )
                }
            }
        }

        if (active != null && voicePlayer.canSeek(presentation)) {
            VoiceNotePosition(presentation, voicePlayer, fraction, contentColor)
        }

        // Transcript strip (spec §1 row 15).
        val transcript = message.transcript
        if (transcript != null) {
            Spacer(Modifier.height(7.dp))
            Box(Modifier.fillMaxWidth().height(1.dp).background(contentColor.copy(alpha = 0.22f)))
            Spacer(Modifier.height(5.dp))
            Text(
                transcript,
                style = MaterialTheme.typography.bodySmall,
                fontStyle = FontStyle.Italic,
                color = contentColor.copy(alpha = 0.88f),
            )
        } else if (onTranscribe != null && !message.id.startsWith(TEMP_MESSAGE_PREFIX)) {
            Spacer(Modifier.height(7.dp))
            if (transcribing) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(modifier = Modifier.size(10.dp), strokeWidth = 1.4.dp, color = contentColor.copy(alpha = 0.7f))
                    Spacer(Modifier.width(6.dp))
                    Text(
                        "Transcribing…",
                        style = MaterialTheme.typography.labelSmall,
                        color = contentColor.copy(alpha = 0.7f),
                    )
                }
            } else {
                Text(
                    "Transcribe",
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.SemiBold,
                    color = contentColor.copy(alpha = 0.85f),
                    modifier = Modifier
                        .clip(RoundedCornerShape(999.dp))
                        .background(contentColor.copy(alpha = 0.14f))
                        .clickable(onClick = onTranscribe)
                        .padding(horizontal = 9.dp, vertical = 3.dp),
                )
            }
        }
    }
}

/** "m:ss" - record bar + voice bubble time labels. */
private fun formatRecordTimer(ms: Long): String {
    val totalSeconds = ms / 1000
    return "%d:%02d".format(totalSeconds / 60, totalSeconds % 60)
}

// ── D31 hold-to-record voice capture ────────────────────────────────────

/** R2-C item 5 - mm:ss countdown for the slow-mode composer chip. */
private fun slowCountdown(totalSeconds: Int): String {
    val safe = totalSeconds.coerceAtLeast(0)
    return "%d:%02d".format(safe / 60, safe % 60)
}

/**
 * The composer's right slot - ALWAYS the same node across idle → recording
 * so a press gesture started on the mic survives the recording bar replacing
 * the composer (release then lands where the finger went down).
 *
 *   • idle, blank draft → MIC: press-and-hold starts recording (the gesture
 *     starts only when [micVisible]; it keeps running until release even
 *     though the slot has switched to its recording look).
 *   • recording → SEND arrow: release (no cancel drag) sends, sliding LEFT
 *     past ~96dp arms cancel ("Release to cancel" shows in the bar) and
 *     release discards. [onRecordArm] carries the armed state to the bar.
 *   • idle with text → plain send (tap).
 */
@Composable
private fun HoldRecordSlot(
    recording: Boolean,
    sending: Boolean,
    micVisible: Boolean,
    canSend: Boolean,
    onRecordStart: () -> Unit,
    onRecordArm: (Boolean) -> Unit,
    onRecordFinish: (Boolean) -> Unit,
    onSend: () -> Unit,
    /** R2-C item 5 - false while slow mode counts: gestures and taps dead. */
    enabled: Boolean = true,
) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    val density = LocalDensity.current
    val cancelThresholdPx = remember(density) { with(density) { 96.dp.toPx() } }
    val currentMicVisible by rememberUpdatedState(micVisible)
    val currentEnabled by rememberUpdatedState(enabled)
    val currentRecordStart by rememberUpdatedState(onRecordStart)
    val currentRecordArm by rememberUpdatedState(onRecordArm)
    val currentRecordFinish by rememberUpdatedState(onRecordFinish)
    Box(
        contentAlignment = Alignment.Center,
        modifier = Modifier
            .size(48.dp)
            .pointerInput(Unit) {
                awaitEachGesture {
                    val down = awaitFirstDown(requireUnconsumed = false)
                    if (!currentMicVisible || !currentEnabled) return@awaitEachGesture
                    down.consume()
                    currentRecordStart()
                    var dragX = 0f
                    var armed = false
                    while (true) {
                        val event = awaitPointerEvent()
                        val change = event.changes.firstOrNull() ?: break
                        if (!change.pressed) break
                        dragX += change.positionChange().x
                        change.consume()
                        val nowArmed = dragX < -cancelThresholdPx
                        if (nowArmed != armed) {
                            armed = nowArmed
                            currentRecordArm(armed)
                        }
                    }
                    currentRecordFinish(armed)
                }
            }
            .clip(CircleShape)
            .background(
                when {
                    // EMB: active states ride the ember gradient; idle is dark ink.
                    recording -> Brush.linearGradient(roomInk.gradient)
                    canSend -> Brush.linearGradient(roomInk.gradient)
                    else -> SolidColor(roomInk.roundAction)
                },
                CircleShape,
            )
            .then(
                if (recording || micVisible) {
                    // The gesture remains hold-to-record for touch. Assistive
                    // activation uses the same reviewed start/send/cancel paths.
                    Modifier.semantics(mergeDescendants = true) {
                        role = Role.Button
                        if (!enabled || (recording && sending)) {
                            disabled()
                        } else if (recording) {
                            onClick(label = "Send voice note") {
                                onRecordArm(false)
                                onRecordFinish(false)
                                true
                            }
                            customActions = listOf(CustomAccessibilityAction("Cancel voice note") {
                                onRecordArm(false)
                                onRecordFinish(true)
                                true
                            })
                        } else {
                            onClick(label = "Start voice note") {
                                onRecordStart()
                                true
                            }
                        }
                    }
                } else {
                    Modifier.clickable(enabled = canSend && enabled, role = Role.Button, onClick = onSend)
                }
            ),
    ) {
        when {
            recording && sending -> CircularProgressIndicator(
                modifier = Modifier.size(18.dp),
                strokeWidth = 2.dp,
                color = roomInk.onAction,
            )
            recording -> Icon(
                PulseIcons.PaperPlane,
                contentDescription = "Release to send the voice note",
                tint = roomInk.onAction,
                modifier = Modifier.size(20.dp),
            )
            micVisible -> Icon(
                PulseIcons.Mic,
                contentDescription = "Hold to record a voice note - slide left to cancel",
                tint = Color.White.copy(alpha = if (enabled) 0.85f else 0.35f),
                modifier = Modifier.size(20.dp),
            )
            else -> Icon(
                PulseIcons.PaperPlane,
                contentDescription = "Send message",
                tint = if (canSend && enabled) roomInk.onAction else roomInk.body.copy(alpha = .52f),
                modifier = Modifier.size(20.dp),
            )
        }
    }
}

/**
 * The left section while recording: cancel button, pulsing red dot, m:ss timer,
 * LIVE waveform bars (one per 100ms amplitude sample, deterministic from the
 * mic readings - no random) and the release hint. Replaces only the composer
 * text; the right slot [HoldRecordSlot] stays mounted for the release.
 */
@Composable
private fun RecordBarContent(
    recordMs: Long,
    amps: List<Float>,
    sending: Boolean,
    cancelArmed: Boolean,
    onCancel: () -> Unit,
) {
    Row(
        Modifier.fillMaxWidth().padding(start = 4.dp, end = 4.dp, top = 2.dp, bottom = 2.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconButton(
            onClick = onCancel,
            enabled = !sending,
            modifier = Modifier.clip(CircleShape),
        ) {
            Icon(PulseIcons.X, contentDescription = "Cancel recording", tint = PulsePalette.Rose)
        }
        Spacer(Modifier.width(4.dp))
        // Red pulsing dot - infinite alpha breathing.
        val dotAlpha = pulseInfiniteFloat(
            initialValue = 1f,
            targetValue = 0.25f,
            durationMillis = 650,
            repeatMode = RepeatMode.Reverse,
            label = "recordPulse",
        )
        Box(
            Modifier
                .size(12.dp)
                .alpha(dotAlpha)
                .clip(CircleShape)
                .background(PulsePalette.Rose),
        )
        Spacer(Modifier.width(10.dp))
        Text(
            formatRecordTimer(recordMs),
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.SemiBold,
            color = PulsePalette.Rose,
        )
        Spacer(Modifier.width(10.dp))
        RecordWaveform(
            amps = amps,
            tint = PulsePalette.Rose,
            modifier = Modifier.weight(1f),
        )
        Spacer(Modifier.width(8.dp))
        when {
            sending -> Row(verticalAlignment = Alignment.CenterVertically) {
                CircularProgressIndicator(modifier = Modifier.size(14.dp), strokeWidth = 2.dp, color = PulsePalette.Emerald)
                Spacer(Modifier.width(6.dp))
                Text(
                    "Sending…",
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            cancelArmed -> Text(
                "‹ Release to cancel",
                style = MaterialTheme.typography.labelMedium,
                fontWeight = FontWeight.SemiBold,
                color = PulsePalette.Rose,
            )
            else -> Text(
                "Release to send",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

/**
 * Live hold-to-record waveform - one bar per amplitude sample (the VM keeps
 * the last [PulseMedia.RECORD_WAVEFORM_BARS]). Bar height is a pure function
 * of the recorded amplitude (4..24dp), nothing random.
 */
@Composable
private fun RecordWaveform(
    amps: List<Float>,
    tint: Color,
    modifier: Modifier = Modifier,
) {
    Row(
        modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        repeat(PulseMedia.RECORD_WAVEFORM_BARS) { i ->
            val amp = amps.getOrNull(i) ?: 0.06f
            Box(
                Modifier
                    .size(width = 3.dp, height = (4 + amp * 20).dp)
                    .clip(RoundedCornerShape(2.dp))
                    .background(tint.copy(alpha = 0.85f)),
            )
        }
    }
}

/**
 * D30/D31 permission-denied explainer - an honest inline row above the
 * composer with a jump to the app's Settings page. No crash, no dead end;
 * dismissible; the permission launchers clear the state on grant.
 */
@Composable
private fun PermissionExplainer(
    message: String,
    onOpenSettings: () -> Unit,
    onDismiss: () -> Unit,
) {
    Surface(
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.7f),
        shape = RoundedCornerShape(12.dp),
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 14.dp, vertical = 4.dp),
    ) {
        Row(
            Modifier.padding(start = 12.dp, end = 4.dp, top = 4.dp, bottom = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                PulseIcons.Lock,
                contentDescription = null,
                tint = PulsePalette.Amber,
                modifier = Modifier.size(16.dp),
            )
            Spacer(Modifier.width(8.dp))
            Text(
                message,
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.weight(1f),
            )
            TextButton(onClick = onOpenSettings) {
                Text("Open Settings", style = MaterialTheme.typography.labelMedium)
            }
            IconButton(onClick = onDismiss, modifier = Modifier.size(28.dp)) {
                Icon(PulseIcons.X, contentDescription = "Dismiss", modifier = Modifier.size(14.dp))
            }
        }
    }
}

/** App-info settings page - the jump target for the permission explainers. */
private fun openAppSettings(context: android.content.Context) {
    runCatching {
        context.startActivity(
            Intent(
                Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                Uri.fromParts("package", context.packageName, null),
            ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
        )
    }
}

/**
 * Wave 2 live poll card (spec §1 rows 2/3/4): header, bold question,
 * single-choice option rows with animated %-fill bars, vote footer and the
 * creator-only End button. Own pick derives ONLY from poll.pickFor(viewerId)
 * - myOptionId is actor-relative on relays and null on history (proven bug).
 */
@Composable
internal fun PollCard(
    message: Message,
    viewerId: String?,
    mine: Boolean,
    onVote: ((pollId: String, optionId: String) -> Unit)?,
    onClose: ((pollId: String) -> Unit)?,
    modifier: Modifier = Modifier,
) {
    val poll = message.poll
    if (poll == null) {
        Text(message.body.ifBlank { "Poll is waiting to send" }, modifier = modifier.padding(12.dp))
        return
    }
    val closed = poll.closed
    val picked = poll.pickFor(viewerId)
    val total = maxOf(poll.totalVotes, poll.options.sumOf { it.voteCount })
    val shape = RoundedCornerShape(14.dp)

    Surface(
        shape = shape,
        color = Color.Transparent,
        modifier = modifier.widthIn(max = 300.dp),
    ) {
        Column(
            Modifier
                .background(
                    if (mine) {
                        Brush.linearGradient(listOf(PulsePalette.Emerald, PulsePalette.EmeraldDeep))
                    } else {
                        SolidColor(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.85f))
                    },
                    shape,
                )
                .padding(12.dp),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(
                    PulseIcons.Poll,
                    contentDescription = null,
                    tint = if (mine) Color.White else PulsePalette.Emerald,
                    modifier = Modifier.size(14.dp),
                )
                Spacer(Modifier.width(6.dp))
                Text(
                    if (closed) "Poll · Final results" else "Live poll",
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.SemiBold,
                    color = if (mine) Color.White.copy(alpha = 0.85f) else PulsePalette.Emerald,
                )
            }
            Spacer(Modifier.height(5.dp))
            Text(
                poll.question,
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold,
                color = if (mine) Color.White else MaterialTheme.colorScheme.onSurface,
            )
            Spacer(Modifier.height(8.dp))
            poll.options.forEach { option ->
                val isPick = picked == option.id
                val targetFraction = if (total > 0) option.voteCount.toFloat() / total else 0f
                val fill by animateFloatAsState(
                    targetValue = targetFraction,
                    animationSpec = tween(350),
                    label = "pollFill-${option.id}",
                )
                val canVote = !closed && picked == null && onVote != null && !message.id.startsWith(TEMP_MESSAGE_PREFIX)
                Box(
                    Modifier
                        .fillMaxWidth()
                        .padding(vertical = 2.dp)
                        .clip(RoundedCornerShape(9.dp))
                        .background(
                            if (isPick) {
                                (if (mine) Color.White.copy(alpha = 0.2f) else PulsePalette.Emerald.copy(alpha = 0.16f))
                            } else {
                                (if (mine) Color.White.copy(alpha = 0.08f) else MaterialTheme.colorScheme.surface.copy(alpha = 0.6f))
                            },
                        )
                        .then(if (canVote) Modifier.clickable { onVote?.invoke(poll.id, option.id) } else Modifier)
                        .padding(horizontal = 9.dp, vertical = 7.dp),
                ) {
                    // animated %-fill bar behind the option label
                    Box(
                        Modifier
                            .matchParentSize()
                            .fillMaxWidth(fill)
                            .background((if (mine) Color.White else PulsePalette.Emerald).copy(alpha = 0.16f)),
                    )
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            option.text,
                            style = MaterialTheme.typography.bodyMedium,
                            fontWeight = if (isPick) FontWeight.SemiBold else FontWeight.Medium,
                            color = if (mine) Color.White else MaterialTheme.colorScheme.onSurface,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier.weight(1f),
                        )
                        if (isPick) {
                            Icon(
                                PulseIcons.Check,
                                contentDescription = "Your pick",
                                tint = if (mine) Color.White else PulsePalette.Emerald,
                                modifier = Modifier
                                    .padding(start = 5.dp)
                                    .size(13.dp),
                            )
                        }
                        Text(
                            "${option.voteCount}",
                            style = MaterialTheme.typography.labelSmall,
                            fontWeight = FontWeight.SemiBold,
                            color = if (mine) Color.White.copy(alpha = 0.8f) else MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(start = 5.dp),
                        )
                    }
                }
            }
            Spacer(Modifier.height(7.dp))
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    when {
                        closed && total == 0 -> "Voting closed · no votes"
                        total == 0 -> "No votes yet"
                        closed -> "$total ${if (total == 1) "vote" else "votes"} · final"
                        else -> "$total ${if (total == 1) "vote" else "votes"} · tap an option to vote"
                    },
                    style = MaterialTheme.typography.labelSmall,
                    color = if (mine) Color.White.copy(alpha = 0.72f) else MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.weight(1f),
                )
                if (mine && !closed && onClose != null && !message.id.startsWith(TEMP_MESSAGE_PREFIX)) {
                    Text(
                        "End poll",
                        style = MaterialTheme.typography.labelMedium,
                        fontWeight = FontWeight.SemiBold,
                        color = if (mine) Color.White else PulsePalette.Rose,
                        modifier = Modifier
                            .clip(RoundedCornerShape(8.dp))
                            .clickable { onClose(poll.id) }
                            .padding(horizontal = 6.dp, vertical = 2.dp),
                    )
                }
            }
        }
    }
}

/** A received preview is metadata, never a request to fetch a remote tracking image. */
@Composable
private fun LinkPreviewCard(
    preview: LinkPreviewInfo,
    mine: Boolean,
) {
    val context = LocalContext.current
    val destination = remember(preview.url) {
        val raw = preview.url
        if (raw.length !in 1..2048 || raw.any { it <= ' ' || it == '\\' || it == '\u007f' }) null
        else runCatching { java.net.URI(raw) }.getOrNull()?.takeIf {
            it.scheme?.lowercase(java.util.Locale.ROOT) in setOf("http", "https") &&
                !it.host.isNullOrBlank() && it.rawUserInfo == null && it.port in -1..65535 && it.port != 0
        }
    }
    val host = destination?.host
    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(10.dp))
            .background(if (mine) Color.White.copy(alpha = 0.15f) else MaterialTheme.colorScheme.surface.copy(alpha = 0.75f))
            .clickable(enabled = destination != null, role = androidx.compose.ui.semantics.Role.Button) {
                destination?.let { target ->
                    runCatching {
                        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(target.toASCIIString())).apply {
                            addCategory(Intent.CATEGORY_BROWSABLE)
                            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                        }
                        context.startActivity(intent)
                    }
                }
            }
            .padding(8.dp),
    ) {
        Text(
            preview.title?.takeIf { it.isNotBlank() } ?: host ?: "Link",
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.SemiBold,
            color = if (mine) Color.White else MaterialTheme.colorScheme.onSurface,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
        preview.description?.takeIf { it.isNotBlank() }?.let { description ->
            Text(
                description,
                style = MaterialTheme.typography.bodySmall,
                color = if (mine) Color.White.copy(alpha = 0.8f) else MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
        }
        Spacer(Modifier.height(3.dp))
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                PulseIcons.Link,
                contentDescription = null,
                tint = if (mine) Color.White.copy(alpha = 0.7f) else PulsePalette.Emerald,
                modifier = Modifier.size(11.dp),
            )
            Spacer(Modifier.width(4.dp))
            Text(
                host ?: "Link unavailable",
                style = MaterialTheme.typography.labelSmall,
                color = if (mine) Color.White.copy(alpha = 0.65f) else MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

/**
 * Wave 2 topic rail - GROUP rooms only (spec §1 row 9). General = WHOLE room
 * (activeTopicId == null, unfiltered); topic chips show {emoji} {name} plus a
 * capped count badge; the dashed trailing "+" chip unfolds the inline create
 * panel (name ≤32 + emoji row). Tap a chip → [onSelect].
 */
@Composable
private fun TopicBar(
    topics: List<Topic>,
    activeTopicId: String?,
    onSelect: (String?) -> Unit,
    onCreate: (name: String, emoji: String) -> Unit,
) {
    var creating by remember { mutableStateOf(false) }
    Surface(color = MaterialTheme.colorScheme.surface.copy(alpha = 0.94f)) {
        Column(Modifier.fillMaxWidth()) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(horizontal = 10.dp, vertical = 6.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                TopicChip(
                    emoji = TOPIC_ICON_DEFAULT,
                    label = "General",
                    count = null,
                    active = activeTopicId == null,
                    onClick = {
                        creating = false
                        onSelect(null)
                    },
                )
                topics.forEach { topic ->
                    TopicChip(
                        emoji = topicIconId(topic.emoji),
                        label = topic.unreadCount?.takeIf { it > 0 }?.let { "${topic.name} · $it unread" } ?: topic.name,
                        count = topic.messageCount,
                        active = activeTopicId == topic.id,
                        onClick = {
                            creating = false
                            onSelect(topic.id)
                        },
                    )
                }
                // dashed "+" chip - opens the inline create panel
                Box(
                    Modifier
                        .clip(RoundedCornerShape(999.dp))
                        .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.45f))
                        .pulseDashedBorder(MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.55f), cornerRadius = 999.dp)
                        .clickable { creating = !creating }
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        "+",
                        style = MaterialTheme.typography.labelLarge,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            if (creating) {
                TopicCreatePanel(
                    onCreate = { name, emoji ->
                        creating = false
                        onCreate(name, emoji)
                    },
                    onCancel = { creating = false },
                )
            }
        }
    }
}

/**
 * Inline topic-create panel - name field (≤32 chars) + registry icon choice
 * row (icon-ids.ts TOPIC_ICON_IDS); glyphs render via [pulseTopicGlyph].
 */
private val TOPIC_ICON_PRESETS = TOPIC_ICON_IDS
@Composable
private fun TopicCreatePanel(
    onCreate: (name: String, emoji: String) -> Unit,
    onCancel: () -> Unit,
) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    var name by remember { mutableStateOf("") }
    var emoji by remember { mutableStateOf(TOPIC_ICON_DEFAULT) }
    Column(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 10.dp, vertical = 4.dp)
            .clip(RoundedCornerShape(12.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f))
            .padding(10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.weight(1f)) {
                BasicField(
                    value = name,
                    onValueChange = { if (it.length <= 32) name = it },
                    placeholder = "Topic name",
                    modifier = Modifier.fillMaxWidth(),
                )
            }
            Spacer(Modifier.width(8.dp))
            Text(
                "${name.length}/32",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.width(8.dp))
            Text(
                "Create",
                style = MaterialTheme.typography.labelMedium,
                fontWeight = FontWeight.SemiBold,
                color = if (name.isBlank()) MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.5f) else PulsePalette.Emerald,
                modifier = Modifier
                    .clip(RoundedCornerShape(8.dp))
                    .clickable(enabled = name.isNotBlank()) { onCreate(name.trim(), emoji) }
                    .padding(horizontal = 8.dp, vertical = 4.dp),
            )
            Text(
                "Cancel",
                style = MaterialTheme.typography.labelMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier
                    .clip(RoundedCornerShape(8.dp))
                    .clickable(onClick = onCancel)
                    .padding(horizontal = 8.dp, vertical = 4.dp),
            )
        }
        Spacer(Modifier.height(6.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            TOPIC_ICON_PRESETS.forEach { id ->
                Box(
                    Modifier
                        .clip(CircleShape)
                        .background(if (id == emoji) roomInk.action.copy(alpha = 0.22f) else Color.Transparent)
                        .clickable { emoji = id }
                        .padding(6.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        pulseTopicGlyph(id),
                        contentDescription = null,
                        tint = if (id == emoji) roomInk.action else MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.size(17.dp),
                    )
                }
            }
        }
    }
}

/** One topic chip - registry icon + label + optional count badge (99+ cap). */
@Composable
private fun TopicChip(
    emoji: String,
    label: String,
    count: Int?,
    active: Boolean,
    onClick: () -> Unit,
) {
    val roomInk = app.pulse.ui.rememberPulseRoomInk()
    Surface(
        shape = RoundedCornerShape(999.dp),
        color = if (active) PulsePalette.Emerald.copy(alpha = 0.18f) else MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.45f),
        border = if (active) androidx.compose.foundation.BorderStroke(1.dp, PulsePalette.Emerald.copy(alpha = 0.45f)) else null,
    ) {
        Row(
            Modifier
                .clickable(onClick = onClick)
                .padding(horizontal = 11.dp, vertical = 6.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            Icon(
                pulseTopicGlyph(emoji),
                contentDescription = null,
                tint = if (active) roomInk.action else MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.size(13.dp),
            )
            Text(
                label,
                style = MaterialTheme.typography.labelMedium,
                fontWeight = if (active) FontWeight.SemiBold else FontWeight.Medium,
                color = if (active) PulsePalette.EmeraldDeep else MaterialTheme.colorScheme.onSurfaceVariant,
            )
            if (count != null && count > 0) {
                Text(
                    if (count > 99) "99+" else "$count",
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.SemiBold,
                    color = if (active) PulsePalette.EmeraldDeep else MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.7f),
                )
            }
        }
    }
}

// ── Wave 6 - DM safety-number sheet (web safety-sheet parity) ───────────

private fun safetyStamp(iso: String): String = runCatching {
    java.time.format.DateTimeFormatter.ofPattern("MMM d, HH:mm")
        .withZone(java.time.ZoneId.systemDefault()).format(java.time.Instant.parse(iso))
}.getOrDefault("")

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun SafetyNumberSheetHost(
    safety: ChatRoomViewModel.SafetyUi,
    onDismiss: () -> Unit,
    onVerify: () -> Unit,
    onReset: () -> Unit,
    onRetry: () -> Unit,
) {
    val sheetState = rememberModalBottomSheetState()
    val groups = safety.state?.takeIf { it.peerId == safety.peerId }?.let {
        app.pulse.protocol.SafetyGrid.groups(it.safetyNumber)
    }.orEmpty()
    val marked = groups.isNotEmpty() && safety.state?.verified == true
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = sheetState) {
        Column(Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 20.dp).padding(bottom = 30.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(
                    PulseIcons.Shield,
                    contentDescription = null,
                    tint = if (marked) PulsePalette.Emerald else MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.width(10.dp))
                Column {
                    Text("Safety number", fontWeight = FontWeight.Bold, fontSize = 17.sp)
                    Text(
                        when { marked -> "Comparison marked"; groups.isNotEmpty() -> "Not marked"; safety.busy -> "Checking…"; else -> "Unavailable" },
                        fontSize = 12.sp,
                        color = if (marked) PulsePalette.Emerald else MaterialTheme.colorScheme.tertiary,
                    )
                }
            }
            Spacer(Modifier.height(8.dp))
            // Section-5 "Encryption identity claims": the number is an owner-
            // private comparison mark over public account IDs - not a device
            // key proof, and not end-to-end encryption. Say so here, where the
            // strongest claim lives (the mirror info page already does).
            Text(
                "This number compares public account IDs. It is not a device encryption key and does not prove end-to-end encryption.",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontSize = 12.sp,
            )
            Spacer(Modifier.height(14.dp))
            when {
                safety.busy && safety.state == null -> Row(Modifier.padding(vertical = 12.dp)) {
                    CircularProgressIndicator(Modifier.size(20.dp), strokeWidth = 2.dp)
                }
                safety.state != null && groups.isNotEmpty() -> {
                    app.pulse.ui.PulseComparisonGrid(groups, MaterialTheme.colorScheme.onSurfaceVariant,
                        MaterialTheme.colorScheme.surfaceVariant)
                    Spacer(Modifier.height(12.dp))
                    Text(
                        "Compare all 12 groups with your contact. If they match, you can save a private comparison mark.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        fontSize = 13.sp,
                    )
                    Spacer(Modifier.height(14.dp))
                    if (safety.state.verified) {
                        Text(
                            safety.state.verifiedAtIso?.let { "Comparison marked · ${safetyStamp(it)}" } ?: "Comparison marked",
                            color = PulsePalette.Emerald,
                            fontWeight = FontWeight.SemiBold,
                            fontSize = 13.sp,
                        )
                        Spacer(Modifier.height(8.dp))
                        TextButton(onClick = onReset, enabled = !safety.busy) { Text("Remove comparison mark") }
                    } else {
                        Button(
                            onClick = onVerify,
                            enabled = !safety.busy,
                            modifier = Modifier.fillMaxWidth(),
                        ) { Text("Mark comparison") }
                    }
                }
                else -> app.pulse.ui.PulseRecoveryNotice(
                    message = "The account comparison code is unavailable.", actionLabel = "Retry account comparison", onAction = onRetry,
                )
            }
        }
    }
}
