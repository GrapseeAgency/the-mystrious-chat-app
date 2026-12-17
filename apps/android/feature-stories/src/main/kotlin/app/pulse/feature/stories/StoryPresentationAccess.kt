package app.pulse.feature.stories

import android.os.SystemClock
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withTimeoutOrNull

enum class StoryAccessStatus { Checking, Current, Retry, Unavailable }

class StoryPresentationAccess internal constructor(
    val status: StoryAccessStatus,
    val isCurrent: Boolean,
    val currentNow: () -> Boolean,
    val receiptPolicyNow: () -> String?,
    val retry: () -> Unit,
)

/** Renew an existing edge without interpreting a transport failure as revocation. */
suspend fun PulseRepository.confirmLinkedPresentation(
    story: String, author: String, hop: StoryViewerStateMachine.StarlinkHop?,
    targetLease: Result<PulseRepository.SignedStoryPresentation>,
): Result<PulseRepository.SignedStoryPresentation> {
    if (hop == null) return targetLease
    if (hop.target != story || hop.author != author) {
        return Result.failure(IllegalStateException("Linked Story access could not be confirmed."))
    }
    val grant = targetLease.getOrElse { return targetLease }
    if (grant.validForMs == 0) return targetLease
    val denied = Result.success(PulseRepository.SignedStoryPresentation(0, null))
    if (hop.sourceExpiresAtMs <= System.currentTimeMillis()) return denied

    val pair = hop.crossPair
    if (pair != null && (pair.storyId != hop.source || pair.targetStoryId != story || pair.targetAuthorId != author))
        return Result.failure(IllegalStateException("Linked Story access could not be confirmed."))
    val pairLease = pair?.let { openCrossStarlink(it) }
    val linkError = if (pairLease != null) pairLease.exceptionOrNull()
        else openLinkedStory(hop.source, story, author).exceptionOrNull()
    currentCoroutineContext().ensureActive()
    linkError?.let { error ->
        if (error is CancellationException) throw error
        return if (error is PulseApiException && error.status == 404) denied else Result.failure(error)
    }
    val remaining = hop.sourceExpiresAtMs - System.currentTimeMillis()
    val pairLifetime = pairLease?.getOrNull()?.validForMs ?: 8000
    return if (remaining <= 0) denied
    else Result.success(grant.copy(validForMs = minOf(grant.validForMs.toLong(), remaining, pairLifetime.toLong()).toInt()))
}

/** Keep content offscreen until an exact fresh grant. The expiry coroutine
 * runs independently of renewal so a stalled connection cannot prolong it. */
@Composable
fun rememberStoryPresentationAccess(
    story: String?, author: String?, audienceScope: String?, active: Boolean,
    owns: () -> Boolean, resolve: suspend (String, String) -> Result<PulseRepository.SignedStoryPresentation>,
): StoryPresentationAccess {
    val ownsNow by rememberUpdatedState(owns)
    val resolveNow by rememberUpdatedState(resolve)
    val foreground by rememberUpdatedState(active)
    var status by remember(story, author, audienceScope, active) { mutableStateOf(StoryAccessStatus.Checking) }
    var deadline by remember(story, author, audienceScope, active) { mutableLongStateOf(0L) }
    var reviewedFirstPresentation by remember(story, author, audienceScope, active) { mutableStateOf(false) }
    var firstReceiptPolicy by remember(story, author, audienceScope, active) { mutableStateOf<String?>(null) }
    var attempt by remember(story, author, audienceScope) { mutableIntStateOf(0) }
    fun currentNow() = foreground && deadline > SystemClock.elapsedRealtime() && ownsNow()
    LaunchedEffect(story, author, audienceScope, active, deadline) {
        val proof = deadline
        if (proof == 0L) return@LaunchedEffect
        delay((proof - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (deadline == proof) {
            deadline = 0L
            status = StoryAccessStatus.Retry
        }
    }
    LaunchedEffect(story, author, audienceScope, active, attempt) {
        deadline = 0L
        status = StoryAccessStatus.Checking
        if (!active || story.isNullOrBlank() || author.isNullOrBlank()) return@LaunchedEffect
        if (audienceScope == null || !ownsNow()) {
            status = StoryAccessStatus.Retry
            return@LaunchedEffect
        }
        while (foreground && ownsNow()) {
            val started = SystemClock.elapsedRealtime()
            val grant = try { withTimeoutOrNull(4_500) { resolveNow(story, author).getOrNull() } }
            catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { null }
            val lease = grant?.validForMs
            currentCoroutineContext().ensureActive()
            if (!foreground || !ownsNow()) return@LaunchedEffect
            if (lease == 0) {
                deadline = 0L
                status = StoryAccessStatus.Unavailable
                return@LaunchedEffect
            }
            if (lease != null && lease in 1..8000 && started + lease > SystemClock.elapsedRealtime()) {
                if (!reviewedFirstPresentation) {
                    firstReceiptPolicy = grant?.receiptPolicy
                    reviewedFirstPresentation = true
                }
                deadline = started + lease
                status = StoryAccessStatus.Current
                delay(((deadline - SystemClock.elapsedRealtime()) / 2).coerceIn(700L, 4_000L))
            } else {
                if (!currentNow()) {
                    deadline = 0L
                    status = StoryAccessStatus.Retry
                    return@LaunchedEffect
                }
                delay(600)
            }
        }
    }
    val shown = currentNow()
    return StoryPresentationAccess(
        if (!shown && status == StoryAccessStatus.Current) StoryAccessStatus.Retry else status,
        shown, ::currentNow, { firstReceiptPolicy.takeIf { currentNow() } },
    ) { if (foreground && ownsNow()) attempt++ }
}

@Composable
fun StoryAccessGate(access: StoryPresentationAccess, onSkip: () -> Unit, onClose: () -> Unit) {
    Box(Modifier.fillMaxSize().background(Color.Black), contentAlignment = Alignment.Center) {
        Column(Modifier.padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(10.dp)) {
            when (access.status) {
                StoryAccessStatus.Checking -> {
                    CircularProgressIndicator(color = Color.White)
                    Text("Checking story access…", color = Color.White)
                }
                StoryAccessStatus.Unavailable -> Text("This story is no longer available.", color = Color.White)
                else -> Text("Story access couldn’t be confirmed.", color = Color.White)
            }
            if (access.status != StoryAccessStatus.Checking) {
                TextButton(onClick = access.retry) { Text("Check again", color = Color.White) }
            }
            TextButton(onClick = onSkip) { Text("Next story", color = Color.White) }
            TextButton(onClick = onClose) { Text("Close", color = Color.White) }
        }
    }
}

/** A granted text story is not a view until a frame following its mount. */
@Composable
fun storyTextFrameReady(storyId: String?, visible: Boolean, current: () -> Boolean): Boolean {
    val exact by rememberUpdatedState(current)
    var drawn by remember(storyId, visible) { mutableStateOf(false) }
    LaunchedEffect(storyId, visible) {
        if (storyId == null || !visible || !exact()) return@LaunchedEffect
        withFrameNanos { } // mount/frame boundary
        withFrameNanos { } // a visible frame has been offered since mount
        currentCoroutineContext().ensureActive()
        if (exact()) drawn = true
    }
    return visible && drawn
}
