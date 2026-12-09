package app.pulse.android.mirror

import android.os.SystemClock
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.geometry.Rect
import app.pulse.domain.model.Message
import app.pulse.domain.model.TEMP_MESSAGE_PREFIX
import app.pulse.domain.repository.PulseEvent
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive

/** A foreground visit, not an account-wide/global particle feed. Never retains note bodies. */
internal class MirrorRoomCelebrations(private val room: String, private val topic: String?, private val viewer: String,
    private val wallNow: () -> Long = System::currentTimeMillis,
    private val elapsedNow: () -> Long = SystemClock::elapsedRealtime,
) {
    private data class Cue(val id: String, val author: String, val effect: MirrorMessageEffect, val until: Long, var witnessed: Boolean = false)
    private data class LocalArm(val effect: MirrorMessageEffect, val at: Long)
    private val queue = ArrayList<Cue>(4)
    private val played = LinkedHashSet<String>()
    private val arms = LinkedHashMap<String, LocalArm>()
    private val earlyAcks = LinkedHashMap<String, Cue>()
    private var playing: Cue? = null
    private var anchor: String? = null
    private var observed = 0L
    private var entered = 0L
    private var nonce = 0L
    private val positions = LinkedHashMap<String, Rect>()
    private var host = Rect.Zero

    var visit: Any? = null
        private set
    var active by mutableStateOf<MirrorActiveEffect?>(null)
        private set

    fun enter(rows: List<Message>) {
        leave()
        visit = Any()
        entered = wallNow()
        observed = entered
        anchor = rows.lastOrNull { !it.id.startsWith(TEMP_MESSAGE_PREFIX) }?.id
    }

    fun leave() {
        visit = null; active = null; playing = null
        queue.clear(); arms.clear(); earlyAcks.clear()
        anchor = null
    }

    fun position(id: String, rect: Rect) {
        positions.remove(id)
        positions[id] = rect
        if (positions.size > 128) positions.remove(positions.keys.first())
    }

    fun bounds(rect: Rect) { host = rect }

    private fun origin(id: String): MirrorEffectOrigin {
        val bubble = positions[id] ?: return MirrorEffectOrigin()
        if (host.width <= 0f || host.height <= 0f || !host.overlaps(bubble)) return MirrorEffectOrigin()
        return MirrorEffectOrigin(((bubble.center.x - host.left) / host.width).coerceIn(.03f, .97f),
            ((bubble.center.y - host.top) / host.height).coerceIn(.03f, .97f))
    }

    private fun kind(row: Message, allowLocal: Boolean = false): MirrorMessageEffect? {
        val payload = row.payload?.takeIf { it.length <= 2048 } ?: return null
        if (row.conversationId != room || (topic != null && row.topicId != topic) ||
            row.id.isBlank() || row.authorId.isBlank() || (!allowLocal && row.id.startsWith(TEMP_MESSAGE_PREFIX)) ||
            row.kind != Message.Kind.TEXT || row.threadRootId != null || row.isDeleted || row.anon ||
            row.viewOnce || row.mask != null || row.viaAutomation ||
            row.editedAt != null || row.poll != null || row.imagePath != null || row.audioPath != null || row.filePath != null ||
            row.expiresAtEpochMs?.let { it <= wallNow() } == true ||
            (row.expiresAtRaw != null && row.expiresAtEpochMs == null)) return null
        val obj = runCatching { Json.parseToJsonElement(payload) as? JsonObject }.getOrNull() ?: return null
        if (obj.size != 1) return null
        val name = (obj["effect"] as? JsonPrimitive)?.takeIf { it.isString }?.content
        return when (name) {
            "confetti" -> MirrorMessageEffect.CONFETTI
            "echo" -> MirrorMessageEffect.ECHO
            "lasers" -> MirrorMessageEffect.LASERS
            "sparkles" -> MirrorMessageEffect.SPARKLES
            else -> null
        }
    }

    private fun cue(row: Message): Cue? = kind(row)?.let {
        Cue(row.id, row.authorId, it, elapsedNow() + 8_000)
    }

    private fun matches(cue: Cue, rows: List<Message>): Boolean =
        rows.asReversed().firstOrNull { it.id == cue.id }?.let { it.authorId == cue.author && kind(it) == cue.effect } == true

    private fun offer(cue: Cue) {
        if (visit == null || cue.id in played) return
        played.add(cue.id)
        if (played.size > 256) played.remove(played.first())
        if (queue.size < 3 + (if (playing == null) 1 else 0)) queue.add(cue)
    }

    fun submitted(submittedVisit: Any?, submittedAt: Long, expected: MirrorMessageEffect, row: Message, rows: List<Message>) {
        val elapsed = elapsedNow()
        if (visit == null || visit !== submittedVisit || elapsed - submittedAt !in 0L..12_000L ||
            row.authorId != viewer || kind(row, allowLocal = true) != expected) return
        if (row.id.startsWith(TEMP_MESSAGE_PREFIX)) {
            val client = row.id.removePrefix(TEMP_MESSAGE_PREFIX)
            val ack = earlyAcks.remove(client)
            if (ack != null && ack.effect == expected && elapsed <= ack.until) offer(ack)
            else {
                arms[client] = LocalArm(expected, submittedAt)
                if (arms.size > 16) arms.remove(arms.keys.first())
            }
        } else cue(row)?.let(::offer)
        advance(rows)
    }

    fun event(event: PulseEvent, rows: List<Message>) {
        if (visit == null) return
        when (event) {
            is PulseEvent.MessageReceived -> if (event.conversationId == room && event.message.authorId != viewer &&
                isFreshIncoming(event.message, wallNow())) cue(event.message)?.let(::offer)
            is PulseEvent.OutboxFlushed -> {
                val candidate = cue(event.message)?.takeIf { it.author == viewer } ?: return
                val local = arms.remove(event.clientId)
                if (local != null && local.effect == candidate.effect && elapsedNow() - local.at in 0L..12_000L)
                    offer(candidate)
                else if (local == null) {
                    earlyAcks[event.clientId] = candidate
                    if (earlyAcks.size > 16) earlyAcks.remove(earlyAcks.keys.first())
                }
            }
            else -> return
        }
        advance(rows)
    }

    private fun isFreshIncoming(row: Message, now: Long): Boolean {
        val at = MirrorRoomEpoch(row.createdAt)
        return now >= entered && at in maxOf(entered, now - 7_500L)..(now + 1_500L)
    }

    fun observe(rows: List<Message>) {
        if (visit == null) return
        val now = wallNow()
        val before = observed
        val previous = anchor
        val tail = rows.asReversed().asSequence().filterNot { it.id.startsWith(TEMP_MESSAGE_PREFIX) }.take(10).toList().asReversed()
        observed = now
        anchor = tail.lastOrNull()?.id
        val split = tail.indexOfLast { it.id == previous }
        // Go can deliver committed rows by foreground snapshot. Older pages,
        // a new baseline, a completely replaced window and broad catch-up are not arrivals.
        if (previous != null && now >= before && split >= 0 && (tail.lastIndex - split) in 1..8) {
            for (row in tail.drop(split + 1)) {
                if (row.authorId != viewer && isFreshIncoming(row, now) &&
                    MirrorRoomEpoch(row.createdAt) >= before - 1_500L) cue(row)?.let(::offer)
            }
        }
        advance(rows)
    }

    fun visible(rows: List<Message>): MirrorActiveEffect? =
        active?.takeIf { playing?.let { cue -> matches(cue, rows) } == true }

    private fun advance(rows: List<Message>) {
        if (visit == null) return
        val now = elapsedNow()
        val pending = queue.iterator()
        while (pending.hasNext()) {
            val candidate = pending.next()
            val row = rows.asReversed().firstOrNull { it.id == candidate.id }
            // A genuine receipt can arrive before its durable row reaches Compose. Once
            // witnessed, losing this row while queued revokes it; edits never re-arm it.
            if (now > candidate.until || (row == null && candidate.witnessed) ||
                (row != null && (row.authorId != candidate.author || kind(row) != candidate.effect))) pending.remove()
            else if (row != null) candidate.witnessed = true
        }
        if (playing?.let { matches(it, rows) } == true) return
        playing = null; active = null
        val iterator = queue.iterator()
        while (iterator.hasNext()) {
            val candidate = iterator.next()
            if (!candidate.witnessed) continue
            iterator.remove()
            playing = candidate
            active = MirrorActiveEffect(candidate.effect, origin(candidate.id), ++nonce)
            return
        }
    }

    fun finished(run: Long, rows: List<Message>) {
        if (run != active?.nonce) return
        active = null; playing = null; advance(rows)
    }
}
