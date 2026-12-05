package app.pulse.domain.model

import app.pulse.protocol.*
import app.pulse.domain.repository.PulseRepository
import java.util.UUID
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock

/** Screen-owned, main-dispatcher coordinator. Network operations serialize; drawing
 * persists through a separate short lock, never behind an HTTP request. */
class WhiteboardSession(
    private val scope: CoroutineScope,
    private val viewerId: String,
    private val loadDraft: suspend () -> List<WhiteboardStrokePostDto>,
    private val updateDraft: suspend ((List<WhiteboardStrokePostDto>) -> List<WhiteboardStrokePostDto>) -> List<WhiteboardStrokePostDto>,
    private val load: suspend () -> WhiteboardPageDto,
    private val post: suspend (List<WhiteboardStrokePostDto>) -> WhiteboardPostResultDto,
    private val undo: suspend () -> WhiteboardUndoResultDto,
    private val clear: suspend () -> WhiteboardClearResultDto,
    private val undoReviewed: (suspend (String, Long) -> WhiteboardUndoResultDto)? = null,
    private val clearReviewed: (suspend (Long, Long) -> WhiteboardClearResultDto)? = null,
) {
    data class ClearReview(val resetAt: Long, val version: Long?)

    data class State(
        val remote: List<WhiteboardStrokeDto> = emptyList(),
        val pending: List<WhiteboardStrokePostDto> = emptyList(),
        val ready: Boolean = false,
        val busy: Boolean = false,
        val canClear: Boolean = true,
        val canDraw: Boolean = true,
        val review: ClearReview? = null,
        val error: String? = null,
    )
    private val mutable = MutableStateFlow(State())
    val state = mutable.asStateFlow()
    private val network = Mutex()
    private val storage = Mutex()
    private var epoch = 0L
    private var started = false

    fun start(): Job = scope.launch {
        if (started) return@launch
        started = true
        try {
            storage.withLock { mutable.value = mutable.value.copy(pending = loadDraft()) }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            mutable.value = mutable.value.copy(error = "Could not read saved drawings.")
            started = false
            return@launch
        }
        try {
            while (isActive) {
                attempt { network.withLock { refresh(); flush() } }
                delay(2500)
            }
        } finally {
            started = false
            mutable.value = mutable.value.copy(remote = emptyList(), ready = false)
        }
    }

    private suspend fun attempt(block: suspend () -> Unit) {
        try { block() } catch (e: CancellationException) { throw e } catch (e: Exception) { mutable.value = mutable.value.copy(remote = emptyList(), ready = false, review = null, error = "Whiteboard operation failed; saved drafts were retained. ${e.message.orEmpty()}") }
    }

    private suspend fun persist(transform: (List<WhiteboardStrokePostDto>) -> List<WhiteboardStrokePostDto>) {
        // A successful storage commit precedes the UI claim and any HTTP request.
        withContext(NonCancellable) {
            mutable.value = mutable.value.copy(pending = updateDraft(transform))
        }
    }

    private suspend fun refresh() {
        val page = load()
        currentCoroutineContext().ensureActive()
        if (page.operationsVersion != 1 || !page.complete) mutable.value = mutable.value.copy(ready = false)
        check(page.operationsVersion == 1) { "Server upgrade required for safe drawing sync." }
        check(page.complete) { "Board exceeds snapshot limit; no partial board was adopted." }
        storage.withLock {
            val nextEpoch = page.resetAt ?: 0L
            val ids = page.strokes.map { it.id }.toSet()
            val confirmed = page.strokes.filter { it.userId == viewerId }.mapNotNull { it.clientId }.toSet()
            persist { latest -> latest.filter { stroke ->
                // Legacy unknown-epoch drafts are kept for explicit review, NOT replayed.
                val base = stroke.baseResetAt
                stroke.clientId == null || base == null ||
                    (base >= nextEpoch && stroke.clientId !in confirmed && "wb:$viewerId:${stroke.clientId}" !in ids)
            } }
            epoch = nextEpoch
            mutable.value = mutable.value.copy(remote = page.strokes.distinctBy { it.id }, ready = true,
                canClear = page.canClear ?: true, canDraw = page.canDraw ?: true,
                review = ClearReview(nextEpoch, page.boardVersion), error = if (mutable.value.pending.any { it.clientId == null || it.baseResetAt == null }) "Older drafts retained locally; their delivery state is unknown." else null)
        }
    }

    private suspend fun flush() {
        while (mutable.value.ready && mutable.value.canDraw) {
            currentCoroutineContext().ensureActive()
            val batch = storage.withLock { mutable.value.pending.filter { it.clientId != null && it.baseResetAt == epoch }.take(20) }
            if (batch.isEmpty()) return
            val ack = post(batch)
            currentCoroutineContext().ensureActive()
            val clientIDs = batch.map { requireNotNull(it.clientId) }
            val confirmed = if (mutable.value.review?.version != null) ack.clientIds == clientIDs &&
                ack.ids.distinct().size == clientIDs.size && ack.ids.size == clientIDs.size &&
                ack.retiredClientIds.all { it in clientIDs }
            else ack.ids == batch.map { "wb:$viewerId:${it.clientId}" }
            check(confirmed) { "Invalid drawing acknowledgement." }
            storage.withLock {
                val sent = batch.map { it.clientId }.toSet()
                persist { latest -> latest.filterNot { it.clientId in sent } }
                // Keep acknowledged ink visible until the next authoritative snapshot.
                val additions = batch.mapIndexedNotNull { i, s ->
                    if (s.clientId in ack.retiredClientIds) null else WhiteboardStrokeDto(id = ack.ids[i], userId = viewerId,
                        color = s.color, width = s.width, points = s.points, clientId = s.clientId)
                }
                mutable.value = mutable.value.copy(remote = (mutable.value.remote + additions).distinctBy { it.id })
            }
        }
    }

    fun draw(color: String, width: Double, points: List<List<Double>>): Job? {
        if (!mutable.value.ready || mutable.value.busy || !mutable.value.canDraw || mutable.value.pending.size >= 160) return null
        val normalized = normalizedPoints(points)
        if (normalized.size < 2) return null
        val stroke = WhiteboardStrokePostDto(color = color, width = width, points = normalized,
            clientId = UUID.randomUUID().toString(), baseResetAt = epoch)
        return scope.launch(start = CoroutineStart.UNDISPATCHED) {
            attempt {
                storage.withLock { persist { it + stroke } }
                network.withLock { flush() }
            }
        }
    }

    fun undoMine(): Job? {
        val state = mutable.value
        if (!state.ready || state.busy || !state.canDraw || state.pending.isNotEmpty()) return null
        val review = state.review
        val own = state.remote.lastOrNull { it.userId == viewerId }
        if (review?.version != null && own == null) return null
        mutable.value = state.copy(busy = true)
        return scope.launch {
            try {
                attempt {
                    network.withLock {
                        val result = if (review?.version == null) undo()
                        else requireNotNull(undoReviewed)(requireNotNull(own).id, review.resetAt)
                        check(result.success)
                        refresh()
                    }
                }
            } finally { mutable.value = mutable.value.copy(busy = false) }
        }
    }

    fun clearBoard(review: ClearReview? = mutable.value.review): Job? {
        if (!mutable.value.ready || mutable.value.busy || !mutable.value.canClear) return null
        mutable.value = mutable.value.copy(busy = true)
        return scope.launch {
            try {
                attempt {
                    network.withLock {
                        if (mutable.value.review?.version != null) check(review?.version != null) { "Review the current board before clearing." }
                        val result = if (review?.version == null) clear()
                        else requireNotNull(clearReviewed)(review.version, review.resetAt)
                        check(result.success && result.reset && result.at != null) { "Invalid Clear acknowledgement." }
                        storage.withLock {
                            epoch = result.at!!
                            persist { latest -> latest.filter { (it.baseResetAt ?: -1L) >= epoch } }
                            mutable.value = mutable.value.copy(remote = emptyList())
                        }
                        refresh()
                    }
                }
            } finally { mutable.value = mutable.value.copy(busy = false) }
        }
    }

    companion object {
        fun signed(
            scope: CoroutineScope, repository: PulseRepository, room: String, viewer: String,
        ): WhiteboardSession {
            val bound = repository.boundWhiteboard(room)
            fun current() = requireNotNull(bound?.takeIf { it.attachmentSessionKey() != null }) {
                "Reopen the original signed-in board."
            }
            return WhiteboardSession(scope, viewer,
                loadDraft = { current().loadWhiteboardDraft(room, viewer) },
                updateDraft = { current().updateWhiteboardDraft(room, viewer, it) },
                load = { current().whiteboard(room, null).getOrThrow() },
                post = { current().postWhiteboardStrokes(room, it).getOrThrow() },
                undo = { current().undoWhiteboardStroke(room).getOrThrow() },
                clear = { current().clearWhiteboard(room).getOrThrow() },
                undoReviewed = { stroke, reset -> current().undoReviewedWhiteboard(room, stroke, reset).getOrThrow() },
                clearReviewed = { version, reset -> current().clearReviewedWhiteboard(room, version, reset).getOrThrow() },
            )
        }

        fun normalizedPoints(raw: List<List<Double>>): List<List<Double>> {
            val points = raw.filter { it.size >= 2 && it[0].isFinite() && it[1].isFinite() }
                .map { listOf(it[0].coerceIn(0.0, 1.0), it[1].coerceIn(0.0, 1.0)) }
            if (points.size == 1) return listOf(points[0], points[0])
            if (points.size <= 500) return points
            return (0 until 500).map { points[(it.toLong() * (points.size - 1) / 499).toInt()] }
        }
    }

}
