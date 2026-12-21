package app.pulse.android.mirror

import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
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
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.model.CallLogEntry
import app.pulse.domain.model.Channel
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.MentionItem
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.collect
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

/**
 * R66 - the web's zinc-900 SUB-PAGES the artboard dock and kebab open over
 * the chats scene (calls-page.tsx + channels-page.tsx, verbatim conversion):
 *   - frosted glass-deep header (40dp glass back pill + 17sp bold title +
 *     amber count chip + 11sp subtitle)
 *   - #18181B page, glass-deep rounded-3xl row containers, SectionLabel rails
 *   - Calls: Today / Yesterday / Earlier sections, rows REOPEN the chat
 *   - Channels: Subscribed / Discover sections, real Subscribe pills
 * The old in-tab Calls/Updates surfaces were mirror inventions the web never
 * rendered - they carried the ember scene and homemade rows the user flagged.
 */

// zinc + amber truth (dark values the web renders on these pages)
internal object SubPageInk {
    val Page = Color(0xFF18181B) // zinc-900
    val Zinc50 = Color(0xFFFAFAFA)
    val Zinc100 = Color(0xFFF4F4F5)
    val Zinc300 = Color(0xFFD4D4D8)
    val Zinc400 = Color(0xFFA1A1AA)
    val Zinc500 = Color(0xFF71717A)
    val Zinc600 = Color(0xFF52525B)
    val Zinc800 = Color(0xFF27272A)
    val Amber400 = Color(0xFFFBBF24)
    val Amber500 = Color(0xFFF59E0B)
    val Amber600 = Color(0xFFD97706)
    val Rose400 = Color(0xFFFB7185)
    val Rose500 = Color(0xFFF43F5E)
    val Violet400 = Color(0xFFA78BFA)
    val Panel = Color(0x991E1610) // glass-deep dark: rgba(30,22,16,0.6)
    val PanelBorder = Color(0x17FFFFFF) // white/9
    val GlassPill = Color(0x991E1610)
}

/** Full-screen sub-page: #18181B + glass-deep header with back pill + count chip. */
@Composable
internal fun MirrorSubPageScaffold(
    title: String,
    subtitle: String,
    countChip: Int? = null,
    onClose: () -> Unit,
    onRefresh: (() -> Unit)? = null,
    content: @Composable () -> Unit,
) {
    val chrome = BotanicalChrome.control(Color(0xEE2A2019), 0xEE2E2231, 0xEE243332)
    val outline = BotanicalChrome.control(Color(0x3CB89070), 0x3EC9A6BF, 0x43AAC8BE)
    val accent = BotanicalChrome.control(MirrorArt.Accent2, 0xFFF2AAC8, 0xFFB7D6C6)
    val structuralLine = authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current)
    Column(
        Modifier
            .fillMaxSize()
            .then(botanicalSurface(app.pulse.ui.LocalPulseUiTheme.current, Modifier.background(app.pulse.ui.seasonalModalBase(SubPageInk.Page))))
            .shellDestinationViewport(dockFootprint = null),
    ) {
        // header: glass-deep glass-sheen, border-b white/10, px-3 py-2.5
        Column(
            Modifier
                .fillMaxWidth()
                .background(chrome)
                .border(authoredChromeDp(1f), outline),
        ) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(10f)),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
            ) {
                PhoneOpticalIconTarget(40f, "Go back", onClose,
                    paint = Modifier.clip(CircleShape).background(accent.copy(alpha = 0.09f))
                        .border(authoredChromeDp(1f), outline, CircleShape)) {
                    MirrorLucideIcon("LArrowLeft", tint = accent, modifier = Modifier.size(authoredChromeDp(20f)))
                }
                Column(Modifier.weight(1f)) {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f))) {
                        Text(
                            title,
                            color = SubPageInk.Zinc50,
                            fontSize = authoredChromeSp(17f), lineHeight = structuralLine,
                            fontWeight = FontWeight.Bold, softWrap = false, maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier.weight(1f, fill = false),
                        )
                        if (countChip != null && countChip > 0) {
                            // amber-500/15 chip, 10sp bold amber-400
                            Box(
                                Modifier
                                    .heightIn(min = authoredChromeDp(18f))
                                    .widthIn(min = authoredChromeDp(18f))
                                    .clip(CircleShape)
                                    .background(accent.copy(alpha = 0.15f))
                                    .padding(horizontal = authoredChromeDp(6f)),
                                contentAlignment = Alignment.Center,
                            ) {
                                Text(
                                    if (countChip > 99) "99+" else countChip.toString(),
                                    color = accent,
                                    fontSize = authoredChromeSp(10f),
                                    fontWeight = FontWeight.Bold, softWrap = false, maxLines = 1,
                                    lineHeight = authoredChromeSp(18f),
                                )
                            }
                        }
                    }
                    Text(
                        subtitle,
                        color = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7),
                        fontSize = authoredChromeSp(11f), lineHeight = structuralLine,
                        softWrap = false, maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                if (onRefresh != null) PhoneOpticalIconTarget(40f, "Refresh", onRefresh,
                    paint = Modifier.clip(CircleShape).background(accent.copy(alpha = 0.09f))
                        .border(authoredChromeDp(1f), outline, CircleShape)) {
                    MirrorLucideIcon("LRefreshCw", tint = accent, modifier = Modifier.size(authoredChromeDp(16f)))
                }
            }
            Box(
                Modifier
                    .fillMaxWidth()
                    .height(authoredChromeDp(1f))
                    .background(outline),
            )
        }

        Box(Modifier.fillMaxSize()) { content() }
    }
}

/** SectionLabel: px-3 pb-1.5 pt-4, 10sp bold uppercase tracking 0.14em zinc-500. */
@Composable
internal fun MirrorSectionLabel(text: String, modifier: Modifier = Modifier) {
    Text(
        text.uppercase(),
        color = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7),
        fontSize = authoredChromeSp(10f),
        lineHeight = authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current),
        softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
        fontWeight = FontWeight.Bold,
        letterSpacing = authoredChromeSp(1.4f),
        modifier = modifier
            .fillMaxWidth()
            .padding(start = 12.dp, end = 12.dp, bottom = 6.dp, top = 16.dp),
    )
}

/** glass-deep rounded-3xl p-1.5 row container the sub-pages group rows in. */
@Composable
internal fun MirrorGlassGroup(content: @Composable () -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 8.dp)
            .clip(RoundedCornerShape(24.dp))
            .background(BotanicalChrome.control(SubPageInk.Panel, 0xD9211824, 0xD9172425))
            .border(1.dp, BotanicalChrome.control(SubPageInk.PanelBorder, 0x3EC9A6BF, 0x43AAC8BE), RoundedCornerShape(24.dp))
            .padding(6.dp),
    ) {
        content()
    }
}

/** Shared empty state: 64dp glass icon tile + title + copy (web sub-pages). */
@Composable
internal fun MirrorSubPageEmpty(icon: String, title: String, copy: String) {
    Column(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 32.dp, vertical = 96.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(
            Modifier
                .size(64.dp)
                .clip(RoundedCornerShape(24.dp))
                .background(BotanicalChrome.control(SubPageInk.Panel, 0xD9211824, 0xD9172425))
                .border(1.dp, BotanicalChrome.control(SubPageInk.PanelBorder, 0x3EC9A6BF, 0x43AAC8BE), RoundedCornerShape(24.dp)),
            contentAlignment = Alignment.Center,
        ) {
            MirrorLucideIcon(icon, tint = BotanicalChrome.control(MirrorArt.Accent2, 0xFFF2AAC8, 0xFFB7D6C6), modifier = Modifier.size(28.dp))
        }
        Spacer(Modifier.height(12.dp))
        Text(
            title,
            color = BotanicalChrome.control(SubPageInk.Zinc100, 0xFFF8EFF6, 0xFFECF5F1),
            fontSize = 16.sp,
            fontWeight = FontWeight.SemiBold,
        )
        Spacer(Modifier.height(4.dp))
        Text(
            copy,
            color = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7),
            fontSize = 13.sp,
            lineHeight = 19.sp,
            textAlign = androidx.compose.ui.text.style.TextAlign.Center,
            modifier = Modifier.widthIn(max = 260.dp),
        )
    }
}

// ── Calls sub-page (calls-page.tsx) ─────────────────────────────────────────

/** Calls uses the same local log and authenticated refresh as the native call history. */
@Composable
internal fun MirrorCallsPage(
    repository: PulseRepository,
    onOpenConversation: (String) -> Unit,
    onClose: () -> Unit,
    dockFootprint: Dp? = null,
) {
    val epoch = repository.attachmentSessionKey()
    val owner = repository.viewerId
    fun currentOwner() = epoch != null && !owner.isNullOrBlank() &&
        repository.attachmentSessionKey() == epoch && repository.viewerId == owner
    var cached by remember(repository, epoch, owner) { mutableStateOf<List<CallLogEntry>?>(null) }
    var reviewed by remember(repository, epoch, owner) { mutableStateOf<List<CallLogEntry>?>(null) }
    var errorText by remember(repository, epoch, owner) { mutableStateOf<String?>(null) }
    var loading by remember(repository, epoch, owner) { mutableStateOf(true) }
    var tick by remember(repository, epoch, owner) { mutableStateOf(0) }

    fun List<CallLogEntry>.ownedRows() = filter { callHistoryBelongsTo(owner, it.callerId, it.calleeId) }

    // The database is shared with call recording. Do not admit a row without
    // both the currently mounted attachment and an explicit owner party.
    LaunchedEffect(repository, epoch, owner) {
        if (currentOwner()) {
            repository.observeCallLog().catch { /* Remote refresh still reports its own state. */ }
                .collect { records -> if (currentOwner()) cached = records.ownedRows() }
        }
    }
    suspend fun load() {
        if (!currentOwner()) {
            loading = false
            errorText = "Sign in again to view your call history."
            return
        }
        loading = true
        try {
            val result = repository.refreshCallLog()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!currentOwner()) return
            result.fold(
                onSuccess = { reviewed = it.ownedRows(); errorText = null },
                onFailure = { errorText = "Check your connection and try again." },
            )
        } finally {
            if (currentOwner()) loading = false
        }
    }
    LaunchedEffect(repository, epoch, owner, tick) {
        load()
        if (currentOwner()) {
            kotlinx.coroutines.delay(20_000)
            load()
        }
    }

    // Keep following real local commits after the first remote result. That
    // result is a fallback only until the current account cache first emits.
    val ownsDisplayedHistory = currentOwner()
    val entries = if (ownsDisplayedHistory) cached ?: reviewed.orEmpty() else emptyList()
    val displayedError = if (!ownsDisplayedHistory && !loading) "Sign in again to view your call history." else errorText
    val stage = callHistoryStage(entries.isNotEmpty(), loading, reviewed != null, displayedError != null)
    val zone = ZoneId.systemDefault()
    val today = java.time.LocalDate.now(zone)
    val sections = entries.groupBy { callHistoryBucket(it.startedAt, today, zone) }.toSortedMap()

    Column(
        Modifier.fillMaxSize().then(botanicalSurface(app.pulse.ui.LocalPulseUiTheme.current, Modifier))
            .shellDestinationViewport(dockFootprint),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Row(
            Modifier.widthIn(max = authoredChromeDp(NativePhoneDesign.stageMax.value)).fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            CallPageAction("LChevronLeft", "Close calls", onClick = onClose)
            Text(
                "Calls", modifier = Modifier.weight(1f).semantics { heading() },
                color = BotanicalChrome.text, fontSize = 28.sp, fontWeight = FontWeight.SemiBold,
            )
            CallPageAction("LRefreshCw", when {
                loading -> "Refreshing calls"
                displayedError != null -> "Retry direct calls"
                else -> "Refresh calls"
            }, enabled = !loading) { tick++ }
        }
        val highContrast = app.pulse.ui.LocalPulseHighContrast.current
        LazyColumn(
            Modifier.widthIn(max = authoredChromeDp(NativePhoneDesign.stageMax.value)).fillMaxSize(),
            contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = 12.dp),
        ) {
            when (stage) {
                CallHistoryStage.Loading -> item(key = "loading-direct") {
                    Text("Loading direct calls…", color = BotanicalChrome.muted, fontSize = 14.sp,
                        modifier = Modifier.padding(horizontal = 6.dp, vertical = 18.dp)
                            .semantics { liveRegion = LiveRegionMode.Polite })
                }
                CallHistoryStage.Empty -> item(key = "empty-direct") {
                    Text("No direct calls to show", color = BotanicalChrome.muted, fontSize = 15.sp,
                        modifier = Modifier.padding(horizontal = 6.dp, vertical = 18.dp))
                }
                CallHistoryStage.Error, CallHistoryStage.SavedWithError -> item(key = "err") {
                    Column(
                        Modifier.fillMaxWidth().profileSeasonalPanel().padding(12.dp)
                            .semantics { liveRegion = LiveRegionMode.Polite },
                        verticalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        Text(if (stage == CallHistoryStage.SavedWithError) "Showing saved call history"
                            else "Couldn’t load direct calls", color = BotanicalChrome.text,
                            fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                        Text(displayedError.orEmpty(), color = BotanicalChrome.muted, fontSize = 13.sp)
                    }
                }
                CallHistoryStage.Rows -> Unit
            }
            for ((bucket, rows) in sections) {
                item(key = "sec-" + bucket.name) {
                    Text(bucket.title, color = BotanicalChrome.text, fontSize = 16.sp,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.padding(start = 6.dp, top = 16.dp, bottom = 6.dp).semantics { heading() })
                }
                items(rows, key = { "call-" + it.id }) { entry ->
                    val first = entry.id == rows.first().id
                    val last = entry.id == rows.last().id
                    val shape = RoundedCornerShape(
                        topStart = if (first) 18.dp else 0.dp,
                        topEnd = if (first) 18.dp else 0.dp,
                        bottomStart = if (last) 18.dp else 0.dp,
                        bottomEnd = if (last) 18.dp else 0.dp,
                    )
                    Column(
                        Modifier.fillMaxWidth().clip(shape).background(BotanicalChrome.groupSurface)
                            .then(if (highContrast) Modifier.border(1.dp, BotanicalChrome.border, shape) else Modifier),
                    ) {
                        if (!first && !highContrast) {
                            Spacer(Modifier.padding(start = 66.dp).fillMaxWidth().height(1.dp)
                                .background(BotanicalChrome.border))
                        }
                        MirrorCallLogRow(entry = entry, zone = zone, today = today, onPress = {
                            if (currentOwner() && callHistoryBelongsTo(owner, entry.callerId, entry.calleeId))
                                onOpenConversation(entry.conversationId)
                        })
                    }
                }
            }
            item(key = "group-call-history") {
                Column(Modifier.fillMaxWidth().padding(top = 18.dp).profileSeasonalPanel().padding(6.dp)) {
                    androidx.compose.runtime.CompositionLocalProvider(
                        androidx.compose.material3.LocalContentColor provides BotanicalChrome.text,
                    ) {
                        app.pulse.feature.calls.GroupCallHistorySection(repository, onOpenConversation)
                    }
                }
            }
        }
    }
}

@Composable
private fun CallPageAction(icon: String, label: String, enabled: Boolean = true, onClick: () -> Unit) {
    Box(
        Modifier.size(48.dp).clip(CircleShape).background(BotanicalChrome.field)
            .then(if (app.pulse.ui.LocalPulseHighContrast.current)
                Modifier.border(1.dp, BotanicalChrome.border, CircleShape) else Modifier)
            .clickable(role = Role.Button, enabled = enabled, onClick = onClick)
            .semantics { contentDescription = label },
        contentAlignment = Alignment.Center,
    ) {
        MirrorLucideIcon(icon, tint = if (enabled) BotanicalChrome.accent else BotanicalChrome.muted,
            modifier = Modifier.size(20.dp))
    }
}

@Composable
private fun MirrorCallLogRow(entry: CallLogEntry, zone: ZoneId, today: java.time.LocalDate, onPress: () -> Unit) {
    val declined = entry.status == app.pulse.domain.model.CallStatus.DECLINED
    val missed = entry.status == app.pulse.domain.model.CallStatus.MISSED
    val peerName = entry.peer?.name?.trim()?.takeIf { it.isNotEmpty() } ?: "Unknown caller"
    val verb = when {
        declined -> "Declined"
        missed && entry.outgoing -> "No answer"
        missed -> "Missed"
        entry.outgoing -> "Outgoing"
        else -> "Incoming"
    }
    val kind = if (entry.kind == app.pulse.domain.model.CallKind.VIDEO) "video" else "voice"
    val secondary = BotanicalChrome.muted
    val duration = entry.durationSec.takeIf { !missed && !declined && it > 0 }?.let(::callHistoryDuration)
    val stamp = callHistoryStamp(entry.startedAt, today, zone)
    BoxWithConstraints(
        Modifier.fillMaxWidth().heightIn(min = 64.dp)
            .then(if (entry.conversationId.isNotBlank())
                Modifier.clickable(role = Role.Button, onClickLabel = "Open chat with $peerName", onClick = onPress)
                else Modifier)
            .padding(horizontal = 12.dp, vertical = 9.dp),
    ) {
        val stack = maxWidth < 260.dp || androidx.compose.ui.platform.LocalDensity.current.fontScale >= 1.30f
        val detail = listOfNotNull(stamp, duration).joinToString(" · ")
        Row(
            Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            MirrorAvatar(
                name = peerName, color = entry.peer?.color, isGroup = false, groupId = "",
                online = false, showPresence = false, sizeDp = 42, cornerDp = 21,
                photo = entry.peer?.avatar, avatarSubject = entry.peer?.id,
            )
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(peerName, color = BotanicalChrome.text, fontSize = 16.sp, fontWeight = FontWeight.Medium)
                Row(horizontalArrangement = Arrangement.spacedBy(5.dp), verticalAlignment = Alignment.CenterVertically) {
                    val statusInk = if (missed || declined) Color(0xFFFFB6BD) else secondary
                    MirrorLucideIcon(
                        if (entry.outgoing) "LPhoneOutgoing" else "LPhoneIncoming",
                        tint = statusInk, modifier = Modifier.size(15.dp),
                    )
                    Text("$verb · $kind", color = statusInk, fontSize = 13.sp, lineHeight = 18.sp)
                }
                if (stack && detail.isNotEmpty()) Text(detail, color = secondary, fontSize = 12.sp)
            }
            if (!stack && detail.isNotEmpty()) {
                Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    stamp?.let { Text(it, color = secondary, fontSize = 12.sp) }
                    duration?.let { Text(it, color = secondary, fontSize = 12.sp) }
                }
            }
        }
    }
}

// ── Channels sub-page (channels-page.tsx) ───────────────────────────────────

/** ChannelsPage: Subscribed / Discover directory with real Subscribe pills. */
@Composable
internal fun MirrorChannelsPage(
    repository: PulseRepository,
    onOpenConversation: (String) -> Unit,
    onClose: () -> Unit,
) {
    val epoch = repository.attachmentSessionKey()
    val account = remember(repository, epoch) { repository.boundChannels() }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    var channels by remember(account) { mutableStateOf<List<Channel>?>(null) }
    var errorText by remember(account) { mutableStateOf<String?>(null) }
    var notice by remember(account) { mutableStateOf<String?>(null) }
    var busyId by remember(account) { mutableStateOf<String?>(null) }
    var cursor by remember(account) { mutableStateOf<String?>(null) }
    var next by remember(account) { mutableStateOf<String?>(null) }
    var previous by remember(account) { mutableStateOf<List<String?>>(emptyList()) }
    var tick by remember(account) { mutableStateOf(0) }
    var readTicket by remember(account) { mutableStateOf(0L) }
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && account?.attachmentSessionKey() == epoch
    fun foreground() = lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    suspend fun load() {
        if (!current()) { channels = null; errorText = "Sign in again to view channels."; return }
        val reviewed = cursor
        val ticket = ++readTicket
        val result = requireNotNull(account).channelsPage(mineOnly = false, cursor = reviewed)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!current() || cursor != reviewed || readTicket != ticket) return
        result.fold(onSuccess = { channels = it.items; next = it.nextCursor; errorText = null }, onFailure = {
            channels = null; next = null; errorText = it.message ?: "Could not load channels."
            if ((it as? app.pulse.domain.model.PulseApiException)?.status == 400 && cursor != null) {
                cursor = null; previous = emptyList(); tick++
            }
        })
    }
    LaunchedEffect(account, tick, cursor) {
        load()
    }

    val list = channels.orEmpty()
    val subscribed = list.filter { it.isSubscribed }
    val discover = list.filterNot { it.isSubscribed }
    fun subscribe(channel: Channel) {
        if (busyId != null || !current() || !foreground() || channels?.contains(channel) != true) return
        busyId = channel.id; readTicket++; notice = null
        scope.launch {
            try {
                val outcome = requireNotNull(account).subscribeReviewedChannel(channel)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!current() || !foreground()) return@launch
                outcome.onFailure { notice = it.message ?: "Could not subscribe. Refresh and try again." }
                load()
            } finally { if (current()) busyId = null }
        }
    }
    fun page(older: Boolean) {
        if (busyId != null || !current() || channels == null) return
        if (older) { val after = next ?: return; previous = previous + listOf(cursor); cursor = after }
        else { if (previous.isEmpty()) return; cursor = previous.last(); previous = previous.dropLast(1) }
        channels = null; errorText = null; next = null; notice = null
    }

    MirrorSubPageScaffold(
        title = "Channels",
        subtitle = "Broadcast spaces - only admins post",
        countChip = subscribed.size,
        onClose = onClose,
        onRefresh = { if (busyId == null) { notice = null; tick++ } },
    ) {
        when {
            channels == null && errorText == null -> SubPageSkeletonRows(rows = 3)
            channels == null -> MirrorSubPageEmpty(
                icon = "LRadio",
                title = "Could not load channels",
                copy = errorText ?: "Something went wrong. Tap refresh to retry.",
            )
            list.isEmpty() -> MirrorSubPageEmpty(
                icon = "LRadio",
                title = "No channels yet",
                copy = "Start one from the new-chat sheet - pick New channel. Yours shows up here, and in every subscriber's list.",
            )
            else -> LazyColumn(
                Modifier.fillMaxSize(),
                contentPadding = PaddingValues(bottom = 24.dp),
            ) {
                if (previous.isNotEmpty() || next != null) item(key = "pages") {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        TextButton(onClick = { page(false) }, enabled = previous.isNotEmpty() && busyId == null) { Text("Newer channels") }
                        TextButton(onClick = { page(true) }, enabled = next != null && busyId == null) { Text("Older channels") }
                    }
                }
                if (errorText != null || notice != null) item(key = "err") {
                    Text(
                        (notice ?: errorText).orEmpty(),
                        color = SubPageInk.Rose400,
                        fontSize = 12.sp,
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                    )
                }
                item(key = "sec-sub") {
                    Column {
                        MirrorSectionLabel("Subscribed" + if (subscribed.isNotEmpty()) " · " + subscribed.size else "")
                        if (subscribed.isEmpty()) {
                            Text(
                                "Nothing yet - discover a channel below.",
                                color = SubPageInk.Zinc500,
                                fontSize = 13.sp,
                                lineHeight = 19.sp,
                                modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp),
                            )
                        } else {
                            MirrorGlassGroup {
                                for (channel in subscribed) {
                                    MirrorChannelRow(
                                        channel = channel,
                                        busy = busyId == channel.id,
                                        onPress = { if (current() && foreground() && channel.isSubscribed) onOpenConversation(channel.id) },
                                        onSubscribe = { subscribe(channel) },
                                    )
                                }
                            }
                        }
                    }
                }
                item(key = "sec-disc") {
                    Column {
                        MirrorSectionLabel("Discover")
                        MirrorGlassGroup {
                            for (channel in discover) {
                                MirrorChannelRow(
                                    channel = channel,
                                    busy = busyId == channel.id,
                                    onPress = { if (current() && foreground() && channel.isSubscribed) onOpenConversation(channel.id) },
                                    onSubscribe = { subscribe(channel) },
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}

/** ChannelRow: 44dp glass tile + Radio glyph, meta lines, Open/Subscribe pill. */
@Composable
private fun MirrorChannelRow(
    channel: Channel,
    busy: Boolean,
    onPress: () -> Unit,
    onSubscribe: () -> Unit,
) {
    val accent = BotanicalChrome.accent
    val secondary = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)
    Row(
        Modifier
            .fillMaxWidth()
            .clickable(enabled = !busy, onClick = onPress)
            .padding(horizontal = 12.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Box {
            // fallback tile: glass-deep rounded-2xl + Radio 20dp amber-400
            Box(
                Modifier
                    .size(44.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .background(BotanicalChrome.field)
                    .border(1.dp, BotanicalChrome.border, RoundedCornerShape(16.dp)),
                contentAlignment = Alignment.Center,
            ) {
                MirrorLucideIcon("LRadio", tint = accent, modifier = Modifier.size(20.dp))
            }
            if (channel.unread) {
                Box(
                    Modifier
                        .align(Alignment.TopEnd)
                        .size(10.dp)
                        .clip(CircleShape)
                        .background(SubPageInk.Amber500),
                )
            }
        }
        Column(Modifier.weight(1f)) {
            Text(
                channel.name,
                color = SubPageInk.Zinc50,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                channel.description ?: channel.preview ?: "No description yet",
                color = secondary,
                fontSize = 11.5.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(Modifier.height(2.dp))
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                MirrorLucideIcon("LUsers", tint = secondary, modifier = Modifier.size(12.dp))
                Text(
                    if (channel.memberCount == 1) "1 subscriber" else "${channel.memberCount} subscribers",
                    color = secondary,
                    fontSize = 10.5.sp,
                    fontWeight = FontWeight.Medium,
                )
            }
        }
        if (channel.isSubscribed) {
            Box(
                Modifier
                    .heightIn(min = 48.dp)
                    .clip(CircleShape)
                    .background(accent.copy(alpha = 0.12f))
                    .border(1.dp, BotanicalChrome.border, CircleShape)
                    .clickable(role = Role.Button, onClick = onPress)
                    .padding(horizontal = 12.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text("Open", color = accent, fontSize = 12.sp, fontWeight = FontWeight.Bold)
            }
        } else {
            Box(
                Modifier
                    .heightIn(min = 48.dp)
                    .clip(CircleShape)
                    .background(accent.copy(alpha = if (busy) 0.56f else 1f))
                    .clickable(enabled = !busy, role = Role.Button, onClick = onSubscribe)
                    .padding(horizontal = 14.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    if (busy) "Joining…" else "Subscribe",
                    color = if (busy) BotanicalChrome.text else app.pulse.ui.pulseInkOnAccent(accent),
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
    }
}

/** Two glass rows standing in while a sub-page's first load is in flight. */
@Composable
private fun SubPageSkeletonRows(rows: Int = 2) {
    Column(Modifier.padding(top = 16.dp)) {
        repeat(rows) { index ->
            Box(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp)
                    .height(64.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .background(BotanicalChrome.field),
            )
            if (index != rows - 1) Spacer(Modifier.height(8.dp))
        }
    }
}

// ── Archived sub-page (chats-archived-page.tsx, R92) ────────────────────────

/**
 * R92 - web truth: the kebab Archived row opens the #/chats/archived FULL
 * sub-page (chats-tab.tsx:1614 openArchivedPage -> ChatsArchivedPage:2083),
 * never a bottom sheet. Same recipe as the calls page: zinc-900 page +
 * glass-deep header + count chip; rows reopen the chat, trailing ghost
 * unarchives (web row carries the same unarchive chip).
 */
@Composable
internal fun MirrorArchivedPage(
    archived: List<Conversation>,
    presence: Set<String>,
    onOpen: (Conversation) -> Unit,
    onUnarchive: (Conversation) -> Unit,
    onClose: () -> Unit,
) {
    MirrorSubPageScaffold(
        title = "Archived",
        // web chats-archived-page.tsx:86 subtitle truth
        subtitle = "Muted here - a new message moves a chat back to your inbox",
        countChip = archived.size,
        onClose = onClose,
    ) {
        if (archived.isEmpty()) {
            // web chats-archived-page.tsx:112-118 empty truth
            MirrorSubPageEmpty(
                icon = "LArchive",
                title = "No archived chats",
                copy = "Swipe left on a chat and tap Archive - it waits here. A new message brings it straight back to your inbox.",
            )
        } else {
            LazyColumn(
                Modifier.fillMaxSize(),
                contentPadding = PaddingValues(bottom = 24.dp),
            ) {
                item {
                    MirrorGlassGroup {
                        for (convo in archived) {
                            MirrorArchivedRow(
                                convo = convo,
                                online = convo.otherUserId != null && presence.contains(convo.otherUserId),
                                onPress = { onOpen(convo) },
                                onUnarchive = { onUnarchive(convo) },
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun MirrorArchivedRow(
    convo: Conversation,
    online: Boolean,
    onPress: () -> Unit,
    onUnarchive: () -> Unit,
) {
    Row(
        Modifier
            .fillMaxWidth()
            .clickable(onClick = onPress)
            .padding(horizontal = 10.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        MirrorAvatar(
            name = convo.title,
            color = convo.accentColor,
            isGroup = convo.isGroupish,
            groupId = convo.id,
            online = online,
            showPresence = !convo.isGroupish,
            sizeDp = 44,
            cornerDp = if (convo.isGroupish) 14 else 22,
        )
        Column(Modifier.weight(1f)) {
            Text(
                convo.title,
                color = SubPageInk.Zinc50,
                fontSize = 14.5.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(Modifier.height(2.dp))
            Text(
                convo.lastMessagePreview ?: "No messages yet",
                color = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7),
                fontSize = 12.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        val unarchiveTint = BotanicalChrome.control(MirrorArt.Accent2, 0xFFF2AAC8, 0xFFB7D6C6)
        Box(
            Modifier
                .size(48.dp)
                .clip(CircleShape)
                .background(unarchiveTint.copy(alpha = 0.10f))
                .clickable(role = Role.Button, onClickLabel = "Unarchive chat", onClick = onUnarchive),
            contentAlignment = Alignment.Center,
        ) {
            MirrorLucideIcon("LArchiveRestore", tint = unarchiveTint, modifier = Modifier.size(16.dp))
        }
    }
}

// ── Mentions sub-page (mentions-page.tsx, R92) ──────────────────────────────

/**
 * R92 - web truth: the kebab Mentions row opens the #/mentions FULL sub-page
 * (chats-tab.tsx:1642 openMentionsPage -> MentionsPage:2113), never a bottom
 * sheet. Real GET /api/mentions feed, 30s refetch (web refetchInterval),
 * rows: circular author avatar + semibold name + snippet with the @Me token
 * highlighted (web mark bg-amber-500/15 text-amber-300, mentions-page.tsx:85)
 * + @where row + stamp/chevron column. Error state with retry is honest.
 */
@Composable
internal fun MirrorMentionsPage(
    repository: PulseRepository,
    onOpenConv: (String, String) -> Unit,
    onClose: () -> Unit,
) {
    val epoch = repository.attachmentSessionKey()
    val account = remember(repository, epoch) { repository.boundMentions() }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    var openRequest by remember(repository, epoch) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    var items by remember(epoch) { mutableStateOf<List<MentionItem>?>(null) }
    var errorText by remember(epoch) { mutableStateOf<String?>(null) }
    var cursor by remember(epoch) { mutableStateOf<String?>(null) }
    var next by remember(epoch) { mutableStateOf<String?>(null) }
    var previous by remember(epoch) { mutableStateOf(emptyList<String?>()) }
    var loading by remember(epoch) { mutableStateOf(true) }
    var tick by remember { mutableStateOf(0) }
    var now by remember { mutableStateOf(System.currentTimeMillis()) }
    LaunchedEffect(Unit) {
        while (true) { now = System.currentTimeMillis(); kotlinx.coroutines.delay(1000) }
    }
    LaunchedEffect(repository, epoch, tick, cursor) {
        if (epoch == null || account == null) { loading = false; errorText = "Sign in again to open Mentions."; items = emptyList(); return@LaunchedEffect }
        while (true) {
            loading = true
            val result = account.mentionsPage(cursor)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (repository.attachmentSessionKey() != epoch || account.attachmentSessionKey() != epoch) {
                items = emptyList(); loading = false; return@LaunchedEffect
            }
            result.fold(onSuccess = { items = it.items; next = it.nextCursor; errorText = null }, onFailure = {
                items = emptyList(); next = null
                if ((it as? app.pulse.domain.model.PulseApiException)?.status == 400) { cursor = null; next = null; previous = emptyList(); items = emptyList() }
                errorText = it.message ?: "Could not load mentions."
            })
            loading = false
            kotlinx.coroutines.delay(30_000)
        }
    }

    val list = items?.filter { it.isVisible(now) }
    MirrorSubPageScaffold(
        title = "Mentions",
        // web mentions-page.tsx:204 subtitle truth
        subtitle = "Messages that mention you - tap a row to jump in",
        countChip = list?.size ?: 0,
        onClose = onClose,
        onRefresh = { tick++ },
    ) {
        app.pulse.feature.chat.FeedPageButtons(previous.isNotEmpty(), next != null, loading,
            onPrevious = { if (loading || previous.isEmpty()) return@FeedPageButtons; loading = true; items = null; cursor = previous.last(); previous = previous.dropLast(1) },
            onNext = { if (loading) return@FeedPageButtons; next?.let { value -> loading = true; items = null; previous = previous + listOf(cursor); cursor = value } })
        when {
            list == null -> Column(Modifier.padding(top = 16.dp)) {
                Box(
                    Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 8.dp)
                        .height(64.dp)
                        .clip(RoundedCornerShape(16.dp))
                        .background(BotanicalChrome.field),
                )
                Spacer(Modifier.height(8.dp))
                Box(
                    Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 8.dp)
                        .height(64.dp)
                        .clip(RoundedCornerShape(16.dp))
                        .background(BotanicalChrome.field),
                )
            }
            list.isEmpty() && errorText == null -> MirrorSubPageEmpty(
                icon = "LAtSign",
                title = if (next != null || previous.isNotEmpty()) "No mentions on this page" else "No mentions yet",
                copy = if (next != null) "No matches in this window. Continue searching older history." else "No mentions in this window.",
            )
            errorText != null && list.isEmpty() -> MirrorSubPageEmpty(
                icon = "LAtSign",
                title = "Could not load mentions",
                copy = errorText ?: "Something went wrong.",
            )
            else -> LazyColumn(
                Modifier.fillMaxSize(),
                contentPadding = PaddingValues(bottom = 24.dp),
            ) {
                if (errorText != null) item {
                    Text(errorText.orEmpty(), color = SubPageInk.Rose400, modifier = Modifier.padding(12.dp))
                }
                item {
                    MirrorGlassGroup {
                        for (mention in list) {
                            MirrorMentionRow(
                                mention = mention,
                                onPress = {
                                    if (mention.isVisible() && epoch != null && repository.attachmentSessionKey() == epoch &&
                                        account != null && account.attachmentSessionKey() == epoch &&
                                        lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) {
                                        openRequest?.cancel()
                                        openRequest = scope.launch {
                                            val result = account.verifyMention(mention.conversationId, mention.messageId)
                                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                            if (repository.attachmentSessionKey() != epoch || account.attachmentSessionKey() != epoch ||
                                                !lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) return@launch
                                            if (result.getOrNull() == true && mention.isVisible() && items?.contains(mention) == true) {
                                                onOpenConv(mention.conversationId, mention.messageId)
                                            } else {
                                                items = items.orEmpty().filterNot { it.messageId == mention.messageId }
                                                errorText = "That mention is no longer available. Refresh to try again."
                                            }
                                        }
                                    }
                                },
                            )
                        }
                    }
                }
            }
        }
    }
}

/**
 * web MentionRow (mentions-page.tsx:94-150): circular 44dp author avatar,
 * 14.5sp semibold author, 13sp snippet with the @Me token in amber, 11sp
 * @where row, right column stamp + chevron.
 */
@Composable
private fun MirrorMentionRow(mention: MentionItem, onPress: () -> Unit) {
    val authorName = mention.authorName.ifBlank { "Unknown" }
    val where = mention.conversationName ?: "Direct message"
    val accent = BotanicalChrome.accent
    val secondary = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)

    Row(
        Modifier
            .fillMaxWidth()
            .clickable(onClick = onPress)
            .padding(horizontal = 10.dp, vertical = 10.dp),
        verticalAlignment = Alignment.Top,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        // people are CIRCLES (web:127) - never squircles
        MirrorAvatar(
            name = authorName,
            color = null,
            isGroup = false,
            groupId = "",
            online = false,
            showPresence = false,
            sizeDp = 44,
            cornerDp = 22,
        )
        Column(Modifier.weight(1f)) {
            Text(
                authorName,
                color = SubPageInk.Zinc50,
                fontSize = 14.5.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(Modifier.height(2.dp))
            // snippet with the FIRST @AuthorName token highlighted (web:70-91)
            Text(
                buildAnnotatedString {
                    val token = "@" + authorName
                    val idx = mention.snippet.indexOf(token, ignoreCase = true)
                    if (idx < 0) {
                        append(mention.snippet)
                    } else {
                        val end = idx + token.length
                        append(mention.snippet.substring(0, idx))
                        withStyle(SpanStyle(color = accent, fontWeight = FontWeight.SemiBold)) {
                            append(mention.snippet.substring(idx, end))
                        }
                        append(mention.snippet.substring(end))
                    }
                },
                color = secondary,
                fontSize = 13.sp,
                lineHeight = 17.sp,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(Modifier.height(4.dp))
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                MirrorLucideIcon("LAtSign", tint = accent.copy(alpha = 0.7f), modifier = Modifier.size(12.dp))
                Text(
                    where,
                    color = secondary,
                    fontSize = 11.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
        Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(
                mentionStamp(mention.createdAt),
                color = secondary,
                fontSize = 11.sp,
            )
            MirrorLucideIcon("LChevronRight", tint = SubPageInk.Zinc600, modifier = Modifier.size(16.dp))
        }
    }
}

/** web formatListStamp: today HH:mm, yesterday "Yesterday", else "MMM d". */
private fun mentionStamp(iso: String): String = runCatching {
    val at = Instant.parse(iso).atZone(ZoneId.systemDefault())
    val today = java.time.LocalDate.now()
    val pattern = when (at.toLocalDate()) {
        today -> DateTimeFormatter.ofPattern("HH:mm")
        today.minusDays(1) -> null
        else -> DateTimeFormatter.ofPattern("MMM d")
    }
    pattern?.format(at) ?: "Yesterday"
}.getOrDefault("")
