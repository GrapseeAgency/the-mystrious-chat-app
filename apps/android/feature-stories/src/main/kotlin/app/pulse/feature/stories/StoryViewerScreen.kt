package app.pulse.feature.stories

import android.os.SystemClock
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.animation.core.spring
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.withFrameNanos
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.CustomAccessibilityAction
import androidx.compose.ui.semantics.customActions
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.core.PulseEndpoints
import app.pulse.ui.EmberPalette
import app.pulse.ui.PulseIcons
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.PulseAvatar
import app.pulse.ui.PulsePalette
import java.time.Instant
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive

private val StageBlack = EmberPalette.BackdropBase
private val BarTrack = Color.White.copy(alpha = 0.32f)

@Composable
private fun StoryExposureRail(
    count: Int, current: Int, fraction: Float, displayed: Boolean, cue: Animatable<Float, *>,
    animated: Boolean, gentle: Boolean, canNavigate: Boolean, previous: () -> Boolean, next: () -> Boolean,
) {
    if (count == 0 || current !in 0 until count) return
    val safe = if (fraction.isFinite()) fraction.coerceIn(0f, 1f) else 0f
    val navigation = if (canNavigate) listOf(
        CustomAccessibilityAction("Previous story", previous),
        CustomAccessibilityAction("Next story", next),
    ) else emptyList()
    Canvas(Modifier.fillMaxWidth().height(5.dp).semantics {
        contentDescription = "Story ${current + 1} of $count"
        stateDescription = if (displayed) "Showing story" else "Waiting for story"
        customActions = navigation
    }) {
        val gap = if (count <= 1) 0f else minOf(4.dp.toPx(), size.width / (count * 2))
        val width = (size.width - gap * (count - 1)) / count
        val railHeight = 3.dp.toPx()
        val y = (size.height - railHeight) / 2
        val cap = CornerRadius(railHeight / 2)
        val brass = Color(0xFFF7D9AA)
        val time = if (displayed && animated) cue.value else 1f
        val flare = kotlin.math.sin(time * Math.PI).toFloat().coerceAtLeast(0f)
        repeat(count) { index ->
            val x = index * (width + gap)
            val fill = if (index < current) width else if (index == current && displayed) width * safe else 0f
            drawRoundRect(BarTrack, Offset(x, y), Size(width, railHeight), cap)
            if (fill > 0f) drawRoundRect(if (index == current) brass else Color.White.copy(alpha = .78f),
                Offset(x, y), Size(fill, railHeight), cap)
            if (index == current && displayed) {
                val xEnd = x + width
                val tick = (if (gentle) 1f else .96f + flare * .04f) * minOf(2.5.dp.toPx(), width / 3)
                drawRoundRect(brass.copy(alpha = .78f + flare * .22f), Offset(xEnd - tick, y), Size(tick, railHeight), cap)
                if (flare > .01f && !gentle) {
                    val head = x + width * time
                    val radius = minOf(2.5.dp.toPx(), width / 4)
                    val origin = maxOf(x, head - width * .24f)
                    if (head - origin > .5f) drawLine(
                        Brush.horizontalGradient(listOf(Color.Transparent, brass.copy(alpha = flare * .9f)), origin, head),
                        Offset(origin, size.height / 2), Offset(head, size.height / 2), strokeWidth = 1.dp.toPx(),
                    )
                    if (head - radius >= x && head + radius <= xEnd) {
                        val center = size.height / 2
                        val diamond = Path().apply {
                            moveTo(head - radius, center); lineTo(head, center - radius)
                            lineTo(head + radius, center); lineTo(head, center + radius); close()
                        }
                        drawPath(diamond, Color.White.copy(alpha = flare))
                    }
                }
            }
        }
    }
}

/** {gateway}/api/uploads/{path} - the image-story source (spec §wire). Shared with the composer. */
internal fun storyImageUrl(imagePath:String,storyId:String?=null):String?{
    val native=Regex("/api/v2/stories/([a-zA-Z0-9_-]{1,128})/media").matchEntire(imagePath)
    if(native!=null){
        val id=native.groupValues[1]
        return imagePath.takeIf{storyId==null||id==storyId}?.let(PulseEndpoints::http)
    }
    val file=imagePath.removePrefix("/api/uploads/").removePrefix("/")
    return file.takeIf{it.matches(Regex("[a-zA-Z0-9][a-zA-Z0-9._-]{0,180}"))}?.let{PulseEndpoints.http("/api/uploads/$it")}
}

/**
 * Full-screen story viewer (Wave 4). A thin renderer over the pure
 * [StoryViewerStateMachine]: 5000ms stories, per-group progress bars,
 * left-32%-prev tap zones, ≥240ms hold-to-pause with a "Paused" pill,
 * drag-down dismiss (>110px or >550px/s), optimistic view marking with a
 * single retry (D6), owner viewers sheet polling every 5s (D7) and a delete
 * confirm strip - the machine handles vanish auto-advance (D3) when the
 * displayed story is deleted underneath.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StoryViewerScreen(
    startUserId: String?,
    onClose: () -> Unit,
    storiesVm: StoriesViewModel,
) {
    val owner = storiesVm.composerSession()?.owner
    androidx.compose.runtime.key(owner, startUserId) { OwnedStoryViewerScreen(startUserId, onClose, storiesVm) }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun OwnedStoryViewerScreen(startUserId: String?, onClose: () -> Unit, storiesVm: StoriesViewModel) {
    val session = remember { storiesVm.composerSession() }
    val playbackSession = remember { storiesVm.boundComposerSession() }
    val groups by storiesVm.groups.collectAsStateWithLifecycle()
    val flags by storiesVm.flags.collectAsStateWithLifecycle()
    val machine = remember(startUserId) { StoryViewerStateMachine(startUserId) }
    val audioPrivacy=rememberStoryAudioPrivacy()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val state by machine.state.collectAsStateWithLifecycle()
    val scope = rememberCoroutineScope()
    // Local to this exact signed viewer. No persistence or account-wide playback changes.
    var readerPaused by androidx.compose.runtime.saveable.rememberSaveable { mutableStateOf(false) }
    var lastGranted by remember(machine) { mutableStateOf<String?>(null) }
    var listeningStory by remember(machine, state.current?.story?.id, state.current?.userId) { mutableStateOf<String?>(null) }
    var bodyContact by remember(machine) { mutableStateOf(false) }
    fun interruptReading() {
        readerPaused = true
        audioPrivacy.silence()
        machine.on(StoryViewerInput.PlaybackBlocked(true, SystemClock.elapsedRealtime()))
    }
    DisposableEffect(lifecycle, machine) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE && machine.state.value.current != null) interruptReading()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }

    var deleting by remember { mutableStateOf(false) }
    var deleteError by remember { mutableStateOf<String?>(null) }
    var viewersOpen by remember { mutableStateOf(false) }
    var constellationTarget by remember { mutableStateOf<String?>(null) }
    var confirmDelete by remember { mutableStateOf(false) }
    var deleteTarget by remember { mutableStateOf<String?>(null) }
    var viewersTarget by remember { mutableStateOf<String?>(null) }
    var videoProgress by remember(state.current?.story?.id) { mutableStateOf(0f) }
    var videoReadyId by remember(state.current?.userId, state.current?.story?.id, state.current?.story?.videoPath) { mutableStateOf<String?>(null) }
    // The token contains only presentation identity. Do not save, copy or persist a caption.
    var expandedCaption by remember(machine) { mutableStateOf<StoryCaptionTarget?>(null) }
    LaunchedEffect(state.current?.story?.id) {
        if (viewersTarget != state.current?.story?.id) { viewersOpen = false; viewersTarget = null; storiesVm.resetViewers() }
        if (deleteTarget != state.current?.story?.id) { confirmDelete = false; deleteTarget = null }
        if (constellationTarget != state.current?.story?.id) constellationTarget=null
    }

    // Feed → machine: start-position pick, expiry re-filter (D2) and
    // vanish reconciliation (D3) all flow through this one door.
    // Guard: an empty feed BEFORE the first fetch lands is "not loaded yet",
    // not an empty world - feeding it now would auto-close the viewer.
    LaunchedEffect(groups, flags.loadedOnce) {
        if (flags.loadedOnce || groups.isNotEmpty()) {
            machine.on(StoryViewerInput.GroupsUpdated(groups, System.currentTimeMillis()))
        }
    }

    val blocked = viewersOpen || constellationTarget != null || confirmDelete || deleting || deleteError != null
    val phase by lifecycle.currentStateFlow.collectAsState()
    LaunchedEffect(machine,phase) {
        if(!phase.isAtLeast(Lifecycle.State.RESUMED))machine.on(StoryViewerInput.LeaveOffFeedStory)
    }
    val hop = state.starlinkHop
    val access = androidx.compose.runtime.key(hop) {
        rememberStoryPresentationAccess(state.current?.story?.id, state.current?.userId, playbackSession?.owner,
            phase.isAtLeast(Lifecycle.State.RESUMED), owns = {
                val active = machine.state.value
                playbackSession != null && storiesVm.acceptsComposer(playbackSession) &&
                    active.starlinkHop == hop && (!active.inLinkedVisit || hop != null)
            }, resolve = { id, author ->
                val signed = requireNotNull(playbackSession)
                signed.account.confirmLinkedPresentation(id, author, hop, storiesVm.storyPresentationLease(id, author, signed))
            })
    }
    LaunchedEffect(state.current?.story?.id, access.isCurrent) {
        val id = state.current?.story?.id
        if (access.isCurrent) lastGranted = id
        else {
            expandedCaption = null
            // Initial access checks and deliberately changing stories are not interruptions.
            if (id != null && lastGranted == id) interruptReading()
            lastGranted = null
            videoReadyId = null; viewersOpen = false; viewersTarget = null
            constellationTarget = null; confirmDelete = false; deleteTarget = null
        }
    }
    val activePhoto=state.current?.story?.takeIf(::requiresStoryPhoto)
    val photoVisible=access.isCurrent&&!blocked&&phase.isAtLeast(Lifecycle.State.RESUMED)&&session!=null&&storiesVm.acceptsComposer(session)
    var photoAttempt by remember(activePhoto?.id,activePhoto?.imagePath,session?.owner,photoVisible){mutableStateOf(0)}
    var photoReady by remember(activePhoto?.id,activePhoto?.imagePath,session?.owner,photoVisible,photoAttempt){mutableStateOf(false)}
    val waitingForPhoto=activePhoto!=null&&!photoReady
    val textStory=state.current?.story?.takeIf{it.kind!="video"&&!it.isVideo&&!requiresStoryPhoto(it)}
    val textReady=storyTextFrameReady(textStory?.id, access.isCurrent&&!blocked&&phase.isAtLeast(Lifecycle.State.RESUMED)){
        access.currentNow()&&machine.state.value.current?.story?.id==textStory?.id
    }
    val autoBlocked = readerPaused || state.linkFinished || listeningStory != null || blocked || waitingForPhoto ||
        !access.isCurrent || (textStory != null && !textReady)
    val displayedId = state.current?.story?.takeIf { story ->
        !blocked && access.isCurrent && phase.isAtLeast(Lifecycle.State.RESUMED) && when {
            story.isVideo || story.kind == "video" -> videoReadyId == story.id
            requiresStoryPhoto(story) -> photoVisible && photoReady
            else -> textReady
        }
    }?.id
    val reduced = LocalPulseReducedMotion.current
    val gentle = LocalPulseGentleMotion.current
    val exposedStories = remember { mutableSetOf<String>() }
    val railCue = remember(state.current?.story?.id) { Animatable(1f) }
    LaunchedEffect(displayedId, railCue, reduced, gentle) {
        val id = displayedId
        if (id == null || !access.currentNow() || machine.state.value.current?.story?.id != id) {
            railCue.snapTo(1f)
            return@LaunchedEffect
        }
        val firstExposure = exposedStories.add(id)
        if (firstExposure && !reduced) {
            railCue.snapTo(0f)
            railCue.animateTo(1f, tween(if (gentle) 680 else 520, easing = LinearEasing))
        } else {
            railCue.snapTo(1f)
        }
    }

    LaunchedEffect(machine, lifecycle, groups, flags.loadedOnce) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (isActive) {
                if (flags.loadedOnce || groups.isNotEmpty()) machine.on(StoryViewerInput.GroupsUpdated(groups, System.currentTimeMillis()))
                delay(1_000)
            }
        }
    }
    val clockAllowed by rememberUpdatedState<() -> Boolean> {
        !readerPaused && !machine.state.value.linkFinished && listeningStory == null && !blocked && access.currentNow() && !waitingForPhoto && (textStory == null || textReady) &&
            lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    }
    // Frame, lifecycle and explicit reading gates are independent of a temporary finger hold.
    LaunchedEffect(machine, lifecycle, state.current?.story?.id, autoBlocked) {
        val tickStory = state.current?.story?.id
        machine.on(StoryViewerInput.PlaybackBlocked(true, SystemClock.elapsedRealtime()))
        if (autoBlocked) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (!clockAllowed()) return@repeatOnLifecycle
            machine.on(StoryViewerInput.PlaybackBlocked(false, SystemClock.elapsedRealtime()))
            try {
                while (isActive) {
                    if (!clockAllowed()) {
                        if (tickStory != null && machine.state.value.current?.story?.id == tickStory &&
                            lastGranted == tickStory && !access.currentNow()) interruptReading()
                        break
                    }
                    val visible=machine.state.value.current?.story
                    if (visible?.isVideo != true && visible?.kind != "video") {
                        machine.on(StoryViewerInput.Tick(SystemClock.elapsedRealtime()))
                    }
                    delay(16)
                }
            } finally {
                machine.on(StoryViewerInput.PlaybackBlocked(true, SystemClock.elapsedRealtime()))
            }
        }
    }

    // D6: mark non-mine stories as viewed the moment they are DISPLAYED
    // (not after 5s); confirmation and the single retry are driven by the machine.
    LaunchedEffect(state.pendingMark,lifecycle,blocked,access.isCurrent,videoReadyId,photoReady,photoVisible,textReady,activePhoto?.imagePath,state.current?.story?.id) {
        val mark = state.pendingMark ?: return@LaunchedEffect
        if (blocked || !access.currentNow()) return@LaunchedEffect
        val selected=state.current?.story ?: return@LaunchedEffect
        if(selected.id!=mark.storyId)return@LaunchedEffect
        val displayedExpiry=selected.expiresAtIso?.let { runCatching { java.time.Instant.parse(it).toEpochMilli() }.getOrNull() }
            ?: return@LaunchedEffect
        val video = selected.isVideo || selected.kind == "video"
        if (video && videoReadyId != mark.storyId) return@LaunchedEffect
        if (!video && !requiresStoryPhoto(selected) && !textReady) return@LaunchedEffect
        val targetSession = playbackSession ?: return@LaunchedEffect
        if(requiresStoryPhoto(selected)&&(!photoVisible||!photoReady))return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            val latest=machine.state.value.current?.story
            if(!access.currentNow()||!storiesVm.acceptsComposer(targetSession)||latest?.id!=selected.id||latest?.imagePath!=selected.imagePath||
                viewersOpen||constellationTarget!=null||confirmDelete||deleting||deleteError!=null||
                (selected.expiresAtEpochMs>0 && selected.expiresAtEpochMs<=System.currentTimeMillis()))return@repeatOnLifecycle
            val policy = access.receiptPolicyNow() ?: return@repeatOnLifecycle
            val result = storiesVm.markViewed(mark.storyId, displayedExpiry, policy, targetSession)
            currentCoroutineContext().ensureActive()
            if (!access.currentNow()) return@repeatOnLifecycle
            result.fold(onSuccess = { machine.on(StoryViewerInput.ViewMarkOk(mark.storyId, it)) },
                onFailure = { machine.on(StoryViewerInput.ViewMarkFailed(mark.storyId)) })
        }
    }

    LaunchedEffect(state.dismissed) {
        if (state.dismissed) onClose()
    }

    val current = state.current
    val group = current?.let { state.groups.getOrNull(it.groupIndex) }
    LaunchedEffect(machine, current?.story?.id, current?.userId, hop, access.status, phase) {
        if (current != null && playbackSession != null && storiesVm.acceptsComposer(playbackSession) &&
            access.status == StoryAccessStatus.Unavailable && machine.state.value.starlinkHop == hop &&
            lifecycle.currentState == Lifecycle.State.RESUMED) {
            machine.on(StoryViewerInput.LinkedPresentationUnavailable(current.story.id, current.userId))
        }
    }
    state.starlinkLoss?.let { loss ->
        fun ownsInterruption() = playbackSession != null && storiesVm.acceptsComposer(playbackSession) &&
            lifecycle.currentState == Lifecycle.State.RESUMED && machine.state.value.starlinkLoss == loss
        StarlinkInterruptionGate(state.canRecoverStarlinkStart, state.canContinueAfterStarlink, onRecover = { toStart ->
            if (ownsInterruption())
                machine.on(StoryViewerInput.RecoverInterruptedStarlink(loss, toStart, System.currentTimeMillis()))
        }, onClose = { if (ownsInterruption()) onClose() })
        return
    }
    if (current != null && !access.isCurrent) {
        StoryAccessGate(access, onSkip = { machine.on(StoryViewerInput.TapNext) }, onClose = onClose)
        return
    }

    var dragY by remember(current?.story?.id) { mutableFloatStateOf(0f) }
    var recoil by remember(current?.story?.id) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    DisposableEffect(current?.story?.id) { onDispose { recoil?.cancel() } }
    LaunchedEffect(phase, readerPaused, blocked, reduced) {
        if (!phase.isAtLeast(Lifecycle.State.RESUMED) || readerPaused || blocked || reduced) {
            recoil?.cancel(); dragY = 0f
        }
    }
    val exactBody by rememberUpdatedState<(String) -> Boolean> { id ->
        !blocked && access.currentNow() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
            machine.state.value.current?.story?.id == id
    }
    val proposedCaption = captionTarget(current, playbackSession?.owner)
    var captionExpired by remember(proposedCaption) { mutableStateOf(proposedCaption == null ||
        proposedCaption.expires <= System.currentTimeMillis()) }
    LaunchedEffect(proposedCaption) {
        val target = proposedCaption ?: return@LaunchedEffect
        delay((target.expires - System.currentTimeMillis()).coerceAtLeast(0L))
        captionExpired = true
        if (expandedCaption == target) expandedCaption = null
    }
    val shownCaption = proposedCaption?.takeIf { target ->
        val latest = machine.state.value
        !captionExpired && target.expires > System.currentTimeMillis() && displayedId == target.story &&
            !latest.dismissed && !blocked && exactBody(target.story) &&
            playbackSession != null && storiesVm.acceptsComposer(playbackSession) &&
            captionTarget(latest.current, playbackSession.owner) == target &&
            latest.current?.story?.caption == current?.story?.caption
    }
    val readingCaption = shownCaption != null && readerPaused && expandedCaption == shownCaption
    LaunchedEffect(shownCaption, readerPaused) {
        if (expandedCaption != shownCaption || !readerPaused) expandedCaption = null
    }
    val bodyGestures = Modifier.storyReadingTouch(current?.story?.id, !readerPaused && !blocked && access.isCurrent, scope,
        exact = { current != null && exactBody(current.story.id) },
        contact = { active -> bodyContact = active; if (active) { recoil?.cancel(); dragY = 0f } },
        hold = { down -> machine.on(if (down) StoryViewerInput.HoldStart(SystemClock.elapsedRealtime())
                                    else StoryViewerInput.HoldEnd(SystemClock.elapsedRealtime())) },
        move = { y -> dragY = y },
        settle = {
            recoil?.cancel()
            if (reduced || readerPaused || current == null || !exactBody(current.story.id)) dragY = 0f
            else recoil = scope.launch { androidx.compose.animation.core.animate(dragY, 0f, animationSpec = spring(stiffness = 380f)) { value, _ -> dragY = value } }
        },
        dismiss = { if (current != null && exactBody(current.story.id)) machine.on(StoryViewerInput.DragDismiss) },
        step = { forward -> if (current != null && exactBody(current.story.id)) machine.on(if (forward) StoryViewerInput.TapNext else StoryViewerInput.TapPrev) })
    Box(Modifier.fillMaxSize().background(StageBlack).graphicsLayer {
        translationY = dragY; alpha = 1f - (dragY / 600f).coerceIn(0f, .5f)
    }) {
      Box(Modifier.fillMaxSize().then(if (readingCaption) Modifier.clearAndSetSemantics { } else Modifier).then(bodyGestures)) {
        when {
            current == null -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Color.White.copy(alpha = 0.6f))
            }

            current.story.isVideo && playbackSession != null -> androidx.compose.runtime.key(current.userId, current.story.id, current.story.videoPath) {
                VideoStoryStage(current.story, lifecycle, readerPaused || state.paused || blocked, showCaption = false, audioPrivacy=audioPrivacy,
                    owns = { access.currentNow() && storiesVm.acceptsComposer(playbackSession) &&
                        machine.state.value.current?.story?.id == current.story.id },
                    load = {
                        if (!access.currentNow()) throw CancellationException("Story presentation ended")
                        storiesVm.downloadStoryVideo(current.story.id, requireNotNull(current.story.videoPath), playbackSession).getOrThrow()
                    },
                    onProgress = { point, playing ->
                        val active = machine.state.value.current
                        if (access.currentNow() && storiesVm.acceptsComposer(playbackSession) && active != null &&
                            active.story.id == current.story.id && active.userId == current.userId &&
                            active.story.videoPath == current.story.videoPath) {
                            videoProgress = point
                            if (playing) videoReadyId = current.story.id
                        }
                    }, onFinish = {
                        val active = machine.state.value.current
                        if (access.currentNow() && storiesVm.acceptsComposer(playbackSession) && active != null &&
                            active.story.id == current.story.id && active.userId == current.userId && active.story.videoPath == current.story.videoPath &&
                            !blocked && !readerPaused && !machine.state.value.paused) {
                            machine.on(StoryViewerInput.VideoCompleted(current.story.id, current.userId))
                        }
                    })
            }

            current.story.kind=="video" -> Box(Modifier.fillMaxSize(),contentAlignment=Alignment.Center) {
                Text("Video unavailable",color=Color.White)
            }

            requiresStoryPhoto(current.story) -> {
                if(photoVisible && playbackSession != null) androidx.compose.runtime.key(current.story.id,current.story.imagePath,photoAttempt) {
                    StoryPhotoStage(
                        storyId=current.story.id,
                        imagePath=current.story.imagePath,
                        owns = { access.currentNow() && storiesVm.acceptsComposer(playbackSession) &&
                        machine.state.value.current?.story?.id == current.story.id },
                        load = { path ->
                            if (!access.currentNow()) throw CancellationException("Story presentation ended")
                            storiesVm.downloadStoryPhoto(current.story.id, path, playbackSession).getOrThrow()
                        },
                        caption=if (shownCaption != null) current.story.caption else "", showCaption = false,
                        onDisplayed={
                            val latest=machine.state.value.current?.story
                            if(access.currentNow()&&latest?.id==current.story.id&&latest?.imagePath==current.story.imagePath&&
                                storiesVm.acceptsComposer(playbackSession)&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)&&
                                !viewersOpen&&constellationTarget==null&&!confirmDelete&&!deleting&&deleteError==null){
                                photoReady=true
                            }
                        },
                        onRetry={photoAttempt++},
                        onSkip={machine.on(StoryViewerInput.TapNext)},
                    )
                }else Box(Modifier.fillMaxSize().background(StageBlack))
            }

            else -> TextStage(
                background = current.story.background,
                caption = current.story.caption,
            )
        }

      }

        if (current != null && !readingCaption) {
            Column(
                Modifier
                    .fillMaxWidth()
                    .statusBarsPadding()
                    .padding(horizontal = 10.dp, vertical = 8.dp),
            ) {
                val segmentCount = if (state.linkedOnly != null) 1 else group?.stories.orEmpty().size
                val activeSegment = if (state.linkedOnly != null) 0 else current.storyIndexInGroup
                val progress = if (displayedId != current.story.id) 0f
                    else if (state.linkFinished) 1f else if (current.story.isVideo || current.story.kind == "video") videoProgress else state.progress
                StoryExposureRail(segmentCount, activeSegment, progress, displayedId == current.story.id, railCue,
                    animated = !reduced, gentle = gentle,
                    canNavigate = !blocked && access.isCurrent && phase.isAtLeast(Lifecycle.State.RESUMED),
                    previous = {
                        if (!blocked && phase.isAtLeast(Lifecycle.State.RESUMED) && access.currentNow() &&
                            machine.state.value.current?.story?.id == current.story.id) {
                            machine.on(StoryViewerInput.TapPrev); true
                        } else false
                    },
                    next = {
                        if (!blocked && phase.isAtLeast(Lifecycle.State.RESUMED) && access.currentNow() &&
                            machine.state.value.current?.story?.id == current.story.id) {
                            machine.on(StoryViewerInput.TapNext); true
                        } else false
                    })
                Spacer(Modifier.height(10.dp))
                ViewerHeader(
                    name = current.userName,
                    color = current.userColor,
                    stamp = storyRelativeTime(current.story.createdAtEpochMs),
                    mine = current.mine && state.starlinkHop?.crossPair == null,
                    viewCount = current.story.viewCount,
                    confirmDelete = confirmDelete && state.starlinkHop?.crossPair == null,
                    onOpenStarlink = if (state.starlinkHop?.crossPair == null) ({ constellationTarget = current.story.id }) else null,
                    onOpenViewers = {
                        confirmDelete = false
                        viewersTarget = current.story.id
                        storiesVm.resetViewers()
                        viewersOpen = true
                    },
                    onAskDelete = { if (!deleting) { deleteTarget = current.story.id; confirmDelete = true } },
                    onCancelDelete = { confirmDelete = false },
                    onConfirmDelete = {
                        confirmDelete = false
                        deleteTarget?.let { id ->
                            if (!deleting && session != null) {
                                deleting = true
                                scope.launch {
                                    try {
                                        check(access.currentNow()) { "Story access could not be confirmed." }
                                        storiesVm.deleteStory(id, requireNotNull(playbackSession)).getOrThrow()
                                        currentCoroutineContext().ensureActive()
                                        if(storiesVm.acceptsComposer(session)&&machine.state.value.linkedOnly?.story?.id==id)
                                            machine.on(StoryViewerInput.LeaveOffFeedStory)
                                    } catch (cancelled: CancellationException) { throw cancelled
                                    } catch (failure: Exception) {
                                        if (storiesVm.acceptsComposer(session)) deleteError = failure.message ?: "Deletion wasn't confirmed. Reconnect and retry."
                                    } finally { if (storiesVm.acceptsComposer(session)) deleting = false }
                                }
                            }
                        }
                        deleteTarget = null
                    },
                    onClose = onClose,
                )
                if (!blocked && phase.isAtLeast(Lifecycle.State.RESUMED)) {
                    if (state.linkFinished && displayedId == current.story.id) {
                        TextButton(enabled = !bodyContact, onClick = {
                            if (!bodyContact && exactBody(current.story.id) && machine.state.value.linkFinished) {
                                machine.on(StoryViewerInput.TapNext)
                            }
                        }) { Text("Continue in feed", color = Color.White) }
                    }
                    if (state.canReturnFromStarlink && displayedId == current.story.id) {
                        TextButton(enabled = !bodyContact, onClick = {
                            if (!bodyContact && exactBody(current.story.id)) machine.on(
                                StoryViewerInput.ReturnFromStarlink(current.story.id, current.userId, System.currentTimeMillis())
                            )
                        }) { Text("Return to starting story", color = Color.White) }
                    }
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        if (!state.linkFinished && (readerPaused || displayedId == current.story.id)) {
                            val expected = readerPaused
                            StoryReadingControl(paused = expected, enabled = !bodyContact, onChoose = {
                                if (!bodyContact && readerPaused == expected && exactBody(current.story.id) &&
                                    (expected || displayedId == current.story.id)) {
                                    if (!expected) interruptReading() else readerPaused = false
                                }
                            })
                        }
                        if (readerPaused && !state.linkFinished) {
                            StoryReadingStep(forward = false, enabled = !bodyContact && (state.linkedOnly != null || state.index > 0)) {
                                if (readerPaused && !bodyContact && exactBody(current.story.id)) machine.on(StoryViewerInput.TapPrev)
                            }
                            StoryReadingStep(forward = true, enabled = !bodyContact) {
                                if (readerPaused && !bodyContact && exactBody(current.story.id)) machine.on(StoryViewerInput.TapNext)
                            }
                        }
                        if (!readerPaused && displayedId == current.story.id && !current.story.isVideo && current.story.kind != "video") {
                            androidx.compose.runtime.key(current.story.id, current.userId) {
                                val id = current.story.id
                                StoryMusicPreview(current.story.music, audioPrivacy = audioPrivacy,
                                    playbackAllowed = { !readerPaused && exactBody(id) },
                                    onListening = { listening ->
                                        if (!listening && listeningStory == id) listeningStory = null
                                        if (listening && !readerPaused && exactBody(id)) {
                                            listeningStory = id
                                            machine.on(StoryViewerInput.PlaybackBlocked(true, SystemClock.elapsedRealtime()))
                                        }
                                    })
                            }
                        }
                    }
                }
            }

            if (state.paused && !state.linkFinished && !readerPaused && !waitingForPhoto) {
                Text(
                    if (deleting) "Deleting…" else if (listeningStory == current.story.id) "Listening" else "Paused",
                    color = Color.White,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier
                        .align(Alignment.Center)
                        .clip(RoundedCornerShape(999.dp))
                        .background(Color.Black.copy(alpha = 0.55f))
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                )
            }
        }
        if (current != null && shownCaption != null) {
            androidx.compose.runtime.key(shownCaption) {
                if (readingCaption) StoryFullCaption(current.story.caption, onClose = { expandedCaption = null })
                else StoryCaptionBadge(current.story.caption, onRead = {
                    // A tap captured before expiry, navigation or an account change cannot open the next caption.
                    val latest = machine.state.value
                    if (!bodyContact && !latest.dismissed && exactBody(shownCaption.story) &&
                        displayedId == shownCaption.story && shownCaption.expires > System.currentTimeMillis() &&
                        playbackSession != null && storiesVm.acceptsComposer(playbackSession) &&
                        captionTarget(latest.current, playbackSession.owner) == shownCaption) {
                        interruptReading()
                        expandedCaption = shownCaption
                    }
                }, modifier = Modifier.align(Alignment.BottomCenter).navigationBarsPadding()
                    .padding(horizontal = 20.dp, vertical = 10.dp).fillMaxWidth())
            }
        }
    }

    if(constellationTarget!=null && playbackSession!=null && current!=null){
        StarlinkSheet(storyId=constellationTarget!!,authorId=current.userId,session=playbackSession,storiesVm=storiesVm,
            available=state.flat.filter{it.userId==current.userId}.map{it.story.id}.toSet(),
            onClose={constellationTarget=null},
            ownsCross = {
                val active = machine.state.value
                access.currentNow() && storiesVm.acceptsComposer(playbackSession) &&
                    constellationTarget == current.story.id && active.current?.story?.id == current.story.id &&
                    active.current?.userId == current.userId && !active.inLinkedVisit
            }, onCrossOpen = { proof ->
                val active = machine.state.value
                if (access.currentNow() && storiesVm.acceptsComposer(playbackSession) &&
                    lifecycle.currentState == Lifecycle.State.RESUMED && constellationTarget == current.story.id &&
                    active.current?.story?.id == current.story.id && active.current?.userId == current.userId &&
                    !active.inLinkedVisit && proof.pair.storyId == current.story.id &&
                    proof.pair.authorId == current.userId && proof.viewerId == playbackSession.account.viewerId) {
                    audioPrivacy.silence()
                    machine.on(StoryViewerInput.OpenCrossStarlink(proof, proof.viewerId, System.currentTimeMillis()))
                    if (machine.state.value.starlinkHop?.crossPair == proof.pair) constellationTarget = null
                }
            }, onOpen={id, linked->
                val anchor=constellationTarget
                if(anchor!=null&&machine.state.value.current?.story?.id==anchor&&storiesVm.acceptsComposer(playbackSession)&&
                    access.currentNow()&&lifecycle.currentState==Lifecycle.State.RESUMED){
                    if(linked!=null)machine.on(StoryViewerInput.OpenLinked(anchor,current.userId,linked,System.currentTimeMillis()))
                    else machine.on(StoryViewerInput.JumpTo(id))
                    constellationTarget=null
                }
            })
    }
    if (deleteError != null) ModalBottomSheet(onDismissRequest = { deleteError = null }, containerColor = EmberPalette.BubbleOut) {
        Text(deleteError.orEmpty(), color = Color.White, modifier = Modifier.padding(20.dp))
    }
    val viewersId = viewersTarget
    if (viewersOpen && viewersId != null && playbackSession != null) {
        ModalBottomSheet(
            onDismissRequest = { viewersOpen = false; storiesVm.resetViewers() },
            containerColor = EmberPalette.BubbleOut,
        ) {
            Text("Viewers", color = Color.White, fontWeight = FontWeight.SemiBold,
                fontSize = 15.sp, modifier = Modifier.padding(horizontal = 20.dp, vertical = 6.dp))
            StoryViewerWindow(viewersId, playbackSession.account, playbackSession.owner, owns = {
                access.currentNow() && storiesVm.acceptsComposer(playbackSession)
            })
            Spacer(Modifier.height(18.dp))
        }
    }

}

/** No story content is drawn until the chosen feed destination receives normal presentation access. */
@Composable
fun StarlinkInterruptionGate(canReturn: Boolean, canContinue: Boolean, onRecover: (Boolean) -> Unit, onClose: () -> Unit) {
    Box(Modifier.fillMaxSize().background(Color.Black), contentAlignment = Alignment.Center) {
        Column(Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(8.dp),
            horizontalAlignment = Alignment.CenterHorizontally) {
            Text("This linked story is no longer available.", color = Color.White)
            if (canReturn) TextButton(onClick = { onRecover(true) }) { Text("Return to starting story", color = Color.White) }
            if (canContinue) TextButton(onClick = { onRecover(false) }) { Text("Continue in feed", color = Color.White) }
            TextButton(onClick = onClose) { Text("Close", color = Color.White) }
        }
    }
}

@Composable
private fun ViewerHeader(
    name: String,
    color: String?,
    stamp: String,
    mine: Boolean,
    viewCount: Int,
    confirmDelete: Boolean,
    onOpenViewers: () -> Unit,
    onOpenStarlink: (() -> Unit)?,
    onAskDelete: () -> Unit,
    onCancelDelete: () -> Unit,
    onConfirmDelete: () -> Unit,
    onClose: () -> Unit,
) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        PulseAvatar(name = name, colorHex = color, size = 36.dp)
        Spacer(Modifier.width(10.dp))
        Column(Modifier.weight(1f)) {
            Text(name, color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
            if (stamp.isNotEmpty()) {
                Text(stamp, color = Color.White.copy(alpha = 0.72f), fontSize = 12.sp)
            }
        }
        if (confirmDelete) {
            // Delete confirm strip (web confirmDelete state parity).
            Text(
                "Delete this status?",
                color = Color.White,
                fontSize = 13.sp,
                modifier = Modifier.padding(end = 10.dp),
            )
            HeaderIconButton(onClick = onConfirmDelete) {
                Icon(PulseIcons.Trash, contentDescription = "Delete status", tint = EmberPalette.Signal, modifier = Modifier.size(20.dp))
            }
            HeaderIconButton(onClick = onCancelDelete) {
                Text("Keep", color = Color.White, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
            }
        } else {
            if (mine) {
                Box(contentAlignment = Alignment.Center) {
                    HeaderIconButton(onClick = onOpenViewers) {
                        Icon(PulseIcons.Eye, contentDescription = "Viewers", tint = Color.White, modifier = Modifier.size(20.dp))
                    }
                    if (viewCount > 0) {
                        Text(
                            "$viewCount",
                            color = Color.White,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier
                                .align(Alignment.TopEnd)
                                .clip(CircleShape)
                                .background(Color(0xFFC9762B))
                                .padding(horizontal = 4.dp),
                        )
                    }
                }
                HeaderIconButton(onClick = onAskDelete) {
                    Icon(PulseIcons.Trash, contentDescription = "Delete status", tint = Color.White, modifier = Modifier.size(20.dp))
                }
            }
            if (onOpenStarlink != null) androidx.compose.material3.IconButton(onClick = onOpenStarlink) {
                StarlinkEntryMark(app.pulse.ui.LocalPulseHighContrast.current, Modifier.size(24.dp))
            }
            HeaderIconButton(onClick = onClose) {
                Icon(PulseIcons.X, contentDescription = "Close stories", tint = Color.White, modifier = Modifier.size(22.dp))
            }
        }
    }
}

@Composable
private fun HeaderIconButton(
    onClick: () -> Unit,
    content: @Composable () -> Unit,
) {
    Box(
        Modifier
            .size(36.dp)
            .clip(CircleShape)
            .background(Color.White.copy(alpha = 0.10f))
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        content()
    }
}

fun requiresStoryPhoto(story:app.pulse.domain.model.StoryItem):Boolean=
    story.kind!="video" && !story.isVideo && (story.isImage || story.kind=="image" || story.kind=="photo")

/** Photo receipts follow a successful authorized image frame, not a black placeholder. */
@Composable
fun StoryPhotoStage(storyId: String, imagePath: String?, caption: String, owns: () -> Boolean,
    load: suspend (String) -> ByteArray, onDisplayed: () -> Unit, onRetry: () -> Unit, onSkip: () -> Unit,
    showCaption: Boolean = true, thumbnail: Boolean = false) {
    val context = androidx.compose.ui.platform.LocalContext.current
    val ownsCurrent by androidx.compose.runtime.rememberUpdatedState(owns)
    val display by androidx.compose.runtime.rememberUpdatedState(onDisplayed)
    var bytes by remember(storyId, imagePath) { mutableStateOf<ByteArray?>(null) }
    var loaded by remember(storyId, imagePath) { mutableStateOf(false) }
    var failed by remember(storyId, imagePath) { mutableStateOf(imagePath == null) }
    LaunchedEffect(storyId, imagePath) {
        if (imagePath == null) return@LaunchedEffect
        try {
            if (!ownsCurrent()) { failed = true; return@LaunchedEffect }
            val fetched = load(imagePath)
            val validBounds = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.Default) {
                val limits = android.graphics.BitmapFactory.Options().apply { inJustDecodeBounds = true }
                android.graphics.BitmapFactory.decodeByteArray(fetched, 0, fetched.size, limits)
                limits.outWidth in 1..16_384 && limits.outHeight in 1..16_384 &&
                    limits.outWidth.toLong() * limits.outHeight <= 80_000_000L
            }
            check(validBounds) { "Photo dimensions are unavailable." }
            currentCoroutineContext().ensureActive()
            if (!ownsCurrent()) { failed = true; return@LaunchedEffect }
            bytes = fetched
            while (ownsCurrent()) delay(150)
            bytes = null; loaded = false; failed = true
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            bytes = null; failed = true
        }
    }
    val request = remember(context, bytes) {
        bytes?.let {
            coil.request.ImageRequest.Builder(context).data(it)
                .memoryCachePolicy(coil.request.CachePolicy.DISABLED)
                .diskCachePolicy(coil.request.CachePolicy.DISABLED)
                .crossfade(false).build()
        }
    }
    LaunchedEffect(loaded, failed, request) {
        if (loaded && !failed && request != null) {
            withFrameNanos { }
            withFrameNanos { }
            currentCoroutineContext().ensureActive()
            if (ownsCurrent() && loaded && !failed) display()
        }
    }
    Box(Modifier.fillMaxSize().background(if (thumbnail) Color.Transparent else StageBlack)) {
        if(request!=null&&!failed){
            coil.compose.AsyncImage(
                model = request, contentDescription = if (thumbnail) null else caption.ifBlank { "Story photo" },
                contentScale = if (thumbnail) ContentScale.Crop else ContentScale.Fit,
                modifier=Modifier.fillMaxSize(),onSuccess={if (ownsCurrent()) loaded=true},onError={failed=true},
            )
        }
        if (!thumbnail && failed) {
            Column(Modifier.align(Alignment.Center).padding(24.dp),
                horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(8.dp)){
                Text("Photo unavailable",color=Color.White)
                if(imagePath!=null && ownsCurrent())TextButton(onClick=onRetry){Text("Try again")}
                TextButton(onClick=onSkip){Text("Next story")}
            }
        } else if (!thumbnail && !loaded) {
            CircularProgressIndicator(Modifier.align(Alignment.Center),color=Color.White.copy(alpha=0.7f))
        }
        if (showCaption && caption.isNotBlank()) {
            Text(
                caption,
                color = Color.White,
                fontSize = 15.sp,
                lineHeight = 20.sp,
                maxLines = 3,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier
                    .align(Alignment.BottomCenter)
                    .padding(bottom = 42.dp, start = 24.dp, end = 24.dp)
                    .clip(RoundedCornerShape(14.dp))
                    .background(Color.Black.copy(alpha = 0.55f))
                    .padding(horizontal = 14.dp, vertical = 8.dp),
            )
        }
    }
}

/** Text story - full-bleed palette gradient, centered bold white caption, scrollable when long. */
@Composable
private fun TextStage(background: String, caption: String) {
    val scroll = rememberScrollState()
    Box(Modifier.fillMaxSize().background(brush = StoryPalette.gradient(background))) {
        Box(
            Modifier
                .fillMaxSize()
                .verticalScroll(scroll)
                .padding(horizontal = 28.dp),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                caption,
                color = Color.White,
                fontSize = 24.sp,
                lineHeight = 32.sp,
                fontWeight = FontWeight.Bold,
                textAlign = TextAlign.Center,
                modifier = Modifier.padding(vertical = 90.dp),
            )
        }
    }
}


@Composable
fun VideoStoryStage(
    story: app.pulse.domain.model.StoryItem,
    lifecycle: Lifecycle,
    paused: Boolean,
    showCaption: Boolean = true,
    showSoundtrackControl: Boolean = true,
    soundtrackAudible: Boolean = false,
    audioPrivacy:StoryAudioPrivacy?=null,
    owns: () -> Boolean,
    load: suspend () -> String,
    onProgress: (Float, Boolean) -> Unit,
    touchNavigation: (@Composable () -> Unit)? = null,
    onFirstFrame: (() -> Unit)? = null,
    onUnavailable: (() -> Unit)? = null,
    onFinish: () -> Unit,
) = StoryVideoPlayback(
    identity = story.id, caption = story.caption, music = story.music,
    sticker = story.videoSticker, videoFilter = story.videoFilter,
    lifecycle = lifecycle, paused = paused, muted = false, showCaption = showCaption,
    showSoundtrackControl = showSoundtrackControl, soundtrackAudible = soundtrackAudible,
    audioPrivacy=audioPrivacy, owns = owns, load = load, onProgress = onProgress,
    touchNavigation = touchNavigation, onFirstFrame = onFirstFrame, onUnavailable = onUnavailable, onFinish = onFinish,
)

private data class DraftVideoSound(val filter: String, val sticker: String, val soundtrack: String?)
private class DraftVideoPreview(val sound: DraftVideoSound?, val privacy: StoryAudioPrivacy? = null)

@Composable
fun StoryComposerVideoPreview(
    uploadedPath: String,
    bytes: ByteArray,
    filter: String,
    sticker: String,
    enabled: Boolean,
    owns: () -> Boolean,
    modifier: Modifier = Modifier,
    soundtrack: String? = null,
    soundPreviewAllowed: Boolean = false,
    onSoundPreviewChanged: (Boolean) -> Unit = {},
) {
    val context = androidx.compose.ui.platform.LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    // A guard is used by at most one audible audition; an old callback holds only the old guard.
    var soundGeneration by remember(uploadedPath) { mutableStateOf(Any()) }
    val readyAudio = androidx.compose.runtime.key(uploadedPath, soundGeneration) { rememberStoryAudioPrivacy() }
    val notify by rememberUpdatedState(onSoundPreviewChanged)
    var preview by remember(uploadedPath) { mutableStateOf<DraftVideoPreview?>(null) }
    var failed by remember(uploadedPath) { mutableStateOf(false) }
    val reviewed = DraftVideoSound(filter, sticker, soundtrack?.takeUnless { it == "none" })
    val opening = preview

    fun retire() {
        val ended = preview ?: return
        preview = null
        ended.privacy?.let {
            it.stopPreview()
            soundGeneration = Any()
            notify(false)
        }
    }
    fun current(ticket: DraftVideoPreview): Boolean {
        val audio = ticket.privacy
        return preview === ticket && enabled && owns() && lifecycle.currentState == Lifecycle.State.RESUMED &&
            (ticket.sound == null || (soundPreviewAllowed && ticket.sound == reviewed &&
                audio != null && audio.watching && !audio.videoSilenced))
    }

    DisposableEffect(lifecycle, uploadedPath) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_STOP) retire()
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            retire()
        }
    }
    LaunchedEffect(opening, enabled, soundPreviewAllowed, reviewed, phase, opening?.privacy?.watching, opening?.privacy?.videoSilenced) {
        if (opening != null && preview === opening && !current(opening)) retire()
    }

    Box(modifier, contentAlignment = Alignment.Center) {
        if (opening != null && current(opening)) {
            val sound = opening.sound
            // The real viewer decodes this exact local file; neither preview path creates a publication.
            androidx.compose.runtime.key(uploadedPath, filter, opening) {
                StoryVideoPlayback(
                    identity = uploadedPath, caption = "", music = sound?.soundtrack, sticker = sticker,
                    videoFilter = filter, lifecycle = lifecycle, paused = false, muted = sound == null,
                    showCaption = false, showSoundtrackControl = sound != null, soundtrackAudible = false,
                    audioPrivacy = opening.privacy, draftingSound = sound != null,
                    owns = { current(opening) }, load = {
                        var temporary: java.io.File? = null
                        try {
                            kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
                                val file = java.io.File.createTempFile("story-edit-", ".mp4", context.cacheDir)
                                temporary = file
                                file.writeBytes(bytes)
                                currentCoroutineContext().ensureActive()
                                file.absolutePath
                            }
                        } catch (failure: Exception) {
                            temporary?.delete()
                            throw failure
                        }
                    }, onProgress = { _, _ -> }, onUnavailable = {
                        if (preview === opening) { failed = true; retire() }
                    }, onFinish = { if (preview === opening) retire() },
                )
            }
            TextButton(
                onClick = { if (preview === opening) retire() },
                modifier = Modifier.align(Alignment.BottomCenter)
                    .background(Color.Black.copy(alpha = .72f), RoundedCornerShape(12.dp)),
            ) { Text("Close preview", color = Color.White) }
        } else {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                if (failed) Text("Couldn’t play this preview.", color = Color.White)
                TextButton(onClick = {
                    if (preview == null && enabled && owns() && lifecycle.currentState == Lifecycle.State.RESUMED) {
                        failed = false; preview = DraftVideoPreview(null)
                    }
                }, enabled = enabled) { Text("Play muted preview") }
                if (soundPreviewAllowed) TextButton(onClick = {
                    if (preview == null && enabled && owns() && lifecycle.currentState == Lifecycle.State.RESUMED && readyAudio.watching) {
                        notify(true)
                        readyAudio.allowVideo()
                        failed = false
                        preview = DraftVideoPreview(reviewed, readyAudio)
                    }
                }, enabled = enabled && readyAudio.watching) { Text("Preview with sound") }
            }
        }
    }
}

/** Share the existing lifecycle-, audio-focus- and private-file-aware renderer without
 * creating a Story, recording a view, or publishing anything from an Updates reader. */
@Composable
fun VerifiedLocalVideoStage(identity:String,paused:Boolean,owns:()->Boolean,load:suspend ()->String,onFinish:()->Unit) {
    StoryVideoPlayback(identity=identity,caption="",music=null,sticker=null,videoFilter=null,
        lifecycle=androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle,paused=paused,muted=false,
        showCaption=false,showSoundtrackControl=false,soundtrackAudible=false,owns=owns,load=load,
        onProgress={_,_->},onFinish=onFinish)
}

@Composable
private fun StoryVideoPlayback(
    identity: String,
    caption: String,
    music: String?,
    sticker: String?,
    videoFilter: String?,
    lifecycle: Lifecycle,
    paused: Boolean,
    muted: Boolean,
    showCaption: Boolean,
    showSoundtrackControl: Boolean,
    soundtrackAudible: Boolean,
    audioPrivacy:StoryAudioPrivacy?=null,
    owns: () -> Boolean,
    load: suspend () -> String,
    onProgress: (Float, Boolean) -> Unit,
    touchNavigation: (@Composable () -> Unit)? = null,
    onFirstFrame: (() -> Unit)? = null,
    onUnavailable: (() -> Unit)? = null,
    draftingSound: Boolean = false,
    onFinish: () -> Unit,
) {
    var local by remember(identity) { mutableStateOf<String?>(null) }
    var view by remember(identity) { mutableStateOf<android.widget.VideoView?>(null) }
    var engine by remember(identity) { mutableStateOf<android.media.MediaPlayer?>(null) }
    var texture by remember(identity) { mutableStateOf<FilteredStoryVideoTexture?>(null) }
    // An audible draft uses the same decoder with explicit focus-loss observation, even when unfiltered.
    val filter = videoFilter?.takeIf { it in setOf("warm", "cool", "mono") } ?: "original".takeIf { draftingSound }
    var mixing by remember(identity) { mutableStateOf(false) }
    var aspect by remember(identity) { mutableStateOf<Float?>(null) }
    var prepared by remember(identity) { mutableStateOf(false) }
    var unavailable by remember(identity) { mutableStateOf(false) }
    var surfaceFramePlayer by remember(identity) { mutableStateOf<android.media.MediaPlayer?>(null) }
    var reportedFramePlayer by remember(identity) { mutableStateOf<android.media.MediaPlayer?>(null) }
    val finish by androidx.compose.runtime.rememberUpdatedState(onFinish)
    val report by androidx.compose.runtime.rememberUpdatedState(onProgress)
    val soundPress = remember(identity) { MutableInteractionSource() }
    val holdingSoundControl by soundPress.collectIsPressedAsState()
    val pauseNow by androidx.compose.runtime.rememberUpdatedState(paused || holdingSoundControl)
    val ownsCurrent by androidx.compose.runtime.rememberUpdatedState(owns)
    val reportFirstFrame by androidx.compose.runtime.rememberUpdatedState(onFirstFrame)
    val reportUnavailable by androidx.compose.runtime.rememberUpdatedState(onUnavailable)
    fun failPlayback() {
        if (unavailable) return
        unavailable = true
        surfaceFramePlayer = null
        runCatching { engine?.setVolume(0f, 0f) }
        if (ownsCurrent()) reportUnavailable?.invoke()
    }
    fun hasFrameForCurrentPlayer(): Boolean =
        engine != null && surfaceFramePlayer === engine && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    fun reportVisibleFrame() {
        val active = surfaceFramePlayer ?: return
        if (unavailable || pauseNow || reportedFramePlayer === active || !hasFrameForCurrentPlayer() ||
            !ownsCurrent()) return
        reportedFramePlayer = active
        reportFirstFrame?.invoke()
    }
    fun framePresented(player: android.media.MediaPlayer) {
        if (unavailable || engine !== player || !ownsCurrent() ||
            !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
        surfaceFramePlayer = player
        if (pauseNow) return
        reportVisibleFrame()
        val playing = runCatching { player.isPlaying }.getOrDefault(false)
        val duration = runCatching { player.duration }.getOrDefault(0)
        val position = runCatching { player.currentPosition }.getOrDefault(0)
        if (duration > 0) report((position.toFloat() / duration).coerceIn(0f, 1f), playing)
    }
    val privacy=if(muted)null else audioPrivacy ?: rememberStoryAudioPrivacy()
    var leased by remember(engine,privacy){mutableStateOf(false)}
    val canSound=privacy!=null && privacy.watching && !privacy.videoSilenced && !pauseNow && prepared && !unavailable
    androidx.compose.runtime.DisposableEffect(engine,privacy,canSound){
        val player=engine
        fun hush(){runCatching{player?.setVolume(0f,0f)};leased=false}
        val wanted=player!=null && canSound && ownsCurrent()
        val release=if(wanted)privacy?.claim(::hush) else null
        leased=release!=null
        if(wanted && release==null)privacy?.silence()
        onDispose{hush();release?.invoke()}
    }
    LaunchedEffect(engine,mixing,soundtrackAudible,leased,canSound){
        val volume=if(!leased||!canSound||!ownsCurrent())0f else if(mixing||soundtrackAudible)0.25f else 1f
        runCatching{engine?.setVolume(volume,volume)}
    }
    LaunchedEffect(identity) {
        try {
            val file = load()
            try {
                currentCoroutineContext().ensureActive()
                if (!ownsCurrent()) throw CancellationException("Story account changed")
                local = file
            } catch (cancelled: CancellationException) {
                java.io.File(file).delete()
                throw cancelled
            }
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            failPlayback()
        }
    }
    androidx.compose.runtime.DisposableEffect(identity) {
        onDispose {
            runCatching { view?.stopPlayback() }
            runCatching { texture?.close() }
            local?.let { java.io.File(it).delete() }
        }
    }
    LaunchedEffect(view, texture, prepared, paused, holdingSoundControl, unavailable, lifecycle) {
        val original = view
        val filtered = texture
        if (original == null && filtered == null) return@LaunchedEffect
        fun pauseVideo() { original?.pause(); filtered?.pause() }
        if (!prepared || pauseNow || unavailable) {
            pauseVideo()
            return@LaunchedEffect
        }
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (!ownsCurrent()) return@repeatOnLifecycle
            try {
                if (filtered != null && !filtered.play()) {
                    if (draftingSound && ownsCurrent()) failPlayback()
                    return@repeatOnLifecycle
                }
                original?.start()
                while (isActive) {
                    if (!ownsCurrent() || pauseNow) break
                    val duration = filtered?.durationMs ?: original?.duration ?: 0
                    val position = filtered?.positionMs ?: original?.currentPosition ?: 0
                    val playing = filtered?.isPlayingVideo ?: original?.isPlaying ?: false
                    reportVisibleFrame()
                    if (duration > 0) report((position.toFloat() / duration).coerceIn(0f, 1f), playing && hasFrameForCurrentPlayer())
                    delay(100)
                }
            } finally {
                pauseVideo()
                if (!ownsCurrent()) {
                    runCatching { engine?.setVolume(0f, 0f) }
                    original?.stopPlayback()
                    filtered?.close()
                    local?.let { java.io.File(it).delete() }
                    local = null
                    unavailable = true
                }
            }
        }
    }
    Box(Modifier.fillMaxSize().background(StageBlack), contentAlignment = Alignment.Center) {
        val file = local
        when {
            unavailable -> Text("Video unavailable", color = Color.White)
            file == null -> CircularProgressIndicator(color = Color.White)
            filter != null -> androidx.compose.ui.viewinterop.AndroidView(
                modifier = Modifier.fillMaxSize(),
                factory = { context ->
                    FilteredStoryVideoTexture(context, file, filter, needsAudioFocus=!muted,
                        onPrepared = { media, ratio ->
                            media?.setVolume(0f,0f)
                            if (engine !== media) surfaceFramePlayer = null
                            engine = media
                            prepared = media != null
                            aspect = ratio
                        },
                        onFrame = ::framePresented,
                        onFailure = ::failPlayback,
                        onAudioFocusLost = if (draftingSound && privacy != null) ({
                            // An old decoder's focus callback cannot stop a different, newly reviewed audition.
                            if (!unavailable && ownsCurrent()) privacy.stopPreview()
                        }) else null,
                        onComplete = {
                            if (!unavailable && !pauseNow && ownsCurrent() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                                if (hasFrameForCurrentPlayer()) {
                                    reportVisibleFrame()
                                    report(1f, true)
                                    finish()
                                } else {
                                    failPlayback()
                                }
                            }
                        }).also { texture = it }
                },
            )
            else -> androidx.compose.ui.viewinterop.AndroidView(
                modifier = Modifier.fillMaxSize(),
                factory = { context ->
                    android.widget.VideoView(context).apply {
                        if(muted && android.os.Build.VERSION.SDK_INT>=26)
                            setAudioFocusRequest(android.media.AudioManager.AUDIOFOCUS_NONE)
                        isFocusable = false
                        contentDescription = if (muted) "Video editor preview" else "Video story"
                        setOnPreparedListener { player ->
                            player.setVolume(0f,0f)
                            if (engine !== player) surfaceFramePlayer = null
                            engine = player
                            if (player.videoWidth > 0 && player.videoHeight > 0) {
                                aspect = player.videoWidth.toFloat() / player.videoHeight
                            }
                            prepared = true
                        }
                        setOnInfoListener { player, what, _ ->
                            if (what == android.media.MediaPlayer.MEDIA_INFO_VIDEO_RENDERING_START &&
                                isAttachedToWindow && isShown && width > 0 && height > 0) framePresented(player)
                            false
                        }
                        setOnErrorListener { _, _, _ -> failPlayback(); true }
                        setOnCompletionListener {
                            if (!unavailable && !pauseNow && ownsCurrent() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                                if (hasFrameForCurrentPlayer()) {
                                    reportVisibleFrame()
                                    report(1f, true)
                                    finish()
                                } else {
                                    failPlayback()
                                }
                            }
                        }
                        setVideoPath(file)
                        view = this
                    }
                },
            )
        }
        // Navigation belongs above the decoded picture but below explicit media controls.
        touchNavigation?.invoke()
        if (showSoundtrackControl && prepared && !paused && !unavailable && ownsCurrent() && music != null && music != "none" &&
            (!draftingSound || hasFrameForCurrentPlayer())) {
            Box(Modifier.align(Alignment.BottomStart).padding(start = 20.dp, bottom = if (draftingSound) 50.dp else 106.dp)
                .background(Color.Black.copy(alpha = 0.66f), RoundedCornerShape(20.dp))) {
                StoryMusicPreview(music,mixWithVideo=true,audioPrivacy=privacy,
                    playbackAllowed=if (draftingSound) ({
                        ownsCurrent() && !pauseNow && hasFrameForCurrentPlayer() && texture?.isPlayingVideo == true
                    }) else null,
                    onAudible={mixing=it})
            }
        }
        if(prepared && !unavailable && !paused && privacy!=null && privacy.videoSilenced && ownsCurrent()){
            TextButton(enabled = privacy.watching, interactionSource = soundPress, onClick = {
                if (!paused && !unavailable && prepared && ownsCurrent() && privacy.videoSilenced &&
                    lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) privacy.allowVideo()
            },
                modifier=Modifier.align(Alignment.BottomEnd).padding(end=20.dp,bottom=106.dp)
                    .background(Color.Black.copy(alpha=0.66f),RoundedCornerShape(20.dp))){
                Text("Play video sound",color=Color.White)
            }
        }
        if (prepared && !unavailable) {
            val ratio = aspect
            if (ratio != null && sticker != null) {
                androidx.compose.foundation.layout.BoxWithConstraints(Modifier.fillMaxSize()) {
                    val width = minOf(maxWidth, maxHeight * ratio)
                    val height = width / ratio
                    val diameter = minOf(width, height) * 0.16f
                    Box(Modifier.align(Alignment.Center).size(width, height)) {
                        val alignment = when (app.pulse.protocol.StoryVideoSticker.placement(sticker)) {
                            "top-left" -> androidx.compose.ui.AbsoluteAlignment.TopLeft
                            "center" -> Alignment.Center
                            "bottom-left" -> androidx.compose.ui.AbsoluteAlignment.BottomLeft
                            "bottom-right" -> androidx.compose.ui.AbsoluteAlignment.BottomRight
                            else -> androidx.compose.ui.AbsoluteAlignment.TopRight
                        }
                        VideoStoryStickerArtwork(app.pulse.protocol.StoryVideoSticker.design(sticker),
                            Modifier.align(alignment).padding(diameter * 0.20f).size(diameter))
                    }
                }
            }
        }
        if (showCaption && caption.isNotBlank()) {
            Text(caption, color = Color.White, maxLines = 3,
                modifier = Modifier.align(Alignment.BottomCenter)
                    .padding(horizontal = 24.dp, vertical = 48.dp)
                    .background(Color.Black.copy(alpha = 0.55f), RoundedCornerShape(12.dp))
                    .padding(10.dp))
        }
    }
}
