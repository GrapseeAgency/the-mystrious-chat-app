package app.pulse.data.repository

import android.os.SystemClock
import app.pulse.core.result.PulseResult
import app.pulse.data.remote.GoGroupRing
import app.pulse.data.remote.GoGroupState
import app.pulse.data.remote.PulseApi
import app.pulse.domain.model.GroupCallProbe
import app.pulse.domain.model.GroupCallSignalData
import app.pulse.domain.model.GroupCallSignalOut
import app.pulse.domain.sync.messageExpiryEpochMs
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Deferred
import kotlinx.coroutines.async
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import app.pulse.data.remote.GoGroupRings
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put

/**
 * Go gateway group calls. Poll and writer each use the same immutable account
 * credential. Admission/peer versions fence stale media on rejoin.
 */
internal class GoGroupCallTransport(
    private val client: PulseApi,
    private val owner: String,
    private val current: () -> Boolean,
    private val available: () -> Boolean,
    private val ready: (Boolean) -> Unit,
    private val deliver: suspend (GroupCallSignalData) -> Unit,
) {
    private data class Admission(
        val room: String, val attempt: String, val kind: String, val expected: String?,
        val state: GoGroupState, val cursor: Long = 0, val confirmedAt: Long = SystemClock.elapsedRealtime(),
    )
    private val write = Mutex()
    @Volatile private var admission: Admission? = null
    @Volatile private var lastConfirmed = false
    private var rings = emptyMap<String, GoGroupRing>()
    private val surfaced = mutableMapOf<String, Long>()

    private fun checkCurrent() {
        if (!current()) throw CancellationException("Group call session changed")
    }

    suspend fun probe(room: String): GroupCallProbe {
        checkCurrent()
        val state = client.goGroupState(owner, room).valueOrThrow()
        checkCurrent()
        return state.asProbe()
    }

    suspend fun ring(room: String, call: String) {
        write.withLock {
            checkCurrent()
            val a = checkNotNull(admission)
            check(lastConfirmed && available() && a.room == room && a.state.callId == call)
            client.goGroupRing(owner, room, call, a.attempt).valueOrThrow()
            checkCurrent()
        }
    }

    suspend fun send(signal: GroupCallSignalOut) {
        // Snapshot the intended peer before waiting behind any other write.
        val observed = admission
        val targetVersion = observed?.state?.members?.firstOrNull { it.id == signal.to }?.participantVersion
        val roster = write.withLock {
            checkCurrent()
            check(signal.conversationId.startsWith("g_"))
            val now = admission
            val attempt: String
            val call: String
            val kind: String
            when (signal.event) {
                "gcall:join" -> {
                    check(lastConfirmed && available() && now == null && signal.user?.id == owner)
                    attempt = checkNotNull(signal.joinAttemptId)
                    call = ""
                    kind = signal.kind.wire
                }
                "gcall:leave" -> {
                    check(signal.from == owner)
                    attempt = checkNotNull(signal.joinAttemptId)
                    call = signal.callId
                    kind = now?.takeIf { it.attempt == attempt }?.kind ?: signal.kind.wire
                    if (now?.attempt == attempt) admission = null
                }
                "gcall:offer", "gcall:answer", "gcall:ice" -> {
                    check(lastConfirmed && available() && signal.from == owner)
                    val original = checkNotNull(observed)
                    val active = checkNotNull(now)
                    check(active.attempt == original.attempt && active.room == signal.conversationId &&
                        signal.callId == active.state.callId && targetVersion != null &&
                        active.state.members.any { it.id == signal.to && it.participantVersion == targetVersion })
                    attempt = active.attempt
                    call = active.state.callId
                    kind = active.kind
                }
                else -> error("Unsupported group call signal")
            }
            val payload = buildJsonObject {
                put("event", signal.event)
                put("joinAttemptId", attempt)
                put("kind", kind)
                if (call.isNotEmpty()) put("callId", call)
                if (signal.event == "gcall:join") {
                    signal.expectedCallId?.let { put("expectedCallId", it) }
                }
                if (signal.event in setOf("gcall:offer", "gcall:answer", "gcall:ice")) {
                    put("to", signal.to)
                    put("recipientVersion", checkNotNull(targetVersion))
                    signal.sdp?.let { put("sdp", it) }
                    signal.candidate?.let { put("candidate", it) }
                    signal.sdpMid?.let { put("sdpMid", it) }
                    signal.sdpMLineIndex?.let { put("sdpMLineIndex", it) }
                }
            }
            val response = client.goGroupSend(owner, signal.conversationId, call, attempt, signal.event, payload)
            checkCurrent()
            if (response is PulseResult.Failure && response.status == 410 &&
                signal.event in setOf("gcall:offer", "gcall:answer", "gcall:ice")) {
                // A member can depart during negotiation. The feed removes
                // that peer without disconnecting the rest of the mesh.
                return@withLock null
            }
            val ack = response.valueOrThrow()
            if (signal.event != "gcall:join") return@withLock null
            check(available()) { "Group call transport became unavailable." }
            val state = checkNotNull(ack.state)
            check(state.kind == kind && (signal.expectedCallId == null || signal.expectedCallId == state.callId))
            admission = Admission(signal.conversationId, attempt, kind, signal.expectedCallId, state)
            lastConfirmed = true
            ready(true)
            admission
        }
        if (roster != null && admission?.attempt == roster.attempt) emit(roster.state.asSignal())
    }

    suspend fun run() {
        val worker = CoroutineScope(currentCoroutineContext())
        var nextRings = 0L
        var ringRead: Deferred<PulseResult<GoGroupRings>>? = null
        var lastRingProof: Long? = null
        var ringFailures = 0
        var failures = 0
        try {
            while (current()) {
                if (!available()) {
                    ringRead?.cancel()
                    if (ringRead?.isCompleted == true) ringRead = null
                    clear()
                    lastRingProof = null
                    nextRings = 0L
                    ringFailures = 0
                    delay(1_000)
                    continue
                }
                try {
                    val now = SystemClock.elapsedRealtime()
                    val completed = ringRead?.takeIf { it.isCompleted }
                    if (completed != null) {
                        ringRead = null
                        if (!completed.isCancelled) {
                            val ringsReply = completed.await()
                            checkCurrent()
                            if (!available()) continue
                            when (ringsReply) {
                                is PulseResult.Success -> {
                                    ringFailures = 0
                                    nextRings = now + 2_000
                                    lastRingProof = now
                                    lastConfirmed = true
                                    ready(true)
                                    updateRings(ringsReply.value.rings, ringsReply.value.confirmsAbsence)
                                }
                                is PulseResult.Failure -> {
                                    ringFailures = (ringFailures + 1).coerceAtMost(4)
                                    nextRings = now + maxOf(1_000L shl ringFailures,
                                        (ringsReply.retryAfter ?: 0) * 1_000L)
                                }
                            }
                        }
                    }
                    // A slow discovery read never delays renewing an admission.
                    if (ringRead == null && now >= nextRings) ringRead = worker.async { client.goGroupRings(owner) }
                    updateRings(emptyList(), confirmsAbsence = false)
                    if (admission == null && lastConfirmed && now - (lastRingProof ?: 0L) >= 8_000L) {
                        lastConfirmed = false
                        ready(false)
                    }
                    val a = admission
                    var backlog = false
                    if (a != null) {
                        val response = client.goGroupFeed(owner, a.room, a.state.callId, a.attempt, a.cursor)
                        checkCurrent()
                        if (!available()) continue
                        if (admission?.attempt == a.attempt) {
                            val ended = (response as? PulseResult.Failure)?.groupCallRetirement
                                ?.takeIf { it.confirms(owner, a.room, a.state.callId, a.attempt, a.cursor) }
                            if (ended != null) {
                                val matched = write.withLock {
                                    if (admission?.attempt != a.attempt) false else {
                                        admission = null
                                        true
                                    }
                                }
                                if (matched) emit(GroupCallSignalData("gcall:admission-ended", callId = a.state.callId,
                                    conversationId = a.room, joinAttemptId = a.attempt, reason = ended.reason))
                                continue
                            }
                            val page = response.valueOrThrow()
                            val accepted = write.withLock {
                                if (admission?.attempt != a.attempt) false else {
                                    admission = a.copy(state = page.state, cursor = page.nextCursor, confirmedAt = SystemClock.elapsedRealtime())
                                    true
                                }
                            }
                            if (accepted && admission?.attempt == a.attempt) {
                                lastConfirmed = true
                                ready(true)
                                if (a.state != page.state) emit(page.state.asSignal())
                                for (signal in page.signals) {
                                    if (admission?.attempt != a.attempt) break
                                    emit(signal.payload.asSignal(signal.event))
                                }
                                backlog = page.hasMore
                            }
                        }
                    }
                    failures = 0
                    delay(if (backlog) 70L else if (a == null) 1_000L else 650L)
                } catch (cancelled: CancellationException) {
                    throw cancelled
                } catch (e: Exception) {
                    checkCurrent()
                    val failure = e as? GroupTransportError
                    val elapsed = admission?.let { SystemClock.elapsedRealtime() - it.confirmedAt }
                    val retryMs = (failure?.retrySeconds ?: 0) * 1_000L
                    val held = elapsed != null && elapsed + maxOf(2_000L, retryMs) <= 12_000L
                    if (!held) clear()
                    failures = (failures + 1).coerceAtMost(4)
                    val backoff = if (held) (1_000L shl failures).coerceAtMost(2_000L) else (1_000L shl failures)
                    delay(maxOf(backoff, retryMs))
                }
            }
        } finally {
            ringRead?.cancel()
            if (current()) ready(false)
        }
    }

    private suspend fun emit(signal: GroupCallSignalData) {
        checkCurrent()
        if (available()) deliver(signal)
    }

    private suspend fun clear() {
        if (lastConfirmed || admission != null) {
            lastConfirmed = false
            ready(false)
            write.withLock { admission = null }
        }
        rings = emptyMap()
    }

    private suspend fun updateRings(items: List<GoGroupRing>, confirmsAbsence: Boolean) {
        val now = System.currentTimeMillis()
        surfaced.entries.removeAll { it.value <= now }
        fun live(ring: GoGroupRing) = (messageExpiryEpochMs(ring.expiresAt) ?: 0L) > now
        val fresh = items.filter(::live).associateBy { it.callId }
        val next = if (confirmsAbsence) fresh else rings.filterValues(::live) + fresh
        for ((id, old) in rings) if (id !in next && id != admission?.expected && id != admission?.state?.callId) {
            emit(old.ended())
        }
        rings = next
        for (item in fresh.values) {
            val until = messageExpiryEpochMs(item.expiresAt) ?: continue
            if (until > now && surfaced.putIfAbsent(item.callId, until) == null) emit(item.asSignal())
        }
    }

    private class GroupTransportError(message: String?, val retrySeconds: Int?) : IllegalStateException(message)
    private fun <T> PulseResult<T>.valueOrThrow(): T = when (this) {
        is PulseResult.Success -> value
        is PulseResult.Failure -> throw GroupTransportError(message, retryAfter)
    }
}
