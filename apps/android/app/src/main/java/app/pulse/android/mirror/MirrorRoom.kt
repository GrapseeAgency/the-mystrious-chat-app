package app.pulse.android.mirror




import app.pulse.domain.model.allowsDetachedInteractionBody
import app.pulse.domain.model.hasWhisperlineMarker
import app.pulse.domain.model.unavailableInteraction
import app.pulse.domain.model.queuedInteractionLabel
import app.pulse.domain.model.mayPresentWhisperline


import app.pulse.ui.media.AnuxeveEmojiBurst
import app.pulse.ui.media.EmojiBurstStyle
import app.pulse.ui.media.ReactionObject
import app.pulse.ui.media.ReactionObjectPoster

import app.pulse.domain.model.allowsOrdinaryRoomMotion
import app.pulse.ui.roomDeliveryInk
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.filter
import app.pulse.domain.sync.reconcileResumedRoom

import app.pulse.domain.sync.messageReceiptSnapshots
import app.pulse.domain.sync.visibleQuote
import app.pulse.domain.sync.interactionPreview
import app.pulse.domain.sync.MessageHistoryCursor
import kotlinx.coroutines.isActive

import app.pulse.domain.sync.reconcileMessageSelection
import android.content.Context
import android.media.MediaPlayer
import android.media.MediaRecorder
import android.net.Uri
import android.os.Build
import android.util.Base64
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import app.pulse.ui.roomConfirmationInk
import app.pulse.ui.ownDeleteInk
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.relocation.bringIntoViewRequester
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.displayCutout
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.systemBars
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisallowComposableCalls
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.layout.MeasurePolicy
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.CustomAccessibilityAction
import androidx.compose.ui.semantics.customActions
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.constrainHeight
import androidx.compose.ui.unit.constrainWidth
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import app.pulse.core.PulseEndpoints
import app.pulse.domain.model.ConvTheme
import app.pulse.domain.model.ConversationMember
import app.pulse.domain.model.LocationPayload
import app.pulse.domain.model.Message
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.model.QuickPhrase
import app.pulse.domain.model.Topic
import app.pulse.domain.repository.PulseEvent
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.EffectPayloadDto
import app.pulse.protocol.VoicePeerDto
import app.pulse.protocol.WirePulsePrefs
import java.io.File
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import kotlin.math.roundToInt
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.firstOrNull
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json

private val ROOM_STAMP: DateTimeFormatter =
    DateTimeFormatter.ofPattern("HH:mm").withZone(ZoneId.systemDefault())

private val ROOM_DAY: DateTimeFormatter =
    DateTimeFormatter.ofPattern("d MMM").withZone(ZoneId.systemDefault())

/**
 * Tolerant room timestamp parse: ISO-8601 first (the REST shape), then a
 * pure-digit fallback as epoch seconds / epoch millis (the relay shape).
 * Without the fallback a relay-shaped stamp fails Instant.parse, which used
 * to blank its cluster stamp and day label and leave invisible dead boxes
 * between bubbles. Returns null only when nothing can be read.
 */
internal fun MirrorRoomInstant(iso: String): Instant? {
    if (iso.isBlank()) return null
    val asIso = runCatching { Instant.parse(iso) }.getOrNull()
    if (asIso != null) return asIso
    val trimmed = iso.trim()
    if (trimmed.isNotEmpty() && trimmed.all { it.isDigit() }) {
        val n = trimmed.toLongOrNull() ?: return null
        return if (trimmed.length >= 13) Instant.ofEpochMilli(n) else Instant.ofEpochSecond(n)
    }
    return null
}

/** web formatDayChip: Today / Yesterday / "3 Aug" (web pulse-utils parity). */
internal fun MirrorRoomDayLabel(iso: String): String {
    val d = MirrorRoomInstant(iso)?.atZone(ZoneId.systemDefault()) ?: return ""
    val today = java.time.ZonedDateTime.now(ZoneId.systemDefault()).toLocalDate()
    val day = d.toLocalDate()
    return when (day) {
        today -> "Today"
        today.minusDays(1) -> "Yesterday"
        else -> ROOM_DAY.format(d)
    }
}

internal fun MirrorRoomEpoch(iso: String): Long =
    MirrorRoomInstant(iso)?.toEpochMilli() ?: 0L

private fun MirrorSameDayIso(aIso: String, bIso: String): Boolean {
    val zone = ZoneId.systemDefault()
    val a = MirrorRoomInstant(aIso)?.atZone(zone)?.toLocalDate() ?: return false
    val b = MirrorRoomInstant(bIso)?.atZone(zone)?.toLocalDate() ?: return false
    return a == b
}

/** web CLUSTER_WINDOW_MS = 5 minutes (chat-room.tsx:277). */
private const val CLUSTER_WINDOW_MINUTES = 5L

internal sealed interface RoomEntry {
    data class DayLabel(val label: String, val key: String) : RoomEntry
    data class Msg(val message: Message, val head: Boolean) : RoomEntry
    /** R77 - web chat-room.tsx:1426 'unread' row: the frozen pre-open watermark. */
    data class UnreadDivider(val key: String) : RoomEntry
}

/** Only ordinary, fully attributable content can join a visual run.
 * The displayed timeline is authoritative: stamps, unread/day separators and
 * private or special rows always break the rail. Message ids remain unchanged. */
internal data class ReferenceAuthorEdge(val first: Boolean, val last: Boolean)

internal fun referenceAuthorEdges(entries: List<RoomEntry>): Map<String, ReferenceAuthorEdge> {
    val rows = entries.map { (it as? RoomEntry.Msg)?.takeIf { row ->
        val m = row.message
        (m.kind == Message.Kind.TEXT || m.kind == Message.Kind.IMAGE) &&
            m.authorId.isNotBlank() && m.authorId != "system" && !m.isDeleted && !m.anon && !m.hasUnrevealedMask && m.mask == null &&
            !m.viewOnce && m.expiresAtEpochMs == null && m.expiresAtRaw == null && m.payload == null &&
            !m.viaAutomation && m.integrationLabel == null && m.replyToId == null && m.threadRootId == null &&
            m.pinnedAt == null && m.allowsDetachedInteractionBody
    } }
    fun joins(left: RoomEntry.Msg?, right: RoomEntry.Msg?) = left != null && right != null && !right.head &&
        left.message.conversationId == right.message.conversationId &&
        left.message.authorId == right.message.authorId && left.message.topicId == right.message.topicId &&
        mirrorCanJoinTime(MirrorRoomEpoch(left.message.createdAt), MirrorRoomEpoch(right.message.createdAt))
    return buildMap {
        rows.forEachIndexed { index, row ->
            if (row != null) put(row.message.id, ReferenceAuthorEdge(
                !joins(rows.getOrNull(index - 1), row), !joins(row, rows.getOrNull(index + 1))))
        }
    }
}

/** Stack only neighboring ordinary photos. Keep the original entries as
 * jump targets, and reveal the underlying rows when the stack is opened. */
internal fun roomPhotoStacks(
    entries: List<RoomEntry>,
    excluded: Set<String>,
    replyCounts: Map<String, Int>,
): Map<String, List<Message>> {
    return nativePhotoStacks(entries.map { entry ->
        val message = (entry as? RoomEntry.Msg)?.message ?: return@map null
        val time = MirrorRoomEpoch(message.createdAt)
        if (message.id in excluded || message.kind != Message.Kind.IMAGE || message.imagePath.isNullOrBlank() ||
            app.pulse.core.media.AnuxeveGif.remotePath(message.imagePath) != null ||
            message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) ||
            message.viewOnce || message.isDeleted || message.anon || message.hasUnrevealedMask || message.mask != null ||
            !message.allowsDetachedInteractionBody || message.expiresAtEpochMs != null || message.expiresAtRaw != null ||
            message.viaAutomation || message.integrationLabel != null || message.payload != null || message.authorId == "system" ||
            message.replyToId != null || message.threadRootId != null || message.pinnedAt != null ||
            message.body.isNotBlank() || time <= 0L || (replyCounts[message.id] ?: 0) != 0) null
        else AlbumPhoto(message.id, message.authorId, message.topicId, time, message)
    })
}

private fun buildRoomEntries(messages: List<Message>, unreadAnchorId: String?, viewerId: String): List<RoomEntry> {
    data class Flat(val message: Message, val head: Boolean)
    val built = mutableListOf<Flat>()
    var prev: Message? = null
    for (m in messages) {
        val p = prev
        val head = p == null ||
            !MirrorSameDayIso(p.createdAt, m.createdAt) ||
            p.authorId != m.authorId ||
            MirrorGapMinutes(p.createdAt, m.createdAt) > CLUSTER_WINDOW_MINUTES
        built.add(Flat(m, head))
        prev = m
    }
    val out = mutableListOf<RoomEntry>()
    var dayIso: String? = null
    // R77 - unread divider truth (web 1413-1438): placed once, above the first
    // OTHER-sender live row at/after the anchor; own rows never carry it.
    var dividerPlaced = unreadAnchorId == null
    var seenAnchor = false
    for ((i, e) in built.withIndex()) {
        if (dayIso == null || !MirrorSameDayIso(dayIso, e.message.createdAt)) {
            val label = MirrorRoomDayLabel(e.message.createdAt)
            // A blank label (timestamp that failed to parse) must NEVER become
            // an invisible fillMaxWidth box - 39dp of dead air between bubbles
            // (the dead band the user circled). Skip it; the next valid row
            // re-opens the day group on its own.
            if (label.isNotEmpty()) {
                out.add(RoomEntry.DayLabel(label, "day-${e.message.id}-$i"))
            }
            dayIso = e.message.createdAt
        }
        if (!dividerPlaced && (seenAnchor || e.message.id == unreadAnchorId)) {
            seenAnchor = true
            if (e.message.authorId != viewerId && !e.message.isDeleted) {
                out.add(RoomEntry.UnreadDivider("unread-divider"))
                dividerPlaced = true
            }
        }
        out.add(RoomEntry.Msg(e.message, e.head))
    }
    return out
}

/** Grouped reaction chips (emoji, count, iReacted) in first-seen order. */
private data class ReactionChip(val emoji: String, val count: Int, val iReacted: Boolean)

private fun groupReactions(message: Message, viewerId: String): List<ReactionChip> = message.reactions
    .distinctBy { app.pulse.protocol.reactionId(it.emoji) to it.userId }
    .groupBy { app.pulse.protocol.reactionId(it.emoji) }
    .map { (id, members) -> ReactionChip(id, members.size, members.any { it.userId == viewerId }) }

/**
 * R74 - submit-time slash text transforms. Web parseSlashResult text cases
 * (chat-room.tsx L445-540) + the reminder parser (reminders-sheet.tsx L130).
 * null = not a slash command, plain send. Sealed so every branch is explicit.
 */
internal sealed class MirrorSlashBody {
    data class Send(val content: String) : MirrorSlashBody()
    data class Error(val message: String) : MirrorSlashBody()
    data class Reminder(val note: String, val remindAtIso: String) : MirrorSlashBody()
}

/** web rollDice L310 - AdM spec, count 1..12, sides 2..1000. */
internal fun mirrorRollDice(spec: String): Pair<List<Int>, Int>? {
    val m = Regex("^(\\d{1,2})d(\\d{1,3})$", RegexOption.IGNORE_CASE).find(spec.trim()) ?: return null
    val count = m.groupValues[1].toInt().coerceIn(1, 12)
    val sides = m.groupValues[2].toInt().coerceIn(2, 1000)
    val rolls = List(count) { kotlin.random.Random.nextInt(sides) + 1 }
    return rolls to rolls.sum()
}

/** Share overflow-safe calendar semantics with the reminder sheet. */
internal fun mirrorParseRelativeReminder(arg: String, now: java.time.ZonedDateTime = java.time.ZonedDateTime.now()): Pair<String, String>? {
    val parsed = app.pulse.protocol.PulseWave7Logic.parseRelativeReminder(arg, now.toInstant().toEpochMilli(), now.zone) ?: return null
    return parsed.note to java.time.Instant.ofEpochMilli(parsed.remindAtEpochMs).atZone(now.zone)
        .format(java.time.format.DateTimeFormatter.ISO_OFFSET_DATE_TIME)
}

/** Reject oversized input without silently deleting pasted text or splitting an emoji. */
internal fun mirrorComposerAcceptsChange(previous: String, next: String): Boolean =
    next.length <= 2000 || next.length < previous.length

/** The slash text-command dispatch used by sendNow (web L445-540). */
internal fun mirrorSlashSendBody(inputRaw: String): MirrorSlashBody? {
    fun sendBody(text: String): MirrorSlashBody = if (text.length <= 2000) MirrorSlashBody.Send(text)
        else MirrorSlashBody.Error("The command result exceeds 2000 characters. Your draft is unchanged.")
    val input = inputRaw.trim()
    val m = Regex("^/(\\w+)(?:\\s+([\\s\\S]+))?$").find(input) ?: return null
    val word = m.groupValues[1].lowercase()
    val arg = (m.groupValues[2] ?: "").trim()
    return when (word) {
        "me" -> {
            if (arg.isEmpty()) MirrorSlashBody.Error("Usage: /me waves hello")
            else sendBody("_" + arg + "_")
        }
        "shrug" -> sendBody("${arg}${if (arg.isNotEmpty()) " " else ""}¯\\_(ツ)_/¯")
        "tableflip" -> sendBody("${arg}${if (arg.isNotEmpty()) " " else ""}(╯°□°）╯︵ ┻━┻")
        "unflip" -> sendBody("┬┬ ノ( ゜-゜ノ${if (arg.isNotEmpty()) " $arg" else ""}")
        "roll" -> {
            if (arg.isEmpty()) {
                val roll = mirrorRollDice("1d6")
                sendBody("Rolled **1d6**: *${roll?.second ?: "?"}*")
            } else {
                val roll = mirrorRollDice(arg)
                if (roll == null) MirrorSlashBody.Error("Usage: /roll AdM - e.g. /roll 2d6")
                else sendBody("Rolled **${arg.lowercase()}**: ${roll.first.joinToString(" + ")} = *${roll.second}*")
            }
        }
        "remind" -> {
            val parsed = mirrorParseRelativeReminder(arg)
            if (parsed == null) {
                MirrorSlashBody.Error("Usage: /remind buy milk in 30m - try 30m, 2h, tomorrow, tonight, next week")
            } else {
                MirrorSlashBody.Reminder(parsed.first, parsed.second)
            }
        }
        // R21-a bot commands ride as a normal message - the server bot answers
        "math", "flip", "8ball", "rps", "dice", "time", "wallet" -> sendBody(input)
        else -> MirrorSlashBody.Error("Unknown command \"/$word\" - try /help")
    }
}

// Selecting the same message again creates a new composer action. A late
// acknowledgment for the earlier send must not consume that newer selection.
private class MirrorReplySelection(val message: Message) {
    val token: String = java.util.UUID.randomUUID().toString()
}

internal data class MirrorMediaSelection(
    val draft: app.pulse.domain.model.AttachmentDraft,
    val sessionKey: String,
    val draftRevision: Long? = null,
    val submitted: app.pulse.domain.model.AttachmentDraft? = null,
    val originalRepository: PulseRepository? = null,
    val photoQuality: app.pulse.ui.media.ChatPhotoQuality? = null,
    // Only a mounted picker owns this quote; a restored journal entry does not.
    val replySelectionToken: String? = null,
) {
    fun freeze(caption: String): MirrorMediaSelection =
        if (submitted != null) this else copy(submitted = draft.copy(caption = caption.trim()))

    fun withViewOnce(enabled: Boolean): MirrorMediaSelection =
        if (submitted != null || draft.kind != "image" || draft.dataUrl.startsWith(app.pulse.core.media.AnuxeveGif.PREFIX)) this else copy(draft = draft.copy(viewOnce = enabled))

    companion object {
        /**
         * Section 14 item 2 - the external-intent return contract, extracted so
         * picker/permission results are provably dropped when they return
         * into a different account session than the one that launched them.
         * `live` is the surface liveness (room actions still mounted).
         */
        fun stillOwned(
            selection: MirrorMediaSelection?,
            sessionKey: String?,
            live: Boolean,
            currentSessionKey: String?,
        ): Boolean = live && selection != null && sessionKey != null &&
            selection.sessionKey == sessionKey && currentSessionKey == sessionKey
    }
}

/**
 * R63 - the chat room as a 1:1 conversion of the web chat-room.tsx render:
 * art-scene canvas, 56dp header (back / 40dp avatar / title+subtitle / three
 * 44dp bare icons), px-3 list with day chips + centered per-cluster "HH:mm"
 * stamps, the R54-c bubble anatomy (24dp sender avatar column on group heads,
 * sender name INSIDE the bubble, 18px radius with the tight tail corner, max
 * 78% width, mentions + links + markdown runs, meta row with the read ticks,
 * overlapping reaction chips, read-by avatars under the last own message),
 * photo bubbles (Coil over {gateway}/api/uploads), the quick-phrase glass rail
 * (tap inserts, pencil manages server rows), and the art-input-pill composer
 * with the 44dp dark-glass FAB that becomes the send action.
 */
@Composable
internal fun MirrorRoom(
    onOpenLiveRoom: (app.pulse.feature.voice.VoiceRoomsEngine.RoomKind) -> Unit,
    readingEnabled: Boolean = false,
    visualThemePreview: MirrorRoomThemePreview? = null,
    /**
     * Section 13 item 11 - the SAME room screen-privacy state MirrorRoomSecurity
     * leases the activity window with; the room's content-bearing dialogs (the
     * view-once lightbox, the thread sheet's own lightbox) lease their separate
     * Compose windows with it too.
     */
    screenPrivacyOn: Boolean = false,
    title: String,
    headerName: String = title,
    color: String?,
    isGroup: Boolean,
    isNotebook: Boolean = false,
    groupId: String,
    subtitle: String,
    typers: List<String>,
    messages: List<Message>,
    viewerId: String,
    viewerName: String,
    repository: PulseRepository,
    viewerColor: String?,
    memberNames: List<String>,
    members: List<ConversationMember>,
    phrases: List<QuickPhrase>,
    muted: Boolean,
    ttlSeconds: Int?,
    isBroadcast: Boolean,
    /** stored group/channel photo (web renders it in the header avatar) */
    avatarPath: String? = null,
    /** R76 - web jumpToMessage (chat-room.tsx:1039): open anchored at one message. */
    jumpMessageId: String? = null,
    jumpRequestId: String? = null,
    /** R77 - search-hit jump (web #/room/<id>/search tap-to-hit): re-anchor this room at a hit. */
    onJumpToMessage: (String) -> Unit = {},
    /** R77 - web chat-room.tsx:1412 unread divider: first-unread anchor frozen at open. */
    unreadAnchorId: String? = null,
    onOpenReminder: (MirrorReminderTarget) -> Unit,
    onJumpConsumed: () -> Unit = {},
    onReadingAnchorChanged: (String?) -> Unit = {},
    onBack: () -> Unit,
    phraseBusy: Boolean,
    onAddPhrase: (String, () -> Unit) -> Unit,
    onEditPhrase: (QuickPhrase, String, () -> Unit) -> Unit,
    onDeletePhrase: (QuickPhrase) -> Unit,
    onTyping: (Boolean) -> Unit,
    onCall: (video: Boolean) -> Unit,
    onRoomInfo: () -> Unit,
    onManageSavedSends: () -> Unit,
    onManageGroup: () -> Unit,
    onMuteChoice: (String?) -> Unit,
    onTtlChoice: (Int) -> Unit,
    roomSettingsBusy: Boolean = false,
    onUnpinMessage: suspend (Message) -> Result<Unit>,
    fetchPinned: suspend () -> List<Message>,
    pipActive: Boolean,
    onTogglePip: () -> Unit,
    /** web prefs.reducedMotion - gates every full-screen effect (chat-room L1471). */
    reducedMotion: Boolean = false,
) {
    // R73 - the composer draft is a TextFieldValue: the mention autocomplete
    // needs the caret position to replace the @token in place (web L2923-2961).
    var editing by rememberMirrorRoomValue(groupId) { mutableStateOf<Message?>(null) }
    var stagedDraftToken by rememberMirrorRoomValue(repository, groupId) { mutableStateOf<app.pulse.domain.model.ComposerDraftToken?>(null) }
    val composerDraft = remember(repository, groupId) {
        RoomComposerDraft { text ->
            if (editing == null) {
                repository.stageDraft(groupId, text)
                stagedDraftToken = repository.captureDraftToken(groupId)
            } else editing?.let { repository.stageEditDraft(it,text) }
        }
    }
    var draftValue by composerDraft
    var viewOnceGrant by rememberMirrorRoomValue(groupId, viewerId) { mutableStateOf<app.pulse.domain.repository.ViewedOncePhoto?>(null) }
    var ordinaryPhoto by rememberMirrorRoomValue(groupId, viewerId) { mutableStateOf<Message?>(null) }
    var openingViewOnce by rememberMirrorRoomValue(groupId, viewerId) { mutableStateOf(false) }
    val roomActionsLive = remember(groupId) { java.util.concurrent.atomic.AtomicBoolean(true) }
    DisposableEffect(roomActionsLive) { onDispose { roomActionsLive.set(false) } }
    var composerFocused by rememberMirrorRoomValue { mutableStateOf(false) }
    var phraseManagerOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var menuOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var trayOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var roomSearchOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var pinnedOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var muteStripOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var ttlStripOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    // R73 - message-level state (web chat-room.tsx): reply bar, edit bar,
    // the long-press action panel and the surfaces it opens.
    val mediaSession = repository.attachmentSessionKey()
    var replySelection by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MirrorReplySelection?>(null) }
    var draftBeforeEdit by rememberMirrorRoomValue(groupId) { mutableStateOf<TextFieldValue?>(null) }
    var replyBeforeEdit by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<Message?>(null) }
    fun consumeReplySelection(token: String?) {
        if (token != null && replySelection?.token == token) replySelection = null
    }
    fun finishEditing() {
        editing = null
        draftValue = draftBeforeEdit ?: TextFieldValue("")
        replySelection = replyBeforeEdit?.let(::MirrorReplySelection)
        draftBeforeEdit = null
        replyBeforeEdit = null
    }

    var threadFor by rememberMirrorRoomValue(repository, groupId, viewerId) { mutableStateOf<Message?>(null) }
    var threadJumpId by rememberMirrorRoomValue(repository, groupId, viewerId) { mutableStateOf<String?>(null) }
    var infoFor by rememberMirrorRoomValue { mutableStateOf<Message?>(null) }
    var pollOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var stickerReview by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MirrorStampDestination?>(null) }
    val stickerOpen = stickerReview != null
    var emojiPickerOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var smallRichBusy by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var locationOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var locationReview by rememberMirrorRoomValue(repository, groupId) { mutableStateOf<app.pulse.feature.chat.RoomPinReview?>(null) }
    LaunchedEffect(locationOpen) { if (!locationOpen) locationReview = null }
    var retainedThreadFor by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<String?>(null) }
    var captionFor by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MirrorMediaSelection?>(null) }
    var pendingPhoto by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MirrorMediaSelection?>(null) }
    // Subsequent picker grants are not drafts and never send by themselves.
    // Re-entering a room or changing account discards the unreviewed tail.
    var photoBatch by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<PhotoReviewQueue<Uri>?>(null) }
    var pendingDocument by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MirrorMediaSelection?>(null) }
    var pendingCamera by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MirrorMediaSelection?>(null) }
    var pendingAudio by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MirrorMediaSelection?>(null) }
    var pendingGif by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MirrorMediaSelection?>(null) }
    var cameraScratch by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<Uri?>(null) }
    var uploadingImage by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var preparingAttachment by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var attachmentJob by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    DisposableEffect(repository, groupId, viewerId, mediaSession) { onDispose { attachmentJob?.cancel() } }
    // R73 - slow mode: server 429 retryAfter drives the countdown chip
    var slowModeUntil by rememberMirrorRoomValue { mutableStateOf(0L) }
    var slowModeSecondsLeft by rememberMirrorRoomValue { mutableStateOf(0) }
    var sendError by rememberMirrorRoomValue { mutableStateOf<String?>(null) }
    // R73 - offline outbox pill (web pulse-outbox: queued sends count)
    var queueReadAttempt by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(0) }
    val queueFlow = remember(repository, groupId, viewerId, mediaSession, queueReadAttempt) {
        repository.observeRoomQueue(groupId).map { rows -> Result.success(rows) }
            .catch { problem -> emit(Result.failure(problem)) }
    }
    val queueSnapshot by androidx.compose.runtime.key(repository, groupId, viewerId, mediaSession, queueReadAttempt) {
        queueFlow.collectAsStateWithLifecycle(initialValue = null)
    }
    val roomStamps = queueSnapshot?.getOrNull().orEmpty()
    val roomOutbox = remember(roomStamps) { roomStamps.associateBy { app.pulse.domain.model.TEMP_MESSAGE_PREFIX + it.clientId } }
    val rejectedOutbox = roomStamps.count { it.rejected }
    val pendingOutbox = roomStamps.size - rejectedOutbox
    var outboxReviewOpen by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    // R73 - scheduled sends chip above the composer (web scheduled chip)
    var scheduledCount by rememberMirrorRoomValue(repository, viewerId, groupId) { mutableStateOf(0) }
    var scheduledRefresh by rememberMirrorRoomValue { mutableStateOf(0) }
    LaunchedEffect(repository, viewerId, groupId, scheduledRefresh) {
        try {
            val page = repository.scheduledMessages(groupId).getOrThrow()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            scheduledCount = page.count { it.cancelledAtIso == null }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (failure: Exception) {
            if (failure is app.pulse.domain.sync.PrivateScheduleUnavailableException) scheduledCount = 0
        }
    }
    // R73 - composer draft persistence (web pulse-drafts): restore once,
    // debounced 600ms save, clear on send (web saveDraft cadence).
    var draftRestored by rememberMirrorRoomValue(groupId) { mutableStateOf(false) }
    LaunchedEffect(groupId) {
        val initialRevision = composerDraft.revision
        val saved = runCatching { repository.observeDraft(groupId).firstOrNull() }.getOrNull()
        if (composerDraft.revision == initialRevision && saved != null) composerDraft.update(TextFieldValue(saved),notify=false)
        draftRestored = true
        val expected = composerDraft.revision
        val remote = repository.refreshComposerDraft(groupId).getOrNull()
        if (composerDraft.revision == expected && editing == null && remote != null) {
            composerDraft.update(TextFieldValue(remote),notify=false)
            stagedDraftToken = null
        }
    }
    LaunchedEffect(draftValue.text, draftRestored, editing?.id) {
        if (!draftRestored || editing != null) return@LaunchedEffect
        val text = draftValue.text
        val token = stagedDraftToken ?: return@LaunchedEffect
        if (text.isNotBlank()) delay(600)
        runCatching { repository.saveStagedDraft(groupId, text, token) }
    }
    // Keystrokes are staged synchronously by RoomComposerDraft. Do NOT stage on
    // disposal: a queued send may already own this text while its ACK is pending.
    // R69 - the web Conversation menu full set (chat-room.tsx L4096-4454):
    // every row opens the same real surface the web opens.
    var remindersOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var scheduledOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var recapOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var eventsOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var kanbanOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var whiteboardOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var tournamentOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var topicsVisible by rememberMirrorRoomValue { mutableStateOf(false) }
    var activeTopicId by rememberMirrorRoomValue(groupId) { mutableStateOf<String?>(null) }
    var actionFor by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId, readingEnabled) { mutableStateOf<Message?>(null) }
    var forwardFor by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId, readingEnabled) { mutableStateOf<Message?>(null) }
    var quoteFocus by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId) {
        mutableStateOf<MirrorRoomQuoteReview?>(null)
    }
    var pendingRoomFocus by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId) {
        mutableStateOf<MirrorRoomQuoteReview?>(null)
    }
    var quoteThreadScope by rememberMirrorRoomValue(repository, groupId, viewerId) {
        mutableStateOf<MirrorRoomQuoteReview?>(null)
    }
    var quoteLoadRequest by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId) {
        mutableStateOf<Any?>(null)
    }
    var quoteOpenJob by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId) {
        mutableStateOf<kotlinx.coroutines.Job?>(null)
    }
    var quoteFlashId by rememberMirrorRoomValue(groupId, viewerId, mediaSession, activeTopicId) { mutableStateOf<String?>(null) }
    DisposableEffect(repository, groupId, viewerId, mediaSession, activeTopicId) {
        onDispose { quoteOpenJob?.cancel() }
    }
    // R74 - the seven parity surfaces: slash palette arming, incognito,
    // red packet, effects queue, effects tray chooser, help sheet.
    var redPacketOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var trayEffectsOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    var pendingEffect by rememberMirrorRoomValue(groupId, viewerId, mediaSession) { mutableStateOf<MirrorMessageEffect?>(null) }
    val treatmentScope = repository.composerTreatmentScope(groupId)?.takeIf { it.owner == viewerId && it.epoch == mediaSession }
    var savedTreatment by rememberMirrorRoomValue(repository, groupId, treatmentScope) { mutableStateOf<app.pulse.domain.model.ComposerTreatment?>(null) }
    var treatmentLoaded by rememberMirrorRoomValue(repository, groupId, treatmentScope) { mutableStateOf(false) }
    var needsTreatmentReview by rememberMirrorRoomValue(repository, groupId, treatmentScope) { mutableStateOf(false) }
    var treatmentBusy by rememberMirrorRoomValue(repository, groupId, treatmentScope) { mutableStateOf(false) }
    var treatmentError by rememberMirrorRoomValue(repository, groupId, treatmentScope) { mutableStateOf<String?>(null) }
    var treatmentReload by rememberMirrorRoomValue(repository, groupId, treatmentScope) { mutableStateOf(0) }
    var treatmentWasBackgrounded by rememberMirrorRoomValue(repository, groupId, treatmentScope) { mutableStateOf(false) }
    var removeEffectReview by rememberMirrorRoomValue(groupId, viewerId, mediaSession) { mutableStateOf<MirrorMessageEffect?>(null) }
    var anonNext by rememberMirrorRoomValue(groupId) { mutableStateOf(false) }
    var slashHelpOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    val gameOwner = repository.reminderDeliveryOwner()
    var gameBusy by rememberMirrorRoomValue(repository, groupId, viewerId, gameOwner) { mutableStateOf(false) }
    val gameScope = rememberCoroutineScope()
    var gameJob by rememberMirrorRoomValue(repository, groupId, viewerId, gameOwner) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    DisposableEffect(repository, groupId, viewerId, gameOwner) { onDispose { gameJob?.cancel() } }
    val roomEffects = remember(repository, mediaSession, viewerId, groupId, activeTopicId) {
        MirrorRoomCelebrations(groupId, activeTopicId, viewerId)
    }
    // menu badges, fetched live each time the menu opens (web queries)
    var pinnedCount by rememberMirrorRoomValue { mutableStateOf(0) }
    var upcomingReminders by rememberMirrorRoomValue { mutableStateOf(0) }
    // R72 - channel truth (web broadcastLocked chat-room.tsx:2294): only
    // admins post in a broadcast room - the composer is replaced with the
    // locked pill and every input path is gated, not swallowed server-side.
    val viewerIsAdmin = members.any { it.id == viewerId && it.role == "admin" }
    val broadcastLocked = isGroup && isBroadcast && !viewerIsAdmin
    // R72 - DM safety number (web ShieldCheck row chat-room.tsx:4232)
    val dmPeerId = if (!isGroup) members.firstOrNull { it.id != viewerId }?.id else null
    var safetyVerified by rememberMirrorRoomValue { mutableStateOf<Boolean?>(null) }
    var safetyOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    // R72 - schedule message (web /schedule palette entry + drawer)
    var scheduleOpen by rememberMirrorRoomValue { mutableStateOf(false) }
    LaunchedEffect(menuOpen, dmPeerId) {
        if (menuOpen && !isGroup && dmPeerId != null) {
            safetyVerified = runCatching { repository.safetyState(dmPeerId).getOrNull() }
                .getOrNull()?.verified
        }
    }
    // live voice roster for the Voice room pill (web voice.inRoom / roster.length)
    var voiceRoster by rememberMirrorRoomValue { mutableStateOf(emptyList<VoicePeerDto>()) }
    val voiceInRoom = voiceRoster.any { it.userId == viewerId }

    // R93 - room-internal back refinement. The root contract (MirrorRoot.kt)
    // closes the whole room on back; that is only correct when NO in-room
    // panel is up. This handler composes AFTER the root one, so while the
    // room is visible it wins whenever a panel is open and pops the topmost
    // surface first (menu dropdown over everything, then the full-panel
    // stack, then the header strips). With nothing open it disables itself
    // and back falls through to the root handler, which closes the room -
    // WhatsApp's exact layering.
    val roomPanelOpen = menuOpen || trayOpen || roomSearchOpen || pinnedOpen ||
            muteStripOpen || ttlStripOpen || pollOpen || stickerOpen || emojiPickerOpen ||
            locationOpen || remindersOpen || scheduledOpen || recapOpen ||
            eventsOpen || kanbanOpen || whiteboardOpen ||
            tournamentOpen || redPacketOpen ||
            trayEffectsOpen || slashHelpOpen || safetyOpen || scheduleOpen ||
            phraseManagerOpen
    val readerLifecycle = LocalLifecycleOwner.current
    androidx.activity.compose.BackHandler(enabled = roomPanelOpen) {
        when {
            menuOpen -> menuOpen = false
            safetyOpen -> safetyOpen = false
            redPacketOpen -> redPacketOpen = false
            tournamentOpen -> tournamentOpen = false
            whiteboardOpen -> whiteboardOpen = false
            kanbanOpen -> kanbanOpen = false
            eventsOpen -> eventsOpen = false
            recapOpen -> recapOpen = false
            scheduledOpen -> scheduledOpen = false
            remindersOpen -> remindersOpen = false
            pollOpen -> pollOpen = false
            locationOpen -> locationOpen = false
            stickerOpen -> if (!smallRichBusy) stickerReview = null
            emojiPickerOpen -> emojiPickerOpen = false
            trayEffectsOpen -> trayEffectsOpen = false
            slashHelpOpen -> slashHelpOpen = false
            muteStripOpen -> muteStripOpen = false
            ttlStripOpen -> ttlStripOpen = false
            phraseManagerOpen -> phraseManagerOpen = false
            roomSearchOpen -> roomSearchOpen = false
            pinnedOpen -> pinnedOpen = false
            trayOpen -> trayOpen = false
            scheduleOpen -> scheduleOpen = false
        }
    }

    LaunchedEffect(groupId) {
        repository.events().collect { event ->
            if (event is PulseEvent.ComposerSaveFailed && event.conversationId == groupId) sendError = event.reason
            if (event is PulseEvent.VoiceRoster && event.payload.conversationId == groupId) {
                voiceRoster = event.payload.roster
            }
        }
    }
    LaunchedEffect(menuOpen) {
        if (menuOpen) {
            try {
                pinnedCount = fetchPinned().size
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                // Keep last known count; the pinned sheet exposes Retry.
            }
            repository.reminders(false).onSuccess { page ->
                val now = System.currentTimeMillis()
                upcomingReminders = page.items.count { item ->
                    item.firedAt == null && item.remindAt != null &&
                        runCatching { Instant.parse(item.remindAt).toEpochMilli() > now }
                            .getOrDefault(false)
                }
            }
        }
    }
    // topic rail data: real observeTopics + a server refetch per topic switch
    val topics by rememberMirrorRoomValue(groupId) { repository.observeTopics(groupId) }
        .collectAsStateWithLifecycle(initialValue = emptyList())
    LaunchedEffect(topicsVisible) {
        if (topicsVisible) runCatching { repository.refreshTopics(groupId) }
    }
    LaunchedEffect(groupId, activeTopicId, readerLifecycle) {
        readerLifecycle.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            repository.reconcileResumedRoom(groupId, activeTopicId)
        }
    }
    val listState = rememberLazyListState()
    val context = LocalContext.current
    var timelineNow by rememberMirrorRoomValue(groupId) { mutableStateOf(System.currentTimeMillis()) }
    LaunchedEffect(messages, readerLifecycle) {
        readerLifecycle.lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            while (true) {
                val now = System.currentTimeMillis()
                timelineNow = now
                val expiry = messages.mapNotNull { it.expiresAtEpochMs }.filter { it > now }.minOrNull()
                    ?: kotlinx.coroutines.awaitCancellation()
                delay((expiry - now).coerceAtLeast(1L))
            }
        }
    }
    val visibleMessages = remember(messages, activeTopicId, timelineNow) { visibleRoomMessages(messages, activeTopicId, timelineNow) }
    val threadCountPhase by readerLifecycle.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val threadCountRoots = app.pulse.feature.chat.signedThreadRootCandidates(visibleMessages, listState, includeDeleted = true)
    val threadCountFlow = remember(repository, groupId, viewerId, mediaSession, threadCountPhase, threadCountRoots) {
        if (threadCountPhase.isAtLeast(Lifecycle.State.RESUMED)) repository.observeSignedThreadCounts(groupId, threadCountRoots)
        else kotlinx.coroutines.flow.flowOf(emptyMap())
    }
    val signedThreadCounts by threadCountFlow.collectAsStateWithLifecycle(initialValue = emptyMap())
    val cachedThreadCounts = remember(messages, timelineNow) { app.pulse.domain.sync.cachedThreadReplyCounts(messages, timelineNow) }
    // R77 - the frozen pre-open unread anchor flows in from the scaffold; the
    // divider stays put for the whole visit (web unreadAnchorMs freeze).
    val entries = remember(visibleMessages, unreadAnchorId, viewerId) { buildRoomEntries(visibleMessages, unreadAnchorId, viewerId) }
    val authorEdges = remember(entries) { referenceAuthorEdges(entries) }
    val demoRoom = app.pulse.android.OfflineDemoMode.enabled
    val latestEntries = androidx.compose.runtime.rememberUpdatedState(entries)
    var expandedPhotoIds by rememberMirrorRoomValue(groupId, viewerId, mediaSession, activeTopicId) { mutableStateOf(emptySet<String>()) }
    val splitPhotoIds = remember(expandedPhotoIds, jumpMessageId, quoteFlashId) {
        expandedPhotoIds + listOfNotNull(jumpMessageId, quoteFlashId)
    }
    val allPhotoStacks = remember(entries, cachedThreadCounts, signedThreadCounts) {
        roomPhotoStacks(entries, emptySet(), cachedThreadCounts + signedThreadCounts)
    }
    val albumStarts = remember(allPhotoStacks) {
        allPhotoStacks.filter { (id, stack) -> stack.first().id == id }
    }
    val expandedAlbumStarts = remember(albumStarts, expandedPhotoIds) {
        if (expandedPhotoIds.isEmpty()) emptyMap() else albumStarts.filterValues { stack ->
            !mirrorAlbumCollapsed(stack.map(Message::id), expandedPhotoIds)
        }
    }
    val photoStacks = remember(allPhotoStacks, albumStarts, splitPhotoIds) {
        if (splitPhotoIds.isEmpty()) allPhotoStacks else {
            // Test expansion once per run, not once per photo.
            val openedStarts = albumStarts.entries.filterTo(mutableListOf()) { (_, stack) ->
                !mirrorAlbumCollapsed(stack.map(Message::id), splitPhotoIds)
            }.mapTo(hashSetOf()) { it.key }
            allPhotoStacks.filterValues { stack -> stack.first().id !in openedStarts }
        }
    }
    val latestPhotoStacks = androidx.compose.runtime.rememberUpdatedState(photoStacks)

    val nativeReadMenus = app.pulse.ui.rememberNativeReadMenus()
    val nativeMenuRevision = nativeReadMenus.value.revision
    val roomCovered = nativeReadMenus.value.obscured || roomPanelOpen || outboxReviewOpen || actionFor != null || forwardFor != null || threadFor != null || retainedThreadFor != null || infoFor != null ||
        menuOpen || trayOpen || roomSearchOpen || pinnedOpen || phraseManagerOpen || pollOpen || stickerOpen || emojiPickerOpen ||
        locationOpen || captionFor != null || remindersOpen || scheduledOpen || recapOpen || eventsOpen ||
        kanbanOpen || whiteboardOpen || tournamentOpen || redPacketOpen || trayEffectsOpen || slashHelpOpen ||
        safetyOpen || scheduleOpen || viewOnceGrant != null || ordinaryPhoto != null || muteStripOpen || ttlStripOpen ||
        quoteFocus != null
    val readObscured = roomCovered || roomEffects.active != null
    val readWindow = androidx.compose.ui.platform.LocalWindowInfo.current
    val windowFocused = readWindow.isWindowFocused
    val readRows = androidx.compose.runtime.rememberUpdatedState(visibleMessages)
    val replyTopic = activeTopicId
    val replyGestureScope = remember(repository, groupId, viewerId, mediaSession, replyTopic) { Any() }
    fun selectReviewedReply(reviewed: Message): Boolean {
        if (!roomActionsLive.get() || mediaSession == null || repository.attachmentSessionKey() != mediaSession ||
            repository.viewerId != viewerId || activeTopicId != replyTopic || reviewed.conversationId != groupId
        ) return false
        // A running gesture or open menu can outlive its rendered row. Never
        // resolve against a replacement row, and check expiry even before the
        // timeline's expiry timer has recomposed.
        val live = readRows.value.firstOrNull { it.id == reviewed.id && it.conversationId == groupId }
        if (live == null || live.isDeleted ||
            live.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true ||
            (live.expiresAtRaw != null && live.expiresAtEpochMs == null)
        ) {
            sendError = "This message is no longer available to reply to."
            return false
        }
        if (live.createdAt != reviewed.createdAt || live.editedAt != reviewed.editedAt ||
            live.authorId != reviewed.authorId || live.topicId != reviewed.topicId ||
            live.threadRootId != reviewed.threadRootId || live.kind != reviewed.kind || live.viewOnce != reviewed.viewOnce
        ) {
            sendError = "This message changed. Choose it again to reply."
            return false
        }
        if (live.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) {
            sendError = "Wait for the original message to send before replying to it."
            return false
        }
        replySelection = MirrorReplySelection(
            if (live.viewOnce) live.copy(body = "View-once message", imagePath = null) else live,
        )
        return true
    }
    val minimumReadPixels = with(LocalDensity.current) { 44.dp.roundToPx() }
    val latestReadMembers = androidx.compose.runtime.rememberUpdatedState(members)
    val readScope = remember(repository, viewerId, groupId) {
        app.pulse.domain.sync.VisibleReadScope(repository, groupId) {
            latestReadMembers.value.firstOrNull { it.id == viewerId }
        }
    }
    val readIntents = remember(repository, viewerId, groupId) { mutableMapOf<String, app.pulse.domain.sync.VisibleReadIntent>() }
    val readConnected by rememberMirrorRoomValue(repository) { repository.observeConnected() }
        .collectAsStateWithLifecycle(initialValue = false)
    val motionReceipts=remember(repository,mediaSession,groupId,viewerId,activeTopicId){
        repository.boundToCurrentAccount().roomMotionReceipts()
            .filter{it.owner==viewerId&&it.room==groupId&&it.topic==activeTopicId&&repository.attachmentSessionKey()==mediaSession}
            .map{app.pulse.ui.RoomMotionAck(it.message,it.localCreatedAtMs)}
    }
    val carriers=remember(visibleMessages,viewerId){
        visibleMessages.asSequence().filter{!it.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)}
            .toList().takeLast(24).map{
                app.pulse.ui.RoomMotionRow(it.id,MirrorRoomEpoch(it.createdAt),it.authorId!=viewerId&&it.allowsOrdinaryRoomMotion())
            }
    }
    val foreground by readerLifecycle.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    LaunchedEffect(foreground, readingEnabled) {
        if (!foreground.isAtLeast(Lifecycle.State.RESUMED) || !readingEnabled) { actionFor = null; forwardFor = null }
    }
    val motionKey="$mediaSession|$groupId|$activeTopicId"
    val ownDeletion=app.pulse.ui.rememberOwnDeletePresentation(motionKey)
    val stillRoom = reducedMotion || app.pulse.ui.LocalPulseReducedMotion.current
    val roomMotionActive=mediaSession!=null&&readingEnabled&&readConnected&&!readObscured&&
            windowFocused&&foreground.isAtLeast(Lifecycle.State.RESUMED)&&!stillRoom
    val deliveryMotion=app.pulse.ui.rememberRoomDeliveryMotion(
        motionKey,roomMotionActive,carriers,motionReceipts)
    LaunchedEffect(repository, viewerId, groupId, readingEnabled, readObscured, readConnected, minimumReadPixels, readerLifecycle, windowFocused, nativeMenuRevision) {
        readerLifecycle.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (!readingEnabled || readObscured || !readWindow.isWindowFocused) return@repeatOnLifecycle
            val releaseAttention = app.pulse.android.notify.IncomingAttention.beginReading(groupId)
            try {
                fun currentBoundary(): List<String> {
                    if (!readWindow.isWindowFocused || nativeReadMenus.value.obscured || nativeReadMenus.value.revision != nativeMenuRevision) return emptyList()
                    val layout = listState.layoutInfo
                    val visible = layout.visibleItemsInfo.filter {
                        app.pulse.domain.sync.hasReadViewportOverlap(it.offset, it.size, layout.viewportStartOffset, layout.viewportEndOffset, minimumReadPixels)
                    }.map { it.key }.toSet()
                    val now = System.currentTimeMillis()
                    return readRows.value.filter {
                        val displayedKey = latestPhotoStacks.value[it.id]?.firstOrNull()?.id ?: it.id
                        displayedKey in visible && !it.isDeleted &&
                        !it.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) &&
                        (it.expiresAtEpochMs?.let { expiry -> expiry > now } != false) }.map { it.id }
                }
                kotlinx.coroutines.coroutineScope {
                    val reads = app.pulse.domain.sync.VisibleReadJobs(this,
                        isCurrent = { it in currentBoundary() },
                        send = { id -> readIntents.getOrPut(id) { readScope.message(id) }.send() })
                    androidx.compose.runtime.snapshotFlow { currentBoundary() }.collect { reads.update(it.toSet()) }
                }
            } finally {
                releaseAttention()
            }
        }
    }
    val historyScope = rememberCoroutineScope()
    val quoteRoomIsReadable = androidx.compose.runtime.rememberUpdatedState(readingEnabled && !roomPanelOpen && threadFor == null)
    val quoteSelectedTopic = androidx.compose.runtime.rememberUpdatedState(activeTopicId)
    fun openMirrorFocus(review: MirrorRoomQuoteReview) {
        if (!review.isCurrent() || !quoteRoomIsReadable.value || !readWindow.isWindowFocused ||
            !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
        val bound = review.repository
        val targetId = review.targetId
        quoteOpenJob?.cancel()
        quoteFlashId = null
        val request = Any()
        quoteLoadRequest = request
        quoteOpenJob = historyScope.launch {
            fun current(): Boolean =
                roomActionsLive.get() && quoteLoadRequest === request && quoteRoomIsReadable.value &&
                    quoteSelectedTopic.value == review.selectedTopic &&
                    readWindow.isWindowFocused && readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                    review.isCurrent()
            suspend fun carrierCurrent(): Boolean {
                val id = review.carrierId
                if (id == null && review.reviewedPinAt == null) return current()
                val stored = bound.observeMessage(groupId, id ?: review.targetId).first()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                return current() && if (id == null) review.acceptsTarget(stored, review.expectedRoot)
                    else review.acceptsCarrier(stored)
            }
            try {
                if (!carrierCurrent()) return@launch
                val cached = bound.observeMessage(groupId, targetId).first()
                if (!current()) return@launch
                val index = latestEntries.value.indexOfFirst {
                    it is RoomEntry.Msg && review.acceptsTarget(it.message, parent = null)
                }
                if (review.isQuote && index >= 0 && review.expectedRoot == null &&
                    review.acceptsTarget(cached, parent = null) && carrierCurrent()) {
                    val latestIndex = latestEntries.value.indexOfFirst {
                        it is RoomEntry.Msg && review.acceptsTarget(it.message, parent = null)
                    }
                    if (latestIndex >= 0) {
                        latestPhotoStacks.value[targetId]?.let { stack ->
                            expandedPhotoIds = expandedPhotoIds + stack.map { it.id }
                            androidx.compose.runtime.withFrameNanos { }
                        }
                        listState.scrollToItem(latestIndex + 1)
                        if (!current()) return@launch
                        quoteFlashId = targetId
                        try { delay(1_650) } finally {
                            if (quoteLoadRequest === request && quoteFlashId == targetId) quoteFlashId = null
                        }
                        return@launch
                    }
                }
                val focused = bound.focusedRoomQuote(groupId, targetId)
                if (!carrierCurrent()) return@launch
                val rootId = focused.threadId
                if (!review.acceptsRoot(rootId) || !review.acceptsTarget(focused.messages.singleOrNull { it.id == targetId }, parent = rootId)) {
                    sendError = "This quoted message is no longer available."
                    return@launch
                }
                if (rootId != null) {
                    val thread = bound.threadWindow(groupId, rootId, anchorId = targetId)
                    if (!carrierCurrent()) return@launch
                    val root = thread.parent
                    val target = thread.messages.singleOrNull { it.id == targetId }
                    if (thread.cachedOnly || root == null ||
                        !app.pulse.domain.sync.threadRootAvailable(root, groupId, rootId) ||
                        root.topicId != review.carrierTopic || root.anon || root.hasUnrevealedMask ||
                        !review.acceptsTarget(target, parent = rootId)) {
                        sendError = "This quoted reply is no longer available."
                        return@launch
                    }
                    quoteThreadScope = review
                    threadJumpId = targetId
                    threadFor = root
                } else {
                    val accepted = bound.observeMessage(groupId, targetId).first()
                    if (!carrierCurrent()) return@launch
                    if (!review.acceptsTarget(accepted, parent = null)) {
                        sendError = "This quoted message is no longer available."
                        return@launch
                    }
                    quoteFocus = review
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                if (current()) sendError = if ((error as? app.pulse.domain.model.PulseApiException)?.status in setOf(403, 404, 410))
                    "This message is no longer available." else "Couldn’t open this message. Open it again to retry."
            } finally {
                if (quoteLoadRequest === request) { quoteLoadRequest = null; quoteOpenJob = null }
            }
        }
    }
    fun openReviewedRoomQuote(carrier: Message) {
        val targetId = carrier.replyToId ?: return
        val proof = carrier.quoteBounds ?: return
        val bound = repository.boundRoomQuotes(groupId) ?: return
        val epoch = bound.attachmentSessionKey() ?: return
        val review = MirrorRoomQuoteReview(bound, epoch, groupId, viewerId, activeTopicId, carrier.id, carrier.topicId, targetId, proof.sourceRootId)
        if (review.acceptsCarrier(carrier)) openMirrorFocus(review)
    }
    LaunchedEffect(roomSearchOpen, pinnedOpen, pendingRoomFocus) {
        val review = pendingRoomFocus ?: return@LaunchedEffect
        if (!roomSearchOpen && !pinnedOpen) {
            pendingRoomFocus = null
            openMirrorFocus(review)
        }
    }
    val oncePresentation = app.pulse.feature.chat.rememberViewOncePresentation(groupId to viewerId, readingEnabled)
    fun openViewOnce(message: Message) {
        val visit = oncePresentation.capture()
        val stillPresented = { visit() && roomActionsLive.get() }
        if (!stillPresented() || openingViewOnce || viewOnceGrant != null) return
        openingViewOnce = true
        historyScope.launch {
            try {
                repository.openReviewedViewOnce(message, stillPresented).onSuccess {
                    if (it.isCurrent() && roomActionsLive.get() && readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) viewOnceGrant = it
                }.onFailure {
                    if (roomActionsLive.get()) sendError = it.message ?: "Couldn't open this photo"
                }
            } finally { openingViewOnce = false }
        }
    }
    LaunchedEffect(messages, viewOnceGrant?.message?.id) {
        val granted = viewOnceGrant
        if (granted != null && messages.none { it.id == granted.message.id && !it.isDeleted }) viewOnceGrant = null
    }
    LaunchedEffect(messages, ordinaryPhoto?.id) {
        val selected = ordinaryPhoto
        if (selected != null && messages.none { it.id == selected.id && !it.isDeleted && it.imagePath == selected.imagePath })
            ordinaryPhoto = null
    }
    ordinaryPhoto?.let {
        app.pulse.feature.chat.ImageLightbox(message = it, secure = screenPrivacyOn, onDismiss = { ordinaryPhoto = null })
    }
    viewOnceGrant?.let { granted ->
        // Section 13 item 11 - the lightbox owns a SEPARATE dialog window: it
        // leases FLAG_SECURE with the room's screen-privacy state (view-once
        // media additionally stays SecureOn through the lightbox's own policy).
        app.pulse.feature.chat.ImageLightbox(message = granted.message, secure = screenPrivacyOn, oncePhoto = granted,
            onDismiss = { viewOnceGrant = null })
    }
    val pollEpoch = repository.attachmentSessionKey()
    val reviewedPolls = remember(repository, groupId, viewerId, pollEpoch) { repository.boundPolls() }
    fun updatePoll(message: Message, option: String?, maskHeld: Boolean) {
        if (maskHeld) { sendError = "End your mask before updating a poll."; return }
        val bound = reviewedPolls ?: return
        if (message.conversationId != groupId || bound.attachmentSessionKey() != pollEpoch || pollEpoch == null) return
        historyScope.launch {
            if (!roomActionsLive.get() || bound.attachmentSessionKey() != pollEpoch) return@launch
            try {
                bound.mutateReviewedPoll(message, option).getOrThrow()
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
              catch (error: Exception) {
                if (roomActionsLive.get() && bound.attachmentSessionKey() == pollEpoch)
                    sendError = error.message ?: "Poll update not confirmed."
            }
        }
    }

    fun toggleReaction(message: Message, emoji: String, maskHeld: Boolean) {
        if (maskHeld) {
            sendError = "End your mask before reacting."
            return
        }
        val owner = repository.viewerId ?: return
        val epoch = repository.attachmentSessionKey()
        val reaction = app.pulse.protocol.reactionId(emoji)
        val present = message.reactions.none { it.userId == owner && app.pulse.protocol.reactionId(it.emoji) == reaction }
        historyScope.launch {
            if (!roomActionsLive.get() || repository.viewerId != owner || repository.attachmentSessionKey() != epoch) return@launch
            try {
                repository.react(message.id, reaction, present).onFailure {
                    if (roomActionsLive.get()) sendError = it.message ?: "Couldn't update reaction"
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                if (roomActionsLive.get()) sendError = "Couldn't update reaction. Try again."
            }
        }
    }
    var loadingHistory by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId) { mutableStateOf(false) }
    var historyHasMore by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId) {
        mutableStateOf(!repository.completeLocalRoomHistory(groupId))
    }
    var historyCursor by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId) {
        mutableStateOf<MessageHistoryCursor?>(null)
    }
    var olderHistoryJob by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession, activeTopicId) {
        mutableStateOf<kotlinx.coroutines.Job?>(null)
    }
    val historyRequestEpoch = remember(repository, groupId, viewerId, mediaSession, activeTopicId) {
        java.util.concurrent.atomic.AtomicLong()
    }
    DisposableEffect(historyRequestEpoch) {
        onDispose { historyRequestEpoch.incrementAndGet(); olderHistoryJob?.cancel() }
    }
    fun loadEarlierMessages() {
        if (loadingHistory || !historyHasMore || jumpMessageId != null) return
        val signed = repository.boundRoomHistory(groupId) ?: return
        val epoch = signed.attachmentSessionKey() ?: return
        val requestEpoch = historyRequestEpoch.incrementAndGet()
        loadingHistory = true
        val topic = activeTopicId
        olderHistoryJob = historyScope.launch {
            fun current() = roomActionsLive.get() && historyRequestEpoch.get() == requestEpoch &&
                activeTopicId == topic && signed.attachmentSessionKey() == epoch
            try {
                val rows = signed.observeRiverMessages(groupId).first()
                if (!current()) return@launch
                // Search/thread caches may contain isolated older rows. Only a
                // consumed response proves a contiguous history boundary.
                var cursor = historyCursor
                val known = rows.map { it.id }.toSet()
                repeat(5) {
                    ensureActive()
                    val page = signed.roomTopicHistoryPage(groupId, topic, cursor, 60)
                    ensureActive()
                    if (!current()) return@launch
                    val next = page.nextCursor
                    if (next == null) { historyHasMore = false; return@launch }
                    val previous = cursor
                    if (previous != null && !next.precedes(previous)) { sendError = "History returned a repeated page"; return@launch }
                    historyCursor = next
                    cursor = next
                    historyHasMore = page.hasMore
                    if (!page.hasMore || visibleRoomMessages(page.messages, topic).any { it.id !in known }) return@launch
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                if (current()) sendError = "Couldn't load earlier messages. Try again."
            } finally { if (historyRequestEpoch.get() == requestEpoch) loadingHistory = false }
        }
    }
    // R76 - jump-to-message (web jumpToMessage, chat-room.tsx:1039-1120):
    // resolve an exact server window when uncached, scroll to it and
    // flash the bubble - the Spotlight / home search / reminder links all
    // anchor the room this way.
    var jumpFlashId by rememberMirrorRoomValue { mutableStateOf<String?>(null) }
    val jumpActive = jumpMessageId != null || quoteFocus != null || quoteLoadRequest != null || quoteThreadScope != null
    LaunchedEffect(jumpMessageId, jumpRequestId, groupId) {
        val target = jumpMessageId ?: return@LaunchedEffect
        expandedPhotoIds = expandedPhotoIds + target
        quoteOpenJob?.cancel()
        quoteOpenJob = null
        quoteLoadRequest = null
        quoteFlashId = null
        quoteFocus = null
        historyRequestEpoch.incrementAndGet() // supersede an earlier manual page request
        loadingHistory = false
        jumpFlashId = null
        activeTopicId = null // a search/quote jump must not remain hidden by a topic
        try {
            val cached = repository.observeMessage(groupId, target).first()
            if (cached == null) repository.messageWindow(groupId, anchorId = target)
            ensureActive()
            if (!roomActionsLive.get()) return@LaunchedEffect
            val targetRow = repository.observeMessage(groupId, target).first()
            if (targetRow == null || targetRow.isDeleted || targetRow.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true) {
                sendError = "That message is unavailable or outside the loaded history"
                return@LaunchedEffect
            }
            val parentId = targetRow.threadRootId
            if (parentId != null) {
                // A cached parent is not current permission or proof that the
                // selected reply still belongs to a live thread.
                val (root, loadedReplies) = app.pulse.domain.sync.resolveThreadJump(repository, groupId, parentId, target)
                ensureActive()
                if (!roomActionsLive.get()) return@LaunchedEffect
                if (!app.pulse.domain.sync.threadRootAvailable(root, groupId, parentId) ||
                    app.pulse.domain.sync.threadReplyTargetIndex(loadedReplies, root, target) == null) {
                    sendError = "That reply is no longer available in this thread."
                    return@LaunchedEffect
                }
                threadJumpId = target
                threadFor = root
                return@LaunchedEffect
            }
            // Room has committed, but Compose may still display the previous entries.
            // Wait for the target in the rendered model before converting its ID to an index.
            val rendered = kotlinx.coroutines.withTimeoutOrNull(3_000) {
                androidx.compose.runtime.snapshotFlow { latestEntries.value }.first { rows ->
                    rows.any { it is RoomEntry.Msg && it.message.id == target }
                }
            }
            if (rendered == null) {
                sendError = "Couldn't display that message. Try opening it again."
                return@LaunchedEffect
            }
            androidx.compose.runtime.withFrameNanos { }
            val idx = latestEntries.value.indexOfFirst { it is RoomEntry.Msg && it.message.id == target && !it.message.isDeleted }
            if (idx < 0) { sendError = "That message is no longer available"; return@LaunchedEffect }
            if (stillRoom) listState.scrollToItem(idx + 1) else listState.animateScrollToItem(idx + 1)
            jumpFlashId = target
            delay(1700)
            jumpFlashId = null
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            if (roomActionsLive.get()) sendError = "Couldn't open that message. Try again."
        } finally {
            if (kotlinx.coroutines.currentCoroutineContext().isActive && roomActionsLive.get()) onJumpConsumed()
        }
    }
    val reportReadingAnchor by androidx.compose.runtime.rememberUpdatedState(onReadingAnchorChanged)
    val resumeEligibleIds = remember(entries) {
        entries.asSequence().mapNotNull { (it as? RoomEntry.Msg)?.message }.filter {
            !it.isDeleted && !it.viewOnce && !it.anon && it.mask == null && !it.hasUnrevealedMask &&
                it.expiresAtRaw == null && it.expiresAtEpochMs == null && it.allowsDetachedInteractionBody &&
                !it.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)
        }.map { it.id }.toSet()
    }
    val latestResumeEligibleIds by androidx.compose.runtime.rememberUpdatedState(resumeEligibleIds)
    val viewportHistoryArmed = readingEnabled && !jumpActive && activeTopicId == null && mediaSession != null &&
        windowFocused && !readObscured && visualThemePreview == null
    LaunchedEffect(viewportHistoryArmed, viewerId, mediaSession, groupId, readerLifecycle, listState) {
        if (!viewportHistoryArmed) return@LaunchedEffect
        readerLifecycle.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            androidx.compose.runtime.snapshotFlow {
                val layout = listState.layoutInfo
                val slots = layout.visibleItemsInfo
                if (slots.isEmpty()) return@snapshotFlow null
                if (latestEntries.value.isEmpty()) return@snapshotFlow null
                val ids = slots.mapNotNull { it.key as? String }
                listOf(roomVisibleReadingAnchor(!listState.canScrollForward, ids, latestResumeEligibleIds))
            }.collect { observed ->
                // Invalid/initial render does not erase an in-flight restored jump.
                if (observed != null && roomActionsLive.get() && repository.viewerId == viewerId &&
                    repository.attachmentSessionKey() == mediaSession && readWindow.isWindowFocused) {
                    reportReadingAnchor(observed.single())
                }
            }
        }
    }
    // R64 - the web typing label: DM = "typing…", groups roll names
    // (chat-room.tsx typerLabel verbatim) and it WINS over the subtitle.
    val typerLabel = when {
        typers.isEmpty() -> ""
        !isGroup -> "typing…"
        typers.size == 1 -> "${typers[0]} is typing…"
        typers.size == 2 -> "${typers[0]} and ${typers[1]} are typing…"
        else -> "${typers.size} people are typing…"
    }
    // R64 - typing pump: throttled to one emit per 1.5s while typing
    // (web signalTyping), cancelled on send / blur / draft clear.
    val maskCandidate = isGroup && groupId.startsWith("g_") && mediaSession != null
    val maskRepository = remember(repository, groupId, viewerId, mediaSession) { repository.boundToCurrentAccount() }
    var maskTransportAvailable by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var maskAudienceEligible by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var maskSessions by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) {
        mutableStateOf<List<app.pulse.domain.model.OwnedMaskSession>?>(null)
    }
    var maskRecentBefore by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<String?>(null) }
    var maskArchive by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<app.pulse.domain.model.OwnedMaskPage?>(null) }
    var maskArchiveBusy by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var maskArchiveError by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<String?>(null) }
    var maskBusy by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var maskUnconfirmed by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var knownActiveMask by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var maskJournalReady by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var maskStart by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<Pair<String, String>?>(null) }
    var maskOpen by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(false) }
    var maskAvatarPreview by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<String?>(null) }
    var maskNotice by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MaskActionNotice?>(null) }
    var maskForegroundStamp by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(0L) }
    var maskConsent by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) {
        mutableStateOf<MaskConsentReview?>(null)
    }
    var maskVersion by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(0L) }
    var maskProofWake by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf(0L) }
    var maskMotionCue by rememberMirrorRoomValue(repository, groupId, viewerId, mediaSession) { mutableStateOf<MaskSealCue?>(null) }
    LaunchedEffect(maskMotionCue, foreground, windowFocused, maskOpen) {
        val cue = maskMotionCue ?: return@LaunchedEffect
        if (foreground.isAtLeast(Lifecycle.State.RESUMED) && (windowFocused || maskOpen)) {
            kotlinx.coroutines.delay((cue.expiresAt - android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0))
        }
        if (maskMotionCue == cue) maskMotionCue = null
    }
    LaunchedEffect(maskNotice) {
        val notice = maskNotice ?: return@LaunchedEffect
        kotlinx.coroutines.delay(5_000)
        if (maskNotice == notice) maskNotice = null
    }
    fun ownsMaskContext(): Boolean = maskCandidate && roomActionsLive.get() &&
        repository.viewerId == viewerId && repository.attachmentSessionKey() == mediaSession &&
        maskRepository.attachmentSessionKey() == mediaSession
    fun currentMask() = maskSessions?.firstOrNull { !it.ended }?.selection
    fun drawableMaskCue(): MaskSealCue? = maskMotionCue?.takeIf {
        foreground.isAtLeast(Lifecycle.State.RESUMED) && ownsMaskContext() &&
            !maskBusy && !maskUnconfirmed && (if (it.sealed) currentMask() != null && maskTransportAvailable &&
                maskAudienceEligible && !isBroadcast else currentMask() == null)
    }
    fun maskHoldsComposer(): Boolean = (maskCandidate && !maskJournalReady) || maskBusy || maskUnconfirmed ||
        knownActiveMask || maskStart != null || currentMask() != null
    val maskRoomAccess by rememberMirrorRoomValue(maskRepository, groupId, viewerId, maskTransportAvailable) {
        if (maskTransportAvailable) {
            maskRepository.observeConversations().map { rows ->
                rows.any { it.id == groupId && it.kind == app.pulse.domain.model.Conversation.Kind.GROUP && viewerId in it.memberIds }
            }.distinctUntilChanged().catch { emit(false) }
        } else {
            kotlinx.coroutines.flow.flowOf(false)
        }
    }.collectAsStateWithLifecycle(initialValue = false)
    val maskAttribution = app.pulse.feature.chat.rememberRoomMaskAttribution(
        room = groupId, binding = mediaSession,
        enabled = ownsMaskContext() && maskTransportAvailable && maskRoomAccess && windowFocused,
        rows = messages, wake = maskProofWake,
        visibleIds = { listState.layoutInfo.visibleItemsInfo.mapNotNull { it.key as? String }.toSet() },
    ) { refs -> maskRepository.readMaskRevealProofs(groupId, refs) }
    var lastTypingSentAt by rememberMirrorRoomValue { mutableStateOf(0L) }
    var typingActive by rememberMirrorRoomValue { mutableStateOf(false) }
    fun pumpTyping(text: String) {
        if (maskHoldsComposer()) {
            if (typingActive) {
                typingActive = false
                lastTypingSentAt = 0L
                onTyping(false)
            }
            return
        }
        val now = System.currentTimeMillis()
        if (text.isNotBlank()) {
            if (!typingActive || now - lastTypingSentAt >= 1_500L) {
                typingActive = true
                lastTypingSentAt = now
                onTyping(true)
            }
        } else if (typingActive) {
            typingActive = false
            lastTypingSentAt = 0L
            onTyping(false)
        }
    }
    fun stopTyping() {
        if (typingActive) {
            typingActive = false
            lastTypingSentAt = 0L
            onTyping(false)
        }
    }

    fun refreshMasks(background: Boolean = false) {
        if (!ownsMaskContext() || !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) ||
            maskBusy || (background && maskArchiveBusy)) return
        val ticket = ++maskVersion
        val foregroundStamp = maskForegroundStamp
        fun ownsRead() = ownsMaskContext() && ticket == maskVersion && foregroundStamp == maskForegroundStamp &&
            readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && !maskBusy
        if (maskSessions != null && !background) maskUnconfirmed = true
        historyScope.launch {
            val journal = maskRepository.pendingOwnedMaskStart(groupId)
            val lastActive = maskRepository.knownActiveOwnedMask(groupId)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!ownsRead()) return@launch
            if (journal.isFailure || lastActive.isFailure) {
                maskJournalReady = false
                maskUnconfirmed = true
                return@launch
            }
            maskStart = journal.getOrThrow()
            knownActiveMask = lastActive.getOrThrow()
            if (maskStart != null || (knownActiveMask && currentMask() == null)) {
                maskUnconfirmed = true
                stopTyping()
                trayOpen = false
            }
            maskJournalReady = true
            val pending = maskStart
            val result = maskRepository.ownedMaskSessions(groupId, pendingStart = pending?.second)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!ownsRead()) return@launch
            result.onSuccess {
                if (!it.transportAvailable && pending != null && it.retiredStartClientId == pending.second) {
                    val retired = maskRepository.finishOwnedMaskStart(groupId, pending.first, pending.second)
                    if (!ownsRead()) return@launch
                    if (retired.isFailure) { maskUnconfirmed = true; return@launch }
                    maskStart = null
                }
                maskTransportAvailable = it.transportAvailable
                maskAudienceEligible = it.audienceEligible
                if (!background || maskSessions != it.sessions || maskRecentBefore != it.nextBefore) {
                    maskArchive = null
                    maskArchiveError = null
                }
                knownActiveMask = it.knownActiveHold
                maskSessions = it.sessions.takeIf { rows -> (it.transportAvailable && !isBroadcast) || rows.any { row -> !row.ended } || maskStart != null }
                maskRecentBefore = it.nextBefore
                if (knownActiveMask && maskNotice?.namedSending == true) maskNotice = null
                maskUnconfirmed = maskStart != null || (knownActiveMask && currentMask() == null)
                if (knownActiveMask) {
                    stopTyping()
                    trayOpen = false
                }
            }.onFailure {
                maskAudienceEligible = false
                if (maskSessions != null || knownActiveMask) maskUnconfirmed = true
            }
        }
    }

    fun loadOlderMasks() {
        val cursor = (maskArchive?.nextBefore ?: maskRecentBefore.takeIf { maskArchive == null }) ?: return
        if (!ownsMaskContext() || maskBusy || maskArchiveBusy || maskUnconfirmed) return
        val ticket = maskVersion
        val foregroundStamp = maskForegroundStamp
        maskArchiveBusy = true
        maskArchiveError = null
        historyScope.launch {
            try {
                val result = maskRepository.ownedMaskSessions(groupId, cursor)
                if (!ownsMaskContext() || ticket != maskVersion || maskBusy ||
                    foregroundStamp != maskForegroundStamp ||
                    !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@launch
                result.onSuccess { maskArchive = it }
                    .onFailure { maskArchiveError = "Could not load older masks. Try again." }
            } finally {
                maskArchiveBusy = false
            }
        }
    }

    DisposableEffect(readerLifecycle, maskRepository, groupId, viewerId, mediaSession, maskCandidate, isBroadcast) {
        if (readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) refreshMasks()
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) refreshMasks()
            if (event == Lifecycle.Event.ON_PAUSE) {
                maskForegroundStamp++
                maskConsent = null
                maskAvatarPreview = null
                maskOpen = false
                maskNotice = null
                maskMotionCue = null
                maskArchive = null
                if (maskBusy || maskSessions != null || knownActiveMask || maskStart != null) maskUnconfirmed = true
            }
        }
        readerLifecycle.lifecycle.addObserver(observer)
        onDispose { readerLifecycle.lifecycle.removeObserver(observer) }
    }

    LaunchedEffect(readConnected, maskRepository, groupId, viewerId, mediaSession) {
        if (readConnected && knownActiveMask && currentMask() == null && windowFocused) refreshMasks()
    }
    val shouldReconcileMask = maskCandidate && windowFocused &&
        (maskTransportAvailable || knownActiveMask || currentMask() != null || maskStart != null || maskUnconfirmed)
    LaunchedEffect(maskRepository, groupId, viewerId, mediaSession, readerLifecycle, shouldReconcileMask, isBroadcast) {
        if (!shouldReconcileMask) return@LaunchedEffect
        readerLifecycle.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (ownsMaskContext()) {
                delay(60_000)
                if (ownsMaskContext()) refreshMasks(background = true)
            }
        }
    }

    // R73 - slow-mode 429: the server body carries retryAfter seconds; the
    // chip counts down live (web slow-mode chip 500ms tick, chat-room L4949).
    LaunchedEffect(slowModeUntil) {
        while (slowModeUntil > System.currentTimeMillis()) {
            slowModeSecondsLeft = ((slowModeUntil - System.currentTimeMillis()) / 1000L).toInt() + 1
            delay(500)
        }
        slowModeSecondsLeft = 0
    }

    val quietEffects = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.LocalPulseGentleMotion.current ||
        app.pulse.ui.PulseMotionGate.quiet || reducedMotion
    val atEffectTail by rememberMirrorRoomValue(listState) { androidx.compose.runtime.derivedStateOf {
        val layout = listState.layoutInfo
        val last = layout.visibleItemsInfo.lastOrNull()?.index
        last != null && layout.totalItemsCount - last <= 3
    } }
    val effectRoomOpen = mediaSession != null && readingEnabled && readConnected && windowFocused && atEffectTail &&
        !roomCovered && !maskOpen && (maskConsent?.reveal != true) && !quietEffects &&
        foreground.isAtLeast(Lifecycle.State.RESUMED)
    fun effectOwnerCurrent() = effectRoomOpen && repository.viewerId == viewerId &&
        repository.attachmentSessionKey() == mediaSession && readWindow.isWindowFocused &&
        readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        !nativeReadMenus.value.obscured && nativeReadMenus.value.revision == nativeMenuRevision
    LaunchedEffect(roomEffects, effectRoomOpen, nativeMenuRevision, readerLifecycle) {
        if (!effectRoomOpen) return@LaunchedEffect
        readerLifecycle.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (!effectOwnerCurrent()) return@repeatOnLifecycle
            roomEffects.enter(readRows.value)
            try {
                kotlinx.coroutines.coroutineScope {
                    launch {
                        androidx.compose.runtime.snapshotFlow { readRows.value }.collect { rows ->
                            if (effectOwnerCurrent()) roomEffects.observe(rows)
                        }
                    }
                    repository.boundToCurrentAccount().events().collect { event ->
                        if (effectOwnerCurrent()) roomEffects.event(event, readRows.value)
                    }
                }
            } finally { roomEffects.leave() }
        }
    }

    // R73 - the REAL send path lives here (web submitDraft): edit-vs-send
    // fork, replyToId + topicId on the wire, draft clear, slow-mode 429
    // surfacing, typing stop. Zero silent failures.
    // R74 - armed effects ride kind:"text" + payload {effect} (web L1646);
    // incognito arms anon + the deterministic alias preview (web L1672).
    var sending by rememberMirrorRoomValue(groupId) { mutableStateOf(false) }
    fun ownsTreatment(scope: app.pulse.domain.push.PushRegistrationScope): Boolean =
        roomActionsLive.get() && repository.composerTreatmentScope(groupId) == scope

    LaunchedEffect(foreground) {
        if (!foreground.isAtLeast(Lifecycle.State.STARTED)) {
            treatmentWasBackgrounded = true
            if (savedTreatment != null) needsTreatmentReview = true
        } else if (foreground.isAtLeast(Lifecycle.State.RESUMED) && treatmentWasBackgrounded) {
            treatmentWasBackgrounded = false
            treatmentReload += 1
        }
    }

    LaunchedEffect(repository, groupId, treatmentScope, treatmentReload) {
        treatmentLoaded = false
        val scope = treatmentScope
        if (scope == null) {
            treatmentError = "The interactive draft can’t be reviewed until this account is ready."
            return@LaunchedEffect
        }
        val result = repository.savedComposerTreatment(scope, groupId)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!ownsTreatment(scope)) return@LaunchedEffect
        result.fold(onSuccess = { entry ->
            val previous = pendingEffect?.takeIf { it.interactiveTitle != null }
            savedTreatment = entry
            // If another window consumed/replaced the old protection while this body is
            // still on screen, never silently fall back to a plain send here.
            val surviving = MirrorMessageEffect.parse(entry?.effect)
                ?: previous?.takeIf { draftValue.text.isNotBlank() }
            if (surviving != null || previous != null) pendingEffect = surviving
            needsTreatmentReview = surviving != null
            treatmentLoaded = true
            treatmentError = null
        }, onFailure = {
            treatmentError = "The saved interactive choice couldn’t be checked. Your draft is kept."
        })
    }

    fun prepareTreatment(next: MirrorMessageEffect?, after: () -> Unit = {}) {
        val scope = treatmentScope
        if (scope == null || !treatmentLoaded || treatmentBusy || sending || !ownsTreatment(scope)) {
            sendError = "Wait for the saved draft choice to be checked. Nothing was sent."
            return
        }
        if (next != null && next.interactiveTitle == null && (savedTreatment != null || needsTreatmentReview)) {
            sendError = "Remove or resume the saved interactive treatment first. Your draft is kept."
            return
        }
        if (next?.interactiveTitle != null && (maskHoldsComposer() || anonNext || editing != null ||
                pendingPhoto != null || pendingDocument != null || captionFor != null ||
                next == MirrorMessageEffect.WHISPERLINE && (isGroup || isNotebook))) {
            sendError = "Finish the current chat action before preparing this effect."
            return
        }
        val expected = savedTreatment
        val prepared = next?.takeIf { it.interactiveTitle != null }
        val target = prepared?.let { wanted ->
            expected?.takeIf { it.effect == wanted.wire }
                ?: app.pulse.domain.model.ComposerTreatment(wanted.wire, java.util.UUID.randomUUID().toString())
        }
        if (expected == null && target == null && !needsTreatmentReview) {
            pendingEffect = next; needsTreatmentReview = false; sendError = null
            after()
            return
        }
        val root = foreground
        if (!root.isAtLeast(Lifecycle.State.RESUMED)) return
        treatmentBusy = true
        historyScope.launch {
            try {
                val result = repository.changeComposerTreatment(scope, groupId, expected, target)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!ownsTreatment(scope)) return@launch
                result.fold(onSuccess = {
                    savedTreatment = target; pendingEffect = next
                    // Returning from the background during a disk write requires review again.
                    needsTreatmentReview = target != null && !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
                    sendError = null
                    if (!needsTreatmentReview) after()
                }, onFailure = {
                    treatmentError = "The saved choice changed. Check it again before sending."
                    treatmentLoaded = false
                })
            } finally { if (ownsTreatment(scope)) treatmentBusy = false }
        }
    }

    fun sendNow() {
        val rawText = draftValue.text.trim()
        val submittedRevision = composerDraft.revision
        val sendTopicId = activeTopicId
        if (broadcastLocked || sending) return
        if (rawText.isEmpty()) return
        if (editing == null && (!treatmentLoaded || treatmentBusy || needsTreatmentReview)) {
            sendError = "Review the saved draft treatment before sending. Nothing was queued."
            return
        }
        if (editing == null && !maskHoldsComposer() && rawText.startsWith("/")) {
            val parts = rawText.split(Regex("[\\s\\p{Z}]+"), limit = 3)
            if (parts.firstOrNull()?.equals("/effects", ignoreCase = true) == true) {
                val effect = MirrorMessageEffect.parse(parts.getOrNull(1)?.lowercase())
                if (pendingEffect != null || anonNext) {
                    sendError = "Remove the current effect or turn off Incognito before preparing a command. Nothing was sent."
                } else if (effect == null || effect == MirrorMessageEffect.EMOJI_BURST) {
                    sendError = "Choose an effect, for example /effects magic [message]. Nothing was sent."
                } else if (effect == MirrorMessageEffect.WHISPERLINE && (isGroup || isNotebook)) {
                    sendError = "Whisperline is only for private chats."
                } else {
                    prepareTreatment(effect) {
                        if (composerDraft.revision == submittedRevision) {
                            val message = parts.getOrNull(2).orEmpty()
                            draftValue = TextFieldValue(message, TextRange(message.length))
                        }
                    }
                }
                return
            }
        }
        val actionRepository = repository.boundToCurrentAccount()
        val actionEpoch = actionRepository.attachmentSessionKey()
        if (actionEpoch == null || actionEpoch != repository.attachmentSessionKey()) {
            sendError = "The account changed. Your draft was not sent."
            return
        }
        if (maskHoldsComposer()) {
            if (knownActiveMask && currentMask() == null) {
                sendError = "Refresh your mask status before sending. Your draft is kept."
                return
            }
            if (!maskTransportAvailable || isBroadcast || !maskAudienceEligible) {
                sendError = "Masked sending is unavailable in this group. Your draft is kept."
                return
            }
            val selection = currentMask()
            if (!ownsMaskContext() || maskUnconfirmed || maskBusy || maskStart != null || selection == null ||
                editing != null || replySelection != null || sendTopicId != null || captionFor != null ||
                pendingEffect != null || anonNext || rawText.startsWith("/")) {
                sendError = "Confirm your mask and use plain group text without a quote, topic or command. Draft kept."
                return
            }
            if (slowModeUntil > System.currentTimeMillis()) return
            val token = maskRepository.captureDraftToken(groupId) ?: run {
                sendError = "Reopen the original chat to send this saved draft. Nothing was queued."
                return
            }
            stopTyping()
            sending = true
            historyScope.launch {
                try {
                    if (!ownsMaskContext() || maskBusy || maskUnconfirmed || !maskAudienceEligible ||
                        !maskTransportAvailable || currentMask() != selection || composerDraft.revision != submittedRevision) return@launch
                    maskRepository.enqueueMaskedText(selection, rawText, token).getOrThrow()
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if (!ownsMaskContext()) return@launch
                    composerDraft.clearIfUnchanged(submittedRevision, notify = false)
                    sendError = null
                } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                catch (_: Exception) {
                    if (ownsMaskContext()) sendError = "Masked send could not be queued. Draft kept."
                } finally { sending = false }
            }
            return
        }
        editing?.let { editTarget ->
            if (rawText.length > 2000) { sendError = "The edit exceeds 2000 characters. Your draft is unchanged."; return }
            // Editing is not a new slash command, reminder, effect or outbox send.
            val epoch = repository.attachmentSessionKey() ?: return
            val owner = repository.viewerId ?: return
            stopTyping()
            sending = true
            historyScope.launch {
                try {
                    if (!roomActionsLive.get() || repository.viewerId != owner || repository.attachmentSessionKey() != epoch ||
                        composerDraft.revision != submittedRevision) return@launch
                    actionRepository.editMessage(editTarget.id, rawText).getOrThrow()
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if (!roomActionsLive.get() || repository.attachmentSessionKey() != epoch) return@launch
                    if (editing?.id == editTarget.id && composerDraft.revision == submittedRevision) finishEditing()
                    sendError = null
                } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
                    if (roomActionsLive.get() && repository.attachmentSessionKey() == epoch) {
                        sendError = error.message ?: "Couldn't update this message. Your edit is still here."
                    }
                } finally { sending = false }
            }
            return
        }
        if (slowModeUntil > System.currentTimeMillis() && editing == null) return
        // R74 - submit-time slash text transforms (web parseSlashResult text
        // cases + bot pass-through): /me /shrug /tableflip /unflip /roll send
        // transformed bodies, /remind creates a real reminder, unknown words
        // surface the /help affordance (web L530-540).
        // Do not interpret the body of an explicitly armed private note as a command.
        val isLiteralNote = pendingEffect == MirrorMessageEffect.SOUNDWORD || pendingEffect == MirrorMessageEffect.EXPLOSIVE ||
            pendingEffect == MirrorMessageEffect.MAGIC || pendingEffect == MirrorMessageEffect.WHISPERLINE
        val text: String = when (val slash = if (isLiteralNote) null else mirrorSlashSendBody(rawText)) {
            is MirrorSlashBody.Error -> {
                sendError = slash.message
                return
            }
            is MirrorSlashBody.Reminder -> {
                val parsed = slash
                stopTyping()
                sending = true
                CoroutineScope(Dispatchers.IO).launch {
                    val ok = runCatching {
                        actionRepository.createReminder(
                            conversationId = groupId,
                            messageId = null,
                            note = parsed.note,
                            remindAtIso = parsed.remindAtIso,
                        ).getOrThrow()
                    }.isSuccess
                    CoroutineScope(Dispatchers.Main).launch completion@ {
                        if (!roomActionsLive.get() || repository.attachmentSessionKey() != actionEpoch) return@completion
                        sending = false
                        if (ok) composerDraft.clearIfUnchanged(submittedRevision)
                        sendError = if (ok) "Reminder set" else "Could not set the reminder"
                    }
                }
                return
            }
            is MirrorSlashBody.Send -> slash.content
            null -> rawText
        }
        if (text.length > 2000) { sendError = "The message exceeds 2000 characters. Your draft is unchanged."; return }
        if (isLiteralNote && (captionFor != null || preparingAttachment || uploadingImage ||
                pendingPhoto != null || pendingDocument != null)) {
            sendError = "Finish or remove the attachment first. Your message draft is kept."
            return
        }
        if (pendingEffect == MirrorMessageEffect.WHISPERLINE && (isGroup || isNotebook)) {
            sendError = "Whisperline is available only in private chats."
            return
        }
        if (anonNext && pendingEffect != null) {
            sendError = "Turn off Incognito before sending an effect. Your draft is kept."
            return
        }
        val selectedTreatment = if (isLiteralNote) savedTreatment else null
        if (isLiteralNote && selectedTreatment?.effect != pendingEffect?.wire) {
            needsTreatmentReview = true
            sendError = "Confirm the saved treatment before sending. Your draft is kept."
            return
        }
        val token = actionRepository.captureDraftToken(groupId) ?: run {
            sendError = "Reopen the original chat to send this saved draft. Nothing was queued."
            return
        }
        val draftToken = if (selectedTreatment != null) token.copy(reviewedTreatmentId = selectedTreatment.id) else token
        val submittedReply = replySelection
        val replyTargetId = submittedReply?.message?.id
        // R74 - web consumes the armed effect at submit time (chat-room L3137:
        // "const armedEffect = pendingEffect; if (!== null) setPendingEffect(null)")
        val effectTarget = pendingEffect
        val effectVisit = roomEffects.visit
        val effectSubmitAt = android.os.SystemClock.elapsedRealtime()
        if (effectTarget != null && !isLiteralNote) pendingEffect = null
        val anonTarget = anonNext && isGroup && effectTarget == null
        stopTyping()
        sending = true
        CoroutineScope(Dispatchers.IO).launch {
            val outcome = runCatching {
                if (effectTarget != null) {
                    val payload = Json.encodeToString(
                        EffectPayloadDto.serializer(),
                        EffectPayloadDto(effect = effectTarget.wire),
                    )
                    actionRepository.sendRichMessage(
                        conversationId = groupId,
                        body = text,
                        kind = "text",
                        payload = payload,
                        topicId = sendTopicId,
                        replyToId = replyTargetId,
                        draftToken = draftToken,
                    ).getOrThrow()
                } else if (anonTarget) {
                    actionRepository.sendRichMessage(
                        conversationId = groupId,
                        body = text,
                        replyToId = replyTargetId,
                        draftToken = draftToken,
                        topicId = sendTopicId,
                        anon = true,
                        anonAliasPreview = mirrorAnonAliasPreview(viewerId, groupId),
                    ).getOrThrow()
                } else {
                    actionRepository.sendMessage(
                        conversationId = groupId,
                        body = text,
                        replyToId = replyTargetId,
                        draftToken = draftToken,
                        topicId = sendTopicId,
                    ).getOrThrow()
                }
            }
            CoroutineScope(Dispatchers.Main).launch completion@ {
                if (!roomActionsLive.get() || repository.attachmentSessionKey() != actionEpoch) return@completion
                sending = false
                outcome.onSuccess { receipt ->
                    if (effectTarget != null && effectOwnerCurrent()) {
                        roomEffects.submitted(effectVisit, effectSubmitAt, effectTarget, receipt.message, readRows.value)
                    }
                    val ownsSubmittedDraft = composerDraft.revision == submittedRevision
                    composerDraft.clearIfUnchanged(submittedRevision, notify = false)
                    consumeReplySelection(submittedReply?.token)
                    sendError = null
                    // R74 - the effect arm is one-shot like the web pendingEffect
                    // (armed stays until a send consumes it - web L3103 keeps it
                    // armed across sends until dismissed; the chip shows it).
                    // R24-b - incognito IS one-shot (web L1751): disarm on success.
                    if (anonTarget) anonNext = false
                    if (selectedTreatment != null && savedTreatment == selectedTreatment) {
                        savedTreatment = null
                        // Text entered after the previous note entered the outbox
                        // needs an explicit new choice, not a quiet plain-text send.
                        needsTreatmentReview = !ownsSubmittedDraft && draftValue.text.isNotBlank()
                        if (!needsTreatmentReview) pendingEffect = null
                    }
                }.onFailure { failure ->
                    if (selectedTreatment != null || failure.message?.startsWith("Review the saved interactive draft") == true) {
                        // The persistent queue may own the original now; don't make any
                        // surviving text plain when the network result is inconclusive.
                        treatmentReload += 1
                    }
                    val api = failure as? PulseApiException
                    if (api?.retryAfter != null) {
                        slowModeUntil = System.currentTimeMillis() + api.retryAfter!! * 1000L
                    } else {
                        sendError = when {
                            effectTarget == MirrorMessageEffect.WHISPERLINE && api?.kind in setOf("VALIDATION", "FORBIDDEN", "NOT_FOUND") ->
                                "Whisperline was not sent. Check Settings → Data & Storage → Drafts & outbox."
                            api?.kind in setOf("VALIDATION", "FORBIDDEN", "NOT_FOUND") ->
                                "Not sent. Check Settings → Data & Storage → Drafts & outbox."
                            else -> "Couldn't confirm the send. Check your draft and outbox."
                        }
                    }
                }
            }
        }
    }

    fun sendReactionObject(body: String, effect: String = EmojiBurstStyle.Wire) {
        if (maskHoldsComposer() || broadcastLocked || sending || editing != null ||
            slowModeUntil > System.currentTimeMillis() || (isGroup && anonNext)) {
            sendError = "This reaction can't be sent in the current chat state. Your draft is unchanged."
            return
        }
        val bound = repository.boundToCurrentAccount()
        val epoch = bound.attachmentSessionKey() ?: return
        if (!roomActionsLive.get() || repository.attachmentSessionKey() != epoch) return
        val topic = activeTopicId
        sending = true
        historyScope.launch {
            try {
                if (!roomActionsLive.get() || repository.attachmentSessionKey() != epoch) return@launch
                val payload = Json.encodeToString(EffectPayloadDto.serializer(), EffectPayloadDto(effect = effect))
                bound.sendRichMessage(conversationId = groupId, body = body, payload = payload, topicId = topic).getOrThrow()
                if (roomActionsLive.get() && repository.attachmentSessionKey() == epoch) {
                    sendError = null
                    trayEffectsOpen = false
                    trayOpen = false
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (error: Exception) {
                if (roomActionsLive.get() && repository.attachmentSessionKey() == epoch) {
                    sendError = "Reaction not confirmed. Check Outbox before trying again."
                }
            } finally { if (roomActionsLive.get() && repository.attachmentSessionKey() == epoch) sending = false }
        }
    }

    // R74 - /game palette entry (web createGame chat-room.tsx L1276): DM
    // challenges the peer directly, group creates an open challenge anyone
    // can claim. The created invite message rides the normal refresh.
    fun startTicTacToe() {
        if (isNotebook || gameBusy) return
        val opponentId = if (!isGroup) members.firstOrNull { it.id != viewerId }?.id else null
        if (!isGroup && opponentId == null) {
            sendError = "Participant details are unavailable. Reopen the chat before challenging them."
            return
        }
        gameBusy = true
        gameJob = gameScope.launch {
            try {
                roomRequest { repository.createGame(groupId, opponentId) }
                    .onSuccess { sendError = if (it.replayed) "Recovered the previous challenge" else "Tic-tac-toe challenge sent" }
                    .onFailure { sendError = (it.message ?: "Challenge was not confirmed.") + " Check the chat before retrying." }
            } finally { gameBusy = false }
        }
    }

    // R74 - the slash fast-path (web handleSlashSelect L3000+): the palette
    // and the tray Commands tile dispatch through the same parser branches.
    fun openPoll() {
        if (anonNext || replySelection != null || editing != null || activeTopicId != null || pendingEffect != null) {
            sendError = "This poll composer sends a named poll. Clear anonymous mode, reply, edit, topic or effect first."
        } else { pollOpen = true }
    }
    fun openSchedule() {
        if (!treatmentLoaded || treatmentBusy || needsTreatmentReview || savedTreatment != null) {
            sendError = "Send or remove the prepared treatment before scheduling plain text."
        } else if (anonNext || replySelection != null || editing != null || activeTopicId != null || pendingEffect != null) {
            sendError = "Scheduling supports plain named messages only. Clear anonymous mode, reply, edit or topic first."
        } else { scheduleOpen = true }
    }
    fun currentStampDestination(): MirrorStampDestination? {
        val epoch = repository.attachmentSessionKey() ?: return null
        if (mediaSession != epoch || repository.viewerId != viewerId || !roomActionsLive.get() || !readingEnabled ||
            !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) || broadcastLocked ||
            maskHoldsComposer() || editing != null || sending || pendingEffect != null || (anonNext && !isGroup) ||
            slowModeUntil > System.currentTimeMillis() || preparingAttachment || uploadingImage || captionFor != null) return null
        val selected = replySelection
        val reply = selected?.message
        if (reply != null && (reply.conversationId != groupId ||
            reply.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) ||
            readRows.value.none { it.id == reply.id && it.conversationId == groupId && !it.isDeleted &&
                (it.expiresAtRaw == null || it.expiresAtEpochMs?.let { expiry -> expiry > System.currentTimeMillis() } == true) })) return null
        return MirrorStampDestination(groupId, viewerId, epoch, activeTopicId, reply?.id, selected?.token, anonNext)
    }
    fun openStamps() {
        stickerReview = currentStampDestination()
        if (stickerReview == null) sendError = "Stickers aren’t available in this chat state. Your draft is unchanged."
    }
    fun beginLocationReview() {
        if (anonNext || maskHoldsComposer() || broadcastLocked || editing != null) {
            sendError = "Return to named chat mode before sharing a pin."
            return
        }
        locationReview = app.pulse.feature.chat.RoomPinReview.begin(repository, groupId, activeTopicId, replySelection?.message?.id)
        locationOpen = locationReview != null
        if (!locationOpen) sendError = "Reopen this chat and wait for any unsent reply target before sharing a pin."
    }
    fun runSlashCommand(rawCmd: String) {
        val cmd = rawCmd.trim()
        // text-transform commands stage the arg into the draft (web L3356)
        fun stageWithArgs() {
            val args = draftValue.text.replace(Regex("^/\\S*\\s*"), "").trim()
            draftValue = TextFieldValue(if (args.isNotEmpty()) "$cmd $args" else "$cmd ")
        }
        when {
            cmd == "/poll" -> { openPoll() }
            cmd == "/schedule" -> { openSchedule() }
            cmd == "/sticker" -> { openStamps(); if (stickerReview != null) draftValue = TextFieldValue("") }
            cmd == "/location" -> { beginLocationReview(); if (locationOpen) draftValue = TextFieldValue("") }
            cmd == "/whiteboard" -> { draftValue = TextFieldValue(""); whiteboardOpen = true }
            cmd == "/redpacket" -> { draftValue = TextFieldValue(""); redPacketOpen = true }
            cmd == "/kanban" -> { draftValue = TextFieldValue(""); kanbanOpen = true }
            cmd == "/events" -> { draftValue = TextFieldValue(""); eventsOpen = true }
            cmd == "/stage" -> { draftValue = TextFieldValue(""); onOpenLiveRoom(app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.STAGE) }
            cmd == "/space" -> { draftValue = TextFieldValue(""); onOpenLiveRoom(app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.SPACE) }
            cmd == "/recap" -> { draftValue = TextFieldValue(""); recapOpen = true }
            cmd == "/help" -> { draftValue = TextFieldValue(""); slashHelpOpen = true }
            cmd == "/game" -> {
                if (isNotebook) sendError = "Games need another participant."
                else { draftValue = TextFieldValue(""); startTicTacToe() }
            }
            cmd == "/tournament" -> {
                draftValue = TextFieldValue("")
                if (!isGroup) {
                    sendError = "Tournaments are for groups only"
                } else {
                    tournamentOpen = true
                }
            }
            cmd == "/topic" -> {
                // /topic <name> - create the topic now and file the next send
                val name = draftValue.text.replace(Regex("^/\\S*\\s*"), "").trim()
                if (name.isEmpty()) {
                    sendError = "Usage: /topic Design"
                } else {
                    draftValue = TextFieldValue("")
                    CoroutineScope(Dispatchers.IO).launch {
                        val created = runCatching {
                            repository.createTopic(groupId, name).getOrThrow()
                        }.getOrNull()
                        CoroutineScope(Dispatchers.Main).launch {
                            if (created != null) {
                                activeTopicId = created.id
                                runCatching { repository.refreshTopics(groupId) }
                            } else {
                                sendError = "Could not create the topic"
                            }
                        }
                    }
                }
            }
            cmd.startsWith("/effects") -> {
                val effectWord = cmd.split(Regex("\\s+")).getOrNull(1)?.lowercase() ?: ""
                val effect = MirrorMessageEffect.parse(effectWord)
                if (effect == null || effect == MirrorMessageEffect.EMOJI_BURST) {
                    sendError = "Usage: /effects confetti|lasers|echo|sparkles|explosive|magic|soundword [text]"
                } else {
                    val previewed = draftValue.text
                    val revision = composerDraft.revision
                    val parts = previewed.trim().split(Regex("[\\s\\p{Z}]+"), limit = 3)
                    val selector = MirrorMessageEffect.parse(parts.getOrNull(1)?.lowercase())
                    val rest = if (parts.firstOrNull()?.equals("/effects", ignoreCase = true) == true && selector != null) {
                        parts.getOrNull(2).orEmpty()
                    } else previewed.dropWhile { !it.isWhitespace() }.trim()
                    prepareTreatment(effect) {
                        if (composerDraft.revision == revision && draftValue.text == previewed) {
                            draftValue = TextFieldValue(rest, TextRange(rest.length))
                        }
                    }
                }
            }
            else -> stageWithArgs()
        }
    }

    // R73 - voice notes (web startRecording chat-room.tsx:3550-3620): real
    // MediaRecorder AAC capture, live timer, discard below 600ms on cancel.
    val voiceScope = rememberCoroutineScope()
    var voiceSendJob by rememberMirrorRoomValue(groupId) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    var recording by rememberMirrorRoomValue(groupId) { mutableStateOf(false) }
    var recordSeconds by rememberMirrorRoomValue(groupId) { mutableStateOf(0) }
    var voiceBusy by rememberMirrorRoomValue(groupId) { mutableStateOf(false) }
    var recordStartAt by rememberMirrorRoomValue(groupId) { mutableStateOf(0L) }
    var recordedDurationMs by rememberMirrorRoomValue(groupId) { mutableStateOf(0L) }
    val recordFileRef = remember(groupId) { mutableStateOf<File?>(null) }
    fun changeMask(avatar: String? = null, ending: app.pulse.domain.model.OwnedMaskSession? = null, reveal: Boolean = false) {
        if (!ownsMaskContext() || !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) ||
            maskBusy || sending || maskSessions == null || recording || voiceBusy ||
            recordFileRef.value != null || captionFor != null || preparingAttachment || uploadingImage ||
            pendingPhoto != null || pendingDocument != null || smallRichBusy || threadFor != null) {
            sendError = "Finish the current action before changing masks."
            return
        }
        if (avatar != null) {
            if (savedTreatment != null || needsTreatmentReview) {
                sendError = "Send or remove the prepared effect before wearing a group mask."
                maskOpen = false
                return
            }
            if (!maskTransportAvailable || isBroadcast) return
            val pending = maskStart
            if ((pending != null && pending.first != avatar) ||
                (pending == null && (!maskAudienceEligible || currentMask() != null || maskUnconfirmed))) return
            if (pending == null) maskStart = avatar to java.util.UUID.randomUUID().toString()
        } else if ((reveal && (!maskTransportAvailable || isBroadcast || maskUnconfirmed)) || ending == null ||
            ending.revealed || (!reveal && ending.ended) ||
            (ending !in maskSessions.orEmpty() && ending !in maskArchive?.sessions.orEmpty()) || maskStart != null) return
        val attempt = maskStart
        val activeBefore = currentMask()?.presentation?.id
        val ticket = ++maskVersion
        val foregroundStamp = maskForegroundStamp
        fun ownsReview() = ownsMaskContext() && ticket == maskVersion && foregroundStamp == maskForegroundStamp &&
            readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        maskMotionCue = null
        maskNotice = null
        maskBusy = true
        maskUnconfirmed = true
        trayOpen = false
        stopTyping()
        historyScope.launch {
            try {
                if (!ownsReview()) return@launch
                val started = if (attempt != null) {
                    maskRepository.startOwnedMask(groupId, attempt.first, attempt.second).getOrThrow()
                } else if (ending != null) {
                    maskRepository.endOwnedMask(ending.selection, reveal).getOrThrow()
                    null
                } else return@launch
                if (!ownsReview()) return@launch
                val latest = maskRepository.ownedMaskSessions(groupId).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!ownsReview()) return@launch
                // Exact owner-bound mutation receipts settle old sessions; the
                // newest page only establishes which mask is currently active.
                if (attempt != null) {
                    maskRepository.finishOwnedMaskStart(groupId, attempt.first, attempt.second).getOrThrow()
                    if (!ownsReview()) return@launch
                }
                maskTransportAvailable = latest.transportAvailable
                maskAudienceEligible = latest.audienceEligible
                knownActiveMask = latest.knownActiveHold
                maskSessions = latest.sessions.takeIf { (latest.transportAvailable && !isBroadcast) || it.any { row -> !row.ended } }
                maskRecentBefore = latest.nextBefore
                maskArchive = null
                maskArchiveError = null
                maskStart = null
                maskUnconfirmed = knownActiveMask && currentMask() == null
                if (savedTreatment == null && !needsTreatmentReview) pendingEffect = null
                anonNext = false
                sendError = null
                val activeAfter = currentMask()?.presentation?.id
                val sealed = started != null && !started.ended && !started.revealed &&
                    latest.transportAvailable && latest.audienceEligible && !isBroadcast &&
                    activeAfter == started.selection.presentation.id && activeBefore != activeAfter
                val retired = !reveal && ending != null && activeBefore == ending.selection.presentation.id && !knownActiveMask
                if ((sealed || retired) && readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                    (readWindow.isWindowFocused || maskOpen)) {
                    maskMotionCue = MaskSealCue(ticket, sealed, android.os.SystemClock.elapsedRealtime() + 850)
                }
                maskNotice = when {
                    sealed -> MaskActionNotice(ticket, "Mask on. Use plain group text.")
                    reveal -> MaskActionNotice(ticket, if (!knownActiveMask) "Reveal confirmed." else "Reveal confirmed for that mask.")
                    retired -> MaskActionNotice(ticket, "Mask ended without revealing. New messages use your name.", namedSending = true)
                    !reveal && ending != null -> MaskActionNotice(ticket, "That mask ended without revealing.")
                    else -> null
                }
                if (reveal) maskProofWake += 1
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (failure: Exception) {
                if (ownsReview()) {
                    if (attempt != null && failure is app.pulse.domain.model.MaskStartRefusal) {
                        val cleared = maskRepository.finishOwnedMaskStart(groupId, attempt.first, attempt.second)
                        if (!ownsReview()) return@launch
                        if (cleared.isSuccess) {
                            maskStart = null
                            sendError = failure.message
                        } else sendError = "Could not clear the saved mask change. Refresh before sending."
                    } else {
                        sendError = "Mask change unconfirmed. Retry the same choice or refresh. Draft kept."
                    }
                }
            } finally {
                if (ticket == maskVersion) {
                    maskBusy = false
                    if (foregroundStamp != maskForegroundStamp && ownsMaskContext() &&
                        readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) refreshMasks()
                }
            }
        }
    }
    val recorderAudioToken = remember(groupId) { java.util.UUID.randomUUID().toString() }
    val recorderRef = remember(groupId) { mutableStateOf<MediaRecorder?>(null) }
    var voiceReview by rememberMirrorRoomValue(groupId) { mutableStateOf<MirrorMediaSelection?>(null) }
    var permissionReview by rememberMirrorRoomValue(groupId) { mutableStateOf<MirrorMediaSelection?>(null) }
    var voiceStartJob by rememberMirrorRoomValue(groupId) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    fun voiceDraftAllowed(): Boolean = editing == null && pendingEffect == null && !anonNext && !maskHoldsComposer() &&
        treatmentLoaded && !treatmentBusy && !needsTreatmentReview
    fun ownsVoice(review: MirrorMediaSelection): Boolean =
        roomActionsLive.get() && review.draft.conversationId == groupId &&
            review.originalRepository?.attachmentSessionKey() == review.sessionKey && repository.attachmentSessionKey() == review.sessionKey
    val micPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val review = permissionReview
        permissionReview = null
        val original = review?.originalRepository
        if (review == null || original == null || !ownsVoice(review)) return@rememberLauncherForActivityResult
        if (!granted) { sendError = "Microphone access is unavailable."; return@rememberLauncherForActivityResult }
        if (!voiceDraftAllowed() || slowModeUntil > System.currentTimeMillis()) {
            sendError = "The composer changed. Recording did not start."
            return@rememberLauncherForActivityResult
        }
        if (voiceStartJob?.isActive == true || voiceBusy || recordFileRef.value != null) return@rememberLauncherForActivityResult
        val file = File(context.cacheDir, "voice-note-${review.draft.selectionId}.m4a")
        val epoch = review.sessionKey
        voiceStartJob = voiceScope.launch {
            var reserved = false
            var acquired = false
            var started = false
            var pending: MediaRecorder? = null
            try {
                original.recordingJournalStart(review.draft.selectionId, groupId, file, epoch,
                    app.pulse.domain.model.RoomRecordingRoute(review.draft.topicId, review.draft.replyToId)).getOrThrow()
                reserved = true
                repeat(12) {
                    if (!ownsVoice(review) || !voiceDraftAllowed() || slowModeUntil > System.currentTimeMillis()) return@launch
                    if (!readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) delay(50)
                }
                ensureActive()
                if (!ownsVoice(review) || !voiceDraftAllowed() || slowModeUntil > System.currentTimeMillis() ||
                    !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@launch
                if (!app.pulse.core.audio.AudioOwnership.shared.acquireExclusive(recorderAudioToken)) {
                    sendError = "Leave your call or live room before recording."
                    return@launch
                }
                acquired = true
                val recorder = if (Build.VERSION.SDK_INT >= 31) MediaRecorder(context) else {
                    @Suppress("DEPRECATION") MediaRecorder()
                }
                pending = recorder
                recorder.setAudioSource(MediaRecorder.AudioSource.MIC)
                recorder.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4)
                recorder.setAudioEncoder(MediaRecorder.AudioEncoder.AAC)
                recorder.setAudioEncodingBitRate(32_000)
                recorder.setAudioSamplingRate(44_100)
                recorder.setAudioChannels(1)
                recorder.setMaxDuration(600_000)
                recorder.setOutputFile(file.absolutePath)
                recorder.prepare()
                recorder.start()
                recorderRef.value = recorder
                recordFileRef.value = file
                voiceReview = review
                recording = true
                recordedDurationMs = 0L
                recordStartAt = android.os.SystemClock.elapsedRealtime()
                recordSeconds = 0
                started = true
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) {
                if (ownsVoice(review)) sendError = "Couldn’t start a private recording. Nothing was sent."
            } finally {
                if (!started) {
                    runCatching { pending?.release() }
                    if (acquired) app.pulse.core.audio.AudioOwnership.shared.release(recorderAudioToken)
                    file.delete()
                    if (reserved) kotlinx.coroutines.withContext(kotlinx.coroutines.NonCancellable) {
                        runCatching { original.recordingJournalCancelled(review.draft.selectionId, epoch) }
                    }
                }
            }
        }
    }
    fun cancelRecording() {
        voiceStartJob?.cancel()
        voiceStartJob = null
        runCatching { recorderRef.value?.stop() }
        runCatching { recorderRef.value?.release() }
        recorderRef.value = null
        app.pulse.core.audio.AudioOwnership.shared.release(recorderAudioToken)
        recordFileRef.value?.delete()
        recordFileRef.value = null
        // R42 - the user's discard is a durable receipt: a later sweep must
        // never resurrect this take after process death.
        val review = voiceReview
        voiceReview = null
        if (review != null && ownsVoice(review)) voiceScope.launch {
            review.originalRepository?.recordingJournalCancelled(review.draft.selectionId, review.sessionKey)
        }
        recording = false
        recordSeconds = 0
        recordedDurationMs = 0L
    }
    fun finishRecording(): File? {
        val review = voiceReview ?: return null
        if (!ownsVoice(review)) { cancelRecording(); return null }
        val file = recordFileRef.value ?: return null
        val duration = recordedDurationMs.takeIf { it > 0L }
            ?: (android.os.SystemClock.elapsedRealtime() - recordStartAt).coerceAtLeast(0L)
        if (duration < 600L) { cancelRecording(); return null }
        val recorder = recorderRef.value
        val result = finalizeVoiceNote(file, { recorder?.stop() }, { recorder?.release() })
        recorderRef.value = null
        app.pulse.core.audio.AudioOwnership.shared.release(recorderAudioToken)
        recording = false
        if (result.isFailure) {
            recordFileRef.value = null
            sendError = "Recording could not be finalized. Please record again."
            return null
        }
        recordedDurationMs = duration.coerceAtMost(600_000L)
        // R42 - the finalized take belongs to the original storage and room.
        voiceScope.launch {
            if (ownsVoice(review)) review.originalRepository?.recordingJournalStopped(review.draft.selectionId, review.sessionKey)
        }
        return file
    }
    LaunchedEffect(recording) {
        while (recording) {
            delay(200)
            val current = voiceReview
            if (current == null || !ownsVoice(current) || anonNext || maskHoldsComposer()) { cancelRecording(); break }
            recordSeconds = ((android.os.SystemClock.elapsedRealtime() - recordStartAt) / 1000L).toInt()
            if (recordSeconds >= 590) {
                if (finishRecording() != null) sendError = "Recording stopped at its limit. Send or discard it."
                break
            }
        }
    }
    fun sendRecording() {
        if (anonNext || maskHoldsComposer()) {
            sendError = "Voice notes cannot use a mask. Your recording is kept."
            return
        }
        val review = voiceReview ?: return
        val original = review.originalRepository ?: return
        if (voiceBusy || !ownsVoice(review) || !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
        val file = if (recording) finishRecording() ?: return else recordFileRef.value ?: return
        val duration = recordedDurationMs
        val sessionKey = review.sessionKey
        voiceBusy = true
        voiceSendJob = voiceScope.launch {
            try {
                // R42 - voice notes ride the SAME durable outbox as every other
                // attachment: bytes journal before any network, a lost upload
                // ack replays the stable clientKey instead of re-uploading, and
                // a lost send ack retries without ever duplicating the take.
                val dataUrl = app.pulse.feature.chat.MediaSupport.audioToDataUrl(context, file).getOrThrow()
                if (!ownsVoice(review) || anonNext || maskHoldsComposer() ||
                    !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@launch
                original.queuePreparedAttachment(review.draft.copy(dataUrl = dataUrl, durationMs = duration), sessionKey).getOrThrow()
                original.recordingJournalConsumed(review.draft.selectionId, sessionKey)
                ensureActive()
                if (ownsVoice(review)) {
                    voiceReview = null
                    cancelRecording()
                    sendError = null
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                sendError = "Voice note not confirmed. Send again to retry, or discard."
            } finally { voiceBusy = false }
        }
    }
    DisposableEffect(readerLifecycle, groupId) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                voiceStartJob?.cancel()
                if (recording && finishRecording() != null) {
                    sendError = "Recording stopped in the background. Send or discard it."
                }
            }
        }
        readerLifecycle.lifecycle.addObserver(observer)
        onDispose {
            readerLifecycle.lifecycle.removeObserver(observer)
            voiceSendJob?.cancel()
            cancelRecording() // scoped upload is canceled; recording belongs to this room
        }
    }

    fun maskChoiceCurrent(review: MaskConsentReview): Boolean {
        val mask = review.mask
        if (!ownsMaskContext() || review.foreground != maskForegroundStamp ||
            !readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) ||
            maskBusy || maskStart != null || mask.revealed) return false
        return if (review.reveal) maskTransportAvailable && !isBroadcast && !maskUnconfirmed &&
            (mask in maskSessions.orEmpty() || mask in maskArchive?.sessions.orEmpty())
        else !mask.ended && mask in maskSessions.orEmpty()
    }

    fun reviewMaskChoice(mask: app.pulse.domain.model.OwnedMaskSession, reveal: Boolean) {
        if (!maskOpen || maskConsent != null) return
        val review = MaskConsentReview(maskForegroundStamp, mask, reveal)
        if (!maskChoiceCurrent(review)) return
        maskConsent = review
        maskOpen = false
    }

    val maskPreviewAllowed = maskOpen && maskSessions != null && ownsMaskContext() &&
        foreground.isAtLeast(Lifecycle.State.RESUMED) && maskTransportAvailable && maskAudienceEligible &&
        !isBroadcast && !maskBusy && !maskUnconfirmed && maskStart == null && currentMask() == null
    LaunchedEffect(maskPreviewAllowed) { if (!maskPreviewAllowed) maskAvatarPreview = null }
    // Mask sheets own their own composition body, not the room controller.
    MirrorRoomContentBoundary {
        if (maskOpen && maskSessions != null && ownsMaskContext()) {
            androidx.compose.material3.AlertDialog(
                onDismissRequest = { maskAvatarPreview = null; maskOpen = false },
                title = {
                    val dialogFocused = androidx.compose.ui.platform.LocalWindowInfo.current.isWindowFocused
                    val cue = if (dialogFocused) drawableMaskCue() else null
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        MaskSealArtwork(currentMask() != null, cue, androidx.compose.material3.MaterialTheme.colorScheme.primary)
                        Text(if (cue?.sealed == false) "Mask ended" else "Mask Mode")
                    }
                },
                text = {
                    Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Text(when {
                            !maskTransportAvailable || isBroadcast -> "New masked sends are unavailable. You can end an existing mask without revealing."
                            !maskAudienceEligible -> "Mask Mode requires a group with at least two other members, all accepted friends."
                            else -> "Use an alias for plain group messages. End your mask to react, pin, or vote. Members may still guess who wrote a message."
                        })
                        maskNotice?.let { Text(it.message, Modifier.semantics {
                            liveRegion = androidx.compose.ui.semantics.LiveRegionMode.Polite
                        }) }
                        if (maskUnconfirmed || maskStart != null) {
                            Text(if (maskBusy) "Confirming your mask. Your draft is kept." else
                                "Your mask state isn't confirmed. Your draft won't send with your name.")
                            androidx.compose.material3.TextButton(enabled = !maskBusy, onClick = { refreshMasks() }) {
                                Text("Refresh")
                            }
                        }
                        val pending = maskStart
                        if (maskTransportAvailable && !isBroadcast && pending != null) {
                            androidx.compose.material3.TextButton(enabled = !maskBusy, onClick = { changeMask(avatar = pending.first) }) {
                                MirrorMaskGlyph(pending.first, sizeDp = 20)
                                Spacer(Modifier.width(6.dp))
                                Text("Retry the same mask")
                            }
                        } else if (maskPreviewAllowed) {
                            val avatar = maskAvatarPreview
                            if (avatar == null) {
                                listOf("hare", "heron", "moth", "fox").forEach { option ->
                                    androidx.compose.material3.TextButton(onClick = { maskAvatarPreview = option }) {
                                        MirrorMaskGlyph(option, sizeDp = 24)
                                        Spacer(Modifier.width(8.dp))
                                        Text("Preview ${option.replaceFirstChar { it.uppercase() }}")
                                    }
                                }
                            } else {
                                val shape = androidx.compose.foundation.shape.RoundedCornerShape(14.dp)
                                val colors = androidx.compose.material3.MaterialTheme.colorScheme
                                Column(Modifier.fillMaxWidth().background(colors.primary.copy(alpha = .08f), shape)
                                    .border(1.dp, colors.primary.copy(alpha = .28f), shape).padding(12.dp),
                                    verticalArrangement = Arrangement.spacedBy(6.dp)) {
                                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                                        MirrorMaskGlyph(avatar, sizeDp = 42)
                                        Column {
                                            Text("ONLY YOU SEE THIS PREVIEW", style = androidx.compose.material3.MaterialTheme.typography.labelSmall)
                                            Text(avatar.replaceFirstChar { it.uppercase() }, style = androidx.compose.material3.MaterialTheme.typography.titleSmall)
                                        }
                                    }
                                    Text("Once confirmed, your new plain messages use this face and a room alias. Nothing has changed yet.")
                                    androidx.compose.material3.Button(onClick = {
                                        if (maskAvatarPreview == avatar && maskPreviewAllowed) {
                                            maskAvatarPreview = null
                                            changeMask(avatar = avatar)
                                        }
                                    }) { Text("Wear this mask") }
                                    androidx.compose.material3.TextButton(onClick = { maskAvatarPreview = null }) { Text("Choose another") }
                                }
                            }
                        }
                        val shownMasks = maskArchive?.sessions ?: maskSessions.orEmpty()
                        shownMasks.filter { !it.revealed }.forEach { mask ->
                            Text(mask.selection.presentation.alias + if (mask.ended) " · Ended" else " · Active")
                            if (!mask.ended) androidx.compose.material3.TextButton(
                                enabled = !maskBusy && pending == null,
                                onClick = { reviewMaskChoice(mask, reveal = false) },
                            ) { Text("End without revealing") }
                            if (maskTransportAvailable && !isBroadcast) androidx.compose.material3.TextButton(
                                enabled = !maskBusy && !maskUnconfirmed && pending == null,
                                onClick = { reviewMaskChoice(mask, reveal = true) },
                            ) { Text("Reveal identity…") }
                        }
                        if (shownMasks.none { !it.revealed } && maskArchive != null) Text("No unrevealed masks on this page.")
                        maskArchiveError?.let { Text(it) }
                        if (maskArchive?.nextBefore != null || (maskArchive == null && maskRecentBefore != null)) {
                            androidx.compose.material3.TextButton(
                                enabled = !maskBusy && !maskArchiveBusy && !maskUnconfirmed,
                                onClick = { loadOlderMasks() },
                            ) { Text(if (maskArchiveBusy) "Loading older masks…" else "Older masks") }
                        }
                        if (maskArchive != null) androidx.compose.material3.TextButton(
                            enabled = !maskArchiveBusy,
                            onClick = { maskArchive = null; maskArchiveError = null },
                        ) { Text("Back to recent masks") }
                    }
                },
                confirmButton = { androidx.compose.material3.TextButton(onClick = { maskAvatarPreview = null; maskOpen = false }) { Text("Done") } },
            )
        }
        maskConsent?.takeIf { ownsMaskContext() && foreground.isAtLeast(Lifecycle.State.RESUMED) }?.let { review ->
            val current = maskChoiceCurrent(review)
            val mask = review.mask
            fun closeReview() { if (maskConsent === review) maskConsent = null }
            androidx.compose.material3.AlertDialog(
                onDismissRequest = ::closeReview,
                title = { Text(if (review.reveal) "Reveal your identity?" else "End this mask?") },
                text = {
                    Text(when {
                        !current -> "This mask or its availability changed. Close and review masks again."
                        review.reveal -> "Friends still in the group who were there when ${mask.selection.presentation.alias} sent each message can see your name. This cannot be undone."
                        else -> "Earlier masked messages keep their alias. After the change is confirmed, new messages use your name."
                    })
                },
                dismissButton = {
                    androidx.compose.material3.TextButton(onClick = ::closeReview) {
                        Text(if (review.reveal) "Cancel" else "Keep mask")
                    }
                },
                confirmButton = {
                    val dialogWindow = androidx.compose.ui.platform.LocalWindowInfo.current
                    val focused = dialogWindow.isWindowFocused
                    var hadFocus by remember(review) { mutableStateOf(false) }
                    LaunchedEffect(review, focused) {
                        if (focused) hadFocus = true
                        else if (hadFocus) closeReview()
                    }
                    androidx.compose.material3.TextButton(
                        enabled = focused && current,
                        onClick = confirm@{
                            // The confirmation window, not the chat behind it, owns this tap.
                            if (maskConsent !== review || !dialogWindow.isWindowFocused ||
                                !maskChoiceCurrent(review)) return@confirm
                            maskConsent = null
                            changeMask(ending = mask, reveal = review.reveal)
                        },
                    ) { Text(if (review.reveal) "Reveal identity" else "End without revealing") }
                },
            )
        }
    }

    var previousEntryCount by rememberMirrorRoomValue(groupId, activeTopicId) { mutableStateOf(0) }
    var previousTailId by rememberMirrorRoomValue(groupId, activeTopicId) { mutableStateOf<String?>(null) }
    LaunchedEffect(visibleMessages.lastOrNull()?.id, entries.size, activeTopicId, visualThemePreview != null) {
        if (visualThemePreview != null) return@LaunchedEffect
        val tail = visibleMessages.lastOrNull()
        val lastVisible = listState.layoutInfo.visibleItemsInfo.lastOrNull()?.index ?: -1
        // Canonical replacement of a queued echo is not a fresh send gesture.
        // A late ACK must not pull someone out of older history.
        val followsOwnAppend = mirrorOwnTailAppend(
            own = tail?.isOutgoingFor(viewerId) == true,
            previousTailWasLocal = previousTailId?.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) == true,
            previousTailStillPresent = visibleMessages.any { it.id == previousTailId },
        )
        if (shouldFollowMessageTail(
                previousEntryCount, lastVisible, previousTailId, tail?.id,
                followsOwnAppend, jumpActive,
            ) && entries.isNotEmpty()
        ) {
            if (stillRoom || previousEntryCount == 0) listState.scrollToItem(entries.size)
            else listState.animateScrollToItem(entries.size)
        }
        previousEntryCount = entries.size + 1
        previousTailId = tail?.id
    }
    // Leaving the room always cancels the typing signal (web unmount parity).
    androidx.compose.runtime.DisposableEffect(Unit) {
        onDispose { stopTyping() }
    }

    // Mounted room media uses the same bounded preparation and private-file
    // journal as the other native entry points. Picker intent owns the account,
    // topic, reply and anonymity; callback time must not choose a new owner.
    val photoQuality = app.pulse.ui.media.LocalChatPhotoQuality.current
    fun ownsMedia(selection: MirrorMediaSelection): Boolean = MirrorMediaSelection.stillOwned(
        selection, mediaSession, roomActionsLive.get(), repository.attachmentSessionKey(),
    ) && selection.originalRepository?.attachmentSessionKey() == selection.sessionKey && selection.draft.conversationId == groupId
    fun newMediaSelection(kind: String, offlineNotice: String? = null): MirrorMediaSelection? {
        if (uploadingImage || preparingAttachment || pendingPhoto != null || pendingDocument != null || pendingCamera != null || pendingGif != null || pendingAudio != null || captionFor != null) return null
        if (anonNext || maskHoldsComposer() || broadcastLocked || editing != null || recording || voiceBusy) {
            sendError = "Finish the current action before adding an attachment."
            return null
        }
        val original = repository.boundRoomAttachments(groupId)
        if (original == null) {
            // Only the explicitly enrolled, INTERNET-less preview can identify
            // why this session lacks the signed attachment service. Never invent
            // authority, ask for hardware permission, or disclose a production
            // block/account state merely because an attachment scope is absent.
            if (offlineNotice != null && app.pulse.android.BuildConfig.PULSE_REFERENCE_QA &&
                app.pulse.android.OfflineDemoMode.enabled && repository.viewerId == viewerId &&
                mediaSession != null && repository.attachmentSessionKey() == mediaSession) sendError = offlineNotice
            return null
        }
        val epoch = original.attachmentSessionKey() ?: return null
        if (mediaSession != epoch || repository.attachmentSessionKey() != epoch) return null
        val pickedReply = replySelection
        if (pickedReply?.message?.id?.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) == true) {
            sendError = "Wait for the original message to send before replying to it."
            return null
        }
        return MirrorMediaSelection(app.pulse.domain.model.AttachmentDraft(
            selectionId = java.util.UUID.randomUUID().toString(), conversationId = groupId, kind = kind, dataUrl = "",
            caption = if (kind == "file") draftValue.text else "", topicId = activeTopicId,
            replyToId = pickedReply?.message?.id), epoch, draftRevision = if (kind == "file") composerDraft.revision else null,
            originalRepository = original, photoQuality = photoQuality, replySelectionToken = pickedReply?.token)
    }
    fun requestVoiceNote() {
        if (permissionReview != null || sending || voiceBusy || !voiceDraftAllowed() || slowModeUntil > System.currentTimeMillis()) return
        val review = newMediaSelection("audio", "Voice notes aren’t available in this offline preview.") ?: return
        trayOpen = false
        permissionReview = review
        try { micPermission.launch(android.Manifest.permission.RECORD_AUDIO) }
        catch (_: Exception) { permissionReview = null; sendError = "Microphone access is unavailable." }
    }
    fun deleteCameraScratch(uri: Uri?) {
        // Only our own freshly allocated capture URI is ever passed here,
        // never a gallery/photo-picker selection owned by another app.
        if (uri != null) runCatching { context.contentResolver.delete(uri, null, null) }
    }
    fun prepareMedia(uri: Uri?, selection: MirrorMediaSelection?, cameraOwned: Boolean = false, gif: Boolean = false) {
        if (uri == null) return
        if (uri.scheme != "content") {
            if (cameraOwned) deleteCameraScratch(uri)
            sendError = "Choose an attachment through a content provider in the system picker."
            return
        }
        val original = selection?.originalRepository
        if (selection == null || original == null || !ownsMedia(selection) || anonNext || maskHoldsComposer()) {
            if (cameraOwned) deleteCameraScratch(uri)
            sendError = "Selection was interrupted. Choose the attachment again in this account."
            return
        }
        preparingAttachment = true
        attachmentJob = historyScope.launch {
            try {
                val prepared = if (selection.draft.kind == "image") {
                    selection.draft.copy(dataUrl = if (gif) app.pulse.core.media.AnuxeveGif.readDataUrl(context, uri)
                        else app.pulse.ui.media.ImagePreparation.imageToDataUrl(context, uri, selection.photoQuality).getOrThrow())
                } else if (selection.draft.kind == "audio") {
                    val audio = app.pulse.core.media.AnuxeveAudioAttachment.read(context,uri)
                    selection.draft.copy(dataUrl=audio.dataURL,durationMs=audio.durationMs,fileSize=audio.size)
                } else {
                    val document = app.pulse.feature.chat.MediaSupport.documentToDataUrl(context, uri).getOrThrow()
                    selection.draft.copy(dataUrl = document.dataUrl, fileName = document.fileName, fileSize = document.sizeBytes)
                }
                ensureActive()
                // R42 - stage the prepared selection durably BEFORE the sheet
                // opens: bytes land in the journal, so process death (here or
                // mid-caption) restores the unsent selection instead of losing it.
                if (!ownsMedia(selection) || anonNext || maskHoldsComposer()) return@launch
                original.saveAttachmentDraft(prepared, selection.sessionKey).getOrThrow()
                ensureActive()
                if (ownsMedia(selection)) { captionFor = selection.copy(draft = prepared); sendError = null }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (failure: Exception) {
                if (ownsMedia(selection)) {
                    if (photoBatch?.selectionId == selection.draft.selectionId) photoBatch = null
                    sendError = if (gif) "Choose a valid GIF within the size and frame limits. Your text is kept."
                        else "Could not prepare the attachment. Your text is kept. Select any remaining photos again."
                }
            } finally { if (ownsMedia(selection)) preparingAttachment = false }
        }.also { job -> if (cameraOwned) job.invokeOnCompletion { deleteCameraScratch(uri) } }
    }
    // R42 - unsent-selection rehydration: a selection staged by a previous
    // process (photo, document or recovered recording) re-opens its caption
    // sheet instead of dying with the process that picked it.
    val savedAttachmentIds = remember(repository, groupId) { repository.observeRoomAttachmentSelection(groupId) }
    val savedAttachmentId by savedAttachmentIds.collectAsStateWithLifecycle(initialValue = null)
    LaunchedEffect(repository, groupId, viewerId, mediaSession, savedAttachmentId) {
        val epoch = mediaSession ?: return@LaunchedEffect
        if (captionFor != null || pendingPhoto != null || pendingDocument != null || pendingCamera != null || pendingGif != null || pendingAudio != null || preparingAttachment || uploadingImage) return@LaunchedEffect
        val original = repository.boundRoomAttachments(groupId) ?: return@LaunchedEffect
        if (original.attachmentSessionKey() != epoch) return@LaunchedEffect
        val restored = try { original.loadAttachmentDraft(groupId, epoch).getOrThrow() }
            catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { sendError = "The saved attachment couldn’t be restored."; return@LaunchedEffect }
            ?: return@LaunchedEffect
        if (repository.attachmentSessionKey() != epoch || original.attachmentSessionKey() != epoch) return@LaunchedEffect
        if (captionFor == null && pendingPhoto == null && pendingDocument == null && pendingCamera == null && pendingGif == null && pendingAudio == null) {
            captionFor = MirrorMediaSelection(draft = restored, sessionKey = epoch, originalRepository = original)
        }
    }
    fun editStagedMedia(selectionId: String, caption: String, viewOnce: Boolean) {
        val current = captionFor ?: return
        if (current.draft.selectionId != selectionId || current.submitted != null) return
        if (!ownsMedia(current)) return
        val nextRevision = current.draft.revision + 1
        captionFor = current.copy(draft = current.draft.copy(caption = caption, viewOnce = viewOnce, revision = nextRevision))
        historyScope.launch {
            if (ownsMedia(current)) current.originalRepository?.editAttachmentDraft(groupId, selectionId, caption, viewOnce, nextRevision, current.sessionKey)
        }
    }
    fun discardStagedMedia(selection: MirrorMediaSelection) {
        if (!ownsMedia(selection) || selection.submitted != null) return
        historyScope.launch {
            // R42 - the discard writes a durable consumption receipt; a stale
            // sheet can never resurrect this selection after recreation.
            if (ownsMedia(selection)) selection.originalRepository?.discardAttachmentDraft(groupId, selection.draft.selectionId, selection.sessionKey)
        }
    }
    val pickImage = rememberLauncherForActivityResult(ActivityResultContracts.PickMultipleVisualMedia(PhotoReviewQueue.LIMIT)) { uris ->
        val selection = pendingPhoto; pendingPhoto = null; photoBatch = null
        if (selection != null && ownsMedia(selection) && !maskHoldsComposer() && !anonNext && uris.isNotEmpty()) {
            val batch = PhotoReviewQueue.start(selection.draft.selectionId, uris)
            photoBatch = batch
            prepareMedia(batch.current, selection)
        }
    }
    val pickDocument = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val selection = pendingDocument; pendingDocument = null
        prepareMedia(uri, selection)
    }
    val pickGif = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val selection = pendingGif
        pendingGif = null
        prepareMedia(uri, selection, gif = true)
    }
    fun chooseGif() {
        if (isGroup && anonNext) {sendError="Turn off incognito before choosing a GIF.";return}
        val selection = newMediaSelection("image") ?: return
        pendingGif = selection
        try { pickGif.launch(arrayOf(app.pulse.core.media.AnuxeveGif.MIME)) }
        catch (_: Exception) { pendingGif = null; sendError = "GIF picker is unavailable." }
    }
    val pickAudio = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val selection=pendingAudio
        pendingAudio=null
        prepareMedia(uri,selection)
    }
    fun chooseAudio(){
        if(isGroup&&anonNext){sendError="Turn off incognito before choosing audio.";return}
        val selection=newMediaSelection("audio")?:return
        pendingAudio=selection
        try{pickAudio.launch(app.pulse.core.media.AnuxeveAudioAttachment.pickerTypes)}
        catch(_:Exception){pendingAudio=null;sendError="Audio picker is unavailable."}
    }
    val takeCamera = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { captured ->
        val uri = cameraScratch
        val selection = pendingCamera
        cameraScratch = null; pendingCamera = null
        if (captured && uri != null && selection != null) prepareMedia(uri, selection, cameraOwned = true)
        else deleteCameraScratch(uri)
    }
    fun launchCamera(selection: MirrorMediaSelection) {
        if (pendingCamera != selection || !ownsMedia(selection) || maskHoldsComposer() || broadcastLocked) {
            if (pendingCamera == selection) pendingCamera = null
            return
        }
        try {
            val uri = app.pulse.feature.chat.MediaSupport.newCameraCaptureUri(context)
            cameraScratch = uri
            takeCamera.launch(uri)
        } catch (_: Exception) {
            deleteCameraScratch(cameraScratch)
            cameraScratch = null; pendingCamera = null
            sendError = "Camera is unavailable. You can choose a photo instead."
        }
    }
    val cameraPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { allowed ->
        val selection = pendingCamera
        if (allowed && selection != null) launchCamera(selection)
        else {
            pendingCamera = null
            if (!allowed && selection != null && ownsMedia(selection)) {
                sendError = "Camera access is off. Enable it in Settings or choose a photo."
            }
        }
    }
    fun startCamera() {
        val selection = newMediaSelection("image", "Camera isn’t available in this offline preview.") ?: return
        pendingCamera = selection
        if (androidx.core.content.ContextCompat.checkSelfPermission(context, android.Manifest.permission.CAMERA) ==
            android.content.pm.PackageManager.PERMISSION_GRANTED) launchCamera(selection)
        else try { cameraPermission.launch(android.Manifest.permission.CAMERA) }
        catch (_: Exception) { pendingCamera = null; sendError = "Camera access is unavailable." }
    }
    DisposableEffect(repository, groupId, viewerId, mediaSession) {
        onDispose { deleteCameraScratch(cameraScratch) }
    }
    fun sendStagedAttachment(selection: MirrorMediaSelection, caption: String) {
        if (anonNext || selection.draft.anon || maskHoldsComposer()) {
            sendError = "Return to the original named chat before sending. Your attachment is kept."
            return
        }
        val original = selection.originalRepository ?: return
        if (uploadingImage || !ownsMedia(selection)) return
        // Freeze on the first Send. A retry after an ambiguous local result must
        // not silently change the envelope under the same client ID.
        val frozen = (if (selection.draft.dataUrl.startsWith(app.pulse.core.media.AnuxeveGif.PREFIX) &&
            selection.draft.viewOnce) {
            sendError = "GIFs can’t be sent as view-once photos. Remove and choose the GIF again."
            return
        } else selection).freeze(caption)
        val submitted = checkNotNull(frozen.submitted)
        captionFor = frozen
        uploadingImage = true
        attachmentJob = historyScope.launch {
            try {
                if (!ownsMedia(selection)) return@launch
                // R42 - the journal consume is the consumption receipt: the
                // staged draft row and its outbox successor swap inside ONE
                // transaction (queueAttachmentDraft), so no process death can
                // both keep the selection restorable AND re-queue it.
                original.editAttachmentDraft(submitted.conversationId, submitted.selectionId, submitted.caption,
                    submitted.viewOnce, submitted.revision, selection.sessionKey).getOrThrow()
                original.queueAttachmentDraft(
                    conversationId = submitted.conversationId,
                    selectionId = submitted.selectionId,
                    caption = submitted.caption,
                    viewOnce = submitted.viewOnce,
                    topicId = submitted.topicId,
                    sessionKey = selection.sessionKey,
                    reviewedRevision = submitted.revision,
                ).getOrThrow()
                ensureActive()
                if (ownsMedia(selection) && captionFor?.draft?.selectionId == submitted.selectionId) {
                    selection.draftRevision?.let { composerDraft.clearIfUnchanged(it) }
                    consumeReplySelection(selection.replySelectionToken)
                    captionFor = null; sendError = null
                    val nextId = java.util.UUID.randomUUID().toString()
                    val next = photoBatch?.afterConfirmed(submitted.selectionId, nextId)
                    photoBatch = next
                    if (next != null && !anonNext && !maskHoldsComposer() && selection.draft.topicId == activeTopicId) {
                        // New identifier and fresh draft per photo, retaining the original account,
                        // room and topic. Never propagate captions, view-once, or a consumed quote.
                        val nextDraft = app.pulse.domain.model.AttachmentDraft(
                            selectionId = nextId, conversationId = groupId, kind = "image", dataUrl = "",
                            topicId = submitted.topicId)
                        prepareMedia(next.current, selection.copy(draft = nextDraft, submitted = null, replySelectionToken = null))
                    } else photoBatch = null
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (failure: Exception) {
                if (ownsMedia(selection)) sendError = failure.message ?: "Could not confirm the saved attachment. Retry uses the same operation."
            } finally { if (ownsMedia(selection)) uploadingImage = false }
        }
    }

    // R87 - web chat-room.tsx:3876 - effective wallpaper = the per-conversation
    // theme override (chat.convThemes) ?? the global Appearance default; the
    // optional tint replaces the top glow color (web applyConvTint). The room
    // is always dark (web R54-c) so the dark glow palette is the only one.
    val convThemes by repository.convThemes.collectAsStateWithLifecycle(initialValue = emptyMap<String, ConvTheme>())
    val globalPrefs by repository.pulsePrefs.collectAsStateWithLifecycle(initialValue = WirePulsePrefs(readReceipts = false))
    val roomThemeConnected by repository.observeConnected().collectAsStateWithLifecycle(initialValue = false)
    LaunchedEffect(repository, groupId, viewerId, mediaSession, readingEnabled, windowFocused, roomThemeConnected) {
        if (!readingEnabled || !windowFocused || mediaSession == null || repository.viewerId != viewerId ||
            repository.attachmentSessionKey() != mediaSession) return@LaunchedEffect
        // The account preferences are a bounded projection. Read this exact
        // room on entry/resume/reconnect so its saved wallpaper is not skipped.
        try { repository.refreshConvTheme(groupId) }
        catch (cancelled: CancellationException) { throw cancelled }
        catch (_: Exception) { /* Keep the last confirmed personal theme while offline. */ }
    }
    // Listening does not require a network connection or motion effects. It
    // does require the original, uncovered chat, even in the same window.
    fun ownsRoomSound(): Boolean =
        mediaSession != null && roomActionsLive.get() && readingEnabled && !roomCovered &&
            !nativeReadMenus.value.obscured && visualThemePreview == null &&
            removeEffectReview == null && !maskOpen && (maskConsent?.reveal != true) && !recording && !voiceBusy &&
            repository.viewerId == viewerId && repository.attachmentSessionKey() == mediaSession
    val roomTheme = convThemes[groupId]
    val roomWallpaper = roomTheme?.wallpaper ?: (globalPrefs.wallpaper ?: "none")
    val roomTint = roomTheme?.tint
    // The paid appearance read keeps its signed owner, lease and lifecycle
    // checks. Visual review never enables reading, sending or message replay.
    val paidLook = currentPaidChatLook(repository, viewerId, (readingEnabled || visualThemePreview != null) && !isNotebook)
    val wallpaperPaint = illustratedRoomWash(roomWallpaper, roomTint, BotanicalChrome.accent)
    val comparedWallpaper = visualThemePreview?.choice?.wallpaper ?: (globalPrefs.wallpaper ?: "none")
    val comparedPaint = visualThemePreview?.let {
        illustratedRoomWash(comparedWallpaper, it.choice?.tint, BotanicalChrome.accent)
    }
    val appearance = app.pulse.ui.LocalPulseUiTheme.current
    val warmCanvas = referenceMaterialActive()
    val plainWarmRoom = warmCanvas && roomWallpaper == "none" && roomTint == null && visualThemePreview == null
    val roomHeaderTapDp = 48
    val roomOptionsFocus = androidx.compose.ui.platform.LocalFocusManager.current
    val roomOptionsKeyboard = androidx.compose.ui.platform.LocalSoftwareKeyboardController.current
    val roomBars = WindowInsets.systemBars.union(WindowInsets.displayCutout)

    val backdrop = if (warmCanvas) Modifier.referenceScene(ReferenceScene.Room, nativeRoom = plainWarmRoom) else Modifier.background(MirrorArt.Bg)

    MirrorRoomContentBoundary {
        MirrorRoomViewport(
            Modifier
                .fillMaxSize()
                // R87 - the room canvas is OPAQUE (web art-scene absolute inset-0):
                // without this base the shell tab content and the dock bleed
                // through every surface of the room.
                .then(if (warmCanvas) backdrop else botanicalSurface(appearance, backdrop))
                .then(if (actionFor != null || forwardFor != null || outboxReviewOpen || menuOpen) Modifier.clearAndSetSemantics {} else Modifier)
                .windowInsetsPadding(roomBars.union(WindowInsets.ime))
                .nativePhoneStage(),
            measureTray = trayOpen && !recording && !broadcastLocked,
        ) { editorViewport, roomTrayHeight ->
            // Header: min-h-14, bg #0d0906/70, hairline bottom, px-1.5, gap-0.5
            val strongHeader = app.pulse.ui.LocalPulseHighContrast.current
            val headerTitleStyle = androidx.compose.material3.LocalTextStyle.current.copy(
                fontSize = authoredChromeSp(14f), fontWeight = FontWeight.SemiBold,
                letterSpacing = authoredChromeSp(-0.2f), lineHeight = authoredChromeSp(17f),
            )
            val headerPaintHeight = authoredChromeDp(if (isGroup && isBroadcast) 56f else 48f)
            val headerGap = authoredChromeDp(4f)
            val identityGap = authoredChromeDp(7f)
            val avatarPlate = authoredChromeDp(32f)
            val headerPaint = if (strongHeader) BotanicalChrome.panel else BotanicalChrome.roomHeader
            Column {
                Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                    Box(Modifier.fillMaxWidth().height(headerPaintHeight).background(headerPaint))
                    MirrorChatHeaderLayout(
                    Modifier
                        .fillMaxWidth()
                        .padding(horizontal = authoredChromeDp(6f)),
                    title = headerName,
                    titleStyle = headerTitleStyle,
                    canCall = !isNotebook,
                    paintHeight = headerPaintHeight,
                    itemGap = headerGap,
                    avatarWidth = avatarPlate,
                    avatarGap = identityGap,
                ) { showInlineCalls ->
                    // Back stays visually compact while the roomy hit target is 48dp.
                    Box(
                        Modifier
                            .size(roomHeaderTapDp.dp)
                            .clip(CircleShape)
                            .clickable(role = androidx.compose.ui.semantics.Role.Button, onClick = onBack),
                        contentAlignment = Alignment.Center,
                    ) {
                        MirrorLucideIcon("LChevronLeft", tint = BotanicalChrome.text, modifier = Modifier.size(authoredChromeDp(19f)), description = "Back to chats")
                    }
                    // ONE tap target: 40dp avatar + title + subtitle - room info
                    Row(
                        Modifier
                            .weight(1f)
                            .fillMaxHeight()
                            .clip(RoundedCornerShape(authoredChromeDp(14f)))
                            .clickable(role = androidx.compose.ui.semantics.Role.Button,
                                onClickLabel = "Open chat info", onClick = onRoomInfo)
                            .semantics { contentDescription = if (isGroup) "Open group information for $title" else "Open contact profile for $title" }
                            .padding(vertical = authoredChromeDp(4f)),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(identityGap),
                    ) {
                        MirrorAvatar(
                            name = title,
                            color = color,
                            isGroup = isGroup,
                            groupId = groupId,
                            online = subtitle == "Online",
                            showPresence = !isGroup && subtitle == "Online",
                            sizeDp = 32,
                            cornerDp = 16,
                            opticalChrome = true,
                            // R72 - the stored group/channel photo (DMs carry the
                            // peer's avatar in Conversation.avatar)
                            photo = avatarPath,
                        )
                        Column(Modifier.weight(1f)) {
                            // Keep the channel badge from taking the title’s line width.
                            // Title, channel badge and roster each keep their authored line.
                            Column(verticalArrangement = Arrangement.spacedBy(authoredChromeDp(1f))) {
                                Text(
                                    headerName,
                                    color = BotanicalChrome.text,
                                    style = headerTitleStyle,
                                    softWrap = false,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                                if (isGroup && isBroadcast) {
                                    Row(
                                        Modifier.clip(RoundedCornerShape(50))
                                            .background(MirrorArt.Accent.copy(alpha = 0.15f))
                                            .padding(horizontal = authoredChromeDp(6f), vertical = authoredChromeDp(2f)),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(2f)),
                                    ) {
                                        MirrorLucideIcon("LRadio", tint = MirrorArt.Accent2, modifier = Modifier.size(authoredChromeDp(10f)))
                                        Text(
                                            "Channel",
                                            color = if (strongHeader) BotanicalChrome.text else MirrorArt.Accent2,
                                            fontSize = authoredChromeSp(10f),
                                            lineHeight = authoredChromeSp(12f),
                                            softWrap = false, maxLines = 1,
                                            fontWeight = FontWeight.Bold,
                                        )
                                    }
                                }
                            }
                            val typing=typerLabel.isNotEmpty()&&readConnected&&foreground.isAtLeast(Lifecycle.State.RESUMED)
                            Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(authoredChromeDp(5f))){
                                if(typing)app.pulse.ui.RoomTypingBeats(BotanicalChrome.accent)
                                if (typing || subtitle.isNotBlank()) Text(if(typing)typerLabel else subtitle,
                                    color=if(typing && !strongHeader)BotanicalChrome.accent else BotanicalChrome.muted,
                                    fontSize=authoredChromeSp(11f),lineHeight=authoredChromeSp(14f),softWrap=false,maxLines=1,overflow=TextOverflow.Ellipsis,
                                    fontStyle=if(typing)FontStyle.Italic else FontStyle.Normal)
                            }
                        }
                    }
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        if (showInlineCalls) {
                            MirrorRoomHeaderIcon("LVideo", "Video call", roomHeaderTapDp) { onCall(true) }
                            MirrorRoomHeaderIcon("LPhone", "Voice call", roomHeaderTapDp) { onCall(false) }
                        }
                        MirrorRoomHeaderIcon("LKebab", if (menuOpen) "Close chat options" else "Chat options", roomHeaderTapDp) {
                            if (!menuOpen) {
                                // Modal options own focus; keep the editor draft intact and
                                // let the IME close instead of covering its scroller.
                                roomOptionsFocus.clearFocus()
                                roomOptionsKeyboard?.hide()
                            }
                            menuOpen = !menuOpen
                        }
                    }
                    }
                }
                Box(
                    Modifier
                        .fillMaxWidth()
                        .height(authoredChromeDp(1f))
                        .background(if (strongHeader) BotanicalChrome.border else MirrorArt.Hairline),
                )
            }

            // R69 - the web TopicBar (topic-bar.tsx): Zulip-style chip rail the
            // kebab Topics row toggles. General is the implicit whole-room chip.
            if (isGroup && topicsVisible) {
                MirrorTopicRail(
                    topics = topics,
                    activeTopicId = activeTopicId,
                    onSelect = { topicId -> activeTopicId = topicId },
                    onCreate = { name, icon ->
                        CoroutineScope(Dispatchers.IO).launch {
                            val created = runCatching { repository.createTopic(groupId, name, icon).getOrNull() }.getOrNull()
                            if (created != null) {
                                runCatching { repository.refreshTopics(groupId) }
                                withContext(Dispatchers.Main) { activeTopicId = created.id }
                            }
                        }
                    },
                )
            }

            // List viewport: px-3 pt-3 pb-2. The web paints the wallpaper veil on
            // the scroll container (chat-room.tsx:4538): top + bottom soft glows
            // and a 16px dot grid over the art-scene - the mirror draws the same
            // three layers behind the bubbles.
            Box(Modifier.weight(1f).fillMaxWidth()) {
                LazyColumn(
                    state = listState,
                    modifier = Modifier
                        .fillMaxSize()
                        .drawBehind {
                            val savedGrid = roomWallpaper != "none"
                            if (comparedPaint == null || visualThemePreview == null) {
                                drawMirrorRoomWash(wallpaperPaint, showGrid = savedGrid)
                            } else {
                                drawMirrorRoomThemeComparison(
                                    saved = wallpaperPaint, savedGrid = savedGrid,
                                    preview = comparedPaint, previewGrid = comparedWallpaper != "none",
                                    fraction = visualThemePreview.fraction,
                                )
                            }
                        },
                    contentPadding = androidx.compose.foundation.layout.PaddingValues(
                        start = 12.dp,
                        top = 12.dp,
                        end = 12.dp,
                        bottom = 8.dp,
                    ),
                ) {
                    item(key = "history-control") {
                        if (historyHasMore) {
                            Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                                Row(
                                    Modifier.heightIn(min = 48.dp)
                                        .clip(CircleShape)
                                        .background(BotanicalChrome.field)
                                        .border(1.dp, BotanicalChrome.border, CircleShape)
                                        .clickable(enabled = !loadingHistory, role = Role.Button) { loadEarlierMessages() }
                                        .padding(horizontal = 14.dp, vertical = 8.dp),
                                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                                    verticalAlignment = Alignment.CenterVertically,
                                ) {
                                    if (loadingHistory) {
                                        androidx.compose.material3.CircularProgressIndicator(
                                            modifier = Modifier.size(14.dp), color = BotanicalChrome.accent, strokeWidth = 2.dp,
                                        )
                                    } else {
                                        MirrorLucideIcon("LArrowUpFromLine", tint = BotanicalChrome.accent, modifier = Modifier.size(14.dp))
                                    }
                                    Text(if (loadingHistory) "Loading earlier messages…" else "Load earlier messages",
                                        color = if (loadingHistory) BotanicalChrome.muted else BotanicalChrome.accent,
                                        fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                                }
                            }
                        }
                    }
                    itemsIndexed(entries, key = { _, e ->
                        when (e) {
                            is RoomEntry.DayLabel -> e.key
                            is RoomEntry.Msg -> e.message.id
                            is RoomEntry.UnreadDivider -> e.key
                        }
                    }) { _, entry ->
                        when (entry) {
                            is RoomEntry.UnreadDivider -> {
                                // R77 - web 4636-4650 parity: hairline-accent rules
                                // either side of a small accent pill, my-3, aria separator.
                                Row(
                                    Modifier
                                        .fillMaxWidth()
                                        .padding(horizontal = 4.dp, vertical = 12.dp),
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                                ) {
                                    Box(Modifier.weight(1f).height(1.dp).background(MirrorArt.Accent.copy(alpha = 0.45f)))
                                    Box(
                                        Modifier
                                            .clip(CircleShape)
                                            .background(MirrorArt.Accent.copy(alpha = 0.15f))
                                            .padding(horizontal = 8.dp, vertical = 2.dp),
                                    ) {
                                        Text(
                                            "UNREAD",
                                            color = MirrorArt.Accent2,
                                            fontSize = 10.sp,
                                            fontWeight = FontWeight.Bold,
                                            letterSpacing = 1.6.sp,
                                        )
                                    }
                                    Box(Modifier.weight(1f).height(1.dp).background(MirrorArt.Accent.copy(alpha = 0.45f)))
                                }
                            }
                            is RoomEntry.DayLabel -> {
                                // day chip: my-3 centered, 11px medium tracking-wide faint
                                Box(Modifier.fillMaxWidth().padding(vertical = 12.dp), contentAlignment = Alignment.Center) {
                                    Text(
                                        entry.label,
                                        color = if (plainWarmRoom) ReferenceRoomInk.caption else MirrorArt.Faint,
                                        fontSize = 11.sp,
                                        fontWeight = FontWeight.Medium,
                                        letterSpacing = 0.3.sp,
                                    )
                                }
                            }
                            is RoomEntry.Msg -> {
                                val stack = photoStacks[entry.message.id]
                                if (stack != null) {
                                    if (stack.first().id == entry.message.id) {
                                        MirrorRoomPhotoStack(
                                            photos = stack, nativeMaterial = plainWarmRoom,
                                            mine = entry.message.isOutgoingFor(viewerId),
                                            senderAvatar = members.firstOrNull { it.id == entry.message.authorId }?.avatar,
                                            showSender = isGroup && (authorEdges[entry.message.id]?.first ?: true),
                                            referenceRail = isGroup && !entry.message.isOutgoingFor(viewerId),
                                            atClusterTail = authorEdges[stack.last().id]?.last ?: true,
                                            deliveryCue = stack.asReversed().firstNotNullOfOrNull { photo ->
                                                deliveryMotion.forMessage(photo.id)
                                            }.takeUnless { visualThemePreview != null },
                                            receipt = if (!demoRoom && !isNotebook && entry.message.isOutgoingFor(viewerId)) {
                                                val seen = globalPrefs.readReceipts == true && stack.all { photo ->
                                                    val confirmed = app.pulse.domain.sync.confirmedReaders(members, viewerId,
                                                        MirrorRoomEpoch(photo.createdAt), photo.readByMembershipIds)
                                                    confirmed.isNotEmpty() && (!isGroup || confirmed.size == members.count { it.id != viewerId })
                                                }
                                                if (seen) MirrorReceipt.Seen else MirrorReceipt.Sent
                                            } else null,
                                        ) {
                                            expandedPhotoIds = expandedPhotoIds + stack.map { it.id }
                                        }
                                    }
                                    return@itemsIndexed
                                }
                                val mine = entry.message.isOutgoingFor(viewerId)
                                val edge = authorEdges[entry.message.id] ?: ReferenceAuthorEdge(first = true, last = true)
                                val readers = if (mine && !demoRoom && !isNotebook && globalPrefs.readReceipts == true) {
                                    app.pulse.domain.sync.confirmedReaders(members, viewerId,
                                        MirrorRoomEpoch(entry.message.createdAt), entry.message.readByMembershipIds)
                                } else emptyList()
                                val receipt = if (mine && !entry.message.isDeleted && !entry.message.hasUnrevealedMask) {
                                    mirrorReceiptFor(
                                        hasLocalId = entry.message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX),
                                        localEntry = roomOutbox[entry.message.id] != null,
                                        rejected = roomOutbox[entry.message.id]?.rejected == true,
                                        hasServerId = entry.message.id.isNotBlank() && !demoRoom && !isNotebook,
                                        exactSeen = readers.isNotEmpty(),
                                    )
                                } else null
                                // R76 - the jump flash ring (web flashHighlight): an amber
                                // border drawn OVER the row bounds - zero layout shift.
                                val flashing = visualThemePreview == null &&
                                    (jumpFlashId == entry.message.id || quoteFlashId == entry.message.id)
                                Column(
                                    Modifier
                                        .fillMaxWidth()
                                        .then(
                                            if (flashing) {
                                                Modifier
                                                    .background(Color(0x1AF59E0B), RoundedCornerShape(16.dp))
                                                    .border(1.5.dp, Color(0x8CF59E0B), RoundedCornerShape(16.dp))
                                            } else {
                                                Modifier
                                            },
                                        ),
                                ) {
                                val openedAlbum = expandedAlbumStarts[entry.message.id]
                                if (openedAlbum != null && quoteFlashId == null && !jumpActive) {
                                    MirrorExpandedAlbumControl(openedAlbum.size, mine, isGroup) {
                                        expandedPhotoIds = expandedPhotoIds - openedAlbum.map(Message::id).toSet()
                                    }
                                }
                                MirrorBubbleRow(
                                    message = entry.message,
                                    mine = mine,
                                    paidLook = paidLook, nativeMaterial = plainWarmRoom,
                                    head = edge.first,
                                    tail = edge.last,
                                    receipt = receipt,
                                    isGroup = isGroup,
                                    privateConversationId = groupId.takeUnless { isGroup || isNotebook },
                                    viewerId = viewerId,
                                    viewerName = viewerName,
                                    memberNames = memberNames,
                                    seenLabel = if (isGroup && readers.isNotEmpty() && readers.size < members.count { it.id != viewerId })
                                        "Read by ${readers.size}" else "Seen",
                                    confirmationScope = motionKey.takeIf { roomMotionActive },
                                    visualReview = visualThemePreview != null,
                                    soundPlaybackAllowed = { ownsRoomSound() },
                                    ownDeleteCue = ownDeletion.cue?.takeIf { visualThemePreview == null && it.id==entry.message.id },
                                    deliveryCue = deliveryMotion.forMessage(entry.message.id).takeIf {
                                        visualThemePreview == null && entry.message.allowsOrdinaryRoomMotion()
                                    },
                                    verificationBadge = members.firstOrNull { it.id == entry.message.authorId }?.verificationBadge,
                                    senderAvatar = members.firstOrNull { it.id == entry.message.authorId }?.avatar,
                                    maskAuthorName = maskAttribution.author(entry.message),
                                    maskQuoteAuthorName = maskAttribution.quoteAuthor(entry.message),
                                    onOpenMenu = { actionFor = entry.message },
                                    onViewOnce = { openViewOnce(entry.message) },
                                    onOpenPhoto = { ordinaryPhoto = entry.message },
                                    replyCount = signedThreadCounts[entry.message.id]
                                        ?: if ((cachedThreadCounts[entry.message.id] ?: 0) > 0) -1 else 0,
                                    onOpenRetainedThread = if (entry.message.isDeleted && entry.message.threadRootId == null &&
                                        (signedThreadCounts[entry.message.id] ?: 0) > 0) {
                                        { retainedThreadFor = entry.message.id }
                                    } else null,
                                    onOpenThread = if (entry.message.threadRootId == null && !entry.message.isDeleted &&
                                        !entry.message.hasUnrevealedMask) {
                                        { threadJumpId = null; threadFor = entry.message }
                                    } else null,
                                    onOpenQuote = if (entry.message.canOpenMirrorQuote()) {
                                        { openReviewedRoomQuote(entry.message) }
                                    } else null,
                                    onVote = { option -> updatePoll(entry.message, option, maskHoldsComposer()) },
                                    onClosePoll = if (entry.message.authorId == viewerId) {
                                        { updatePoll(entry.message, null, maskHoldsComposer()) }
                                    } else null,
                                    onToggleReaction = { messageId, emoji ->
                                        if (messageId == entry.message.id) toggleReaction(entry.message, emoji, maskHoldsComposer())
                                    },
                                    // R74 - swipe-to-reply + effect origin registration
                                    onReply = { selectReviewedReply(entry.message) },
                                    replyGestureScope = replyGestureScope,
                                    registerRect = { rect -> roomEffects.position(entry.message.id, rect) },
                                    repository = repository,
                                    onRematch = {
                                        CoroutineScope(Dispatchers.IO).launch {
                                            runCatching { repository.refreshMessages(groupId, activeTopicId) }
                                        }
                                    },
                                )
                                }
                            }
                        }
                    }
                    if (typers.isNotEmpty()) {
                        item(key = "room-typing-bubble") {
                            Row(
                                Modifier.padding(top = 6.dp),
                                verticalAlignment = Alignment.Bottom,
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                val typerName = typers.first()
                                val typerColor = members.firstOrNull { it.name == typerName }?.color
                                MirrorAvatar(
                                    name = typerName,
                                    color = typerColor,
                                    isGroup = false,
                                    groupId = "",
                                    online = false,
                                    showPresence = false,
                                    sizeDp = 24,
                                    cornerDp = 12,
                                )
                                Box(
                                    Modifier
                                        .clip(RoundedCornerShape(18.dp))
                                        .background(MirrorArt.BubbleIn)
                                        .padding(horizontal = 12.dp, vertical = 10.dp),
                                ) {
                                    app.pulse.ui.RoomTypingBeats(BotanicalChrome.accent)
                                }
                            }
                        }
                    }
                }
                if (trayOpen && !recording && !broadcastLocked) {
                    Box(Modifier.matchParentSize().pointerInput(Unit) {
                        detectTapGestures { trayOpen = false; trayEffectsOpen = false }
                    })
                }
            }

            // R73 - composer chips stack (web AnimatePresence bars above the
            // composer): offline pill, slow-mode countdown, scheduled chip, topic
            // filing pill, reply bar, edit bar. One expand/fade for the stack.
            val maskCue = if (windowFocused && (!maskOpen || maskSessions == null)) drawableMaskCue() else null
            val visibleMaskNotice = maskNotice?.takeIf { windowFocused && foreground.isAtLeast(Lifecycle.State.RESUMED) &&
                ownsMaskContext() && !maskBusy && !maskUnconfirmed }
            val chipsVisible = maskCue != null || visibleMaskNotice != null || pendingOutbox > 0 || rejectedOutbox > 0 || slowModeSecondsLeft > 0 ||
                scheduledCount > 0 || activeTopicId != null || replySelection != null ||
                editing != null || pendingEffect != null || sendError != null || maskSessions != null || knownActiveMask || !treatmentLoaded || treatmentBusy
            AnimatedVisibility(
                visible = chipsVisible && !broadcastLocked,
                enter = if (stillRoom) androidx.compose.animation.EnterTransition.None
                    else expandVertically(MirrorMotion.snappy()) + fadeIn(),
                exit = if (stillRoom) androidx.compose.animation.ExitTransition.None
                    else androidx.compose.animation.shrinkVertically() + androidx.compose.animation.fadeOut(),
            ) {
                Column(Modifier.padding(horizontal = 12.dp)) {
                    if (maskSessions != null || knownActiveMask || maskCue != null || visibleMaskNotice != null) {
                        MirrorComposerBar(
                            glyph = "LVenetianMask",
                            tint = MirrorArt.Accent2,
                            text = when {
                                maskBusy -> "Confirming your mask…"
                                knownActiveMask && currentMask() == null -> "Mask was active · Refresh to confirm. Your draft is kept."
                                maskUnconfirmed || maskStart != null -> "Mask state needs confirmation"
                                visibleMaskNotice != null -> visibleMaskNotice.message
                                currentMask() != null && (!maskTransportAvailable || isBroadcast || !maskAudienceEligible) -> "End your mask to send under your name"
                                currentMask() != null -> "Sending as ${currentMask()?.presentation?.alias}"
                                maskCue?.sealed == false -> "Mask ended without revealing"
                                else -> "Mask Mode"
                            },
                            onClick = when {
                                maskBusy -> null
                                maskSessions != null -> ({ maskOpen = true })
                                knownActiveMask -> ({ refreshMasks() })
                                else -> null
                            },
                            leading = { MaskSealArtwork(currentMask() != null, maskCue, MirrorArt.Accent2) },
                            expandedText = true,
                        )
                    }
                    if (pendingOutbox + rejectedOutbox > 0) {
                        MirrorComposerBar(
                            glyph = if (rejectedOutbox > 0) "LTriangleAlert" else "LClock",
                            tint = if (rejectedOutbox > 0) BotanicalChrome.accent else BotanicalChrome.muted,
                            title = mirrorQueueStatusLabel(pendingOutbox, rejectedOutbox),
                            text = "Outbox for this chat",
                            onClick = {
                                if (mediaSession != null && readingEnabled && roomActionsLive.get() &&
                                    repository.attachmentSessionKey() == mediaSession && repository.viewerId == viewerId) {
                                    outboxReviewOpen = true
                                }
                            },
                            expandedText = true,
                        )
                    }
                    if (slowModeSecondsLeft > 0) {
                        MirrorComposerBar(
                            glyph = "LTimer",
                            tint = MirrorArt.Accent2,
                            text = "Slow mode on - next message in ${slowModeSecondsLeft}s",
                        )
                    }
                    if (scheduledCount > 0) {
                        MirrorComposerBar(
                            glyph = "LCalendarClock",
                            tint = MirrorArt.Dim,
                            text = "next - $scheduledCount pending - tap to manage",
                            onClick = { scheduledOpen = true },
                        )
                    }
                    if (activeTopicId != null) {
                        val topicName = topics.firstOrNull { it.id == activeTopicId }?.name ?: "topic"
                        MirrorComposerBar(
                            glyph = "LMessagesSquare",
                            tint = MirrorArt.Accent2,
                            text = "Filing to #$topicName",
                            onCancel = { activeTopicId = null },
                        )
                    }
                    // R74 - incognito armed chip (web L5010-5031): pulsing mask,
                    // "next message hides your name", X disarms.
                    if (anonNext && isGroup) {
                        MirrorComposerBar(
                            glyph = "LVenetianMask",
                            tint = MirrorArt.Accent2,
                            text = "Incognito on - next message hides your name",
                            onCancel = { anonNext = false },
                        )
                    }
                    // R74 - armed effect chip (web toast L5213 + the armed state):
                    // the next send carries payload {effect}.
                    treatmentError?.let { problem ->
                        Text(problem, color = BotanicalChrome.text, fontSize = 12.sp)
                        androidx.compose.material3.TextButton(enabled = !treatmentBusy, onClick = { treatmentReload += 1 }) {
                            Text("Check saved choice")
                        }
                    }
                    if (treatmentBusy) Text("Saving your effect choice…", color = BotanicalChrome.muted, fontSize = 12.sp)
                    pendingEffect?.takeIf { treatmentLoaded }?.let { armed ->
                        if (needsTreatmentReview) {
                            val treatmentName = armed.interactiveTitle ?: armed.wire
                            Text(if (draftValue.text.isBlank()) "Saved choice · $treatmentName" else "Draft treatment · $treatmentName",
                                color = BotanicalChrome.text, fontSize = 12.sp)
                            Text("Choose how to send this draft. Nothing here has been sent.", color = BotanicalChrome.muted, fontSize = 12.sp)
                            androidx.compose.material3.TextButton(enabled = !treatmentBusy, onClick = { prepareTreatment(armed) }) {
                                Text("Resume ${armed.interactiveTitle ?: "effect"}")
                            }
                            androidx.compose.material3.TextButton(enabled = !treatmentBusy, onClick = { removeEffectReview = armed }) {
                                Text("Review plain text")
                            }
                        } else MirrorComposerBar(
                            glyph = "LSparkles",
                            tint = MirrorArt.Accent2,
                            text = when (armed) {
                                MirrorMessageEffect.EMOJI_BURST -> "Reaction object"
                                MirrorMessageEffect.WHISPERLINE -> "Whisperline · next message"
                                MirrorMessageEffect.MAGIC -> "Magic Gesture · next message"
                                MirrorMessageEffect.SOUNDWORD -> "SoundWord · next message"
                                MirrorMessageEffect.EXPLOSIVE -> "Explosive letters · next message"
                                else -> "${armed.wire} effect armed - type a message and send"
                            },
                            onCancel = {
                                if (armed.interactiveTitle != null && draftValue.text.isNotBlank()) removeEffectReview = armed
                                else prepareTreatment(null)
                            },
                        )
                        if (armed.interactiveTitle != null && armed != MirrorMessageEffect.SOUNDWORD && treatmentScope != null &&
                            (armed != MirrorMessageEffect.WHISPERLINE || (!isGroup && !isNotebook)) &&
                            ownsRoomSound() && !trayOpen && removeEffectReview == null && foreground.isAtLeast(Lifecycle.State.RESUMED) &&
                            savedTreatment?.effect == armed.wire && draftValue.text.isNotBlank() &&
                            !needsTreatmentReview && !treatmentBusy && !sending && !broadcastLocked &&
                            !recording && !voiceBusy && !maskHoldsComposer() && !anonNext && editing == null &&
                            pendingPhoto == null && pendingDocument == null && captionFor == null) {
                            val exact = draftValue.text.trim()
                            val revision = composerDraft.revision
                            val token = repository.captureDraftToken(groupId)
                            val choice = savedTreatment
                            if (token != null && exact.length <= 2000) androidx.compose.runtime.key(choice, token, revision) {
                                MirrorDraftTryout(armed, exact) {
                                    ownsRoomSound() && ownsTreatment(treatmentScope) && !sending && !treatmentBusy && treatmentLoaded &&
                                        !needsTreatmentReview && pendingEffect == armed && savedTreatment == choice &&
                                        composerDraft.revision == revision && repository.captureDraftToken(groupId) == token &&
                                        !recording && !voiceBusy && !maskHoldsComposer() && !anonNext && editing == null &&
                                        pendingPhoto == null && pendingDocument == null && captionFor == null
                                }
                            }
                        }
                        if (armed == MirrorMessageEffect.SOUNDWORD && treatmentScope != null &&
                            savedTreatment?.effect == armed.wire && draftValue.text.isNotBlank() &&
                            !needsTreatmentReview && !treatmentBusy && !sending && !broadcastLocked &&
                            !recording && !voiceBusy && !maskHoldsComposer() && !anonNext && editing == null &&
                            pendingPhoto == null && pendingDocument == null && captionFor == null) {
                            val exact = draftValue.text.trim()
                            val revision = composerDraft.revision
                            val token = repository.captureDraftToken(groupId)
                            val choice = savedTreatment
                            if (token != null) androidx.compose.runtime.key(choice, token, revision) {
                                app.pulse.ui.media.SoundWordMessage(exact, BotanicalChrome.muted, null,
                                    allowWordTones = false, draftPreview = true, playbackAllowed = {
                                        ownsRoomSound() && ownsTreatment(treatmentScope) &&
                                            !sending && !treatmentBusy && treatmentLoaded &&
                                            !needsTreatmentReview && pendingEffect == armed && savedTreatment == choice &&
                                            composerDraft.revision == revision && repository.captureDraftToken(groupId) == token &&
                                            !recording && !voiceBusy && !maskHoldsComposer() && !anonNext && editing == null
                                    })
                            }
                        }
                    }
                    replySelection?.let { selection ->
                        val target = selection.message
                        MirrorComposerBar(
                            glyph = "LCornerDownRight",
                            tint = MirrorArt.Accent2,
                            title = "Replying to ${target.displayAuthorName}",
                            text = (target.interactionPreview ?: target.body).replace(Regex("\\s+"), " ").take(72),
                            cancelLabel = "Cancel reply",
                            onCancel = { consumeReplySelection(selection.token) },

                        )
                    }
                    editing?.let { target ->
                        MirrorComposerBar(
                            glyph = "LPencilLine",
                            tint = MirrorArt.Accent2,
                            title = "Editing message",
                            text = target.body.replace(Regex("\\s+"), " ").take(72),
                            cancelLabel = "Cancel edit",
                            onCancel = {
                                finishEditing()
                            },
                        )
                    }
                    sendError?.let { message ->
                        app.pulse.ui.PulseRecoveryNotice(message, "Dismiss", { sendError = null },
                            Modifier.padding(horizontal = 8.dp, vertical = 3.dp), pinnedDark = true)
                    }
                    if (!voiceBusy && !recording && recordFileRef.value != null && recordedDurationMs > 0L) {
                        val shape = RoundedCornerShape(14.dp)
                        Column(
                            Modifier.fillMaxWidth()
                                .padding(horizontal = 8.dp, vertical = 4.dp)
                                .background(BotanicalChrome.field, shape)
                                .border(1.dp, BotanicalChrome.border, shape)
                                .padding(horizontal = 8.dp, vertical = 4.dp),
                        ) {
                            Text("Voice note kept", color = BotanicalChrome.text, fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(horizontal = 6.dp, vertical = 4.dp))
                            Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                                androidx.compose.material3.TextButton(
                                    onClick = { sendRecording() },
                                    modifier = Modifier.weight(1f).heightIn(min = 48.dp),
                                ) { Text("Send voice note", color = BotanicalChrome.accent) }
                                androidx.compose.material3.TextButton(
                                    onClick = { cancelRecording(); sendError = null },
                                    modifier = Modifier.weight(1f).heightIn(min = 48.dp),
                                ) { Text("Discard voice note", color = MirrorArt.Red) }
                            }
                        }
                    }
                }
            }

            // F-MS-29 quick phrases rail: glass chips ABOVE the composer; tap
            // INSERTS into the draft; the 28dp pencil opens the manage sheet.
            // R72: hidden while broadcast-locked (web hides phrases for viewers).
            if (phrases.isNotEmpty() && !broadcastLocked) {
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(start = 12.dp, end = 12.dp, bottom = 8.dp),
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    for (phrase in phrases) {
                        Box(
                            Modifier
                                .widthIn(max = 220.dp)
                                .clip(CircleShape)
                                .background(MirrorArt.White7)
                                .border(1.dp, MirrorArt.Hairline, CircleShape)
                                .clickable {
                                    val base = draftValue.text
                                    draftValue = TextFieldValue(
                                        if (base.isBlank()) phrase.text else "$base ${phrase.text}",
                                        selection = androidx.compose.ui.text.TextRange(
                                            (if (base.isBlank()) phrase.text else "$base ${phrase.text}").length,
                                        ),
                                    )
                                }
                                .padding(horizontal = 12.dp, vertical = 6.dp),
                        ) {
                            Text(
                                phrase.text,
                                color = MirrorArt.TextSoft,
                                fontSize = 11.5.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }
                    Box(
                        Modifier
                            .size(28.dp)
                            .clip(CircleShape)
                            .background(MirrorArt.White7)
                            .border(1.dp, MirrorArt.Hairline, CircleShape)
                            .clickable { phraseManagerOpen = true },
                        contentAlignment = Alignment.Center,
                    ) {
                        MirrorPhosphorIcon("PEdit", tint = MirrorArt.Dim, modifier = Modifier.size(14.dp))
                    }
                }
            }

            // R54-c/R73 composer row: ONE art-input-pill (paperclip / Type here /
            // camera) with the 44dp dark-glass art-fab OUTSIDE on the right.
            // R72: broadcast channels swap it for the locked pill (web 5230:
            // glass-deep rounded-2xl Lock + "Only admins can post").
            // R73: voice recording swaps the pill for the recorder UI (web
            // in-pill recording view, chat-room.tsx:5460-5518); the mention
            // autocomplete floats above the pill.
            // R73 - @mention autocomplete (web L2923-2961): the token after the
            // caret's last @ matched against the room roster, top-5.
            val mentionSuggestion = run {
                val text = draftValue.text
                val caret = draftValue.selection.end.coerceIn(0, text.length)
                val before = text.substring(0, caret)
                val at = before.lastIndexOf('@')
                val token = if (at >= 0) before.substring(at + 1) else ""
                if (at >= 0 && token.length in 1..16 && !token.contains(' ')) {
                    memberNames.filter { it.contains(token, ignoreCase = true) && it != viewerName }.take(5)
                } else {
                    emptyList()
                }
            }
            val composerFocusColor = BotanicalChrome.composerFocus
            val composerFocus = androidx.compose.ui.platform.LocalFocusManager.current
            val keyboard = androidx.compose.ui.platform.LocalSoftwareKeyboardController.current
            fun insertMention(name: String) {
                val text = draftValue.text
                val caret = draftValue.selection.end.coerceIn(0, text.length)
                val before = text.substring(0, caret)
                val at = before.lastIndexOf('@')
                if (at < 0) return
                val newText = (before.substring(0, at) + "@$name ") + text.substring(caret)
                val newCaret = at + name.length + 2
                draftValue = TextFieldValue(newText, selection = androidx.compose.ui.text.TextRange(newCaret))
            }
            // R74 - the slash palette (web SlashPalette): anchored above the
            // composer whenever the draft starts with '/', fuzzy filtered.
            if (!trayOpen && editing == null && !maskHoldsComposer() && !anonNext && pendingEffect == null &&
                treatmentLoaded && !treatmentBusy && !needsTreatmentReview && draftValue.text.startsWith("/")) {
                MirrorSlashPalette(
                    query = draftValue.text,
                    onPick = { cmd -> runSlashCommand(cmd) },
                )
            }
            if (trayOpen && !recording && !broadcastLocked) {
                val trayShape = RoundedCornerShape(20.dp)
                val stronger = app.pulse.ui.LocalPulseHighContrast.current
                Column(
                    Modifier.fillMaxWidth().padding(start = 12.dp, end = 12.dp, bottom = 4.dp)
                        .heightIn(max = roomTrayHeight).clip(trayShape)
                        .background(if (stronger) BotanicalChrome.panel else BotanicalChrome.sheet)
                        .then(if (stronger) Modifier.border(1.dp, BotanicalChrome.border, trayShape) else Modifier)
                        .semantics { paneTitle = "Message tools" }.padding(horizontal = 9.dp),
                ) {
                    Row(Modifier.fillMaxWidth().padding(start = 5.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text("Attachments", color = BotanicalChrome.text, fontSize = 17.sp, lineHeight = 21.sp,
                            fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f).semantics { heading() })
                        MirrorRoomHeaderIcon("LX", "Close attachments", targetDp = 48) { trayOpen = false; trayEffectsOpen = false }
                    }
                    MirrorTrayBody(Modifier.weight(1f, fill = false)) {
                    MirrorTrayGroup(
                        "Create",
                        listOf(
                            MirrorTrayTileSpec("LCamera", "Camera", "Take a photo and review before sending", TrayToneViolet) {
                                trayOpen = false
                                startCamera()
                            },
                            MirrorTrayTileSpec("LImage", "Photos", "Choose a photo from your device", TrayToneSky) {
                                trayOpen = false
                                newMediaSelection("image")?.let { selection ->
                                    pendingPhoto = selection
                                    try { pickImage.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) }
                                    catch (_: Exception) { pendingPhoto = null; sendError = "Photo picker is unavailable." }
                                }
                            },
                            MirrorTrayTileSpec("LMic","Audio file","Choose an MP3, M4A or WAV",TrayToneAmber){
                                trayOpen=false;chooseAudio()
                            },
                            MirrorTrayTileSpec("LFileText", "Document", "Share a PDF, TXT, CSV or ZIP", TrayToneOrange) {
                                trayOpen = false
                                newMediaSelection("file")?.let { selection ->
                                    pendingDocument = selection
                                    try { pickDocument.launch(app.pulse.core.media.PulseMedia.DOCUMENT_MIME_ARRAY) }
                                    catch (_: Exception) { pendingDocument = null; sendError = "Document picker is unavailable." }
                                }
                            },
                            MirrorTrayTileSpec("LMessageSquarePlus", "Quick phrase", "Save lines you send often", TrayToneSky) {
                                trayOpen = false
                                phraseManagerOpen = true
                            },
                            MirrorTrayTileSpec("LVote", "Poll", "Live votes in this chat", TrayToneViolet) {
                                trayOpen = false
                                openPoll()
                            },
                            MirrorTrayTileSpec("LCalendarClock", "Schedule", "Send this message later", TrayToneOrange) {
                                trayOpen = false
                                openSchedule()
                            },
                            MirrorTrayTileSpec("LPresentation", "Whiteboard", "Sketch together on one canvas", TrayToneAmber) {
                                trayOpen = false
                                whiteboardOpen = true
                            },
                            MirrorTrayTileSpec("LGift", "Red packet", "Wrap coins as a gift", TrayToneRose) {
                                trayOpen = false
                                redPacketOpen = true
                            },
                        ),
                    )
                    Spacer(Modifier.height(12.dp))
                    MirrorTrayGroup(
                        "Gather",
                        listOf(
                            MirrorTrayTileSpec("LCalendarDays", "Events", "Plan meetups with RSVP", TrayToneAmber) {
                                trayOpen = false
                                eventsOpen = true
                            },
                            MirrorTrayTileSpec("LPodcast", "Stage", "Live audio stage for the room", TrayToneOrange, enabled = !isNotebook) {
                                trayOpen = false
                                onOpenLiveRoom(app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.STAGE)
                            },
                            MirrorTrayTileSpec("LMap", "Space", "Hang out in a spatial room", TrayToneAmber, enabled = !isNotebook) {
                                trayOpen = false
                                onOpenLiveRoom(app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.SPACE)
                            },
                            MirrorTrayTileSpec("LGamepad2", "Game", "Start tic-tac-toe here", TrayToneViolet, enabled = !isNotebook) {
                                trayOpen = false
                                startTicTacToe()
                            },
                            MirrorTrayTileSpec(
                                "LTrophy",
                                "Tournament",
                                "Casual room season and standings",
                                TrayToneRose,
                                enabled = isGroup,
                            ) {
                                trayOpen = false
                                tournamentOpen = true
                            },
                        ),
                    )
                    Spacer(Modifier.height(12.dp))
                    MirrorTrayGroup(
                        "Organise",
                        buildList {
                            add(
                                MirrorTrayTileSpec("LSquareKanban", "Kanban", "Group tasks on a board", TrayToneOrange) {
                                    trayOpen = false
                                    kanbanOpen = true
                                },
                            )
                            // web groupOnly filter (chat-room.tsx:2828): Topic hides in DMs
                            if (isGroup) {
                                add(
                                    MirrorTrayTileSpec("LMessagesSquare", "Topic", "File the chat under a topic", TrayToneAmber) {
                                        trayOpen = false
                                        topicsVisible = !topicsVisible
                                    },
                                )
                            }
                        },
                    )
                    Spacer(Modifier.height(12.dp))
                    MirrorTrayGroup(
                        "Express",
                        buildList {
                            add(MirrorTrayTileSpec("LSmile", "Emoji", "Open the emoji picker", TrayToneAmber,
                                enabled = editing == null && !sending && !maskHoldsComposer()) { trayOpen = false; emojiPickerOpen = true })
                            add(MirrorTrayTileSpec("LImage", "GIF from device", "Choose an animated image", TrayToneSky,
                                enabled = editing == null && !sending && !maskHoldsComposer()) { trayOpen = false; chooseGif() })
                            add(
                                MirrorTrayTileSpec("LMic", "Voice note", "Hold-free recording with a live timer", TrayToneAmber,
                                    enabled = voiceDraftAllowed() && slowModeSecondsLeft == 0 && !sending && !voiceBusy) {
                                    requestVoiceNote()
                                },
                            )
                            add(
                                MirrorTrayTileSpec("LSticker", "Sticker", "Send a stamp from the packs", TrayToneAmber) {
                                    trayOpen = false
                                    openStamps()
                                },
                            )
                            if (!isGroup && !isNotebook && !app.pulse.android.OfflineDemoMode.enabled) add(
                                MirrorTrayTileSpec("LMessageCircle", "Whisperline", "A note for this private chat", TrayToneViolet) {
                                    prepareTreatment(MirrorMessageEffect.WHISPERLINE) {
                                        trayOpen = false; trayEffectsOpen = false
                                    }
                                },
                            )
                            add(
                                MirrorTrayTileSpec("LSparkles",
                                    if (app.pulse.android.OfflineDemoMode.enabled) "Local effects" else "Effects",
                                    if (app.pulse.android.OfflineDemoMode.enabled) "Try a local note. Nothing is sent."
                                    else "SoundWord, Magic Gesture, explosive letters and more", TrayToneViolet) {
                                    trayEffectsOpen = !trayEffectsOpen
                                },
                            )
                            add(
                                MirrorTrayTileSpec("LDices", "Commands", "Every slash command", TrayToneOrange) {
                                    trayOpen = false
                                    if (draftValue.text.isEmpty() && editing == null && !maskHoldsComposer() &&
                                        !anonNext && pendingEffect == null && treatmentLoaded && !treatmentBusy && !needsTreatmentReview
                                    ) draftValue = TextFieldValue("/", TextRange(1)) else slashHelpOpen = true
                                },
                            )
                            add(
                                MirrorTrayTileSpec("LLocation", "Location", "Drop a live map pin", TrayToneOrange) {
                                    trayOpen = false
                                    beginLocationReview()
                                },
                            )
                            // Native groups require a real server-issued persona. Never set the
                            // legacy anon flag (or silently turn it into a named effect).
                            if (maskCandidate && maskSessions != null) {
                                add(MirrorTrayTileSpec("LVenetianMask", "Mask Mode",
                                    "Choose a mask for this circle", TrayToneAmber) {
                                    trayOpen = false
                                    maskOpen = true
                                })
                            } else if (isGroup && !groupId.startsWith("g_")) {
                                add(
                                    MirrorTrayTileSpec(
                                        "LVenetianMask",
                                        "Incognito",
                                        if (anonNext) "Armed - next send is anonymous" else "Next send hides your name",
                                        if (anonNext) TrayToneAmber else TrayToneZinc,
                                    ) {
                                        anonNext = !anonNext
                                        if (anonNext) trayOpen = false
                                    },
                                )
                            }
                        },
                    )
                    if (trayEffectsOpen && app.pulse.android.OfflineDemoMode.enabled) {
                        app.pulse.android.OfflineDemoMode.LocalEffects { trayEffectsOpen = false }
                    } else if (trayEffectsOpen) {
                        val effects = MirrorMessageEffect.entries.filterNot {
                            it == MirrorMessageEffect.EMOJI_BURST || it == MirrorMessageEffect.WHISPERLINE
                        }
                        MirrorTrayGroup("Message effects", effects.map { effect ->
                            val sound = effect == MirrorMessageEffect.SOUNDWORD
                            MirrorTrayTileSpec(if (sound) "LMusic" else "LSparkles", when (effect) {
                                MirrorMessageEffect.SOUNDWORD -> "SoundWord"
                                MirrorMessageEffect.EXPLOSIVE -> "Explosive letters"
                                MirrorMessageEffect.MAGIC -> "Magic Gesture"
                                else -> effect.wire.replaceFirstChar { it.uppercase() }
                            }, when (effect) {
                                MirrorMessageEffect.SOUNDWORD -> "Hear matching sounds · try sea or rain"
                                MirrorMessageEffect.EXPLOSIVE -> "They can drag the letters back together"
                                MirrorMessageEffect.MAGIC -> "They swipe, shake, blow, or tap to reveal"
                                else -> "Apply to the next message"
                            }, TrayToneViolet) {
                                prepareTreatment(effect) { trayOpen = false; trayEffectsOpen = false }
                            }
                        })
                        app.pulse.ui.media.ExplosiveEmojiPicker(BotanicalChrome.text, !sending) { emoji ->
                            sendReactionObject(emoji, "emoji_pop")
                        }
                        Text("Reaction objects", color = BotanicalChrome.text, fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold, modifier = Modifier.semantics { heading() })
                        ReactionObject.entries.chunked(2).forEach { objects ->
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                objects.forEach { reaction ->
                                    Column(
                                        Modifier.weight(1f).clip(RoundedCornerShape(12.dp))
                                            .clickable(enabled = !sending, role = Role.Button, onClickLabel = "Send ${reaction.title}") {
                                                sendReactionObject(reaction.title)
                                            }
                                            .padding(bottom = 6.dp),
                                        horizontalAlignment = Alignment.CenterHorizontally,
                                    ) {
                                        ReactionObjectPoster(reaction, Modifier.size(62.dp))
                                        Text(reaction.title, color = BotanicalChrome.text, fontSize = 12.sp)
                                    }
                                }
                                if (objects.size == 1) Spacer(Modifier.weight(1f))
                            }
                        }
                    }
                    } // scrollable attachment groups
                }
            }
            if (broadcastLocked) {
                if (maskCandidate && (currentMask() != null || maskStart != null || maskUnconfirmed)) {
                    MirrorComposerBar(
                        glyph = "LVenetianMask",
                        tint = MirrorArt.Accent2,
                        text = if (maskBusy) "Confirming your mask…" else if (maskSessions != null) "Manage existing mask" else "Refresh mask state",
                        onClick = if (maskBusy) null else ({
                            if (maskSessions != null) maskOpen = true else refreshMasks()
                        }),
                        expandedText = true,
                    )
                }
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 12.dp, vertical = 12.dp)
                        .clip(RoundedCornerShape(16.dp))
                        .background(BotanicalChrome.composerField)
                        .border(1.dp, BotanicalChrome.composerRim, RoundedCornerShape(16.dp))
                        .padding(horizontal = 12.dp, vertical = 12.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally),
                ) {
                    MirrorLucideIcon("LLock", tint = MirrorArt.Accent2, modifier = Modifier.size(16.dp))
                    Text(
                        "Only admins can post",
                        color = MirrorArt.Dim,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.SemiBold,
                    )
                }
            } else if (recording) {
                // R73 - the in-pill recorder (web chat-room.tsx:5460-5518): cancel,
                // pulsing radar ring, live timer, send FAB
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 12.dp, vertical = 12.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    Row(
                        Modifier
                            .weight(1f)
                            .heightIn(min = 48.dp)
                            .clip(CircleShape)
                            .background(BotanicalChrome.composerField)
                            .border(1.dp, BotanicalChrome.composerRim, CircleShape)
                            .padding(horizontal = 10.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        Box(
                            Modifier
                                .size(48.dp)
                                .clip(CircleShape)
                                .semantics { role = Role.Button; contentDescription = "Discard recording" }
                                .mirrorPressClick(onClick = { cancelRecording() }),
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LX", tint = BotanicalChrome.text, modifier = Modifier.size(18.dp))
                        }
                        val radarAlpha = if (stillRoom) 1f else {
                            val radar = rememberInfiniteTransition(label = "radar")
                            radar.animateFloat(
                                initialValue = 0.35f, targetValue = 1f,
                                animationSpec = infiniteRepeatable(tween(700, easing = FastOutSlowInEasing), RepeatMode.Reverse),
                                label = "radarAlpha",
                            ).value
                        }
                        Box(
                            Modifier
                                .size(14.dp)
                                .graphicsLayer { alpha = radarAlpha }
                                .clip(CircleShape)
                                .background(MirrorArt.Red),
                        )
                        Text(
                            "Recording · %02d:%02d".format(recordSeconds / 60, recordSeconds % 60),
                            color = BotanicalChrome.text,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                    Box(
                        Modifier
                            .size(48.dp)
                            .clip(CircleShape)
                            .background(BotanicalChrome.composerField)
                            .border(1.dp, BotanicalChrome.composerRim, CircleShape)
                            .semantics { role = Role.Button; contentDescription = "Send voice note" }
                            .mirrorPressClick(onClick = { sendRecording() }),
                        contentAlignment = Alignment.Center,
                    ) {
                        MirrorLucideIcon("LSendHorizontal", tint = BotanicalChrome.text, modifier = Modifier.size(20.dp))
                    }
                }
            } else
            Column {
                val optical = roomComposerChrome()
                if (!trayOpen && mentionSuggestion.isNotEmpty()) {
                    // web mention popup: listbox, first-row highlight, avatars
                    Column(
                        Modifier
                            .padding(horizontal = 12.dp)
                            .clip(RoundedCornerShape(optical.corner14))
                            .background(BotanicalChrome.sheet)
                            .border(optical.rim, BotanicalChrome.composerRim, RoundedCornerShape(optical.corner14))
                            .heightIn(max = minOf(optical.mentionCap, editorViewport.maxDraftHeightDp.dp))
                            .verticalScroll(rememberScrollState())
                            .padding(horizontal = 6.dp),
                    ) {
                        for ((index, name) in mentionSuggestion.withIndex()) {
                            Row(
                                Modifier
                                    .fillMaxWidth()
                                    .heightIn(min = 48.dp).clip(RoundedCornerShape(10.dp))
                                    .background(if (index == 0) BotanicalChrome.selectionLow else Color.Transparent)
                                    .clickable { insertMention(name) }
                                    .padding(horizontal = 8.dp, vertical = 6.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                MirrorAvatar(
                                    name = name,
                                    color = members.firstOrNull { it.name == name }?.color,
                                    isGroup = false,
                                    groupId = "",
                                    online = false,
                                    showPresence = false,
                                    sizeDp = 20,
                                    cornerDp = 10,
                                )
                                Text(name, color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.Medium)
                            }
                        }
                    }
                    Spacer(Modifier.height(6.dp))
                }
                Row(
                    Modifier
                        .fillMaxWidth()
                        .background(if (plainWarmRoom) ReferenceRoomInk.composerShelf else BotanicalChrome.roomHeader)
                        .padding(horizontal = optical.gutter, vertical = optical.shelfPadding),
                    verticalAlignment = Alignment.Bottom,
                    horizontalArrangement = Arrangement.spacedBy(optical.shelfGap),
                ) {
                    val inputShape = RoundedCornerShape(if (plainWarmRoom) optical.corner24 else optical.corner18)
                    MirrorComposerLayout(
                        Modifier
                            .weight(1f)
                            .heightIn(min = maxOf(ReferenceMeasure.composerHeight, optical.face48))
                            .clip(inputShape)
                            .then(if (plainWarmRoom) Modifier.mirrorRoomPillInk(ReferenceRoomInk.entry, optical.corner24, optical.pillInset)
                                else Modifier.background(BotanicalChrome.composerField))
                            .then(if (composerFocused || app.pulse.ui.LocalPulseHighContrast.current) {
                                Modifier.border(optical.rim, if (composerFocused) composerFocusColor else BotanicalChrome.composerRim, inputShape)
                            } else Modifier)
                            .padding(horizontal = optical.pillInset),
                        preferOneRail = true,
                        itemGap = optical.itemGap,
                    ) {
                        Box(
                            Modifier
                                .size(48.dp)
                                .clip(RoundedCornerShape(optical.corner14))
                                .then(if (trayOpen) Modifier.mirrorRoomPillInk(
                                    BotanicalChrome.selectionLow, optical.corner14, 0.dp, optical.face48,
                                ) else Modifier)
                                .semantics { stateDescription = if (trayOpen) "Open" else "Closed" }
                                .clickable(enabled = !maskHoldsComposer(), role = Role.Button) {
                                    if (trayOpen) { trayOpen = false; trayEffectsOpen = false }
                                    else {
                                        composerFocus.clearFocus()
                                        keyboard?.hide()
                                        trayOpen = true
                                    }
                                },
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LMessageTools", tint = if (trayOpen) BotanicalChrome.accent else BotanicalChrome.text,
                                modifier = Modifier.size(optical.toolsGlyph), description = if (trayOpen) "Close message tools" else "Open message tools")
                        }
                        Box(Modifier.fillMaxWidth().padding(horizontal = 3.dp), contentAlignment = Alignment.CenterStart) {
                            if (draftValue.text.isEmpty()) {
                                Text(if (editing == null) "Message" else "Edit message", color = BotanicalChrome.muted, fontSize = optical.prompt, lineHeight = optical.promptLine,
                                    softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
                                    modifier = Modifier.clearAndSetSemantics {})
                            }
                            // The draft draws its emoji from the pack as well: a copy of the text with
                            // the artwork sits under the field, whose own text is made invisible.
                            // Only while the draft fits in its lines - a scrolling draft must not
                            // drift out of step with the copy, so it shows the field's own text.
                            androidx.compose.foundation.layout.BoxWithConstraints(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterStart) {
                            val draftEmojiInline = rememberMirrorEmojiInline(15.sp)
                            val draftTextStyle = androidx.compose.material3.MaterialTheme.typography.bodyMedium.copy(
                                color = BotanicalChrome.text, fontSize = 15.sp, lineHeight = 21.sp,
                            )
                            val draftMeasurer = rememberTextMeasurer()
                            val density = androidx.compose.ui.platform.LocalDensity.current
                            val draftWidthPx = with(density) { maxWidth.roundToPx() }
                            val draftLimitPx = with(density) {
                                minOf(5 * 21.sp.toPx(), (editorViewport.maxDraftHeightDp - 16f).dp.toPx()).roundToInt()
                            }
                            val editorHeightPx = constraints.maxHeight.takeIf { constraints.hasBoundedHeight }
                                ?.let { (it - with(density) { 16.dp.roundToPx() }).coerceAtLeast(0) }
                            // Android owns the focused IME composition, selection and cursor.
                            // A decorative text copy cannot reproduce Bangla marked text or bidi selection.
                            val allowPack = mirrorCanPreviewIdleDraft(composerFocused, draftValue.composition != null,
                                draftValue.selection.collapsed, draftValue.text.isNotEmpty())
                            val draftFits = remember(allowPack, draftValue.text, draftWidthPx, draftLimitPx, editorHeightPx, draftTextStyle) {
                                allowPack && draftWidthPx > 0 && runCatching {
                                    val laidOutHeight = draftMeasurer.measure(AnnotatedString(draftValue.text), draftTextStyle,
                                        constraints = androidx.compose.ui.unit.Constraints(maxWidth = draftWidthPx)).size.height
                                    mirrorDraftArtFits(laidOutHeight, draftLimitPx, editorHeightPx)
                                }.getOrDefault(false)
                            }
                            val draftEmojiText = remember(draftValue.text, draftFits) { if (draftFits) mirrorEmojiAnnotated(draftValue.text) else AnnotatedString("") }
                            if (draftFits && draftValue.text.isNotEmpty()) {
                                androidx.compose.foundation.text.BasicText(
                                    draftEmojiText,
                                    modifier = Modifier.fillMaxWidth().clearAndSetSemantics {},
                                    style = draftTextStyle,
                                    inlineContent = draftEmojiInline,
                                )
                            }
                            BasicTextField(
                                value = draftValue,
                                onValueChange = {
                                    if (mirrorComposerAcceptsChange(draftValue.text, it.text)) {
                                        draftValue = it
                                        pumpTyping(it.text)
                                    } else {
                                        sendError = "This change wasn't inserted: the message limit is 2000 characters."
                                    }
                                },
                                textStyle = if (draftFits) draftTextStyle.copy(color = Color.Transparent) else draftTextStyle,
                                cursorBrush = androidx.compose.ui.graphics.SolidColor(BotanicalChrome.accent),
                                keyboardOptions = KeyboardOptions(imeAction = if (editing == null) ImeAction.Send else ImeAction.Done),
                                keyboardActions = KeyboardActions(
                                    onSend = { if (!voiceBusy && !uploadingImage && !preparingAttachment) sendNow() },
                                    onDone = { if (editing != null && !voiceBusy && !uploadingImage && !preparingAttachment) sendNow() },
                                ),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .heightIn(max = editorViewport.maxDraftHeightDp.dp)
                                    .semantics { contentDescription = if (editing == null) "Message" else "Edit message" }
                                    .onFocusChanged {
                                        composerFocused = it.isFocused
                                        if (!it.isFocused) stopTyping()
                                        else if (trayOpen) { trayOpen = false; trayEffectsOpen = false }
                                    },
                                // Decoration participates in the *editable* node's hit test.
                                decorationBox = { field ->
                                    Box(Modifier.fillMaxWidth().heightIn(min = 48.dp).padding(vertical = 8.dp),
                                        contentAlignment = Alignment.CenterStart) { field() }
                                },
                                maxLines = 5,
                            )
                            }
                        }
                        Box(
                            Modifier
                                .size(48.dp)
                                .clip(RoundedCornerShape(optical.corner14))
                                .clickable(role = Role.Button, onClickLabel = "Take photo", onClick = { startCamera() }),
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LCamera", tint = BotanicalChrome.muted, modifier = Modifier.size(optical.cameraGlyph), description = "Camera")
                        }
                    }
                    // The action stays in one slot; label and color follow the real draft and work.
                    val hasText = draftValue.text.isNotBlank()
                    val slot = mirrorComposerSlot(hasText, editing != null, voiceDraftAllowed())
                    val actionBusy = sending || voiceBusy || uploadingImage || preparingAttachment
                    val cooling = slowModeSecondsLeft > 0 && editing == null
                    val actionLabel = when {
                        cooling -> "Slow mode, wait to send"
                        sending && editing != null -> "Saving edit"
                        sending -> "Sending message"
                        uploadingImage -> "Uploading attachment"
                        preparingAttachment -> "Preparing attachment"
                        voiceBusy -> "Working on voice note"
                        else -> slot.label(pendingEffect?.interactiveTitle)
                    }
                    val actionFill by androidx.compose.animation.animateColorAsState(
                        if (hasText && !actionBusy && !cooling) BotanicalChrome.accent else if (plainWarmRoom) ReferenceRoomInk.entry else BotanicalChrome.composerField,
                        animationSpec = if (stillRoom) androidx.compose.animation.core.snap() else androidx.compose.animation.core.tween(140),
                        label = "roomComposerAction",
                    )
                    val actionTint = app.pulse.ui.pulseInkOnAccent(actionFill)
                    val actionCorner = if (plainWarmRoom) optical.corner24 else optical.corner16
                    Box(
                        Modifier
                            .size(48.dp)
                            .clip(RoundedCornerShape(actionCorner))
                            .mirrorRoomPillInk(actionFill, actionCorner, 0.dp,
                                if (plainWarmRoom) optical.face44 else optical.face48)
                            .semantics { role = Role.Button; contentDescription = actionLabel }
                            .mirrorPressClick(onClick = {
                                when (slot.intent) {
                                    MirrorComposerIntent.Record -> requestVoiceNote()
                                    MirrorComposerIntent.Save, MirrorComposerIntent.Send -> {
                                        sendNow()
                                        trayOpen = false
                                    }
                                }
                            }, enabled = !actionBusy && !cooling && slot.enabled),
                        contentAlignment = Alignment.Center,
                    ) {
                        val glyph = if (actionBusy || cooling) "LClock" else slot.glyph
                        MirrorLucideIcon(glyph, tint = actionTint, modifier = Modifier.size(optical.actionGlyph))
                    }
                }
            }
        }
    }

    // Compose the draft review only within its presentation boundary.
    MirrorRoomContentBoundary {
        removeEffectReview?.let { reviewed ->
            androidx.compose.material3.AlertDialog(
                onDismissRequest = { removeEffectReview = null },
                title = { Text("Use plain text instead?") },
                text = { Text("If you send this draft after removing ${reviewed.interactiveTitle}, it will arrive as an ordinary message. Nothing sends now.") },
                dismissButton = { androidx.compose.material3.TextButton(onClick = { removeEffectReview = null }) { Text("Keep effect") } },
                confirmButton = { androidx.compose.material3.TextButton(onClick = {
                    removeEffectReview = null
                    if (mediaSession != null && roomActionsLive.get() && repository.attachmentSessionKey() == mediaSession && !sending && pendingEffect == reviewed) {
                        prepareTreatment(null)
                    }
                }) { Text("Use plain text") } },
            )
        }
    }

    // R64 - the room kebab: the web Conversation menu (chat-room.tsx R54-c)
    // with every row wired to a real action. Dark ember dropdown, scale-in.
    MirrorRoomContentBoundary {
        if (menuOpen) {
            BoxWithConstraints(
                Modifier
                    .fillMaxSize()
                    .clickable(role = Role.Button, onClickLabel = "Close chat options", onClick = { menuOpen = false })
                    .semantics { contentDescription = "Close chat options" }
                    .windowInsetsPadding(roomBars.union(WindowInsets.ime)),
            ) {
                val fullRow = roomStructuralActionHeight()
                val opticalPadding = authoredChromeDp(6f)
                val preferredAnchor = authoredChromeDp(60f)
                val preferredCap = authoredChromeDp(520f)
                val availablePx = constraints.maxHeight
                val viewport = with(LocalDensity.current) {
                    val bounds = roomMenuViewport(availablePx, fullRow.roundToPx(), opticalPadding.roundToPx(),
                        preferredAnchor.roundToPx(), preferredCap.roundToPx())
                    Triple(bounds.anchorPx.toDp(), bounds.paddingPx.toDp(), bounds.viewportPx.toDp())
                }
                val (anchor, breathingRoom, menuHeight) = viewport
                Column(
                    Modifier
                        .align(Alignment.TopEnd)
                        .padding(top = anchor, end = authoredChromeDp(8f))
                        // web min-w-56 (224px) shrink-wraps to exactly 224px -
                        // FIXED width, the weighted row labels must not stretch
                        // the menu edge to edge.
                        .width(authoredChromeDp(224f))
                        // The optical cap follows the actual window after bars, cutout and IME.
                        // If it fits, the first native row and both gutters keep their full pixels.
                        .heightIn(max = menuHeight)
                        .clip(RoundedCornerShape(authoredChromeDp(16f)))
                        .background(BotanicalChrome.sheet)
                        .border(authoredChromeDp(1f), MirrorArt.Hairline, RoundedCornerShape(authoredChromeDp(16f)))
                        .verticalScroll(rememberScrollState())
                        .padding(horizontal = authoredChromeDp(6f), vertical = breathingRoom)
                        .clickable(enabled = false) {},
                ) {
                    // The very same call actions stay available in the existing scrollable
                    // menu, including when the single-line title needs the visual rail space.
                    if (!isNotebook) {
                        MirrorRoomMenuItem("LVideo", "Video call", structural = true) {
                            menuOpen = false
                            onCall(true)
                        }
                        MirrorRoomMenuItem("LPhone", "Voice call", structural = true) {
                            menuOpen = false
                            onCall(false)
                        }
                    }
                    MirrorRoomMenuItem("LInfo", "Room info") {
                        menuOpen = false
                        onRoomInfo()
                    }
                    MirrorRoomMenuItem("LSearch", "Search in conversation") {
                        menuOpen = false
                        roomSearchOpen = true
                    }
                    MirrorRoomMenuItem("LClock", "Outbox for this chat") {
                        menuOpen = false
                        if (mediaSession != null && readingEnabled && roomActionsLive.get() &&
                            repository.attachmentSessionKey() == mediaSession && repository.viewerId == viewerId) {
                            outboxReviewOpen = true
                        }
                    }
                    // relocated header bell - upcoming count rides along
                    MirrorRoomMenuItem(
                        "LBell",
                        "Reminders",
                        pillText = if (upcomingReminders > 0) (if (upcomingReminders > 9) "9+" else upcomingReminders.toString()) else "",
                        pillStyle = "accent",
                    ) {
                        menuOpen = false
                        remindersOpen = true
                    }
                    MirrorRoomMenuItem(
                        "LPin",
                        "Pinned messages",
                        iconRotate = 45f,
                        pillText = if (pinnedCount > 0) pinnedCount.toString() else "",
                        pillStyle = "neutral",
                    ) {
                        menuOpen = false
                        pinnedOpen = true
                    }
                    // relocated header mic - the live voice room
                    MirrorRoomMenuItem(
                        "LMic",
                        "Voice room",
                        labelColor = if (voiceInRoom) MirrorArt.Accent2 else MirrorArt.Text,
                        pillText = if (voiceInRoom) "${voiceRoster.size} live" else "",
                        pillStyle = "accentSoft",
                    ) {
                        menuOpen = false
                        onOpenLiveRoom(app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.VOICE)
                    }
                    // relocated header PiP - mini chat window
                    MirrorRoomMenuItem("LPictureInPicture2", if (pipActive) "Close mini chat window" else "Mini chat window") {
                        menuOpen = false
                        onTogglePip()
                    }
                    if (isGroup) {
                        MirrorRoomMenuItem(
                            "LMessagesSquare",
                            "Topics",
                            pillText = if (topicsVisible) "Shown" else "Hidden",
                            pillStyle = if (topicsVisible) "accentSoft" else "neutral",
                        ) {
                            topicsVisible = !topicsVisible
                        }
                    }
                    MirrorRoomMenuItem("LCalendarClock", "Scheduled sends") {
                        menuOpen = false
                        scheduledOpen = true
                    }
                    // R72 - DM-only safety number row (web ShieldCheck item,
                    // chat-room.tsx:4232): label + tint flip when verified
                    if (!isGroup && dmPeerId != null) {
                        MirrorRoomMenuItem(
                            "LShieldCheck",
                            if (safetyVerified == true) "Verified safety number" else "Verify safety number",
                        ) {
                            menuOpen = false
                            safetyOpen = true
                        }
                    }
                    if (muteStripOpen) {
                        MirrorMenuStrip("Mute for", listOf("8h", "1w", "Always")) { choice ->
                            muteStripOpen = false
                            menuOpen = false
                            onMuteChoice(when (choice) {
                                "8h" -> "8h"
                                "1w" -> "1w"
                                else -> "always"
                            })
                        }
                    } else {
                        MirrorRoomMenuItem(
                            if (muted) "LVolumeX" else "LBellOff",
                            if (muted) "Unmute notifications" else "Mute notifications",
                            enabled = !roomSettingsBusy,
                            pillText = if (roomSettingsBusy) "Updating…" else "",
                        ) {
                            if (muted) {
                                menuOpen = false
                                onMuteChoice(null)
                            } else {
                                muteStripOpen = true
                            }
                        }
                    }
                    if (ttlStripOpen) {
                        MirrorMenuStrip("New messages vanish after", listOf("Off", "24h", "7d", "30d")) { choice ->
                            ttlStripOpen = false
                            menuOpen = false
                            onTtlChoice(when (choice) {
                                "24h" -> 86_400
                                "7d" -> 604_800
                                "30d" -> 2_592_000
                                else -> 0
                            })
                        }
                    } else {
                        MirrorRoomMenuItem(
                            "LTimer",
                            "Disappearing messages",
                            enabled = !roomSettingsBusy && ttlSeconds != null,
                            iconColor = if ((ttlSeconds ?: 0) > 0) MirrorArt.Accent2 else MirrorArt.Dim,
                            pillText = when {
                                roomSettingsBusy -> "Updating…"
                                ttlSeconds == null -> "Not loaded"
                                ttlSeconds > 0 -> when (ttlSeconds) { 86_400 -> "24h"; 604_800 -> "7d"; else -> "30d" }
                                else -> ""
                            },
                            pillStyle = if (ttlSeconds == null) "neutral" else "accentUp",
                        ) {
                            ttlStripOpen = true
                        }
                    }
                    // R34-b: AI recap - real LLM summary of the recent chat
                    MirrorRoomMenuItem("LSparkles", "Recap with AI") {
                        menuOpen = false
                        recapOpen = true
                    }
                    MirrorRoomMenuItem("LUserPlus", if (isGroup) "Manage group" else "Manage chat") {
                        menuOpen = false
                        // web parity: groups open the classic manager (webhooks,
                        // leaderboard, roles); DMs ride the info page
                        if (isGroup) onManageGroup() else onRoomInfo()
                    }
                    // room tools - the same surfaces the composer tray opens on the web
                    MirrorRoomMenuLabel("Tools")
                    MirrorRoomMenuItem("LCalendarDays", "Events") {
                        menuOpen = false
                        eventsOpen = true
                    }
                    MirrorRoomMenuItem("LPresentation", "Whiteboard") {
                        menuOpen = false
                        whiteboardOpen = true
                    }
                    MirrorRoomMenuItem("LSquareKanban", "Kanban") {
                        menuOpen = false
                        kanbanOpen = true
                    }
                    MirrorRoomMenuItem("LPodcast", "Stage") {
                        menuOpen = false
                        onOpenLiveRoom(app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.STAGE)
                    }
                    MirrorRoomMenuItem("LMap", "Space") {
                        menuOpen = false
                        onOpenLiveRoom(app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.SPACE)
                    }
                    MirrorRoomMenuItem(
                        "LTrophy",
                        "Tournament",
                        enabled = isGroup,
                    ) {
                        if (isGroup) {
                            menuOpen = false
                            tournamentOpen = true
                        }
                    }
                }
            }
        }

        // R64 - search in conversation: real filter over the cached room messages.
    }

    // Conversation-level destinations remain in their original overlay order.
    MirrorRoomContentBoundary {
        if (roomSearchOpen) {
            val bound = remember(repository, groupId, viewerId, mediaSession, activeTopicId) {
                repository.boundRoomQuotes(groupId)
            }
            MirrorRoomSearchSheet(
                groupId = groupId,
                topicId = activeTopicId,
                repository = bound,
                onOpen = { hit ->
                    val epoch = bound?.attachmentSessionKey()
                    if (bound != null && epoch != null && hit.conversationId == groupId &&
                        (activeTopicId == null || hit.topicId == activeTopicId) && hit.isLiveRoomSearchHit()) {
                        pendingRoomFocus = MirrorRoomQuoteReview(bound, epoch, groupId, viewerId, activeTopicId,
                            null, hit.topicId, hit.id, hit.threadRootId)
                        roomSearchOpen = false
                    }
                },
                onDismiss = { roomSearchOpen = false },
            )
        }
        // R64 - pinned messages: live server list with unpin.
        if (pinnedOpen) {
            val pinnedBinding = remember(repository, groupId, viewerId, mediaSession, activeTopicId) {
                repository.boundRoomQuotes(groupId)
            }
            MirrorPinnedSheet(
                messages = messages,
                fetchPinned = fetchPinned,
                onOpen = { message ->
                    val signed = pinnedBinding
                    val epoch = signed?.attachmentSessionKey()
                    val stamp = message.pinnedAt
                    if (signed != null && epoch != null && stamp != null &&
                        message.conversationId == groupId && !message.viewOnce && !message.isDeleted) {
                        pendingRoomFocus = MirrorRoomQuoteReview(signed, epoch, groupId, viewerId, activeTopicId,
                            null, message.topicId, message.id, message.threadRootId, reviewedPinAt = stamp)
                        pinnedOpen = false
                    }
                },
                onUnpin = { id ->
                    if (maskHoldsComposer()) Result.failure(IllegalStateException("End your mask before changing pins."))
                    else onUnpinMessage(id)
                },
                onDismiss = { pinnedOpen = false },
            )
        }

        // R69 - the Conversation menu surfaces: the same real sheets the web opens
        if (remindersOpen) {
            MirrorRemindersSheet(repository, viewerId, groupId,
                onOpen = { target ->
                    if (roomActionsLive.get() && repository.viewerId == viewerId) {
                        remindersOpen = false
                        onOpenReminder(target)
                    }
                }, onDismiss = { remindersOpen = false })
        }
        if (scheduledOpen) {
            MirrorScheduledSheet(repository, groupId) { scheduledOpen = false; scheduledRefresh++ }
        }
        // R72 - DM safety number sheet (verify/unverify on the real contract)
        if (safetyOpen && dmPeerId != null) {
            MirrorRoomSafetySheet(repository, dmPeerId) { safetyOpen = false }
        }
        // R72 - schedule message composer (web /schedule drawer)
        if (scheduleOpen) {
            val scheduledRevision = remember { composerDraft.revision }
            MirrorScheduleComposerSheet(
                repository = repository,
                conversationId = groupId,
                initialDraft = draftValue.text.trim().removePrefix("/schedule").trim(),
                onConsumedDraft = { submitted ->
                    if (roomActionsLive.get()) {
                        if (draftValue.text.trim().removePrefix("/schedule").trim() == submitted.trim()) composerDraft.clearIfUnchanged(scheduledRevision)
                        scheduledRefresh++
                    }
                },
                onDismiss = { scheduleOpen = false },
            )
        }
        if (recapOpen) {
            MirrorRecapSheet(repository, groupId) { recapOpen = false }
        }
        if (eventsOpen) {
            MirrorEventsSheet(repository, groupId, viewerId, viewerIsAdmin) { eventsOpen = false }
        }
        if (kanbanOpen) {
            MirrorKanbanSheet(repository, groupId, viewerId, viewerIsAdmin) { kanbanOpen = false }
        }
        if (whiteboardOpen) {
            MirrorWhiteboardSheet(repository, groupId, viewerId) { whiteboardOpen = false }
        }
        if (tournamentOpen) {
            MirrorTournamentSheet(repository, groupId, viewerId) { tournamentOpen = false }
        }

        if (phraseManagerOpen) {
            MirrorPhraseManager(
                phrases = phrases,
                busy = phraseBusy,
                onAdd = onAddPhrase,
                onEdit = onEditPhrase,
                onDelete = onDeletePhrase,
                onDismiss = { phraseManagerOpen = false },
            )
        }
    }

    // Message-action dialogs recompose independently of room setup.
    MirrorRoomContentBoundary {
        // R73 - the message-level surfaces (web chat-room.tsx mounts)
        if (outboxReviewOpen && mediaSession != null) {
            MirrorRoomOutboxReview(repository, viewerId, mediaSession, queueSnapshot, onRefresh = { queueReadAttempt++ }, onManage = {
                if (readingEnabled && roomActionsLive.get() && repository.viewerId == viewerId &&
                    repository.attachmentSessionKey() == mediaSession) {
                    outboxReviewOpen = false
                    onManageSavedSends()
                }
            }) { outboxReviewOpen = false }
        }

        actionFor?.let { target ->
            MirrorMessageActionPanel(
                message = target,
                conversationId = groupId,
                viewerId = viewerId,
                members = members,
                repository = repository,
                namedActionsAllowed = !maskHoldsComposer(),
                roomCurrent = { roomActionsLive.get() && readingEnabled &&
                    readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                    repository.viewerId == viewerId && mediaSession != null && repository.attachmentSessionKey() == mediaSession },
                onReaction = { emoji -> toggleReaction(target, emoji, maskHoldsComposer()) },
                onReply = { selectReviewedReply(target) },
                onEdit = {
                    if (editing == null) {
                        draftBeforeEdit = draftValue
                        replyBeforeEdit = replySelection?.message
                    }
                    val actionRepository = repository.boundToCurrentAccount()
                    val owner = actionRepository.attachmentSessionKey()
                    historyScope.launch {
                        val recovered = runCatching { actionRepository.recoveredEditDraft(target.id) }.getOrNull()
                        if (roomActionsLive.get() && owner == actionRepository.attachmentSessionKey()) {
                            editing = target
                            draftValue = TextFieldValue(recovered ?: target.body)
                        }
                    }
                },
                onThread = { threadJumpId = null; threadFor = target },
                onForward = { forwardFor = target },
                onRemind = { remindersOpen = true },
                onInfo = { infoFor = target },
                beginDeletePresentation = ownDeletion::begin,
                onDeleted = { actionFor = null },
                onTaskCreated = { note -> sendError = note },
                onDismiss = { actionFor = null },
            )
        }
        forwardFor?.let { target ->
            MirrorForwardSheet(
                repository = repository,
                source = target,
                ownsView = { roomActionsLive.get() && readingEnabled &&
                    readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                    repository.viewerId == viewerId && mediaSession != null && repository.attachmentSessionKey() == mediaSession },
                onDismiss = { forwardFor = null },
                onForwarded = { name -> sendError = "Forward queued for $name" },
            )
        }
    }

    LaunchedEffect(quoteThreadScope, activeTopicId, mediaSession, foreground, readingEnabled) {
        val review = quoteThreadScope ?: return@LaunchedEffect
        while (review.isCurrent() && review.selectedTopic == activeTopicId && readingEnabled &&
            foreground.isAtLeast(Lifecycle.State.RESUMED)) delay(500)
        if (quoteThreadScope == review) {
            quoteThreadScope = null
            threadFor = null
            threadJumpId = null
        }
    }
    LaunchedEffect(foreground, readingEnabled, activeTopicId) {
        retainedThreadFor = null
    }
    // Thread and quote windows retain their own signed scopes.
    MirrorRoomContentBoundary {
        if (foreground.isAtLeast(Lifecycle.State.RESUMED) && readingEnabled) {
            retainedThreadFor?.let { rootId ->
                androidx.compose.runtime.key(repository, groupId, rootId, mediaSession) {
                    MirrorRetainedReplies(repository, groupId, rootId, screenPrivacyOn) { retainedThreadFor = null }
                }
            }
        }
        threadFor?.takeIf { quoteThreadScope?.isCurrent() != false }?.let { root ->
            androidx.compose.runtime.key(root.id, repository, viewerId) {
                MirrorThreadSheet(
                    repository = repository,
                    root = root,
                    viewerId = viewerId,
                    viewerName = viewerName,
                    memberNames = memberNames,
                    members = members,
                    jumpMessageId = threadJumpId,
                    privateConversationId = groupId.takeUnless { isGroup || isNotebook },
                    readingEnabled = readingEnabled && !roomPanelOpen,
                    canPost = !broadcastLocked && !maskHoldsComposer(),
                    // Section 13 item 11 - the thread lightbox dialog leases its own
                    // window with the room's screen-privacy state.
                    screenPrivacyOn = screenPrivacyOn,
                    onDismiss = { threadFor = null; threadJumpId = null; quoteThreadScope = null },
                )
            }
        }
        quoteFocus?.let { review ->
            MirrorFocusedQuoteDialog(review, foreground.isAtLeast(Lifecycle.State.RESUMED) && readingEnabled) { quoteFocus = null }
        }
    }

    // Rich picker dialogs recompose without recompiling room setup.
    MirrorRoomContentBoundary {
        if (pollOpen) {
            MirrorPollBuilderSheet(
                repository = repository,
                conversationId = groupId,
                onDismiss = { pollOpen = false },
                onPosted = { note ->
                    pollOpen = false
                    sendError = note
                },
            )
        }
        if (emojiPickerOpen) {
            MirrorEmojiSheet(
                onDismiss = { emojiPickerOpen = false },
                onPick = { char ->
                    // Into the draft at the caret; what it sends is plain Unicode.
                    val (text, caret) = mirrorInsertEmoji(draftValue.text, draftValue.selection.min, char)
                    draftValue = TextFieldValue(text, TextRange(caret))
                    pumpTyping(text)
                    emojiPickerOpen = false
                },
            )
        }
        stickerReview?.let { review ->
            var submissionIssue by remember(review) { mutableStateOf<String?>(null) }
            MirrorStickerSheet(
                destination = (if (review.anonymous) "Anonymous · " else "") + title +
                    (review.topic?.let { id -> " · " + (topics.firstOrNull { it.id == id }?.name ?: "Original topic") } ?: "") +
                    (if (review.reply != null) " · Reply" else ""),
                busy = smallRichBusy, issue = submissionIssue,
                onDismiss = { if (!smallRichBusy) stickerReview = null },
                onPick = pick@{ emoji, pack ->
                    if (smallRichBusy || submissionIssue != null) return@pick
                    val owned = repository.boundToCurrentAccount()
                    if (stickerReview !== review || !review.owns(currentStampDestination()) || owned.attachmentSessionKey() != review.session) {
                        submissionIssue = "The destination changed. Close this picker and reopen the original chat."
                        return@pick
                    }
                    smallRichBusy = true
                    historyScope.launch {
                        try {
                            val payload = kotlinx.serialization.json.buildJsonObject {
                                put("emoji", kotlinx.serialization.json.JsonPrimitive(emoji))
                                put("pack", kotlinx.serialization.json.JsonPrimitive(pack))
                            }.toString()
                            if (stickerReview !== review || !review.owns(currentStampDestination()) ||
                                owned.attachmentSessionKey() != review.session) {
                                submissionIssue = "The destination changed. The stamp was not submitted."
                                return@launch
                            }
                            val receipt = owned.sendRichMessage(conversationId = review.room, body = emoji, kind = "sticker", payload = payload,
                                topicId = review.topic, replyToId = review.reply, anon = review.anonymous,
                                anonAliasPreview = if (review.anonymous) mirrorAnonAliasPreview(review.owner, review.room) else null)
                            if (roomActionsLive.get() && stickerReview === review && repository.attachmentSessionKey() == review.session) {
                                when (mirrorStampOutcome(receipt.isSuccess, review, currentStampDestination())) {
                                    MirrorStampOutcome.ConsumeReviewed -> {
                                        consumeReplySelection(review.replyToken)
                                        if (review.anonymous) anonNext = false
                                        stickerReview = null
                                    }
                                    MirrorStampOutcome.CloseOnly -> stickerReview = null
                                    MirrorStampOutcome.NotConfirmed -> submissionIssue = "Stamp not confirmed. Check this chat’s Outbox before sending it again."
                                }
                            }
                        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                        catch (error: Exception) {
                            if (roomActionsLive.get() && stickerReview === review && repository.attachmentSessionKey() == review.session)
                                submissionIssue = "Stamp not confirmed. Check this chat’s Outbox before sending it again."
                        } finally { if (roomActionsLive.get() && repository.attachmentSessionKey() == review.session) smallRichBusy = false }
                    }
                },
            )
        }
        locationReview?.takeIf { locationOpen }?.let { review ->
            fun ownsPin() = locationOpen && locationReview === review && roomActionsLive.get() &&
                review.roomId == groupId && review.current(repository) && !anonNext && !maskHoldsComposer() && !broadcastLocked
            MirrorLocationSheet(
                onDismiss = { locationOpen = false; locationReview = null },
                canReview = ::ownsPin,
                destination = review.topicId?.let { id -> topics.firstOrNull { it.id == id }?.name ?: "Original topic" } ?: "Main chat",
                onSend = { pin, label, stillReviewing ->
                    try {
                        review.enqueue(repository, pin, label) {
                            ownsPin() && stillReviewing() && readingEnabled &&
                                readerLifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
                        }.getOrThrow()
                        ownsPin()
                    } catch (cancelled: CancellationException) { throw cancelled }
                    catch (_: Exception) {
                        if (ownsPin()) sendError = "Location was not queued. Your pin is kept for review."
                        false
                    }
                },
            )
        }
    }

    // Media and message-detail overlays form the final dialog section.
    MirrorRoomContentBoundary {
        infoFor?.let { target ->
            var exactReaders by remember(target.id, viewerId, globalPrefs.readReceipts) { mutableStateOf<List<String>?>(null) }
            LaunchedEffect(target.id, readerLifecycle, repository, viewerId, globalPrefs.readReceipts) {
                readerLifecycle.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
                    try {
                        repository.messageReceiptSnapshots(groupId, target.id).collect { proof ->
                            if (proof?.available == false && infoFor?.id == target.id) infoFor = null
                            exactReaders = proof?.memberships
                        }
                    } finally { exactReaders = null }
                }
            }
            val current = messages.firstOrNull { it.id == target.id }
            if (current == null) {
                LaunchedEffect(target.id) { infoFor = null }
            } else MirrorMessageInfoPanel(
                message = current,
                members = members,
                viewerId = viewerId,
                showReceipts = globalPrefs.readReceipts == true,
                exactReaders = exactReaders,
                onDismiss = { infoFor = null },
            )
        }
        captionFor?.let { staged ->
            MirrorCaptionSheet(
                selection = staged,
                batchProgress = photoBatch?.takeIf { it.selectionId == staged.draft.selectionId && it.size > 1 }?.let { "Photo ${it.position} of ${it.size} · review each photo before sending" },
                destination = if (isGroup) "$title · ${staged.draft.topicId?.let { id -> topics.firstOrNull { it.id == id }?.name ?: "Original topic" } ?: "General"}" else title,
                busy = uploadingImage,
                error = sendError,
                onViewOnce = { value -> if (!uploadingImage && staged.submitted == null) captionFor = staged.withViewOnce(value) },
                onEdit = { caption, viewOnce -> editStagedMedia(staged.draft.selectionId, caption, viewOnce) },
                onDismiss = {
                    if (!uploadingImage) {
                        // An unsubmitted dismiss is the user's discard: journal the
                        // consumption receipt. A locked (already attempted) dismiss
                        // keeps the journal row - it may already be queued.
                        if (staged.submitted == null) discardStagedMedia(staged)
                        photoBatch = null
                        captionFor = null
                    }
                },
                onSend = { caption -> sendStagedAttachment(staged, caption) },
            )
        }

        // R74 - red packet composer (web useRedPacketSheet wiring)
        if (redPacketOpen) {
            MirrorRedPacketSheet(
                conversationId = groupId,
                repository = repository,
                onDismiss = { redPacketOpen = false },
                onSent = {
                    redPacketOpen = false
                    // createRedPacket already caches the confirmed carrier message and
                    // schedules its account-owned conversation refresh. No detached job.
                },
            )
        }

        // R74 - /help sheet: every command with its args + help line
        if (slashHelpOpen) {
            MirrorSheet(title = "Slash commands", onDismiss = { slashHelpOpen = false }) {
                Column(
                    Modifier
                        .heightIn(max = 420.dp)
                        .verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(2.dp),
                ) {
                    for (command in MIRROR_SLASH_COMMANDS) {
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .padding(vertical = 4.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp),
                        ) {
                            Box(
                                Modifier
                                    .size(28.dp)
                                    .clip(RoundedCornerShape(9.dp))
                                    .background(MirrorArt.White7),
                                contentAlignment = Alignment.Center,
                            ) {
                                MirrorLucideIcon(command.glyph, tint = command.tone, modifier = Modifier.size(14.dp))
                            }
                            Column(Modifier.weight(1f)) {
                                Text(command.cmd, color = MirrorArt.Text, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                                Text(command.help, color = MirrorArt.Dim, fontSize = 11.sp)
                            }
                        }
                    }
                }
            }
        }
    }

    // R74 - the full-screen message effects canvas (web MessageEffectsLayer
    // L6290): pointer-transparent overlay, one shared instance, queue shifted
    // on done. The host rect feeds the normalized bubble origin.
    Box(
        Modifier
            .fillMaxSize()
            .onGloballyPositioned { roomEffects.bounds(it.boundsInRoot()) },
    ) {
        if (effectRoomOpen && effectOwnerCurrent()) roomEffects.visible(visibleMessages)?.let { run ->
            MirrorMessageEffectsLayer(active = run, onDone = { roomEffects.finished(run.nonce, readRows.value) })
        }
    }
}

/** A draft never becomes a Message. This surface cannot enqueue, mark read or ask for a sensor. */
@Composable
private fun MirrorDraftTryout(effect: MirrorMessageEffect, text: String, ownsDraft: () -> Boolean) {
    val title = effect.interactiveTitle ?: return
    val lifecycle = LocalLifecycleOwner.current
    var showing by remember { mutableStateOf(false) }
    val key = remember { java.util.UUID.randomUUID().toString() }
    val current by androidx.compose.runtime.rememberUpdatedState(ownsDraft)
    androidx.compose.material3.TextButton(onClick = {
        if (current() && lifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) showing = true
    }) {
        Text("Try $title", color = BotanicalChrome.text, fontSize = 13.sp)
    }
    if (!showing || !current()) return
    androidx.compose.ui.window.Dialog(onDismissRequest = { showing = false },
        properties = androidx.compose.ui.window.DialogProperties(securePolicy = androidx.compose.ui.window.SecureFlagPolicy.SecureOn)) {
        val active = lifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        val focused = androidx.compose.ui.platform.LocalWindowInfo.current.isWindowFocused
        Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(22.dp)).background(MirrorArt.Bg)
            .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(22.dp))
            .verticalScroll(rememberScrollState()).padding(18.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Draft preview · not sent", color = MirrorArt.TextSoft, fontSize = 12.sp)
            if (active && focused && current()) {
                Text(title, color = MirrorArt.Text, fontSize = 18.sp, fontWeight = FontWeight.SemiBold)
                when (effect) {
                    MirrorMessageEffect.EXPLOSIVE -> app.pulse.ui.media.ExplosiveLetters(
                        id = key, content = text, mine = false, color = MirrorArt.Text)
                    MirrorMessageEffect.MAGIC -> {
                        Text("Touch only here. No microphone or motion input.", color = MirrorArt.TextSoft, fontSize = 12.sp)
                        app.pulse.ui.media.MagicGestureMessage(key, text, MirrorArt.Text,
                            preciseThread = true, touchOnly = true)
                    }
                    MirrorMessageEffect.WHISPERLINE -> app.pulse.ui.media.AnuxeveWhisperline(
                        key, text, MirrorArt.Text, mine = false, expiresAtMs = null)
                    else -> Unit
                }
            }
            androidx.compose.material3.TextButton(onClick = { showing = false }) {
                Text("Back to draft", color = MirrorArt.Accent2)
            }
        }
    }
}

/**
 * Keep Compose's inline slot-cache operations out of the already large
 * room method. Keys, their order, and the state initializers stay the same.
 */
@Composable
private fun <T> rememberMirrorRoomValue(calculation: @DisallowComposableCalls () -> T): T =
    remember(calculation = calculation)

@Composable
private fun <T> rememberMirrorRoomValue(key: Any?, calculation: @DisallowComposableCalls () -> T): T =
    remember(key, calculation = calculation)

@Composable
private fun <T> rememberMirrorRoomValue(key1: Any?, key2: Any?, calculation: @DisallowComposableCalls () -> T): T =
    remember(key1, key2, calculation = calculation)

@Composable
private fun <T> rememberMirrorRoomValue(key1: Any?, key2: Any?, key3: Any?, calculation: @DisallowComposableCalls () -> T): T =
    remember(key1, key2, key3, calculation = calculation)

@Composable
private fun <T> rememberMirrorRoomValue(vararg keys: Any?, calculation: @DisallowComposableCalls () -> T): T =
    remember(*keys, calculation = calculation)

/** Optical geometry only; Android still owns actual hit targets, IME, and editable text size. */
internal data class RoomComposerChrome(
    val gutter: Dp, val shelfPadding: Dp, val shelfGap: Dp, val itemGap: Dp, val pillInset: Dp, val rim: Dp,
    val corner14: Dp, val corner16: Dp, val corner18: Dp, val corner24: Dp,
    val toolsGlyph: Dp, val cameraGlyph: Dp, val actionGlyph: Dp, val face44: Dp, val face48: Dp,
    val prompt: androidx.compose.ui.unit.TextUnit, val promptLine: androidx.compose.ui.unit.TextUnit, val mentionCap: Dp,
)
@Composable
internal fun roomComposerChrome(): RoomComposerChrome = RoomComposerChrome(
    authoredChromeDp(12f), authoredChromeDp(5f), authoredChromeDp(8f), authoredChromeDp(4f), authoredChromeDp(2f), authoredChromeDp(1f),
    authoredChromeDp(14f), authoredChromeDp(16f), authoredChromeDp(18f), authoredChromeDp(24f),
    authoredChromeDp(22f), authoredChromeDp(20f), authoredChromeDp(21f), authoredChromeDp(44f), authoredChromeDp(48f),
    authoredChromeSp(15f), authoredChromeSp(21f), authoredChromeDp(168f),
)

internal fun Modifier.mirrorRoomPillInk(fill: Color, corner: Dp, verticalInset: Dp, fixedFace: Dp? = null): Modifier = drawBehind {
    val maxHeight = (size.height - 2 * verticalInset.toPx()).coerceAtLeast(0f)
    val maxWidth = size.width.coerceAtLeast(0f)
    val authoredSize = fixedFace?.toPx()
    val height = if (authoredSize == null) maxHeight else minOf(maxHeight, authoredSize.coerceAtLeast(0f))
    val width = if (authoredSize == null) maxWidth else minOf(maxWidth, authoredSize.coerceAtLeast(0f))
    val radius = minOf(corner.toPx(), width / 2, height / 2)
    drawRoundRect(fill, Offset((size.width - width) / 2, (size.height - height) / 2),
        Size(width, height), CornerRadius(radius, radius))
}

/**
 * Insets reduce the current measurement before the density-aware editor plan
 * is computed. No previous-frame size or IME snapshot drives the editor.
 */
@Composable
private fun MirrorRoomViewport(
    modifier: Modifier,
    measureTray: Boolean,
    content: @Composable ColumnScope.(RoomViewportPlan, Dp) -> Unit,
) {
    BoxWithConstraints(modifier) {
        val lineDp = with(LocalDensity.current) { 21.sp.toPx() / density }
        val viewport = roomViewportPlan(maxHeight.value, lineDp)
        // Closed tray has a stable argument across IME animation frames.
        val trayHeight = when {
            !measureTray -> 0.dp
            maxHeight.value.isFinite() -> minOf(maxHeight * .42f, 440.dp)
            else -> 200.dp
        }
        Column(Modifier.fillMaxSize()) { content(viewport, trayHeight) }
    }
}

/** Non-inline bytecode boundary: Compose's inline Column/Row content otherwise
 * grows MirrorRoom beyond the JVM's 64 KiB method limit. This adds no layout
 * node, moves no remember/effect ownership, and preserves section ordering. */
@Composable
private fun MirrorRoomContentBoundary(content: @Composable () -> Unit) {
    content()
}

/** Web tray tone palette (chat-room.tsx trayGroups) - the dark-mode 400 stops. */
private val TrayToneOrange = Color(0xFFFB923C) // orange-400
private val TrayToneSky = Color(0xFF38BDF8) // sky-400
private val TrayToneViolet = Color(0xFFA78BFA) // violet-400
private val TrayToneAmber = Color(0xFFFBBF24) // amber-400
private val TrayToneRose = Color(0xFFFB7185) // rose-400
private val TrayToneZinc = Color(0xFFA1A1AA) // zinc-400

/** One attachments-tray tile spec (web TrayTile): glyph, copy, tone, action. */
private class MirrorTrayTileSpec(
    val icon: String,
    val label: String,
    val help: String,
    val tone: Color,
    val enabled: Boolean = true,
    val onClick: () -> Unit,
)

/** Keeps the tray header and close target pinned while the tools scroll. */
@Composable
private fun MirrorTrayBody(modifier: Modifier, content: @Composable () -> Unit) {
    Column(modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(bottom = 5.dp)) { content() }
}

/** Compact and large-type trays use a wider, single-column action list. */
@Composable
private fun MirrorTrayGroup(title: String, tiles: List<MirrorTrayTileSpec>) {
    Text(title, color = BotanicalChrome.muted, fontSize = 12.sp, fontWeight = FontWeight.Bold,
        modifier = Modifier.padding(horizontal = 8.dp, vertical = 6.dp).semantics { heading() })
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val columns = mirrorBalancedColumns(maxWidth.value, itemCount = tiles.size,
            minimumWidthDp = 170f * LocalDensity.current.fontScale.coerceAtLeast(1f), gapDp = 7f, columnCap = 2)
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            tiles.chunked(columns).forEach { row ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                    row.forEach { tile -> MirrorTrayTile(tile, Modifier.weight(1f)) }
                    repeat(columns-row.size) { Spacer(Modifier.weight(1f)) }
                }
            }
        }
    }
    Spacer(Modifier.height(8.dp))
}

/** One attachments-tray tile (web 5173-5192): tone chip 36dp + label + help. */
@Composable
private fun MirrorTrayTile(spec: MirrorTrayTileSpec, modifier: Modifier = Modifier) {
    Row(
        modifier
            .fillMaxWidth()
            .heightIn(min = 54.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(BotanicalChrome.groupSurface)
            .clickable(enabled = spec.enabled, role = Role.Button, onClick = spec.onClick)
            .padding(horizontal = 10.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Box(
            Modifier
                .size(34.dp)
                .clip(RoundedCornerShape(11.dp))
                .background(BotanicalChrome.pressedSurface),
            contentAlignment = Alignment.Center,
        ) {
            val tint = if (spec.enabled) androidx.compose.ui.graphics.lerp(BotanicalChrome.accent, spec.tone, .3f) else BotanicalChrome.muted
            MirrorLucideIcon(spec.icon, tint = tint, modifier = Modifier.size(19.dp))
        }
        Column(Modifier.weight(1f)) {
            Text(
                spec.label,
                color = if (spec.enabled) BotanicalChrome.text else BotanicalChrome.muted,
                fontSize = 14.sp, lineHeight = 18.sp,
                fontWeight = FontWeight.SemiBold,
            )
            Text(
                spec.help,
                color = BotanicalChrome.muted,
                fontSize = 12.sp, lineHeight = 16.sp,
            )
        }
    }
}

/** Web ROOM_MENU_LABEL: px-3 pt-2.5 pb-1 10px bold uppercase tracking-widest faint. */
@Composable
private fun MirrorRoomMenuLabel(text: String) {
    Text(
        text.uppercase(),
        color = MirrorArt.Faint,
        fontSize = 10.sp,
        fontWeight = FontWeight.Bold,
        letterSpacing = 1.2.sp,
        modifier = Modifier.padding(start = 12.dp, end = 12.dp, top = 10.dp, bottom = 4.dp),
    )
}

/** Web trailing pill: rounded-full 10px bold, neutral white/8 or accent variants. */
@Composable
private fun MirrorRoomMenuPill(text: String, style: String) {
    val accent = BotanicalChrome.accent
    val (bg, fg) = when (style) {
        "accent" -> accent to app.pulse.ui.pulseInkOnAccent(accent)
        "accentSoft" -> accent.copy(alpha = 0.2f) to accent
        "accentUp" -> accent.copy(alpha = 0.15f) to accent
        else -> Color.White.copy(alpha = 0.08f) to MirrorArt.TextSoft
    }
    Text(
        if (style == "accentUp") text.uppercase() else text,
        color = fg,
        fontSize = if (style == "accent") 9.sp else 10.sp,
        fontWeight = FontWeight.Bold,
        modifier = Modifier
            .clip(RoundedCornerShape(50))
            .background(bg)
            .padding(horizontal = 6.dp, vertical = 2.dp),
    )
}

/** Room kebab row (web ROOM_MENU_ITEM): 16dp accent-2 icon + 13.5px medium. */
@Composable
private fun MirrorRoomMenuItem(
    icon: String,
    label: String,
    iconRotate: Float = 0f,
    iconColor: Color = MirrorArt.Accent2,
    labelColor: Color = MirrorArt.Text,
    enabled: Boolean = true,
    pillText: String = "",
    pillStyle: String = "neutral",
    structural: Boolean = false,
    onClick: () -> Unit,
) {
    // web ROOM_MENU_ITEM active:bg-white/[0.10] - pressed tint, never a ripple
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    Row(
        Modifier
            .fillMaxWidth()
            .then(if (structural) Modifier.height(roomStructuralActionHeight()) else Modifier)
            .clip(RoundedCornerShape(12.dp))
            .background(if (pressed) BotanicalChrome.accent.copy(alpha = 0.13f) else Color.Transparent)
            .clickable(
                interactionSource = interaction,
                indication = null,
                enabled = enabled,
                onClick = onClick,
            )
            .padding(horizontal = 12.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        MirrorLucideIcon(
            icon,
            tint = BotanicalChrome.glyph(iconColor),
            modifier = Modifier
                .size(16.dp)
                .graphicsLayer { rotationZ = iconRotate },
        )
        Text(
            label,
            color = BotanicalChrome.glyph(labelColor),
            fontSize = if (structural) authoredChromeSp(13.5f) else 13.5.sp,
            lineHeight = if (structural) authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current)
                else androidx.compose.ui.unit.TextUnit.Unspecified,
            softWrap = !structural,
            maxLines = if (structural) 1 else Int.MAX_VALUE,
            overflow = if (structural) TextOverflow.Ellipsis else TextOverflow.Clip,
            fontWeight = FontWeight.Medium,
            modifier = Modifier.weight(1f),
        )
        if (pillText.isNotEmpty() && enabled) {
            MirrorRoomMenuPill(pillText, pillStyle)
        }
    }
}

/** Inline choice strip inside the menu (web mute-for / ttl presets). */
@Composable
private fun MirrorMenuStrip(label: String, choices: List<String>, onPick: (String) -> Unit) {
    Column(Modifier.padding(horizontal = 8.dp, vertical = 4.dp)) {
        Text(
            label,
            color = MirrorArt.Faint,
            fontSize = 10.sp,
            fontWeight = FontWeight.Bold,
            letterSpacing = 1.2.sp,
            modifier = Modifier.padding(horizontal = 4.dp, vertical = 4.dp),
        )
        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            for (choice in choices) {
                Box(
                    Modifier
                        .weight(1f)
                        .clip(RoundedCornerShape(8.dp))
                        .background(MirrorArt.White7)
                        .clickable { onPick(choice) }
                        .padding(vertical = 8.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(choice, color = MirrorArt.TextSoft, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                }
            }
        }
    }
}

/**
 * R77 - search-in-conversation sheet, web room-search-page parity: the
 * cached window filters instantly, a debounced (300ms) real
 * GET /api/conversations/{id}/messages?q= reaches BEYOND the loaded window,
 * and every hit row is tappable - it re-anchors the room at that message
 * (the R76 jump machinery). Sender, snippet and stamp per row; honest
 * loading and error rows for the server leg.
 */
private fun app.pulse.domain.model.MessageHit.isLiveRoomSearchHit(now: Long = System.currentTimeMillis()): Boolean =
    id.isNotBlank() && !id.startsWith("local_") && !deleted && !viewOnce && expiresAtEpochMs?.let { it <= now } != true

@Composable
private fun MirrorRoomSearchSheet(
    groupId: String,
    topicId: String?,
    repository: PulseRepository?,
    onOpen: (app.pulse.domain.model.MessageHit) -> Unit,
    onDismiss: () -> Unit,
) {
    var query by remember { mutableStateOf("") }
    val submitted = query.trim()
    val requests = remember(repository, groupId, topicId, submitted) { androidx.compose.runtime.mutableStateListOf("") }
    val pages = remember(repository, groupId, topicId, submitted) {
        androidx.compose.runtime.mutableStateMapOf<String, app.pulse.domain.model.FeedPage<app.pulse.domain.model.MessageHit>>()
    }
    val failures = remember(repository, groupId, topicId, submitted) { androidx.compose.runtime.mutableStateMapOf<String, String>() }
    val retries = remember(repository, groupId, topicId, submitted) { androidx.compose.runtime.mutableStateMapOf<String, Int>() }
    var scopeRejected by remember(repository, groupId, topicId) { mutableStateOf(false) }
    val canRead = !scopeRejected && repository?.attachmentSessionKey() != null
    val inputValid = submitted.isNotEmpty() && submitted.length <= 64
    if (repository != null && canRead && inputValid) {
        for (pageKey in requests) {
            androidx.compose.runtime.key(pageKey) {
                LaunchedEffect(repository, submitted, pageKey, retries[pageKey] ?: 0) {
                    if (pageKey.isEmpty()) delay(320)
                    repository.observeRoomSearchPage(groupId, topicId, submitted, pageKey.ifEmpty { null }).collect { result ->
                        if (!isActive) return@collect
                        val page = result.getOrNull()
                        if (page == null || repository.attachmentSessionKey() == null) {
                            val status = (result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException)?.status
                            if (repository.attachmentSessionKey() == null || status == 403 || status == 404 || status == 410) {
                                scopeRejected = true; pages.clear()
                            } else failures[pageKey] = "Couldn’t confirm this search. Please try again."
                            return@collect
                        }
                        if (scopeRejected) return@collect
                        val index = requests.indexOf(pageKey)
                        if (index < 0) return@collect
                        val prior = requests.take(index).flatMap { pages[it]?.items.orEmpty() }
                        val previousTail = prior.lastOrNull()?.let { MessageHistoryCursor(it.id, it.createdAt) }
                        val newest = page.items.firstOrNull()?.let { MessageHistoryCursor(it.id, it.createdAt) }
                        val known = prior.mapTo(HashSet()) { it.id }
                        val used = requests.take(index + 1)
                        if ((page.nextCursor != null && page.nextCursor in used) ||
                            page.items.any { it.id in known } ||
                            (previousTail != null && newest != null && !newest.precedes(previousTail))) {
                            failures[pageKey] = "Search returned a repeated page. Your earlier results are kept."
                            return@collect
                        }
                        failures.remove(pageKey)
                        pages[pageKey] = page
                    }
                }
            }
        }
    }
    val last = requests.last()
    val busy = canRead && inputValid && pages[last] == null && failures[last] == null
    val next = pages[last]?.nextCursor?.takeIf { it !in requests }
    val currentRows = if (canRead && inputValid) requests.flatMap { pages[it]?.items.orEmpty() }
        .filter { it.isLiveRoomSearchHit() }.distinctBy { it.id } else emptyList()
    Box(
        Modifier.fillMaxSize().background(Color(0x8C000000)).clickable(onClick = onDismiss),
        contentAlignment = Alignment.BottomCenter,
    ) {
        BoxWithConstraints(Modifier.matchParentSize().shellDestinationViewport(null), contentAlignment = Alignment.BottomCenter) {
            val opticalOuter = authoredChromeDp(8f)
            val keepVerticalGutters = maxHeight >= 48.dp + (opticalOuter + 10.dp) * 2
            LazyColumn(
                Modifier.widthIn(max = authoredChromeDp(620f)).fillMaxWidth()
                    .padding(horizontal = opticalOuter, vertical = if (keepVerticalGutters) opticalOuter else 0.dp).heightIn(max = authoredChromeDp(410f)).clip(RoundedCornerShape(16.dp)).background(BotanicalChrome.sheet)
                    .border(1.dp, BotanicalChrome.composerRim, RoundedCornerShape(16.dp))
                    .padding(horizontal = 10.dp, vertical = if (keepVerticalGutters) 10.dp else 0.dp).clickable(enabled = false) {},
            ) {
                item("room-search-input") {
                    Row(
                        Modifier.fillMaxWidth().heightIn(min = 48.dp).clip(CircleShape).background(BotanicalChrome.composerField)
                            .border(1.dp, BotanicalChrome.composerRim, CircleShape).padding(horizontal = 16.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        MirrorLucideIcon("LSearch", tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
                        Box(Modifier.weight(1f), contentAlignment = Alignment.CenterStart) {
                            if (query.isBlank()) {
                                Text(if (topicId == null) "Search this conversation…" else "Search this topic…",
                                    color = BotanicalChrome.faint, fontSize = 14.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            }
                            BasicTextField(
                                value = query, onValueChange = { query = it }, singleLine = true,
                                textStyle = TextStyle(color = MirrorArt.Text, fontSize = 14.sp),
                                cursorBrush = androidx.compose.ui.graphics.SolidColor(MirrorArt.Accent),
                                modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)
                                    .semantics { contentDescription = "Search this conversation" },
                                decorationBox = { field ->
                                    Box(Modifier.fillMaxWidth().heightIn(min = 48.dp), contentAlignment = Alignment.CenterStart) { field() }
                                },
                            )
                        }
                        if (busy) androidx.compose.material3.CircularProgressIndicator(Modifier.size(16.dp), strokeWidth = 2.dp)
                    }
                }
                val hint = when {
                    !canRead -> "Reopen search from this chat."
                    submitted.isEmpty() -> "Enter words or a filename."
                    !inputValid -> "Use 64 characters or fewer."
                    busy && currentRows.isEmpty() -> "Searching the conversation…"
                    !busy && failures[last] == null && next == null && currentRows.isEmpty() -> "No matches found."
                    else -> null
                }
                if (hint != null) item { Text(hint, color = BotanicalChrome.muted, modifier = Modifier.padding(8.dp)) }
                itemsIndexed(currentRows, key = { _, hit -> "message:" + hit.id }) { _, hit ->
                    Column(
                        Modifier.fillMaxWidth().heightIn(min = 48.dp).clip(RoundedCornerShape(10.dp))
                            .clickable(onClickLabel = "Open search result") {
                                if (repository?.attachmentSessionKey() != null && hit.isLiveRoomSearchHit() &&
                                    requests.any { pages[it]?.items?.contains(hit) == true }) onOpen(hit)
                            }
                            .padding(horizontal = 8.dp, vertical = 8.dp),
                    ) {
                        Text(hit.senderName, color = BotanicalChrome.muted, fontWeight = FontWeight.SemiBold, fontSize = 11.sp,
                            maxLines = 1, overflow = TextOverflow.Ellipsis)
                        Text(hit.content.ifBlank { hit.fileName ?: "Attachment" }, color = BotanicalChrome.glyph(MirrorArt.TextSoft),
                            fontSize = 13.sp, maxLines = 3, overflow = TextOverflow.Ellipsis)
                        Text(MirrorRoomStamp(hit.createdAt), color = BotanicalChrome.faint, fontSize = 10.sp)
                    }
                }
                if (failures[last] != null) item {
                    Text(failures[last].orEmpty(), color = BotanicalChrome.muted, modifier = Modifier.padding(8.dp))
                    androidx.compose.material3.TextButton(onClick = {
                        failures.remove(last); retries[last] = (retries[last] ?: 0) + 1
                    }) { Text("Retry") }
                } else if (next != null && canRead) item {
                    androidx.compose.material3.TextButton(onClick = { if (next !in requests) requests.add(next) }) {
                        Text("More results")
                    }
                }
            }
        }
    }
}

/** Pinned messages sheet: the live server pins with unpin actions. */
@Composable
private fun MirrorPinnedSheet(
    messages: List<Message>,
    fetchPinned: suspend () -> List<Message>,
    onUnpin: suspend (Message) -> Result<Unit>,
    onOpen: (Message) -> Unit,
    onDismiss: () -> Unit,
) {
    var pinned by remember { mutableStateOf<List<Message>?>(null) }
    var error by remember { mutableStateOf<String?>(null) }
    var retry by remember { mutableStateOf(0) }
    var busy by remember { mutableStateOf(setOf<String>()) }
    var now by remember { mutableStateOf(System.currentTimeMillis()) }
    val scope = rememberCoroutineScope()
    LaunchedEffect(Unit) { while (true) { now = System.currentTimeMillis(); delay(1_000) } }
    LaunchedEffect(retry) {
        error = null
        try {
            pinned = fetchPinned()
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            error = "Couldn't load pins. Tap to retry."
        }
    }
    Box(
        Modifier
            .fillMaxSize()
            .background(Color(0x8C000000))
            .clickable(onClick = onDismiss),
        contentAlignment = Alignment.BottomCenter,
    ) {
        BoxWithConstraints(Modifier.matchParentSize().shellDestinationViewport(null), contentAlignment = Alignment.BottomCenter) {
            val opticalOuter = authoredChromeDp(8f)
            val keepVerticalGutters = maxHeight >= 48.dp + (opticalOuter + 10.dp) * 2
            Column(
                Modifier
                    .widthIn(max = authoredChromeDp(620f)).fillMaxWidth()
                    .padding(horizontal = opticalOuter, vertical = if (keepVerticalGutters) opticalOuter else 0.dp).heightIn(max = authoredChromeDp(380f))
                    .clip(RoundedCornerShape(16.dp))
                    .background(BotanicalChrome.sheet)
                    .border(1.dp, BotanicalChrome.composerRim, RoundedCornerShape(16.dp))
                    .padding(horizontal = 10.dp, vertical = if (keepVerticalGutters) 10.dp else 0.dp)
                    .clickable(enabled = false) {}
                    .verticalScroll(rememberScrollState()),
            ) {
                Text(
                    "PINNED MESSAGES",
                    color = BotanicalChrome.faint,
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.2.sp,
                    modifier = Modifier.padding(horizontal = 4.dp, vertical = 4.dp),
                )
                error?.let { text ->
                    Text(text, color = MirrorArt.Accent, fontSize = 13.sp,
                        modifier = Modifier.padding(8.dp).clickable(enabled = busy.isEmpty()) { retry++ })
                }
                val list = pinned?.let { reconcileMessageSelection(it, messages, now) { row -> row.pinnedAt != null && !row.viewOnce } }
                when {
                    list == null && error == null -> Text("Loading pins…", color = BotanicalChrome.faint, fontSize = 13.sp, modifier = Modifier.padding(8.dp))
                    list == null -> Unit
                    list.isEmpty() -> Text("Nothing pinned yet", color = BotanicalChrome.faint, fontSize = 13.sp, modifier = Modifier.padding(8.dp))
                    else -> Column {
                        for (message in list) {
                            Row(
                                Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 6.dp),
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Column(Modifier.weight(1f).heightIn(min = 48.dp)
                                    .clickable(enabled = busy.isEmpty() && !message.anon && !message.hasUnrevealedMask,
                                        role = Role.Button, onClickLabel = "Open pinned message") { onOpen(message) }) {
                                    Text(
                                        message.interactionPreview ?: message.body.ifBlank { "Attachment" },
                                        color = BotanicalChrome.glyph(MirrorArt.TextSoft),
                                        fontSize = 13.sp,
                                        maxLines = 2,
                                        overflow = TextOverflow.Ellipsis,
                                    )
                                    Text(MirrorRoomStamp(message.createdAt), color = BotanicalChrome.faint, fontSize = 10.sp)
                                }
                                Box(
                                    Modifier
                                        .size(48.dp)
                                        .clip(CircleShape)
                                        .clickable(enabled = busy.isEmpty(), role = Role.Button, onClickLabel = "Remove reviewed pin") {
                                            busy = busy + message.id
                                            scope.launch {
                                                try {
                                                    onUnpin(message).getOrThrow()
                                                    // Refresh rather than deleting a newer replacement pin locally.
                                                    pinned = fetchPinned()
                                                    error = null
                                                } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                                    throw cancelled
                                                } catch (_: Exception) {
                                                    error = "Couldn’t confirm the current pin. Refresh before trying again."
                                                } finally {
                                                    busy = busy - message.id
                                                }
                                            }
                                        },
                                    contentAlignment = Alignment.Center,
                                ) {
                                    MirrorLucideIcon("LPinOff", tint = MirrorArt.Dim, modifier = Modifier.size(16.dp))
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

internal fun MirrorRoomStamp(iso: String): String =
    runCatching { ROOM_STAMP.format(Instant.parse(iso)) }.getOrDefault("")

/** Measure the editor and its two actions without changing composition or IME focus. */
@Composable
private fun MirrorComposerLayout(modifier: Modifier = Modifier, preferOneRail: Boolean, itemGap: Dp, content: @Composable () -> Unit) {
    val panning = rememberScrollState()
    BoxWithConstraints(modifier, propagateMinConstraints = true) {
        val rail = shortRoomComposerRail(maxWidth, maxHeight, itemGap)
        val frame = if (rail == null) Modifier.fillMaxWidth() else
            Modifier.fillMaxWidth().horizontalScroll(panning).width(rail)
        // Re-measure the same editable node. The real Send remains outside this rail.
        Layout(content = content, modifier = frame,
            measurePolicy = remember(preferOneRail, itemGap, rail != null) {
                mirrorRoomComposerMeasure(preferOneRail, itemGap, canStack = rail == null)
            })
    }
}

/** If two vertical rows cannot fit, the existing controls use one native panning rail. */
internal fun shortRoomComposerRail(width: Dp, height: Dp, gap: Dp): Dp? {
    val twoRails = 96.dp + gap
    val oneRail = 96.dp + 74.dp + gap * 2
    return oneRail.takeIf { height < twoRails && width < oneRail }
}

internal fun mirrorRoomComposerMeasure(preferOneRail: Boolean, itemGap: Dp = 4.dp, canStack: Boolean = true) = MeasurePolicy { children, constraints ->
    val width = if (constraints.hasBoundedWidth) constraints.maxWidth else constraints.constrainWidth(264.dp.roundToPx())
    val gap = itemGap.roundToPx()
    val buttons = listOf(children[0], children[2]).map { child ->
        child.measure(Constraints(maxWidth = width / 2, maxHeight = constraints.maxHeight))
    }
    val railHeight = buttons.maxOf { it.height }
    val inlineEditorWidth = (width - buttons.sumOf { it.width } - 2 * gap).coerceAtLeast(0)
    val separateRail = canStack && roomComposerUsesStack(inlineEditorWidth.toDp().value, 104f * fontScale.coerceAtLeast(1f), preferOneRail)
    val editorWidth = if (separateRail) width else inlineEditorWidth
    val editorMaxHeight = if (separateRail && constraints.hasBoundedHeight) {
        (constraints.maxHeight - railHeight - gap).coerceAtLeast(0)
    } else constraints.maxHeight
    val editor = children[1].measure(Constraints(minWidth = editorWidth, maxWidth = editorWidth, maxHeight = editorMaxHeight))
    val height = constraints.constrainHeight(if (separateRail) editor.height + gap + railHeight else maxOf(editor.height, railHeight))
    layout(width, height) {
        if (separateRail) {
            editor.placeRelative(0, 0)
            buttons.forEachIndexed { index, button ->
                val slot = width / 2
                button.placeRelative(index * slot + (slot - button.width) / 2, (height - button.height).coerceAtLeast(0))
            }
        } else {
            var x = 0
            val baselineHeight = maxOf(editor.height, railHeight)
            listOf(buttons[0], editor, buttons[1]).forEach { child ->
                child.placeRelative(x, (height - baselineHeight) / 2 + (baselineHeight - child.height) / 2)
                x += child.width + gap
            }
        }
    }
}

/** One authored-height header; never add a second rail when a name needs more room. */
@Composable
private fun MirrorChatHeaderLayout(
    modifier: Modifier,
    title: String,
    titleStyle: TextStyle,
    canCall: Boolean,
    paintHeight: Dp,
    itemGap: Dp,
    avatarWidth: Dp,
    avatarGap: Dp,
    content: @Composable RowScope.(showInlineCalls: Boolean) -> Unit,
) {
    val measurer = rememberTextMeasurer()
    BoxWithConstraints(modifier.height(maxOf(48.dp, paintHeight))) {
        val viewportWidth = maxWidth
        val density = LocalDensity.current
        val showCalls = canCall && roomHeaderAllowsInlineCalls(
            innerWidthPx = with(density) { viewportWidth.roundToPx() },
            touchPx = with(density) { 48.dp.roundToPx() },
            itemGapPx = with(density) { itemGap.roundToPx() },
            avatarWidthPx = with(density) { avatarWidth.roundToPx() },
            avatarGapPx = with(density) { avatarGap.roundToPx() },
        ) { widthPx ->
            !measurer.measure(
                text = title,
                style = titleStyle,
                softWrap = false,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                constraints = Constraints(maxWidth = widthPx),
            ).hasVisualOverflow
        }
        Row(
            Modifier.fillMaxSize(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(itemGap),
        ) { content(showCalls) }
    }
}

internal fun roomHeaderAllowsInlineCalls(
    innerWidthPx: Int,
    touchPx: Int,
    itemGapPx: Int,
    avatarWidthPx: Int,
    avatarGapPx: Int,
    titleFits: (Int) -> Boolean,
): Boolean {
    // Three visible call/menu targets plus Back use native target widths; text
    // begins after the same 32dp portrait and 7dp gap at every phone width.
    val titleBudget = innerWidthPx - 4 * touchPx - 2 * itemGapPx - avatarWidthPx - avatarGapPx
    return titleBudget > 0 && titleFits(titleBudget)
}

/** The measured menu and its structural action share exactly the same native target. */
@Composable
internal fun roomStructuralActionHeight(): Dp = maxOf(48.dp, authoredChromeDp(48f))

internal data class RoomMenuViewport(val anchorPx: Int, val paddingPx: Int, val viewportPx: Int)

/** Compose rounds the row, outer anchor and each gutter separately. Budget those real pixels. */
internal fun roomMenuViewport(availablePx: Int, firstRowPx: Int, opticalPadPx: Int,
    preferredAnchorPx: Int, preferredCapPx: Int): RoomMenuViewport {
    val available = availablePx.coerceAtLeast(0)
    val row = firstRowPx.coerceIn(0, available)
    val opticalPad = opticalPadPx.coerceAtLeast(0)
    val pad = if (row == firstRowPx && opticalPad <= (available - row) / 2) opticalPad else 0
    val minimum = row + 2 * pad
    val anchor = preferredAnchorPx.coerceIn(0, available - minimum)
    val preferred = minOf((available * .72).toInt(), preferredCapPx.coerceAtLeast(0))
    val viewport = minOf(available - anchor, maxOf(minimum, preferred))
    return RoomMenuViewport(anchor, pad, viewport)
}

/** During IME animation a short window can show one complete real menu target. */
internal fun roomHeaderMenuAnchor(available: Dp, verticalPad: Dp = 6.dp, preferred: Dp = 60.dp): Dp =
    (available - 48.dp - verticalPad * 2).coerceIn(0.dp, preferred)

@Composable
private fun MirrorExpandedAlbumControl(count: Int, mine: Boolean, isGroup: Boolean, onCollapse: () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(start = if (!mine && isGroup) 30.dp else 0.dp),
        horizontalArrangement = if (mine) Arrangement.End else Arrangement.Start) {
        Row(Modifier.widthIn(max = 240.dp).heightIn(min = 48.dp).clip(RoundedCornerShape(14.dp))
            .background(BotanicalChrome.groupSurface)
            .clickable(role = Role.Button, onClickLabel = "Collapse $count photos", onClick = onCollapse)
            .semantics { contentDescription = "Collapse $count photos"; stateDescription = "Expanded" }
            .padding(horizontal = 10.dp, vertical = 7.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(7.dp)) {
            MirrorLucideIcon("LImage", tint = BotanicalChrome.accent, modifier = Modifier.size(17.dp))
            Text("$count photos", color = BotanicalChrome.text, fontSize = 13.sp, lineHeight = 17.sp)
            MirrorLucideIcon("LChevronUp", tint = BotanicalChrome.muted, modifier = Modifier.size(15.dp))
        }
    }
}

@Composable
private fun MirrorRoomPhotoStack(
    photos: List<Message>, nativeMaterial: Boolean, mine: Boolean, senderAvatar: String?, showSender: Boolean,
    referenceRail: Boolean, atClusterTail: Boolean, deliveryCue: app.pulse.ui.RoomMotionCue?,
    receipt: MirrorReceipt?, onExpand: () -> Unit,
) {
    val first = photos.first()
    val drawn = remember(first.conversationId, photos.take(3).map { it.id to it.imagePath }) {
        androidx.compose.runtime.mutableStateMapOf<String, Boolean>()
    }
    val reactions = photos.flatMap { photo -> groupReactions(photo, "") }
        .groupingBy { it.emoji }.fold(0) { count, chip -> count + chip.count }
    val policy = app.pulse.ui.media.LocalChatPhotoDownload.current
    val network = app.pulse.ui.media.LocalChatUnmetered.current
    val boardWidth = if (photos.size == 2) 212.dp else ReferenceMeasure.albumWidth
    val boardHeight = if (photos.size == 2) 160.dp else ReferenceMeasure.albumHeight
    Column(
        Modifier.fillMaxWidth().padding(top = if (showSender || mine) 8.dp else 3.dp, bottom = 2.dp),
        horizontalAlignment = if (mine) Alignment.End else Alignment.Start,
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        if (referenceRail && showSender) {
            Text(first.displayAuthorName, modifier = Modifier.padding(start = 30.dp), color = BotanicalChrome.text,
                fontSize = 11.sp, fontWeight = FontWeight.Medium)
        } else if (!mine && showSender) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                MirrorAvatar(first.authorName, first.senderColor, false, "", false, false, 20, 10,
                    photo = senderAvatar, avatarSubject = first.authorId)
                Text(first.authorName, color = BotanicalChrome.accent, fontSize = 11.sp, fontWeight = FontWeight.Medium)
            }
        }
        Row(verticalAlignment = Alignment.Bottom) {
            if (referenceRail) {
                Box(Modifier.width(30.dp).padding(bottom = 4.dp)) {
                    if (atClusterTail) MirrorAvatar(first.displayAuthorName, first.senderColor, false, "", false, false, 24, 12,
                        photo = senderAvatar, avatarSubject = first.authorId)
                }
            }
            BoxWithConstraints(
                Modifier.padding(start = if (!referenceRail && !mine && showSender) 30.dp else 0.dp)
                    .widthIn(max = boardWidth).fillMaxWidth()
                    .aspectRatio(boardWidth / boardHeight)
                    .roomDeliveryInk(deliveryCue)
                    .clickable(role = Role.Button, onClickLabel = "Expand ${photos.size} photos", onClick = onExpand)
                    .semantics {
                        val count = reactions.values.sum()
                        contentDescription = "Album of ${photos.size} photos, ${drawn.size} thumbnails loaded" +
                            if (count > 0) ", $count reactions" else ""
                        stateDescription = "Collapsed"
                    },
            ) {
                val paired = photos.size == 2
                val photoWidth = maxWidth * if (paired) .53f else .445f
                val coverHeight = NativePhoneDesign.albumCoverHeight(maxWidth, boardWidth)
                val corner = RoundedCornerShape(NativePhoneDesign.albumCorner(maxWidth, boardWidth))
                for (index in (0 until minOf(3, photos.size)).reversed()) {
                    val message = photos[index]
                    val alignment = when (index) {
                        0 -> if (paired) Alignment.TopEnd else Alignment.TopCenter
                        1 -> Alignment.CenterStart
                        else -> Alignment.CenterEnd
                    }
                    Box(
                        Modifier.align(alignment).offset(x = if (!paired) 0.dp else maxWidth * (if (index == 0) -.11f else .08f))
                            .width(photoWidth).height(if (index == 0) coverHeight else coverHeight * .86f)
                            .clearAndSetSemantics {} // the whole fan is a single Expand button
                            .graphicsLayer { rotationZ = if (index == 1) -6f else if (index == 2) 6f else 0f }
                            .clip(corner).background(BotanicalChrome.panel).border(1.dp, BotanicalChrome.border, corner),
                        contentAlignment = Alignment.Center,
                    ) {
                        MirrorLucideIcon("LImage", tint = BotanicalChrome.muted, modifier = Modifier.size(17.dp))
                        if (policy == "any" || (policy == "unmetered" && network.eligible)) {
                            key(message.id, network.revision.takeIf { policy == "unmetered" }) {
                                app.pulse.feature.chat.ReviewedChatPhoto(
                                    message, policy == "unmetered", {}, "Shared photo ${index + 1} of ${photos.size}",
                                    ContentScale.Crop, Modifier.fillMaxSize(),
                                    onThumbnailDrawn = { visible ->
                                        if (visible) drawn[message.id] = true else drawn.remove(message.id)
                                    },
                                )
                            }
                        }
                        if (index == 0) {
                            Text(if (paired) "+1 photo" else "+${photos.size - 1} photos", color = Color.White, fontSize = 11.sp, lineHeight = 14.sp,
                                fontWeight = FontWeight.SemiBold,
                                modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 6.dp)
                                    .background(Color(0xB0191513), CircleShape).padding(horizontal = 7.dp, vertical = 4.dp))
                        }
                    }
                }
                if (reactions.isNotEmpty()) {
                    Row(
                        Modifier.align(Alignment.BottomEnd).padding(end=4.dp).clearAndSetSemantics {},
                        horizontalArrangement = Arrangement.spacedBy(3.dp, Alignment.End),
                    ) {
                        reactions.entries.take(3).forEach { (reaction, count) ->
                            Row(
                                Modifier.background(BotanicalChrome.panel, CircleShape).padding(horizontal = 6.dp, vertical = 3.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(3.dp),
                            ) {
                                val glyph = MirrorReactions.glyphOf(reaction)
                                val ink = if (reaction=="heart") Color(0xFFF27679) else BotanicalChrome.accent
                                if (glyph.startsWith("P")) MirrorPhosphorIcon(glyph, ink, Modifier.size(12.dp))
                                else MirrorLucideIcon(glyph, ink, Modifier.size(12.dp))
                                Text(count.toString(), color = BotanicalChrome.text, fontSize = 10.sp)
                            }
                        }
                        val remaining = reactions.entries.drop(3).sumOf { it.value }
                        if (remaining > 0) {
                            Text("+$remaining", color = BotanicalChrome.text, fontSize = 10.sp,
                                modifier = Modifier.background(BotanicalChrome.panel, CircleShape).padding(horizontal = 6.dp, vertical = 3.dp))
                        }
                    }
                }
            }
        } // Incoming author rail and fan
        if (atClusterTail) {
            MirrorMessageMeta(
                timestamp = MirrorRoomTimeLabel(photos.last().createdAt), receipt = receipt, confirmation = null, nativeMaterial = nativeMaterial,
                modifier = Modifier.padding(start = if (referenceRail) 30.dp else 4.dp, end = 4.dp),
            )
        }
    }
}

@Composable
private fun MirrorRoomHeaderIcon(glyph: String, description: String, targetDp: Int = 44, onClick: () -> Unit = {}) {
    Box(
        Modifier
            .size(targetDp.dp)
            .clip(CircleShape)
            .clickable(role = androidx.compose.ui.semantics.Role.Button, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        MirrorLucideIcon(glyph, tint = BotanicalChrome.text, modifier = Modifier.size(authoredChromeDp(17f)), description = description)
    }
}

/** Quick phrases remain one review; short native windows scroll the actual editor, not just its list. */
@OptIn(androidx.compose.foundation.ExperimentalFoundationApi::class)
@Composable
private fun MirrorPhraseManager(
    phrases: List<QuickPhrase>,
    busy: Boolean,
    onAdd: (String, () -> Unit) -> Unit,
    onEdit: (QuickPhrase, String, () -> Unit) -> Unit,
    onDelete: (QuickPhrase) -> Unit,
    onDismiss: () -> Unit,
) {
    var draft by remember { mutableStateOf("") }
    val accent = BotanicalChrome.accent
    var editing by remember { mutableStateOf<QuickPhrase?>(null) }
    var deleting by remember { mutableStateOf<QuickPhrase?>(null) }
    val canSave = !busy && draft.isNotBlank() && (editing != null || phrases.size < 12)
    val editorVisibility = remember { androidx.compose.foundation.relocation.BringIntoViewRequester() }
    androidx.activity.compose.BackHandler(onBack = onDismiss)
    LaunchedEffect(editing) { if (editing != null) editorVisibility.bringIntoView() }

    deleting?.let { phrase ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { deleting = null }, title = { Text("Delete phrase?") }, text = {
                Box(Modifier.heightIn(max = authoredChromeDp(200f)).verticalScroll(rememberScrollState())) {
                    Text(phrase.text)
                }
            },
            confirmButton = {
                androidx.compose.material3.TextButton(enabled = !busy,
                    modifier = Modifier.heightIn(min = 48.dp), onClick = { deleting = null; onDelete(phrase) }) { Text("Delete") }
            },
            dismissButton = {
                androidx.compose.material3.TextButton(modifier = Modifier.heightIn(min = 48.dp),
                    onClick = { deleting = null }) { Text("Cancel") }
            },
        )
    }
    Box(
        Modifier.fillMaxSize().background(Color(0x8C000000)).clickable(onClick = onDismiss)
            .clearAndSetSemantics { },
    )
    // The independent scrim must not erase the sheet's accessibility nodes.
    BoxWithConstraints(
        Modifier.fillMaxSize().shellDestinationViewport(null),
        contentAlignment = Alignment.BottomCenter,
    ) {
        val outer = authoredChromeDp(16f)
        val inner = authoredChromeDp(10f)
        val spacing = roomPhraseVerticalSpacing(maxHeight, outer, inner)
        val corner = RoundedCornerShape(authoredChromeDp(16f))
        val paintedFieldHeight = authoredChromeDp(32f)
        val touchHeight = maxOf(48.dp, paintedFieldHeight)
        val inPlate = (touchHeight - paintedFieldHeight) * .5f
        Column(
            Modifier.widthIn(max = authoredChromeDp(620f)).fillMaxWidth()
                .padding(horizontal = outer, vertical = spacing.first)
                .heightIn(max = authoredChromeDp(380f)).clip(corner)
                .background(BotanicalChrome.sheet).border(authoredChromeDp(1f), MirrorArt.Hairline, corner)
                .clickable(enabled = false) { }
                .semantics {
                    paneTitle = "Quick phrases"
                    customActions = listOf(CustomAccessibilityAction("Close quick phrases") { onDismiss(); true })
                }
                .padding(horizontal = inner, vertical = spacing.second)
                .verticalScroll(rememberScrollState()),
        ) {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = authoredChromeDp(4f), vertical = authoredChromeDp(6f)),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text("QUICK PHRASES", color = BotanicalChrome.muted, fontSize = authoredChromeSp(10f),
                    fontWeight = FontWeight.Bold, letterSpacing = authoredChromeSp(1.2f), softWrap = false,
                    maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
                Text("${phrases.size}/12", color = BotanicalChrome.muted, fontSize = authoredChromeSp(10f),
                    fontWeight = FontWeight.SemiBold, softWrap = false, maxLines = 1)
            }
            for (phrase in phrases) {
                key(phrase.id) {
                    BoxWithConstraints(Modifier.fillMaxWidth().padding(horizontal = authoredChromeDp(6f), vertical = authoredChromeDp(4f))) {
                        val label: @Composable (Modifier) -> Unit = { modifier ->
                            Text(phrase.text, color = MirrorArt.TextSoft, fontSize = 12.5.sp,
                                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = modifier)
                        }
                        val actions: @Composable () -> Unit = {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                androidx.compose.material3.TextButton(enabled = !busy,
                                    modifier = Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp),
                                    onClick = { editing = phrase; draft = phrase.text }) {
                                    Text("Edit", color = accent, fontSize = authoredChromeSp(11f), softWrap = false, maxLines = 1)
                                }
                                PhoneOpticalIconTarget(24f, "Delete phrase", enabled = !busy,
                                    onClick = { deleting = phrase }, paint = Modifier.clip(CircleShape)) {
                                    MirrorLucideIcon("LX", tint = MirrorArt.Faint, modifier = Modifier.size(authoredChromeDp(14f)))
                                }
                            }
                        }
                        if (maxWidth >= maxOf(156.dp, authoredChromeDp(148f))) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                label(Modifier.weight(1f))
                                actions()
                            }
                        } else {
                            Column {
                                label(Modifier.fillMaxWidth())
                                Box(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState())) { actions() }
                            }
                        }
                    }
                }
            }
            if (phrases.isEmpty()) Text(
                "No phrases yet - save the lines you send often, then tap them above the composer.",
                color = BotanicalChrome.muted, fontSize = 11.5.sp, lineHeight = 16.sp,
                modifier = Modifier.padding(horizontal = authoredChromeDp(4f), vertical = authoredChromeDp(6f)),
            )
            if (editing != null) androidx.compose.material3.TextButton(enabled = !busy,
                modifier = Modifier.heightIn(min = 48.dp), onClick = { editing = null; draft = "" }) {
                Text("Cancel edit", fontSize = authoredChromeSp(12f), maxLines = 1, softWrap = false)
            }

            Row(Modifier.fillMaxWidth().padding(top = authoredChromeDp(4f)),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f))) {
                BasicTextField(
                    value = draft,
                    onValueChange = { if (it.length <= 120) draft = it },
                    textStyle = TextStyle(color = MirrorArt.Text, fontSize = 12.5.sp),
                    cursorBrush = androidx.compose.ui.graphics.SolidColor(accent),
                    modifier = Modifier.weight(1f).heightIn(min = touchHeight).bringIntoViewRequester(editorVisibility)
                        .mirrorRoomPillInk(BotanicalChrome.field, authoredChromeDp(16f), inPlate)
                        .semantics { contentDescription = "Phrase" },
                    maxLines = 1,
                    decorationBox = { field ->
                        Box(Modifier.fillMaxWidth().heightIn(min = touchHeight).padding(horizontal = authoredChromeDp(12f)),
                            contentAlignment = Alignment.CenterStart) {
                            if (draft.isBlank()) Text("Add a phrase…", color = BotanicalChrome.muted, fontSize = authoredChromeSp(12.5f),
                                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.clearAndSetSemantics {})
                            field()
                        }
                    },
                )
                Box(
                    Modifier.sizeIn(minWidth = 48.dp, minHeight = touchHeight)
                        .mirrorRoomPillInk(if (canSave) accent else BotanicalChrome.field, authoredChromeDp(16f), inPlate)
                        .clickable(enabled = canSave, role = Role.Button) {
                            val text = draft.trim()
                            if (text.isNotEmpty()) {
                                val selected = editing
                                val clear: () -> Unit = { if (draft.trim() == text && editing == selected) { draft = ""; editing = null } }
                                if (selected == null) onAdd(text, clear) else onEdit(selected, text, clear)
                            }
                        }.padding(horizontal = authoredChromeDp(14f)),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(if (editing == null) "Save" else "Update", color = if (canSave) app.pulse.ui.pulseInkOnAccent(accent) else BotanicalChrome.muted,
                        fontSize = authoredChromeSp(11.5f), fontWeight = FontWeight.SemiBold, softWrap = false, maxLines = 1)
                }
            }
        }
    }
}

internal fun roomPhraseVerticalSpacing(height: Dp, opticalOuter: Dp, opticalInner: Dp): Pair<Dp,Dp> =
    if (height >= 48.dp + (opticalOuter + opticalInner) * 2) opticalOuter to opticalInner else 0.dp to 0.dp

/** Time and status are secondary and do not resize the content bubble or
 * shift its aligned edge as a queued transport row becomes canonical. */
@Composable
@OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
private fun MirrorMessageMeta(
    timestamp: String,
    receipt: MirrorReceipt?,
    confirmation: Float?,
    modifier: Modifier = Modifier,
    nativeMaterial: Boolean = false,
    pinned: Boolean = false,
    edited: Boolean = false,
    seenLabel: String = "Seen",
) {
    if (timestamp.isEmpty() && receipt == null && !pinned && !edited) return
    val metadataInk = if (nativeMaterial) ReferenceRoomInk.caption else BotanicalChrome.muted
    androidx.compose.foundation.layout.FlowRow(
        modifier = modifier.padding(top = 3.dp),
        horizontalArrangement = Arrangement.spacedBy(5.dp),
    ) {
        if (pinned) MirrorLucideIcon("LPin", tint = metadataInk,
            modifier = Modifier.size(12.dp), description = "Pinned")
        if (edited) Text("Edited", color = metadataInk, fontSize = 11.sp, lineHeight = 14.sp)
        if (timestamp.isNotEmpty()) Text(timestamp, color = metadataInk,
            fontSize = 11.sp, lineHeight = 14.sp, fontWeight = FontWeight.Medium)
        if (receipt != null) {
            val (icon, label) = when (receipt) {
                MirrorReceipt.Pending -> "LClock" to "Pending"
                MirrorReceipt.Queued -> "LClock" to "Queued"
                MirrorReceipt.Rejected -> "LTriangleAlert" to "Not sent, kept in outbox"
                MirrorReceipt.Sent -> "LCheck" to "Sent"
                MirrorReceipt.Seen -> "LCheckCheck" to seenLabel
            }
            val ink = if (receipt == MirrorReceipt.Seen || receipt == MirrorReceipt.Rejected) (if (nativeMaterial) ReferenceRoomInk.receipt else BotanicalChrome.accent)
                else metadataInk
            Box(Modifier.size(16.dp), contentAlignment = Alignment.Center) {
                val motion = if (receipt == MirrorReceipt.Seen && confirmation != null)
                    Modifier.roomConfirmationInk(confirmation) else Modifier
                MirrorLucideIcon(icon, tint = ink, modifier = Modifier.size(14.dp).then(motion), description = label)
            }
        }
    }
}

/** A native conversation row; special content keeps its own guarded renderer. */
@Composable
@OptIn(androidx.compose.foundation.ExperimentalFoundationApi::class)
private fun MirrorBubbleRow(
    privateConversationId: String?,
    paidLook: PaidChatLook?,
    nativeMaterial: Boolean,
    message: Message,
    mine: Boolean,
    head: Boolean,
    tail: Boolean,
    receipt: MirrorReceipt?,
    isGroup: Boolean,
    viewerId: String,
    viewerName: String,
    memberNames: List<String>,
    seenLabel: String,
    deliveryCue: app.pulse.ui.RoomMotionCue?,
    confirmationScope: String?,
    visualReview: Boolean,
    soundPlaybackAllowed: () -> Boolean,
    ownDeleteCue: app.pulse.ui.OwnDeleteCue?,
    onOpenMenu: () -> Unit,
    onViewOnce: () -> Unit,
    onOpenPhoto: () -> Unit,
    onVote: (String) -> Unit,
    onClosePoll: (() -> Unit)? = null,
    onToggleReaction: (String, String) -> Unit,
    onOpenQuote: (() -> Unit)? = null,
    replyCount: Int = 0,
    onOpenThread: (() -> Unit)? = null,
    onOpenRetainedThread: (() -> Unit)? = null,
    // R74 - swipe-to-reply trigger + the effect-origin registration
    onReply: () -> Boolean,
    replyGestureScope: Any,
    registerRect: (Rect) -> Unit = {},
    repository: PulseRepository? = null,
    onRematch: () -> Unit = {},
    verificationBadge: app.pulse.domain.model.VerificationBadge? = null,
    maskAuthorName: String? = null,
    maskQuoteAuthorName: String? = null,
    senderAvatar: String? = null,
) {
    val inlineAccent = BotanicalChrome.accent
    val incomingInk = BotanicalChrome.text
    val raisedContrast = app.pulse.ui.LocalPulseHighContrast.current
    val colorLook = paidLook?.takeIf {
        mine && !raisedContrast && message.kind == Message.Kind.TEXT && message.deletedAt == null &&
            message.mask == null && !message.anon && !message.viewOnce && interactiveMessageEffect(message) == null
    }
    val bareSticker = message.kind == Message.Kind.STICKER && !message.isDeleted && !message.viewOnce && message.replyToId == null
    val outgoingInk = if (bareSticker) BotanicalChrome.text else colorLook?.ink ?: BotanicalChrome.outgoingInk
    val unavailableArt = message.queuedInteractionLabel(viewerId) ?: message.unavailableInteraction()
    val interactiveEffect = if (unavailableArt == null) interactiveMessageEffect(message) else null
    // A same-window visual review still has window focus. Do not keep a live
    // row's prior replay, audio or armed gesture running underneath it.
    val pausedEffect = if (!visualReview) null else when {
        message.mayPresentWhisperline(privateConversationId) -> "Private chat note"
        interactiveEffect == "magic" -> "Magic message"
        interactiveEffect == "explosive" -> "Explosive letters"
        interactiveEffect == "soundword" -> "SoundWord message"
        interactiveEffect == "emoji_pop" || interactiveEffect == EmojiBurstStyle.Wire -> "Explosive emoji"
        else -> null
    }
    var stageRequested by remember(message.conversationId, message.id, message.editedAt, message.body) { mutableStateOf(false) }
    LaunchedEffect(visualReview) { if (visualReview) stageRequested = false }
    val roomStage = !visualReview && stageRequested && interactiveEffect == "explosive"
    val artworkClaimsSwipe = roomStage || (interactiveEffect == "whisperline" &&
        message.mayPresentWhisperline(privateConversationId) && !app.pulse.ui.LocalPulseReducedMotion.current &&
        !app.pulse.ui.LocalPulseGentleMotion.current)
    val magicSwipeReserved = artworkClaimsSwipe || if (interactiveEffect == "magic") {
        app.pulse.ui.media.MagicGestureDeviceSettings.observe().value.swipe
    } else false
    val tombstoneInk = app.pulse.ui.rememberRoomConfirmationMotion(message.id, !mine && message.deletedAt != null, confirmationScope)
    val seenInk = app.pulse.ui.rememberRoomConfirmationMotion(message.id, receipt == MirrorReceipt.Seen, confirmationScope)
    val reduced = app.pulse.ui.LocalPulseReducedMotion.current
    val rtl = androidx.compose.ui.platform.LocalLayoutDirection.current == androidx.compose.ui.unit.LayoutDirection.Rtl
    // R74 - effect origin registration (web data-mid querySelector): report
    // this row's live geometry so a payload effect can burst from the bubble.
    BoxWithConstraints(
        Modifier
            .fillMaxWidth()
            .onGloballyPositioned { registerRect(it.boundsInRoot()) },
    ) {
    Row(
        Modifier
            .fillMaxWidth()
            .padding(top = if (head) 10.dp else 3.dp),
        verticalAlignment = Alignment.Bottom,
    ) {
        // Keep one 30dp author rail. Ordinary groups identify the first bubble
        // by name and the final bubble by avatar; private variants retain their
        // own guarded head presentation without bridging identity boundaries.
        if (!mine && isGroup && !roomStage) {
            if (tail) {
                Box(Modifier.padding(end = 6.dp, bottom = 16.dp)) {
                    val mask = message.mask?.takeIf { it.isValid() }
                    if (mask != null) MirrorMaskGlyph(mask.avatar) else MirrorAvatar(
                        name = message.displayAuthorName,
                        color = message.senderColor.takeIf { !message.hasUnrevealedMask },
                        isGroup = false,
                        groupId = "",
                        online = false,
                        showPresence = false,
                        sizeDp = 24,
                        cornerDp = 12,
                        photo = senderAvatar.takeUnless { message.hasUnrevealedMask || message.anon || message.isDeleted },
                        avatarSubject = message.authorId,
                    )
                }
            } else {
                Spacer(Modifier.width(30.dp))
            }
        }
        BoxWithConstraints(Modifier.weight(1f)) {
            val spaceFraction = if (LocalDensity.current.fontScale >= 1.25f) .91f else .80f
            val bubbleMax = if (roomStage) maxWidth else minOf(maxWidth * spaceFraction, 480.dp)
            val reactionChips = groupReactions(message, viewerId)
            val mentionsMe = mirrorMentionsViewer(message.body, viewerName) && message.deletedAt == null
            val isImage = message.kind == Message.Kind.IMAGE && message.imagePath != null && message.deletedAt == null
            // R74 - self-contained cards (web plainChrome L7400): red packet +
            // game boards render WITHOUT bubble chrome, taps belong to the card.
            val redPacketInfo = if (message.kind == Message.Kind.RED_PACKET) mirrorParseRedPacketPayload(message.payload) else null
            val gameInfo = if (message.kind == Message.Kind.GAME) mirrorParseGamePayload(message.payload) else null
            val isCard = message.deletedAt == null && (redPacketInfo != null || gameInfo != null)
            val haptics = LocalHapticFeedback.current
            // R74 - swipe-to-reply (web chat-room L7424-7451): drag the bubble
            // toward the center past the 28dp threshold to reply; the Reply
            // hint fades in with the drag; the bubble springs back on release.
            // Plain offset state + a state-driven settle spring: no suspend
            // calls inside the drag lambda (it is not a coroutine context).
            var swipeDragPx by remember(message.id) { androidx.compose.runtime.mutableFloatStateOf(0f) }
            var swipeDragging by remember(message.id) { mutableStateOf(false) }
            val swipeSettle by animateFloatAsState(
                targetValue = if (swipeDragging) swipeDragPx else 0f,
                animationSpec = if (reduced) androidx.compose.animation.core.snap() else MirrorMotion.snappy(),
                label = "swipeSettle",
            )
            val swipeX = if (magicSwipeReserved || message.isDeleted) 0f else if (swipeDragging) swipeDragPx else swipeSettle
            val swipeThreshold = with(LocalDensity.current) { 28.dp.toPx() }
            val swipeClamp = with(LocalDensity.current) { 64.dp.toPx() }
            val swipeToward = if (mine) -swipeX else swipeX
            val hintAlpha = ((swipeToward - 4f) / (swipeThreshold - 4f)).coerceIn(0f, 1f)
            val hintScale = (0.5f + (swipeToward / swipeThreshold) * 0.6f).coerceIn(0.5f, 1.1f)
            Column(
                Modifier.fillMaxWidth(),
                horizontalAlignment = if (mine) Alignment.End else Alignment.Start,
            ) {
                Box(Modifier.fillMaxWidth()) {
                // R74 - reply hint (web hintOpacity/hintScale L7424-7432):
                // revealed from under the edge as the bubble slides toward it
                if (hintAlpha > 0.02f) {
                    Box(
                        Modifier
                            .align(if (mine) Alignment.CenterEnd else Alignment.CenterStart)
                            .graphicsLayer {
                                alpha = hintAlpha
                                scaleX = hintScale
                                scaleY = hintScale
                            },
                    ) {
                        MirrorLucideIcon("LCornerDownRight", tint = MirrorArt.Accent2, modifier = Modifier.size(18.dp))
                    }
                }
                // bubble block - tap AND long-press open the web action panel;
                // double-tap fires the heart reaction (web L7558-7563)
                // R74: self-contained cards drop the chrome AND the tap-to-open
                // panel - their taps belong to the card (web data-card-interactive).
                // R87 - the block MUST align inside the full-width Box: own
                // bubbles right, incoming left (web justify-end/justify-start).
                Column(
                    Modifier
                        .align(if (mine) Alignment.CenterEnd else Alignment.CenterStart)
                        .widthIn(max = if (isCard) 304.dp else bubbleMax)
                        .roomDeliveryInk(deliveryCue)
                        .offset { androidx.compose.ui.unit.IntOffset(swipeX.roundToInt(), 0) }
                        .then(
                            if (isCard || bareSticker) {
                                Modifier
                            } else {
                                Modifier
                                    .clip(mirrorBubbleShapeOf(mine, message.isDeleted, head, tail))
                                    .then(if (colorLook != null) Modifier.background(colorLook.brush())
                                          else Modifier.mirrorBubbleBackground(mine, message.isDeleted, nativeMaterial))
                            },
                        )
                        .then(if (mentionsMe && !isCard && !bareSticker) Modifier.border(
                            1.dp, inlineAccent.copy(alpha = 0.68f), mirrorBubbleShapeOf(mine, deleted = false, head = head, tail = tail),
                        ) else Modifier)
                        .then(
                            if (isCard || message.isDeleted) Modifier else Modifier.combinedClickable(
                                onClickLabel = "Open message actions", onLongClickLabel = "Show message actions",
                                onClick = onOpenMenu,
                                onLongClick = { haptics.performHapticFeedback(HapticFeedbackType.LongPress); onOpenMenu() },
                                onDoubleClick = { onToggleReaction(message.id, "heart") },
                            ),
                        )
                        .then(
                            if (isCard || bareSticker) {
                                Modifier
                            } else {
                                Modifier.padding(
                                    horizontal = if (isImage) 4.dp else 12.dp,
                                    vertical = if (isImage) 4.dp else 8.dp,
                                )
                            },
                        )
                        // R74 - the horizontal drag gesture (web drag="x"
                        // constraints ±64, snapToOrigin, threshold 28)
                        .pointerInput(
                            replyGestureScope, message.id, message.createdAt, message.editedAt,
                            message.authorId, message.topicId, message.deletedAt, message.expiresAtEpochMs,
                            message.kind, message.viewOnce, mine, rtl, magicSwipeReserved,
                        ) {
                            if (magicSwipeReserved || message.isDeleted) return@pointerInput
                            fun resetReplyDrag() {
                                swipeDragging = false
                                swipeDragPx = 0f
                            }
                            try {
                                detectHorizontalDragGestures(
                                    onDragEnd = {
                                        val toward = if (mine) -swipeDragPx else swipeDragPx
                                        if (toward >= swipeThreshold && onReply()) {
                                            haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                        }
                                        resetReplyDrag()
                                    },
                                    onDragCancel = { resetReplyDrag() },
                                ) { change, dragAmount ->
                                    change.consume()
                                    swipeDragging = true
                                    swipeDragPx = (swipeDragPx + mirrorLogicalDrag(dragAmount, rtl))
                                        .coerceIn(-swipeClamp, swipeClamp)
                                }
                            } finally {
                                // Modifier replacement cancels the whole pointer coroutine;
                                // it need not deliver detectHorizontalDragGestures' callback.
                                resetReplyDrag()
                            }
                        },
                ) {
                    if (message.deletedAt != null) {
                        Text(
                            "This message was deleted",
                            modifier = Modifier.roomConfirmationInk(tombstoneInk, tombstone = true).ownDeleteInk(ownDeleteCue, confirmationScope!=null),
                            color = MirrorArt.Faint,
                            fontSize = 13.sp,
                            lineHeight = 17.sp,
                            fontStyle = FontStyle.Italic,
                        )
                        onOpenRetainedThread?.let { open ->
                            androidx.compose.material3.TextButton(onClick = open) { Text("View previous replies") }
                        }
                    } else {
                        // R54-c: sender name is the FIRST LINE INSIDE the
                        // incoming group bubble
                        val maskPresentation = message.mask?.takeIf { it.isValid() }
                        if (maskPresentation != null && !mine && repository != null && message.kind == Message.Kind.TEXT) {
                            MaskReportControl(repository, viewerId, message, maskPresentation.id, incomingInk)
                        }
                        if (maskPresentation != null && (mine || head)) {
                            Text(
                                maskAuthorName ?: (maskPresentation.alias + " · " + maskPresentation.avatar.replaceFirstChar { it.uppercase() }),
                                color = if (mine) outgoingInk else MirrorArt.TextSoft,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold,
                                modifier = Modifier.padding(bottom = 2.dp),
                                maxLines = 1,
                            )
                        } else if (message.integrationLabel != null) {
                            Text(message.integrationLabel.orEmpty(), color = MirrorArt.Accent2, fontSize = 10.sp, fontWeight = FontWeight.SemiBold,
                                modifier = Modifier.padding(bottom = 2.dp))
                        } else if (!mine && isGroup && head) {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(5.dp),
                                modifier = Modifier.padding(bottom = 2.dp),
                            ) {
                                Text(
                                    message.displayAuthorName,
                                    color = MirrorArt.TextSoft,
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.SemiBold,
                                    lineHeight = 15.sp,
                                    maxLines = 1,
                                )
                                if (!message.anon) MirrorVerifiedMark(verificationBadge)
                            }
                        }
                        if (replyCount != 0 && onOpenThread != null) {
                            Text(if (replyCount < 0) "View replies" else if (replyCount == 1) "1 reply" else "$replyCount replies",
                                color = if (mine) outgoingInk else inlineAccent, fontSize = 11.sp,
                                modifier = Modifier.heightIn(min = 34.dp)
                                    .clickable(role = Role.Button, onClickLabel = "Open thread", onClick = onOpenThread)
                                    .padding(vertical = 7.dp))
                        }
                        if (message.visibleQuote()?.content != null || message.visibleQuote()?.senderName != null) {
                            MirrorReplyQuote(
                                author = maskQuoteAuthorName ?: message.visibleQuote()?.senderName.orEmpty().ifBlank { "Unknown" },
                                body = message.visibleQuote()?.content.orEmpty().replace(Regex("\\s+"), " ").take(120),
                                mine = mine,
                                strongerInk = if (raisedContrast || colorLook != null) (if (mine) outgoingInk else incomingInk) else null,
                                modifier = Modifier.padding(bottom = 4.dp),
                                onOpen = onOpenQuote,
                            )
                        }
                        // R73 - the full wire-kind renderers (web bubble switch):
                        // poll tallies, stamps, location pins, voice waveform
                        // players, document cards, images, plain text.
                        when {
                            unavailableArt != null -> Text(unavailableArt, color = if (mine) outgoingInk else incomingInk)
                            pausedEffect != null -> Text(pausedEffect, color = if (mine) outgoingInk else incomingInk)
                            message.viewOnce && mine && message.imagePath == "/api/messages/${message.id}/view-once" -> {
                                Text(if (message.viewedAt == null) "View-once photo sent" else "Photo opened",
                                    color = MirrorArt.TextSoft, fontSize = 13.sp, modifier = Modifier.padding(12.dp))
                            }
                            message.viewOnce && !mine -> {
                                Text(if (message.viewedAt != null) "Photo opened" else "View-once photo · Tap to open",
                                    color = MirrorArt.TextSoft, fontSize = 13.sp,
                                    modifier = Modifier.padding(12.dp).clickable(enabled = message.viewedAt == null, onClick = onViewOnce))
                            }
                            // R74 - self-contained cards (web plainChrome branch)
                            redPacketInfo != null -> {
                                MirrorRedPacketBubble(
                                    packetId = redPacketInfo.packetId,
                                    viewerId = viewerId,
                                    mine = mine,
                                    senderName = message.displayAuthorName,
                                    repository = repository!!,
                                )
                            }
                            gameInfo != null -> {
                                MirrorTicTacToeCard(
                                    matchId = gameInfo.matchId,
                                    viewerId = viewerId,
                                    repository = repository!!,
                                    onRematch = onRematch,
                                )
                            }
                            message.kind == Message.Kind.POLL && message.poll != null -> {
                                MirrorPollBubble(
                                    poll = message.poll!!,
                                    mine = mine,
                                    viewerId = viewerId,
                                    onVote = onVote,
                                    onClose = onClosePoll,
                                )
                            }
                            message.kind == Message.Kind.STICKER -> {
                                val label = mirrorStampFromMessage(message.payload, message.body)
                                val glyph = MirrorStickerGlyphs[label]
                                Box(Modifier.size(width = 84.dp, height = 98.dp).semantics { contentDescription = "Sticker: ${app.pulse.ui.pulseStampLabel(label)}" },
                                    contentAlignment = Alignment.Center) {
                                    when {
                                        label == "paw" -> ReferencePawStamp(Modifier.fillMaxSize())
                                        glyph != null -> MirrorLucideIcon(glyph, tint = BotanicalChrome.text, modifier = Modifier.size(72.dp))
                                        MirrorEmojiCatalog.isOnlyEmoji(label) -> MirrorEmojiText(label, fontSize = 48.sp, lineHeight = 56.sp)
                                        else -> MirrorLucideIcon("LSticker", tint = MirrorArt.Text, modifier = Modifier.size(60.dp))
                                    }
                                }
                            }
                            message.kind == Message.Kind.LOCATION -> {
                                val loc = message.payload?.let { raw ->
                                    runCatching { Json.decodeFromString(LocationPayload.serializer(), raw) }.getOrNull()
                                }
                                Column {
                                    Row(
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                                    ) {
                                        MirrorLucideIcon("LLocation", tint = MirrorArt.Accent2, modifier = Modifier.size(18.dp))
                                        Text(
                                            loc?.label?.ifBlank { null } ?: "Current location",
                                            color = if (mine) BotanicalChrome.outgoingInk else MirrorArt.Text,
                                            fontSize = 14.sp,
                                            fontWeight = FontWeight.SemiBold,
                                        )
                                    }
                                    if (loc != null) {
                                        Text(
                                            "Lat %.5f  -  Lng %.5f".format(loc.lat, loc.lng),
                                            color = if (mine) BotanicalChrome.outgoingQuiet else MirrorArt.Dim,
                                            fontSize = 11.sp,
                                        )
                                    }
                                }
                            }
                            message.kind == Message.Kind.VOICE && message.audioPath != null -> {
                                MirrorVoiceNoteBubble(
                                    message = message,
                                    mine = mine,
                                )
                            }
                            message.kind == Message.Kind.FILE && message.filePath != null -> {
                                val documentEpoch = repository?.attachmentSessionKey()
                                val documentAccount = remember(repository, documentEpoch, message.conversationId) { repository?.boundChatDocuments() }
                                val documentLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
                                val documentContext = androidx.compose.ui.platform.LocalContext.current
                                val documentScope = rememberCoroutineScope()
                                var documentJob by remember(message.id, message.filePath, documentAccount) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
                                var documentError by remember(message.id, message.filePath, documentAccount) { mutableStateOf(false) }
                                fun mayOpen() = documentEpoch != null && documentAccount?.attachmentSessionKey() == documentEpoch &&
                                    documentLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
                                    !message.isDeleted && !message.viewOnce &&
                                    (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
                                DisposableEffect(message.id, message.filePath, message.deletedAt, documentAccount, documentLifecycle) {
                                    val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
                                        if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) documentJob?.cancel()
                                    }
                                    documentLifecycle.addObserver(observer)
                                    onDispose { documentLifecycle.removeObserver(observer); documentJob?.cancel() }
                                }
                                fun openDocument(share: Boolean) {
                                    val account = documentAccount ?: return
                                    if (!mayOpen() || documentJob?.isActive == true) return
                                    documentError = false
                                    documentJob = documentScope.launch {
                                        var local: app.pulse.domain.repository.ChatDocumentCopy? = null
                                        try {
                                            val prepared = account.openChatDocument(message).getOrThrow()
                                            local = prepared
                                            val current = account.observeMessage(message.conversationId, message.id).first()
                                            if (!mayOpen() || current == null || current.kind != Message.Kind.FILE ||
                                                current.conversationId != message.conversationId || current.threadRootId != message.threadRootId ||
                                                current.filePath != message.filePath || current.isDeleted || current.viewOnce ||
                                                current.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true ||
                                                (current.expiresAtRaw != null && current.expiresAtEpochMs == null)) return@launch
                                            account.confirmChatDocumentHandoff(current, prepared).getOrThrow()
                                            if (!mayOpen()) return@launch
                                            val intent = if (share) app.pulse.feature.chat.MediaSupport.buildShareIntent(
                                                documentContext, prepared.path, prepared.mime, null
                                            ) else app.pulse.feature.chat.MediaSupport.buildOpenIntent(
                                                documentContext, prepared.path, prepared.mime
                                            )
                                            documentContext.startActivity(intent)
                                            local = null
                                        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                                        catch (_: Exception) { if (mayOpen()) documentError = true }
                                        finally { local?.discard(); documentJob = null }
                                    }
                                }
                                Row(
                                    modifier = Modifier.clickable(enabled = mayOpen() && documentJob?.isActive != true) { openDocument(false) },
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                                ) {
                                    Box(
                                        Modifier
                                            .size(34.dp)
                                            .clip(CircleShape)
                                            .background(if (mine) Color(0x1A000000) else MirrorArt.White10),
                                        contentAlignment = Alignment.Center,
                                    ) {
                                        MirrorLucideIcon("LFile", tint = if (mine) BotanicalChrome.outgoingInk else MirrorArt.Text, modifier = Modifier.size(16.dp))
                                    }
                                    Column {
                                        Text(
                                            message.fileName ?: "Document",
                                            color = if (mine) BotanicalChrome.outgoingInk else MirrorArt.Text,
                                            fontSize = 13.sp,
                                            fontWeight = FontWeight.SemiBold,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                        Text(
                                            when {
                                                documentJob?.isActive == true -> "Preparing document…"
                                                documentError -> "Couldn’t open · Tap to retry"
                                                else -> "File · ${(message.fileSize ?: 0L) / 1024} KB"
                                            },
                                            color = if (mine) BotanicalChrome.outgoingQuiet else MirrorArt.Dim,
                                            fontSize = 10.sp,
                                        )
                                    }
                                }
                                if (mayOpen()) TextButton(
                                    onClick = { openDocument(true) },
                                    enabled = documentJob?.isActive != true,
                                ) { Text("Share document") }
                                if (message.body.isNotBlank()) {
                                    val emojiInline = rememberMirrorEmojiInline(13.sp)
                                    Text(
                                        mirrorAnnotated(message.body, mine, memberNames, inlineAccent, incomingInk, outgoingInk),
                                        inlineContent = emojiInline,
                                        color = if (mine) outgoingInk else incomingInk,
                                        fontSize = 13.sp,
                                        lineHeight = 17.sp,
                                    )
                                }
                            }
                            isImage -> {
                                val gifPath = app.pulse.core.media.AnuxeveGif.remotePath(message.imagePath)
                                if (gifPath != null && !message.viewOnce && repository != null) {
                                    app.pulse.feature.chat.ReviewedChatGif(message, repository)
                                } else if (gifPath == null && message.viewOnce) {
                                    Text("View-once photo")
                                } else if (gifPath == null && message.id.startsWith("local_")) {
                                    Text("Photo pending")
                                } else if (gifPath == null) app.pulse.ui.media.ChatPhotoDownload(message.id+"|"+message.imagePath) { requireUnmetered, onFailure ->
                                    app.pulse.feature.chat.ReviewedChatPhoto(message, requireUnmetered, onFailure, "Shared photo", ContentScale.Crop,
                                        Modifier.widthIn(max = 240.dp).aspectRatio(4f / 3f)
                                            .clip(RoundedCornerShape(12.dp)).clickable(onClick = onOpenPhoto))
                                }
                                if (message.body.isNotBlank()) {
                                    val emojiInline = rememberMirrorEmojiInline(15.sp)
                                    Text(
                                        mirrorAnnotated(message.body, mine, memberNames, inlineAccent, incomingInk, outgoingInk),
                                        inlineContent = emojiInline,
                                        color = if (mine) outgoingInk else incomingInk,
                                        fontSize = 15.sp,
                                        lineHeight = 20.sp,
                                        modifier = Modifier.padding(top = 2.dp, start = 2.dp, end = 2.dp, bottom = 2.dp),
                                    )
                                }
                            }
                            message.hasWhisperlineMarker -> {
                                if (message.mayPresentWhisperline(privateConversationId)) {
                                    androidx.compose.runtime.key(viewerId, message.conversationId, message.id, message.editedAt) {
                                        app.pulse.ui.media.AnuxeveWhisperline(
                                            message.id, message.body, if (mine) outgoingInk else incomingInk, mine, message.expiresAtEpochMs,
                                            recipientReaderAllowed = if (mine) null else soundPlaybackAllowed,
                                        )
                                    }
                                } else Text("Private note unavailable", color = if (mine) outgoingInk else incomingInk)
                            }
                            interactiveEffect == "soundword" || interactiveEffect == "emoji_pop" -> {
                                androidx.compose.runtime.key(viewerId, message.conversationId, message.id, message.editedAt) {
                                    if (interactiveEffect == "soundword") app.pulse.ui.media.SoundWordMessage(
                                        message.body, if (mine) outgoingInk else incomingInk, message.expiresAtEpochMs,
                                        playbackAllowed = soundPlaybackAllowed,
                                    ) else app.pulse.ui.media.ExplosiveEmoji(message.body, if (mine) outgoingInk else incomingInk, message.expiresAtEpochMs)
                                }
                            }
                            interactiveEffect == EmojiBurstStyle.Wire -> {
                                androidx.compose.runtime.key(viewerId, message.conversationId, message.id, message.editedAt) {
                                    AnuxeveEmojiBurst(message.id, message.body, if (mine) outgoingInk else incomingInk)
                                }
                            }
                            interactiveEffect in setOf("explosive", "magic") -> {
                                androidx.compose.runtime.key(viewerId, message.conversationId, message.id, message.editedAt) {
                                    AnuxeveInteractiveMessage(message.id, message.body, interactiveEffect == "magic",
                                        if (mine) outgoingInk else incomingInk, mine, message.expiresAtEpochMs,
                                        magicRecipientReaderAllowed = soundPlaybackAllowed) {
                                        stageRequested = it
                                    }
                                }
                            }
                            else -> {
                                val emojiInline = rememberMirrorEmojiInline(15.sp)
                                // An emoji-only message goes large, as it does everywhere.
                                if (message.body.isNotBlank() && MirrorEmojiCatalog.isOnlyEmoji(message.body)) {
                                    MirrorJumboEmoji(message.body)
                                } else Text(
                                    mirrorAnnotated(message.body, mine, memberNames, inlineAccent, incomingInk, outgoingInk),
                                    inlineContent = emojiInline,
                                    color = if (mine) outgoingInk else incomingInk,
                                    fontSize = 15.sp,
                                    lineHeight = 20.sp,
                                )
                            }
                        }
                    }
                }
                }
                if (!message.isDeleted && (tail || receipt?.isPending == true || message.pinnedAt != null || message.editedAt != null)) {
                    MirrorMessageMeta(
                        timestamp = if (tail || receipt?.isPending == true) MirrorRoomTimeLabel(message.createdAt) else "",
                        receipt = receipt.takeIf { tail || it?.isPending == true },
                        confirmation = seenInk, nativeMaterial = nativeMaterial,
                        pinned = message.pinnedAt != null,
                        edited = message.editedAt != null,
                        seenLabel = seenLabel,
                        modifier = Modifier.padding(horizontal = 4.dp),
                    )
                }
                // Reactions belong to the aligned edge, below the metadata.
                if (reactionChips.isNotEmpty() && message.deletedAt == null) {
                    Row(
                        Modifier
                            .padding(top = 3.dp, end = if (mine) 4.dp else 0.dp, start = if (!mine) 4.dp else 0.dp),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        for (chip in reactionChips) {
                            val reactionLabel = MirrorReactions.ALL.firstOrNull { it.id == chip.emoji }?.label ?: "Reaction"
                            Row(
                                Modifier
                                    .clip(CircleShape)
                                    .background(if (chip.iReacted) BotanicalChrome.panel else BotanicalChrome.sheet)
                                    .border(
                                        1.dp,
                                        if (chip.iReacted) inlineAccent.copy(alpha = 0.48f) else BotanicalChrome.border,
                                        CircleShape,
                                    )
                                    .semantics { this.selected = chip.iReacted }
                                    .clickable(
                                        role = Role.Button,
                                        onClickLabel = if (chip.iReacted) "Remove $reactionLabel reaction" else "Add $reactionLabel reaction",
                                    ) { onToggleReaction(message.id, chip.emoji) }
                                    .padding(horizontal = 6.dp, vertical = 2.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(2.dp),
                            ) {
                                val glyph = MirrorReactions.glyphOf(chip.emoji)
                                val tint = if (chip.iReacted) inlineAccent else incomingInk
                                if (glyph.startsWith("P")) MirrorPhosphorIcon(glyph, tint, Modifier.size(12.dp))
                                else MirrorLucideIcon(glyph, tint, Modifier.size(12.dp))
                                if (chip.count > 1) {
                                    Text(
                                        chip.count.toString(),
                                        color = if (chip.iReacted) inlineAccent else incomingInk,
                                        fontSize = 11.sp,
                                        fontWeight = FontWeight.SemiBold,
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    }
}

private fun Message.canOpenMirrorQuote(now: Long = System.currentTimeMillis()): Boolean {
    val bounds = quoteBounds ?: return false
    return !id.startsWith("local_") && !isDeleted && !anon && !hasUnrevealedMask &&
        expiresAtEpochMs?.let { it <= now } != true && replyToId?.takeIf { it != id && !it.startsWith("local_") }?.isNotBlank() == true &&
        bounds.version == 1 && !bounds.deleted && bounds.maskSessionId == null &&
        bounds.expiresAtEpochMs?.let { it <= now } != true
}

private data class MirrorRoomQuoteReview(
    val repository: PulseRepository, val session: String, val room: String, val viewer: String,
    val selectedTopic: String?, val carrierId: String?, val carrierTopic: String?, val targetId: String, val expectedRoot: String?,
    val reviewedPinAt: String? = null,
) {
    val isQuote: Boolean get() = carrierId != null
    val title: String get() = if (isQuote) "Quoted message" else if (reviewedPinAt != null) "Pinned message" else "Search result"
    fun acceptsRoot(root: String?): Boolean = (isQuote && expectedRoot == null) || expectedRoot == root
    fun isCurrent(): Boolean = repository.attachmentSessionKey() == session && repository.viewerId == viewer
    fun acceptsCarrier(message: Message?): Boolean = message != null && message.id == carrierId &&
        message.conversationId == room && message.threadRootId == null && message.topicId == carrierTopic &&
        (selectedTopic == null || message.topicId == selectedTopic) && message.replyToId == targetId &&
        message.canOpenMirrorQuote() &&
        (expectedRoot == null || message.quoteBounds?.sourceRootId?.let { it == expectedRoot } != false)

    fun acceptsTarget(message: Message?, parent: String?): Boolean = message != null && message.id == targetId &&
        message.conversationId == room && message.topicId == carrierTopic && message.threadRootId == parent &&
        !message.isDeleted && !message.anon && !message.hasUnrevealedMask &&
        (reviewedPinAt == null || (message.pinnedAt == reviewedPinAt && !message.viewOnce)) &&
        message.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } != true
}

@Composable
private fun MirrorFocusedQuoteDialog(review: MirrorRoomQuoteReview, active: Boolean, close: () -> Unit) {
    val carrier by remember(review) {
        review.carrierId?.let { review.repository.observeMessage(review.room, it) } ?: kotlinx.coroutines.flow.flowOf(null)
    }.collectAsStateWithLifecycle(initialValue = null)
    val target by remember(review) { review.repository.observeMessage(review.room, review.targetId) }
        .collectAsStateWithLifecycle(initialValue = null)
    var scopeLive by remember(review) { mutableStateOf(review.isCurrent()) }
    LaunchedEffect(review, active) {
        while (active) {
            scopeLive = review.isCurrent()
            if (!scopeLive) break
            delay(500)
        }
    }
    val current = target?.takeIf {
        active && scopeLive && review.isCurrent() && (!review.isQuote || review.acceptsCarrier(carrier)) &&
            review.acceptsTarget(it, parent = null)
    }
    androidx.compose.material3.AlertDialog(
        onDismissRequest = close,
        properties = androidx.compose.ui.window.DialogProperties(securePolicy = androidx.compose.ui.window.SecureFlagPolicy.SecureOn),
        title = { Text(review.title) },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                if (current == null) Text("This message is unavailable.")
                else {
                    Text(current.displayAuthorName, fontWeight = FontWeight.SemiBold)
                    Text(when {
                        current.viewOnce -> "View-once message"
                        current.interactionPreview != null -> current.interactionPreview.orEmpty()
                        current.kind == Message.Kind.TEXT -> current.body.ifBlank { "Message" }
                        current.kind == Message.Kind.IMAGE -> "Photo"
                        current.kind == Message.Kind.VOICE -> "Voice message"
                        current.kind == Message.Kind.VIDEO -> "Video"
                        current.kind == Message.Kind.POLL -> "Poll"
                        current.kind == Message.Kind.LOCATION -> "Shared location"
                        else -> "Attachment"
                    })
                }
            }
        },
        confirmButton = { androidx.compose.material3.TextButton(onClick = close) { Text("Back to chat") } },
    )
}

/** Reply quote inside a bubble: 3dp LEFT accent strip, name + truncated body. */
@Composable
private fun MirrorReplyQuote(author: String, body: String, mine: Boolean, strongerInk: Color?,
    modifier: Modifier = Modifier, onOpen: (() -> Unit)? = null) {
    val quoteAccent = if (mine) BotanicalChrome.outgoingQuiet else BotanicalChrome.accent
    Row(
        modifier
            .fillMaxWidth()
            .height(IntrinsicSize.Min)
            .clip(RoundedCornerShape(8.dp))
            .background(Color.White.copy(alpha = if (mine && strongerInk == null) .07f else .045f))
            .then(if (onOpen == null) Modifier else Modifier.clickable(
                role = androidx.compose.ui.semantics.Role.Button, onClickLabel = "Open quoted message", onClick = onOpen)),
    ) {
        Box(
            Modifier
                .width(3.dp)
                .fillMaxSize()
                .background(strongerInk ?: quoteAccent.copy(alpha = .7f)),
        )
        Column(Modifier.padding(horizontal = 8.dp, vertical = 4.dp)) {
            Text(
                author,
                color = strongerInk ?: (if (mine) BotanicalChrome.outgoingInk else MirrorArt.Accent2),
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                lineHeight = 14.sp,
            )
            MirrorEmojiText(
                body,
                color = strongerInk ?: (if (mine) BotanicalChrome.outgoingQuiet else MirrorArt.Dim),
                fontSize = 12.sp,
                lineHeight = 15.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

/** A larger outer shoulder and a small shared seam join the anchored side.
 * A lone bubble retains a soft anchor, never a hard tail or a uniform pill. */
internal fun mirrorBubbleShapeOf(mine: Boolean, deleted: Boolean, head: Boolean = true, tail: Boolean = true): RoundedCornerShape {
    if (deleted) return RoundedCornerShape(16.dp)
    val joined = mirrorBubbleCorners(head, tail)
    val body = 20.dp
    val top = joined.top.dp
    val bottom = joined.bottom.dp
    return if (mine) RoundedCornerShape(topStart = body, topEnd = top, bottomStart = body, bottomEnd = bottom)
        else RoundedCornerShape(topStart = top, topEnd = body, bottomStart = bottom, bottomEnd = body)
}

internal fun Modifier.mirrorBubbleShape(mine: Boolean, deleted: Boolean): Modifier =
    clip(mirrorBubbleShapeOf(mine, deleted))

@Composable
internal fun Modifier.mirrorBubbleBackground(mine: Boolean, deleted: Boolean, nativeMaterial: Boolean = false): Modifier =
    when {
        deleted -> this.drawBehind {
            drawRoundRect(
                color = MirrorArt.Hairline,
                style = Stroke(
                    width = 1.dp.toPx(),
                    pathEffect = PathEffect.dashPathEffect(floatArrayOf(6.dp.toPx(), 4.dp.toPx())),
                ),
                cornerRadius = CornerRadius(16.dp.toPx()),
            )
        }
        nativeMaterial -> this.background(if (mine) ReferenceRoomInk.sent else ReferenceRoomInk.received)
        mine -> if (app.pulse.ui.LocalPulseHighContrast.current) this.background(BotanicalChrome.outgoing)
            else this.background(Brush.verticalGradient(listOf(BotanicalChrome.outgoing, BotanicalChrome.outgoingLow)))
        else -> this.background(BotanicalChrome.incoming)
    }

/** Does the body mention the viewer (@Name, case-insensitive)? */
internal fun mirrorMentionsViewer(body: String, viewerName: String): Boolean {
    if (body.isBlank() || viewerName.isBlank()) return false
    var idx = body.indexOf('@')
    val needle = viewerName.trim().lowercase()
    while (idx >= 0) {
        val rest = body.substring(idx + 1).lowercase()
        if (rest.startsWith(needle)) {
            val end = idx + 1 + needle.length
            val next = if (end < body.length) body[end] else ' '
            if (!next.isLetterOrDigit()) return true
        }
        idx = body.indexOf('@', idx + 1)
    }
    return false
}

/** Longest-first member mention lookup. */
private fun mentionAt(body: String, start: Int, memberNames: List<String>): String? {
    val rest = body.substring(start)
    var best: String? = null
    for (name in memberNames) {
        val n = name.trim()
        if (n.isEmpty()) continue
        if (rest.length >= n.length && rest.regionMatches(0, n, 0, n.length, ignoreCase = true)) {
            val end = start + n.length
            val next = if (end < body.length) body[end] else ' '
            if (!next.isLetterOrDigit()) {
                if (best == null || n.length > best!!.length) best = n
            }
        }
    }
    return best
}

private val MIRROR_LINK = Regex("""https?://[^\s<]+|www\.[^\s<]+""")
private val MIRROR_FORMAT = Regex(
    "\\*\\*([^*\\n]+)\\*\\*" +          // 1 bold **x**
        "|__([^_\\n]+)__" +              // 2 underline __x__
        "|~~([^~\\n]+)~~" +              // 3 strike ~~x~~
        "|\\|\\|([^|\\n]+)\\|\\|" +      // 4 spoiler ||x||
        "|`([^`\\n]+)`" +                // 5 code `x`
        "|(?<![\\w*])\\*([^*\\n]+)\\*(?!\\*)" + // 6 italic *x*
        "|(?<![\\w_])_([^_\\n]+)_(?!_)", // 7 italic _x_
)

/**
 * web BubbleText: mention spans, links, bold/underline/strike/spoiler/code/
 * italic runs - 15sp, ink on own bubbles, art-text on incoming.
 */
internal fun mirrorAnnotated(
    content: String,
    mine: Boolean,
    memberNames: List<String>,
    accent: Color,
    incomingInk: Color,
    outgoingInk: Color,
): AnnotatedString {
    // Emoji come from the bundled pack; a message drawn before it is read rebuilds once it lands.
    MirrorEmojiCatalog.readyState.value
    return buildAnnotatedString {
        val mentionBg = if (mine) outgoingInk.copy(alpha = 0.10f) else accent.copy(alpha = 0.16f)
        val mentionFg = if (mine) outgoingInk else accent
        val linkFg = mentionFg
        val bodyColor = if (mine) outgoingInk else incomingInk
        val codeBg = if (mine) Color(0x12000000) else Color(0x4D000000)

        var i = 0
        while (i < content.length) {
            if (content[i] == '@') {
                val mention = mentionAt(content, i + 1, memberNames)
                if (mention != null) {
                    pushStyle(SpanStyle(background = mentionBg, color = mentionFg, fontWeight = FontWeight.SemiBold))
                    append("@")
                    append(content.substring(i + 1, i + 1 + mention.length))
                    pop()
                    i += 1 + mention.length
                    continue
                }
            }
            // format markers
            val rest = content.substring(i)
            val fmtMatch = MIRROR_FORMAT.find(rest)
            val linkMatch = MIRROR_LINK.find(rest)
            val earliest = listOfNotNull(
                fmtMatch?.range?.first?.let { it to ('f') },
                linkMatch?.range?.first?.let { it to ('l') },
            ).minByOrNull { it.first }
            when (earliest?.second) {
                'f' -> {
                    val m = fmtMatch!!
                    if (m.range.first > 0) appendPlainWithLinks(rest.substring(0, m.range.first), mine, bodyColor, linkFg)
                    val inner = m.groupValues.drop(1).firstOrNull { it.isNotEmpty() } ?: ""
                    when {
                        m.groupValues[1].isNotEmpty() -> {
                            pushStyle(SpanStyle(fontWeight = FontWeight.Bold, color = bodyColor))
                            append(inner)
                            pop()
                        }
                        m.groupValues[2].isNotEmpty() -> {
                            pushStyle(SpanStyle(textDecoration = TextDecoration.Underline, color = bodyColor))
                            append(inner)
                            pop()
                        }
                        m.groupValues[3].isNotEmpty() -> {
                            pushStyle(SpanStyle(textDecoration = TextDecoration.LineThrough, color = bodyColor.copy(alpha = 0.8f)))
                            append(inner)
                            pop()
                        }
                        m.groupValues[4].isNotEmpty() -> {
                            pushStyle(SpanStyle(background = MirrorArt.White10, color = bodyColor.copy(alpha = 0.35f)))
                            append(inner)
                            pop()
                        }
                        m.groupValues[5].isNotEmpty() -> {
                            pushStyle(
                                SpanStyle(
                                    background = codeBg,
                                    color = bodyColor,
                                    fontFamily = FontFamily.Monospace,
                                    fontSize = 12.5.sp,
                                ),
                            )
                            append(inner)
                            pop()
                        }
                        else -> {
                            pushStyle(SpanStyle(fontStyle = FontStyle.Italic, color = bodyColor))
                            append(inner)
                            pop()
                        }
                    }
                    i += m.range.last + 1
                }
                'l' -> {
                    val m = linkMatch!!
                    if (m.range.first > 0) appendPlainWithLinks(rest.substring(0, m.range.first), mine, bodyColor, linkFg)
                    pushStyle(SpanStyle(textDecoration = TextDecoration.Underline, color = linkFg))
                    append(m.value)
                    pop()
                    i += m.value.length
                }
                else -> {
                    appendPlainWithLinks(rest, mine, bodyColor, linkFg)
                    i = content.length
                }
            }
        }
    }
    }
private fun AnnotatedString.Builder.appendPlainWithLinks(text: String, mine: Boolean, bodyColor: Color, linkFg: Color) {
    var last = 0
    for (m in MIRROR_LINK.findAll(text)) {
        if (m.range.first > last) {
            pushStyle(SpanStyle(color = bodyColor))
            appendMirrorEmoji(text.substring(last, m.range.first))
            pop()
        }
        pushStyle(SpanStyle(textDecoration = TextDecoration.Underline, color = linkFg))
        append(m.value)
        pop()
        last = m.range.last + 1
    }
    if (last < text.length) {
        pushStyle(SpanStyle(color = bodyColor))
        appendMirrorEmoji(text.substring(last))
        pop()
    }
}

/** Pick - downscale (max 1280px) - JPEG 82 - data URL (web compressImageToDataUrl parity). */
/** HH:mm cluster stamp (en-US h23 parity - "08:16"). */
internal fun MirrorRoomTimeLabel(iso: String): String {
    val parsed = MirrorRoomInstant(iso) ?: return ""
    return ROOM_STAMP.format(parsed)
}

/** Whole minutes between two ISO stamps (null-safe, gaps drive clusters). */
internal fun MirrorGapMinutes(prevIso: String?, nextIso: String?): Long {
    val a = prevIso?.let { MirrorRoomInstant(it) } ?: return Long.MAX_VALUE
    val b = nextIso?.let { MirrorRoomInstant(it) } ?: return Long.MAX_VALUE
    return kotlin.math.abs(java.time.Duration.between(a, b).toMinutes())
}

/**
 * R69 - the web TopicBar (topic-bar.tsx): Zulip-style topic chip rail.
 * "General" is the implicit whole-room chip (topicId null), real Topic rows
 * render as glass chips with a live filed-message count, and the "+" chip
 * opens a small inline composer wired to the real createTopic API.
 */
@Composable
private fun MirrorTopicRail(
    topics: List<Topic>,
    activeTopicId: String?,
    onSelect: (String?) -> Unit,
    onCreate: (String, String) -> Unit,
) {
    var createOpen by remember { mutableStateOf(false) }
    var nameDraft by remember { mutableStateOf("") }
    // R72 - the web topic icon-id picker (topic-bar.tsx + icon-ids.ts):
    // the persisted value is an icon id, rendered as its designed glyph.
    var iconDraft by remember { mutableStateOf(TOPIC_ICON_DEFAULT) }
    Column(Modifier.background(Color(0xCC18181B))) {
        Row(
            Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 10.dp, vertical = 6.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            MirrorTopicChip(
                label = "General",
                count = -1,
                active = activeTopicId == null,
                glyph = "LMessageCircle",
                onClick = { onSelect(null) },
            )
            for (topic in topics) {
                MirrorTopicChip(
                    label = topic.unreadCount?.takeIf { it > 0 }?.let { "${topic.name} · $it unread" } ?: topic.name,
                    count = topic.messageCount,
                    active = topic.id == activeTopicId,
                    glyph = topicGlyphName(topic.emoji),
                    onClick = { onSelect(topic.id) },
                )
            }
            // "+" chip: the web's inline create composer
            Box(
                Modifier
                    .height(36.dp)
                    .clip(RoundedCornerShape(50))
                    .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(50))
                    .background(Color(0x9918181B))
                    .clickable { createOpen = !createOpen }
                    .padding(horizontal = 12.dp),
                contentAlignment = Alignment.Center,
            ) {
                MirrorLucideIcon("LPlus", tint = MirrorArt.TextSoft, modifier = Modifier.size(14.dp))
            }
        }
        if (createOpen) {
            Column(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 10.dp, vertical = 6.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Row(
                    Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    for (icon in TOPIC_ICON_IDS) {
                        val active = icon == iconDraft
                        Box(
                            Modifier
                                .size(28.dp)
                                .clip(CircleShape)
                                .background(if (active) MirrorArt.Accent else MirrorArt.White7)
                                .clickable { iconDraft = icon },
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon(topicGlyphName(icon) ?: "LMessageCircle", tint = if (active) Color.White else MirrorArt.TextSoft, modifier = Modifier.size(14.dp))
                        }
                    }
                }
                Row(
                    Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                BasicTextField(
                    value = nameDraft,
                    onValueChange = { nameDraft = it },
                    singleLine = true,
                    textStyle = TextStyle(color = MirrorArt.Text, fontSize = 12.5.sp),
                    cursorBrush = SolidColor(MirrorArt.Accent2),
                    modifier = Modifier
                        .weight(1f)
                        .clip(RoundedCornerShape(10.dp))
                        .background(MirrorArt.White7)
                        .padding(horizontal = 10.dp, vertical = 8.dp),
                    decorationBox = { inner ->
                        if (nameDraft.isBlank()) {
                            Text("Topic name", color = MirrorArt.Faint, fontSize = 12.5.sp)
                        }
                        inner()
                    },
                )
                Text(
                    "Add",
                    color = MirrorArt.Accent2,
                    fontSize = 12.5.sp,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier
                        .clip(RoundedCornerShape(10.dp))
                        .clickable(enabled = nameDraft.isNotBlank()) {
                            onCreate(nameDraft.trim(), iconDraft)
                            nameDraft = ""
                            iconDraft = TOPIC_ICON_DEFAULT
                            createOpen = false
                        }
                        .padding(horizontal = 10.dp, vertical = 8.dp),
                )
                }
            }
        }
        Box(
            Modifier
                .fillMaxWidth()
                .height(1.dp)
                .background(MirrorArt.Hairline),
        )
    }
}

/**
 * R72 - the web topic icon-id registry (icon-ids.ts TOPIC_ICON_IDS +
 * topicIconId()): the wire carries the id, each surface renders its own
 * glyph. Unknown/stale ids resolve to the default (web registry contract).
 */
private val TOPIC_ICON_IDS = listOf("chat", "palette", "rocket", "brain", "confetti", "wrench", "pin", "coffee")
private const val TOPIC_ICON_DEFAULT = "chat"

/** Topic icon id -> native lucide glyph (web TOPIC_ICON_GLYPHS mapping). */
internal fun topicGlyphName(value: String?): String? = when (value) {
    "chat" -> "LMessageCircle"
    "palette" -> "LPalette"
    "rocket" -> "LRocket"
    "brain" -> "LBrain"
    "confetti" -> "LPartyPopper"
    "wrench" -> "LWrench"
    "pin" -> "LPin"
    "coffee" -> "LCoffee"
    else -> null
}

/** One topic chip (web h-9 rounded-full px-3 12.5px semibold, amber active). */
@Composable
private fun MirrorTopicChip(label: String, count: Int, active: Boolean, glyph: String?, onClick: () -> Unit) {
    Row(
        Modifier
            .height(36.dp)
            .clip(RoundedCornerShape(50))
            .then(
                if (active) {
                    Modifier.background(Color(0xFFF59E0B))
                } else {
                    Modifier
                        .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(50))
                        .background(Color(0x9918181B))
                },
            )
            .clickable(onClick = onClick)
            .padding(horizontal = 12.dp),
        horizontalArrangement = Arrangement.spacedBy(6.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        // R72 - persisted topic icon glyph (web TopicIconGlyph)
        if (glyph != null) {
            MirrorLucideIcon(glyph, tint = if (active) Color.White else MirrorArt.TextSoft, modifier = Modifier.size(12.dp))
        }
        Text(
            label,
            color = if (active) Color(0xFFFFFFFF) else MirrorArt.TextSoft,
            fontSize = 12.5.sp,
            fontWeight = FontWeight.SemiBold,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.widthIn(max = 120.dp),
        )
        if (count > 0) {
            Text(
                count.toString(),
                color = if (active) Color(0xE6FFFFFF) else MirrorArt.Faint,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
            )
        }
    }
}

/**
 * R72 - the DM safety number sheet from the room kebab row (web safety
 * sheet via chat-room.tsx setSafetyOpen): renders the REAL 60-digit safety
 * number from /api/users/{id}/safety and verify/unverify on the same wire.
 * Mirrors the info-page ENCRYPTION section behaviour (MirrorRoomInfoPage).
 */
@Composable
private fun MirrorRoomSafetySheet(
    repository: PulseRepository,
    peerId: String,
    onDismiss: () -> Unit,
) {
    val epoch = repository.attachmentSessionKey()
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    var state by remember(repository, peerId, epoch) { mutableStateOf<app.pulse.domain.model.SafetyState?>(null) }
    var failed by remember(repository, peerId, epoch) { mutableStateOf(false) }
    var busy by remember(repository, peerId, epoch) { mutableStateOf(false) }
    var errorText by remember(repository, peerId, epoch) { mutableStateOf<String?>(null) }
    var reloadKey by remember(repository, peerId, epoch) { mutableStateOf(0) }

    LaunchedEffect(repository, peerId, epoch, reloadKey) {
        if (epoch == null) return@LaunchedEffect
        val owned = repository.boundToCurrentAccount()
        busy = true
        try {
            val fresh = owned.safetyState(peerId).getOrThrow()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (repository.attachmentSessionKey() != epoch) return@LaunchedEffect
            state = fresh; failed = false; errorText = null
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) { if (repository.attachmentSessionKey() == epoch) failed = true }
        finally { if (repository.attachmentSessionKey() == epoch) busy = false }
    }

    fun toggle(verify: Boolean) {
        if (busy || state == null || epoch == null || repository.attachmentSessionKey() != epoch) return
        val owned = repository.boundToCurrentAccount()
        busy = true; errorText = null
        actionScope.launch {
            try {
                val next = (if (verify) owned.verifyPeer(peerId) else owned.unverifyPeer(peerId)).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repository.attachmentSessionKey() == epoch) state = next
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                if (repository.attachmentSessionKey() == epoch) errorText = error.message ?: "Comparison change was not confirmed"
            } finally { if (repository.attachmentSessionKey() == epoch) busy = false }
        }
    }

    MirrorSheet(title = "Safety number", onDismiss = onDismiss) {
        val actionFill = BotanicalChrome.accent
        val actionInk = app.pulse.ui.pulseInkOnAccent(actionFill)
        MirrorSheetScroll {
            errorText?.let { Text(it, color = MirrorArt.Red, fontSize = 12.sp) }
            when {
                failed -> Text(
                    "Could not load the safety number. Tap to retry.",
                    color = MirrorArt.Red, fontSize = 12.sp,
                    modifier = Modifier.fillMaxWidth().clickable { reloadKey++ }.padding(vertical = 16.dp),
                    textAlign = TextAlign.Center,
                )
                state == null -> Text(
                    "Loading...",
                    color = BotanicalChrome.muted, fontSize = 12.sp,
                    modifier = Modifier.fillMaxWidth().padding(vertical = 16.dp),
                    textAlign = TextAlign.Center,
                )
                else -> {
                    val loaded = state!!
                    Text(
                        "This code compares public account IDs, not device encryption keys. A matching code or checkmark does not prove end-to-end encryption.",
                        color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 17.sp,
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 6.dp),
                    )
                    Text(
                        loaded.safetyNumber,
                        color = BotanicalChrome.text,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        lineHeight = 20.sp,
                        textAlign = TextAlign.Center,
                        modifier = Modifier.fillMaxWidth()
                            .padding(top = 4.dp)
                            .background(BotanicalChrome.field, RoundedCornerShape(12.dp))
                            .padding(vertical = 10.dp),
                    )
                    BoxWithConstraints(Modifier.fillMaxWidth().padding(top = authoredChromeDp(6f))) {
                        val scroll = maxWidth < maxOf(180.dp, authoredChromeDp(224f))
                        Row(Modifier.fillMaxWidth().then(if (scroll) Modifier.horizontalScroll(rememberScrollState()) else Modifier),
                            horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
                        ) {
                            val action = if (scroll) Modifier.widthIn(min = 48.dp) else Modifier.weight(1f)
                        Row(
                            action.heightIn(min = 48.dp).clip(RoundedCornerShape(14.dp))
                                .background(if (loaded.verified) BotanicalChrome.field else actionFill)
                                .clickable(enabled = !busy && !loaded.verified) { toggle(true) }
                                .padding(horizontal = 10.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                        ) {
                            MirrorLucideIcon("LShieldCheck", tint = if (loaded.verified) MirrorArt.Accent2 else actionInk, modifier = Modifier.size(16.dp))
                            Text(
                                if (loaded.verified) "Verified" else "Verify",
                                color = if (loaded.verified) MirrorArt.Accent2 else actionInk,
                                fontSize = 12.sp, fontWeight = FontWeight.Bold,
                            )
                        }
                        Row(
                            action.heightIn(min = 48.dp).clip(RoundedCornerShape(14.dp))
                                .background(BotanicalChrome.field)
                                .clickable(enabled = !busy && loaded.verified) { toggle(false) }
                                .padding(horizontal = 10.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                        ) {
                            MirrorLucideIcon("LEyeOff", tint = BotanicalChrome.muted, modifier = Modifier.size(16.dp))
                            Text("Unverify", color = BotanicalChrome.text, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                        }
                        }
                    }
                }
            }
        }
    }
}

/**
 * R72 - the schedule-message composer (web /schedule palette entry + drawer,
 * chat-room.tsx scheduleSend): drafts a message with a real future time and
 * POSTs /api/conversations/{id}/scheduled via the repository - the relay
 * sends itself later. The current composer draft rides in as the default.
 */
@Composable
private fun MirrorScheduleComposerSheet(
    repository: PulseRepository,
    conversationId: String,
    initialDraft: String,
    onConsumedDraft: (String) -> Unit,
    onDismiss: () -> Unit,
) {
    androidx.compose.runtime.key(repository, repository.attachmentSessionKey(), conversationId) {
        MirrorOwnedScheduleComposerSheet(repository, conversationId, initialDraft, onConsumedDraft, onDismiss)
    }
}

@Composable
private fun MirrorOwnedScheduleComposerSheet(
    repository: PulseRepository, conversationId: String, initialDraft: String,
    onConsumedDraft: (String) -> Unit, onDismiss: () -> Unit,
) {
    var body by remember { mutableStateOf(initialDraft) }
    var customWhen by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()
    val epoch = repository.attachmentSessionKey()
    var attempted by remember { mutableStateOf<app.pulse.domain.sync.ScheduleTimes.Attempt?>(null) }
    val zone = remember { java.time.ZoneId.systemDefault() }
    val presets = remember {
        val now = java.time.Instant.now()
        listOf("In 1 hour" to app.pulse.domain.sync.ScheduleTimes.Preset.HOUR,
            "Tonight 20:00" to app.pulse.domain.sync.ScheduleTimes.Preset.TONIGHT,
            "Tomorrow 09:00" to app.pulse.domain.sync.ScheduleTimes.Preset.TOMORROW_MORNING)
            .map { (label, preset) -> label to app.pulse.domain.sync.ScheduleTimes.resolve(preset, now, zone) }
    }

    fun parseWhen(iso: String): java.time.Instant? = runCatching {
        java.time.LocalDateTime.parse(iso.trim().replace(' ', 'T')).atZone(zone).toInstant()
    }.getOrNull()

    fun scheduleAt(preset: java.time.Instant?) {
        if (busy) return
        val owned = repository.boundToCurrentAccount()
        if (epoch == null || owned.attachmentSessionKey() != epoch) return
        val text = body.trim()
        if (text.isEmpty()) {
            error = "Write the message first"
            return
        }
        if (text.length > 2000) {
            error = "Message must be at most 2000 characters"
            return
        }
        val instant = preset ?: parseWhen(customWhen.trim())
        if (instant == null) {
            error = "Use the YYYY-MM-DD HH:MM format"
            return
        }
        val now = java.time.Instant.now()
        if (!app.pulse.domain.sync.ScheduleTimes.canSubmit(text, instant, now, attempted)) {
            error = "Choose a time between 30 seconds and 30 days from now"
            return
        }
        attempted = app.pulse.domain.sync.ScheduleTimes.Attempt(text, instant)
        error = null
        busy = true
        scope.launch {
            try {
                if (epoch == null || repository.attachmentSessionKey() != epoch) return@launch
                val item = owned.scheduleMessage(conversationId, text, instant.toString()).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repository.attachmentSessionKey() != epoch) return@launch
                val context = repository.composerTreatmentScope(conversationId)
                if (context != null && context.epoch == epoch &&
                    repository.savedComposerTreatment(context, conversationId).map { it == null }.getOrDefault(false)) {
                    onConsumedDraft(text)
                }
                owned.acknowledgeScheduledCreation(item).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (repository.attachmentSessionKey() != epoch) return@launch
                onDismiss()
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (failure: Exception) {
                if (repository.attachmentSessionKey() == epoch) error = failure.message ?: "Could not schedule. Your draft is kept."
            } finally { if (repository.attachmentSessionKey() == epoch) busy = false }
        }
    }

    MirrorSheet(title = "Schedule message", onDismiss = onDismiss) {
        val actionFill = BotanicalChrome.accent
        val actionInk = app.pulse.ui.pulseInkOnAccent(actionFill)
        MirrorSheetScroll {
            BasicTextField(
                value = body,
                maxLines = 5,
                onValueChange = { if (!busy) body = it },
                textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 13.sp, lineHeight = 18.sp),
                cursorBrush = SolidColor(BotanicalChrome.accent),
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(12.dp))
                    .background(BotanicalChrome.field)
                    .padding(horizontal = 10.dp, vertical = 10.dp),
                decorationBox = { inner ->
                    if (body.isBlank()) {
                        Text("Message to send later", color = BotanicalChrome.muted, fontSize = 13.sp)
                    }
                    inner()
                },
            )
            Text(
                "QUICK TIMES",
                color = BotanicalChrome.muted, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.2.sp,
                modifier = Modifier.padding(start = 4.dp, top = 12.dp, bottom = 4.dp),
            )
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f))) {
                for (preset in presets) {
                    Text(
                        preset.first,
                        color = BotanicalChrome.text, fontSize = authoredChromeSp(11.5f), fontWeight = FontWeight.SemiBold, softWrap = false, maxLines = 1,
                        modifier = Modifier
                            .sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                            .clip(RoundedCornerShape(50))
                            .background(BotanicalChrome.field)
                            .border(1.dp, BotanicalChrome.border, RoundedCornerShape(50))
                            .clickable(enabled = !busy) { scheduleAt(preset.second) }
                            .wrapContentHeight(Alignment.CenterVertically)
                            .padding(horizontal = 10.dp, vertical = 6.dp),
                    )
                }
            }
            Text(
                "OR PICK EXACTLY (YYYY-MM-DD HH:MM)",
                color = BotanicalChrome.muted, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.2.sp,
                modifier = Modifier.padding(start = 4.dp, top = 12.dp, bottom = 4.dp),
            )
            BasicTextField(
                value = customWhen,
                onValueChange = { if (!busy) customWhen = it },
                singleLine = true,
                textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 13.sp),
                cursorBrush = SolidColor(BotanicalChrome.accent),
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(10.dp))
                    .background(BotanicalChrome.field)
                    .padding(horizontal = 10.dp, vertical = 8.dp),
                decorationBox = { inner ->
                    if (customWhen.isBlank()) {
                        Text(java.time.LocalDateTime.now().plusDays(2).withSecond(0).withNano(0).toString().take(16), color = BotanicalChrome.muted, fontSize = 13.sp)
                    }
                    inner()
                },
            )
            error?.let {
                Text(it, color = MirrorArt.Red, fontSize = 12.sp, modifier = Modifier.padding(top = 8.dp))
            }
            Row(
                Modifier.fillMaxWidth().padding(top = 12.dp).heightIn(min = 48.dp)
                    .clip(RoundedCornerShape(14.dp))
                    .background(actionFill)
                    .clickable(enabled = !busy) { scheduleAt(null) }
                    .padding(horizontal = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
            ) {
                MirrorLucideIcon("LCalendarClock", tint = actionInk, modifier = Modifier.size(16.dp))
                Text(
                    if (busy) "Scheduling..." else "Schedule message",
                    color = actionInk, fontSize = 13.sp, fontWeight = FontWeight.Bold,
                )
            }
        }
    }
}

// R73 - composer-level helpers ==================================================

/** stamp item name -> the lucide glyph the MirrorStickerSheet tile used. */
internal val MirrorStickerGlyphs = mapOf(
    "bolt" to "LZap", "flame" to "LFlame", "sparkles" to "LSparkles", "rocket" to "LRocket",
    "target" to "LTarget", "star" to "LStar", "trophy" to "LTrophy", "crown" to "LCrown",
    "gift" to "LGift", "cake" to "LCake", "music" to "LMusic", "heart" to "LHeart",
    "palette" to "LPalette", "camera" to "LCamera", "mic" to "LMic", "gamepad" to "LGamepad",
    "brain" to "LBrain", "drama" to "LSticker", "leaf" to "LLeaf", "moon" to "LMoon",
    "drop" to "LDroplet", "planet" to "LPlanet", "coffee" to "LCoffee", "paw" to "LPaw",
    "smile" to "LSmile", "pin" to "LPin", "sun" to "LSun", "shield" to "LShieldCheck",
    "key" to "LKey", "thumbsup" to "LThumbsUp", "thumbsdown" to "LThumbsDown",
)

/** One dismissible composer bar (web AnimatePresence chip anatomy). */
@Composable
private fun MirrorComposerBar(
    glyph: String,
    tint: Color,
    text: String,
    onClick: (() -> Unit)? = null,
    onCancel: (() -> Unit)? = null,
    title: String? = null,
    cancelLabel: String = "Dismiss draft option",
    expandedText: Boolean = false,
    leading: (@Composable () -> Unit)? = null,
) {
    val shape = RoundedCornerShape(14.dp)
    Row(
        Modifier.fillMaxWidth().padding(vertical = 3.dp).clip(shape)
            .background(BotanicalChrome.groupSurface)
            .then(if (app.pulse.ui.LocalPulseHighContrast.current) Modifier.border(1.dp, BotanicalChrome.border, shape) else Modifier)
            .then(if (onClick == null) Modifier else Modifier.heightIn(min = 48.dp).clickable(role = Role.Button, onClick = onClick))
            .padding(start = 10.dp, end = if (onCancel == null) 10.dp else 1.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        if (leading != null) leading()
        else MirrorLucideIcon(glyph, tint = tint, modifier = Modifier.size(17.dp))
        Column(Modifier.weight(1f).padding(vertical = 6.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            title?.let {
                Text(it, color = BotanicalChrome.text, fontSize = 13.sp, lineHeight = 17.sp, fontWeight = FontWeight.SemiBold,
                    maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
            if (text.isNotBlank()) Text(
                text, color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp,
                maxLines = if (expandedText) Int.MAX_VALUE else if (title == null) 1 else 2,
                overflow = TextOverflow.Ellipsis,
            )
        }
        if (onCancel != null) {
            Box(Modifier.size(48.dp).clip(RoundedCornerShape(13.dp)).clickable(role = Role.Button, onClick = onCancel),
                contentAlignment = Alignment.Center) {
                MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(17.dp), description = cancelLabel)
            }
        }
    }
}

private data class MaskActionNotice(val revision: Long, val message: String, val namedSending: Boolean = false)

private class MaskConsentReview(
    val foreground: Long,
    val mask: app.pulse.domain.model.OwnedMaskSession,
    val reveal: Boolean,
)

private data class MaskSealCue(val revision: Long, val sealed: Boolean, val expiresAt: Long)

@Composable
private fun MaskSealArtwork(sealed: Boolean, cue: MaskSealCue?, tint: Color) {
    val reduced = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    val duration = if (gentle) 360L else 580L
    fun fraction(): Float {
        if (cue == null || reduced) return 1f
        return ((android.os.SystemClock.elapsedRealtime() - (cue.expiresAt - 850)).toFloat() / duration).coerceIn(0f, 1f)
    }
    val progress = remember(cue, gentle, reduced) { Animatable(fraction()) }
    LaunchedEffect(cue, gentle, reduced) {
        if (cue == null || reduced) return@LaunchedEffect
        val elapsed = fraction()
        progress.snapTo(elapsed)
        if (elapsed < 1f) progress.animateTo(1f, tween(((1f - elapsed) * duration).toInt().coerceAtLeast(1),
            easing = androidx.compose.animation.core.LinearEasing))
    }
    androidx.compose.foundation.Canvas(Modifier.size(22.dp, 20.dp)) {
        val u = minOf(size.width / 24f, size.height / 22f)
        fun point(x: Float, y: Float) = center + Offset((x - 12f) * u, (y - 11f) * u)
        val remaining = 1f - progress.value
        val p = 1f - remaining * remaining
        val gap = if (sealed) 1f else 3.2f
        val motion = if (cue == null || gentle || reduced) 0f else (1f - p) * (if (sealed) 2.2f else -2.2f)
        val gloss = if (cue == null || reduced) 0f else 1f - kotlin.math.abs(2f * p - 1f)
        for (side in listOf(-1f, 1f)) {
            fun q(x: Float, y: Float) = point(12f + side * (x + gap + motion), y)
            val plate = androidx.compose.ui.graphics.Path().apply {
                val tip = q(0f, 9f); moveTo(tip.x, tip.y)
                for (edge in listOf(q(6.3f, 5f), q(7.4f, 11f), q(4.7f, 15.6f), q(.8f, 13.7f))) lineTo(edge.x, edge.y)
                close()
            }
            drawPath(plate, tint.copy(alpha = if (sealed) .29f else .15f))
            drawPath(plate, tint.copy(alpha = .84f), style = Stroke(.9.dp.toPx()))
            drawLine(tint, q(2.5f, 10.6f), q(5.3f, 10f), 1.dp.toPx(), androidx.compose.ui.graphics.StrokeCap.Round)
            if (gloss > 0f) drawLine(Color.White.copy(alpha = .66f * gloss), q(0f, 9f), q(6.3f, 5f), 1.1.dp.toPx())
        }
    }
}

/** R73 - the photo caption sheet (web caption-sheet chat-room.tsx:5868-5945). */
@OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
@Composable
private fun MirrorCaptionSheet(selection: MirrorMediaSelection, batchProgress: String?, destination: String, busy: Boolean, error: String?, onViewOnce: (Boolean) -> Unit, onEdit: (String, Boolean) -> Unit = { _, _ -> }, onDismiss: () -> Unit, onSend: (String) -> Unit) {
    val accent = BotanicalChrome.control(MirrorArt.Accent, 0xFFF2AAC8, 0xFFB7D6C6)
    val actionInk = app.pulse.ui.pulseInkOnAccent(accent)
    val draft = selection.draft
    val gif = draft.kind == "image" && draft.dataUrl.startsWith(app.pulse.core.media.AnuxeveGif.PREFIX)
    val locked = selection.submitted != null
    var caption by remember(draft.selectionId) { mutableStateOf(draft.caption) }
    val remaining = 2000 - caption.trim().length
    val canSend = !busy && remaining >= 0
    var captionFocused by remember(draft.selectionId) { mutableStateOf(false) }
    var previewFailed by remember(draft.selectionId) { mutableStateOf(false) }
    // R42 - caption + view-once edits persist (debounced) so a process death
    // mid-caption restores the typed text, not the last full re-pick.
    var editTouched by remember(draft.selectionId) { mutableStateOf(false) }
    LaunchedEffect(draft.selectionId, if (editTouched) caption else null, if (editTouched) draft.viewOnce else null) {
        val text = if (editTouched) caption else return@LaunchedEffect
        kotlinx.coroutines.delay(600)
        onEdit(text.trim(), draft.viewOnce)
    }
    val preview = remember(draft.selectionId) {
        if (draft.kind == "image" && !gif) runCatching { Base64.decode(draft.dataUrl.substringAfter(','), Base64.NO_WRAP) }.getOrNull() else null
    }
    MirrorSheet(title = if (gif) "Review GIF" else "Add a caption", onDismiss = onDismiss) {
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val previewCap = minOf(220.dp, maxHeight * .53f)
            Column(
                Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Text(destination, color = BotanicalChrome.muted, fontSize = 12.sp)
                batchProgress?.let { Text(it, color = BotanicalChrome.text, fontSize = 13.sp) }
                if (draft.replyToId != null) Text("Replying to the selected message", color = BotanicalChrome.muted, fontSize = 12.sp)
                if (draft.kind == "file") {
                    Text(draft.fileName ?: "Document", color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
                    draft.fileSize?.let { bytes ->
                        Text("$bytes bytes · review before sending", color = BotanicalChrome.muted, fontSize = 12.sp)
                    }
                } else if (draft.kind == "audio") {
                    Text("Audio attachment",color=BotanicalChrome.text,fontWeight=FontWeight.SemiBold)
                    draft.durationMs?.let { Text("${(it+999)/1000} sec · review before sending",color=BotanicalChrome.muted,fontSize=12.sp) }
                } else if (gif) {
                    app.pulse.ui.media.GifPreview(
                        key = draft.selectionId,
                        loadBytes = { app.pulse.core.media.AnuxeveGif.fromDataUrl(draft.dataUrl) },
                    )
                } else if (preview == null || previewFailed) {
                    Text("Photo preview unavailable", color = BotanicalChrome.muted, fontSize = 12.sp,
                        modifier = Modifier.fillMaxWidth().background(BotanicalChrome.field, RoundedCornerShape(14.dp))
                            .padding(12.dp))
                } else AsyncImage(
                    model = preview,
                    contentDescription = "Staged photo",
                    contentScale = ContentScale.Crop,
                    onError = { previewFailed = true },
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(max = previewCap)
                        .clip(RoundedCornerShape(14.dp)),
                )
                if (draft.kind == "image" && !gif) {
                    // Section-5 REVIEW "View-once guarantees": honest copy - the
                    // consumption receipt hides the photo after opening; it cannot
                    // stop screenshots or already-disclosed bytes.
                    Row(
                        Modifier.fillMaxWidth().heightIn(min = 48.dp)
                            .clip(RoundedCornerShape(12.dp))
                            .background(if (draft.viewOnce) accent.copy(alpha = 0.12f) else BotanicalChrome.field)
                            .toggleable(value = draft.viewOnce, enabled = !busy && !locked, role = Role.Switch, onValueChange = onViewOnce)
                            .padding(horizontal = 12.dp, vertical = 8.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text("View once", color = BotanicalChrome.text, fontSize = 13.sp)
                            Text("Hides after opening - can't stop screenshots", color = BotanicalChrome.muted, fontSize = 11.sp)
                        }
                        Text(if (draft.viewOnce) "On" else "Off", color = if (draft.viewOnce) accent else BotanicalChrome.text, fontSize = 13.sp)
                    }
                }
                if (draft.anon) Text("Sending anonymously", color = BotanicalChrome.accent, fontSize = 12.sp)
                if (locked) Text("Send was attempted. This attachment may already be queued; retries use the same operation.", color = BotanicalChrome.muted, fontSize = 12.sp)
                error?.let {
                    Row(
                        Modifier.fillMaxWidth().background(BotanicalChrome.field, RoundedCornerShape(12.dp))
                            .padding(horizontal = 12.dp, vertical = 9.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        MirrorLucideIcon("LTriangleAlert", tint = MirrorArt.Red, modifier = Modifier.size(16.dp))
                        Text(it, color = BotanicalChrome.text, fontSize = 12.sp)
                    }
                }
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(CircleShape)
                        .background(BotanicalChrome.field)
                        .border(1.dp, if (captionFocused && !busy && !locked) BotanicalChrome.composerFocus else BotanicalChrome.border, CircleShape)
                        .padding(horizontal = 14.dp, vertical = 10.dp),
                ) {
                    Box(Modifier.weight(1f)) {
                        if (caption.isBlank()) {
                            Text("Add a caption...", color = BotanicalChrome.faint, fontSize = 13.sp)
                        }
                        BasicTextField(
                            value = caption,
                            onValueChange = { if (!busy && !locked) { caption = it; editTouched = true } },
                            readOnly = busy || locked,
                            textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 13.sp),
                            cursorBrush = SolidColor(accent),
                            modifier = Modifier.onFocusChanged { captionFocused = it.isFocused },
                            maxLines = 2,
                        )
                    }
                    if (caption.length > 1900) {
                        Text(
                            "$remaining",
                            color = if (remaining < 0) MirrorArt.Red else BotanicalChrome.accent,
                            fontSize = 11.sp,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                }
                androidx.compose.foundation.layout.FlowRow(
                    Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End,
                    verticalArrangement = Arrangement.spacedBy(4.dp),
                ) {
                    Box(
                        Modifier
                            .widthIn(min = NativePhoneDesign.minTarget)
                            .heightIn(min = NativePhoneDesign.minTarget)
                            .clip(CircleShape)
                            .clickable(enabled = !busy, role = Role.Button, onClick = onDismiss)
                            .padding(horizontal = 12.dp, vertical = 8.dp),
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(if (locked) "Close" else "Cancel", color = BotanicalChrome.muted, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                    }
                    Box(
                        Modifier
                            .widthIn(min = NativePhoneDesign.minTarget)
                            .heightIn(min = NativePhoneDesign.minTarget)
                            .clip(CircleShape)
                            .background(if (canSend) accent else BotanicalChrome.field)
                            .clickable(enabled = canSend, role = Role.Button, onClick = { onSend(caption.trim()) })
                            .padding(horizontal = 18.dp, vertical = 8.dp),
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(
                            if (busy) "Saving…" else if (locked) "Retry" else "Send",
                            color = if (canSend) actionInk else BotanicalChrome.muted,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                }
            }
        }
    }
}

/**
 * R73 - the voice-note bubble (web voice renderer + voiceBars): deterministic
 * decorative waveform bars from the message id, the real duration, and a REAL
 * MediaPlayer playback path over the uploaded /api/uploads file.
 */
private data class MaskGlyph(val outline: IntArray, val details: List<IntArray>)

// Original unit-grid silhouettes. No account photo, initials or network artwork.
private val maskGlyphs = mapOf(
    "hare" to MaskGlyph(intArrayOf(4,15,7,11,5,4,7,2,10,10,12,10,14,2,16,4,15,11,19,15,17,19,12,22,7,19), listOf(intArrayOf(8,15,10,16), intArrayOf(14,16,16,15), intArrayOf(11,18,12,19,13,18))),
    "heron" to MaskGlyph(intArrayOf(4,21,9,16,11,15,8,11,8,8,11,5,16,6,22,10,15,10,13,11,17,15,17,18,13,21), listOf(intArrayOf(10,18,14,16), intArrayOf(12,8,13,8))),
    "moth" to MaskGlyph(intArrayOf(12,9,8,5,3,4,3,8,5,13,4,17,7,20,10,19,12,16,14,19,17,20,20,17,19,13,21,8,21,4,16,5), listOf(intArrayOf(12,11,9,6), intArrayOf(12,11,15,6), intArrayOf(7,10,10,13), intArrayOf(17,10,14,13), intArrayOf(12,12,12,15))),
    "fox" to MaskGlyph(intArrayOf(3,4,9,8,15,8,21,4,20,14,17,17,12,21,7,17,4,14), listOf(intArrayOf(6,8,9,11), intArrayOf(18,8,15,11), intArrayOf(7,13,10,14), intArrayOf(14,14,17,13), intArrayOf(11,17,12,18,13,17))),
)

@Composable
private fun MirrorMaskGlyph(avatar: String, sizeDp: Int = 24) {
    val glyph = maskGlyphs[avatar] ?: return
    val cell = app.pulse.ui.media.PressroomCells.masque(avatar) ?: return
    val size = Modifier.size(sizeDp.dp)
    val stronger = app.pulse.ui.LocalPulseHighContrast.current
    app.pulse.ui.media.PressroomMaterial(cell.toFloat(), size, enabled = !stronger) {
        DrawMirrorMaskGlyph(glyph, size)
    }
}

@Composable
private fun DrawMirrorMaskGlyph(glyph: MaskGlyph, modifier: Modifier) {
    val ink = MirrorArt.Text
    val detail = MirrorArt.Bg
    val paper = MirrorArt.Faint.copy(alpha = 0.18f)
    androidx.compose.foundation.Canvas(modifier) {
        val unit = minOf(size.width, size.height) / 28f
        val center = Offset(size.width / 2f, size.height / 2f)
        fun path(coords: IntArray, closed: Boolean) = androidx.compose.ui.graphics.Path().apply {
            for (i in coords.indices step 2) {
                val x = center.x + (coords[i] - 12f) * unit
                val y = center.y + (coords[i + 1] - 12f) * unit
                if (i == 0) moveTo(x, y) else lineTo(x, y)
            }
            if (closed) close()
        }
        drawCircle(paper)
        drawPath(path(glyph.outline, true), ink)
        for (line in glyph.details) drawPath(path(line, false), detail,
            style = androidx.compose.ui.graphics.drawscope.Stroke(width = unit, cap = androidx.compose.ui.graphics.StrokeCap.Round))
    }
}

@Composable
internal fun MirrorVoiceNoteBubble(message: Message, mine: Boolean) {
    val vm: app.pulse.feature.chat.VoicePlaybackViewModel = androidx.hilt.navigation.compose.hiltViewModel()
    val state by vm.player.playback.collectAsStateWithLifecycle()
    val active = state?.takeIf { it.messageId == message.id }
    val playing = active?.playing == true
    val positionMs = active?.positionMs ?: 0L
    val loading = active?.loading == true
    val durationMs = active?.durationMs?.takeIf { it > 0L } ?: message.durationMs
    val progress = if (durationMs != null && durationMs > 0L) {
        (positionMs.toDouble() / durationMs).coerceIn(0.0, 1.0)
    } else 0.0
    val controlInk = if (mine) BotanicalChrome.outgoingInk else BotanicalChrome.accent
    val actionLabel = when {
        loading -> "Cancel loading voice note"
        playing -> "Pause voice note"
        else -> "Play voice note"
    }
    val lifecycle = LocalLifecycleOwner.current
    val presentation = remember(vm.player, message.id, message.conversationId, message.audioPath, message.deletedAt, message.expiresAtEpochMs) {
        vm.player.bind(message)
    }
    val foreground = { lifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) }
    DisposableEffect(presentation, lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) vm.player.releaseIfActive(presentation)
        }
        lifecycle.lifecycle.addObserver(observer)
        onDispose { lifecycle.lifecycle.removeObserver(observer); vm.player.releaseIfActive(presentation) }
    }
    val bars = active?.waveform
    Column {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Box(
            Modifier
                .size(48.dp)
                .clip(CircleShape)
                .semantics { contentDescription = actionLabel }
                .clickable(role = Role.Button, onClick = { vm.player.toggle(presentation, foreground) }),
            contentAlignment = Alignment.Center,
        ) {
            Box(
                Modifier.size(34.dp).clip(CircleShape)
                    .background(if (mine) Color(0x1A000000) else BotanicalChrome.selectionLow),
                contentAlignment = Alignment.Center,
            ) {
                if (loading) {
                    androidx.compose.material3.CircularProgressIndicator(
                        modifier = Modifier.size(15.dp), color = controlInk, strokeWidth = 2.dp,
                    )
                } else {
                    MirrorLucideIcon(
                        if (playing) "LPause" else "LPlay", tint = controlInk, modifier = Modifier.size(15.dp),
                    )
                }
            }
        }
        if (bars != null) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(2.dp),
                modifier = Modifier.height(26.dp),
            ) {
                bars.forEachIndexed { index, bar ->
                    val played = (index + 1).toDouble() / bars.size <= progress
                    Box(Modifier.width(2.dp).height((3 + bar * 16f).dp).clip(CircleShape)
                        .background(if (played) controlInk else if (mine) BotanicalChrome.outgoingQuiet.copy(alpha = .48f) else BotanicalChrome.muted.copy(alpha = 0.48f)))
                }
            }
        } else {
            Box(Modifier.width(92.dp).height(3.dp).clip(CircleShape).background(controlInk.copy(alpha = 0.28f))) {
                Box(Modifier.fillMaxWidth(progress.toFloat()).height(3.dp).background(controlInk))
            }
        }
        val seconds = if (active != null) positionMs / 1000L else durationMs?.div(1000L)
        if (loading || seconds != null) {
            Text(
                if (loading) "Loading…" else (seconds ?: 0L).let { "%d:%02d".format(it / 60, it % 60) },
                color = if (mine) BotanicalChrome.outgoingQuiet else BotanicalChrome.muted,
                fontSize = 10.sp,
                fontWeight = FontWeight.Medium,
            )
        }
    }
    if (active != null && vm.player.canSeek(presentation)) {
        app.pulse.feature.chat.VoiceNotePosition(presentation, vm.player, progress.toFloat(), controlInk)
    }

    }
}


/** Retained replies are online-only and never enter the composer or message cache. */
@Composable
private fun MirrorRetainedReplies(
    repository: PulseRepository, roomId: String, rootId: String, secure: Boolean, close: () -> Unit,
) {
    var rows by remember { mutableStateOf<List<PulseRepository.RetainedReply>?>(null) }
    var unavailable by remember { mutableStateOf(false) }
    var attempt by remember { mutableStateOf(0) }
    var tick by remember { mutableStateOf(System.currentTimeMillis()) }
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycleState by lifecycle.currentStateFlow.collectAsState()
    val resumed = lifecycleState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    val epoch = repository.attachmentSessionKey()
    var selected by remember(repository, roomId, rootId, epoch) { mutableStateOf<PulseRepository.RetainedReply?>(null) }
    var selectedAttachment by remember { mutableStateOf<PulseRepository.RetainedReply?>(null) }
    var picture by remember(repository, roomId, rootId, epoch, selected, resumed) {
        mutableStateOf<android.graphics.Bitmap?>(null)
    }
    var pictureUntil by remember(repository, roomId, rootId, epoch, selected, resumed) { mutableLongStateOf(0L) }
    var photoUnavailable by remember(repository, roomId, rootId, epoch, selected, resumed) { mutableStateOf(false) }
    LaunchedEffect(repository, roomId, rootId, epoch, selected, resumed) {
        val reply = selected ?: return@LaunchedEffect
        fun current() = epoch != null && repository.attachmentSessionKey() == epoch && selected == reply &&
            resumed && lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
        if (!current()) return@LaunchedEffect
        try {
            val photo = kotlinx.coroutines.withTimeout(10_000L) { repository.readRetainedPhoto(roomId, rootId, reply) }
            var reviewedAt = android.os.SystemClock.elapsedRealtime()
            val bitmap = kotlinx.coroutines.withContext(Dispatchers.Default) {
                val options = android.graphics.BitmapFactory.Options().apply { inJustDecodeBounds = true }
                android.graphics.BitmapFactory.decodeByteArray(photo.bytes, 0, photo.bytes.size, options)
                val w = options.outWidth
                val h = options.outHeight
                check(w in 1..8192 && h in 1..8192 && w.toLong() * h <= 32_000_000L)
                var sample = 1
                while (maxOf(w, h) / sample > 2048) sample *= 2
                options.inJustDecodeBounds = false
                options.inSampleSize = sample
                checkNotNull(android.graphics.BitmapFactory.decodeByteArray(photo.bytes, 0, photo.bytes.size, options))
            }
            var expiry = photo.expiresAtMs
            while (current()) {
                val now = android.os.SystemClock.elapsedRealtime()
                val wall = listOfNotNull(expiry, reply.expiresAtMs).minOrNull()
                val explicitEnd = wall?.let { now + (it - System.currentTimeMillis()).coerceIn(0L, 5_000L) }
                val end = minOf(reviewedAt + 5_000L, explicitEnd ?: Long.MAX_VALUE)
                if (end <= now) break
                pictureUntil = end
                picture = bitmap
                delay(end - now)
                picture = null
                if (!current()) break
                reviewedAt = android.os.SystemClock.elapsedRealtime()
                expiry = kotlinx.coroutines.withTimeout(6_000L) { repository.confirmRetainedPhoto(roomId, rootId, reply, photo) }
            }
            if (current()) photoUnavailable = true
        } catch (_: kotlinx.coroutines.TimeoutCancellationException) {
            photoUnavailable = true
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            photoUnavailable = true
        } finally {
            if (selected == reply) {
                picture = null
                pictureUntil = 0L
            }
        }
    }
    LaunchedEffect(attempt) {
        while (true) {
            try {
                unavailable = false
                rows = kotlinx.coroutines.withTimeout(10_000L) { repository.readRetainedReplies(roomId, rootId) }
            } catch (_: kotlinx.coroutines.TimeoutCancellationException) {
                rows = null
                unavailable = true
                return@LaunchedEffect
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                rows = null
                unavailable = true
                return@LaunchedEffect
            }
            repeat(8) { delay(1_000); tick = System.currentTimeMillis() }
            rows = null
        }
    }
    val snapshot = rows
    val showHistory = selectedAttachment == null && selected == null && !unavailable && snapshot != null
    val history: (androidx.compose.foundation.lazy.LazyListScope.() -> Unit)? =
        if (showHistory && snapshot != null) {
            {
                val visible = snapshot.filter { it.expiresAtMs?.let { end -> end > tick } != false }
                if (visible.isEmpty()) item("retained-empty") { Text("No replies are available.") }
                itemsIndexed(visible, key = { _, reply -> "retained:" + reply.id }) { _, reply ->
                    if (reply.photo != null) {
                        TextButton(onClick = { selected = reply }, modifier = Modifier.heightIn(min = 48.dp)) {
                            Text("View protected photo")
                        }
                    } else if (reply.attachmentKind != null) {
                        TextButton(onClick = { selectedAttachment = reply }, modifier = Modifier.heightIn(min = 48.dp)) {
                            Text(if (reply.attachmentKind == "voice") "Play voice message" else "Preview document")
                        }
                    } else Text(reply.text)
                }
            }
        } else null
    RetainedRepliesViewport(secure, close, if (unavailable) ({ attempt++ }) else null, history) { photoCap ->
        when {
            selectedAttachment != null -> selectedAttachment?.let { reply ->
                // The legacy authenticated viewer has its own document scroll.
                // Keep that node finite inside the outer native review scroll.
                BoxWithConstraints(Modifier.fillMaxWidth()) {
                    val minPreviewWidth = maxOf(180.dp, authoredChromeDp(180f))
                    val width = if (maxWidth < minPreviewWidth)
                        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).width(minPreviewWidth)
                    else Modifier.fillMaxWidth()
                    Box(width.heightIn(max = maxOf(460.dp, authoredChromeDp(460f)))) {
                        RetainedReplyAttachment(repository, roomId, rootId, reply) { selectedAttachment = null }
                    }
                }
            }
            selected != null -> {
                val image = picture
                when {
                    photoUnavailable -> Text("Photo unavailable. Check your connection and room access.")
                    resumed && epoch != null && repository.attachmentSessionKey() == epoch &&
                        image != null && android.os.SystemClock.elapsedRealtime() < pictureUntil -> {
                        androidx.compose.foundation.Image(
                            bitmap = image.asImageBitmap(),
                            contentDescription = "Photo from a previous reply",
                            modifier = Modifier.heightIn(max = photoCap),
                        )
                    }
                    else -> androidx.compose.material3.CircularProgressIndicator()
                }
                TextButton(onClick = { selected = null; picture = null }, modifier = Modifier.heightIn(min = 48.dp)) {
                    Text("Back to replies")
                }
            }
            unavailable -> Text("Replies are unavailable right now.")
            snapshot == null -> androidx.compose.material3.CircularProgressIndicator()
        }
    }
}

/** A native modal with the same security policy and one outer viewport for title, content and actions. */
@OptIn(androidx.compose.material3.ExperimentalMaterial3Api::class)
@Composable
private fun RetainedRepliesViewport(
    secure: Boolean,
    close: () -> Unit,
    retry: (() -> Unit)?,
    rows: (androidx.compose.foundation.lazy.LazyListScope.() -> Unit)?,
    detail: @Composable ColumnScope.(Dp) -> Unit,
) {
    androidx.compose.material3.BasicAlertDialog(
        onDismissRequest = close,
        properties = androidx.compose.ui.window.DialogProperties(
            securePolicy = if (secure) androidx.compose.ui.window.SecureFlagPolicy.SecureOn
                           else androidx.compose.ui.window.SecureFlagPolicy.Inherit,
        ),
    ) {
        BoxWithConstraints(Modifier.shellDestinationViewport(null).fillMaxWidth()) {
            val frame = retainedReplyFrame(maxHeight, authoredChromeDp(24f), authoredChromeDp(330f), authoredChromeDp(580f))
            val palette = androidx.compose.material3.AlertDialogDefaults
            val titleStyle = authoredChromeTextStyle(androidx.compose.material3.MaterialTheme.typography.headlineSmall)
            val padding = androidx.compose.foundation.layout.PaddingValues(horizontal = authoredChromeDp(24f), vertical = frame.padding)
            val frameModifier = Modifier.fillMaxWidth().heightIn(max = frame.bodyHeight)
            val header: @Composable () -> Unit = {
                Text("Previous replies", style = titleStyle, color = palette.titleContentColor,
                    softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.semantics { heading() })
            }
            val notice: @Composable () -> Unit = {
                Text("The original message was deleted. This thread is read-only.")
            }
            val controls: @Composable () -> Unit = {
                Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterEnd) {
                    Row(Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f))) {
                        if (retry != null) TextButton(onClick = retry, modifier = Modifier.heightIn(min = 48.dp)) { Text("Retry") }
                        TextButton(onClick = close, modifier = Modifier.heightIn(min = 48.dp)) { Text("Done") }
                    }
                }
            }
            androidx.compose.material3.Surface(shape = palette.shape, color = palette.containerColor,
                tonalElevation = palette.TonalElevation, contentColor = palette.textContentColor) {
                androidx.compose.material3.ProvideTextStyle(androidx.compose.material3.MaterialTheme.typography.bodyMedium) {
                    val itemGap = Arrangement.spacedBy(authoredChromeDp(10f))
                    if (rows != null) {
                        LazyColumn(frameModifier, contentPadding = padding, verticalArrangement = itemGap) {
                            item("retained-title") { header() }
                            item("retained-notice") { notice() }
                            rows()
                            item("retained-controls") { controls() }
                        }
                    } else {
                        Column(frameModifier.verticalScroll(rememberScrollState()).padding(padding), verticalArrangement = itemGap) {
                            header()
                            notice()
                            detail(frame.photoMax)
                            controls()
                        }
                    }
                }
            }
        }
    }
}

internal data class RetainedReplyFrame(val bodyHeight: Dp, val photoMax: Dp, val padding: Dp)

internal fun retainedReplyFrame(height: Dp, preferredPadding: Dp, preferredPhoto: Dp, preferredBody: Dp): RetainedReplyFrame {
    val body = minOf(height, preferredBody).coerceAtLeast(0.dp)
    val padding = if (body >= 96.dp + preferredPadding * 2) preferredPadding else 0.dp
    // Space the live photo with the same aspect, but scrolling controls must
    // not be measured after a rigid 330dp image in a short native dialog.
    val photo = minOf(preferredPhoto, maxOf(48.dp, body * .58f)).coerceAtLeast(0.dp)
    return RetainedReplyFrame(body, photo, padding)
}
