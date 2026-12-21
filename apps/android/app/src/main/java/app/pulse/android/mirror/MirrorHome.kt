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
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.layout.statusBars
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
import androidx.compose.runtime.DisposableEffect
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
import androidx.compose.ui.focus.focusProperties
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
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.Dp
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
    opticalChrome: Boolean = false,
) {
    val protectedGroup = isGroup && groupId.startsWith("g_")
    var photoLoaded by remember(photo, groupId) { mutableStateOf(false) }
    val tile = if (opticalChrome) authoredChromeDp(sizeDp.toFloat()) else sizeDp.dp
    val corner = if (opticalChrome) authoredChromeDp(cornerDp.toFloat()) else cornerDp.dp
    val initialsSize = sizeDp * if (isGroup) 0.34f else 0.36f
    val presenceDot = (sizeDp * 0.26f).coerceAtLeast(9f)
    Box(modifier = modifier.size(tile)) {
        Box(
            Modifier
                .fillMaxSize()
                .clip(RoundedCornerShape(corner))
                .background(MirrorArt.avatarBrush(color, isGroup, groupId)),
        ) {
            if (protectedGroup || !photoLoaded) Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                // Keep the real initials visible while a photo loads or if its
                // authorized read no longer succeeds.
                Text(
                    text = MirrorArt.initials(name),
                    color = Color.White,
                    fontSize = if (opticalChrome) authoredChromeSp(initialsSize) else initialsSize.sp,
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
            Box(
                Modifier
                    .align(Alignment.BottomEnd)
                    .size(if (opticalChrome) authoredChromeDp(presenceDot) else presenceDot.dp)
                    .clip(CircleShape)
                    .border(if (opticalChrome) authoredChromeDp(2f) else 2.dp, MirrorArt.PresenceRing, CircleShape)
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
    dockFootprint: Dp? = null,
    searchFocusGate: InboxSearchFocusGate? = null,
    searchOwnsForeground: Boolean = true,
) {
    val actionRepository = repository?.boundToCurrentAccount()
    val actionScope = rememberCoroutineScope()
    val actionContext = androidx.compose.ui.platform.LocalContext.current
    // Cache the one-time request outside the lazy header: scrolling back to
    // it must not steal the keyboard after the user moves focus elsewhere.
    val searchFocus = remember { FocusRequester() }
    var requestSearchOnEntry by remember(searching) { mutableStateOf(searching) }
    var editorFocused by remember(searching) { mutableStateOf(false) }
    val searchKeyboard = androidx.compose.ui.platform.LocalSoftwareKeyboardController.current
    val searchFocusManager = androidx.compose.ui.platform.LocalFocusManager.current
    val query = if (searching) searchQuery.trim() else ""
    val searchOwner = repository?.attachmentSessionKey()
    val searchViewer = repository?.viewerId
    DisposableEffect(searchFocusGate, searching, searchOwner, searchViewer, searchFocusManager, searchKeyboard) {
        val visit = if (searching) searchFocusGate?.bind {
            requestSearchOnEntry = false
            if (editorFocused) {
                searchFocusManager.clearFocus(force = true)
                searchKeyboard?.hide()
            }
        } else null
        onDispose { if (visit != null) searchFocusGate?.unbind(visit) }
    }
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
    val maxW = authoredChromeDp(NativePhoneDesign.stageMax.value)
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

    // Keep the regular Inbox wash behind the dock. Search instead measures
    // a non-overlapping viewport so the last result stays hittable above the IME.
    val shellBars = mirrorViewportBars()
    val nativeBottom = with(LocalDensity.current) { shellBars.getBottom(this).toDp() }
    val resultsViewport = Modifier.windowInsetsPadding(shellBars.union(WindowInsets.ime))
    val inboxViewport = Modifier.windowInsetsPadding(shellBars.only(WindowInsetsSides.Top + WindowInsetsSides.Horizontal))
    val referenceHome = referenceMaterialActive()
    val homeSurface = if (referenceHome) {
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
            .then(if (searching) resultsViewport else inboxViewport),
        contentPadding = PaddingValues(
            bottom = if (searching) 12.dp else (dockFootprint ?: nativeBottom) + 12.dp,
        ),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        item {
            Column(Modifier.widthIn(max = maxW)) {
                if (searching) {
                    LaunchedEffect(searching, searchOwnsForeground) {
                        if (requestSearchOnEntry && searchOwnsForeground) {
                            requestSearchOnEntry = false
                            searchFocus.requestFocus()
                        }
                    }
                    Text("Search", color = BotanicalChrome.text, fontSize = authoredChromeSp(21f), lineHeight = authoredChromeSp(26f), fontWeight = FontWeight.SemiBold,
                        softWrap = false, maxLines = 1,
                        modifier = Modifier.padding(start = authoredChromeDp(16f), top = authoredChromeDp(9f), end = authoredChromeDp(16f)).semantics { heading() })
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
                                .padding(start = authoredChromeDp(14f), end = authoredChromeDp(4f)),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
                        ) {
                            MirrorLucideIcon("LSearch", tint = BotanicalChrome.muted, modifier = Modifier.size(authoredChromeDp(16f)))
                            BasicTextField(
                                value = searchQuery,
                                onValueChange = onSearchQuery,
                                singleLine = true,
                                textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 15.sp, lineHeight = 20.sp),
                                cursorBrush = SolidColor(BotanicalChrome.accent),
                                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                                keyboardActions = KeyboardActions(onSearch = { searchKeyboard?.hide(); searchFocusManager.clearFocus() }),
                                modifier = Modifier.weight(1f).heightIn(min = 48.dp)
                                    .focusRequester(searchFocus).focusProperties { canFocus = searchOwnsForeground }
                                    .onFocusChanged { editorFocused = it.isFocused }
                                    .semantics { contentDescription = "Search chats and messages" },
                                decorationBox = { input ->
                                    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterStart) {
                                        if (searchQuery.isEmpty()) Text("Search chats and messages…",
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
                            Text("Cancel", color = BotanicalChrome.accent, fontSize = authoredChromeSp(14f),
                                lineHeight = authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current),
                                softWrap = false, maxLines = 1,
                                fontWeight = FontWeight.Medium, modifier = Modifier.clearAndSetSemantics {})
                        }
                    }
                } else {
                    val heading: @Composable (Modifier) -> Unit = { modifier ->
                        Text("Chats", color = BotanicalChrome.text,
                            style = authoredChromeTextStyle(androidx.compose.material3.MaterialTheme.typography.headlineMedium),
                            fontWeight = FontWeight.SemiBold, softWrap = false, maxLines = 1,
                            overflow = TextOverflow.Ellipsis, modifier = modifier.semantics { heading() })
                    }
                    val controls: @Composable () -> Unit = {
                        Row(horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(3f)), verticalAlignment = Alignment.CenterVertically) {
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
                        start = authoredChromeDp(16f), end = authoredChromeDp(12f),
                        top = authoredChromeDp(15f), bottom = authoredChromeDp(14f),
                    )
                    BoxWithConstraints(headingBox) {
                        val headingInkReserve = authoredChromeDp(78f)
                        val controlReserve = maxOf(48.dp, authoredChromeDp(48f)) * 3 + authoredChromeDp(6f)
                        if (maxWidth < headingInkReserve + controlReserve) {
                            // Same heading and three actual controls on one reachable rail, no alternate layout.
                            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                                verticalAlignment = Alignment.CenterVertically) {
                                heading(Modifier.width(headingInkReserve))
                                controls()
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
                        contentPadding = PaddingValues(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(4f)),
                        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
                    ) {
                        if (ownStory != null) item(key = "own-story") {
                            MirrorStoryCardCell(ownStory, repository, referenceCreationInk = referenceHome, onClick = { onStory(ownStory) })
                        }
                        // Keep compose and view separate full-size targets while a story is live.
                        if (ownStory?.hasActiveStory == true && onAddStory != null) item(key = "add-story") {
                            MirrorAddStoryCell(onAddStory, referenceInk = referenceHome)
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
                            .padding(start = authoredChromeDp(12f), end = authoredChromeDp(12f), top = authoredChromeDp(6f), bottom = authoredChromeDp(8f)),
                        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f)),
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
        if (searching || !referenceHome) item(key = "chat-list-label") {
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
                    .padding(horizontal = authoredChromeDp(12f)),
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
        MirrorLucideIcon(if (LocalLayoutDirection.current == LayoutDirection.Rtl) "LChevronLeft" else "LChevronRight",
            tint = BotanicalChrome.muted, modifier = Modifier.size(authoredChromeDp(15f)))
    }
}

/** App-owned inbox controls keep a quiet resting glyph and a visible press/focus ring. */
@Composable
private fun MirrorHeaderIconButton(glyph: String, label: String, onClick: () -> Unit) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val focused by interaction.collectIsFocusedAsState()
    val reference = referenceMaterialActive()
    val shape = if (reference) CircleShape else RoundedCornerShape(authoredChromeDp(14f))
    Box(
        Modifier
            .size(maxOf(48.dp, authoredChromeDp(48f)))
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
        Box(
            Modifier.size(authoredChromeDp(40f)).clip(shape)
                .background(if (reference) Color(0x20FFF1E9) else Color.Transparent),
            contentAlignment = Alignment.Center,
        ) {
            MirrorLucideIcon(
                glyph,
                tint = if (pressed || focused) BotanicalChrome.accent else BotanicalChrome.text,
                modifier = Modifier.size(authoredChromeDp(20f)),
                description = label,
            )
        }
    }
}

/**
 * Story cell - web StoryRingCell: w-14 column, 46x60 rounded-14 card.
 * Empty You = centered Plus; an active You tile opens the viewer. Unseen = 2dp accent/85 ring; seen =
 * 1dp hairline ring; card interior falls back to the dark initials tile the
 * web renders when a story has no photo; red count badge top-right.
 */
@Composable
internal fun MirrorStoryCardCell(
    story: MirrorStoryCard,
    repository: PulseRepository? = null,
    referenceCreationInk: Boolean = false,
    onClick: () -> Unit,
) {
    val creationOnly = story.isYou && !story.hasActiveStory
    val actionLabel = when {
        creationOnly -> "Add story"
        story.isYou -> "View your stories"
        else -> "View stories by " + story.label
    }
    Column(
        Modifier.width(inboxStoryCellWidth()).heightIn(min = 48.dp).clip(RoundedCornerShape(authoredChromeDp(12f)))
            .clickable(onClickLabel = actionLabel, role = androidx.compose.ui.semantics.Role.Button, onClick = onClick)
            .semantics { contentDescription = actionLabel; if (story.badge > 0) stateDescription = if (story.badge == 1) "1 new update" else "${story.badge} new updates" },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(
            Modifier
                .size(width = authoredChromeDp(ReferenceMeasure.storyWidth.value), height = authoredChromeDp(ReferenceMeasure.storyHeight.value))
                .clip(RoundedCornerShape(authoredChromeDp(9f)))
                .border(
                    width = if (creationOnly) 0.dp else authoredChromeDp(1f),
                    brush = SolidColor(
                        when {
                            creationOnly -> Color.Transparent
                            story.unseen -> Color.White.copy(alpha = 0.42f)
                            else -> MirrorArt.Hairline
                        },
                    ),
                    shape = RoundedCornerShape(authoredChromeDp(9f)),
                )
                .background(
                    when {
                        creationOnly && referenceCreationInk -> SolidColor(InboxEditorialInk.storyTile)
                        story.isYou -> SolidColor(MirrorArt.Chip)
                        else -> SolidColor(Color(0xFF17110C))
                    },
                ),
            contentAlignment = Alignment.Center,
        ) {
            when {
                creationOnly -> {
                    if (referenceCreationInk) InboxStoryAddInk()
                    else MirrorLucideIcon(
                        "LPlus",
                        tint = MirrorArt.Dim,
                        modifier = Modifier.size(authoredChromeDp(20f)),
                        strokeWidth = 2.2f,
                    )
                }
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
                    avatarSubject = story.authorId, opticalChrome = true,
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
                        .padding(end = authoredChromeDp(4f), top = authoredChromeDp(4f))
                        .heightIn(min = authoredChromeDp(15f))
                        .widthIn(min = authoredChromeDp(15f))
                        .clip(CircleShape)
                        .background(BotanicalChrome.accent)
                        .padding(horizontal = authoredChromeDp(4f)),
                    contentAlignment = Alignment.Center,
                ) {
                    Text(
                        if (story.badge > 9) "9+" else story.badge.toString(),
                        color = Color.White,
                        fontSize = authoredChromeSp(9f), maxLines = 1, softWrap = false,
                        fontWeight = FontWeight.Bold,
                        lineHeight = authoredChromeSp(15f),
                    )
                }
            }
        }
        Spacer(Modifier.height(authoredChromeDp(4f)))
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
private fun MirrorAddStoryCell(onAdd: () -> Unit, referenceInk: Boolean) {
    Column(
        Modifier.width(inboxStoryCellWidth()).heightIn(min = 48.dp).clip(RoundedCornerShape(authoredChromeDp(12f)))
            .clickable(onClickLabel = "Add story", role = androidx.compose.ui.semantics.Role.Button, onClick = onAdd),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(
            Modifier.size(width = authoredChromeDp(ReferenceMeasure.storyWidth.value), height = authoredChromeDp(ReferenceMeasure.storyHeight.value))
                .clip(RoundedCornerShape(authoredChromeDp(9f)))
                .background(if (referenceInk) InboxEditorialInk.storyTile else MirrorArt.Chip),
            contentAlignment = Alignment.Center,
        ) {
            if (referenceInk) InboxStoryAddInk()
            else MirrorLucideIcon("LPlus", tint = MirrorArt.Text, modifier = Modifier.size(authoredChromeDp(20f)), strokeWidth = 2.2f)
        }
        Spacer(Modifier.height(authoredChromeDp(4f)))
        Text("Add story", color = MirrorArt.Dim, fontSize = authoredChromeSp(10.5f), lineHeight = authoredChromeSp(13f), softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
            modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center)
    }
}

/** Content text follows the real font converter. Reserve a short name even when
 * the stable-size story artwork is smaller than a native touch target. */
@Composable
private fun inboxStoryCellWidth(): Dp = maxOf(48.dp, authoredChromeDp(ReferenceMeasure.storyWidth.value),
    with(LocalDensity.current) { 10.5.sp.toDp() * 4.5f })

/** Quiet painted cloth behind the native controls; no change to physical hit bounds. */
internal object InboxEditorialInk {
    val selectedChip = Color(0x2EFBEDE6)
    val idleChip = Color(0x300D0706)
    val selectedText = Color(0xFFFFF2EB)
    val idleText = Color(0xFFE1CDC3)
    val counter = Color(0x260D0706)
    val storyTile = Color(0x20F5DED4)
    val storyDisc = Color(0x30110B09)
    val storyPlus = Color(0xFFF4E3DC)
}

/** Measurements are on the paint only; the parent Row is still at least 48dp tall. */
internal fun inboxFilterPaintInset(heightPx: Float, requestedPx: Float): Float =
    requestedPx.coerceIn(0f, (heightPx * .15f).coerceAtLeast(0f))

private fun Modifier.inboxFilterPaint(editorial: Boolean, fill: Color, insetAtRest: Dp): Modifier =
    if (!editorial) background(fill) else drawWithCache {
        val inset = inboxFilterPaintInset(size.height, insetAtRest.toPx())
        val height = size.height - 2f * inset
        val radius = minOf(size.width, height) / 2f
        onDrawBehind {
            drawRoundRect(fill, Offset(0f, inset), Size(size.width, height), CornerRadius(radius, radius))
        }
    }

@Composable
private fun InboxStoryAddInk() {
    Box(
        Modifier.size(authoredChromeDp(22f)).clip(CircleShape).background(InboxEditorialInk.storyDisc),
        contentAlignment = Alignment.Center,
    ) {
        MirrorLucideIcon("LPlus", tint = InboxEditorialInk.storyPlus, modifier = Modifier.size(authoredChromeDp(15f)), strokeWidth = 1.8f)
    }
}

/** A short label still gets a real target. Its painted pill is independent of that target. */
@Composable
private fun InboxFilterControl(
    active: Boolean, editorial: Boolean, fill: Color, onClick: () -> Unit,
    content: @Composable androidx.compose.foundation.layout.RowScope.() -> Unit,
) {
    val shape = RoundedCornerShape(authoredChromeDp(14f))
    Box(Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp).clip(shape)
        .semantics { selected = active }
        .clickable(role = Role.Button, onClick = onClick), contentAlignment = Alignment.Center) {
        Row(Modifier.heightIn(min = authoredChromeDp(48f)).clip(shape)
            .inboxFilterPaint(editorial, fill, authoredChromeDp(7f))
            .padding(horizontal = authoredChromeDp(11f), vertical = authoredChromeDp(5f)),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f)), content = content)
    }
}

/** Native filter and folder chip: full-height controls, independent quiet coat. */
@Composable
private fun MirrorChip(label: String, active: Boolean, onClick: () -> Unit, count: Int = 0) {
    val editorial = referenceMaterialActive()
    val fill = when {
        editorial && active -> InboxEditorialInk.selectedChip
        editorial -> InboxEditorialInk.idleChip
        active -> BotanicalChrome.selectionLow
        else -> Color.Transparent
    }
    val ink = when {
        editorial && active -> InboxEditorialInk.selectedText
        editorial -> InboxEditorialInk.idleText
        active -> BotanicalChrome.accent
        else -> BotanicalChrome.muted
    }

    InboxFilterControl(active, editorial, fill, onClick) {
        if (count > 0) {
            // web idle count bubble: h-[15px] min-w-[15px] px-1 bg-white/10 text-[9px] bold TextSoft
            Box(
                Modifier
                    .heightIn(min = authoredChromeDp(15f))
                    .widthIn(min = authoredChromeDp(15f))
                    .clip(CircleShape)
                    .background(if (editorial) InboxEditorialInk.counter else MirrorArt.White10)
                    .padding(horizontal = authoredChromeDp(4f)),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    if (count > 99) "99+" else count.toString(),
                    color = ink,
                    fontSize = authoredChromeSp(9f), softWrap = false, maxLines = 1,
                    fontWeight = FontWeight.Bold,
                    lineHeight = authoredChromeSp(15f),
                )
            }
        }
        Text(
            label,
            color = ink,
            fontSize = authoredChromeSp(12f), lineHeight = authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current),
            maxLines = 1, softWrap = false,
            fontWeight = FontWeight.Medium,
        )
    }
}

/** Folder chip - web: glyph 14 + name (max 96) + white count bubble. */
@Composable
private fun MirrorFolderChipCell(folder: MirrorFolderChip, active: Boolean, onClick: () -> Unit) {
    val editorial = referenceMaterialActive()
    val fill = when {
        editorial && active -> InboxEditorialInk.selectedChip
        editorial -> InboxEditorialInk.idleChip
        active -> BotanicalChrome.selectionLow
        else -> Color.Transparent
    }
    val ink = when {
        editorial && active -> InboxEditorialInk.selectedText
        editorial -> InboxEditorialInk.idleText
        active -> BotanicalChrome.accent
        else -> BotanicalChrome.muted
    }

    InboxFilterControl(active, editorial, fill, onClick) {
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
                    .heightIn(min = authoredChromeDp(15f))
                    .widthIn(min = authoredChromeDp(15f))
                    .clip(CircleShape)
                    .background(if (editorial) InboxEditorialInk.counter else if (active) BotanicalChrome.selectionLow else MirrorArt.White7)
                    .padding(horizontal = authoredChromeDp(4f)),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    if (folder.count > 99) "99+" else folder.count.toString(),
                    color = ink,
                    fontSize = authoredChromeSp(9f), softWrap = false, maxLines = 1,
                    fontWeight = FontWeight.Bold,
                    lineHeight = authoredChromeSp(15f),
                )
            }
        }
    }
}

/**
 * Reference-shaped conversation row. The content is a single signed room
 * open target; the existing long press and swipe use the same option handlers.
 * The native reading column independently fits the actual clock and status.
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
    // Logical negative offset means "expose the trailing edge" in both directions.
    // Settle the same offset the finger moved, not a spring that trails the finger.
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    var railWidthPx by remember(row.id) { androidx.compose.runtime.mutableIntStateOf(0) }
    val revealPx = railWidthPx.toFloat()
    var dragOffsetPx by remember(row.id) { androidx.compose.runtime.mutableFloatStateOf(0f) }
    var dragging by remember(row.id) { mutableStateOf(false) }
    var swipeOpen by remember(row.id) { mutableStateOf(false) }
    var settleRevision by remember(row.id) { androidx.compose.runtime.mutableIntStateOf(0) }
    val still = app.pulse.ui.LocalPulseReducedMotion.current
    LaunchedEffect(revealPx, dragging, swipeOpen, settleRevision, still) {
        if (!dragging) {
            val target = if (swipeOpen) -revealPx else 0f
            if (still || dragOffsetPx == target) dragOffsetPx = target
            else androidx.compose.animation.core.animate(dragOffsetPx, target, animationSpec = MirrorMotion.snappy()) { value, _ ->
                if (!dragging) dragOffsetPx = value.coerceIn(-revealPx, 0f)
            }
        }
    }
    val chipsAvailable = swipeOpen && !dragging && revealPx > 0f &&
        -dragOffsetPx >= revealPx - 1f && (onPin != null || onArchive != null)
    Box(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp)),
    ) {
        // Measure the actual action labels even when closed. Paint only the strip the row exposes.
        if (onPin != null || onArchive != null) {
            Row(
                Modifier
                    .align(Alignment.CenterEnd)
                    .onSizeChanged { railWidthPx = it.width }
                    .drawWithContent {
                        val exposed = (-dragOffsetPx).coerceIn(0f, size.width)
                        if (exposed > 0f) clipRect(left = if (rtl) 0f else size.width - exposed,
                            right = if (rtl) exposed else size.width) { this@drawWithContent.drawContent() }
                    }
                    .then(if (chipsAvailable) Modifier else Modifier.clearAndSetSemantics {})
                    .padding(end = authoredChromeDp(8f)),
                horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(6f)),
            ) {
                if (onPin != null) {
                    Column(
                        Modifier
                            .sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .background(MirrorArt.Chip)
                            .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(14.dp))
                            .clickable(enabled = chipsAvailable) {
                                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                swipeOpen = false
                                dragging = false
                                onPin()
                            },
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center,
                    ) {
                        MirrorLucideIcon(if (row.pinned) "LPinOff" else "LPin", tint = MirrorArt.Accent2, modifier = Modifier.size(authoredChromeDp(17f)))
                        Text(
                            if (row.pinned) "Unpin" else "Pin",
                            color = MirrorArt.Dim,
                            fontSize = 9.sp, maxLines = 1, softWrap = false,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                }
                if (onArchive != null) {
                    Column(
                        Modifier
                            .sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .background(MirrorArt.Chip)
                            .border(1.dp, MirrorArt.Hairline, RoundedCornerShape(14.dp))
                            .clickable(enabled = chipsAvailable) {
                                haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                                swipeOpen = false
                                dragging = false
                                onArchive()
                            },
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center,
                    ) {
                        MirrorLucideIcon("LArchive", tint = MirrorArt.Accent2, modifier = Modifier.size(authoredChromeDp(17f)))
                        Text(
                            "Archive",
                            color = MirrorArt.Dim,
                            fontSize = 9.sp, maxLines = 1, softWrap = false,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                }
            }
        }
        Row(
            Modifier
                .fillMaxWidth()
                .offset { androidx.compose.ui.unit.IntOffset(dragOffsetPx.roundToInt(), 0) }
                .pointerInput(row.id, rtl, railWidthPx) {
                    if (revealPx <= 0f) return@pointerInput
                    detectHorizontalDragGestures(
                        onDragStart = { dragging = true },
                        onDragEnd = {
                            swipeOpen = -dragOffsetPx >= revealPx / 2f
                            dragging = false
                            settleRevision++
                        },
                        onDragCancel = {
                            dragging = false
                            settleRevision++
                        },
                    ) { change, dragAmount ->
                        change.consume()
                        dragging = true
                        val towardEnd = if (rtl) -dragAmount else dragAmount
                        dragOffsetPx = (dragOffsetPx + towardEnd).coerceIn(-revealPx, 0f)
                    }
                }
                .clip(RoundedCornerShape(16.dp))
                // Keep the inbox on one reading surface. Weight and the live badge carry unread state.
                .combinedClickable(
                    onClick = {
                        if (swipeOpen) {
                            // A tap on the shifted row closes the tray.
                            swipeOpen = false
                            dragging = false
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
                .heightIn(min = maxOf(48.dp, authoredChromeDp(70f)))
                .padding(start = authoredChromeDp(2f), end = authoredChromeDp(4f), top = authoredChromeDp(10f), bottom = authoredChromeDp(10f)),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(12f)),
        ) {
            MirrorAvatar(
                name = row.title,
                color = row.color,
                isGroup = row.isGroup,
                groupId = row.id,
                online = row.online,
                showPresence = !row.isGroup,
                sizeDp = 50,
                cornerDp = 25,
                photo = if (row.isGroup) row.groupPhoto else row.avatarPath,
                avatarSubject = row.avatarSubject, opticalChrome = true,
            )
            InboxConversationContent(row, Modifier.weight(1f))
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
