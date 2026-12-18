package app.pulse.android.mirror

import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.semantics.Role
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.model.User
import app.pulse.domain.repository.PulseRepository
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.platform.LocalContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

/**
 * R66 - the Contacts tab (contacts-tab.tsx verbatim conversion): the real
 * A-Z indexed people directory the home kebab opens on the web. Zinc-900
 * page, glass header (Contacts + "N people on this Pulse · M online"), the
 * You card, sticky glass letter rails, PersonRow anatomy (presence halo,
 * @handle, Chat chip, status line, hairline divider) and the Add flow that
 * creates REAL DMs. Rows open the person's conversation (create-if-needed),
 * the same real action the web's user page "Message" button performs.
 */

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
    val onlineCount = others.count { it.id in onlineIds }
    val accent = BotanicalChrome.accent
    val secondary = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)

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
            .statusBarsPadding(),
    ) {
        // header: border-b zinc-800/80, "Contacts" xl bold + count subtitle
        Column(
            Modifier
                .fillMaxWidth()
                .background(BotanicalChrome.control(SubPageInk.Panel, 0xD9211824, 0xD9172425))
                .border(1.dp, BotanicalChrome.control(SubPageInk.PanelBorder, 0x3EC9A6BF, 0x43AAC8BE)),
        ) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(start = 16.dp, end = 16.dp, top = 12.dp, bottom = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Column(Modifier.weight(1f)) {
                    Text("Explore", color = SubPageInk.Zinc50, fontSize = 26.sp, fontWeight = FontWeight.Medium)
                    if (loadError && !loading && others.isNotEmpty()) Text("Couldn't refresh people. Tap to retry.", color = accent,
                        fontSize = 12.sp, modifier = Modifier.clickable { loadRevision++ }.padding(vertical = 8.dp))
                    Text(
                        others.size.toString() + (if (others.size == 1) " person" else " people") +
                            " in these results · $onlineCount online",
                        color = secondary,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Medium,
                    )
                }
                // glass-pill 40dp UsersRound (new group)
                Box(
                    Modifier
                        .size(48.dp)
                        .clip(CircleShape)
                        .background(BotanicalChrome.control(SubPageInk.GlassPill, 0xDC211824, 0xDC172425))
                        .border(1.dp, BotanicalChrome.control(SubPageInk.PanelBorder, 0x3EC9A6BF, 0x43AAC8BE), CircleShape)
                        .clickable(role = Role.Button, onClickLabel = "New group", onClick = onNewGroup),
                    contentAlignment = Alignment.Center,
                ) {
                    MirrorLucideIcon("LUsersRound", tint = SubPageInk.Zinc300, modifier = Modifier.size(18.dp))
                }
                // glass-pill h-10 Add (amber, UserPlus)
                Row(
                    Modifier
                        .heightIn(min = 48.dp)
                        .clip(CircleShape)
                        .background(BotanicalChrome.control(SubPageInk.GlassPill, 0xDC211824, 0xDC172425))
                        .border(1.dp, BotanicalChrome.control(SubPageInk.PanelBorder, 0x3EC9A6BF, 0x43AAC8BE), CircleShape)
                        .clickable(onClick = onAdd)
                        .padding(horizontal = 14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    MirrorLucideIcon("LUserPlus", tint = accent, modifier = Modifier.size(16.dp))
                    Text("Add", color = accent, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                }
            }
            Box(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 8.dp)) {
                MirrorSheetInput(value = query, placeholder = "Find by name or @username", max = 64, onValue = { query = it })
            }
            Box(
                Modifier
                    .fillMaxWidth()
                    .height(1.dp)
                    .background(Color(0x1AFFFFFF)),
            )
        }

        LazyColumn(
            Modifier.fillMaxSize(),
            contentPadding = PaddingValues(bottom = 92.dp),
        ) {
            item(key = "anuxeve-explore") {
                AnuxeveExplorePanel(repository, viewerId, canPresentExploreProfile,
                    canPresentGlobalChat, onOpenExploreProfile)
            }
            item(key="anuxeve-global"){AnuxeveGlobalChatPanel(repository,viewerId,canPresentGlobalChat)}
            if (others.isEmpty()) {
                item(key = "empty") {
                    Column(
                        Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 12.dp, vertical = 8.dp)
                            .clip(RoundedCornerShape(24.dp))
                            .background(BotanicalChrome.panel)
                            .border(1.dp, BotanicalChrome.border, RoundedCornerShape(24.dp))
                            .padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        Box(
                            Modifier
                                .size(56.dp)
                                .clip(RoundedCornerShape(16.dp))
                                .background(accent.copy(alpha = 0.14f)),
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LUsersRound", tint = accent, modifier = Modifier.size(28.dp))
                        }
                        Spacer(Modifier.height(12.dp))
                        Text(
                            when {
                                loading -> "Loading contacts…"
                                loadError -> "Contacts unavailable"
                                else -> "It's quiet in here"
                            },
                            color = BotanicalChrome.text, fontSize = 14.sp, fontWeight = FontWeight.SemiBold,
                        )
                        Spacer(Modifier.height(4.dp))
                        when {
                            loading -> CircularProgressIndicator(modifier = Modifier.size(18.dp), color = accent, strokeWidth = 2.dp)
                            loadError -> androidx.compose.material3.TextButton(onClick = { loadRevision++ }) {
                                Text("Retry contacts", color = accent)
                            }
                            else -> Text(
                                "No other contacts yet. Add someone to get started.",
                                color = secondary,
                                fontSize = 12.sp,
                                lineHeight = 18.sp,
                                textAlign = androidx.compose.ui.text.style.TextAlign.Center,
                            )
                        }
                    }
                }
            } else {
                // You card - glass-deep rounded-3xl p-3, opens the profile
                item(key = "you") {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 16.dp, vertical = 12.dp)
                            .clip(RoundedCornerShape(24.dp))
                            .background(BotanicalChrome.control(SubPageInk.Panel, 0xD9211824, 0xD9172425))
                            .border(1.dp, BotanicalChrome.control(SubPageInk.PanelBorder, 0x3EC9A6BF, 0x43AAC8BE), RoundedCornerShape(24.dp))
                            .clickable(onClick = onGoProfile)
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
                                online = true,
                                showPresence = true,
                                sizeDp = 44,
                                cornerDp = 22,
                            )
                        }
                        Column(Modifier.weight(1f)) {
                            Text(
                                viewerName.ifBlank { "You" },
                                color = SubPageInk.Zinc100,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Text(
                                viewerAbout,
                                color = secondary,
                                fontSize = 12.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                        MirrorLucideIcon("LChevronRight", tint = accent, modifier = Modifier.size(16.dp))
                    }
                }

                for ((letter, letterPeople) in sections) {
                    item(key = "sec-$letter") {
                        Column {
                            // sticky glass letter header: h-7 rounded-full mx-3 px-3
                            Row(
                                Modifier
                                    .fillMaxWidth()
                                    .padding(horizontal = 12.dp, vertical = 4.dp)
                                    .heightIn(min = 28.dp)
                                    .clip(CircleShape)
                                    .background(BotanicalChrome.control(SubPageInk.Panel, 0xD9211824, 0xD9172425))
                                    .border(1.dp, BotanicalChrome.control(SubPageInk.PanelBorder, 0x3EC9A6BF, 0x43AAC8BE), CircleShape)
                                    .padding(horizontal = 12.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                Text(
                                    letter,
                                    color = SubPageInk.Zinc400,
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.Bold,
                                    letterSpacing = 1.5.sp,
                                )
                                Text(
                                    letterPeople.size.toString(),
                                    color = secondary,
                                    fontSize = 10.sp,
                                    fontWeight = FontWeight.SemiBold,
                                )
                            }
                            for (person in letterPeople) {
                                MirrorPersonRow(
                                    person = person,
                                    online = person.id in onlineIds,
                                    sharesDm = dmByUserId.containsKey(person.id),
                                    // row tap = profile page (web #/user/:id), Chat chip = DM
                                    onProfile = { onOpenProfile(person.id) },
                                    onPress = {
                                        val existing = dmByUserId[person.id]
                                        if (existing != null) {
                                            onOpenConversation(existing)
                                        } else {
                                            if (openingUser == null) {
                                                openingUser = person.id
                                                scope.launch {
                                                    try {
                                                        val result = repository.createDm(person.id)
                                                        coroutineContext.ensureActive()
                                                        result.fold(
                                                            onSuccess = { onOpenConversation(it.id) },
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
}

/** Uppercase index bucket ("A"…"Z", anything else -> "#") - web indexLetterOf. */
private fun indexLetterOf(name: String): String {
    val first = name.trim().firstOrNull()?.uppercaseChar() ?: return "#"
    return if (first in 'A'..'Z') first.toString() else "#"
}

/** PersonRow: 44dp avatar + presence halo, name/@handle, Chat chip, divider. */
@Composable
private fun MirrorPersonRow(person: User, online: Boolean, sharesDm: Boolean, onProfile: () -> Unit, onPress: () -> Unit) {
    val accent = BotanicalChrome.accent
    val secondary = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7)
    Column(Modifier.fillMaxWidth()) {
        Row(
            Modifier
                .fillMaxWidth()
                .clickable(role = Role.Button, onClickLabel = "Open profile", onClick = onProfile)
                .padding(horizontal = 8.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Box(Modifier.size(44.dp)) {
                if (online) {
                    // pulsing amber halo ring behind online avatars (web PresenceGlow:
                    // -inset-[3px] ring-2 ring-amber-400/60 breathing alpha)
                    val pulse by rememberInfiniteTransition(label = "presenceHalo").animateFloat(
                        initialValue = 0.65f,
                        targetValue = 0.18f,
                        animationSpec = infiniteRepeatable(
                            animation = androidx.compose.animation.core.tween(900),
                            repeatMode = RepeatMode.Reverse,
                        ),
                        label = "haloAlpha",
                    )
                    Box(
                        Modifier
                            .align(Alignment.Center)
                            .size(50.dp)
                            .clip(CircleShape)
                            .border(2.dp, Color(0x99F59E0B).copy(alpha = pulse)),
                    )
                }
                MirrorAvatar(
                    name = person.name,
                    color = person.color,
                    isGroup = false,
                    groupId = "",
                    online = online,
                    showPresence = true,
                    sizeDp = 44,
                    cornerDp = 22,
                )
            }
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(
                        person.name,
                        color = SubPageInk.Zinc100,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Medium,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    if (person.handle.isNotBlank()) {
                        Text(
                            "@" + person.handle,
                            color = accent,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.SemiBold,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                    if (sharesDm) {
                        Row(
                            Modifier
                                .heightIn(min = 16.dp)
                                .clip(CircleShape)
                                .background(accent.copy(alpha = 0.14f))
                                .border(1.dp, accent.copy(alpha = 0.28f), CircleShape)
                                .clickable(role = Role.Button, onClickLabel = "Open chat", onClick = onPress)
                                .padding(horizontal = 6.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(4.dp),
                        ) {
                            MirrorLucideIcon("LMessageCircle", tint = accent, modifier = Modifier.size(10.dp))
                            Text("Chat", color = accent, fontSize = 9.sp, fontWeight = FontWeight.Bold)
                        }
                    }
                }
                Text(
                    listOfNotNull(person.statusText).joinToString(" ").ifBlank { person.bio.orEmpty() },
                    color = secondary,
                    fontSize = 12.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            MirrorLucideIcon("LChevronRight", tint = secondary, modifier = Modifier.size(16.dp))
        }
        // hairline divider indented under the text column (ml-[60px])
        Box(
            Modifier
                .padding(start = 60.dp)
                .fillMaxWidth()
                .height(1.dp)
                .background(BotanicalChrome.border),
        )
    }
}
