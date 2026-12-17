package app.pulse.ui.media

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Rect
import android.graphics.RectF
import android.os.SystemClock
import android.view.View
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.LocalPulseReducedMotion
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

private const val WhisperWidth = 180
private const val WhisperHeight = 36
private const val WhisperColumns = 8
private const val WhisperRows = 4
private const val WhisperFrames = WhisperColumns * WhisperRows
private const val WhisperDurationMs = 1_040L

private val whisperInk = arrayOfNulls<Bitmap>(2)
@Synchronized private fun whisperBitmap(context: android.content.Context, atlas: Boolean): Bitmap? {
    val index = if (atlas) 1 else 0
    whisperInk[index]?.let { return it }
    val file = if (atlas) "whisperline-nacre.webp" else "whisperline-nacre-still.webp"
    val width = WhisperWidth * if (atlas) WhisperColumns else 1
    val height = WhisperHeight * if (atlas) WhisperRows else 1
    return runCatching { context.assets.open(file).use { BitmapFactory.decodeStream(it) } }
        .getOrNull()?.takeIf { it.width == width && it.height == height }?.also { whisperInk[index] = it }
}

/** A private note stays readable. The rendered line is decorative, local and never auto-plays. */
@Composable
fun AnuxeveWhisperline(
    id: String, content: String, ink: Color, mine: Boolean, expiresAtMs: Long?,
    recipientReaderAllowed: (() -> Boolean)? = null,
) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val reduced = LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val highContrast = app.pulse.ui.LocalPulseHighContrast.current
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    val window = LocalWindowInfo.current
    val focused = window.isWindowFocused
    var expired by remember(id, expiresAtMs) { mutableStateOf(false) }
    fun inTime() = !expired && (expiresAtMs == null || System.currentTimeMillis() < expiresAtMs)
    val currentRecipientReader by rememberUpdatedState(recipientReaderAllowed)
    fun readerCurrent() = currentRecipientReader?.invoke() != false
    val visible = active && focused && inTime() && readerCurrent()
    // Retire old input callbacks and cues even when this same row and the
    // same Android window become visible again after an in-app cover.
    val scopedRecipient = recipientReaderAllowed != null
    val readerVisit = remember(id, content, expiresAtMs, scopedRecipient, visible, lifecycle, reduced, gentle) {
        if (scopedRecipient) java.util.concurrent.atomic.AtomicBoolean(visible) else null
    }
    fun canUseReaderNow() = readerVisit?.get() != false && readerCurrent() &&
        window.isWindowFocused && inTime() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    var cue by remember(id, content, reduced, gentle, readerVisit) { mutableStateOf<Any?>(null) }
    var tracePoint by remember(id, content, reduced, gentle, readerVisit) { mutableStateOf<Float?>(null) }
    fun stop() {
        ChatArtworkPlaybackSeat.release(cue)
        cue = null
        tracePoint = null
    }
    val owns = cue != null && cue === ChatArtworkPlaybackSeat.current
    val poster by produceState<Bitmap?>(null, context) {
        value = withContext(Dispatchers.IO) { whisperBitmap(context, false) }
    }
    val atlas by produceState<Pair<Any, Bitmap>?>(null, context, id, content, cue, owns, visible, reduced, gentle) {
        value = null
        val requested = cue
        if (requested != null && owns && visible && !reduced) {
            val bitmap = withContext(Dispatchers.IO) { whisperBitmap(context, true) }
            if (cue === requested && ChatArtworkPlaybackSeat.current === requested) {
                if (bitmap == null || !canUseReaderNow()) stop() else value = requested to bitmap
            }
        }
    }
    LaunchedEffect(owns, visible) { if ((!owns || !visible) && cue != null) stop() }
    LaunchedEffect(id, expiresAtMs, active, focused, readerVisit) {
        val deadline = expiresAtMs ?: return@LaunchedEffect
        if (!active || !focused) return@LaunchedEffect
        while (true) {
            val remaining = deadline - System.currentTimeMillis()
            if (remaining <= 0) { expired = true; stop(); break }
            delay(remaining.coerceAtMost(60_000L))
        }
    }
    DisposableEffect(lifecycle, id, content, reduced, gentle, readerVisit) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!active) stop()
        }
        lifecycle.addObserver(observer)
        onDispose {
            readerVisit?.set(false)
            lifecycle.removeObserver(observer)
            ChatArtworkPlaybackSeat.release(cue)
        }
    }
    val shape = RoundedCornerShape(12.dp)
    Column(verticalArrangement = Arrangement.spacedBy(5.dp),
        modifier = Modifier.background(ink.copy(alpha = .045f), shape)
            .border(1.dp, ink.copy(alpha = .24f), shape).padding(horizontal = 12.dp, vertical = 8.dp)) {
        Text("WHISPERLINE", color = ink, fontSize = 10.sp, letterSpacing = 1.7.sp, fontWeight = FontWeight.SemiBold)
        if (!visible) {
            Text(if (inTime()) "Private chat note" else "Private note unavailable", color = ink, fontSize = 12.sp)
            return@Column
        }
        Text(if (mine) "Private note you sent" else "Private note for this chat", color = ink, fontSize = 11.sp)
        SelectionContainer { Text(content, color = ink, fontSize = 15.sp, lineHeight = 22.sp) }
        if (poster != null) {
            val mayPlay = !reduced
            val strip = Modifier.width(112.dp).heightIn(min = if (mayPlay) 48.dp else 20.dp)
            val trace = if (!mayPlay || gentle) Modifier else Modifier.pointerInput(id, content, expiresAtMs, lifecycle, readerVisit) {
                var touch: Any? = null
                fun sample(x: Float) {
                    if (touch != null && touch === cue && touch === ChatArtworkPlaybackSeat.current &&
                        canUseReaderNow()) {
                        tracePoint = (x / size.width.coerceAtLeast(1)).coerceIn(0f, 1f)
                    }
                }
                fun lift() {
                    if (touch != null && touch === cue) stop()
                    touch = null
                }
                try {
                    detectHorizontalDragGestures(
                        onDragStart = { at ->
                            if (canUseReaderNow()) {
                                touch = ChatArtworkPlaybackSeat.acquire(); cue = touch; sample(at.x)
                            }
                        }, onDragEnd = { lift() }, onDragCancel = { lift() },
                    ) { change, _ -> if (touch != null) { change.consume(); sample(change.position.x) } }
                } finally { lift() }
            }
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                Box(strip.then(trace).then(if (mayPlay) Modifier.clickable(role = Role.Button,
                    onClickLabel = if (cue == null) "Play Whisperline artwork" else "Stop Whisperline artwork") {
                    if (canUseReaderNow()) {
                        if (owns) stop() else {
                            tracePoint = null; cue = ChatArtworkPlaybackSeat.acquire()
                        }
                    }
                }.semantics { contentDescription = if (owns) "Stop Whisperline artwork" else if (gentle) "Whisperline artwork" else "Whisperline artwork: play or trace" } else Modifier),
                    contentAlignment = Alignment.CenterStart) {
                    val ready = atlas
                    if (mayPlay && owns && ready != null && ready.first === cue) {
                        key(ready.first, id, content) {
                            AndroidView(
                                factory = { host -> WhisperAtlasView(host, ready.second, gentle) {
                                    if (cue === ready.first) stop()
                                } },
                                modifier = Modifier.width(112.dp).height(23.dp),
                                onRelease = { it.release() },
                                update = { view -> view.seek(tracePoint?.let { (it * (WhisperFrames - 1)).toInt() }) },
                            )
                        }
                    } else {
                        Image(requireNotNull(poster).asImageBitmap(), null, Modifier.width(112.dp).height(23.dp))
                    }
                    val position = if (owns && mayPlay && !gentle) tracePoint else null
                    if (position != null) Canvas(Modifier.matchParentSize()) {
                        val x = size.width * position
                        val y = size.height * .78f
                        val nib = if (highContrast) 2.2.dp.toPx() else 1.55.dp.toPx()
                        val from = (x - 9.dp.toPx()).coerceAtLeast(0f)
                        drawLine(ink.copy(alpha = if (highContrast) 1f else .51f),
                            Offset(from,y + 1.dp.toPx()), Offset(x,y), 1.dp.toPx(), StrokeCap.Round)
                        drawCircle(ink, nib, Offset(x,y))
                    }
                }
            }
            if (mayPlay && !gentle) Text("Tap to play · Slide to trace", color = ink, fontSize = 11.sp)
        }
    }
}

private class WhisperAtlasView(
    host: android.content.Context, atlas: Bitmap, private val gentle: Boolean, private val finish: () -> Unit,
) : View(host) {
    private val paint = android.graphics.Paint(android.graphics.Paint.FILTER_BITMAP_FLAG)
    private val src = Rect()
    private val dst = RectF()
    private var bitmap: Bitmap? = atlas
    private var start = 0L
    private var finished = false
    private var scrub: Int? = null
    fun seek(index: Int?) {
        if (scrub != index) { scrub = index; invalidate() }
    }
    init { importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS }

    override fun onDraw(canvas: android.graphics.Canvas) {
        val art = bitmap ?: return
        if (!isShown || !hasWindowFocus() || windowVisibility != VISIBLE || width <= 0 || height <= 0 || finished) return
        val now = SystemClock.uptimeMillis()
        if (start == 0L) start = now
        val duration = if (gentle) 820L else WhisperDurationMs
        val elapsed = now - start
        val frame = scrub ?: (elapsed * WhisperFrames / duration).coerceIn(0L, WhisperFrames - 1L).toInt()
        val left = frame % WhisperColumns * WhisperWidth
        val top = frame / WhisperColumns * WhisperHeight
        src.set(left, top, left + WhisperWidth, top + WhisperHeight)
        val scale = minOf(width / WhisperWidth.toFloat(), height / WhisperHeight.toFloat())
        val w = WhisperWidth * scale
        val h = WhisperHeight * scale
        val x = (width - w) / 2
        val y = (height - h) / 2
        dst.set(x, y, x + w, y + h)
        canvas.drawBitmap(art, src, dst, paint)
        if (scrub != null) return // A held finger is still; no clock or recurring draw request.
        if (elapsed >= duration) {
            finished = true
            post { if (bitmap != null) finish() }
        } else postInvalidateOnAnimation()
    }

    fun release() { bitmap = null }
}
