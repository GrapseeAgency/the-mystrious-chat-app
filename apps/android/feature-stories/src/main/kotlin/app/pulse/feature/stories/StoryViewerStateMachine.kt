package app.pulse.feature.stories

import app.pulse.domain.model.StoryGroup
import app.pulse.domain.model.StoryItem
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update

/**
 * Pure, JVM-testable state machine behind the full-screen story viewer
 * (no Android imports - the composable is a thin renderer for it).
 *
 * Web-truth behaviors implemented here (stories-sheet.tsx semantics,
 * preserved as behavior, not implementation):
 *  - 5000ms per story (both kinds); progress resumes from elapsed, never
 *    restarts after a pause (web rAF loop with elapsedRef).
 *  - advance crosses group boundaries; auto-closes after the last story;
 *    prev no-ops at the very first story.
 *  - D2 (web defect): expired stories (expiresAt <= now) are dropped BEFORE
 *    flattening - skipping them on advance never needs a network probe.
 *  - D3 (web defect): when the displayed story vanishes underneath (delete /
 *    expiry / server refetch), the machine auto-advances to the nearest
 *    survivor (same flat position clamped) or closes when nothing survives.
 *  - D6 (web defect): optimistic seen-marking - a non-mine story marks
 *    pendingViewMark as soon as it is DISPLAYED; one failure re-queues a
 *    single retry; a second failure gives up (the next feed fetch
 *    reconciles from the server).
 */
/**
 * Every event the viewer screen feeds the machine (nested objects are the
 * concrete inputs - referenced as StoryViewerInput.Tick etc.).
 */
sealed interface StoryViewerInput {
    /** Playback frame - monotonic time; expiry uses wall time in GroupsUpdated. */
    data class Tick(val nowMs: Long) : StoryViewerInput
    data object TapNext : StoryViewerInput
    data object TapPrev : StoryViewerInput
    data class VideoCompleted(val storyId: String, val author: String) : StoryViewerInput
    data object LeaveOffFeedStory : StoryViewerInput
    data class JumpTo(val storyId:String):StoryViewerInput
    data class OpenLinked(val rootId:String,val authorId:String,val item:StoryItem,val nowMs:Long):StoryViewerInput
    data class OpenCrossStarlink(val proof: app.pulse.domain.repository.PulseRepository.SignedCrossStarlinkStory,
        val viewer: String, val nowMs: Long): StoryViewerInput
    data class ReturnFromStarlink(val visibleId: String, val authorId: String, val nowMs: Long): StoryViewerInput
    data class LinkedPresentationUnavailable(val storyId: String, val authorId: String) : StoryViewerInput
    data class RecoverInterruptedStarlink(val loss: StoryViewerStateMachine.StarlinkLoss, val returnToStart: Boolean,
                                          val nowMs: Long) : StoryViewerInput
    data class HoldStart(val nowMs: Long) : StoryViewerInput
    data class HoldEnd(val nowMs: Long) : StoryViewerInput
    data class PlaybackBlocked(val blocked: Boolean, val nowMs: Long) : StoryViewerInput
    data object DragDismiss : StoryViewerInput
    data class GroupsUpdated(val groups: List<StoryGroup>, val nowMs: Long) : StoryViewerInput
    data class ViewMarkOk(val storyId: String, val viewCount: Int) : StoryViewerInput
    data class ViewMarkFailed(val storyId: String) : StoryViewerInput
}

class StoryViewerStateMachine(
    /** Where the viewer was opened from (rail cell) - first story of that group. */
    private val startUserId: String? = null,
) {

    data class PendingViewMark(val storyId: String, val attempt: Int)
    data class StarlinkOrigin(val id: String, val author: String)
    /** The incoming exact edge is independent of the original feed return point. */
    data class StarlinkHop(
        val source: String, val target: String, val author: String,
        val sourceExpiresAtMs: Long, val visit: Long,
        val crossPair: app.pulse.protocol.CrossStarlinkPair? = null,
    )
    data class StarlinkLoss(val id: String, val author: String, val revision: Long)
    enum class StarlinkPlayback { Feed, PlayingLink, LinkFinished, LinkUnavailable }

    data class FlatStory(
        val userId: String,
        val userName: String,
        val userColor: String?,
        val mine: Boolean,
        val groupIndex: Int,
        val storyIndexInGroup: Int,
        val story: StoryItem,
    )

    data class State(
        val groups: List<StoryGroup> = emptyList(),
        val flat: List<FlatStory> = emptyList(),
        val index: Int = 0,
        val elapsedMs: Long = 0L,
        val paused: Boolean = false,
        /** drag-down dismiss OR finished the last story - the screen closes on this. */
        val dismissed: Boolean = false,
        val pendingMark: PendingViewMark? = null,
        /** Monotonic counter - screens key effects off it instead of data classes. */
        val revision: Long = 0L,
        val linkedOnly: FlatStory? = null,
        val starlinkOrigin: StarlinkOrigin? = null,
        val starlinkHop: StarlinkHop? = null,
        val starlinkPlayback: StarlinkPlayback = StarlinkPlayback.Feed,
        val starlinkLoss: StarlinkLoss? = null,
    ) {
        val linkFinished: Boolean get() = starlinkPlayback == StarlinkPlayback.LinkFinished
        val inLinkedVisit: Boolean get() = starlinkPlayback == StarlinkPlayback.PlayingLink || linkFinished
        val current: FlatStory? get() = if (starlinkLoss != null) null else linkedOnly ?: flat.getOrNull(index)
        val canRecoverStarlinkStart: Boolean get() = starlinkLoss != null && starlinkOrigin?.let { origin ->
            flat.any { it.userId == origin.author && it.story.id == origin.id }
        } == true
        val canContinueAfterStarlink: Boolean get() = starlinkLoss?.let { loss ->
            flat.any { it.userId != loss.author || it.story.id != loss.id }
        } == true
        val canReturnFromStarlink: Boolean get() = starlinkOrigin?.let { origin ->
            val pair = starlinkHop?.crossPair
            val visible = current
            !dismissed && visible != null &&
                (if (pair == null) visible.userId == origin.author else
                    pair.storyId == origin.id && pair.authorId == origin.author &&
                        visible.userId == pair.targetAuthorId && visible.story.id == pair.targetStoryId) &&
                visible.story.id != origin.id && flat.any { it.userId == origin.author && it.story.id == origin.id }
        } == true
        /** 0f..1f of the CURRENT story's progress bar. */
        val progress: Float get() = (elapsedMs.toFloat() / DURATION_MS).coerceIn(0f, 1f)

        companion object {
            const val DURATION_MS: Long = 5_000L
            /** press-and-hold ≥240ms = pause (web hold timer). */
            const val HOLD_THRESHOLD_MS: Long = 240L
            /** vertical drag-down dismiss thresholds (web touch-forensics values). */
            const val DISMISS_DISTANCE_PX: Float = 110f
            const val DISMISS_VELOCITY_PXPS: Float = 550f
        }
    }

    private val _state = MutableStateFlow(State())
    val state: StateFlow<State> = _state.asStateFlow()

    /** Set once the first non-empty feed lands and the start position is chosen. */
    private var started = false

    /** Timestamp of the last Tick while unpaused - null = clock not armed yet. */
    private var lastTickAt: Long? = null
    private var held = false
    private var blocked = false

    fun on(input: StoryViewerInput) = _state.update { prev -> reduce(prev, input) }

    private fun reduce(prev: State, input: StoryViewerInput): State {
        val base = prev.copy(revision = prev.revision + 1)
        return when (input) {
            is StoryViewerInput.Tick -> onTick(base, input.nowMs)
            is StoryViewerInput.TapNext -> if (base.starlinkLoss != null) base else goTo(base, base.index + 1)
            is StoryViewerInput.VideoCompleted -> {
                val current = base.current
                if (current != null && current.story.id == input.storyId && current.userId == input.author &&
                    (current.story.isVideo || current.story.kind == "video")) finish(base)
                else base
            }
            is StoryViewerInput.TapPrev -> if (base.starlinkLoss != null) base
                else if (base.linkedOnly != null) goTo(base, base.index)
                else if (base.index > 0) goTo(base, base.index - 1) else base
            is StoryViewerInput.JumpTo -> base.flat.indexOfFirst{it.story.id==input.storyId && it.userId==base.current?.userId}.let{if(it>=0 && !base.dismissed) goTo(base,it) else base}
            is StoryViewerInput.LeaveOffFeedStory -> if (base.starlinkLoss != null) base
                else if (base.linkedOnly != null) goTo(base, base.index)
                // A canonical feed member reached through a link still needs the
                // exact edge after returning to the foreground.
                else if (base.inLinkedVisit && base.starlinkHop != null) base.copy(paused = true).also { lastTickAt = null }
                else base.copy(starlinkOrigin = null, starlinkHop = null,
                    starlinkPlayback = StarlinkPlayback.Feed, paused = held || blocked)
            is StoryViewerInput.OpenLinked -> openLinked(base,input)
            is StoryViewerInput.OpenCrossStarlink -> openCrossStarlink(base,input)
            is StoryViewerInput.ReturnFromStarlink -> returnFromStarlink(base, input)
            is StoryViewerInput.LinkedPresentationUnavailable -> {
                val shown = base.current
                if (!base.dismissed && base.inLinkedVisit && shown != null &&
                    shown.story.id == input.storyId && shown.userId == input.authorId)
                    stopLinkedVisit(base, shown, base.index)
                else base
            }
            is StoryViewerInput.RecoverInterruptedStarlink -> recoverInterruptedStarlink(base, input)
            is StoryViewerInput.HoldStart -> {
                held = true
                base.copy(paused = true).also { lastTickAt = input.nowMs }
            }
            is StoryViewerInput.HoldEnd -> {
                held = false
                base.copy(paused = blocked || base.linkFinished || base.starlinkLoss != null).also { lastTickAt = input.nowMs }
            }
            is StoryViewerInput.PlaybackBlocked -> {
                blocked = input.blocked
                base.copy(paused = held || blocked || base.linkFinished || base.starlinkLoss != null).also { lastTickAt = input.nowMs }
            }
            is StoryViewerInput.DragDismiss -> if (base.starlinkLoss != null) base else base.copy(
                dismissed = true, linkedOnly = null, starlinkOrigin = null, starlinkHop = null,
                starlinkPlayback = StarlinkPlayback.Feed, pendingMark = null,
            )
            is StoryViewerInput.GroupsUpdated -> onGroupsUpdated(base, input.groups, input.nowMs)
            is StoryViewerInput.ViewMarkOk -> onViewMarkOk(base, input.storyId, input.viewCount)
            is StoryViewerInput.ViewMarkFailed -> onViewMarkFailed(base, input.storyId)
        }
    }

    private fun openLinked(state:State,input:StoryViewerInput.OpenLinked):State {
        val anchor=state.current ?: return state
        if(state.dismissed || anchor.story.id!=input.rootId || anchor.userId!=input.authorId ||
            anchor.story.expiresAtEpochMs <= input.nowMs || input.item.id==input.rootId || input.item.expiresAtEpochMs<=input.nowMs)return state
        val origin = state.starlinkOrigin?.takeIf { prior -> state.flat.any {
            it.story.id == prior.id && it.userId == prior.author && it.story.expiresAtEpochMs > input.nowMs
        } } ?: state.flat.getOrNull(state.index)?.takeIf {
            it.userId == anchor.userId && it.story.expiresAtEpochMs > input.nowMs
        }?.let { StarlinkOrigin(it.story.id, it.userId) }
        val entry = origin?.takeUnless { it.id == input.item.id }
        val hop = StarlinkHop(input.rootId, input.item.id, input.authorId, anchor.story.expiresAtEpochMs, state.revision)
        val index=state.flat.indexOfFirst{it.story.id==input.item.id && it.userId==input.authorId}
        if(index>=0){
            val fresh=state.flat.mapIndexed{i,entry->if(i==index)entry.copy(story=input.item) else entry}
            return goTo(state.copy(flat=fresh),index).copy(
                starlinkOrigin = entry, starlinkHop = hop, starlinkPlayback = StarlinkPlayback.PlayingLink,
            )
        }
        // Keep an off-page link only while it is the current presentation.
        // The loaded feed is the return point, not a cache for this story.
        lastTickAt=null
        val shown = state.copy(
            linkedOnly = anchor.copy(story = input.item), elapsedMs = 0L, starlinkOrigin = entry,
            starlinkHop = hop, starlinkPlayback = StarlinkPlayback.PlayingLink, paused = held || blocked,
        )
        return shown.copy(pendingMark=pendingMarkFor(shown))
    }

    private fun openCrossStarlink(state: State, input: StoryViewerInput.OpenCrossStarlink): State {
        val source = state.current ?: return state
        val proof = input.proof
        val pair = proof.pair
        if (state.dismissed || state.inLinkedVisit || state.linkedOnly != null || !pair.validIds() ||
            pair.revision != 2L || pair.storyId != source.story.id || pair.authorId != source.userId ||
            proof.viewerId != input.viewer || proof.story.id != pair.targetStoryId ||
            source.story.expiresAtEpochMs <= input.nowMs || proof.story.expiresAtEpochMs <= input.nowMs) return state
        // A foreign Story has its own signed author, not the source group's
        // profile or controls, and is never inserted into either feed.
        val item = FlatStory(pair.targetAuthorId, proof.name, proof.color, proof.viewerId == pair.targetAuthorId,
            -1, 0, proof.story)
        lastTickAt = null
        val shown = state.copy(linkedOnly = item, elapsedMs = 0L,
            starlinkOrigin = StarlinkOrigin(source.story.id, source.userId),
            starlinkHop = StarlinkHop(source.story.id, proof.story.id, pair.targetAuthorId,
                source.story.expiresAtEpochMs, state.revision, pair),
            starlinkPlayback = StarlinkPlayback.PlayingLink, paused = held || blocked, pendingMark = null)
        return shown.copy(pendingMark = pendingMarkFor(shown))
    }

    private fun returnFromStarlink(state: State, input: StoryViewerInput.ReturnFromStarlink): State {
        val showing = state.current ?: return state
        val origin = state.starlinkOrigin ?: return state
        if (state.dismissed || showing.story.id != input.visibleId || showing.userId != input.authorId ||
            showing.story.expiresAtEpochMs <= input.nowMs || !state.canReturnFromStarlink) return state
        val index = state.flat.indexOfFirst {
            it.userId == origin.author && it.story.id == origin.id && it.story.expiresAtEpochMs > input.nowMs
        }
        return if (index >= 0) goTo(state, index) else state.copy(starlinkOrigin = null)
    }

    private fun stopLinkedVisit(state: State, lost: FlatStory, fallback: Int): State {
        lastTickAt = null
        held = false
        val nextIndex = fallback.coerceAtMost(state.flat.lastIndex).coerceAtLeast(0)
        val origin = state.starlinkOrigin?.takeIf { start ->
            state.flat.any { it.userId == start.author && it.story.id == start.id }
        }
        return state.copy(
            index = nextIndex, elapsedMs = 0L, paused = true, linkedOnly = null,
            starlinkOrigin = origin, starlinkHop = null, starlinkPlayback = StarlinkPlayback.LinkUnavailable,
            starlinkLoss = StarlinkLoss(lost.story.id, lost.userId, state.revision), pendingMark = null,
        )
    }

    private fun recoverInterruptedStarlink(state: State, input: StoryViewerInput.RecoverInterruptedStarlink): State {
        if (state.dismissed || state.starlinkLoss != input.loss) return state
        fun eligible(story: FlatStory): Boolean = story.story.expiresAtEpochMs > input.nowMs &&
            (story.userId != input.loss.author || story.story.id != input.loss.id)
        if (input.returnToStart) {
            val start = state.starlinkOrigin ?: return state
            val destination = state.flat.indexOfFirst {
                it.userId == start.author && it.story.id == start.id && eligible(it)
            }
            return if (destination >= 0) goTo(state, destination) else state.copy(starlinkOrigin = null)
        }
        val preferred = state.flat.indices.firstOrNull { it >= state.index && eligible(state.flat[it]) }
            ?: state.flat.indices.firstOrNull { eligible(state.flat[it]) }
        return goTo(state, preferred ?: state.flat.size)
    }

    private fun onTick(state: State, nowMs: Long): State {
        if (state.paused || state.dismissed || state.current == null) return state
        val last = lastTickAt
        lastTickAt = nowMs
        if (last == null) return state // arm the clock; do not count the first frame
        val elapsed = state.elapsedMs + (nowMs - last).coerceAtLeast(0L)
        return if (elapsed >= State.DURATION_MS) {
            finish(state)
        } else {
            state.copy(elapsedMs = elapsed)
        }
    }

    private fun finish(state: State): State {
        if (state.dismissed || state.current == null || state.linkFinished) return state
        if (state.starlinkPlayback == StarlinkPlayback.PlayingLink) {
            lastTickAt = null
            return state.copy(elapsedMs = State.DURATION_MS, paused = true, starlinkPlayback = StarlinkPlayback.LinkFinished)
        }
        return goTo(state, state.index + 1)
    }

    /** Move to a flat index; past-the-end closes the viewer (web `next()` semantics). */
    private fun goTo(state: State, target: Int): State {
        if (state.dismissed) return state
        if (target >= state.flat.size) return state.copy(
            dismissed = true, linkedOnly = null, starlinkOrigin = null, starlinkHop = null,
            starlinkPlayback = StarlinkPlayback.Feed, starlinkLoss = null, pendingMark = null,
        )
        if (target < 0) return state
        lastTickAt = null
        val next = state.copy(
            index = target, elapsedMs = 0L, linkedOnly = null, starlinkOrigin = null, starlinkHop = null,
            starlinkPlayback = StarlinkPlayback.Feed, starlinkLoss = null, paused = held || blocked,
        )
        return next.copy(pendingMark = pendingMarkFor(next))
    }

    private fun onGroupsUpdated(previous: State, rawGroups: List<StoryGroup>, nowMs: Long): State {
        // D2: drop expired BEFORE flattening (offline arithmetic, no network).
        val groups = rawGroups.mapNotNull { g ->
            val stories = g.stories.filter { it.expiresAtEpochMs > nowMs }
            if (stories.isEmpty() || g.user == null) null else g.copy(stories = stories, allSeen = stories.all { it.viewedByMe })
        }
        val flat = flatten(groups)
        val origin = previous.starlinkOrigin?.takeIf { mark -> flat.any { it.userId == mark.author && it.story.id == mark.id } }
        val state = if (origin == previous.starlinkOrigin) previous else previous.copy(starlinkOrigin = origin)

        if (!started) {
            if (flat.isEmpty()) return state.copy(dismissed = true) // nothing live → auto-close
            started = true
            val target = startUserId?.let { id -> flat.indexOfFirst { it.userId == id } } ?: -1
            lastTickAt = null
            val next = state.copy(
                groups = groups,
                flat = flat,
                index = if (target >= 0) target else 0,
                elapsedMs = 0L,
            )
            return next.copy(pendingMark = pendingMarkFor(next))
        }

        if (state.starlinkLoss != null) {
            return state.copy(groups = groups, flat = flat,
                index = state.index.coerceAtMost(flat.lastIndex).coerceAtLeast(0))
        }
        state.linkedOnly?.let { linked ->
            val hop = state.starlinkHop
            val cross = hop?.crossPair
            if (hop != null && cross != null) {
                val base = flat.indexOfFirst { it.story.id == cross.storyId && it.userId == cross.authorId }
                // Keep the one-hop visit isolated even if a feed page happens
                // to contain the destination; its pair is still required.
                val refreshed = state.copy(groups = groups, flat = flat, index = if (base >= 0) base else
                    state.index.coerceAtMost(flat.lastIndex).coerceAtLeast(0))
                val sourceExpiry = hop.sourceExpiresAtMs
                return if (linked.story.expiresAtEpochMs > nowMs && sourceExpiry > nowMs) refreshed
                    else stopLinkedVisit(refreshed, linked, refreshed.index)
            }
            val baseId = state.flat.getOrNull(state.index)?.story?.id
            val baseIndex = flat.indexOfFirst { it.story.id == baseId && it.userId == linked.userId }
            if (linked.story.expiresAtEpochMs > nowMs) {
                // An exact canonical item coming into the reviewed feed does not depend on the old base slot.
                val canonical = flat.indexOfFirst { it.story.id == linked.story.id && it.userId == linked.userId }
                if (canonical >= 0) return state.copy(groups = groups, flat = flat, index = canonical, linkedOnly = null,
                    pendingMark = state.pendingMark?.takeUnless { flat[canonical].story.viewedByMe })
                if (baseIndex >= 0) return state.copy(groups = groups, flat = flat, index = baseIndex)
            }
            return stopLinkedVisit(state.copy(groups = groups, flat = flat), linked,
                baseIndex.takeIf { it >= 0 } ?: state.index)
        }
        val current = state.current
        val currentId = current?.story?.id
        val found = if (current == null) -1 else flat.indexOfFirst { it.story.id == currentId && it.userId == current.userId }
        if (found < 0 && current != null && state.inLinkedVisit) {
            return stopLinkedVisit(state.copy(groups = groups, flat = flat), current, state.index)
        }
        return when {
            // D3: the displayed story vanished → nearest survivor (same position
            // clamped), or close when nothing survived.
            found < 0 -> {
                if (flat.isEmpty()) {
                    state.copy(groups = groups, flat = flat, dismissed = true,
                        starlinkOrigin = null, starlinkHop = null, starlinkPlayback = StarlinkPlayback.Feed, pendingMark = null)
                } else {
                    lastTickAt = null
                    val next = state.copy(
                        groups = groups,
                        flat = flat,
                        index = state.index.coerceAtMost(flat.lastIndex),
                        elapsedMs = 0L,
                        starlinkOrigin = null,
                        starlinkHop = null,
                        starlinkPlayback = StarlinkPlayback.Feed,
                        paused = held || blocked,
                    )
                    next.copy(pendingMark = pendingMarkFor(next))
                }
            }
            // Same story still live - keep position AND elapsed (no restart on refresh).
            else -> {
                val next = state.copy(groups = groups, flat = flat, index = found)
                if (next.current?.story?.viewedByMe == true && next.pendingMark?.storyId == currentId) {
                    next.copy(pendingMark = null)
                } else {
                    next
                }
            }
        }
    }

    /** D6: a successful view POST settles the optimistic mark everywhere. */
    private fun onViewMarkOk(state: State, storyId: String, viewCount: Int): State {
        val flat = state.flat.map {
            if (it.story.id == storyId) it.copy(story = it.story.copy(viewedByMe = true, viewCount = viewCount)) else it
        }
        val groups = state.groups.map { g ->
            g.copy(
                stories = g.stories.map { s ->
                    if (s.id == storyId) s.copy(viewedByMe = true, viewCount = viewCount) else s
                },
                allSeen = if (g.mine) g.allSeen else g.stories.all { s ->
                    s.viewedByMe || s.id == storyId
                },
            )
        }
        return state.copy(
            groups = groups,
            flat = flat,
            pendingMark = state.pendingMark?.takeIf { it.storyId != storyId },
            linkedOnly = state.linkedOnly?.let { item ->
                if(item.story.id==storyId)item.copy(story=item.story.copy(viewedByMe=true,viewCount=viewCount)) else item
            },
        )
    }

    /** D6: ONE retry - the first failure re-queues, the second gives up. */
    private fun onViewMarkFailed(state: State, storyId: String): State {
        val pending = state.pendingMark ?: return state
        if (pending.storyId != storyId) return state
        return if (pending.attempt == 0) {
            state.copy(pendingMark = pending.copy(attempt = 1))
        } else {
            state.copy(pendingMark = null)
        }
    }

    private fun pendingMarkFor(state: State): PendingViewMark? {
        val cur = state.current ?: return null
        return if (!cur.mine && !cur.story.viewedByMe) PendingViewMark(cur.story.id, attempt = 0) else null
    }

    private fun flatten(groups: List<StoryGroup>): List<FlatStory> = groups.flatMapIndexed { gi, g ->
        val user = g.user
        g.stories.mapIndexed { si, s ->
            FlatStory(
                userId = user?.id ?: "",
                userName = user?.name ?: "",
                userColor = user?.color,
                mine = g.mine,
                groupIndex = gi,
                storyIndexInGroup = si,
                story = s,
            )
        }
    }
}
