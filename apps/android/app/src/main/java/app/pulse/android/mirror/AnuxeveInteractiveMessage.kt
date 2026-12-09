package app.pulse.android.mirror

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Rect
import android.graphics.RectF
import android.os.SystemClock
import android.view.View
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.media.EmojiBurstStyle

import app.pulse.ui.media.ExplosiveLetters
import app.pulse.ui.media.MagicGestureMessage
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.model.Message
import app.pulse.protocol.EffectPayloadDto
import kotlinx.serialization.json.Json

/** Visual-only reveal; the message still uses ordinary text transport. */
@Composable
internal fun AnuxeveInteractiveMessage(id:String,content:String,magic:Boolean,color:Color,mine:Boolean){
    if (magic) {
        MagicGestureMessage(id, content, color)
    } else {
        ExplosiveLetters(id, content, mine, color)
    }
}

internal fun interactiveMessageEffect(message: Message): String? {
    if (message.kind != Message.Kind.TEXT || message.isDeleted || message.viewOnce ||
        (message.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true)) return null
    val raw = message.payload ?: return null
    return runCatching { Json.decodeFromString(EffectPayloadDto.serializer(), raw).effect }
        .getOrNull()?.takeIf { it == "magic" || it == "explosive" || it == EmojiBurstStyle.Wire || it == MirrorMessageEffect.WHISPERLINE.wire }
}

private const val WhisperWidth = 180
private const val WhisperHeight = 36
private const val WhisperColumns = 8
private const val WhisperRows = 4
private const val WhisperFrames = WhisperColumns * WhisperRows
private const val WhisperDurationMs = 1_040L

private fun whisperBitmap(context: android.content.Context, atlas: Boolean): Bitmap? {
    val file = if (atlas) "whisperline-nacre.webp" else "whisperline-nacre-still.webp"
    val width = WhisperWidth * if (atlas) WhisperColumns else 1
    val height = WhisperHeight * if (atlas) WhisperRows else 1
    return runCatching { context.assets.open(file).use { BitmapFactory.decodeStream(it) } }
        .getOrNull()?.takeIf { it.width == width && it.height == height }
}

/** A private note stays readable. The rendered line is decorative, local and never auto-plays. */
@Composable
internal fun AnuxeveWhisperline(id: String, content: String, ink: Color) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val reduced = LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var cue by remember(id, content, reduced, gentle) { mutableStateOf<Long?>(null) }
    var sequence by remember { mutableStateOf(0L) }
    val poster by produceState<Bitmap?>(null, context) {
        value = withContext(Dispatchers.IO) { whisperBitmap(context, false) }
    }
    val atlas by produceState<Pair<Long, Bitmap>?>(null, context, id, content, cue, active, reduced, gentle) {
        value = null
        val requested = cue
        if (requested != null && active && !reduced) {
            val bitmap = withContext(Dispatchers.IO) { whisperBitmap(context, true) }
            if (cue == requested) {
                if (bitmap == null) cue = null else value = requested to bitmap
            }
        }
    }
    // A preference change replaces the remembered cue. Bind the observer to
    // that same generation so backgrounding cancels the currently playing note.
    DisposableEffect(lifecycle, id, content, reduced, gentle) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!active) cue = null
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    val shape = RoundedCornerShape(12.dp)
    Column(verticalArrangement = Arrangement.spacedBy(5.dp),
        modifier = Modifier.background(ink.copy(alpha = .045f), shape)
            .border(1.dp, ink.copy(alpha = .24f), shape).padding(horizontal = 12.dp, vertical = 8.dp)) {
        Text("WHISPERLINE", color = ink, fontSize = 10.sp, letterSpacing = 1.7.sp, fontWeight = FontWeight.SemiBold)
        SelectionContainer { Text(content, color = ink, fontSize = 15.sp, lineHeight = 22.sp) }
        if (poster != null) {
            val mayPlay = !reduced && active
            val strip = Modifier.width(112.dp).heightIn(min = if (mayPlay) 48.dp else 20.dp)
            Box(strip.then(if (mayPlay) Modifier.clickable(role = Role.Button,
                onClickLabel = if (cue == null) "Play Whisperline artwork" else "Stop Whisperline artwork") {
                cue = if (cue == null) { sequence += 1; sequence } else null
            }.semantics { contentDescription = if (cue == null) "Whisperline artwork" else "Stop Whisperline artwork" } else Modifier),
                contentAlignment = Alignment.CenterStart) {
                val ready = atlas
                if (mayPlay && ready != null && ready.first == cue) {
                    key(ready.first, id, content) {
                        AndroidView(
                            factory = { host -> WhisperAtlasView(host, ready.second, gentle) {
                                if (cue == ready.first) cue = null
                            } },
                            modifier = Modifier.width(112.dp).height(23.dp),
                            onRelease = { it.release() },
                            update = {},
                        )
                    }
                } else {
                    Image(requireNotNull(poster).asImageBitmap(), null, Modifier.width(112.dp).height(23.dp))
                }
            }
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
    init { importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS }

    override fun onDraw(canvas: android.graphics.Canvas) {
        val art = bitmap ?: return
        if (!isShown || windowVisibility != VISIBLE || width <= 0 || height <= 0 || finished) return
        val now = SystemClock.uptimeMillis()
        if (start == 0L) start = now
        val duration = if (gentle) 820L else WhisperDurationMs
        val elapsed = now - start
        val frame = (elapsed * WhisperFrames / duration).coerceIn(0L, WhisperFrames - 1L).toInt()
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
        if (elapsed >= duration) {
            finished = true
            post { if (bitmap != null) finish() }
        } else postInvalidateOnAnimation()
    }

    fun release() { bitmap = null }
}
