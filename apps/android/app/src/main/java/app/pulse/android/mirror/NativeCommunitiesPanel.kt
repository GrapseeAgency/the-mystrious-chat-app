package app.pulse.android.mirror

import android.os.SystemClock
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.*
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull
import java.util.UUID

@Composable
internal fun NativeCommunitiesEntry(repository: PulseRepository, owner: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    var scoped by remember(repository, owner, epoch) { mutableStateOf<PulseRepository?>(null) }
    var unavailable by remember(repository, owner, epoch) { mutableStateOf(false) }
    Column(modifier.fillMaxWidth()) {
        TextButton(enabled = owner.isNotBlank() && epoch != null, onClick = {
            scoped = repository.boundNativeCommunities()
            unavailable = scoped == null
        }) { Text("Communities") }
        if (unavailable) Text("Sign in to open communities.", style = MaterialTheme.typography.bodySmall)
    }
    val selected = scoped
    if (selected != null && epoch != null) {
        NativeCommunityBrowser(selected, owner, epoch) { scoped = null }
    }
}

@Composable
private fun NativeCommunityBrowser(repo: PulseRepository, owner: String, epoch: String, close: () -> Unit) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val work = rememberCoroutineScope()
    var rows by remember { mutableStateOf<List<NativeCommunity>?>(null) }
    var cursor by remember { mutableStateOf<String?>(null) }
    var limit by remember { mutableIntStateOf(5) }
    var count by remember { mutableIntStateOf(0) }
    var premiumAllowed by remember { mutableStateOf(false) }
    var mode by remember { mutableStateOf<String?>(null) }
    var lounge by remember { mutableStateOf<NativeLegacyLounge?>(null) }
    var loungeUntil by remember { mutableStateOf(0L) }
    var loungeJoin by remember { mutableStateOf<Pair<String,String>?>(null) }
    var create by remember { mutableStateOf(false) }
    var name by remember { mutableStateOf("") }
    var premium by remember { mutableStateOf(false) }
    var originalCreation by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }
    var notice by remember { mutableStateOf<String?>(null) }
    var retry by remember { mutableIntStateOf(0) }
    fun alive() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        repo.attachmentSessionKey() == epoch && repo.viewerId == owner
    fun adopt(page: NativeCommunityIndex, merge: Boolean) {
        rows = (if (merge) rows.orEmpty() + page.communities else page.communities).distinctBy { it.id }
        cursor = page.nextCursor
        limit = page.premiumLimit; count = page.premiumOwned; premiumAllowed = page.canCreatePremium
    }
    DisposableEffect(lifecycle) {
        val observer = LifecycleEventObserver { _, event -> if (event == Lifecycle.Event.ON_PAUSE) close() }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(repo) {
        while (alive()) delay(500)
        close()
    }
    LaunchedEffect(retry, mode) {
        if (!alive() || mode != null) return@LaunchedEffect
        val started = SystemClock.elapsedRealtime()
        val fetched = withTimeoutOrNull(9_000) { repo.nativeCommunityIndex("").getOrNull() }
        if (!alive() || mode != null) return@LaunchedEffect
        if (fetched != null) {
            adopt(fetched, merge = false)
            loungeUntil = fetched.legacyLounge?.let { started + (it.reviewForMillis ?: 12_000L) } ?: 0L
            lounge = fetched.legacyLounge?.takeIf { SystemClock.elapsedRealtime() < loungeUntil }
            if (lounge == null) loungeUntil = 0
            if (lounge?.joined == true || loungeJoin?.first != lounge?.id) loungeJoin = null
        } else {
            rows = emptyList(); lounge = null; loungeUntil = 0
            notice = "Couldn’t confirm your communities. Refresh to try again."
        }
    }
    LaunchedEffect(loungeUntil, mode) {
        val deadline = loungeUntil
        if (deadline <= 0 || mode != null) return@LaunchedEffect
        delay((deadline - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (!alive() || mode != null || loungeUntil != deadline) return@LaunchedEffect
        lounge = null
        val began = SystemClock.elapsedRealtime()
        val fresh = withTimeoutOrNull(6_000) { repo.nativeCommunityIndex("").getOrNull() }?.legacyLounge
        if (alive() && mode == null && loungeUntil == deadline) {
            loungeUntil = fresh?.let { began + (it.reviewForMillis ?: 12_000L) } ?: 0L
            lounge = fresh?.takeIf { SystemClock.elapsedRealtime() < loungeUntil }
            if (lounge == null) loungeUntil = 0
        }
    }
    Dialog(onDismissRequest = close, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(Modifier.fillMaxSize()) {
            Column(Modifier.fillMaxSize().systemBarsPadding().imePadding().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                val room = mode
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text(if (room == null) "Communities" else "Community", style = MaterialTheme.typography.titleLarge, modifier = Modifier.weight(1f))
                    TextButton(onClick = { if (room == null) close() else { notice = null; mode = null; rows = null } }) {
                        Text(if (room == null) "Done" else "Back")
                    }
                }
                if (room != null) {
                    key(room) { NativeCommunityRoom(repo, room, ::alive) { mode = null; rows = null; retry++ } }
                } else {
                    Text("Premium communities: " + count + " / " + limit, style = MaterialTheme.typography.bodySmall)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(enabled = !busy && rows != null, onClick = { notice = null; create = true }) { Text("Create community") }
                        TextButton(enabled = !busy, onClick = { notice = null; rows = null; retry++ }) { Text("Refresh") }
                    }
                    notice?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
                    if (rows == null || busy) LinearProgressIndicator(Modifier.fillMaxWidth())
                    val offered = lounge?.takeIf { alive() && SystemClock.elapsedRealtime() < loungeUntil }
                    if (rows?.isEmpty() == true && notice == null && offered == null) Text("No communities or invitations yet.")
                    LazyColumn(Modifier.weight(1f)) {
                        if (offered != null) item(key = "legacy-lounge") {
                            Column {
                                Text(offered.name, style = MaterialTheme.typography.titleMedium)
                                Text("Legacy members only", style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
                                TextButton(enabled = !busy, onClick = {
                                    if (!alive() || lounge?.id != offered.id || SystemClock.elapsedRealtime() >= loungeUntil) return@TextButton
                                    if (offered.joined) mode = offered.id
                                    else {
                                        val nonce = loungeJoin?.takeIf { it.first == offered.id }?.second
                                            ?: UUID.randomUUID().toString().also { loungeJoin = offered.id to it }
                                        busy = true; notice = null
                                        work.launch {
                                            try {
                                                val result = repo.joinNativeLegacyLounge(offered.id, nonce)
                                                if (alive() && mode == null && loungeJoin == (offered.id to nonce)) {
                                                    if (result.isSuccess) { mode = offered.id; loungeJoin = null; lounge = null; loungeUntil = 0 }
                                                    else notice = "Lounge entry wasn’t confirmed. Refresh or retry the same join."
                                                }
                                            } finally { busy = false }
                                        }
                                    }
                                }) { Text(if (offered.joined) "Open Legacy Lounge" else "Join Legacy Lounge") }
                            }
                        }
                        items(rows.orEmpty(), key = { it.id }) { item ->
                            TextButton(enabled = !busy, onClick = { if (alive()) mode = item.id }) {
                                val kind = if (item.premium) "Premium" else "Community"
                                Text(item.name + " · " + kind + if (item.state == "invited") " · Invitation" else "")
                            }
                        }
                        if (cursor != null) item {
                            TextButton(enabled = !busy, onClick = {
                                val after = cursor ?: return@TextButton
                                busy = true
                                work.launch {
                                    try {
                                        val found = repo.nativeCommunityIndex(after).getOrNull()
                                        if (alive() && cursor == after && mode == null) {
                                            if (found != null) adopt(found, merge = true) else notice = "Couldn’t load more communities."
                                        }
                                    } finally { busy = false }
                                }
                            }) { Text("Load more") }
                        }
                    }
                }
            }
        }
    }
    if (create && mode == null) {
        AlertDialog(onDismissRequest = { if (!busy) create = false }, title = { Text("Create community") }, text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(name, { name = it.take(120); originalCreation = null }, label = { Text("Community name") }, singleLine = true, enabled = !busy)
                FilterChip(selected = premium, enabled = premiumAllowed && !busy,
                    onClick = { premium = !premium; originalCreation = null }, label = { Text("Premium members only") })
                if (!premiumAllowed) Text("A current premium membership and an open community slot are required.")
                notice?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
            }
        }, confirmButton = {
            val label = name.trim()
            TextButton(enabled = !busy && label.isNotEmpty() && label.codePointCount(0, label.length) <= 60 && (!premium || premiumAllowed),
                onClick = {
                    if (!alive()) return@TextButton
                    val operation = originalCreation ?: UUID.randomUUID().toString().also { originalCreation = it }
                    val paid = premium
                    busy = true; notice = null
                    work.launch {
                        try {
                            val receipt = repo.nativeCreateCommunity(label, paid, operation).getOrNull()
                            if (!alive() || originalCreation != operation) return@launch
                            if (receipt == null) notice = "Creation wasn’t confirmed. Retry the same request or refresh the list."
                            else {
                                create = false; name = ""; premium = false; originalCreation = null
                                mode = receipt.id
                            }
                        } finally { busy = false }
                    }
                }) { Text("Create") }
        }, dismissButton = {
            TextButton(enabled = !busy, onClick = { create = false }) { Text("Cancel") }
        })
    }
}

private data class CommunityDecision(val action: String, val label: String, val peer: String, val revision: Long)

@Composable
private fun ColumnScope.NativeCommunityRoom(repo: PulseRepository, id: String, alive: () -> Boolean, returnToList: () -> Unit) {
    val work = rememberCoroutineScope()
    var review by remember { mutableStateOf<NativeCommunityReview?>(null) }
    var expires by remember { mutableLongStateOf(0L) }
    var chat by remember { mutableStateOf<List<NativeCommunityMessage>>(emptyList()) }
    var older by remember { mutableStateOf<String?>(null) }
    var latestCursor by remember { mutableStateOf<String?>(null) }
    var latestIds by remember { mutableStateOf<Set<String>>(emptySet()) }
    var olderUntil by remember { mutableLongStateOf(0L) }
    var historyLoaded by remember { mutableStateOf(false) }
    var members by remember { mutableStateOf<NativeCommunityRoster?>(null) }
    var candidates by remember { mutableStateOf<NativeCommunityInvitePage?>(null) }
    var search by remember { mutableStateOf("") }
    var submitted by remember { mutableStateOf("") }
    var candidateRetry by remember { mutableIntStateOf(0) }
    var pane by remember { mutableStateOf("Chat") }
    var mentionPage by remember { mutableStateOf<NativeCommunityMentions?>(null) }
    var mentionsBefore by remember { mutableStateOf("") }
    var mentionsUntil by remember { mutableStateOf(0L) }
    var mentionsFailed by remember { mutableStateOf(false) }
    var reviewQueue by remember { mutableStateOf<NativeCommunityReviewQueue?>(null) }
    var reviewQueueUntil by remember { mutableStateOf(0L) }
    var reportTarget by remember { mutableStateOf<String?>(null) }
    var reportReason by remember { mutableStateOf("spam") }
    var caseDecision by remember { mutableStateOf<Triple<String, Long, String>?>(null) }
    var retry by remember { mutableIntStateOf(0) }
    var notice by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }
    var draft by remember { mutableStateOf("") }
    var pendingSend by remember { mutableStateOf<String?>(null) }
    var decision by remember { mutableStateOf<CommunityDecision?>(null) }
    fun current() = alive() && review?.community?.id == id && SystemClock.elapsedRealtime() < expires
    fun clearView() {
        review = null; chat = emptyList(); older = null; latestCursor = null; latestIds = emptySet()
        olderUntil = 0; historyLoaded = false
        members = null; candidates = null; decision = null
        mentionPage = null; mentionsUntil = 0; mentionsFailed = false
        reviewQueue = null; reviewQueueUntil = 0; reportTarget = null; caseDecision = null
    }
    LaunchedEffect(id, expires) {
        val limit = expires
        if (limit == 0L) return@LaunchedEffect
        delay((limit - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (limit != expires) return@LaunchedEffect
        clearView()
        notice = "Refresh to confirm that you can still open this community."
    }
    LaunchedEffect(olderUntil) {
        if (olderUntil == 0L) return@LaunchedEffect
        delay((olderUntil - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        chat = chat.filter { it.id in latestIds }
        older = latestCursor
    }
    LaunchedEffect(id, retry) {
        while (alive()) {
            val checkedAt = SystemClock.elapsedRealtime()
            val incoming = withTimeoutOrNull(8_000) { repo.nativeReviewCommunity(id).getOrNull() }
            if (!alive()) break
            if (incoming == null) {
                clearView(); notice = "This community could not be confirmed."
                break
            }
            val old = review
            val fallback = if ((incoming.community.premium || incoming.community.legacyOnly) && incoming.canParticipate) 12_000L else 30_000L
            expires = checkedAt + (incoming.reviewForMillis ?: fallback)
            if (SystemClock.elapsedRealtime() >= expires) {
                clearView()
                notice = "Refreshing community access…"
                delay(1_000)
                continue
            }
            review = incoming
            if (old != null && old.community.revision != incoming.community.revision) {
                decision = null; members = null; candidates = null; candidateRetry++
            }
            if (incoming.reviewRole.isEmpty()) {
                reviewQueue = null; reviewQueueUntil = 0; caseDecision = null
                if (pane == "Reports") pane = "Chat"
            }
            if (!incoming.reportsAvailable) reportTarget = null
            if (!incoming.mentionsAvailable) {
                mentionPage = null; mentionsUntil = 0; mentionsBefore = ""
                if (pane == "Mentions") pane = "Chat"
            }
            if (!incoming.canParticipate) {
                chat = emptyList(); older = null; latestCursor = null; latestIds = emptySet()
                olderUntil = 0; historyLoaded = false; members = null; candidates = null
            } else {
                val page = withTimeoutOrNull(7_000) { repo.nativeCommunityMessages(id, "").getOrNull() }
                if (current() && review == incoming) {
                    if (page == null) {
                        chat = emptyList(); older = null; latestCursor = null; latestIds = emptySet()
                        olderUntil = 0; historyLoaded = false
                    } else {
                        val oldId = latestIds
                        latestIds = page.messages.map { it.id }.toSet()
                        latestCursor = page.nextCursor
                        val keepOlder = SystemClock.elapsedRealtime() < olderUntil &&
                            oldId.any { it in latestIds }
                        val previouslyLoaded = chat.filter { it.id !in oldId }
                        chat = (page.messages + (if (keepOlder) previouslyLoaded else emptyList())).distinctBy { it.id }.take(500)
                        if (!keepOlder) { older = page.nextCursor; olderUntil = 0 }
                        historyLoaded = true
                        if (pendingSend != null && page.messages.any { it.clientId == pendingSend && it.senderId == incoming.ownerId }) {
                            draft = ""; pendingSend = null
                        }
                    }
                }
            }
            delay((expires - SystemClock.elapsedRealtime()).coerceIn(1_000L, 12_000L))
        }
    }
    LaunchedEffect(pane, retry, review?.community?.revision) {
        if (!current() || review?.canParticipate != true || pane != "Members") return@LaunchedEffect
        while (current() && pane == "Members") {
            val page = withTimeoutOrNull(8_000) { repo.nativeCommunityRoster(id).getOrNull() }
            if (current() && pane == "Members") members = page
            delay(12_000)
        }
    }
    LaunchedEffect(pane, retry, review?.reviewRole) {
        reviewQueue = null; reviewQueueUntil = 0
        while (current() && pane == "Reports" && !review?.reviewRole.isNullOrEmpty()) {
            val began = SystemClock.elapsedRealtime()
            val page = withTimeoutOrNull(6_000) { repo.nativeCommunityReviewQueue(id).getOrNull() }
            val role = review?.reviewRole
            if (!current() || pane != "Reports" || role.isNullOrEmpty()) break
            reviewQueue = page?.takeIf { it.role == role }
            reviewQueueUntil = if (reviewQueue == null) 0 else began + 25_000
            delay(12_000)
        }
    }
    LaunchedEffect(reviewQueueUntil) {
        val deadline = reviewQueueUntil
        if (deadline == 0L) return@LaunchedEffect
        delay((deadline - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (reviewQueueUntil == deadline) { reviewQueue = null; caseDecision = null }
    }
    LaunchedEffect(pane, mentionsBefore, retry, review?.community?.revision, review?.mentionsAvailable) {
        mentionPage = null; mentionsUntil = 0; mentionsFailed = false
        if (!current() || review?.mentionsAvailable != true || pane != "Mentions") return@LaunchedEffect
        val cursor = mentionsBefore
        while (current() && pane == "Mentions" && mentionsBefore == cursor && review?.mentionsAvailable == true) {
            val started = SystemClock.elapsedRealtime()
            val page = withTimeoutOrNull(6_000) { repo.nativeCommunityMentions(id, cursor).getOrNull() }
            if (!current() || pane != "Mentions" || mentionsBefore != cursor || review?.mentionsAvailable != true) break
            mentionPage = page
            mentionsUntil = page?.let { started + it.displayForMillis } ?: 0L
            mentionsFailed = page == null
            if (page == null) break
            delay(12_000)
        }
    }
    LaunchedEffect(mentionsUntil) {
        val limit = mentionsUntil
        if (limit <= 0) return@LaunchedEffect
        delay((limit - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (mentionsUntil == limit) {
            mentionPage = null
            mentionsFailed = true
        }
    }

    LaunchedEffect(pane, submitted, candidateRetry, retry) {
        if (!current() || review?.canManage != true || review?.canParticipate != true ||
            review?.community?.legacyOnly == true || pane != "Invite") return@LaunchedEffect
        val wanted = submitted
        candidates = null
        val page = withTimeoutOrNull(8_000) { repo.nativeCommunityCandidates(id, wanted, "").getOrNull() }
        if (current() && pane == "Invite" && submitted == wanted) candidates = page
    }

    val signed = review?.takeIf { current() }
    if (signed == null) {
        Text(notice ?: "Confirming community access…")
        TextButton(onClick = { notice = null; retry++ }) { Text("Refresh community") }
        return
    }
    Text(signed.community.name, style = MaterialTheme.typography.titleMedium)
    if (signed.community.legacyOnly) Text("Legacy members only", style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
    if (!signed.canParticipate) {
        Text(if (signed.community.state == "invited") "You’ve been invited." else "A current premium tier is required for this community.")
        Row {
            if (signed.canAccept) TextButton(onClick = {
                decision = CommunityDecision("accept", "Accept invitation", "", signed.community.revision)
            }) { Text("Accept") }
            if (signed.community.state == "invited") TextButton(onClick = {
                decision = CommunityDecision("decline", "Decline invitation", "", signed.community.revision)
            }) { Text("Decline") }
        }
    }
    if (signed.canParticipate) {
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(7.dp)) {
            val tabs = listOf("Chat") + (if (signed.mentionsAvailable) listOf("Mentions") else emptyList()) +
                "Members" + (if (signed.canManage && !signed.community.legacyOnly) listOf("Invite") else emptyList()) +
                (if (signed.reviewRole.isNotEmpty()) listOf("Reports") else emptyList())
            tabs.forEach { option ->
                FilterChip(selected = pane == option, onClick = { pane = option }, label = { Text(option) })
            }
        }
        when (pane) {
            "Reports" -> {
                val queue = reviewQueue?.takeIf { it.role == signed.reviewRole &&
                    SystemClock.elapsedRealtime() < reviewQueueUntil }
                LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    item {
                        Text(if (signed.reviewRole == "owner") "Review reports and decide what stays in this community."
                             else "You can recommend a decision. Only the community owner can remove a message.",
                             style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
                        if (queue == null) TextButton(onClick = { retry++ }) { Text("Refresh reports") }
                        else if (queue.cases.isEmpty()) Text("No open reports.")
                    }
                    items(queue?.cases.orEmpty(), key = { it.messageId }) { report ->
                        Column {
                            Text(report.name, style = MaterialTheme.typography.titleSmall)
                            MirrorEmojiText(report.body)
                            Text(report.reasons.joinToString(", ") { communityReportLabel(it) },
                                style = MaterialTheme.typography.labelSmall, color = BotanicalChrome.muted)
                            if (report.recommendation.isNotEmpty()) {
                                Text(if (report.recommendation == "recommend-remove") "Reviewer recommends removing" else "Reviewer recommends keeping",
                                    style = MaterialTheme.typography.labelSmall)
                            }
                            if (queue?.role == "owner" || report.canRecommend) {
                                val ownerAction = queue?.role == "owner"
                                Row {
                                    TextButton(enabled = !busy, onClick = {
                                        caseDecision = Triple(report.messageId, report.revision, if (ownerAction) "keep" else "recommend-keep")
                                    }) { Text(if (ownerAction) "Keep" else "Recommend keep") }
                                    TextButton(enabled = !busy, onClick = {
                                        caseDecision = Triple(report.messageId, report.revision, if (ownerAction) "remove" else "recommend-remove")
                                    }) { Text(if (ownerAction) "Remove" else "Recommend removal") }
                                }
                            }
                        }
                    }
                }
            }
            "Mentions" -> {
                val page = mentionPage?.takeIf { it.before == mentionsBefore && current() &&
                    signed.mentionsAvailable && SystemClock.elapsedRealtime() < mentionsUntil }
                LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    item {
                        Text("Mentions of you from the last 30 days. Some mentions from Elite and Legacy members appear first on each page.",
                            style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
                        if (mentionsBefore.isNotEmpty()) TextButton(onClick = { mentionsBefore = "" }) { Text("Recent mentions") }
                        if (mentionsFailed) TextButton(onClick = { retry++ }) { Text("Reload mentions") }
                        else if (page == null) Text("Confirming mentions…")
                        else if (page.mentions.isEmpty()) Text("No mentions on this page.")
                    }
                    items(page?.mentions.orEmpty(), key = { it.id }) { mention ->
                        Column {
                            Text(mention.name, style = MaterialTheme.typography.labelMedium)
                            if (mention.priority) Text("Priority mention", style = MaterialTheme.typography.labelSmall,
                                color = BotanicalChrome.accent)
                            MirrorEmojiText(mention.body)
                        }
                    }
                    if (!page?.next.isNullOrEmpty()) item {
                        TextButton(onClick = { page?.next?.let { mentionsBefore = it } }) { Text("Earlier mentions") }
                    }
                }
            }
            "Members" -> LazyColumn(Modifier.weight(1f)) {
                val list = members?.members
                if (list == null) item { TextButton(onClick = { retry++ }) { Text("Load members") } }
                else items(list, key = { it.id }) { person ->
                    Text(person.name + " · @" + person.username + " · " + person.state.orEmpty())
                    if (signed.mentionsAvailable && person.id != signed.ownerId && person.state == "joined" &&
                        person.username.matches(Regex("[A-Za-z0-9_]{3,20}"))) {
                        TextButton(enabled = !busy && pendingSend == null, onClick = {
                            if (current() && pendingSend == null) {
                                val prefix = draft.trimEnd()
                                val next = (if (prefix.isEmpty()) "" else "$prefix ") + "@${person.username} "
                                if (next.length <= 8000) { draft = next; pane = "Chat" }
                            }
                        }) { Text("Mention @${person.username}") }
                    }
                    if (signed.canManage && person.role == "member") {
                        TextButton(enabled = !busy, onClick = {
                            decision = CommunityDecision("remove", "Remove " + person.name, person.id, signed.community.revision)
                        }) { Text("Remove") }
                    }
                }
            }
            "Invite" -> {
                OutlinedTextField(search, { search = it.take(64); candidates = null }, label = { Text("Find accepted contacts") },
                    singleLine = true, modifier = Modifier.fillMaxWidth())
                TextButton(onClick = { submitted = search.trim(); candidateRetry++ }) { Text("Search contacts") }
                val found = candidates?.takeIf { it.query == search.trim() }
                LazyColumn(Modifier.weight(1f)) {
                    items(found?.candidates.orEmpty(), key = { it.id }) { person ->
                        TextButton(enabled = !busy, onClick = {
                            decision = CommunityDecision("invite", "Invite " + person.name, person.id, signed.community.revision)
                        }) { Text(person.name + " · @" + person.username) }
                    }
                    if (found != null && found.candidates.isEmpty()) item { Text("No eligible contacts found.") }
                    if (found?.nextCursor != null) item {
                        TextButton(enabled = !busy, onClick = {
                            val after = found.nextCursor ?: return@TextButton
                            busy = true
                            work.launch {
                                try {
                                    val more = repo.nativeCommunityCandidates(id, found.query, after).getOrNull()
                                    if (current() && candidates == found && search.trim() == found.query && more != null)
                                        candidates = more.copy(candidates = (found.candidates + more.candidates).distinctBy { it.id })
                                } finally { busy = false }
                            }
                        }) { Text("More contacts") }
                    }
                }
            }
            else -> {
                LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (older != null) item {
                        TextButton(enabled = !busy, onClick = {
                            val before = older ?: return@TextButton
                            busy = true
                            work.launch {
                                try {
                                    val page = repo.nativeCommunityMessages(id, before).getOrNull()
                                    if (current() && older == before && page != null) {
                                        chat = (chat + page.messages).distinctBy { it.id }.take(500)
                                        older = page.nextCursor.takeIf { chat.size < 500 }
                                        olderUntil = SystemClock.elapsedRealtime() + 30_000
                                    }
                                } finally { busy = false }
                            }
                        }) { Text("Earlier messages") }
                    }
                    if (!historyLoaded) item { Text("Waiting for confirmed messages…") }
                    if (historyLoaded && chat.isEmpty()) item { Text("No messages yet.") }
                    items(chat.asReversed(), key = { it.id }) { message ->
                        Column {
                            Text(message.name, style = MaterialTheme.typography.labelMedium)
                            MirrorEmojiText(message.body)
                            if (signed.reportsAvailable && message.senderId != signed.ownerId) {
                                TextButton(enabled = !busy, onClick = { reportReason = "spam"; reportTarget = message.id }) {
                                    Text("Report message")
                                }
                            }
                        }
                    }
                }
                if (signed.mentionsAvailable) Text("Use @username to mention a member.",
                    style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
                OutlinedTextField(draft, { draft = it.take(8000) }, enabled = !busy && pendingSend == null,
                    label = { Text("Write a message") }, modifier = Modifier.fillMaxWidth())
                Button(enabled = !busy && draft.isNotBlank(), onClick = {
                    if (!current()) return@Button
                    val text = draft.trim()
                    val operation = pendingSend ?: UUID.randomUUID().toString().also { pendingSend = it }
                    busy = true; notice = null
                    work.launch {
                        try {
                            val sent = repo.nativeCommunitySend(id, text, operation).getOrNull()
                            if (!current() || pendingSend != operation) return@launch
                            if (sent == null) notice = "Send not confirmed. Retry this same message or refresh."
                            else { chat = (listOf(sent) + chat).distinctBy { it.id }; draft = ""; pendingSend = null }
                        } finally { busy = false }
                    }
                }) { Text(if (pendingSend == null) "Send" else "Retry the same send") }
            }
        }
    } else Spacer(Modifier.weight(1f))
    notice?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
    Row {
        TextButton(enabled = !busy, onClick = { notice = null; retry++ }) { Text("Refresh") }
        val action = if (signed.canManage) "close" else "leave"
        if (signed.community.state == "joined" && !(signed.community.legacyOnly && signed.canManage)) TextButton(enabled = !busy, onClick = {
            val label = if (action == "close") "Close community" else "Leave community"
            decision = CommunityDecision(action, label, "", signed.community.revision)
        }) { Text(if (action == "close") "Close community" else "Leave") }
    }
    reportTarget?.let { target ->
        if (current() && signed.reportsAvailable && pane == "Chat") {
            AlertDialog(onDismissRequest = { reportTarget = null }, title = { Text("Report this message?") }, text = {
                Column {
                    Text("Community reviewers won’t see your identity.")
                    listOf("spam", "harassment", "unsafe", "other").forEach { reason ->
                        FilterChip(selected = reportReason == reason, onClick = { reportReason = reason },
                            label = { Text(communityReportLabel(reason)) })
                    }
                }
            }, confirmButton = {
                TextButton(enabled = !busy, onClick = {
                    if (!current() || !signed.reportsAvailable || chat.none { it.id == target && it.senderId != signed.ownerId }) return@TextButton
                    val reason = reportReason
                    reportTarget = null; busy = true
                    work.launch {
                        try {
                            val result = repo.reportNativeCommunityMessage(id, target, reason)
                            if (current()) notice = if (result.isSuccess) "Report sent." else "Report not confirmed. Refresh before trying again."
                        } finally { busy = false }
                    }
                }) { Text("Send report") }
            }, dismissButton = { TextButton(onClick = { reportTarget = null }) { Text("Cancel") } })
        }
    }
    caseDecision?.let { choice ->
        AlertDialog(onDismissRequest = { caseDecision = null }, title = { Text("Confirm review decision") }, text = {
            Text(when (choice.third) {
                "remove" -> "Remove this message from community chat and mentions?"
                "keep" -> "Close the current report and keep the message?"
                "recommend-remove" -> "Recommend removal to the community owner? The message stays until the owner decides."
                else -> "Recommend keeping this message to the community owner?"
            })
        }, confirmButton = {
            TextButton(enabled = !busy, onClick = {
                caseDecision = null
                if (!current() || pane != "Reports" || SystemClock.elapsedRealtime() >= reviewQueueUntil ||
                    reviewQueue?.cases?.none { it.messageId == choice.first && it.revision == choice.second } != false) return@TextButton
                busy = true
                work.launch {
                    try {
                        val result = repo.decideNativeCommunityReport(id, choice.first, choice.third, choice.second)
                        if (current()) {
                            if (result.isSuccess && choice.third == "remove") {
                                chat = chat.filterNot { it.id == choice.first }
                                mentionPage = null
                            }
                            notice = if (result.isSuccess) "Review saved." else "Decision not confirmed. Review the current report again."
                            reviewQueue = null; retry++
                        }
                    } finally { busy = false }
                }
            }) { Text("Confirm") }
        }, dismissButton = { TextButton(onClick = { caseDecision = null }) { Text("Cancel") } })
    }
    val request = decision
    if (request != null) AlertDialog(onDismissRequest = { decision = null }, title = { Text(request.label + "?") },
        text = { Text(when {
            request.action == "close" -> "Members will lose access to this community."
            request.action == "remove" && signed.community.legacyOnly ->
                "This member will lose access and cannot rejoin unless the team restores access."
            else -> "This applies to the community you are viewing."
        }) },
        confirmButton = {
            TextButton(enabled = !busy, onClick = {
                decision = null
                if (!current() || signed.community.revision != request.revision) return@TextButton
                busy = true
                work.launch {
                    try {
                        val outcome = repo.nativeCommunityAction(id, request.action, request.revision, request.peer, UUID.randomUUID().toString())
                        if (!alive()) return@launch
                        if (outcome.isSuccess && request.action in setOf("decline", "leave", "close")) returnToList()
                        else {
                            notice = if (outcome.isSuccess) "Community updated." else "Change not confirmed. Review the current community before trying again."
                            retry++; candidateRetry++
                        }
                    } finally { busy = false }
                }
            }) { Text("Confirm") }
        }, dismissButton = { TextButton(onClick = { decision = null }) { Text("Cancel") } })
}

private fun communityReportLabel(reason: String) = when(reason) {
    "spam" -> "Spam"
    "harassment" -> "Harassment"
    "unsafe" -> "Unsafe content"
    else -> "Other"
}
