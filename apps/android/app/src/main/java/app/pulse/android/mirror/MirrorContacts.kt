package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.model.User
import app.pulse.domain.repository.PulseRepository
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.platform.LocalContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch

/** Native Explore entry. Directory results open profiles; existing direct chats stay independent. */
@Composable
internal fun MirrorContacts(
    repository: PulseRepository,
    viewerId: String,
    onOpenConversation: (String) -> Unit,
    onOpenProfile: (String) -> Unit,
    canPresentExploreProfile: () -> Boolean,
    canPresentGlobalChat: () -> Boolean,
    onOpenExploreProfile: (String) -> Unit,
    onGoProfile: () -> Unit,
    onNewGroup: () -> Unit,
    onAdd: () -> Unit,
    dockFootprint: Dp? = null,
) {
    val scope = rememberCoroutineScope()
    val context = LocalContext.current
    var openingUser by remember { mutableStateOf<String?>(null) }
    val epoch = repository.attachmentSessionKey()
    val directory = remember(repository, viewerId, epoch) { repository.boundToCurrentAccount() }
    var query by remember(viewerId, epoch) { mutableStateOf("") }
    var loadedQuery by remember(viewerId, epoch) { mutableStateOf("") }
    var people by remember(viewerId, epoch) { mutableStateOf<List<User>>(emptyList()) }
    var loadError by remember(viewerId) { mutableStateOf(false) }
    var loading by remember(viewerId) { mutableStateOf(true) }
    var loadRevision by remember { mutableStateOf(0) }
    var viewerName by remember { mutableStateOf("") }
    var viewerAbout by remember { mutableStateOf("") }
    var viewerColor by remember { mutableStateOf<String?>(null) }

    // live presence + conversation flows (same repository streams the shell uses)
    val onlineIds by repository.observePresence().collectAsState(initial = emptySet())
    val conversations by repository.observeConversations().collectAsState(initial = emptyList())

    val requested = query.trim()
    val showingMatches = requested.isNotEmpty()
    val browseList = rememberLazyListState()
    val matchesList = rememberLazyListState()
    LaunchedEffect(requested) { if (showingMatches) matchesList.scrollToItem(0) }
    val focus = androidx.compose.ui.platform.LocalFocusManager.current
    val keyboard = androidx.compose.ui.platform.LocalSoftwareKeyboardController.current
    val latestCanOpen by androidx.compose.runtime.rememberUpdatedState(canPresentExploreProfile)
    fun stillOwnsResult(): Boolean = epoch != null && repository.viewerId == viewerId &&
        repository.attachmentSessionKey() == epoch && directory.attachmentSessionKey() == epoch &&
        query.trim() == loadedQuery && latestCanOpen()
    fun departSearch() {
        focus.clearFocus()
        keyboard?.hide()
    }
    LaunchedEffect(directory, viewerId, epoch, requested, loadRevision) {
        if (epoch == null || viewerId.isBlank()) return@LaunchedEffect
        loading = true
        loadError = false
        if (requested.isNotBlank()) kotlinx.coroutines.delay(280)
        val response = directory.users(requested)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (repository.attachmentSessionKey() != epoch || directory.attachmentSessionKey() != epoch) return@LaunchedEffect
        response.onSuccess { loaded ->
            people = loaded.filter { it.id != viewerId }
            loadedQuery = requested
        }.onFailure { loadError = true }
        loading = false
    }
    LaunchedEffect(directory, viewerId, epoch) {
        if (epoch == null) return@LaunchedEffect
        val me = directory.me()
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (repository.attachmentSessionKey() == epoch) {
            viewerName = me?.name.orEmpty()
            viewerAbout = me?.bio.orEmpty()
            viewerColor = me?.color
        }
    }

    val others = if (requested == loadedQuery) people else emptyList()
    val accent = BotanicalChrome.accent
    val secondary = BotanicalChrome.muted

    // DM-membership marks: the DM whose other member is the person (web dmByUserId)
    val dmByUserId = remember(conversations) {
        val map = mutableMapOf<String, String>()
        for (c in conversations) {
            if (!c.isGroupish) {
                val other = c.members.firstOrNull { it.id != viewerId }
                if (other != null) map[other.id] = c.id
            }
        }
        map
    }

    // A-Z index sections ('#' bucket last) - web indexLetterOf
    val sections = others
        .groupBy { indexLetterOf(it.name) }
        .toSortedMap(compareBy({ it == "#" }, { it }))

    Column(
        Modifier
            .fillMaxSize()
            .then(botanicalSurface(app.pulse.ui.LocalPulseUiTheme.current, Modifier.background(app.pulse.ui.seasonalModalBase(SubPageInk.Page))))
            .shellDestinationViewport(dockFootprint).nativePhoneStage(),
    ) {
        // Normalize into a focused reading surface for the entire keyboard transition.
        // No size breakpoint can remount this field or jump the result list midway.
        if (!mirrorViewportImeOpen()) Row(
            Modifier.fillMaxWidth().padding(horizontal = authoredChromeDp(18f), vertical = authoredChromeDp(9f)),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
        ) {
            Text("Explore", color = BotanicalChrome.text, fontSize = authoredChromeSp(28f),
                lineHeight = authoredChromeLineHeight(androidx.compose.material3.LocalTextStyle.current),
                fontWeight = FontWeight.SemiBold, softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f).semantics { heading() })
            ExploreHeaderAction("LUsersRound", "New group", onNewGroup)
            ExploreHeaderAction("LUserPlus", "Add contact", onAdd)
        }
        // This field stays in the same slot when the compact heading disappears.
        ExploreSearchField(query, { query = it }, Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 5.dp))

        LazyColumn(
            Modifier.fillMaxSize(),
            state = if (showingMatches) matchesList else browseList,
            contentPadding = PaddingValues(bottom = 12.dp),
        ) {
            if (loadError && !loading && others.isNotEmpty()) item(key = "retry-directory") {
                androidx.compose.material3.TextButton(onClick = { loadRevision++ },
                    modifier = Modifier.heightIn(min = 48.dp).padding(horizontal = 14.dp)) {
                    Text("Couldn't refresh people. Retry", color = accent)
                }
            }
            if (!showingMatches) item(key = "anuxeve-explore") {
                AnuxeveExplorePanel(repository, viewerId, canPresentExploreProfile,
                    canPresentGlobalChat, onOpenExploreProfile)
            }
            if (!showingMatches) item(key="anuxeve-global"){AnuxeveGlobalChatPanel(repository,viewerId,canPresentGlobalChat)}
            if (others.isEmpty()) {
                item(key = "empty") {
                    Column(
                        Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 9.dp)
                            .profileSeasonalPanel().padding(15.dp),
                        verticalArrangement = Arrangement.spacedBy(5.dp),
                    ) {
                        val title = when {
                            viewerId.isBlank() || epoch == null -> "Sign in to explore"
                            loading || (requested != loadedQuery && !loadError) -> "Finding people…"
                            loadError -> "People unavailable"
                            requested.isNotEmpty() -> "No matching people"
                            else -> "No people to show yet"
                        }
                        Text(title, color = BotanicalChrome.text, fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
                        when {
                            viewerId.isBlank() || epoch == null -> Unit
                            loading || (requested != loadedQuery && !loadError) ->
                                CircularProgressIndicator(modifier = Modifier.size(18.dp), color = accent, strokeWidth = 2.dp)
                            loadError -> androidx.compose.material3.TextButton(
                                onClick = { loadRevision++ }, modifier = Modifier.heightIn(min = 48.dp),
                            ) { Text("Retry", color = accent) }
                            requested.isNotEmpty() ->
                                Text("Try a different name or username.", color = secondary, fontSize = 14.sp, lineHeight = 19.sp)
                            else ->
                                Text("Add a contact to start a conversation.", color = secondary, fontSize = 14.sp, lineHeight = 19.sp)
                        }
                    }
                }
            } else {
                // You card - glass-deep rounded-3xl p-3, opens the profile
                if (!showingMatches) item(key = "you") {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 16.dp, vertical = 12.dp)
                            .profileSeasonalPanel()
                            .clickable(role = Role.Button, onClickLabel = "Open your profile", onClick = onGoProfile)
                            .padding(12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        Box(Modifier.size(44.dp)) {
                            MirrorAvatar(
                                name = viewerName,
                                color = viewerColor,
                                isGroup = false,
                                groupId = "",
                                online = viewerId in onlineIds,
                                showPresence = viewerId in onlineIds,
                                sizeDp = 44,
                                cornerDp = 22,
                            )
                        }
                        Column(Modifier.weight(1f)) {
                            Text(
                                viewerName.ifBlank { "You" },
                                color = BotanicalChrome.text,
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Medium,
                            )
                            if (viewerAbout.isNotBlank()) Text(
                                viewerAbout, color = secondary, fontSize = 13.sp, lineHeight = 18.sp,
                                maxLines = 3, overflow = TextOverflow.Ellipsis,
                            )
                        }
                        MirrorLucideIcon("LChevronRight", tint = accent, modifier = Modifier.size(16.dp))
                    }
                }

                for ((letter, letterPeople) in sections) {
                    item(key = "sec-$letter") {
                        Text(letter, color = secondary, fontSize = 15.sp, fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.fillMaxWidth().padding(start = 20.dp, top = 10.dp, bottom = 4.dp)
                                .semantics { heading() })
                    }
                    items(letterPeople.size, key = { "person-" + letterPeople[it].id }) { i ->
                        val person = letterPeople[i]
                        MirrorPersonRow(
                            person = person,
                            online = person.id in onlineIds,
                            sharesDm = dmByUserId.containsKey(person.id),
                            onProfile = {
                                if (stillOwnsResult()) {
                                    departSearch()
                                    onOpenProfile(person.id)
                                }
                            },
                            onPress = openChat@{
                                if (!stillOwnsResult()) return@openChat
                                val existing = dmByUserId[person.id]
                                if (existing != null) {
                                    departSearch()
                                    onOpenConversation(existing)
                                } else if (openingUser == null) {
                                    openingUser = person.id
                                    scope.launch {
                                        try {
                                            val result = repository.createDm(person.id)
                                            coroutineContext.ensureActive()
                                            if (!stillOwnsResult()) return@launch
                                            result.fold(
                                                onSuccess = {
                                                    departSearch()
                                                    onOpenConversation(it.id)
                                                },
                                                onFailure = {
                                                    android.widget.Toast.makeText(
                                                        context, it.message ?: "Could not open this chat. Try again.",
                                                        android.widget.Toast.LENGTH_SHORT,
                                                    ).show()
                                                },
                                            )
                                        } finally { openingUser = null }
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

@Composable
private fun ExploreSearchField(value: String, onValueChange: (String) -> Unit, modifier: Modifier = Modifier) {
    val shape = RoundedCornerShape(12.dp)
    Row(
        modifier.heightIn(min = 48.dp).clip(shape).background(BotanicalChrome.field)
            .border(1.dp, BotanicalChrome.border, shape).padding(start = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        androidx.compose.foundation.text.BasicTextField(
            value = value,
            onValueChange = { if (it.length <= 64) onValueChange(it) },
            modifier = Modifier.weight(1f).heightIn(min = 48.dp).semantics {
                contentDescription = "Find by name or @username"
            },
            singleLine = true,
            textStyle = androidx.compose.ui.text.TextStyle(color = BotanicalChrome.text, fontSize = 13.sp),
            cursorBrush = androidx.compose.ui.graphics.SolidColor(BotanicalChrome.accent),
            decorationBox = { editor ->
                Box(Modifier.fillMaxWidth().padding(end = if (value.isEmpty()) 12.dp else 4.dp),
                    contentAlignment = Alignment.CenterStart) {
                    if (value.isEmpty()) Text("Find by name or @username", color = BotanicalChrome.muted,
                        fontSize = 13.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    editor()
                }
            },
        )
        if (value.isNotEmpty()) {
            Box(Modifier.size(48.dp).clickable(role = Role.Button) { onValueChange("") }
                .semantics { contentDescription = "Clear search" }, contentAlignment = Alignment.Center) {
                MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(18.dp))
            }
        }
    }
}

@Composable
private fun ExploreHeaderAction(icon: String, label: String, onClick: () -> Unit) {
    PhoneOpticalIconTarget(
        48f, label, onClick,
        paint = Modifier.clip(CircleShape).background(BotanicalChrome.field)
            .then(if (app.pulse.ui.LocalPulseHighContrast.current)
                Modifier.border(authoredChromeDp(1f), BotanicalChrome.border, CircleShape) else Modifier),
    ) {
        MirrorLucideIcon(icon, tint = BotanicalChrome.accent, modifier = Modifier.size(authoredChromeDp(20f)))
    }
}

/** Uppercase index bucket ("A"…"Z", anything else -> "#") - web indexLetterOf. */
private fun indexLetterOf(name: String): String {
    val first = name.trim().firstOrNull()?.uppercaseChar() ?: return "#"
    return if (first in 'A'..'Z') first.toString() else "#"
}

/** A readable profile row and an independent chat target; neither action nests the other. */
@Composable
private fun MirrorPersonRow(person: User, online: Boolean, sharesDm: Boolean, onProfile: () -> Unit, onPress: () -> Unit) {
    val secondary = BotanicalChrome.muted
    val caption = person.statusText.orEmpty().ifBlank { person.bio.orEmpty() }
    Column(Modifier.fillMaxWidth().padding(horizontal = 14.dp)) {
        Row(
            Modifier.fillMaxWidth().padding(vertical = 2.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(3.dp),
        ) {
            Row(
                Modifier.weight(1f).heightIn(min = 58.dp).clip(RoundedCornerShape(14.dp))
                    .clickable(role = Role.Button, onClickLabel = "Open profile", onClick = onProfile)
                    .padding(horizontal = 6.dp, vertical = 7.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                MirrorAvatar(
                    name = person.name, color = person.color, isGroup = false, groupId = "",
                    online = online, showPresence = true, sizeDp = 42, cornerDp = 21,
                )
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Text(person.name, color = BotanicalChrome.text, fontSize = 16.sp, fontWeight = FontWeight.Medium)
                    if (person.handle.isNotBlank()) Text("@${person.handle}", color = secondary, fontSize = 13.sp)
                    if (caption.isNotBlank()) Text(caption, color = secondary, fontSize = 13.sp,
                        lineHeight = 18.sp, maxLines = 3, overflow = TextOverflow.Ellipsis)
                }
                if (!sharesDm) MirrorLucideIcon("LChevronRight", tint = secondary, modifier = Modifier.size(16.dp))
            }
            if (sharesDm) {
                Box(
                    Modifier.size(48.dp).clip(RoundedCornerShape(14.dp))
                        .clickable(role = Role.Button, onClick = onPress)
                        .semantics { contentDescription = "Open chat with ${person.name}" },
                    contentAlignment = Alignment.Center,
                ) {
                    MirrorLucideIcon("LMessageCircle", tint = BotanicalChrome.accent, modifier = Modifier.size(20.dp))
                }
            }
        }
        Spacer(Modifier.padding(start = 58.dp).fillMaxWidth().height(1.dp).background(BotanicalChrome.border))
    }
}
