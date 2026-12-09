package app.pulse.feature.chat

import android.os.SystemClock
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.model.Message
import app.pulse.protocol.NativeMaskRevealProof
import app.pulse.protocol.NativeMaskRevealReference
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive

private fun Message.permitsMaskReference(session: String, now: Long): Boolean =
    id.isNotEmpty() && !id.startsWith("local_") && kind == Message.Kind.TEXT && !viewOnce && !isDeleted &&
        threadRootId == null && topicId == null && replyToId == null && imagePath == null && audioPath == null &&
        filePath == null && fileName == null && expiresAtEpochMs?.let { it <= now } != true &&
        mask?.takeIf { it.isValid() }?.id == session

/** A display-only lease. Never put the reveal name on a cached Message or action payload. */
class RoomMaskAttribution internal constructor(
    private val room: String,
    private val enabled: Boolean,
    private val names: Map<NativeMaskRevealReference, LeasedMaskName>,
    private val sourceRows: Map<String, Message>,
) {
    fun author(message: Message): String? {
        if (!enabled || message.conversationId != room) return null
        val mask = message.mask ?: return null
        if (!message.permitsMaskReference(mask.id, System.currentTimeMillis())) return null
        return name(NativeMaskRevealReference(message.id, mask.id))
    }

    fun quoteAuthor(message: Message): String? {
        if (!enabled || message.conversationId != room || message.viewOnce || message.isDeleted ||
            message.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true) return null
        val id = message.replyToId ?: return null
        val quote = message.quoteBounds ?: return null
        val mask = quote.maskSessionId ?: return null
        if (quote.version != 1 || quote.deleted || quote.viewOnce ||
            quote.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true) return null
        // Current source rows, including tombstones, outrank cached quote metadata.
        if (sourceRows[id]?.permitsMaskReference(mask, System.currentTimeMillis()) == false) return null
        return name(NativeMaskRevealReference(id, mask))
    }

    private fun name(ref: NativeMaskRevealReference): String? =
        names[ref]?.takeIf { it.deadline > SystemClock.elapsedRealtime() }?.name
}

internal data class LeasedMaskName(val name: String, val deadline: Long)

@Composable
fun rememberRoomMaskAttribution(
    room: String,
    binding: Any?,
    enabled: Boolean,
    rows: List<Message>,
    visibleIds: () -> Set<String>,
    wake: Long = 0,
    read: suspend (List<NativeMaskRevealReference>) -> Result<List<NativeMaskRevealProof>>,
): RoomMaskAttribution {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val active = enabled && binding != null && room.startsWith("g_") && phase.isAtLeast(Lifecycle.State.RESUMED)
    val sourceRows = remember(room, rows) { rows.filter { it.conversationId == room }.associateBy { it.id } }
    val latestRows by rememberUpdatedState(rows)
    val latestSourceRows by rememberUpdatedState(sourceRows)
    val latestRead by rememberUpdatedState(read)
    val latestVisibleIds by rememberUpdatedState(visibleIds)
    var leases by remember(room, binding, active) {
        mutableStateOf<Map<NativeMaskRevealReference, LeasedMaskName>>(emptyMap())
    }
    LaunchedEffect(room, binding, active, wake) {
        if (!active) return@LaunchedEffect
        var offset = 0
        while (lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
            val now = System.currentTimeMillis()
            val visible = latestVisibleIds()
            val live = latestRows.asReversed().filter { row ->
                row.conversationId == room && !row.viewOnce && !row.isDeleted && row.expiresAtEpochMs?.let { it <= now } != true
            }
            val references = linkedMapOf<String, NativeMaskRevealReference>()
            // The source row, when loaded, outranks an older cached quote.
            for (row in live) {
                val mask = row.mask
                if (mask != null && row.permitsMaskReference(mask.id, now)) {
                    references.putIfAbsent(row.id, NativeMaskRevealReference(row.id, mask.id))
                }
            }
            val visibleReferences = mutableSetOf<String>()
            for (row in live) {
                if (row.id in visible) visibleReferences += row.id
                val quote = row.quoteBounds
                val reply = row.replyToId
                val quoteMask = quote?.maskSessionId
                if (reply != null && quote != null && quoteMask != null && !reply.startsWith("local_") &&
                    quote.version == 1 && !quote.deleted && !quote.viewOnce &&
                    latestSourceRows[reply]?.permitsMaskReference(quoteMask, now) != false &&
                    quote.expiresAtEpochMs?.let { it <= now } != true) {
                    references.putIfAbsent(reply, NativeMaskRevealReference(reply, quoteMask))
                    if (row.id in visible) visibleReferences += reply
                }
            }
            val pinned = references.values.filter { it.messageId in visibleReferences }.take(64)
            val pinnedIds = pinned.mapTo(mutableSetOf()) { it.messageId }
            val remaining = references.values.filterNot { it.messageId in pinnedIds }
            val start = if (remaining.isEmpty()) 0 else offset % remaining.size
            val count = minOf(64 - pinned.size, remaining.size)
            val batch = pinned + (0 until count).map { remaining[(start + it) % remaining.size] }
            if (batch.isNotEmpty()) {
                val expected = batch.toSet()
                val deadline = SystemClock.elapsedRealtime() + 24_000
                val result = latestRead(batch)
                currentCoroutineContext().ensureActive()
                val confirmed = result.getOrNull()
                val elapsed = SystemClock.elapsedRealtime()
                if (confirmed != null && deadline > elapsed && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                    val refreshedAt = System.currentTimeMillis()
                    val available = references.values.filterTo(mutableSetOf()) { ref ->
                        latestSourceRows[ref.messageId]?.permitsMaskReference(ref.sessionId, refreshedAt) != false
                    }
                    val next = leases.filter { (ref, lease) -> ref in available && lease.deadline > elapsed }.toMutableMap()
                    batch.forEach { next.remove(it) }
                    for (proof in confirmed) {
                        val ref = NativeMaskRevealReference(proof.messageId, proof.sessionId)
                        if (ref in expected && ref in available) next[ref] = LeasedMaskName(proof.authorName, deadline)
                    }
                    leases = next.toMap()
                    offset = if (remaining.isEmpty()) 0 else (start + count) % remaining.size
                } else {
                    leases = emptyMap()
                    offset = 0
                }
            } else {
                leases = emptyMap()
                offset = 0
            }
            delay(20_000)
        }
    }
    LaunchedEffect(room, binding, active, leases) {
        val deadline = leases.values.minOfOrNull { it.deadline } ?: return@LaunchedEffect
        delay((deadline - SystemClock.elapsedRealtime()).coerceAtLeast(1))
        val elapsed = SystemClock.elapsedRealtime()
        leases = leases.filterValues { it.deadline > elapsed }
    }
    return RoomMaskAttribution(room, active, leases, sourceRows)
}
