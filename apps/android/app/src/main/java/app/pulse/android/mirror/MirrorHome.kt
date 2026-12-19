package app.pulse.android.mirror

import app.pulse.domain.sync.isVisibleSearchHit
import kotlinx.coroutines.flow.collect
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.StartOffset
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.keyframes
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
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
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.roundToInt
import app.pulse.domain.model.MessageHit
import app.pulse.domain.model.FeedPage
import app.pulse.domain.repository.PulseRepository
import coil.compose.AsyncImage
import java.time.Instant
import java.time.ZoneId
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import java.time.format.DateTimeFormatter

/**
 * R62 - MirrorHome speaks the web's EXACT chats-tab geometry. Every number
 * below is lifted from src/components/chat/chats-tab.tsx (R54-b artboard
 * block): header 26sp title + three bare 44dp icons, 46x60 rounded-14 story
 * PHOTO CARDS, the 30dp chip rail whose count bubbles are white glass (the
 * signal red badge lives on ROWS only), and flat rows with the trailing
 * 18dp art-badge. Interactions are real: search filters, chips filter,
 * rows open rooms, every header icon opens something.
 */

/** The real All/Unread/Groups filter set (web ChatsListFilter). */
internal enum class MirrorFilter { All, Unread, Groups }

/** One story cell view model - shaped from the domain StoryGroup. */
internal data class MirrorStoryCard(
    val label: String,
    val name: String,
    val color: String,
    val isYou: Boolean,
    val unseen: Boolean,
    val badge: Int,
    val hasActiveStory: Boolean,
    val background: String,
    val authorId: String? = null,
    val authorPhoto: String? = null,
    val photoStory: app.pulse.domain.model.StoryItem? = null,
)

/** One folder chip view model - shaped from the domain FolderSummary. */
internal data class MirrorFolderChip(
    val id: String,
    val name: String,
    val emoji: String,
    val count: Int,
    val conversationIds: List<String> = emptyList(),
)

/** Row view model the home renders (data shaped from the domain Conversation). */
internal data class ConversationRow(
    val id: String,
    val title: String,
    val color: String?,
    val isGroup: Boolean,
    val preview: String,
    val previewPrefix: String = "",
    val previewDeleted: Boolean = false,
    val time: String,
    val unread: Int,
    val online: Boolean,
    val pinned: Boolean,
    val muted: Boolean,
    val streak: Int = 0,
    // R64 - web row affordances the mirror was missing
    val typing: Boolean = false,
    val draft: String? = null,
    val manualUnread: Boolean = false,
    val verificationBadge: app.pulse.domain.model.VerificationBadge? = null,
    val groupPhoto: String? = null,
    val avatarPath: String? = null,
    val avatarSubject: String? = null,
)

private val TIME_FORMAT: DateTimeFormatter =
    DateTimeFormatter.ofPattern("HH:mm").withZone(ZoneId.systemDefault())

/** Row time: HH:mm today, Yesterday, else MMM d - the artboard row clock. */
internal fun MirrorRowTime(iso: String?): String {
    val parsed = iso?.let { runCatching { Instant.parse(it) }.getOrNull() } ?: return ""
    val zoned = parsed.atZone(ZoneId.systemDefault())
    val today = java.time.LocalDate.now()
    val day = zoned.toLocalDate()
    return when {
        day == today -> TIME_FORMAT.format(parsed)
        day == today.minusDays(1) -> "Yesterday"
        else -> DateTimeFormatter.ofPattern("MMM d").format(day)
    }
}

/** Shared artboard avatar tile: gradient fill, initials, presence dot. */
@Composable
internal fun MirrorAvatar(
    name: String,
    color: String?,
    isGroup: Boolean,
    groupId: String,
    online: Boolean,
    showPresence: Boolean,
    sizeDp: Int,
    cornerDp: Int,
    modifier: Modifier = Modifier,
    /** Real uploaded photo path (bare filename or "/api/uploads/...") - null = initials. */
    photo: String? = null,
    avatarSubject: String? = null,
) {
    val protectedGroup = isGroup && groupId.startsWith("g_")
    var photoLoaded by remember(photo, groupId) { mutableStateOf(false) }
    Box(modifier = modifier.size(sizeDp.dp)) {
        Box(
            Modifier
                .fillMaxSize()
                .clip(RoundedCornerShape(cornerDp.dp))
                .background(MirrorArt.avatarBrush(color, isGroup, groupId)),
        ) {
            if (protectedGroup || !photoLoaded) Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                // Keep the real initials visible while a photo loads or if its
                // authorized read no longer succeeds.
                Text(
                    text = MirrorArt.initials(name),
                    color = Color.White,
                    fontSize = (sizeDp * if (isGroup) 0.34f else 0.36f).sp,
                    fontWeight = FontWeight.SemiBold,
                )
            }
            if (protectedGroup && !photo.isNullOrBlank()) {
                app.pulse.feature.chat.ProtectedGroupPhoto(groupId, photo, "$name group photo", Modifier.fillMaxSize())
            } else if (!isGroup && !photo.isNullOrBlank()) {
                app.pulse.ui.media.ReviewedProfileAvatarPhoto(photo, avatarSubject, "$name profile photo", Modifier.fillMaxSize())
            } else if (!protectedGroup && !photo.isNullOrBlank()) {
                AsyncImage(
                    model = mirrorUploadHttp(photo),
                    contentDescription = if (photoLoaded) "$name profile photo" else null,
                    onSuccess = { photoLoaded = true },
                    onLoading = { photoLoaded = false },
                    onError = { photoLoaded = false },
                    contentScale = androidx.compose.ui.layout.ContentScale.Crop,
                    modifier = Modifier.fillMaxSize(),
                )
            }
        }
        if (showPresence) {
            // web: dot = max(9, round(size*0.26)), ring-2 zinc-900, bottom-right
            val dot = (sizeDp * 0.26f).coerceAtLeast(9f)
            Box(
                Modifier
                    .align(Alignment.BottomEnd)
                    .size(dot.dp)
                    .clip(CircleShape)
                    .border(2.dp, MirrorArt.PresenceRing, CircleShape)
                    .background(if (online) MirrorArt.PresenceOnline else MirrorArt.PresenceOffline),
            )
        }
    }
}

/** Home surface: header, story cards, chip rail, flat rows (artboard geometry). */
@Composable
internal fun MirrorHome(
    conversations: List<ConversationRow>,
    /** R77 - true until the first inbox refresh settles (web chats-skeleton). */
    firstLoad: Boolean,
    inboxUnavailable: Boolean,
    retryPending: Boolean,
    retryConversations: () -> Unit,
    stories: List<MirrorStoryCard>,
    folders: List<MirrorFolderChip>,
    viewerName: String,
    searching: Boolean,
    searchQuery: String,
    onSearchQuery: (String) -> Unit,
    onCloseSearch: () -> Unit,
    onOpenSearch: () -> Unit,
    onPhotoStory: () -> Unit,
    pendingRequests: Int,
    onKebab: () -> Unit,
    filter: MirrorFilter,
    onFilter: (MirrorFilter) -> Unit,
    activeFolderId: String?,
    onFolder: (String?) -> Unit,
    onStory: (MirrorStoryCard) -> Unit,
    onAddStory: (() -> Unit)?,
    onOpenConversation: (ConversationRow) -> Unit,
    onRowOptions: (ConversationRow) -> Unit,
    typingIds: Set<String> = emptySet(),
    // R72 - server message search (web /api/search rail in the home search)
    repository: PulseRepository? = null,
    /** R76 - (conversationId, jumpMessageId?) - web jumpToMessage anchor. */
    onOpenConversationId: (String, String?) -> Unit = { _, _ -> },
) {
    val actionRepository = repository?.boundToCurrentAccount()
    val actionScope = rememberCoroutineScope()
    val actionContext = androidx.compose.ui.platform.LocalContext.current
    // Cache the one-time request outside the lazy header: scrolling back to
    // it must not steal the keyboard after the user moves focus elsewhere.
    val searchFocus = remember { FocusRequester() }
    var requestSearchOnEntry by remember(searching) { mutableStateOf(searching) }
    var editorFocused by remember(searching) { mutableStateOf(false) }
    val largeSearchType = LocalDensity.current.fontScale >= 1.45f
    val searchKeyboard = androidx.compose.ui.platform.LocalSoftwareKeyboardController.current
    val searchFocusManager = androidx.compose.ui.platform.LocalFocusManager.current
    val query = if (searching) searchQuery.trim() else ""
    val searchOwner = repository?.attachmentSessionKey()
    val searchViewer = repository?.viewerId
    val messageSearch = rememberMirrorHomeMessageSearch(repository, query, searchOwner, searchViewer)
    var pendingRows by remember { mutableStateOf(emptySet<String>()) }
    fun changeRow(id: String, work: suspend (PulseRepository) -> Result<Unit>) {
        val api = actionRepository ?: return
        if (id in pendingRows) return
        pendingRows = pendingRows + id
        actionScope.launch {
            try {
                work(api).getOrThrow()
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (failure: Exception) {
                android.widget.Toast.makeText(actionContext, failure.message ?: "Couldn't update this chat", android.widget.Toast.LENGTH_LONG).show()
            } finally { pendingRows = pendingRows - id }
        }
    }
    val maxW = 560.dp
    val fontScale = androidx.compose.ui.platform.LocalDensity.current.fontScale
    val spaciousHeader = androidx.compose.ui.platform.LocalConfiguration.current.screenHeightDp >= 620 && fontScale <= 1.15f
    val unreadTotal = conversations.sumOf { maxOf(it.unread, if (it.manualUnread) 1 else 0) }

    // Real filtering, exactly the web rails: All / Unread / Groups + folder.
    val activeFolder = folders.firstOrNull { f -> f.id == activeFolderId }
    val visible = conversations
        .filter { when (filter) {
            MirrorFilter.All -> true
            MirrorFilter.Unread -> it.unread > 0 || it.manualUnread
            MirrorFilter.Groups -> it.isGroup
        } }
        .filter { activeFolder == null || it.id in activeFolder.conversationIds }

    // Web overlay parity: the list viewport runs EDGE-TO-EDGE so rows scroll
    // BEHIND the floating glass dock and stay visible through its translucent
    // panel, exactly like the web's absolute-positioned dock. A layout padding
    // here was a hard clip line that amputated rows mid-glyph above the dock.
    // The final row clears the floating dock and the system navigation inset.
    val homeSurface = if (referenceMaterialActive()) {
        Modifier.referenceScene(ReferenceScene.Inbox)
    } else Modifier
    val inboxList = rememberLazyListState()
    val searchList = rememberLazyListState()
    LaunchedEffect(searching) {
        if (searching) searchList.scrollToItem(0)
    }
    LazyColumn(
        state = if (searching) searchList else inboxList,
        modifier = Modifier
            .fillMaxSize()
            .then(homeSurface)
            .statusBarsPadding(),
        contentPadding = PaddingValues(
            bottom = (84 + 24 * (fontScale - 1f).coerceAtLeast(0f)).dp +
                WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding(),
        ),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        item {
            Column(Modifier.widthIn(max = maxW)) {
                if (searching) {
                    LaunchedEffect(searching) {
                        if (requestSearchOnEntry) {
                            requestSearchOnEntry = false
                            searchFocus.requestFocus()
                        }
                    }
                    Text("Search", color = BotanicalChrome.text, fontSize = 21.sp, lineHeight = 26.sp, fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.padding(start = 16.dp, top = 9.dp, end = 16.dp).semantics { heading() })
                    Row(
                        Modifier.fillMaxWidth().padding(start = 12.dp, end = 12.dp, top = 8.dp, bottom = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                    ) {
                        val fieldShape = RoundedCornerShape(17.dp)
                        Row(
                            Modifier.weight(1f).heightIn(min = 48.dp)
                                .clip(fieldShape).background(BotanicalChrome.composerField)
                                .then(if (editorFocused || app.pulse.ui.LocalPulseHighContrast.current)
                                    Modifier.border(1.dp, if (editorFocused) BotanicalChrome.accent else BotanicalChrome.border, fieldShape)
                                else Modifier)
                                .padding(start = if (largeSearchType) 10.dp else 14.dp, end = 4.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(if (largeSearchType) 2.dp else 8.dp),
                        ) {
                            if (!largeSearchType) MirrorLucideIcon("LSearch", tint = BotanicalChrome.muted, modifier = Modifier.size(16.dp))
                            BasicTextField(
                                value = searchQuery,
                                onValueChange = onSearchQuery,
                                singleLine = true,
                                textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 15.sp, lineHeight = 20.sp),
                                cursorBrush = SolidColor(BotanicalChrome.accent),
                                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                                keyboardActions = KeyboardActions(onSearch = { searchKeyboard?.hide(); searchFocusManager.clearFocus() }),
                                modifier = Modifier.weight(1f).heightIn(min = 48.dp)
                                    .focusRequester(searchFocus).onFocusChanged { editorFocused = it.isFocused }
                                    .semantics { contentDescription = "Search chats and messages" },
                                decorationBox = { input ->
                                    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterStart) {
                                        if (searchQuery.isEmpty()) Text(if (largeSearchType) "Find a chat or message" else "Search chats and messages…",
                                            color = BotanicalChrome.muted, fontSize = 15.sp, maxLines = 1,
                                            overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis,
                                            modifier = Modifier.clearAndSetSemantics {})
                                        input()
                                    }
                                },
                            )
                            if (searchQuery.isNotEmpty()) Box(
                                Modifier.size(48.dp).clip(RoundedCornerShape(14.dp))
                                    .semantics { contentDescription = "Clear search" }
                                    .clickable(role = Role.Button) {
                                        onSearchQuery(""); searchFocus.requestFocus(); searchKeyboard?.show()
                                    },
                                contentAlignment = Alignment.Center,
                            ) { MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(14.dp)) }
                        }
                        Box(
                            Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                                .clip(RoundedCornerShape(14.dp))
                                .semantics { contentDescription = "Cancel search" }
                                .clickable(role = Role.Button) {
                                    searchFocusManager.clearFocus()
                                    searchKeyboard?.hide()
                                    onCloseSearch()
                                },
                            contentAlignment = Alignment.Center,
                        ) {
                            if (largeSearchType) MirrorLucideIcon("LChevronLeft", tint = BotanicalChrome.accent, modifier = Modifier.size(18.dp))
                            else Text("Cancel", color = BotanicalChrome.accent, fontSize = 14.sp,
                                fontWeight = FontWeight.Medium, modifier = Modifier.clearAndSetSemantics {})
                        }
                    }
                } else {
                    val heading: @Composable (Modifier) -> Unit = { modifier ->
                        Text("Chats", color = BotanicalChrome.text,
                            style = androidx.compose.material3.MaterialTheme.typography.headlineMedium,
                            fontWeight = FontWeight.SemiBold,
                            modifier = modifier.semantics { heading() })
                    }
                    val controls: @Composable () -> Unit = {
                        Row(horizontalArrangement = Arrangement.spacedBy(3.dp), verticalAlignment = Alignment.CenterVertically) {
                            MirrorHeaderIconButton("LSearch", "Search chats and messages", onOpenSearch)
                            MirrorHeaderIconButton("LCamera", "Create photo update", onPhotoStory)
                            Box {
                                val label = if (pendingRequests > 0) "More options, $pendingRequests pending requests" else "More options"
                                MirrorHeaderIconButton("LKebab", label, onKebab)
                                if (pendingRequests > 0) Box(
                                    Modifier.align(Alignment.TopEnd).padding(5.dp).size(7.dp)
                                        .clip(CircleShape).background(BotanicalChrome.accent),
                                )
                            }
                        }
                    }
                    val headingBox = Modifier.fillMaxWidth().padding(
                        start = 16.dp, end = 12.dp, top = if (spaciousHeader) 15.dp else 8.dp,
                        bottom = if (spaciousHeader) 14.dp else 8.dp,
                    )
                    BoxWithConstraints(headingBox) {
                        if (maxWidth < (156f + 96f * fontScale).dp) {
                            Column(Modifier.fillMaxWidth()) {
                                heading(Modifier.fillMaxWidth())
                                Box(Modifier.align(Alignment.End)) { controls() }
                            }
                        } else {
                            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                                heading(Modifier.weight(1f))
                                controls()
                            }
                        }
                    }

                    val ownStory = stories.firstOrNull { it.isYou }
                    val otherStories = stories.filterNot { it.isYou }
                    androidx.compose.foundation.lazy.LazyRow(
                        modifier = Modifier.fillMaxWidth(),
                        contentPadding = PaddingValues(start = 12.dp, end = 12.dp, top = 4.dp, bottom = 4.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        if (ownStory != null) item(key = "own-story") {
                            MirrorStoryCardCell(ownStory, repository, onClick = { onStory(ownStory) })
                        }
                        // Keep compose and view separate full-size targets while a story is live.
                        if (ownStory?.hasActiveStory == true && onAddStory != null) item(key = "add-story") {
                            MirrorAddStoryCell(onAddStory)
                        }
                        items(otherStories.size, key = { index ->
                            "peer-story:" + (otherStories[index].authorId ?: "slot-" + index)
                        }) { index ->
                            val story = otherStories[index]
                            MirrorStoryCardCell(story, repository, onClick = { onStory(story) })
                        }
                    }

                    // Let system font scaling and long folder lists keep every chip reachable.
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState())
                            .padding(start = 12.dp, end = 12.dp, top = 6.dp, bottom = 8.dp),
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        MirrorChip(
                            label = "All",
                            active = filter == MirrorFilter.All,
                            onClick = { onFilter(MirrorFilter.All) },
                        )
                        MirrorChip(
                            label = "Unread",
                            active = filter == MirrorFilter.Unread,
                            onClick = { onFilter(MirrorFilter.Unread) },
                            // web: idle Unread chip carries the white glass count bubble
                            count = if (filter != MirrorFilter.Unread) unreadTotal else 0,
                        )
                        MirrorChip(
                            label = "Groups",
                            active = filter == MirrorFilter.Groups,
                            onClick = { onFilter(MirrorFilter.Groups) },
                        )
                        if (folders.isNotEmpty()) {
                            // web divider: h-4 w-px hairline mx-0.5
                            Box(
                                Modifier
                                    .padding(horizontal = 2.dp)
                                    .height(16.dp)
                                    .width(1.dp)
                                    .background(MirrorArt.Hairline),
                            )
                            for (folder in folders) {
                                MirrorFolderChipCell(
                                    folder = folder,
                                    active = activeFolderId == folder.id,
                                    onClick = { onFolder(if (activeFolderId == folder.id) null else folder.id) },
                                )
                            }
                        }
                    }
                }
                Spacer(Modifier.height(4.dp))
            }
        }

        // The active inbox filters are hidden in search. Search every chat in
        // the inbox projection instead of claiming that a hidden filter has no matches.
        val shown = if (searching) conversations.filter { row ->
            query.isEmpty() || row.title.contains(query, ignoreCase = true) || row.preview.contains(query, ignoreCase = true)
        } else visible
        item(key = "chat-list-label") {
            Text(if (searching) "Chats in your inbox" else "Conversations", color = BotanicalChrome.muted,
                fontSize = if (searching) 15.sp else 13.sp, fontWeight = FontWeight.SemiBold,
                modifier = Modifier.widthIn(max = maxW).fillMaxWidth().padding(horizontal = 20.dp, vertical = 8.dp)
                    .semantics { heading() })
        }
        if (searching && (inboxUnavailable || firstLoad || shown.isEmpty())) {
            item(key = "home-local-search-state") {
                val loading = firstLoad || retryPending
                val label = when {
                    loading -> if (shown.isEmpty()) "Checking inbox chats…" else "Checking for more inbox chats…"
                    inboxUnavailable -> when {
                        shown.isNotEmpty() -> "Showing saved inbox chats. A refresh couldn’t be confirmed."
                        query.isBlank() -> "Couldn’t refresh the inbox."
                        else -> "Couldn’t check the inbox for matching chats."
                    }
                    query.isBlank() -> "No chats in your inbox yet."
                    else -> "No matching chats in your inbox."
                }
                MirrorSearchNotice(
                    label = label,
                    modifier = Modifier.widthIn(max = maxW).fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
                    loading = loading, retry = retryConversations.takeIf { inboxUnavailable && !loading },
                    retryLabel = "Retry inbox",
                )
            }
        }
        items(shown, key = { it.id }) { row ->
            Box(
                Modifier
                    .widthIn(max = maxW)
                    .padding(horizontal = 12.dp),
            ) {
                MirrorConversationRow(
                    row = if (row.id in typingIds) row.copy(typing = true) else row,
                    onOpen = { onOpenConversation(row) },
                    onOptions = { onRowOptions(row) },
                    // R74 - swipe chips run the SAME handlers the option sheet uses
                    onPin = {
                        changeRow(row.id) { it.togglePin(row.id, !row.pinned) }
                    },
                    onArchive = {
                        changeRow(row.id) { it.archive(row.id, true) }
                    },
                )
            }
        }
        if (!searching && shown.isEmpty()) {
            item {
                if (firstLoad) {
                    app.pulse.ui.PulseConversationLoadingRows(5, "Checking conversations",
                        Modifier.widthIn(max=maxW).fillMaxWidth().padding(horizontal=12.dp), darkSurface=true)
                } else if (inboxUnavailable) {
                    if (retryPending) {
                        Text("Checking conversations…", color = BotanicalChrome.text, textAlign = TextAlign.Center,
                            modifier = Modifier.widthIn(max = maxW).fillMaxWidth().padding(16.dp))
                    } else {
                        val notice = if (conversations.isEmpty()) "Couldn’t confirm whether there are any conversations."
                            else "Couldn’t refresh. Only saved conversations are shown."
                        app.pulse.ui.PulseRecoveryNotice(notice, "Retry conversations", retryConversations,
                            Modifier.widthIn(max = maxW).padding(horizontal = 12.dp, vertical = 8.dp), pinnedDark = true)
                    }
                } else {
                    val title = when {
                        activeFolder != null -> "No chats in this folder"
                        filter == MirrorFilter.Unread -> "No unread chats"
                        filter == MirrorFilter.Groups -> "No group chats"
                        else -> "No chats here yet"
                    }
                    val detail = when {
                        activeFolder != null -> "Switch folders or clear this filter."
                        filter == MirrorFilter.Unread -> "You’re caught up."
                        filter == MirrorFilter.Groups -> "Your group conversations will appear here."
                        else -> "Start a conversation to see it here."
                    }
                    val action = when {
                        activeFolder != null -> "Clear folder filter"
                        filter != MirrorFilter.All -> "Show all chats"
                        else -> null
                    }
                    val shape = RoundedCornerShape(18.dp)
                    Column(
                        Modifier.widthIn(max = maxW).fillMaxWidth().padding(horizontal = 16.dp, vertical = 18.dp)
                            .background(BotanicalChrome.groupSurface, shape)
                            .padding(horizontal = 18.dp, vertical = 18.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(6.dp),
                    ) {
                        Text(title, color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold,
                            fontSize = 14.sp, textAlign = TextAlign.Center)
                        Text(detail, color = BotanicalChrome.muted, fontSize = 12.sp, textAlign = TextAlign.Center)
                        if (action != null) {
                            androidx.compose.material3.TextButton(onClick = {
                                when {
                                    activeFolder != null -> onFolder(null)
                                    else -> onFilter(MirrorFilter.All)
                                }
                            }) { Text(action, color = BotanicalChrome.accent, textAlign = TextAlign.Center) }
                        }
                    }
                }
            }
        }
        if (searching && query.isNotEmpty()) {
            item(key = "home-message-search-heading") {
                MirrorHomeMessageSearchHeader(
                    modifier = Modifier.widthIn(max = maxW).fillMaxWidth(), query = query,
                    lookup = messageSearch, signed = searchOwner != null && !searchViewer.isNullOrBlank() && repository != null,
                )
            }
            val hits = (messageSearch.load as? MirrorInboxMessageLookup.Page)?.value?.items.orEmpty()
                .filter { it.id.isNotBlank() && it.conversationId.isNotBlank() && it.isVisibleSearchHit() }
            items(hits, key = { "global-message-search:${it.conversationId}:${it.id}" }) { hit ->
                MirrorHomeSearchHit(hit, modifier = Modifier.widthIn(max = maxW).fillMaxWidth().padding(horizontal = 16.dp),
                    onOpen = {
                        if (searchOwner != null && repository?.attachmentSessionKey() == searchOwner &&
                            repository?.viewerId == searchViewer && hit.isVisibleSearchHit()) {
                            onOpenConversationId(hit.conversationId, hit.id)
                        }
                    },
                )
            }
        }
    }
}

private sealed interface MirrorInboxMessageLookup {
    data object Loading : MirrorInboxMessageLookup
    data object Unavailable : MirrorInboxMessageLookup
    data class Page(val value: FeedPage<MessageHit>) : MirrorInboxMessageLookup
}

private class MirrorInboxMessageSearchUi(
    val load: MirrorInboxMessageLookup,
    val position: MirrorInboxSearchPosition,
    val onMove: (MirrorInboxSearchPosition) -> Unit,
)

/** Own page state above the lazy items so a scroll cannot reopen the first
 * page or restart the query. The existing signed repository remains the only
 * source of message result visibility and pagination. */
@Composable
private fun rememberMirrorHomeMessageSearch(
    repository: PulseRepository?,
    query: String,
    owner: String?,
    viewer: String?,
): MirrorInboxMessageSearchUi {
    var position by remember(repository, query, owner, viewer) { mutableStateOf(MirrorInboxSearchPosition()) }
    var load by remember(repository, query, owner, viewer, position) {
        mutableStateOf<MirrorInboxMessageLookup>(MirrorInboxMessageLookup.Loading)
    }
    LaunchedEffect(repository, query, owner, viewer, position) {
        if (repository == null || owner == null || viewer.isNullOrBlank() ||
            mirrorInboxMessageQueryState(query) != MirrorInboxMessageQueryState.Ready
        ) return@LaunchedEffect
        val requested = position
        val account = repository.boundToCurrentAccount()
        fun ownsRequest(): Boolean = requested == position && account.viewerId == viewer &&
            account.attachmentSessionKey() == owner && repository.viewerId == viewer && repository.attachmentSessionKey() == owner
        kotlinx.coroutines.delay(250)
        if (!ownsRequest()) return@LaunchedEffect
        try {
            account.observeSearchPage(query, requested.cursor).collect { result ->
                if (!ownsRequest()) {
                    if (requested == position) load = MirrorInboxMessageLookup.Unavailable
                    return@collect
                }
                load = result.fold(
                    onSuccess = { MirrorInboxMessageLookup.Page(it) },
                    onFailure = { MirrorInboxMessageLookup.Unavailable },
                )
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            if (ownsRequest()) load = MirrorInboxMessageLookup.Unavailable
        }
    }
    val display = if (repository != null && owner != null && repository.attachmentSessionKey() == owner &&
        repository.viewerId == viewer) load else MirrorInboxMessageLookup.Unavailable
    return MirrorInboxMessageSearchUi(display, position) { chosen -> position = chosen }
}

@Composable
@OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
private fun MirrorHomeMessageSearchHeader(
    modifier: Modifier,
    query: String,
    lookup: MirrorInboxMessageSearchUi,
    signed: Boolean,
) {
    val position = lookup.position
    val page = (lookup.load as? MirrorInboxMessageLookup.Page)?.value
    val older = page?.let { position.older(it.hasMore, it.nextCursor) }
    val newer = position.newer()
    val eligibility = mirrorInboxMessageQueryState(query)
    val ready = signed && eligibility == MirrorInboxMessageQueryState.Ready
    val loading = ready && lookup.load == MirrorInboxMessageLookup.Loading
    val landing = when {
        eligibility == MirrorInboxMessageQueryState.TooShort -> "Type at least two characters to search messages."
        eligibility == MirrorInboxMessageQueryState.TooLong -> "Use a shorter phrase to search messages."
        !signed -> "Message search isn’t available in this session."
        loading -> "Searching messages…"
        page == null -> "Couldn’t check messages. You can still open the chats above."
        else -> when (mirrorInboxMessageSummary(page.items.count { it.isVisibleSearchHit() }, page.cached, page.hasMore, older != null, newer != null)) {
            MirrorInboxMessageSummary.CurrentResults ->
                if (page.hasMore && older == null) "Older results couldn’t be confirmed." else null
            MirrorInboxMessageSummary.SavedResults -> "Showing saved results. A refresh couldn’t be confirmed."
            MirrorInboxMessageSummary.SavedPageEmpty -> "No saved matches on this page. Current results couldn’t be confirmed."
            MirrorInboxMessageSummary.MoreHistory -> "No visible matches on this page. You can search older history."
            MirrorInboxMessageSummary.PageUnavailable -> "No visible matches on this page. The next page couldn’t be confirmed."
            MirrorInboxMessageSummary.LaterPageEmpty -> "No visible matches on this page."
            MirrorInboxMessageSummary.NoMatches -> "No matching messages."
        }
    }
    Column(modifier.padding(start = 16.dp, end = 16.dp, top = 12.dp, bottom = 5.dp),
        verticalArrangement = Arrangement.spacedBy(5.dp)) {
        Text("Messages", color = BotanicalChrome.text, fontSize = 16.sp, lineHeight = 21.sp, fontWeight = FontWeight.SemiBold,
            modifier = Modifier.semantics { heading() })
        if (landing != null) MirrorSearchNotice(
            label = landing,
            modifier = Modifier.fillMaxWidth(),
            loading = loading,
            retry = if (ready && !loading && (page == null || page.cached || (page.hasMore && older == null))) {
                { lookup.onMove(position.retry()) }
            } else null,
            retryLabel = "Retry messages",
        )
        if (ready && (newer != null || older != null)) {
            androidx.compose.foundation.layout.FlowRow(Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                if (newer != null) androidx.compose.material3.TextButton(
                    modifier = Modifier.heightIn(min = 48.dp), enabled = !loading,
                    onClick = { lookup.onMove(newer) },
                ) { Text("Newer results", color = if (loading) BotanicalChrome.muted else BotanicalChrome.accent) }
                if (older != null) androidx.compose.material3.TextButton(
                    modifier = Modifier.heightIn(min = 48.dp), enabled = !loading,
                    onClick = { lookup.onMove(older) },
                ) { Text("Search older history", color = if (loading) BotanicalChrome.muted else BotanicalChrome.accent) }
            }
        }
    }
}

@Composable
private fun MirrorSearchNotice(label: String, modifier: Modifier, loading: Boolean, retry: (() -> Unit)?, retryLabel: String) {
    Column(modifier.background(BotanicalChrome.groupSurface, RoundedCornerShape(14.dp))
        .padding(horizontal = 12.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(7.dp)) {
            if (loading) {
                if (app.pulse.ui.LocalPulseReducedMotion.current) {
                    MirrorLucideIcon("LClock", tint = BotanicalChrome.muted, modifier = Modifier.size(16.dp))
                } else androidx.compose.material3.CircularProgressIndicator(
                    color = BotanicalChrome.accent, strokeWidth = 2.dp,
                    modifier = Modifier.size(16.dp).clearAndSetSemantics {},
                )
            }
            Text(label, color = BotanicalChrome.muted, fontSize = 13.sp, lineHeight = 18.sp,
                modifier = Modifier.weight(1f).then(if (loading) Modifier else Modifier.semantics { liveRegion = LiveRegionMode.Polite }))
        }
        if (retry != null) androidx.compose.material3.TextButton(onClick = retry, modifier = Modifier.heightIn(min = 48.dp)) {
            Text(retryLabel, color = BotanicalChrome.accent)
        }
    }
}

@Composable
private fun MirrorHomeSearchHit(hit: MessageHit, modifier: Modifier, onOpen: () -> Unit) {
    val interaction = remember(hit.id, hit.conversationId) { MutableInteractionSource() }
    val focused by interaction.collectIsFocusedAsState()
    val pressed by interaction.collectIsPressedAsState()
    val shape = RoundedCornerShape(14.dp)
    val chat = hit.conversationName.ifBlank { "Chat" }
    val sender = hit.senderName.takeIf { it.isNotBlank() }
    val time = MirrorRowTime(hit.createdAt)
    val displayContent = hit.content.ifBlank { if (hit.imageOnly) "Photo" else if (hit.isFile) "Document" else "Message" }
    Row(modifier.padding(vertical = 2.dp).heightIn(min = 52.dp).clip(shape)
        .background(if (focused || pressed) BotanicalChrome.pressedSurface else BotanicalChrome.groupSurface)
        .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
        .clickable(interactionSource = interaction, indication = null, role = Role.Button,
            onClickLabel = "Open message", onClick = onOpen)
        .padding(horizontal = 10.dp, vertical = 9.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(9.dp)) {
        Box(Modifier.size(32.dp).clip(RoundedCornerShape(10.dp)).background(BotanicalChrome.field),
            contentAlignment = Alignment.Center) {
            MirrorLucideIcon(if (hit.imageOnly) "LImage" else if (hit.isFile) "LFile" else "LMessageCircle",
                tint = BotanicalChrome.accent, modifier = Modifier.size(17.dp))
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text(chat, color = BotanicalChrome.text, fontSize = 14.sp, lineHeight = 19.sp,
                fontWeight = FontWeight.SemiBold, maxLines = 2, overflow = TextOverflow.Ellipsis)
            if (sender != null || time.isNotBlank()) Text(listOfNotNull(sender, time.takeIf { it.isNotBlank() }).joinToString(" · "),
                color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp, maxLines = 2, overflow = TextOverflow.Ellipsis)
            Text(displayContent, color = BotanicalChrome.text, fontSize = 14.sp, lineHeight = 19.sp, maxLines = 3,
                overflow = TextOverflow.Ellipsis)
        }
        MirrorLucideIcon("LChevronRight", tint = BotanicalChrome.muted, modifier = Modifier.size(15.dp))
    }
}

/** App-owned inbox controls keep a quiet resting glyph and a visible press/focus ring. */
@Composable
private fun MirrorHeaderIconButton(glyph: String, label: String, onClick: () -> Unit) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val focused by interaction.collectIsFocusedAsState()
    val shape = RoundedCornerShape(14.dp)
    Box(
        Modifier
            .size(48.dp)
            .clip(shape)
            .background(if (pressed || focused) BotanicalChrome.selectionLow else Color.Transparent)
            .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
            .clickable(
                interactionSource = interaction,
                indication = null,
                role = androidx.compose.ui.semantics.Role.Button,
                onClick = onClick,
            ),
        contentAlignment = Alignment.Center,
    ) {
        MirrorLucideIcon(
            glyph,
            tint = if (pressed || focused) BotanicalChrome.accent else BotanicalChrome.text,
            modifier = Modifier.size(20.dp),
            description = label,
        )
    }
}

/**
 * Story cell - web StoryRingCell: w-14 column, 46x60 rounded-14 card.
 * Empty You = centered Plus; an active You tile opens the viewer. Unseen = 2dp accent/85 ring; seen =
 * 1dp hairline ring; card interior falls back to the dark initials tile the
 * web renders when a story has no photo; red count badge top-right.
 */
@Composable
internal fun MirrorStoryCardCell(story: MirrorStoryCard, repository: PulseRepository? = null, onClick: () -> Unit) {
    val creationOnly = story.isYou && !story.hasActiveStory
    val actionLabel = when {
        creationOnly -> "Add story"
        story.isYou -> "View your stories"
        else -> "View stories by " + story.label
    }
    Column(
        Modifier.width(ReferenceMeasure.storyWidth).clip(RoundedCornerShape(12.dp))
            .clickable(onClickLabel = actionLabel, role = androidx.compose.ui.semantics.Role.Button, onClick = onClick)
            .semantics { contentDescription = actionLabel; if (story.badge > 0) stateDescription = if (story.badge == 1) "1 new update" else "${story.badge} new updates" },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(
            Modifier
                .size(width = ReferenceMeasure.storyWidth, height = ReferenceMeasure.storyHeight)
                .clip(RoundedCornerShape(9.dp))
                .border(
                    width = if (creationOnly) 0.dp else 1.dp,
                    brush = SolidColor(
                        when {
                            creationOnly -> Color.Transparent
                            story.unseen -> Color.White.copy(alpha = 0.42f)
                            else -> MirrorArt.Hairline
                        },
                    ),
                    shape = RoundedCornerShape(9.dp),
                )
                .background(
                    if (story.isYou) SolidColor(MirrorArt.Chip)
                    else SolidColor(Color(0xFF17110C)),
                ),
            contentAlignment = Alignment.Center,
        ) {
            when {
                creationOnly -> MirrorLucideIcon(
                    "LPlus",
                    tint = MirrorArt.Dim,
                    modifier = Modifier.size(20.dp),
                    strokeWidth = 2.2f,
                )
                else -> MirrorAvatar(
                    name = story.name,
                    color = story.color,
                    isGroup = false,
                    groupId = "",
                    online = false,
                    showPresence = false,
                    sizeDp = if (story.authorPhoto == null) 30 else 44,
                    cornerDp = if (story.authorPhoto == null) 15 else 9,
                    photo = story.authorPhoto,
                    avatarSubject = story.authorId,
                )
            }
            val photo = story.photoStory
            val path = photo?.imagePath
            val epoch = repository?.attachmentSessionKey()
            if (photo != null && path != null && epoch != null && repository != null) {
                val signed = remember(repository, epoch) { repository.boundStoryComposer() }
                val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
                val lifecycleState by lifecycle.currentStateFlow.collectAsState()
                if (signed != null && lifecycleState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) {
                    key(epoch, photo.id, path) {
                        app.pulse.feature.stories.StoryPhotoStage(
                            storyId = photo.id, imagePath = path, caption = photo.caption,
                            owns = {
                                repository.attachmentSessionKey() == epoch && signed.attachmentSessionKey() == epoch &&
                                    lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
                                    photo.expiresAtEpochMs > System.currentTimeMillis()
                            },
                            load = { signed.downloadStoryPhoto(photo.id, it).getOrThrow() },
                            onDisplayed = {}, onRetry = {}, onSkip = {}, showCaption = false, thumbnail = true,
                        )
                    }
                }
            }
            if (!story.isYou && story.badge > 1) {
                // web: absolute right-1 top-1 h-[15px] min-w-[15px] px-1 text-[9px] bold art-badge
                Box(
                    Modifier
                        .align(Alignment.TopEnd)
                        .padding(end = 4.dp, top = 4.dp)
                        .heightIn(min = 15.dp)
                        .widthIn(min = 15.dp)
                        .clip(CircleShape)
                        .background(BotanicalChrome.accent)
                        .padding(horizontal = 4.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        if (story.badge > 9) "9+" else story.badge.toString(),
                        color = Color.White,
                        fontSize = 9.sp,
                        fontWeight = FontWeight.Bold,
                        lineHeight = 15.sp,
                    )
                }
            }
        }
        Spacer(Modifier.height(4.dp))
        Text(
            story.label,
            color = MirrorArt.Dim,
            fontSize = 10.5.sp,
            lineHeight = 13.sp,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.fillMaxWidth(),
            textAlign = TextAlign.Center,
        )
    }
}

@Composable
private fun MirrorAddStoryCell(onAdd: () -> Unit) {
    Column(
        Modifier.width(ReferenceMeasure.storyWidth).clip(RoundedCornerShape(12.dp))
            .clickable(onClickLabel = "Add story", role = androidx.compose.ui.semantics.Role.Button, onClick = onAdd),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(
            Modifier.size(width = ReferenceMeasure.storyWidth, height = ReferenceMeasure.storyHeight).clip(RoundedCornerShape(9.dp)).background(MirrorArt.Chip),
            contentAlignment = Alignment.Center,
        ) {
            MirrorLucideIcon("LPlus", tint = MirrorArt.Text, modifier = Modifier.size(20.dp), strokeWidth = 2.2f)
        }
        Spacer(Modifier.height(4.dp))
        Text("Add story", color = MirrorArt.Dim, fontSize = 10.5.sp, lineHeight = 13.sp, maxLines = 2,
            modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center)
    }
}

/** Artboard chip - web ART_CHIP_CLS: h-30 px-3.5 rounded-full 13sp medium. */
@Composable
private fun MirrorChip(label: String, active: Boolean, onClick: () -> Unit, count: Int = 0) {
    val fill = if (active) BotanicalChrome.selectionLow else Color.Transparent
    val ink = if (active) BotanicalChrome.accent else BotanicalChrome.muted

    Row(
        Modifier
            .heightIn(min = 48.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(fill)
            .semantics { selected = active }
            .clickable(role = androidx.compose.ui.semantics.Role.Button, onClick = onClick)
            .padding(horizontal = 11.dp, vertical = 5.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        if (count > 0) {
            // web idle count bubble: h-[15px] min-w-[15px] px-1 bg-white/10 text-[9px] bold TextSoft
            Box(
                Modifier
                    .heightIn(min = 15.dp)
                    .widthIn(min = 15.dp)
                    .clip(CircleShape)
                    .background(MirrorArt.White10)
                    .padding(horizontal = 4.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    if (count > 99) "99+" else count.toString(),
                    color = ink,
                    fontSize = 9.sp,
                    fontWeight = FontWeight.Bold,
                    lineHeight = 15.sp,
                )
            }
        }
        Text(
            label,
            color = ink,
            fontSize = 12.sp,
            fontWeight = FontWeight.Medium,
        )
    }
}

/** Folder chip - web: glyph 14 + name (max 96) + white count bubble. */
@Composable
private fun MirrorFolderChipCell(folder: MirrorFolderChip, active: Boolean, onClick: () -> Unit) {
    val fill = if (active) BotanicalChrome.selectionLow else Color.Transparent
    val ink = if (active) BotanicalChrome.accent else BotanicalChrome.muted

    Row(
        Modifier
            .heightIn(min = 48.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(fill)
            .semantics { selected = active }
            .clickable(role = androidx.compose.ui.semantics.Role.Button, onClick = onClick)
            .padding(horizontal = 11.dp, vertical = 5.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Text(folder.emoji, fontSize = 14.sp)
        Text(
            folder.name,
            color = ink,
            fontSize = 12.sp,
            fontWeight = FontWeight.Medium,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.widthIn(max = 152.dp),
        )
        if (folder.count > 0) {
            Box(
                Modifier
                    .heightIn(min = 15.dp)
                    .widthIn(min = 15.dp)
                    .clip(CircleShape)
                    .background(if (active) BotanicalChrome.selectionLow else MirrorArt.White7)
                    .padding(horizontal = 4.dp),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    if (folder.count > 99) "99+" else folder.count.toString(),
                    color = ink,
                    fontSize = 9.sp,
                    fontWeight = FontWeight.Bold,
                    lineHeight = 15.sp,
                )
            }
        }
    }
}

/**
 * Artboard conversation row - web ArtConversationRow (R64 re-audit, exact):
 * px-1.5 wrapper + rounded-2xl px-2 py-2.5 gap-3 flat row, 50dp avatar,
 * L1 = name 15 semibold baseline + [streak chip] + time 11 tabular
 * (TextSoft semibold when unread, Faint otherwise); L2 = typing dots /
 * Draft line / preview 13 Dim, then the rotated FILLED pin (size-3), the
 * BellOff muted chip, and the FLAT signal-red 18dp art-badge (web R54-b
 * replaced the old gradient pill with var(--art-red)). Long-press opens
 * the web's ChatOptionsSheet rows; press opens the room.
 */
@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun MirrorConversationRow(
    row: ConversationRow,
    onOpen: () -> Unit,
    onOptions: () -> Unit,
    // R74 - swipe-left action chips (web chats-row.tsx R27-e/R43): the same
    // pin/archive handlers the option menu uses, revealed behind the row.
    onPin: (() -> Unit)? = null,
    onArchive: (() -> Unit)? = null,
) {
    val haptics = LocalHapticFeedback.current
    val hasUnread = row.unread > 0 || row.manualUnread
    // swipe state (web SWIPE_REVEAL_PX 112 / SWIPE_OPEN_THRESHOLD_PX 56).
    // Plain offset state + a state-driven settle spring: no suspend calls
    // inside the drag lambda (it is not a coroutine context).
    val density = LocalDensity.current
    val revealPx = with(density) { 112.dp.toPx() }
    val openThresholdPx = with(density) { 56.dp.toPx() }
    var dragOffsetPx by remember(row.id) { androidx.compose.runtime.mutableFloatStateOf(0f) }
    var dragging by remember(row.id) { mutableStateOf(false) }
    var swipeOpen by remember(row.id) { mutableStateOf(false) }
    val still = app.pulse.ui.LocalPulseReducedMotion.current
    val settle by androidx.compose.animation.core.animateFloatAsState(
        targetValue = when {
            dragging -> dragOffsetPx
            swipeOpen -> -revealPx
            else -> 0f
        },
        animationSpec = if (still) androidx.compose.animation.core.snap() else MirrorMotion.snappy(),
        label = "swipeSettle",
    )
    val dragX = if (dragging) dragOffsetPx else settle
    val chipsVisible = swipeOpen && (onPin != null || onArchive != null)
    Box(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp)),
    ) {
        // swipe-left glass action chips (web L230-296): Pin/Unpin + Archive
        if (chipsVisible) {
            Row(
                Modifier
                    .align(Alignment.CenterEnd)
                    .padding(end = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                if (onPin != null) {
                    Column(
                        Modifier
                            .size(48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .background(MirrorArt.Chip)
                            .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(14.dp))
                            .clickable {
                                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                swipeOpen = false
                                dragging = false
                                dragOffsetPx = 0f
                                onPin()
                            },
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center,
                    ) {
                        MirrorLucideIcon(if (row.pinned) "LPinOff" else "LPin", tint = MirrorArt.Accent2, modifier = Modifier.size(17.dp))
                        Text(
                            if (row.pinned) "Unpin" else "Pin",
                            color = MirrorArt.Dim,
                            fontSize = 9.sp,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                }
                if (onArchive != null) {
                    Column(
                        Modifier
                            .size(48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .background(MirrorArt.Chip)
                            .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(14.dp))
                            .clickable {
                                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                swipeOpen = false
                                dragging = false
                                dragOffsetPx = 0f
                                onArchive()
                            },
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center,
                    ) {
                        MirrorLucideIcon("LArchive", tint = MirrorArt.Accent2, modifier = Modifier.size(17.dp))
                        Text(
                            "Archive",
                            color = MirrorArt.Dim,
                            fontSize = 9.sp,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                }
            }
        }
        Row(
            Modifier
                .fillMaxWidth()
                .offset { androidx.compose.ui.unit.IntOffset(dragX.roundToInt(), 0) }
                .pointerInput(row.id) {
                    detectHorizontalDragGestures(
                        onDragEnd = {
                            val opened = -dragOffsetPx >= openThresholdPx
                            swipeOpen = opened
                            dragging = false
                            dragOffsetPx = 0f
                        },
                        onDragCancel = {
                            dragging = false
                            dragOffsetPx = 0f
                        },
                    ) { change, dragAmount ->
                        change.consume()
                        dragging = true
                        dragOffsetPx = (dragOffsetPx + dragAmount).coerceIn(-revealPx, 0f)
                    }
                }
                .clip(RoundedCornerShape(16.dp))
                .background(if (hasUnread) BotanicalChrome.groupSurface else Color.Transparent)
                .combinedClickable(
                    onClick = {
                        if (swipeOpen) {
                            // web L193: a tap on an open row closes the tray
                            swipeOpen = false
                            dragging = false
                            dragOffsetPx = 0f
                        } else {
                            onOpen()
                        }
                    },
                    onLongClick = onOptions,
                )
                .semantics {
                    contentDescription = if (row.isGroup) "Open group ${row.title}" else "Open chat with ${row.title}"
                    if (hasUnread) stateDescription = if (row.unread > 0) "${row.unread} unread" else "Marked unread"
                }
                .heightIn(min = 68.dp)
                .padding(horizontal = 8.dp, vertical = 9.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            MirrorAvatar(
                name = row.title,
                color = row.color,
                isGroup = row.isGroup,
                groupId = row.id,
                online = row.online,
                showPresence = !row.isGroup,
                sizeDp = 48,
                cornerDp = 24,
                photo = if (row.isGroup) row.groupPhoto else row.avatarPath,
                avatarSubject = row.avatarSubject,
            )
        Column(Modifier.weight(1f)) {
            // L1 - BASELINE row: name ... streak chip + time (web items-baseline).
            // The name OWNS all the free space (weight fill) so the chip + time
            // right group sits flush at the row end on EVERY row - the web's
            // justify-between. The old weight(fill=false) name + second weighted
            // spacer split the free space 50/50 regardless of the name width,
            // leaving the time floating at a name-length-dependent x (crooked
            // column the user circled).
            Row(verticalAlignment = Alignment.CenterVertically) {
                Row(Modifier.weight(1f), verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        row.title,
                        color = BotanicalChrome.text,
                        fontSize = 16.sp,
                        fontWeight = if (hasUnread) FontWeight.SemiBold else FontWeight.Medium,
                        lineHeight = 20.sp,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f, fill = false),
                    )
                    MirrorVerifiedMark(row.verificationBadge, Modifier.padding(start = 5.dp))
                }
                if (row.streak > 0) {
                    // web streak chip: bg-white/[0.06] px-1.5 py-0.5 text-10 bold Dim ring hairline
                    Row(
                        Modifier
                            .clip(CircleShape)
                            .background(MirrorArt.Chip)
                            .border(1.dp, MirrorArt.Hairline, CircleShape)
                            .padding(horizontal = 6.dp, vertical = 2.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(2.dp),
                    ) {
                        MirrorLucideIcon("LFlame", tint = MirrorArt.Dim, modifier = Modifier.size(12.dp))
                        Text("${row.streak}", color = MirrorArt.Dim, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                    }
                    Spacer(Modifier.width(6.dp))
                }
                Text(
                    row.time,
                    color = if (hasUnread) MirrorArt.TextSoft else MirrorArt.Faint,
                    fontSize = 11.sp,
                    fontWeight = if (hasUnread) FontWeight.SemiBold else FontWeight.Normal,
                    modifier = Modifier.alignByBaseline(),
                )
            }
            Spacer(Modifier.height(2.dp))
            // L2 - typing | Draft | preview ... rotated pin + muted chip + flat red badge
            Row(verticalAlignment = Alignment.CenterVertically) {
                Row(
                    Modifier.weight(1f),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(0.dp),
                ) {
                    when {
                        row.typing -> {
                            // web: 3 bouncing accent dots + italic typing… (accent-2)
                            MirrorTypingDotsSmall()
                            Spacer(Modifier.width(6.dp))
                            Text(
                                "typing…",
                                color = MirrorArt.Accent2,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Medium,
                                fontStyle = FontStyle.Italic,
                                maxLines = 1,
                            )
                        }
                        !row.draft.isNullOrBlank() -> {
                            MirrorLucideIcon("LPencilLine", tint = MirrorArt.Accent, modifier = Modifier.size(12.dp))
                            Spacer(Modifier.width(4.dp))
                            Text(
                                "Draft:",
                                color = MirrorArt.Accent2,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.SemiBold,
                            )
                            Spacer(Modifier.width(4.dp))
                            Text(
                                row.draft!!, // captured for the smart-cast
                                color = MirrorArt.Dim,
                                fontSize = 13.sp,
                                fontStyle = FontStyle.Italic,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                        else -> {
                            if (row.previewPrefix.isNotEmpty()) {
                                Text(
                                    row.previewPrefix,
                                    color = MirrorArt.Faint,
                                    fontSize = 13.sp,
                                    maxLines = 1,
                                )
                            }
                            MirrorEmojiText(
                                row.preview,
                                color = MirrorArt.Dim,
                                fontSize = 13.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                                // web: deleted tombstones render italic
                                fontStyle = if (row.previewDeleted) FontStyle.Italic else FontStyle.Normal,
                            )
                        }
                    }
                }
                if (row.pinned) {
                    // web: Pin size-3 rotate-45 fill art-faint (rotated + FILLED)
                    MirrorLucideIcon(
                        "LPin",
                        tint = MirrorArt.Faint,
                        modifier = Modifier.size(12.dp).graphicsLayer { rotationZ = 45f },
                        filled = true,
                    )
                    Spacer(Modifier.width(6.dp))
                }
                if (row.muted) {
                    // web muted chip: BellOff size-3 in a white/[0.08] pill, count when unread
                    Row(
                        Modifier
                            .clip(CircleShape)
                            .background(if (hasUnread) MirrorArt.White10 else Color.Transparent)
                            .padding(horizontal = 4.dp, vertical = 2.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(2.dp),
                    ) {
                        MirrorLucideIcon("LBellOff", tint = MirrorArt.Faint, modifier = Modifier.size(12.dp))
                        if (hasUnread) {
                            Text(
                                if (row.unread > 99) "99+" else row.unread.toString(),
                                color = MirrorArt.TextSoft,
                                fontSize = 10.sp,
                                fontWeight = FontWeight.Bold,
                            )
                        }
                    }
                    Spacer(Modifier.width(4.dp))
                }
                if (hasUnread && row.unread > 0) {
                    // web R54-b art-badge: FLAT var(--art-red), h-18 min-w-18 px-1.5 text-11 bold
                    Box(
                        Modifier
                            .heightIn(min = 18.dp)
                            .widthIn(min = 18.dp)
                            .clip(CircleShape)
                            .background(BotanicalChrome.accent)
                            .padding(horizontal = 6.dp),
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(
                            if (row.unread > 99) "99+" else row.unread.toString(),
                            color = BotanicalChrome.selectedInk,
                            fontSize = 11.sp,
                            fontWeight = FontWeight.SemiBold,
                            lineHeight = 18.sp,
                        )
                    }
                } else if (hasUnread) {
                    // manual mark-as-unread dot (web size-2.5 art-badge)
                    Box(
                        Modifier
                            .padding(horizontal = 3.dp)
                            .size(10.dp)
                            .clip(CircleShape)
                            .background(BotanicalChrome.accent),
                    )
                }
            }
        }
    }
    }
}

/** The chat-list typing dots: 3 x 3.5dp accent dots, y bounce + opacity pulse. */
@Composable
internal fun MirrorTypingDotsSmall() {
    Row(horizontalArrangement = Arrangement.spacedBy(2.dp), verticalAlignment = Alignment.CenterVertically) {
        for (i in 0..2) {
            val transition = rememberInfiniteTransition(label = "listTyper$i")
            val y by transition.animateFloat(
                initialValue = 0f,
                targetValue = 0f,
                animationSpec = infiniteRepeatable(
                    animation = keyframes {
                        durationMillis = 900
                        0f at 0 using LinearEasing
                        -2.5f at 250 using LinearEasing
                        0f at 500
                    },
                    initialStartOffset = StartOffset(i * 150),
                ),
                label = "listTyperY$i",
            )
            val alpha by transition.animateFloat(
                initialValue = 0.45f,
                targetValue = 0.45f,
                animationSpec = infiniteRepeatable(
                    animation = keyframes {
                        durationMillis = 900
                        0.45f at 0
                        1f at 250
                        0.45f at 500
                    },
                    initialStartOffset = StartOffset(i * 150),
                ),
                label = "listTyperA$i",
            )
            Box(
                Modifier
                    .offset(y = y.dp)
                    .size(3.5.dp)
                    .graphicsLayer { this.alpha = alpha }
                    .clip(CircleShape)
                    .background(MirrorArt.Accent),
            )
        }
    }
}
