package app.pulse.ui.media

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.os.SystemClock
import android.util.LruCache
import android.view.View
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.key
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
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
import app.pulse.ui.LocalPulseReducedMotion
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

object EmojiBurstStyle {
    const val Wire = "emoji_burst"
}

enum class ReactionObject(val title: String, val stem: String) {
    Prism(app.pulse.protocol.PulseWave7Logic.REACTION_PRISM, "reaction-prism"),
    Ember(app.pulse.protocol.PulseWave7Logic.REACTION_EMBER, "reaction-ember"),
    Drift(app.pulse.protocol.PulseWave7Logic.REACTION_DRIFT, "reaction-drift");

    companion object {
        fun find(title: String): ReactionObject? = entries.firstOrNull { it.title == title }
    }
}

@Composable
fun ReactionObjectPoster(reaction: ReactionObject, modifier: Modifier) = key(reaction) {
    val context = LocalContext.current
    val image by produceState<Bitmap?>(null, context, reaction) {
        value = withContext(Dispatchers.IO) {
            loadReactionBitmap(context, reaction, false)
        }
    }
    if (image != null) Image(checkNotNull(image).asImageBitmap(), null, modifier)
    else Box(modifier, contentAlignment = Alignment.Center) { Text(reaction.title, fontSize = 11.sp) }
}

/** The active ticket carries no user, room or message data and no view reference. UI thread only.
 * Releasing an old ticket cannot stop a newer tap in another message or window. */
internal object ChatArtworkPlaybackSeat {
    var current by mutableStateOf<Any?>(null)
        private set
    fun acquire(): Any = Any().also { current = it }
    fun release(ticket: Any?) { if (ticket != null && current === ticket) current = null }
}

/** The render is a sculptural object, never the system emoji or a backdrop. */
@Composable
fun AnuxeveEmojiBurst(id: String, content: String, ink: Color) {
    val reaction = ReactionObject.find(content)
    if (reaction == null) {
        Text("Reaction object", fontSize = 13.sp, color = ink)
        return
    }
    val context = LocalContext.current
    val reduced = LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val window = androidx.compose.ui.platform.LocalWindowInfo.current
    val focused = window.isWindowFocused
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var request by remember(id, reaction, reduced, gentle) { mutableStateOf<Any?>(null) }
    var started by remember(id, reaction, reduced, gentle) { mutableStateOf<Any?>(null) }
    fun stop() { ChatArtworkPlaybackSeat.release(request); request = null; started = null }
    val playing = request?.takeIf { it === ChatArtworkPlaybackSeat.current && active && focused && !reduced }
    LaunchedEffect(request, playing) { if (request != null && playing == null) stop() }
    DisposableEffect(lifecycle, id, reaction, reduced, gentle) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!active) stop()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); ChatArtworkPlaybackSeat.release(request) }
    }
    val atlas by produceState<Pair<Any, Bitmap>?>(null, context, id, reaction, playing, gentle) {
        value = null
        val wanted = playing
        if (wanted != null && !gentle) {
            val image = withContext(Dispatchers.IO) {
                atlasDecode.withLock { loadReactionBitmap(context, reaction, true) }
            }
            if (ChatArtworkPlaybackSeat.current === wanted && request === wanted && window.isWindowFocused &&
                lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                if (image == null) stop() else value = wanted to image
            }
        }
    }
    val mayPlay = !reduced && active && focused
    val ready = atlas?.takeIf { !gentle && playing != null && it.first === playing }
    val label = if (playing == null) "Play ${reaction.title} reaction" else "Stop ${reaction.title} reaction"
    Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Box(Modifier.size(120.dp).then(if (mayPlay) Modifier.clickable(role = Role.Button, onClickLabel = label) {
            if (playing != null) stop() else if (window.isWindowFocused && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                started = null; request = ChatArtworkPlaybackSeat.acquire()
            }
        } else Modifier).semantics { contentDescription = if (mayPlay) label else reaction.title + " reaction" },
            contentAlignment = Alignment.Center) {
            if (gentle && playing != null) key(id, reaction, playing) {
                // Same sculpture and silhouette. Only the exposure settles; no orbit, flashes or atlas.
                val exposure = remember { Animatable(.82f) }
                LaunchedEffect(playing) {
                    exposure.animateTo(1f, tween(durationMillis = 420))
                    if (request === playing && ChatArtworkPlaybackSeat.current === playing) stop()
                }
                ReactionObjectPoster(reaction, Modifier.matchParentSize().alpha(exposure.value))
            } else if (ready == null || started !== ready.first) ReactionObjectPoster(reaction, Modifier.matchParentSize())
            if (ready != null) key(id, reaction, ready.first) {
                AndroidView(
                    factory = { host -> ReactionAtlasView(host, ready.second,
                        { if (ChatArtworkPlaybackSeat.current === ready.first && request === ready.first) started = ready.first },
                        { if (request === ready.first) stop() }) },
                    modifier = Modifier.matchParentSize(),
                    onRelease = { view -> view.release() },
                    update = {},
                )
            }
        }
        Text(reaction.title.uppercase(java.util.Locale.ROOT), color = ink, fontSize = 10.sp,
            letterSpacing = 1.6.sp, fontWeight = FontWeight.SemiBold)
    }
}

private const val Tile = 160
private const val Columns = 12
private const val Rows = 6
private const val FramesPerSecond = 60
private val posters = LruCache<ReactionObject, Bitmap>(ReactionObject.entries.size)
private val atlasDecode = Mutex()
private val atlases = LruCache<ReactionObject, Bitmap>(1)

private fun loadReactionBitmap(context: Context, reaction: ReactionObject, animated: Boolean): Bitmap? {
    val cache = if (animated) atlases else posters
    cache.get(reaction)?.let { return it }
    val name = reaction.stem + if (animated) ".png" else "-still.png"
    val width = Tile * (if (animated) Columns else 1)
    val height = Tile * (if (animated) Rows else 1)
    return runCatching { context.assets.open(name).use { BitmapFactory.decodeStream(it) } }.getOrNull()
        ?.takeIf { it.width == width && it.height == height }?.also { cache.put(reaction, it) }
}

private class ReactionAtlasView(
    context: Context, atlas: Bitmap, private val begin: () -> Unit, private val finish: () -> Unit,
) : View(context) {
    private val paint = Paint(Paint.FILTER_BITMAP_FLAG)
    private val src = Rect()
    private val dst = RectF()
    private var bitmap: Bitmap? = atlas
    private var started = 0L
    private var released = false
    private var finished = false

    init { importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS }

    override fun onDraw(canvas: Canvas) {
        val atlas = bitmap ?: return
        if (!isShown || windowVisibility != VISIBLE || width == 0 || height == 0 || finished) return
        val now = SystemClock.uptimeMillis()
        if (started == 0L) {
            started = now
            post { if (!released) begin() }
        }
        val index = ((now - started) * FramesPerSecond / 1000L).coerceAtMost((Columns * Rows - 1).toLong()).toInt()
        val left = (index % Columns) * Tile
        val top = (index / Columns) * Tile
        src.set(left, top, left + Tile, top + Tile)
        val side = minOf(width, height).toFloat()
        val x = (width - side) / 2f
        val y = (height - side) / 2f
        dst.set(x, y, x + side, y + side)
        canvas.drawBitmap(atlas, src, dst, paint)
        if (now - started >= Columns * Rows * 1000 / FramesPerSecond) {
            finished = true
            post { if (!released) finish() }
        } else postInvalidateOnAnimation()
    }

    fun release() { released = true; bitmap = null }
}
