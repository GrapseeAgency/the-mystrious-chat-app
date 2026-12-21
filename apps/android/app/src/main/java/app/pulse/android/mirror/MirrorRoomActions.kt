package app.pulse.android.mirror

import app.pulse.domain.model.allowsDetachedInteractionBody
import app.pulse.domain.model.mayPrepareForward
import app.pulse.domain.model.mayCopyReviewedBody

import app.pulse.domain.sync.canUseSavedLibrary
import app.pulse.domain.model.hasWhisperlineMarker
import app.pulse.domain.model.unavailableInteraction
import app.pulse.domain.model.queuedInteractionLabel
import app.pulse.domain.model.mayPresentWhisperline
import app.pulse.ui.media.AnuxeveWhisperline

import app.pulse.ui.media.AnuxeveEmojiBurst
import app.pulse.ui.media.EmojiBurstStyle

import app.pulse.ui.media.ChatLocationPrivacy
import app.pulse.ui.media.ChatLocationRequest
import app.pulse.ui.media.rememberChatLocationRequest
import androidx.compose.runtime.collectAsState
import androidx.compose.material3.TextButton
import androidx.lifecycle.repeatOnLifecycle

import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.runtime.rememberCoroutineScope
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.sync.threadRootAvailable
import app.pulse.domain.sync.threadAccessDenied
import app.pulse.domain.usecase.SendMessageUseCase
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.map
import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding

import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size

import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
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
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.model.Message
import app.pulse.domain.model.PollInfo
import app.pulse.domain.model.ConversationMember
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.EffectPayloadDto
import kotlinx.serialization.json.Json
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch

/**
 * R73 - the message-level surface the mirror was missing entirely (web
 * MessageActionMenu chat-room.tsx:6401-6573): the reaction strip, Reply,
 * Reply in thread, Copy text, Forward to chat, Save/Unsave, Convert to task,
 * Remind me, Pin/Unpin, Message info, Edit message and Delete for everyone -
 * every row riding the REAL repository routes. Also the forward/thread/poll/
 * sticker/location/who-reacted surfaces the web mounts around the room.
 */

/** web icon-ids.ts REACTION_IDS - the wire values + the glyph + the label. */
internal object MirrorReactions {
    data class Def(val id: String, val label: String, val glyph: String)

    val ALL = listOf(
        Def("heart", "Heart", "PHeartStraight"),
        Def("fire", "Fire", "LFlame"),
        Def("laugh", "Laugh", "PMaskHappy"),
        Def("wow", "Wow", "PEyes"),
        Def("sad", "Sad", "PSmileySad"),
        Def("celebrate", "Celebrate", "PConfetti"),
        Def("thumbsup", "Thumbs up", "PThumbsUp"),
    )

    fun glyphOf(id: String): String = ALL.firstOrNull { it.id == id }?.glyph ?: "PHeartStraight"
}

/**
 * The web GlassMenu action panel, glass-deep #1c1610/95, rounded 16, hairline
 * ring, w-260 - identical language to MirrorKebabMenu. Rows disabled exactly
 * where the web disables them (deleted/own/media rules, chat-room.tsx:6504+).
 */
@Composable
internal fun MirrorMessageActionPanel(
    message: Message,
    conversationId: String,
    viewerId: String,
    members: List<ConversationMember>,
    repository: PulseRepository,
    namedActionsAllowed: Boolean,
    roomCurrent: () -> Boolean,
    onReaction: (String) -> Unit,
    onReply: () -> Unit,
    onEdit: () -> Unit,
    onThread: () -> Unit,
    onForward: () -> Unit,
    onRemind: () -> Unit,
    onInfo: () -> Unit,
    beginDeletePresentation: (String)->(() -> Unit),
    onDeleted: () -> Unit,
    onTaskCreated: (String) -> Unit,
    onDismiss: () -> Unit,
) {
    val mine = message.authorId == viewerId
    val deleted = message.deletedAt != null
    val isTextKind = message.kind == Message.Kind.TEXT
    // live saved-library truth (web isSaved = saved list contains the id)
    val savedList by repository.observeSavedPage(listOf(message.id)).collectAsState(initial = emptyList())
    val saved = savedList.any { it.message.id == message.id }
    // optimistic local overrides so the panel reacts on the same tap
    var savedLocal by remember(message.id) { mutableStateOf(saved) }
    LaunchedEffect(saved) { savedLocal = saved }
    var reviewedPinAt by remember(message.id, message.pinnedAt) { mutableStateOf(message.pinnedAt) }
    val pinnedLocal = reviewedPinAt != null
    var pendingOp by remember(message.id) { mutableStateOf<String?>(null) }
    var note by remember(message.id) { mutableStateOf<String?>(null) }
    var reviewDelete by remember(repository, conversationId, viewerId, message.id) { mutableStateOf(false) }
    val currentRoom by androidx.compose.runtime.rememberUpdatedState(roomCurrent)
    val clipboard = LocalClipboardManager.current
    val clipboardContext = LocalContext.current

    val actionScope = rememberCoroutineScope()
    val panelSession = remember(repository, viewerId) { repository.attachmentSessionKey() }
    val panelLive = remember(message.id, viewerId) { java.util.concurrent.atomic.AtomicBoolean(true) }
    androidx.compose.runtime.DisposableEffect(panelLive) { onDispose { panelLive.set(false) } }
    fun requireActionOwner() {
        if (!panelLive.get() || !currentRoom() || repository.viewerId != viewerId || panelSession == null ||
            repository.attachmentSessionKey() != panelSession) throw CancellationException("Message action owner changed")
    }
    fun op(name: String, block: suspend () -> String?) {
        if (pendingOp != null) return
        pendingOp = name
        note = null
        actionScope.launch {
            try {
                requireActionOwner()
                val result = block()
                currentCoroutineContext().ensureActive()
                requireActionOwner()
                note = result
            } catch (cancelled: CancellationException) { throw cancelled } catch (error: Exception) {
                requireActionOwner()
                note = when (name) {
                    "delete" -> "Deletion wasn't confirmed. Check the message before trying again."
                    "save" -> "The saved state wasn't confirmed. Try again."
                    "pin" -> "The pin change wasn't confirmed. Try again."
                    else -> "This action couldn't be confirmed. Try again."
                }
            } finally { pendingOp = null }
        }
    }

    val back: () -> Unit = {
        if (pendingOp == null) {
            if (reviewDelete) { reviewDelete = false; note = null } else onDismiss()
        }
    }
    androidx.activity.compose.BackHandler(onBack = back)
    val status = note ?: when (pendingOp) {
        "delete" -> "Waiting for deletion confirmation…"
        "save" -> "Updating saved state…"
        "pin" -> "Updating pin…"
        null -> null
        else -> "Confirming action…"
    }
    MirrorMessageActionViewport(reviewDelete, pendingOp == null, status, back) {
        if (reviewDelete) {
            Column(Modifier.fillMaxWidth().padding(horizontal = 6.dp, vertical = 8.dp)) {
                Text("This removes your message from this chat for everyone. It cannot be undone.",
                    color = BotanicalChrome.muted, fontSize = 15.sp, lineHeight = 21.sp,
                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 5.dp))
                MirrorActionRow("LTrash2", "Delete for everyone", destructive = true, enabled = pendingOp == null) {
                    op("delete") {
                        val live = repository.observeMessage(conversationId, message.id).first()
                        requireActionOwner()
                        if (live == null || !live.matchesReviewedDeletion(message, viewerId, conversationId)) {
                            reviewDelete = false
                            "The message changed. Nothing was deleted."
                        } else {
                            val present = beginDeletePresentation(live.id)
                            val fresh = repository.deleteMessageForPresentation(live.id, conversationId, live.topicId).getOrThrow()
                            requireActionOwner()
                            if (fresh) present()
                            onDeleted()
                            null
                        }
                    }
                }
            }
        } else Column(Modifier.fillMaxWidth().padding(bottom = 8.dp)) {
            if (!deleted) {
                MirrorActionHeading("React")
                MirrorReactionShelf(message, viewerId, pendingOp == null) { emoji -> onDismiss(); onReaction(emoji) }
            }
            if (deleted) {
                Text(
                    "This message was deleted.",
                    color = MirrorArt.Dim,
                    fontSize = 12.sp,
                    fontStyle = FontStyle.Italic,
                    modifier = Modifier.padding(horizontal = 14.dp, vertical = 6.dp),
                )
            }
            MirrorActionHeading("Respond")
            MirrorActionRow(glyph = "LCornerDownRight", label = "Reply", enabled = !deleted && pendingOp == null) { onDismiss(); onReply() }
            if (message.threadRootId == null && !deleted) {
                MirrorActionRow(glyph = "LMessagesSquare", label = "Reply in thread", enabled = pendingOp == null) { onDismiss(); onThread() }
            }
            MirrorActionHeading("Message tools")
            MirrorActionRow(glyph = "LCopy", label = "Copy text", enabled = pendingOp == null && !deleted && message.allowsDetachedInteractionBody && (!message.viewOnce || mine)) {
                op("copy") {
                    val live = repository.observeMessage(conversationId, message.id).first()
                    requireActionOwner()
                    if (live == null || !live.mayCopyReviewedBody(message, viewerId)) {
                        "The original message is no longer available to copy."
                    } else {
                        app.pulse.ui.text.SensitiveClipboard.copy(clipboardContext, "message", live.body)
                        onDismiss()
                        null
                    }
                }
            }
            if (message.mayPrepareForward()) MirrorActionRow(glyph = "LExternalLink", label = "Forward to chat",
                enabled = pendingOp == null && !deleted && !message.viewOnce && !message.hasUnrevealedMask) { onDismiss(); onForward() }
            if (!deleted && (savedLocal || message.canUseSavedLibrary)) {
                MirrorActionRow(
                    glyph = "LStar",
                    label = if (savedLocal) "Unsave" else "Save message",
                    active = savedLocal,
                    enabled = pendingOp == null,
                ) {
                    op("save") {
                        val next = repository.setMessageSaved(message.id, !savedLocal).getOrThrow()
                        requireActionOwner()
                        savedLocal = next
                        null
                    }
                }
            }
            if (message.threadRootId == null && !deleted && isTextKind) {
                MirrorActionRow(
                    glyph = "LListTodo",
                    label = "Convert to task",
                    enabled = pendingOp == null,
                ) {
                    op("task") {
                        repository.createKanbanCard(
                            conversationId = conversationId,
                            title = if (message.allowsDetachedInteractionBody) message.body.take(80) else "Follow up on message",
                            column = null,
                            assigneeId = null,
                            messageId = message.id,
                        ).getOrThrow()
                        requireActionOwner()
                        onTaskCreated("Task added to the board")
                        null
                    }
                }
            }
            if (!deleted) {
                MirrorActionRow(glyph = "LBell", label = "Remind me", enabled = pendingOp == null) { onDismiss(); onRemind() }
            }
            if (!deleted) {
                MirrorActionRow(
                    glyph = if (pinnedLocal) "LPinOff" else "LPin",
                    label = if (pinnedLocal) "Unpin" else "Pin",
                    enabled = pendingOp == null && namedActionsAllowed,
                ) {
                    op("pin") {
                        val reviewed = reviewedPinAt
                        val next = if (reviewed != null) {
                            repository.unpinReviewedMessage(message.copy(pinnedAt = reviewed)).getOrThrow()
                            repository.observeMessage(conversationId, message.id).first().let { it?.pinnedAt }
                        } else repository.pinMessage(message.id).getOrThrow().pinnedAt
                        requireActionOwner()
                        reviewedPinAt = next
                        null
                    }
                }
            }
            if (mine && !deleted) {
                MirrorActionRow(glyph = "LInfo", label = "Message info", enabled = pendingOp == null) { onDismiss(); onInfo() }
            }
            if (mine && !deleted && message.audioPath == null && message.filePath == null) {
                MirrorActionRow(glyph = "LPencilLine", label = "Edit message", enabled = pendingOp == null) { onDismiss(); onEdit() }
            }
            if (mine && !deleted && !message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) {
                MirrorActionHeading("Manage")
                MirrorActionRow("LTrash2", "Review deletion…", destructive = true, enabled = pendingOp == null) {
                    reviewDelete = true
                    note = null
                }
            }
        }
    }
}

internal enum class MessageActionHeaderMode { Top, Trailing, Scroll }

internal fun messageActionHeaderMode(
    bodyHeightPx: Int,
    bodyWidthPx: Int,
    headerPx: Int,
    hitPx: Int,
    trailingWidthPx: Int,
): MessageActionHeaderMode = when {
    bodyHeightPx >= headerPx + hitPx -> MessageActionHeaderMode.Top
    bodyHeightPx >= hitPx && bodyWidthPx >= trailingWidthPx -> MessageActionHeaderMode.Trailing
    else -> MessageActionHeaderMode.Scroll
}

internal data class MessageActionViewportBounds(
    val width: Int, val height: Int, val xMargin: Int, val yMargin: Int, val mode: MessageActionHeaderMode,
)

internal fun messageActionViewportBounds(
    safeWidth: Int, safeHeight: Int, widthCap: Int, heightCap: Int,
    normalX: Int, normalY: Int, minGutterWidth: Int, header: Int, hit: Int, trailingWidth: Int,
): MessageActionViewportBounds {
    val x = if (safeWidth >= minGutterWidth + 2 * normalX) normalX else 0
    val y = if (safeHeight >= header + hit + 2 * normalY) normalY else 0
    val width = minOf(widthCap, (safeWidth - 2 * x).coerceAtLeast(0))
    val height = minOf(heightCap, (safeHeight - 2 * y).coerceAtLeast(0))
    return MessageActionViewportBounds(width, height, x, y, messageActionHeaderMode(height, width, header, hit, trailingWidth))
}

/** Status is in the same bounded native scroller as actions, so even a long
 * result cannot consume the whole remaining render budget before Reply/Review. */
@Composable
private fun MirrorMessageActionViewport(
    reviewDelete: Boolean,
    canDismiss: Boolean,
    status: String?,
    back: () -> Unit,
    content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit,
) {
    // Entering confirmation must start with its warning, not the old menu's offset.
    val bodyScroll = remember(reviewDelete) { androidx.compose.foundation.ScrollState(0) }
    val title = if (reviewDelete) "Delete this message?" else "Message actions"
    val closeLabel = if (reviewDelete) "Cancel deletion" else "Close message actions"
    val pane = if (reviewDelete) "Review message deletion" else "Message actions"
    val headerTop = authoredChromeDp(4f)
    val headerHeight = maxOf(48.dp, authoredChromeDp(48f)) + headerTop
    val shape = RoundedCornerShape(authoredChromeDp(22f))
    val titleStart = authoredChromeDp(16f)
    val titleEnd = authoredChromeDp(6f)
    val capWidth = authoredChromeDp(412f)
    val capHeight = authoredChromeDp(544f)
    val standardX = authoredChromeDp(14f)
    val standardY = authoredChromeDp(10f)
    val strongContrast = app.pulse.ui.LocalPulseHighContrast.current
    val outline = authoredChromeDp(1f)
    val renderBody: @Composable (MessageActionHeaderMode) -> Unit = { mode ->
        Column(Modifier.fillMaxWidth().verticalScroll(bodyScroll)) {
            if (mode == MessageActionHeaderMode.Trailing) {
                Box(Modifier.fillMaxWidth().padding(start = titleStart, end = titleEnd, top = headerTop)) {
                    MirrorMessageActionTitle(title)
                }
            } else if (mode == MessageActionHeaderMode.Scroll) {
                MirrorMessageActionHeading(title, closeLabel, canDismiss, back, headerHeight, headerTop, titleStart, titleEnd)
            }
            if (status != null) {
                Text(status, color = BotanicalChrome.text, fontSize = 13.sp, lineHeight = 18.sp,
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 5.dp)
                        .semantics { liveRegion = androidx.compose.ui.semantics.LiveRegionMode.Polite })
            }
            content()
        }
    }
    val latestBody = androidx.compose.runtime.rememberUpdatedState(renderBody)
    val movableBody = remember {
        androidx.compose.runtime.movableContentOf<MessageActionHeaderMode> { mode -> latestBody.value.invoke(mode) }
    }
    Box(Modifier.fillMaxSize().background(Color(0x66000000))) {
        Box(Modifier.matchParentSize().clickable(enabled = canDismiss, onClick = back).clearAndSetSemantics {})
        BoxWithConstraints(Modifier.matchParentSize().shellDestinationViewport(dockFootprint = null),
            contentAlignment = Alignment.Center) {
            val density = androidx.compose.ui.platform.LocalDensity.current
            val plan = with(density) {
                messageActionViewportBounds(
                    maxWidth.roundToPx(), maxHeight.roundToPx(), capWidth.roundToPx(), capHeight.roundToPx(),
                    standardX.roundToPx(), standardY.roundToPx(), 160.dp.roundToPx(), headerHeight.roundToPx(),
                    48.dp.roundToPx(), 224.dp.roundToPx(),
                )
            }
            val mode = plan.mode
            val panelSize = with(density) {
                Modifier.padding(horizontal = plan.xMargin.toDp(), vertical = plan.yMargin.toDp())
                    .widthIn(max = plan.width.toDp()).fillMaxWidth().heightIn(max = plan.height.toDp())
            }
            Column(panelSize
                .clip(shape).background(BotanicalChrome.sheet)
                .then(if (strongContrast) Modifier.border(outline, BotanicalChrome.border, shape) else Modifier)
                .semantics { paneTitle = pane }
                .pointerInput(Unit) { awaitPointerEventScope { while (true) awaitPointerEvent() } }) {
                if (mode == MessageActionHeaderMode.Top) {
                    MirrorMessageActionHeading(title, closeLabel, canDismiss, back, headerHeight, headerTop, titleStart, titleEnd)
                }
                if (mode == MessageActionHeaderMode.Trailing) {
                    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.Top) {
                        Column(Modifier.weight(1f)) { movableBody(mode) }
                        MirrorMessageActionClose(closeLabel, canDismiss, back)
                    }
                } else {
                    movableBody(mode)
                }
            }
        }
    }
}

@Composable
private fun MirrorMessageActionHeading(
    title: String, closeLabel: String, canDismiss: Boolean, back: () -> Unit,
    height: androidx.compose.ui.unit.Dp, top: androidx.compose.ui.unit.Dp,
    start: androidx.compose.ui.unit.Dp, end: androidx.compose.ui.unit.Dp,
) {
    Row(Modifier.fillMaxWidth().height(height).padding(start = start, end = end, top = top),
        verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.weight(1f)) { MirrorMessageActionTitle(title) }
        MirrorMessageActionClose(closeLabel, canDismiss, back)
    }
}

@Composable
private fun MirrorMessageActionTitle(title: String) {
    Text(title, color = BotanicalChrome.text, fontSize = authoredChromeSp(20f), lineHeight = authoredChromeSp(24f),
        maxLines = 2, overflow = TextOverflow.Ellipsis, fontWeight = FontWeight.SemiBold,
        modifier = Modifier.semantics { heading() })
}

@Composable
private fun MirrorMessageActionClose(label: String, canDismiss: Boolean, back: () -> Unit) {
    Box(Modifier.size(48.dp).clip(RoundedCornerShape(authoredChromeDp(14f)))
        .clickable(enabled = canDismiss, role = Role.Button, onClick = back)
        .semantics { contentDescription = label }, contentAlignment = Alignment.Center) {
        MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(authoredChromeDp(18f)))
    }
}

@Composable
private fun MirrorActionHeading(label: String) {
    Text(label, color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp, fontWeight = FontWeight.SemiBold,
        modifier = Modifier.fillMaxWidth().padding(start = 15.dp, top = 9.dp, end = 12.dp, bottom = 3.dp).semantics { heading() })
}

@Composable
private fun MirrorReactionShelf(message: Message, viewerId: String, enabled: Boolean, onReaction: (String) -> Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 2.dp)) {
        val cols = mirrorBalancedColumns(maxWidth.value, itemCount = MirrorReactions.ALL.size, minimumWidthDp = 48f, gapDp = 4f)
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            MirrorReactions.ALL.chunked(cols).forEach { group ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    group.forEach { item ->
                        val active = message.reactions.any {
                            it.userId == viewerId && app.pulse.protocol.reactionId(it.emoji) == item.id
                        }
                        val shape = RoundedCornerShape(13.dp)
                        Box(
                            Modifier.weight(1f).height(48.dp).clip(shape)
                                .background(if (active) BotanicalChrome.selectionLow else Color.Transparent)
                                .selectable(selected = active, enabled = enabled, role = Role.Button, onClick = { onReaction(item.id) })
                                .semantics { contentDescription = if (active) "Remove ${item.label} reaction" else "React with ${item.label}" },
                            contentAlignment = Alignment.Center,
                        ) {
                            val ink = if (active) BotanicalChrome.accent else BotanicalChrome.text
                            if (item.glyph.startsWith("P")) MirrorPhosphorIcon(item.glyph, ink, Modifier.size(21.dp))
                            else MirrorLucideIcon(item.glyph, ink, Modifier.size(21.dp))
                        }
                    }
                    repeat(cols - group.size) { Spacer(Modifier.weight(1f)) }
                }
            }
        }
    }
}

@Composable
private fun MirrorActionRow(
    glyph: String,
    label: String,
    active: Boolean = false,
    destructive: Boolean = false,
    enabled: Boolean = true,
    onClick: () -> Unit,
) {
    val tint = when {
        destructive -> Color(0xFFF9ACA9)
        active -> BotanicalChrome.accent
        else -> BotanicalChrome.text
    }
    Row(
        Modifier
            .fillMaxWidth().padding(horizontal = 6.dp)
            .heightIn(min = 48.dp).clip(RoundedCornerShape(12.dp))
            .clickable(enabled = enabled, role = Role.Button, onClick = onClick)
            .padding(horizontal = 9.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(11.dp),
    ) {
        Box(Modifier.size(28.dp),
            contentAlignment = Alignment.Center) {
            MirrorLucideIcon(glyph, tint = if (enabled) tint else BotanicalChrome.muted, modifier = Modifier.size(18.dp))
        }
        Text(
            label,
            color = if (enabled) tint else BotanicalChrome.muted,
            fontSize = 15.sp, lineHeight = 19.sp,
            fontWeight = if (active) FontWeight.SemiBold else FontWeight.Medium,
        )
    }
}

/** web ForwardSheet chat-room.tsx:6324 - chat picker, forward = re-POST. */
@Composable
internal fun MirrorForwardSheet(
    repository: PulseRepository,
    source: Message,
    ownsView: () -> Boolean,
    onDismiss: () -> Unit,
    onForwarded: (String) -> Unit,
) {
    val canContinue by androidx.compose.runtime.rememberUpdatedState(ownsView)
    val bound = remember(repository, source) { repository.boundMessageForward(source) }
    val owner = remember(bound) { bound?.viewerId }
    val epoch = remember(bound) { bound?.attachmentSessionKey() }
    val actionScope = rememberCoroutineScope()
    val destinations = remember(bound) { bound?.observeConversations() ?: kotlinx.coroutines.flow.flowOf(emptyList()) }
    val conversations by destinations.collectAsStateWithLifecycle(initialValue = null)
    var query by remember(bound, source.id) { mutableStateOf("") }
    var picked by remember(bound, source.id) { mutableStateOf<Pair<String, String>?>(null) }
    var busyId by remember(bound, source.id) { mutableStateOf<String?>(null) }
    var error by remember(bound, source.id) { mutableStateOf<String?>(null) }
    val selected = conversations?.firstOrNull { it.id == picked?.first && it.title == picked?.second }
    LaunchedEffect(picked, selected, conversations) {
        if (picked != null && selected == null && conversations != null && busyId == null) {
            picked = null; error = "That chat changed. Choose it again before forwarding."
        }
    }
    MirrorMeasuredSheet(title = "Forward message", onDismiss = onDismiss, dismissEnabled = busyId == null) {
        if (source.hasUnrevealedMask) {
            Text("Masked messages stay in their original conversation.", color = BotanicalChrome.muted, fontSize = 13.sp)
            return@MirrorMeasuredSheet
        }
        if (bound == null || epoch == null || bound.attachmentSessionKey() != epoch) {
            Text("Reopen the original message before forwarding.", color = BotanicalChrome.muted, fontSize = 13.sp)
            return@MirrorMeasuredSheet
        }
        val targets = conversations.orEmpty().filter { it.title.contains(query.trim(), ignoreCase = true) }
        // A picked recipient’s reviewed action is part of that same lazy
        // item, not a fixed band that starves the actual recipient list.
        val forwardError: @Composable () -> Unit = {
            error?.let { message ->
                Text(message, color = Color(0xFFF9ACA9), fontSize = 13.sp, lineHeight = 18.sp,
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp, vertical = 8.dp)
                        .semantics { liveRegion = androidx.compose.ui.semantics.LiveRegionMode.Polite })
            }
        }
        val confirmForward: @Composable () -> Unit = {
            if (selected != null) {
                val heading = if (busyId == null) "Queue forward to " + selected.title else "Queuing forward…"
                TextButton(enabled = busyId == null, onClick = {
                    val destination = selected
                    if (busyId == null) {
                        busyId = destination.id; error = null
                        actionScope.launch {
                            try {
                                currentCoroutineContext().ensureActive()
                                val current = bound.observeConversations().first().firstOrNull {
                                    it.id == destination.id && it.title == destination.title
                                }
                                if (!canContinue() || owner == null || bound.viewerId != owner || bound.attachmentSessionKey() != epoch)
                                    throw CancellationException("Forward account changed")
                                if (current == null) {
                                    picked = null; error = "That chat changed. Choose it again."
                                    return@launch
                                }
                                bound.forwardMessage(current.id, source).getOrThrow()
                                currentCoroutineContext().ensureActive()
                                if (!canContinue() || bound.viewerId != owner || bound.attachmentSessionKey() != epoch)
                                    throw CancellationException("Forward account changed")
                                onForwarded(current.title); onDismiss()
                            } catch (cancelled: CancellationException) {
                                currentCoroutineContext().ensureActive()
                                error = "Reopen the original message before forwarding."
                            } catch (_: Exception) {
                                error = "Forward wasn't queued. Check the chat before trying again."
                            } finally { busyId = null }
                        }
                    }
                }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                    Text(heading, color = BotanicalChrome.accent, fontSize = 15.sp, lineHeight = 20.sp,
                        modifier = Modifier.semantics { liveRegion = androidx.compose.ui.semantics.LiveRegionMode.Polite })
                }
            }
        }
        LazyColumn(Modifier.fillMaxWidth().heightIn(max = authoredChromeDp(380f)).selectableGroup(),
            verticalArrangement = Arrangement.spacedBy(2.dp)) {
            item("forward-search") {
                MirrorSheetSearchField(query = query, enabled = busyId == null, onQuery = { query = it; picked = null; error = null })
                Spacer(Modifier.height(8.dp))
            }
            if (selected == null && error != null) item("forward-error") { forwardError() }
            if (targets.isEmpty()) item(key = "forward-empty") {
                val label = if (conversations == null) "Loading chats…" else if (query.isBlank()) "No chats available to forward to"
                    else "No chats match your search"
                Text(label, color = BotanicalChrome.muted, fontSize = 14.sp, lineHeight = 19.sp,
                    modifier = Modifier.padding(horizontal = 5.dp, vertical = 10.dp))
            }
            items(targets, key = { "recipient:" + it.id }) { convo ->
                Row(
                    Modifier
                        .fillMaxWidth()
                        .heightIn(min = 58.dp)
                        .clip(RoundedCornerShape(15.dp))
                        .background(if (selected?.id == convo.id) BotanicalChrome.selectionLow else Color.Transparent)
                        .selectable(selected = selected?.id == convo.id, enabled = busyId == null, role = Role.RadioButton) {
                            picked = convo.id to convo.title
                            error = null
                        }
                        .padding(horizontal = 8.dp, vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    MirrorAvatar(
                        name = convo.title,
                        color = convo.accentColor,
                        isGroup = convo.isGroupish,
                        groupId = convo.id,
                        online = false,
                        showPresence = false,
                        sizeDp = 40,
                        cornerDp = 20,
                    )
                    Column(Modifier.weight(1f)) {
                        Text(convo.title, color = BotanicalChrome.text, fontSize = 15.sp, lineHeight = 19.sp,
                            fontWeight = FontWeight.SemiBold, maxLines = 2, overflow = TextOverflow.Ellipsis)
                        Text(
                            when {
                                convo.isSelf -> "Saved messages"
                                convo.isChannel || convo.kind == app.pulse.domain.model.Conversation.Kind.CHANNEL -> "Channel"
                                convo.kind == app.pulse.domain.model.Conversation.Kind.SPACE -> "Space"
                                convo.kind == app.pulse.domain.model.Conversation.Kind.VOICE -> "Voice room"
                                convo.kind == app.pulse.domain.model.Conversation.Kind.STAGE -> "Stage"
                                convo.isGroupish -> "Group"
                                else -> "Direct chat"
                            },
                            color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp,
                        )
                    }
                    if (selected?.id == convo.id) {
                        MirrorLucideIcon("LCheck", tint = BotanicalChrome.accent, modifier = Modifier.size(19.dp))
                    }
                }
                if (selected?.id == convo.id) {
                    confirmForward()
                    forwardError()
                }
            }
        }
    }
}

/** Read-only entry to the real, owner-scoped outbox. No unrelated drafts,
 * original message text, queue reason, or mutation crosses into this sheet. */
@Composable
internal fun MirrorRoomOutboxReview(
    repository: PulseRepository,
    owner: String,
    expectedEpoch: String,
    snapshot: Result<List<app.pulse.domain.model.RoomQueueStamp>>?,
    onRefresh: () -> Unit,
    onManage: () -> Unit,
    onDismiss: () -> Unit,
) {
    val target = remember(repository, owner, expectedEpoch) { repository.boundToCurrentAccount() }
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val current = target.viewerId == owner && target.attachmentSessionKey() == expectedEpoch &&
        repository.viewerId == owner && repository.attachmentSessionKey() == expectedEpoch
    val stamps = snapshot?.getOrNull()
    MirrorSheet(title = "Outbox for this chat", onDismiss = onDismiss) {
        if (!current || phase != androidx.lifecycle.Lifecycle.State.RESUMED) return@MirrorSheet
        LazyColumn(Modifier.fillMaxWidth().heightIn(max = authoredChromeDp(320f)), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            item("outbox-manage") {
                TextButton(onClick = {
                    if (lifecycle.currentState == androidx.lifecycle.Lifecycle.State.RESUMED &&
                        target.attachmentSessionKey() == expectedEpoch && repository.attachmentSessionKey() == expectedEpoch &&
                        target.viewerId == owner && repository.viewerId == owner) onManage()
                }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                    Text("Manage drafts and outbox for all chats", color = BotanicalChrome.accent, fontSize = 14.sp)
                }
            }
            if (snapshot?.isFailure == true) item(key = "outbox-unavailable") {
                Text("Couldn’t check this chat’s saved sends.", color = BotanicalChrome.text, fontSize = 14.sp)
                TextButton(onClick = onRefresh, modifier = Modifier.heightIn(min = 48.dp)) { Text("Check again") }
            } else if (stamps.isNullOrEmpty()) item(key = "outbox-empty") {
                Text(if (stamps == null) "Checking saved sends…" else "No sends waiting in this chat.",
                    color = BotanicalChrome.text, fontSize = 14.sp, lineHeight = 19.sp, modifier = Modifier.padding(8.dp))
            }
            items(stamps.orEmpty(), key = { it.clientId }) { row ->
                val kind = when (row.kind) {
                    "image" -> "Photo"
                    "audio", "voice" -> "Voice message"
                    "file" -> "Document"
                    "sticker" -> "Stamp"
                    else -> "Message"
                }
                val time = MirrorRoomTimeLabel(row.createdAt)
                Column(Modifier.fillMaxWidth().background(BotanicalChrome.groupSurface, RoundedCornerShape(14.dp))
                    .padding(horizontal = 12.dp, vertical = 9.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text(if (time.isBlank()) kind else "$kind · $time", color = BotanicalChrome.text,
                        fontSize = 14.sp, lineHeight = 18.sp, fontWeight = FontWeight.SemiBold)
                    Text(if (row.rejected) "Not sent · kept for recovery" else "Waiting to send", color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp)
                }
            }
        }
    }
}

private enum class ThreadReplyEffect(val wire: String, val title: String) {
    MAGIC("magic", "Magic Gesture"),
    LETTERS("explosive", "Explosive Letters"),
    SOUND("soundword", "SoundWord"),
    WHISPER("whisperline", "Whisperline"),
}

/** Presentation only. Opening the choices never arms the ordinary Send button. */
private class ThreadExpressionReview(
    val composerRevision: Long,
    val token: app.pulse.domain.model.ComposerDraftToken?,
    val body: String,
)

/** Stay in the reviewed window: a dialog would take focus from the exact signed thread visit.
 * These controls own only the local draft and never receive the send callback or a Message. */
@Composable
private fun ThreadDraftPreview(
    review: ThreadExpressionReview,
    expiresAtMs: Long?,
    direct: Boolean,
    ownsDraft: () -> Boolean,
) {
    var selected by remember(review, expiresAtMs, direct) { mutableStateOf(ThreadReplyEffect.SOUND) }
    val owns by androidx.compose.runtime.rememberUpdatedState(ownsDraft)
    if (!owns()) return
    Text("Preview only · " + selected.title, color = MirrorArt.TextSoft, fontSize = 12.sp)
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState())) {
        ThreadReplyEffect.entries.filter { it != ThreadReplyEffect.WHISPER || direct }.forEach { effect ->
            val active = selected == effect
            TextButton(onClick = { if (owns()) selected = effect },
                modifier = Modifier.semantics { this.selected = active }
                    .background(if (active) MirrorArt.White7 else Color.Transparent, RoundedCornerShape(22.dp))) {
                Text(effect.title, color = if (active) MirrorArt.Accent2 else MirrorArt.TextSoft)
            }
        }
    }
    androidx.compose.runtime.key(review, selected, expiresAtMs, direct) {
        val draftId = remember { java.util.UUID.randomUUID().toString() }
        when (selected) {
            ThreadReplyEffect.SOUND -> app.pulse.ui.media.SoundWordMessage(
                review.body, MirrorArt.TextSoft, expiresAtMs, allowWordTones = false, draftPreview = true,
                playbackAllowed = { selected == ThreadReplyEffect.SOUND && owns() },
            )
            ThreadReplyEffect.MAGIC -> {
                Text("Touch only here. No microphone or motion input.", color = MirrorArt.TextSoft, fontSize = 12.sp)
                app.pulse.ui.media.MagicGestureMessage(draftId, review.body, MirrorArt.Text,
                    expiresAtMs = expiresAtMs, preciseThread = true, touchOnly = true)
            }
            ThreadReplyEffect.LETTERS -> app.pulse.ui.media.ExplosiveLetters(
                draftId, review.body, mine = false, color = MirrorArt.Text,
                expiresAtMs = expiresAtMs, compactThread = true,
            )
            ThreadReplyEffect.WHISPER -> if (direct) {
                AnuxeveWhisperline(draftId, review.body, MirrorArt.Text, mine = false, expiresAtMs = expiresAtMs)
            } else Unit
        }
    }
}

/** web ThreadSheet chat-room.tsx:6234 - parent + replies + reply composer. */
@Composable
internal fun MirrorThreadSheet(
    repository: PulseRepository,
    root: Message,
    viewerId: String,
    viewerName: String,
    memberNames: List<String>,
    members: List<app.pulse.domain.model.ConversationMember>,
    jumpMessageId: String? = null,
    privateConversationId: String? = null,
    readingEnabled: Boolean = false,
    canPost: Boolean = true,
    /**
     * Section 13 item 11 - the room's screen-privacy state; the view-once
     * lightbox below owns a SEPARATE dialog window and leases it with the SAME
     * state the room surface uses (view-once media also stays SecureOn).
     */
    screenPrivacyOn: Boolean = false,
    onDismiss: () -> Unit,
) {
    val threadRepository = remember(repository, viewerId) { repository.boundToCurrentAccount() }
    val recoveryFlow = remember(threadRepository, root.id) { threadRepository.observeFailedThreadReplies(root.conversationId, root.id) }
    val failedReplies by recoveryFlow.collectAsStateWithLifecycle(initialValue = emptyList())
    val clipboard = LocalClipboardManager.current
    val recoveryClipboardContext = LocalContext.current
    var recoveryBusy by remember(root.id) { mutableStateOf(false) }
    var discardConfirm by remember(root.id) { mutableStateOf<String?>(null) }
    var threadWindow by remember(threadRepository, root.id) { mutableStateOf<app.pulse.domain.sync.MessageWindow?>(null) }
    var viewportCenter by remember(threadRepository, root.id) { mutableStateOf<app.pulse.domain.sync.MessageHistoryCursor?>(null) }
    var followTail by remember(threadRepository, root.id) { mutableStateOf(true) }
    var navigationReady by remember(threadRepository, root.id) { mutableStateOf(false) }
    var pageDirection by remember(threadRepository, root.id) { mutableStateOf(0) }
    var pageTick by remember(threadRepository, root.id) { mutableStateOf(0) }
    val selectedIds = threadWindow?.messages?.map { it.id }
    val replyFlow = remember(threadRepository, root.id, selectedIds) { threadRepository.observeThreadWindow(root.id, selectedIds) }
    val rootFlow = remember(threadRepository, root.id) {
        kotlinx.coroutines.flow.combine(threadRepository.observeMessage(root.conversationId, root.id),
            threadRepository.observeThreadAccessDenied(root.id)) { row, refused ->
            if (refused) null else row
        }
    }
    val cachedReplies by replyFlow.collectAsStateWithLifecycle(initialValue = emptyList())
    val currentRoot by rootFlow.collectAsStateWithLifecycle(initialValue = null)
    var scopeUnread by remember(threadRepository, root.id) { mutableStateOf<Int?>(null) }
    var scopeSnapshot by remember(threadRepository, root.id) { mutableStateOf<app.pulse.domain.model.ReadScopeState?>(null) }
    LaunchedEffect(scopeSnapshot) {
        val snapshot = scopeSnapshot ?: return@LaunchedEffect
        while (true) {
            val now = System.currentTimeMillis()
            scopeUnread = snapshot.unreadAt(now)
            val next = snapshot.unreadExpirations.map { it.expiresAtEpochMs }.filter { it > now }.minOrNull() ?: break
            kotlinx.coroutines.delay((next - now).coerceIn(1L, 30_000L))
        }
    }
    var scopeReadRevision by remember(threadRepository, root.id) { mutableStateOf(0) }
    var firstUnreadMessageId by remember(threadRepository, root.id) { mutableStateOf<String?>(null) }
    var scopeAnchorCaptured by remember(threadRepository, root.id) { mutableStateOf(false) }
    LaunchedEffect(threadRepository, root.id) {
        threadRepository.events().collect { event ->
            if (event is app.pulse.domain.repository.PulseEvent.MessageRead && event.conversationId == root.conversationId) scopeReadRevision++
            if (event is app.pulse.domain.repository.PulseEvent.MessageReceived && event.conversationId == root.conversationId) scopeReadRevision++
            if (event is app.pulse.domain.repository.PulseEvent.MessageDeleted && event.conversationId == root.conversationId) scopeReadRevision++
            if (event is app.pulse.domain.repository.PulseEvent.MessageUpdated && event.conversationId == root.conversationId) scopeReadRevision++
        }
    }
    val connectedFlow = remember(threadRepository) { threadRepository.observeConnected() }
    val connected by connectedFlow.collectAsStateWithLifecycle(initialValue = false)
    val readRevisionFlow = remember(threadRepository, root.conversationId) {
        threadRepository.observeReadStateRevision(root.conversationId)
    }
    val readRevision by readRevisionFlow.collectAsStateWithLifecycle(initialValue = 0L)
    val scope = rememberCoroutineScope()
    val unreadRefresh = remember(threadRepository, root.id) {
        app.pulse.domain.sync.CoalescedRefresh(scope) {
            val epoch = threadRepository.attachmentSessionKey()
            val result = threadRepository.readScopeState(root.conversationId, threadId = root.id)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (threadRepository.attachmentSessionKey() == epoch) {
                result.getOrNull()?.let { snapshot ->
                    scopeSnapshot = snapshot
                    if (!scopeAnchorCaptured) { scopeAnchorCaptured = true; firstUnreadMessageId = snapshot.firstUnreadMessageId }
                }
                if ((result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException)?.status in setOf(400, 403, 404, 410)) {
                    scopeSnapshot = null; scopeUnread = null
                }
            }
        }
    }
    androidx.compose.runtime.DisposableEffect(unreadRefresh) { onDispose { unreadRefresh.cancel() } }
    LaunchedEffect(unreadRefresh, connected, scopeReadRevision, readRevision) { unreadRefresh.request() }
    var draftToken by remember(threadRepository, root.id) { mutableStateOf<app.pulse.domain.model.ComposerDraftToken?>(null) }
    val composer = remember(threadRepository, root.id) {
        RoomComposerDraft { draftToken = threadRepository.stageThreadDraft(root.conversationId, root.id, it) }
    }
    var draft by composer
    var sending by remember(root.id) { mutableStateOf(false) }
    var loading by remember(root.id) { mutableStateOf(true) }
    var validated by remember(root.id) { mutableStateOf(false) }
    var fetchedReplies by remember(root.id) { mutableStateOf<List<Message>?>(null) }
    var denied by remember(root.id) { mutableStateOf(false) }
    var error by remember(root.id) { mutableStateOf<String?>(null) }
    var draftError by remember(root.id) { mutableStateOf<String?>(null) }
    var retry by remember(root.id) { mutableStateOf(0) }
    var now by remember(root.id) { mutableStateOf(System.currentTimeMillis()) }
    var jumpResolved by remember(root.id, jumpMessageId) { mutableStateOf(false) }
    var flashId by remember(root.id) { mutableStateOf<String?>(null) }
    val listState = rememberLazyListState()
    val revealLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current
    var viewOnceGrant by remember(root.id) { mutableStateOf<app.pulse.domain.repository.ViewedOncePhoto?>(null) }
    var openingViewOnce by remember(root.id) { mutableStateOf(false) }
    val oncePresentation = app.pulse.feature.chat.rememberViewOncePresentation(root.id to viewerId,
        readingEnabled && !denied && threadRootAvailable(currentRoot, root.conversationId, root.id))
    fun openViewOnce(message: Message) {
        val stillPresented = oncePresentation.capture()
        if (!stillPresented() || openingViewOnce || viewOnceGrant != null) return
        openingViewOnce = true
        scope.launch {
            try {
                threadRepository.openReviewedViewOnce(message, stillPresented).onSuccess {
                    if (it.isCurrent() && !denied && threadRootAvailable(currentRoot, root.conversationId, root.id) &&
                        revealLifecycle.lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) viewOnceGrant = it
                }.onFailure { error = it.message ?: "Couldn't open this photo" }
            } finally { openingViewOnce = false }
        }
    }
    viewOnceGrant?.let {
        // Section 13 item 11 - separate dialog window, leased with the room's
        // screen-privacy state (view-once media additionally stays SecureOn).
        app.pulse.feature.chat.ImageLightbox(message = it.message, secure = screenPrivacyOn, oncePhoto = it,
            onDismiss = { viewOnceGrant = null })
    }
    LaunchedEffect(currentRoot, cachedReplies, denied, viewOnceGrant?.message?.id) {
        val granted = viewOnceGrant?.message
        if (granted != null && (denied || !threadRootAvailable(currentRoot, root.conversationId, root.id) ||
                (granted.id != root.id && cachedReplies.none { it.id == granted.id && !it.isDeleted }))) viewOnceGrant = null
    }
    LaunchedEffect(threadRepository, root.id) {
        threadRepository.observeThreadDraft(root.conversationId, root.id).collect { snapshot ->
            val currentToken = threadRepository.captureThreadDraftToken(root.conversationId, root.id)
            if (snapshot.revision == currentToken?.revision) {
                draftToken = currentToken
                draftError = if (snapshot.saveFailed) "Couldn't save this draft. Keep this sheet open and edit to retry." else null
                val restoredText = snapshot.text
                if (restoredText != null && draft.text != restoredText) {
                    composer.update(androidx.compose.ui.text.input.TextFieldValue(restoredText), notify = false)
                }
            }
        }
    }
    LaunchedEffect(root.id) {
        while (true) { now = System.currentTimeMillis(); delay(1_000) }
    }
    LaunchedEffect(scopeReadRevision) {
        delay(150)
        while (loading) delay(150)
        pageTick++
    }
    LaunchedEffect(threadRepository, root.id, connected, retry, revealLifecycle, pageTick) {
        revealLifecycle.lifecycle.repeatOnLifecycle(androidx.lifecycle.Lifecycle.State.RESUMED) {
            unreadRefresh.request()
            loading = true
            error = null
            try {
                val old = threadWindow
                val direction = pageDirection
                pageDirection = 0
                val middle = old?.messages?.let { it.getOrNull(it.size / 2) }
                val anchor = if (!jumpResolved && direction == 0) jumpMessageId else null
                val page = threadRepository.threadWindow(root.conversationId, root.id, anchorId = anchor,
                    before = if (direction < 0) old?.older else null,
                    after = if (direction > 0) old?.newer else null,
                    center = if (direction == 0 && anchor == null && old != null && (!followTail || old.hasNewer))
                        viewportCenter ?: middle?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) } else null)
                val fresh = checkNotNull(page.parent)
                val loadedReplies = page.messages
                currentCoroutineContext().ensureActive()
                threadWindow = page
                navigationReady = true
                if (page.cachedOnly) error = "Offline — showing saved replies"
                fetchedReplies = loadedReplies
                if (!threadRootAvailable(fresh, root.conversationId, root.id)) {
                    denied = true
                    error = "This thread is no longer available."
                } else {
                    denied = false
                    validated = true
                }
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (failure: Exception) {
                denied = denied || threadAccessDenied((failure as? PulseApiException)?.status)
                navigationReady = false
                if ((failure as? PulseApiException)?.code in setOf("message_missing", "message_gone")) jumpResolved = true
                error = failure.message ?: "Couldn't load this thread. Tap to retry."
            } finally { loading = false }
        }
    }
    LaunchedEffect(threadRepository, root.id, revealLifecycle) {
        revealLifecycle.lifecycle.repeatOnLifecycle(androidx.lifecycle.Lifecycle.State.RESUMED) {
            while (true) { delay(15_000); if (!loading) pageTick++ }
        }
    }
    val available = !denied && threadRootAvailable(currentRoot, root.conversationId, root.id, now)
    val replies = if (available) cachedReplies.filter { it.conversationId == root.conversationId &&
        it.threadRootId == root.id && (it.expiresAtEpochMs?.let { expiry -> expiry > now } != false) } else emptyList()
    var photoTarget by remember(threadRepository, root.id) { mutableStateOf<Message?>(null) }
    var documentJob by remember(threadRepository, root.id) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    val mediaRows = androidx.compose.runtime.rememberUpdatedState(
        if (available && readingEnabled) listOfNotNull(currentRoot) + replies else emptyList())
    val mediaLifecycle = revealLifecycle.lifecycle
    val documentAccount = remember(threadRepository, root.id, threadRepository.attachmentSessionKey()) {
        threadRepository.boundChatDocuments()
    }
    val documentEpoch = documentAccount?.attachmentSessionKey()
    fun mediaVisible(target: Message): Boolean = mediaRows.value.any { row ->
        row.id == target.id && row.conversationId == root.conversationId && row.threadRootId == target.threadRootId &&
            (row.id == root.id || row.threadRootId == root.id) && row.imagePath == target.imagePath &&
            row.filePath == target.filePath && row.audioPath == target.audioPath &&
            !row.isDeleted && !row.viewOnce && (row.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
    }
    fun openThreadDocument(message: Message) {
        val account = documentAccount ?: return
        fun owns() = documentEpoch != null && account.attachmentSessionKey() == documentEpoch &&
            mediaLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) && mediaVisible(message)
        if (!owns() || documentJob?.isActive == true) return
        documentJob = scope.launch {
            var copy: app.pulse.domain.repository.ChatDocumentCopy? = null
            try {
                val prepared = account.openChatDocument(message).getOrThrow()
                copy = prepared
                ensureActive()
                if (!owns()) return@launch
                account.confirmChatDocumentHandoff(message, prepared).getOrThrow()
                ensureActive()
                if (!owns()) return@launch
                recoveryClipboardContext.startActivity(app.pulse.feature.chat.MediaSupport.buildOpenIntent(
                    recoveryClipboardContext, prepared.path, prepared.mime))
                copy = null
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (owns()) error = "Couldn't open that document." }
            finally { copy?.discard(); documentJob = null }
        }
    }
    androidx.compose.runtime.DisposableEffect(mediaLifecycle, documentAccount, root.id) {
        val listener = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                documentJob?.cancel()
                photoTarget = null
            }
        }
        mediaLifecycle.addObserver(listener)
        onDispose { mediaLifecycle.removeObserver(listener); documentJob?.cancel() }
    }
    LaunchedEffect(available, readingEnabled, photoTarget, currentRoot, replies) {
        if (!available || !readingEnabled) documentJob?.cancel()
        if (photoTarget?.let { !mediaVisible(it) } == true) photoTarget = null
    }
    photoTarget?.takeIf { mediaVisible(it) }?.let {
        app.pulse.feature.chat.ImageLightbox(message = it, secure = screenPrivacyOn, onDismiss = { photoTarget = null })
    }
    val viewportReplies = androidx.compose.runtime.rememberUpdatedState(replies)
    LaunchedEffect(threadRepository, root.id, listState) {
        androidx.compose.runtime.snapshotFlow {
            val rows = viewportReplies.value
            val visible = listState.layoutInfo.visibleItemsInfo
            // A transient no-history viewport is not a new reading position.
            if (visible.isEmpty()) null else
                rows.firstOrNull { row -> visible.firstOrNull { item -> rows.any { it.id == item.key } }?.key == row.id } to
                    visible.any { it.key == rows.lastOrNull()?.id }
        }.collect { observation ->
            val (first, tail) = observation ?: return@collect
            viewportCenter = first?.takeUnless { it.id.startsWith("local_") }?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) }
            followTail = tail
        }
    }
    val latestReadMembers = androidx.compose.runtime.rememberUpdatedState(members)
    val readScope = remember(threadRepository, root.conversationId, root.id) {
        app.pulse.domain.sync.VisibleReadScope(threadRepository, root.conversationId) {
            latestReadMembers.value.firstOrNull { it.id == viewerId }
        }
    }
    val pollEpoch = threadRepository.attachmentSessionKey()
    var threadPollComposer by remember(threadRepository, root.id, pollEpoch) { mutableStateOf(false) }
    app.pulse.feature.chat.ThreadReadReceipts(
        ownerKey = threadRepository,
        enabled = readingEnabled && available && viewOnceGrant == null && photoTarget == null &&
            discardConfirm == null && !threadPollComposer,
        connected = connected,
        root = currentRoot,
        replies = replies,
        listState = listState,
        onRead = { readScope.message(it) },
        onActive = { app.pulse.android.notify.IncomingAttention.beginReading(root.conversationId) },
    )
    LaunchedEffect(jumpMessageId, replies, available, loading, fetchedReplies) {
        if (jumpResolved || jumpMessageId == null || !available || !navigationReady || loading) return@LaunchedEffect
        val index = threadJumpIndex(replies, root, jumpMessageId, System.currentTimeMillis())
        if (index != null) {
            androidx.compose.runtime.withFrameNanos { }
            listState.scrollToItem(index)
            flashId = jumpMessageId
            jumpResolved = true
        } else if (validated && !loading && (fetchedReplies?.let {
                threadJumpIndex(it, root, jumpMessageId, System.currentTimeMillis())
            } == null || cachedReplies.any { it.id == jumpMessageId && it.isDeleted })) {
            error = "That reply is no longer available in this thread."
            jumpResolved = true
        }
    }
    LaunchedEffect(flashId) { if (flashId != null) { delay(1_700); flashId = null } }
    val boundPolls = remember(threadRepository, root.id, pollEpoch) { threadRepository.boundPolls() }
    val threadLifecycle by revealLifecycle.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val pollingAllowed = available && validated && connected && threadWindow?.cachedOnly == false &&
        readingEnabled && viewOnceGrant == null && discardConfirm == null && pollEpoch != null &&
        threadLifecycle.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    val stillVisible = androidx.compose.runtime.rememberUpdatedState(pollingAllowed)
    var pollJob by remember(threadRepository, root.id, pollEpoch) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    var closingPoll by remember(threadRepository, root.id, pollEpoch) { mutableStateOf<Message?>(null) }
    LaunchedEffect(pollingAllowed, pollEpoch, canPost) {
        if (!pollingAllowed) { pollJob?.cancel(); closingPoll = null }
        if (!canPost) threadPollComposer = false
    }
    fun updateThreadPoll(candidate: Message, option: String?) {
        val bound = boundPolls ?: return
        val review = (if (candidate.id == root.id) currentRoot else replies.firstOrNull { it.id == candidate.id })
            ?.takeIf { !it.isDeleted && it.poll?.closed == false && it.poll?.id == candidate.poll?.id &&
                it.conversationId == root.conversationId && (it.id == root.id || it.threadRootId == root.id) } ?: return
        if (!stillVisible.value || pollJob?.isActive == true || bound.attachmentSessionKey() != pollEpoch) return
        pollJob = scope.launch {
            try {
                if (!stillVisible.value || bound.attachmentSessionKey() != pollEpoch) return@launch
                bound.mutateReviewedPoll(review, option).getOrThrow()
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (failure: Exception) {
                if (stillVisible.value && bound.attachmentSessionKey() == pollEpoch) {
                    error = failure.message ?: "Poll update not confirmed."
                    pageTick++
                }
            } finally { pollJob = null }
        }
    }
    closingPoll?.takeIf { pollingAllowed }?.let { poll ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { closingPoll = null },
            title = { Text("End this poll?") },
            text = { Text("No one will be able to vote after it closes.") },
            confirmButton = { TextButton(onClick = { closingPoll = null; updateThreadPoll(poll, null) }) { Text("End poll") } },
            dismissButton = { TextButton(onClick = { closingPoll = null }) { Text("Cancel") } },
        )
    }
    discardConfirm?.let { clientId ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { discardConfirm = null },
            containerColor = MirrorArt.BubbleIn,
            titleContentColor = MirrorArt.Text,
            textContentColor = MirrorArt.TextSoft,
            title = { Text("Discard this failed reply?") },
            text = { Text("This removes the saved outgoing reply from this device. Your current draft is kept.") },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { discardConfirm = null }) { Text("Cancel", color = MirrorArt.TextSoft) } },
            confirmButton = { androidx.compose.material3.TextButton(enabled = !recoveryBusy, onClick = {
                if (!recoveryBusy) {
                    recoveryBusy = true
                    discardConfirm = null
                    scope.launch {
                        try {
                            threadRepository.discardFailedThreadReply(root.conversationId, root.id, clientId).getOrThrow()
                        } catch (cancelled: CancellationException) {
                            throw cancelled
                        } catch (failure: Exception) {
                            error = failure.message ?: "Couldn't discard this saved reply"
                        } finally { recoveryBusy = false }
                    }
                }
            }) { Text("Discard", color = MirrorArt.Accent) } },
        )
    }
    MirrorThreadSheetChrome(
        title = scopeUnread?.takeIf { it > 0 }?.let { "Thread · $it unread" } ?: "Thread",
        onDismiss = onDismiss, coveredByPoll = threadPollComposer,
    ) {
        val window = androidx.compose.ui.platform.LocalWindowInfo.current
        val epoch = threadRepository.attachmentSessionKey()
        val room = root.conversationId
        val rootId = root.id
        val presented = remember(threadRepository, epoch, room, rootId) { java.util.concurrent.atomic.AtomicBoolean(true) }
        androidx.compose.runtime.DisposableEffect(presented) { onDispose { presented.set(false) } }
        val namedActionsAllowed by androidx.compose.runtime.rememberUpdatedState(
            canPost && readingEnabled && viewOnceGrant == null && photoTarget == null &&
                discardConfirm == null && !threadPollComposer && closingPoll == null && !recoveryBusy,
        )
        val privateWhisperline by androidx.compose.runtime.rememberUpdatedState(
            privateConversationId == room,
        )
        var expressionReview by remember(presented) { mutableStateOf<ThreadExpressionReview?>(null) }
        val soundSurfaceVisible by androidx.compose.runtime.rememberUpdatedState(
            readingEnabled && viewOnceGrant == null && photoTarget == null && discardConfirm == null &&
                !threadPollComposer && closingPoll == null && !recoveryBusy,
        )
        fun ownsThreadSoundSurface(): Boolean =
            presented.get() && soundSurfaceVisible && epoch != null &&
                threadRepository.viewerId == viewerId && threadRepository.attachmentSessionKey() == epoch &&
                repository.viewerId == viewerId && repository.attachmentSessionKey() == epoch &&
                revealLifecycle.lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
                window.isWindowFocused && !denied && threadRootAvailable(currentRoot, room, rootId)
        fun ownsThreadExpression(): Boolean = namedActionsAllowed && ownsThreadSoundSurface()
        val mayOfferExpressions = available && threadLifecycle.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
            ownsThreadExpression()
        LaunchedEffect(mayOfferExpressions) {
            if (!mayOfferExpressions) expressionReview = null
        }
        fun sameReviewedDraft(review: ThreadExpressionReview): Boolean =
            review.token != null && draftToken == review.token && composer.revision == review.composerRevision &&
                draft.text.trim() == review.body && threadRepository.captureThreadDraftToken(room, rootId) == review.token

        fun ownsDraftAudition(review: ThreadExpressionReview): Boolean =
            expressionReview === review && !sending && ownsThreadExpression() && sameReviewedDraft(review)

        fun sendThreadExpression(review: ThreadExpressionReview, effect: ThreadReplyEffect?, emoji: String? = null) {
            if (sending || expressionReview !== review || !ownsThreadExpression()) return
            val typed = effect != null
            val token = if (typed) review.token else null
            val body = if (typed) review.body else emoji ?: return
            fun reviewIsCurrent(): Boolean =
                expressionReview === review && ownsThreadExpression() &&
                    (effect != ThreadReplyEffect.WHISPER || privateWhisperline) &&
                    (!typed || sameReviewedDraft(review))
            if (!reviewIsCurrent()) {
                expressionReview = null
                error = "The thread or draft changed. Review the reply again. Nothing was queued."
                return
            }
            if (typed && (body.isEmpty() || body.length > SendMessageUseCase.MAX_LENGTH)) return
            if (!typed && body !in app.pulse.protocol.PulseWave7Logic.popEmoji) return
            val payload = Json.encodeToString(EffectPayloadDto.serializer(), EffectPayloadDto(effect = effect?.wire ?: "emoji_pop"))
            sending = true
            scope.launch {
                try {
                    if (!reviewIsCurrent()) {
                        if (ownsThreadExpression() && expressionReview === review) {
                            expressionReview = null
                            error = "The draft changed. Review the reply again. Nothing was queued."
                        }
                        return@launch
                    }
                    expressionReview = null
                    threadRepository.sendRichMessage(conversationId = room, body = body, kind = "text",
                        payload = payload, parentId = rootId, draftToken = token).getOrThrow()
                    if (ownsThreadExpression()) {
                        if (typed) composer.clearIfUnchanged(review.composerRevision, notify = false)
                        error = null
                    }
                } catch (cancelled: CancellationException) {
                    throw cancelled
                } catch (failure: Exception) {
                    if (presented.get() && threadRepository.attachmentSessionKey() == epoch) {
                        // An effect can be refused in an otherwise readable thread (e.g. Whisperline opt-out).
                        // Only the signed thread read, never this send's status, can withdraw the thread.
                        error = when {
                            failure is IllegalStateException && typed &&
                                failure.message == "The thread draft changed. Review the reply again. Nothing was queued." ->
                                failure.message
                            failure is PulseApiException && failure.status in setOf(400, 403, 404, 409, 410) ->
                                (failure.message ?: "This reply effect was refused.") + " Check Outbox for the saved reply."
                            else -> "Reply wasn't confirmed. Check Outbox for recovery before retrying."
                        }
                    }
                } finally { sending = false }
            }
        }
        MirrorResponsiveThreadBody(
            readTimeline = available,
            hasPrelude = draftError != null || error != null || !available ||
                (canPost && pollingAllowed) || (available && threadWindow != null),
            prelude = {
                draftError?.let { Text(it, color = MirrorArt.Accent, fontSize = 12.sp) }
                error?.let { text ->
                    Text(text, color = MirrorArt.Accent, fontSize = 12.sp,
                        modifier = Modifier.clickable(enabled = !loading) { retry++ }.padding(vertical = 6.dp))
                }
                if (!available) {
                    Text(if (loading) "Loading thread…" else "This thread is unavailable. Your draft is saved on this device.",
                        color = MirrorArt.Faint, fontSize = 12.sp, modifier = Modifier.padding(vertical = 10.dp))
                } else {
                    if (canPost && pollingAllowed) {
                        val focus = androidx.compose.ui.platform.LocalFocusManager.current
                        TextButton(onClick = { focus.clearFocus(); threadPollComposer = true }) {
                            Text("New poll in this thread")
                        }
                    }
                    threadWindow?.let { window ->
                        Row(
                            Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            androidx.compose.material3.TextButton(
                                enabled = !loading && window.hasOlder,
                                onClick = { pageDirection = -1; pageTick++ },
                                modifier = Modifier.widthIn(min = 48.dp).heightIn(min = 48.dp),
                            ) { Text("Earlier replies", color = MirrorArt.Accent, maxLines = 1, softWrap = false) }
                            Spacer(Modifier.width(8.dp))
                            androidx.compose.material3.TextButton(
                                enabled = !loading && window.hasNewer,
                                onClick = { pageDirection = 1; pageTick++ },
                                modifier = Modifier.widthIn(min = 48.dp).heightIn(min = 48.dp),
                            ) { Text("Later replies", color = MirrorArt.Accent, maxLines = 1, softWrap = false) }
                        }
                    }
                }
            },
            history = {
                if (available) LazyColumn(state = listState, modifier = Modifier.heightIn(max = 340.dp)) {
                    item(key = "thread-parent") {
                        currentRoot?.let { parent -> MirrorThreadTextBubble(parent, parent.authorId == viewerId, viewerId, privateConversationId, onViewOnce = { openViewOnce(parent) },
                                mayOpen = mediaVisible(parent),
                                soundPlaybackAllowed = { expressionReview == null && ownsThreadSoundSurface() && mediaVisible(parent) },
                                onPhoto = { if (mediaVisible(parent)) photoTarget = parent },
                                onDocument = { openThreadDocument(parent) },
                                onPollVote = if (pollingAllowed && pollJob == null) { option -> updateThreadPoll(parent, option) } else null,
                                onPollClose = if (pollingAllowed && pollJob == null && parent.authorId == viewerId)
                                    ({ closingPoll = parent }) else null) }
                    }
                    replies.forEach { reply ->
                        if (reply.id == firstUnreadMessageId) item(key = "thread-unread-divider") {
                            Text("Unread replies", color = MirrorArt.Accent, fontSize = 11.sp,
                                modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp))
                        }
                        item(key = reply.id) {
                        Box(Modifier.fillMaxWidth().then(if (flashId == reply.id)
                            Modifier.border(1.dp, MirrorArt.Accent, androidx.compose.foundation.shape.RoundedCornerShape(12.dp)) else Modifier)) {
                            MirrorThreadTextBubble(reply, reply.authorId == viewerId, viewerId, privateConversationId, onViewOnce = { openViewOnce(reply) },
                                mayOpen = mediaVisible(reply),
                                soundPlaybackAllowed = { expressionReview == null && ownsThreadSoundSurface() && mediaVisible(reply) },
                                onPhoto = { if (mediaVisible(reply)) photoTarget = reply },
                                onDocument = { openThreadDocument(reply) },
                                onPollVote = if (pollingAllowed && pollJob == null) { option -> updateThreadPoll(reply, option) } else null,
                                onPollClose = if (pollingAllowed && pollJob == null && reply.authorId == viewerId)
                                    ({ closingPoll = reply }) else null)
                        }
                    }
                    }
                    if (replies.isEmpty()) item {
                        Text(if (loading) "Loading replies…" else "No replies yet - start the thread", color = MirrorArt.Faint,
                            fontSize = 12.sp, modifier = Modifier.padding(vertical = 10.dp))
                    }
                }
            },
            actions = { removeBottomPadding ->
                if (failedReplies.isNotEmpty()) {
                    Text("NOT SENT · SAVED ON THIS DEVICE", color = MirrorArt.Faint, fontSize = 10.sp)
                    LazyColumn(Modifier.heightIn(max = 150.dp)) {
                        items(failedReplies, key = { "failed-" + it.clientId }) { entry ->
                            Column(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
                                Text(entry.content.ifBlank { "Saved attachment" }, color = MirrorArt.TextSoft, fontSize = 12.sp, maxLines = 3)
                                Text(entry.failureReason.orEmpty(), color = MirrorArt.Faint, fontSize = 11.sp, maxLines = 2)
                                Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                                    Text("Retry original", color = if (available) MirrorArt.Accent else MirrorArt.Faint, fontSize = 12.sp,
                                        modifier = Modifier.clickable(enabled = available && !recoveryBusy) {
                                            if (recoveryBusy || denied || !threadRootAvailable(currentRoot, root.conversationId, root.id)) return@clickable
                                            recoveryBusy = true
                                            scope.launch {
                                                try {
                                                    threadRepository.retryThreadReply(root.conversationId, root.id, entry.clientId).getOrThrow()
                                                    error = null
                                                } catch (cancelled: CancellationException) {
                                                    throw cancelled
                                                } catch (failure: Exception) {
                                                    error = failure.message ?: "Couldn't retry this saved reply"
                                                } finally { recoveryBusy = false }
                                            }
                                        })
                                    Text("Copy text", color = MirrorArt.Accent, fontSize = 12.sp,
                                        modifier = Modifier.clickable(enabled = entry.content.isNotEmpty()) { app.pulse.ui.text.SensitiveClipboard.copy(recoveryClipboardContext, "failed reply", entry.content) })
                                    Text("Discard", color = MirrorArt.Accent, fontSize = 12.sp,
                                        modifier = Modifier.clickable(enabled = !recoveryBusy) { discardConfirm = entry.clientId })
                                }
                            }
                        }
                    }
                }
                Spacer(Modifier.height(8.dp))
                if (!canPost) Text("This thread is read-only for you.", color = MirrorArt.TextSoft,
                    fontSize = 12.sp, modifier = Modifier.padding(vertical = 8.dp))
                else {
                    val review = expressionReview
                    if (review == null) {
                        val focus = androidx.compose.ui.platform.LocalFocusManager.current
                        TextButton(enabled = mayOfferExpressions && !sending, onClick = {
                            if (ownsThreadExpression() && !sending) {
                                focus.clearFocus()
                                expressionReview = ThreadExpressionReview(composer.revision, draftToken, draft.text.trim())
                            }
                        }) { Text("Reply effects") }
                    } else {
                        val reviewHeight = (androidx.compose.ui.platform.LocalConfiguration.current.screenHeightDp * 0.4f).dp
                        Column(Modifier.fillMaxWidth().heightIn(max = minOf(reviewHeight, 340.dp)).verticalScroll(rememberScrollState())
                            .background(MirrorArt.White7, RoundedCornerShape(12.dp))
                            .padding(horizontal = 10.dp, vertical = 4.dp)) {
                            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.SpaceBetween) {
                                Text("Reply effects", color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                                TextButton(onClick = { expressionReview = null }) { Text("Close") }
                            }
                            val draftChanged = review.composerRevision != composer.revision || review.token != draftToken ||
                                review.body != draft.text.trim()
                            val canSendEffect = mayOfferExpressions && !sending && !draftChanged &&
                                review.body.length in 1..SendMessageUseCase.MAX_LENGTH && ownsDraftAudition(review)
                            if (draftChanged || (!sending && !canSendEffect && review.body.isNotBlank())) {
                                Text("Reopen effects to review the current saved draft.", color = MirrorArt.TextSoft, fontSize = 12.sp)
                            }
                            if (canSendEffect) {
                                ThreadDraftPreview(review, currentRoot?.expiresAtEpochMs, privateWhisperline) {
                                    ownsDraftAudition(review)
                                }
                                Text("Send once in this thread", color = MirrorArt.Text, fontSize = 13.sp,
                                    fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(top = 10.dp))
                            }
                            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState())) {
                                ThreadReplyEffect.entries.filter { it != ThreadReplyEffect.WHISPER || privateWhisperline }.forEach { effect ->
                                    TextButton(enabled = canSendEffect, onClick = { sendThreadExpression(review, effect) }) {
                                        Text("Send as ${effect.title}")
                                    }
                                }
                            }
                            app.pulse.ui.media.ExplosiveEmojiPicker(MirrorArt.TextSoft, mayOfferExpressions && !sending) { emoji ->
                                sendThreadExpression(review, null, emoji)
                            }
                            Text("Explosive emoji sends separately. Your typed reply stays here.", color = MirrorArt.TextSoft, fontSize = 11.sp)
                        }
                    }
                    Row(Modifier.fillMaxWidth().clip(CircleShape).background(MirrorArt.White7)
                        .border(1.dp, MirrorArt.Hairline, CircleShape)
                        .padding(start = 14.dp, end = 4.dp, top = 4.dp,
                            bottom = if (removeBottomPadding) 0.dp else 4.dp),
                        verticalAlignment = Alignment.CenterVertically) {
                        Box(Modifier.align(Alignment.Bottom)) {
                            app.pulse.feature.chat.ThreadAttachmentControl(threadRepository, root.conversationId, root.id,
                                valid = available, active = readingEnabled && viewOnceGrant == null && photoTarget == null &&
                                    discardConfirm == null && !threadPollComposer)
                        }
                        androidx.compose.foundation.text.BasicTextField(
                            value = draft,
                            onValueChange = { if (it.text.length <= SendMessageUseCase.MAX_LENGTH) draft = it },
                            textStyle = androidx.compose.ui.text.TextStyle(color = MirrorArt.Text, fontSize = 14.sp),
                            cursorBrush = androidx.compose.ui.graphics.SolidColor(MirrorArt.Accent),
                            modifier = Modifier.weight(1f).semantics { contentDescription = "Reply" },
                            maxLines = 3,
                            decorationBox = { inner ->
                                Box(Modifier.fillMaxWidth().heightIn(min = 48.dp),
                                    contentAlignment = Alignment.CenterStart) { inner() }
                            },
                        )
                        if (review == null && draft.text.isNotBlank()) {
                            Box(Modifier.align(Alignment.Bottom).size(48.dp)
                                .semantics {
                                    contentDescription = "Send reply"
                                    role = androidx.compose.ui.semantics.Role.Button
                                }
                                .mirrorPressClick(enabled = !sending && available && expressionReview == null, onClick = {
                                    if (expressionReview != null || sending || denied ||
                                        !threadRootAvailable(currentRoot, root.conversationId, root.id)) return@mirrorPressClick
                                    val body = draft.text
                                    val revision = composer.revision
                                    val token = draftToken
                                    if (token == null) { error = "Draft storage isn't ready. Try again."; return@mirrorPressClick }
                                    sending = true
                                    scope.launch {
                                        try {
                                            SendMessageUseCase(threadRepository)(root.conversationId, body, parentId = root.id, draftToken = token).getOrThrow()
                                            composer.clearIfUnchanged(revision, notify = false)
                                            error = null
                                        } catch (cancelled: CancellationException) {
                                            throw cancelled
                                        } catch (failure: Exception) {
                                            denied = denied || threadAccessDenied((failure as? PulseApiException)?.status)
                                            error = "Reply wasn't confirmed. Check Outbox for recovery before retrying."
                                        } finally { sending = false }
                                    }
                                }), contentAlignment = Alignment.Center) {
                                Box(Modifier.size(36.dp).clip(CircleShape).background(MirrorArt.Accent),
                                    contentAlignment = Alignment.Center) {
                                    MirrorLucideIcon("LSendHorizontal", tint = Color(0xFF20150C), modifier = Modifier.size(16.dp))
                                }
                            }
                        }
                    }
                }
            },
        )
    }
    // The form is the foreground sheet. Emit it after the thread so the
    // full-size thread scrim and Back handler do not get in front of it.
    if (threadPollComposer && canPost) {
        MirrorPollBuilderSheet(repository = threadRepository, conversationId = root.conversationId,
            onDismiss = { threadPollComposer = false }, onPosted = { threadPollComposer = false },
            postInThread = { question, options ->
                val bound = boundPolls ?: error("Reopen the thread before posting a poll.")
                check(stillVisible.value && bound.attachmentSessionKey() == pollEpoch) { "The thread is no longer available." }
                bound.createThreadPoll(root.conversationId, root.id, question, options).getOrThrow()
            })
    }
}

/** A same-window Poll is an actual modal over this thread. */
@Composable
private fun MirrorThreadSheetChrome(
    title: String,
    onDismiss: () -> Unit,
    coveredByPoll: Boolean,
    content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit,
) {
    Box(Modifier.fillMaxSize().then(if (coveredByPoll) Modifier.clearAndSetSemantics {} else Modifier)) {
        MirrorSheet(title, onDismiss, content)
    }
}

/** History must have its own real, unclipped LazyColumn viewport: its visible
 * rows supply the signed read boundary. Scroll only the non-history controls. */
@Composable
private fun MirrorResponsiveThreadBody(
    readTimeline: Boolean,
    hasPrelude: Boolean,
    prelude: @Composable () -> Unit,
    history: @Composable () -> Unit,
    actions: @Composable (removeBottomPadding: Boolean) -> Unit,
) {
    val latestPrelude = androidx.compose.runtime.rememberUpdatedState(prelude)
    val movablePrelude = remember { androidx.compose.runtime.movableContentOf { latestPrelude.value.invoke() } }
    val topScroll = rememberScrollState()
    val actionScroll = rememberScrollState()
    BoxWithConstraints(Modifier.fillMaxWidth().heightIn(max = 430.dp)) {
        val mode = mirrorThreadBodyMode(maxHeight, maxWidth, readTimeline)
        val removeBottomPadding = with(androidx.compose.ui.platform.LocalDensity.current) {
            maxHeight.roundToPx() < 48.dp.roundToPx() + 4.dp.roundToPx()
        }
        val measure = remember(mode, maxHeight, readTimeline, hasPrelude) {
            mirrorThreadBodyMeasurePolicy(mode, maxHeight, readTimeline, hasPrelude)
        }
        androidx.compose.ui.layout.Layout(
            modifier = Modifier.fillMaxWidth(),
            content = {
                Column(Modifier.fillMaxWidth().verticalScroll(topScroll)) {
                    if (mode == MirrorThreadBodyMode.Stacked) movablePrelude()
                }
                Box(Modifier.fillMaxWidth()) { history() }
                // The editor is always composed and at the native scroll end;
                // initial compact presentation does not park it past recovery.
                Column(Modifier.fillMaxWidth().verticalScroll(actionScroll, reverseScrolling = true)) {
                    if (mode != MirrorThreadBodyMode.Stacked) movablePrelude()
                    actions(removeBottomPadding)
                }
            },
            measurePolicy = measure,
        )
    }
}

internal enum class MirrorThreadBodyMode { Stacked, Joined, Side }

internal fun mirrorThreadBodyMode(
    height: androidx.compose.ui.unit.Dp,
    width: androidx.compose.ui.unit.Dp,
    timeline: Boolean,
): MirrorThreadBodyMode = when {
    height >= 152.dp || (!timeline && height >= 104.dp) -> MirrorThreadBodyMode.Stacked
    timeline && height < 104.dp && width >= 264.dp -> MirrorThreadBodyMode.Side
    else -> MirrorThreadBodyMode.Joined
}

internal fun mirrorThreadBodyMeasurePolicy(
    mode: MirrorThreadBodyMode,
    viewport: androidx.compose.ui.unit.Dp,
    timeline: Boolean,
    hasPrelude: Boolean,
) = androidx.compose.ui.layout.MeasurePolicy { children, bounds ->
    val width = bounds.maxWidth
    val height = minOf(bounds.maxHeight, viewport.roundToPx(), 430.dp.roundToPx()).coerceAtLeast(0)
    fun slot(w: Int, h: Int) = androidx.compose.ui.unit.Constraints(minWidth = w, maxWidth = w, maxHeight = h)
    if (mode == MirrorThreadBodyMode.Side) {
        val actionsWidth = maxOf(168.dp.roundToPx(), (width * 0.60f).toInt())
            .coerceAtMost((width - 96.dp.roundToPx()).coerceAtLeast(0))
        val historyWidth = width - actionsWidth
        val top = children[0].measure(slot(width, 0))
        val controls = children[2].measure(slot(actionsWidth, height))
        val list = children[1].measure(slot(historyWidth, height))
        layout(width, maxOf(list.height, controls.height).coerceAtLeast(bounds.minHeight)) {
            top.placeRelative(0, 0)
            list.placeRelative(0, 0)
            controls.placeRelative(historyWidth, 0)
        }
    } else {
        val target = 48.dp.roundToPx()
        val shelfPad = 4.dp.roundToPx()
        val visibleComposer = minOf(height, target + shelfPad)
        // Keep both actual pixel targets when possible; only then reserve the
        // optional top padding. In smaller bounds prioritize the real editor.
        val timelineReserve = if (!timeline) 0 else minOf(target, height - visibleComposer)
        val composerReserve = minOf(height - timelineReserve, target + 2 * shelfPad)
        val topBudget = when {
            !hasPrelude || mode != MirrorThreadBodyMode.Stacked -> 0
            !timeline -> minOf(height, maxOf(48.dp.roundToPx(), height / 3))
            else -> minOf(height - timelineReserve - composerReserve, maxOf(48.dp.roundToPx(), height / 3))
        }
        val top = children[0].measure(slot(width, topBudget))
        val controls = children[2].measure(slot(width, height - top.height - timelineReserve))
        val list = children[1].measure(slot(width, height - top.height - controls.height))
        layout(width, (top.height + list.height + controls.height).coerceAtLeast(bounds.minHeight)) {
            top.placeRelative(0, 0)
            list.placeRelative(0, top.height)
            controls.placeRelative(0, top.height + list.height)
        }
    }
}

@Composable
private fun MirrorThreadTextBubble(message: Message, mine: Boolean, viewerId: String, privateConversationId: String?, onViewOnce: () -> Unit,
                                   mayOpen: Boolean, soundPlaybackAllowed: () -> Boolean,
                                   onPhoto: () -> Unit, onDocument: () -> Unit,
                                   onPollVote: ((String) -> Unit)?, onPollClose: (() -> Unit)?) {
    Row(Modifier.fillMaxWidth().padding(vertical = 2.dp),
        horizontalArrangement = if (mine) Arrangement.End else Arrangement.Start) {
        Column(Modifier.widthIn(max = 250.dp)
            .mirrorBubbleShape(mine = mine, deleted = message.isDeleted)
            .mirrorBubbleBackground(mine = mine, deleted = message.isDeleted)
            .padding(horizontal = 12.dp, vertical = 8.dp)) {
            Text(threadAuthorLabel(message), color = if (mine) BotanicalChrome.outgoingInk else MirrorArt.TextSoft,
                fontSize = 11.sp, fontWeight = FontWeight.Bold)
            val canOpen = message.viewOnce && !mine && !message.isDeleted && message.viewedAt == null && message.imagePath != null &&
                (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } != false)
            val ink = if (mine) BotanicalChrome.outgoingInk else MirrorArt.Text
            val effect = interactiveMessageEffect(message)
            val poll = message.poll
            val unavailableArt = message.queuedInteractionLabel(viewerId) ?: message.unavailableInteraction()
            if (unavailableArt != null) {
                Text(unavailableArt, color = ink)
            } else if (message.hasWhisperlineMarker) {
                if (mayOpen && message.mayPresentWhisperline(privateConversationId)) {
                    androidx.compose.runtime.key(viewerId, message.conversationId, message.id, message.editedAt) {
                        AnuxeveWhisperline(
                            message.id, message.body, ink, mine, message.expiresAtEpochMs,
                            recipientReaderAllowed = if (mine) null else soundPlaybackAllowed,
                        )
                    }
                } else Text("Private note unavailable", color = ink)
            } else if (!message.isDeleted && poll != null) {
                MirrorPollBubble(poll, mine, viewerId, onVote = onPollVote, onClose = onPollClose)
            } else if (mayOpen && message.kind == Message.Kind.IMAGE && message.imagePath != null &&
                !message.id.startsWith("local_")) {
                var failed by remember(message.id, message.imagePath) { mutableStateOf(false) }
                var attempts by remember(message.id, message.imagePath) { mutableStateOf(0) }
                if (failed) {
                    TextButton(onClick = { failed = false; attempts++ }) { Text("Retry photo", color = ink) }
                } else androidx.compose.runtime.key(attempts) {
                    app.pulse.feature.chat.ReviewedChatPhoto(message, requireUnmetered = false, onFailure = { failed = true },
                        label = "Shared photo", contentScale = androidx.compose.ui.layout.ContentScale.Crop,
                        modifier = Modifier.padding(top = 5.dp).size(172.dp, 122.dp).clip(RoundedCornerShape(10.dp)).clickable(onClick = onPhoto))
                }
                if (message.body.isNotBlank()) MirrorEmojiText(message.body, color = ink, fontSize = 13.sp)
            } else if (mayOpen && message.kind == Message.Kind.VOICE && message.audioPath != null &&
                !message.id.startsWith("local_")) {
                MirrorVoiceNoteBubble(message, mine)
                if (message.body.isNotBlank()) MirrorEmojiText(message.body, color = ink, fontSize = 13.sp)
            } else if (mayOpen && message.kind == Message.Kind.FILE && message.filePath != null &&
                !message.id.startsWith("local_")) {
                TextButton(onClick = onDocument) { Text(message.fileName ?: "Open document", color = ink) }
                if (message.body.isNotBlank()) MirrorEmojiText(message.body, color = ink, fontSize = 13.sp)
            } else if (effect != null) {
                // A live thread carrier is not a detached preview. Reuse the room's
                // interactive view only while the original row can be presented here.
                if (!mayOpen) {
                    Text(threadMessageLabel(message), color = ink, fontSize = 13.sp)
                } else androidx.compose.runtime.key(viewerId, message.conversationId, message.id, message.editedAt, message.expiresAtEpochMs) {
                    when (effect) {
                        "soundword" -> app.pulse.ui.media.SoundWordMessage(
                            message.body, ink, message.expiresAtEpochMs, playbackAllowed = soundPlaybackAllowed,
                        )
                        "emoji_pop" -> app.pulse.ui.media.ExplosiveEmoji(message.body, ink, message.expiresAtEpochMs)
                        "explosive", "magic" -> AnuxeveInteractiveMessage(message.id, message.body,
                            effect == "magic", ink, mine, expiresAtMs = message.expiresAtEpochMs, compactThread = true,
                            magicRecipientReaderAllowed = soundPlaybackAllowed)
                        EmojiBurstStyle.Wire -> AnuxeveEmojiBurst(message.id, message.body, ink)
                        else -> Text(threadMessageLabel(message), color = ink, fontSize = 13.sp)
                    }
                }
            } else {
                Text(if (canOpen) "View-once photo · Tap to open" else if (message.viewOnce && message.viewedAt != null) "Photo opened" else threadMessageLabel(message),
                    color = ink, fontSize = 13.sp, lineHeight = 17.sp,
                    modifier = Modifier.clickable(enabled = canOpen, onClick = onViewOnce))
            }
        }
    }
}

/** web PollBuilderSheet chat-room.tsx:6184 - question + 2..6 options. */
@Composable
internal fun MirrorPollBuilderSheet(
    repository: PulseRepository,
    conversationId: String,
    onDismiss: () -> Unit,
    onPosted: (String) -> Unit,
    postInThread: (suspend (String, List<String>) -> Message)? = null,
) {
    val scope = rememberCoroutineScope()
    var question by remember { mutableStateOf("") }
    var options by remember { mutableStateOf(listOf("", "")) }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    MirrorSheet(title = "New poll", onDismiss = onDismiss) {
        val accent = BotanicalChrome.accent
        val onAccent = app.pulse.ui.pulseInkOnAccent(accent)
        Column(
            Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            MirrorSheetInput(value = question, placeholder = "Ask a question", max = 140, onValue = { if (!busy) question = it })
            for ((index, option) in options.withIndex()) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Box(Modifier.weight(1f)) {
                        MirrorSheetInput(
                            value = option,
                            placeholder = if (index < 2) "Option ${index + 1} (required)" else "Option ${index + 1}",
                            max = 80,
                            onValue = { v -> if (!busy) options = options.toMutableList().also { it[index] = v } },
                        )
                    }
                    if (options.size > 2) {
                        Box(
                            Modifier
                                .size(48.dp)
                                .clip(CircleShape)
                                .mirrorPressClick(enabled = !busy, onClick = { options = options.filterIndexed { i, _ -> i != index } })
                                .semantics {
                                    contentDescription = "Remove option ${index + 1}"
                                    role = Role.Button
                                },
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(14.dp))
                        }
                    }
                }
            }
            if (options.size < 6) {
                TextButton(
                    enabled = !busy, onClick = { options = options + "" },
                    modifier = Modifier.widthIn(min = 48.dp).heightIn(min = 48.dp),
                ) {
                    Text("+ Add another option", color = accent, fontSize = 12.sp,
                        fontWeight = FontWeight.SemiBold)
                }
            }
            error?.let { Text(it, color = MirrorArt.Red, fontSize = 12.sp) }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                Box(
                    Modifier
                        .widthIn(min = 48.dp).heightIn(min = 48.dp)
                        .clip(CircleShape)
                        .background(if (busy) BotanicalChrome.field else accent)
                        .semantics { role = Role.Button }
                        .mirrorPressClick(enabled = !busy, onClick = {
                            val clean = options.map { it.trim() }.filter { it.isNotEmpty() }
                            if (question.isBlank() || clean.size < 2) {
                                error = "A poll needs a question and at least two options"
                            } else {
                                busy = true
                                val q = question.trim()
                                val epoch = repository.attachmentSessionKey()
                                val owned = repository.boundToCurrentAccount()
                                scope.launch {
                                    try {
                                        val message = postInThread?.invoke(q, clean) ?: owned.createPoll(conversationId, q, clean).getOrThrow()
                                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                        if (repository.attachmentSessionKey() == epoch) onPosted(if (message.id.startsWith("local_")) "Poll queued" else "Poll posted")
                                    } catch (cancelled: CancellationException) { throw cancelled }
                                    catch (failure: Exception) { if (repository.attachmentSessionKey() == epoch) error = failure.message ?: "Could not queue the poll" }
                                    finally { busy = false }
                                }
                            }
                        })
                        .padding(horizontal = 18.dp, vertical = 9.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        if (busy) "Submitting…" else "Post poll",
                        color = if (busy) BotanicalChrome.muted else onAccent,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold,
                    )
                }
            }
        }
    }
}

/**
 * web sticker-picker.tsx - five packs of stamp tiles; a tap sends the REAL
 * kind:'sticker' row with the { emoji, pack } payload (chat-room.tsx:3227).
 */
@OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
@Composable
internal fun MirrorStickerSheet(
    destination: String, busy: Boolean, issue: String?,
    onDismiss: () -> Unit,
    onPick: (emoji: String, pack: String) -> Unit,
) {
    val packs = listOf(
        "Signal" to listOf("bolt", "flame", "sparkles", "rocket", "target", "star"),
        "Celebrate" to listOf("trophy", "crown", "gift", "cake", "music", "heart"),
        "Create" to listOf("palette", "camera", "mic", "gamepad", "brain", "drama"),
        "Nature" to listOf("leaf", "moon", "drop", "planet", "coffee", "paw"),
        "Marks" to listOf("smile", "pin", "sun", "shield", "key", "thumbsup", "thumbsdown"),
    )
    var pack by remember { mutableStateOf(packs.first().first) }
    MirrorSheet(title = "Stamps", onDismiss = onDismiss) {
        val accent = BotanicalChrome.accent
        Column(
            Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(9.dp),
        ) {
            androidx.compose.foundation.layout.FlowRow(
                Modifier.fillMaxWidth().selectableGroup(),
                horizontalArrangement = Arrangement.spacedBy(4.dp),
                verticalArrangement = Arrangement.spacedBy(5.dp),
            ) {
                for ((name, _) in packs) {
                    Box(Modifier.widthIn(min = 48.dp).heightIn(min = 48.dp).clip(RoundedCornerShape(13.dp))
                        .background(if (pack == name) BotanicalChrome.selectionLow else Color.Transparent)
                        .selectable(selected = pack == name, role = Role.Tab, onClick = { pack = name })
                        .padding(horizontal = 11.dp, vertical = 8.dp), contentAlignment = Alignment.Center) {
                        Text(name, color = if (pack == name) accent else BotanicalChrome.muted,
                            fontSize = 13.sp, lineHeight = 17.sp, fontWeight = FontWeight.SemiBold)
                    }
                }
            }
            Text(issue ?: if (busy) "Queuing stamp…" else "Send a stamp to $destination",
                color = BotanicalChrome.text, fontSize = 13.sp, lineHeight = 18.sp,
                modifier = Modifier.padding(horizontal = 3.dp).semantics {
                    liveRegion = androidx.compose.ui.semantics.LiveRegionMode.Polite
                })
            val items = packs.first { it.first == pack }.second
            BoxWithConstraints(Modifier.fillMaxWidth()) {
                val columns = mirrorBalancedColumns(maxWidth.value, items.size, minimumWidthDp = 52f,
                    gapDp = 7f, columnCap = 4)
                Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                    for (row in items.chunked(columns)) {
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                            for (item in row) {
                                Box(
                                    Modifier.weight(1f).height(58.dp).clip(RoundedCornerShape(14.dp))
                                        .background(BotanicalChrome.groupSurface)
                                        .clickable(enabled = !busy && issue == null, role = Role.Button) { onPick(item, pack) }
                                        .semantics { contentDescription = "Send $item stamp from $pack" },
                                    contentAlignment = Alignment.Center,
                                ) {
                                    if (item == "paw") ReferencePawStamp(Modifier.size(43.dp))
                                    else MirrorLucideIcon(MirrorStickerGlyphs[item] ?: "LStar", tint = accent, modifier = Modifier.size(26.dp))
                                }
                            }
                            repeat(columns - row.size) { Spacer(Modifier.weight(1f)) }
                        }
                    }
                }
            }
        }
    }
}

/** One explicit, approximate device fix. The existing room owns the send. */
@Composable
internal fun MirrorLocationSheet(
    onDismiss: () -> Unit,
    canReview: () -> Boolean,
    destination: String,
    onSend: suspend (pin: app.pulse.ui.media.ReviewedLocationPin, label: String, stillPresented: () -> Boolean) -> Boolean,
) {
    var label by remember { mutableStateOf("") }
    val context = LocalContext.current
    val location = rememberChatLocationRequest()
    val allowed by remember(context) { ChatLocationPrivacy.state(context) }.collectAsState()
    val pin = location.pin
    val launch = rememberCoroutineScope()
    var busy by remember { mutableStateOf(false) }
    val latestReview by androidx.compose.runtime.rememberUpdatedState(canReview)
    val current = canReview()
    LaunchedEffect(current, allowed) { if (!current || !allowed) location.clear() }
    fun requestPin() { if (latestReview() && !busy) location.request() }
    MirrorSheet(title = "Share location", onDismiss = onDismiss) {
        val accent = BotanicalChrome.accent
        MirrorSheetScroll {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                when {
                    !current -> Text("The original chat changed. Close this sheet and review a new pin.",
                        color = BotanicalChrome.text, fontSize = 13.sp)
                    !allowed -> Text("Location sharing is off. You can turn it on in Anuxeve Settings → Privacy.",
                        color = BotanicalChrome.text, fontSize = 13.sp)
                    location.status == ChatLocationRequest.Status.LOCATING ->
                        Text("Finding an approximate position…", color = BotanicalChrome.text, fontSize = 13.sp)
                    pin != null -> {
                        Text(String.format(java.util.Locale.US, "%.2f, %.2f", pin.lat, pin.lng),
                            color = BotanicalChrome.text, fontSize = 13.sp)
                        Text("This approximate pin goes to $destination only after you send it.",
                            color = BotanicalChrome.muted, fontSize = 12.sp)
                        MirrorSheetInput(value = label, placeholder = "Label this place (optional)", max = 80, onValue = { label = it })
                        TextButton(enabled = !busy, onClick = ::requestPin) { Text("Refresh location") }
                        Box(Modifier.clip(CircleShape).background(accent).mirrorPressClick(enabled = !busy && current, onClick = {
                            val confirmed = location.confirmedPin(context)
                            if (confirmed == null || !latestReview()) { location.clear(); return@mirrorPressClick }
                            val reviewedLabel = label.trim().ifEmpty { "Approximate location" }
                            busy = true
                            launch.launch {
                                try {
                                    if (onSend(confirmed, reviewedLabel) { latestReview() && location.confirmedPin(context) === confirmed }) {
                                        location.clear(); onDismiss()
                                    }
                                } finally { busy = false }
                            }
                        }).padding(horizontal = 18.dp, vertical = 9.dp)) {
                            Text(if (busy) "Saving pin…" else "Send map pin", color = app.pulse.ui.pulseInkOnAccent(accent), fontWeight = FontWeight.Bold)
                        }
                    }
                    else -> {
                        val note = when (location.status) {
                            ChatLocationRequest.Status.DENIED -> "Android location permission is off. Check Anuxeve’s permissions if retry does not open a request."
                            ChatLocationRequest.Status.FAILED -> "Couldn’t find a recent position. Make sure Android location is on."
                            else -> "Find an approximate position. Nothing is shared until you confirm."
                        }
                        Text(note, color = BotanicalChrome.text, fontSize = 13.sp)
                        TextButton(enabled = !busy, onClick = ::requestPin) { Text("Find approximate location") }
                    }
                }
            }
        }
    }
}

/**
 * Message info: exact current readers plus reaction groups from the live roster.
 * The bounded lazy list preserves the existing sheet size for large groups.
 */
@Composable
internal fun MirrorMessageInfoPanel(
    message: Message,
    members: List<ConversationMember>,
    viewerId: String?,
    showReceipts: Boolean,
    exactReaders: List<String>?,
    onDismiss: () -> Unit,
) {
    val readers = app.pulse.domain.sync.messageInfoReaders(members, viewerId, message.authorId,
        app.pulse.core.time.PulseTime.epochMs(message.createdAt), exactReaders.orEmpty())
    MirrorSheet(title = "Message info", onDismiss = onDismiss) {
        LazyColumn(Modifier.fillMaxWidth().heightIn(max = 380.dp)) {
            item {
                Text(
                    "${if (message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) "Queued" else "Sent"} ${MirrorRoomStamp(message.createdAt)}",
                    color = BotanicalChrome.text, fontSize = 12.sp,
                )
                if (message.editedAt != null) Text("Edited", color = BotanicalChrome.muted, fontSize = 11.sp)
                Spacer(Modifier.height(10.dp))
            }
            if (!showReceipts) {
                item { Text("Read receipts are turned off.", color = BotanicalChrome.muted, fontSize = 12.sp) }
            } else if (message.hasUnrevealedMask) {
                item {
                    Text("Read receipts are hidden until the sender reveals their identity.",
                        color = BotanicalChrome.muted, fontSize = 12.sp)
                }
            } else if (exactReaders == null && !message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) {
                item { Text("Read receipts are not available right now.", color = BotanicalChrome.muted, fontSize = 12.sp) }
            } else {
                item {
                    Text("Seen by · ${readers.seenBy.size}", color = BotanicalChrome.text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                    if (readers.seenBy.isEmpty()) Text("No read receipts yet", color = BotanicalChrome.muted, fontSize = 12.sp)
                }
                items(readers.seenBy, key = { "seen-${it.id}" }) { MirrorInfoReceiptRow(it, confirmed = true) }
                item {
                    Spacer(Modifier.height(10.dp))
                    Text("No read confirmation · ${readers.unconfirmed.size}", color = BotanicalChrome.text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                    if (readers.unconfirmed.isEmpty()) Text(
                        if (readers.seenBy.isEmpty()) "No recipient information" else "Everyone has seen this message",
                        color = BotanicalChrome.muted, fontSize = 12.sp,
                    )
                }
                items(readers.unconfirmed, key = { "unknown-${it.id}" }) { MirrorInfoReceiptRow(it, confirmed = false) }
            }
            item {
                Spacer(Modifier.height(10.dp))
                Text("Reactions", color = BotanicalChrome.text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                if (message.reactions.isEmpty()) Text("No reactions yet", color = BotanicalChrome.muted, fontSize = 12.sp)
            }
            for ((emoji, hits) in message.reactions.groupBy { it.emoji }) {
                item(key = "reaction-$emoji") {
                    val names = hits.mapNotNull { hit -> members.firstOrNull { it.id == hit.userId }?.name }
                    Row(Modifier.fillMaxWidth().padding(vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        MirrorPhosphorIcon(MirrorReactions.glyphOf(emoji), tint = BotanicalChrome.accent, modifier = Modifier.size(18.dp))
                        Column {
                            Text("${names.size} reacted", color = BotanicalChrome.text, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                            Text(names.joinToString(", ").ifBlank { "Unknown" }, color = BotanicalChrome.muted,
                                fontSize = 11.sp, maxLines = 2, overflow = TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun MirrorInfoReceiptRow(member: ConversationMember, confirmed: Boolean) {
    val shape = RoundedCornerShape(10.dp)
    Row(
        Modifier.fillMaxWidth().padding(vertical = 2.dp)
            .background(BotanicalChrome.field, shape)
            .padding(horizontal = 8.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Text(member.name, color = BotanicalChrome.text, fontSize = 13.sp,
            modifier = Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis)
        Text(if (confirmed) "Read confirmed" else "No read confirmation",
            color = if (confirmed) BotanicalChrome.accent else BotanicalChrome.muted, fontSize = 11.sp)
    }
}

/** Poll bubble (web poll renderer): question, bars, per-option tallies, vote. */
@Composable
internal fun MirrorPollBubble(
    poll: PollInfo,
    mine: Boolean,
    viewerId: String,
    onVote: ((optionId: String) -> Unit)?,
    onClose: (() -> Unit)? = null,
) {
    val sum = poll.options.sumOf { it.voteCount }.coerceAtLeast(0)
    val ownPick = poll.pickFor(viewerId)
    Column {
        Text(
            poll.question,
            color = if (mine) BotanicalChrome.outgoingInk else MirrorArt.Text,
            fontSize = 14.sp,
            fontWeight = FontWeight.SemiBold,
        )
        Spacer(Modifier.height(6.dp))
        for (option in poll.options) {
            val picked = option.votedBy.contains(viewerId)
            val fraction = if (sum > 0) (option.voteCount.toFloat() / sum).coerceIn(0f, 1f) else 0f
            Column(Modifier.padding(vertical = 3.dp)) {
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(8.dp))
                        .background(
                            when {
                                picked -> BotanicalChrome.accent.copy(alpha = .15f)
                                else -> Color.White.copy(alpha = .055f)
                            },
                        )
                        .mirrorPressClick(enabled = !poll.closed && ownPick == null && onVote != null, onClick = { onVote?.invoke(option.id) })
                        .padding(horizontal = 8.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        option.text,
                        color = if (mine) BotanicalChrome.outgoingInk else MirrorArt.Text,
                        fontSize = 12.sp,
                        modifier = Modifier.weight(1f),
                    )
                    Text(
                        "${option.voteCount}",
                        color = if (mine) BotanicalChrome.outgoingQuiet else MirrorArt.Dim,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.SemiBold,
                    )
                }
                Box(
                    Modifier
                        .padding(top = 2.dp)
                        .fillMaxWidth(fraction)
                        .height(3.dp)
                        .clip(CircleShape)
                        .background(if (picked) MirrorArt.Accent else MirrorArt.Hairline),
                )
            }
        }
        Text(
            if (poll.closed) "Voting closed · $sum votes" else "$sum votes",
            color = if (mine) BotanicalChrome.outgoingQuiet else MirrorArt.Faint,
            fontSize = 10.sp,
            modifier = Modifier.padding(top = 2.dp),
        )
        if (mine && !poll.closed && onClose != null) TextButton(onClick = onClose) { Text("End poll") }
    }
}

@Composable
internal fun MirrorSheetSearchField(query: String, enabled: Boolean = true, onQuery: (String) -> Unit) {
    val shape = RoundedCornerShape(16.dp)
    val ink = BotanicalChrome.text
    val cursor = BotanicalChrome.accent
    val focus = androidx.compose.ui.platform.LocalFocusManager.current
    var focused by remember { mutableStateOf(false) }
    Row(Modifier.fillMaxWidth().heightIn(min = 48.dp).clip(shape)
        .background(BotanicalChrome.composerField)
        .then(if (focused || app.pulse.ui.LocalPulseHighContrast.current)
            Modifier.border(1.dp, BotanicalChrome.composerFocus, shape) else Modifier)
        .padding(start = 12.dp, end = 2.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        MirrorLucideIcon("LSearch", tint = BotanicalChrome.muted, modifier = Modifier.size(18.dp))
        androidx.compose.foundation.text.BasicTextField(
            value = query, onValueChange = onQuery, singleLine = true, enabled = enabled,
            textStyle = androidx.compose.material3.MaterialTheme.typography.bodyMedium.copy(color = ink),
            cursorBrush = androidx.compose.ui.graphics.SolidColor(cursor),
            keyboardOptions = androidx.compose.foundation.text.KeyboardOptions(imeAction = androidx.compose.ui.text.input.ImeAction.Search),
            keyboardActions = androidx.compose.foundation.text.KeyboardActions(onSearch = { focus.clearFocus() }),
            modifier = Modifier.weight(1f).onFocusChanged { focused = it.isFocused }
                .semantics { contentDescription = "Search chats" },
            decorationBox = { inner ->
                Box(Modifier.fillMaxWidth().padding(vertical = 9.dp)) {
                    if (query.isBlank()) Text("Search chats", color = BotanicalChrome.muted, fontSize = 14.sp,
                        modifier = Modifier.clearAndSetSemantics {})
                    inner()
                }
            },
        )
        if (query.isNotEmpty()) {
            Box(Modifier.size(48.dp).clip(RoundedCornerShape(13.dp))
                .clickable(enabled = enabled, role = Role.Button, onClick = { onQuery("") }), contentAlignment = Alignment.Center) {
                MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(17.dp), description = "Clear chat search")
            }
        }
    }
}

@Composable
internal fun MirrorSheetInput(value: String, placeholder: String, max: Int, onValue: (String) -> Unit) {
    Row(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(BotanicalChrome.field)
            .border(1.dp, BotanicalChrome.border, RoundedCornerShape(12.dp))
            .padding(horizontal = 12.dp, vertical = 9.dp),
    ) {
        Box(Modifier.weight(1f)) {
            if (value.isBlank()) {
                Text(placeholder, color = BotanicalChrome.faint, fontSize = 13.sp)
            }
            androidx.compose.foundation.text.BasicTextField(
                value = value,
                onValueChange = { if (it.length <= max) onValue(it) },
                textStyle = androidx.compose.ui.text.TextStyle(color = BotanicalChrome.text, fontSize = 13.sp),
                cursorBrush = androidx.compose.ui.graphics.SolidColor(BotanicalChrome.control(MirrorArt.Accent, 0xFFF2AAC8, 0xFFB7D6C6)),
                maxLines = 2,
            )
        }
    }
}
