package app.pulse.feature.stories

import android.os.SystemClock
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.CrossStarlinkChoice
import app.pulse.protocol.CrossStarlinkNode
import app.pulse.protocol.CrossStarlinkPage
import java.util.UUID
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch

private data class SharedLinkReview(val node: CrossStarlinkNode, val action: String, val pageCursor: String?)

@Composable
internal fun CrossAuthorStarlinkPanel(
    story: String,
    author: String,
    account: PulseRepository,
    ownerFence: String,
    enabled: Boolean,
    owns: () -> Boolean,
    onOpen: (PulseRepository.SignedCrossStarlinkStory) -> Unit,
) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val ownsNow by rememberUpdatedState(owns)
    val enabledNow by rememberUpdatedState(enabled)
    val openNow by rememberUpdatedState(onOpen)
    val scope = rememberCoroutineScope()
    val alive = remember(story, author, account, ownerFence) { java.util.concurrent.atomic.AtomicBoolean(true) }
    DisposableEffect(alive, lifecycle) { onDispose { alive.set(false) } }
    var page by remember(alive) { mutableStateOf<CrossStarlinkPage?>(null) }
    var deadline by remember(alive) { mutableLongStateOf(0L) }
    var after by remember(alive) { mutableStateOf<String?>(null) }
    var review by remember(alive) { mutableStateOf<SharedLinkReview?>(null) }
    var working by remember(alive) { mutableStateOf<UUID?>(null) }
    var generation by remember(alive) { mutableStateOf(UUID.randomUUID()) }
    var notice by remember(alive) { mutableStateOf<String?>(null) }

    fun current() = alive.get() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        account.attachmentSessionKey() == ownerFence && ownsNow()
    fun fresh() = page?.takeIf { current() && deadline > SystemClock.elapsedRealtime() }
    fun retire() {
        page = null; deadline = 0L; review = null
        generation = UUID.randomUUID()
    }
    fun eligible(node: CrossStarlinkNode, kind: String): Boolean {
        val signed = fresh() ?: return false
        if (!node.isLive(System.currentTimeMillis())) return false
        return when (kind) {
            "open" -> signed.links.any { it == node }
            "offer" -> signed.canManage && signed.candidates.any { it == node }
            "accept" -> signed.canManage && signed.requests.any { it == node && it.state == "incoming" }
            "revoke" -> signed.canManage && (signed.links.any { it == node } || signed.requests.any { it == node })
            else -> false
        }
    }

    DisposableEffect(lifecycle, alive) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                retire(); working = null; after = null; notice = null
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(deadline) {
        val bound = deadline
        if (bound <= 0L) return@LaunchedEffect
        delay((bound - SystemClock.elapsedRealtime()).coerceAtLeast(0))
        if (deadline == bound) { page = null; deadline = 0; review = null }
    }

    LaunchedEffect(alive, phase, after, generation, working) {
        if (working != null || !current()) return@LaunchedEffect
        val fence = generation
        val cursor = after
        while (current() && generation == fence && after == cursor && working == null) {
            val started = SystemClock.elapsedRealtime()
            val result = account.crossStarlinkPage(story, author, cursor)
            currentCoroutineContext().ensureActive()
            if (!current() || generation != fence || after != cursor || working != null) return@LaunchedEffect
            val refused = result.exceptionOrNull() as? PulseApiException
            if (cursor != null && refused?.status in setOf(404, 410)) {
                notice = "That page changed. Review the current stories."
                retire(); after = null
                return@LaunchedEffect
            }
            val next = result.getOrNull()
            if (next == null || started + next.displayForMs <= SystemClock.elapsedRealtime()) {
                page = null; deadline = 0; review = null
            } else {
                page = next
                // Retire the whole snapshot by its first live member's expiry,
                // not just when the reader tries to tap that link.
                val nowWall = System.currentTimeMillis()
                val nowMonotonic = SystemClock.elapsedRealtime()
                val firstExpiry = (next.links + next.requests + next.candidates).mapNotNull {
                    runCatching { java.time.Instant.parse(it.expiresAt).toEpochMilli() - nowWall }.getOrNull()
                }.filter { it > 0 }.minOrNull()
                deadline = minOf(started + next.displayForMs, firstExpiry?.let { nowMonotonic + it } ?: Long.MAX_VALUE)
                review?.let { if (!eligible(it.node, it.action)) review = null }
            }
            delay(maxOf(7_000, (refused?.retryAfter ?: 0).toLong() * 1_000))
        }
    }

    fun choose(node: CrossStarlinkNode, action: String) {
        if (working != null || !current() || !enabledNow || !eligible(node, action)) return
        review = SharedLinkReview(node, action, after)
        notice = null
    }
    fun confirm(choice: SharedLinkReview) {
        if (review != choice || working != null || !enabledNow || !current() ||
            choice.pageCursor != after || !eligible(choice.node, choice.action)) return
        val fence = generation
        val request = UUID.randomUUID()
        val pair = choice.node.pair(story, author)
        review = null; working = request
        fun stillCurrent() = current() && enabledNow && generation == fence &&
            working == request && choice.pageCursor == after && eligible(choice.node, choice.action)
        scope.launch {
            try {
                if (!stillCurrent()) return@launch
                if (choice.action == "open") {
                    val started = SystemClock.elapsedRealtime()
                    val result = account.openCrossStarlink(pair)
                    currentCoroutineContext().ensureActive()
                    if (!stillCurrent()) return@launch
                    val opened = result.getOrNull()
                    if (opened != null && opened.pair == pair && started + opened.validForMs > SystemClock.elapsedRealtime()) {
                        openNow(opened)
                        return@launch
                    }
                    notice = "Couldn’t open the linked Story. Review the constellation again."
                } else {
                    val result = account.crossStarlinkChange(
                        CrossStarlinkChoice(pair, choice.action, request.toString()), ::stillCurrent,
                    )
                    currentCoroutineContext().ensureActive()
                    if (!current() || generation != fence || working != request) return@launch
                    notice = result.fold(onSuccess = {
                        when (it.state) {
                            "pending" -> "Invite saved. The other owner can review it from their Story."
                            "active" -> "Both owners approved the link."
                            else -> "Shared link removed."
                        }
                    }, onFailure = { "Change not confirmed. Review the refreshed constellation before trying again." })
                }
                retire(); after = null
            } finally {
                if (working == request) working = null
            }
        }
    }

    val shown = fresh() ?: return
    val now = System.currentTimeMillis()
    val links = shown.links.filter { it.isLive(now) }
    if (!shown.canManage && links.isEmpty()) return
    Surface(shape = MaterialTheme.shapes.large, color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = .48f)) {
        Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
            Text("Shared constellation", style = MaterialTheme.typography.titleMedium)
            if (shown.canManage) Text(
                "Both story owners must agree. A person can only open a link if they can already see both stories.",
                style = MaterialTheme.typography.bodySmall,
            )
            if (links.isNotEmpty()) {
                SharedStarlinkChart(story, links, enabled && working == null && review == null) { node -> choose(node, "open") }
                links.forEach { node ->
                    SharedStoryRow(node, "Linked", enabled && working == null, "Open", { choose(node, "open") })
                    if (shown.canManage) TextButton(enabled = enabled && working == null,
                        onClick = { choose(node,"revoke") }) { Text("Unlink ${node.authorName}’s Story") }
                }
            }
            if (shown.canManage) {
                shown.requests.forEach { node ->
                    SharedStoryRow(node, if (node.state == "incoming") "Author asks to link" else "Waiting for their choice",
                        enabled && working == null,
                        if (node.state == "incoming") "Review invitation" else "Withdraw invite",
                    ) { choose(node, if (node.state == "incoming") "accept" else "revoke") }
                    if (node.state == "incoming") TextButton(enabled = enabled && working == null,
                        onClick = { choose(node, "revoke") }) { Text("Decline invitation") }
                }
                if (shown.candidates.isNotEmpty()) Text("Invite a friend", style = MaterialTheme.typography.titleSmall)
                shown.candidates.forEach { node ->
                    SharedStoryRow(node, "Already visible to you", enabled && working == null, "Review pair") {
                        choose(node,"offer")
                    }
                }
                if (shown.candidates.isEmpty() && shown.links.isEmpty() && shown.requests.isEmpty())
                    Text("No eligible active friends’ stories on this page.", style = MaterialTheme.typography.bodySmall)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (after != null) TextButton(enabled = enabled && working == null, onClick = {
                        if (current()) { retire(); after = null }
                    }) { Text("First page") }
                    shown.nextCursor?.let { cursor ->
                        TextButton(enabled = enabled && working == null, onClick = {
                            if (fresh()?.nextCursor == cursor) { retire(); after = cursor }
                        }) { Text("Older stories") }
                    }
                }
            }
            if (working != null) Text("Checking the exact Story pair…", style = MaterialTheme.typography.bodySmall)
            notice?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        }
    }
    val choice = review ?: return
    if (!eligible(choice.node, choice.action)) return
    val button = when (choice.action) {
        "offer" -> "Send invitation"
        "accept" -> "Approve link"
        "revoke" -> if (choice.node.state == "linked") "Unlink" else "Remove invitation"
        else -> "Open linked Story"
    }
    AlertDialog(onDismissRequest = { review = null },
        title = { Text(button) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(choice.node.authorName + " · " + choice.node.label)
                Text(when (choice.action) {
                    "offer" -> "The other owner can review this exact pair in Starlink. Nothing is linked until they agree."
                    "accept" -> "This connects these two existing stories. Only people who already can see both can open it."
                    "revoke" -> "This removes the invitation or link without deleting either Story."
                    else -> "Checking that the existing link and both stories are still available."
                })
            }
        },
        confirmButton = { TextButton(enabled = enabled && working == null, onClick = { confirm(choice) }) { Text(button) } },
        dismissButton = { TextButton(onClick = { review = null }) { Text("Cancel") } },
    )
}

@Composable
private fun SharedStoryRow(node: CrossStarlinkNode, status: String, enabled: Boolean, action: String, onClick: () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(vertical = 3.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(7.dp)) {
        Box(Modifier.size(24.dp).background(MaterialTheme.colorScheme.primary.copy(alpha = .13f), CircleShape),
            contentAlignment = Alignment.Center) { Text("✦", color = MaterialTheme.colorScheme.primary) }
        Column(Modifier.weight(1f)) {
            Text(node.authorName + " · " + node.label, style = MaterialTheme.typography.bodyMedium)
            Text(status, style = MaterialTheme.typography.bodySmall)
        }
        TextButton(enabled = enabled, onClick = onClick) { Text(action) }
    }
}

/** Same UTF-8 FNV-1a recipe on both platforms. It only places visible link IDs. */
private fun starlinkBeaconSeed(id: String): UInt {
    var value = 2166136261u
    for (byte in id.encodeToByteArray()) value = (value xor byte.toUByte().toUInt()) * 16777619u
    return value
}

private data class SharedStarPosition(val x: Float, val y: Float)

private fun sharedStarPosition(root: String, id: String, index: Int, count: Int): SharedStarPosition {
    val h = starlinkBeaconSeed(root + "/" + id)
    val x = when (count) {
        1 -> if ((h and 1u) == 0u) .27f else .73f
        2 -> if (index == 0) .21f else .79f
        else -> listOf(.18f, .50f, .82f)[index]
    }
    val y = when (count) {
        3 -> listOf(.35f, .235f, .36f)[index]
        else -> if (index == 0) .27f else .34f
    }
    return SharedStarPosition(
        x + ((h % 9u).toInt() - 4) * .004f,
        y + (((h shr 8) % 11u).toInt() - 5) * .009f,
    )
}

@Composable
private fun SharedStarlinkChart(
    story: String,
    links: List<CrossStarlinkNode>,
    enabled: Boolean,
    choose: (CrossStarlinkNode) -> Unit,
) {
    if (links.isEmpty() || links.size > 3) return
    val ordered = remember(story, links) {
        links.sortedWith(compareBy<CrossStarlinkNode> { starlinkBeaconSeed(story + "/" + it.id) }.thenBy { it.id })
    }
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        if (maxWidth < 228.dp) return@BoxWithConstraints // the native row list remains available
        val width = maxWidth
        val height = 172.dp
        val anchor = SharedStarPosition(.50f, .745f)
        val slots = ordered.mapIndexed { index, node ->
            node to sharedStarPosition(story, node.id, index, ordered.size)
        }
        Box(
            Modifier.fillMaxWidth().height(height).clip(RoundedCornerShape(16.dp))
                .background(Brush.verticalGradient(listOf(Color(0xff141c34), Color(0xff090d19)))),
        ) {
            Canvas(Modifier.matchParentSize()) {
                val start = Offset(size.width * anchor.x, size.height * anchor.y)
                for ((_, slot) in slots) {
                    val end = Offset(size.width * slot.x, size.height * slot.y)
                    val dx = end.x - start.x
                    val rise = start.y - end.y
                    val line = Path().apply {
                        moveTo(start.x, start.y)
                        cubicTo(start.x + dx * .18f, start.y - rise * .35f,
                            end.x - dx * .20f, end.y + rise * .27f, end.x, end.y)
                    }
                    drawPath(line, Color(0x334c71c4), style = Stroke(width = 4.5.dp.toPx(), cap = StrokeCap.Round))
                    drawPath(line, Color(0xb7aebae1), style = Stroke(width = .8.dp.toPx(), cap = StrokeCap.Round))
                }
            }
            Image(
                painterResource(R.drawable.starlink_beacon_anchor), contentDescription = null,
                modifier = Modifier.offset(x = width * anchor.x - 26.dp, y = height * anchor.y - 26.dp).size(52.dp),
            )
            for ((node, slot) in slots) {
                Box(
                    Modifier.offset(x = width * slot.x - 25.dp, y = height * slot.y - 25.dp)
                        .size(50.dp).clip(CircleShape)
                        .clickable(enabled = enabled, role = Role.Button, onClickLabel = "Open linked Story") { choose(node) }
                        .semantics { contentDescription = node.authorName + " · " + node.label },
                    contentAlignment = Alignment.Center,
                ) {
                    Image(painterResource(R.drawable.starlink_beacon_link), contentDescription = null, modifier = Modifier.size(46.dp))
                }
            }
        }
    }
}
