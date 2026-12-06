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
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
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
import kotlinx.coroutines.withContext

object EmojiBurstStyle {
    const val Wire = "emoji_burst"
}

enum class ReactionObject(val title: String, val stem: String) {
    Prism("Prism", "reaction-prism"),
    Ember("Ember", "reaction-ember"),
    Drift("Drift", "reaction-drift");

    companion object {
        fun find(title: String): ReactionObject? = entries.firstOrNull { it.title == title }
    }
}

@Composable
fun ReactionObjectPoster(reaction: ReactionObject, modifier: Modifier) {
    val context = LocalContext.current
    val image by produceState<Bitmap?>(null, context, reaction) {
        value = withContext(Dispatchers.IO) {
            loadReactionBitmap(context, reaction, false)
        }
    }
    if (image != null) Image(checkNotNull(image).asImageBitmap(), null, modifier)
    else Box(modifier, contentAlignment = Alignment.Center) { Text(reaction.title, fontSize = 11.sp) }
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
    val reduced = LocalPulseReducedMotion.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var playing by remember(id, reaction, reduced) { mutableStateOf(false) }
    var started by remember(id, reaction, reduced) { mutableStateOf(false) }
    DisposableEffect(lifecycle, id, reaction, reduced) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!active) { playing = false; started = false }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    val atlas by produceState<Bitmap?>(null, reaction, playing, reduced, active) {
        value = null
        if (playing && !reduced && active) {
            value = withContext(Dispatchers.IO) { loadReactionBitmap(context, reaction, true) }
            if (value == null) playing = false
        }
    }
    Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(4.dp)) {
    Box(Modifier.size(120.dp).clickable(
        enabled = !reduced && active, role = Role.Button, onClickLabel = "Play ${reaction.title} reaction"
    ) { if (!playing) playing = true }.semantics { contentDescription = reaction.title + " reaction" },
        contentAlignment = Alignment.Center) {
        if (!started || !playing || reduced || !active) ReactionObjectPoster(reaction, Modifier.matchParentSize())
        if (playing && !reduced && active) atlas?.let {
            val begin by rememberUpdatedState { started = true }
            val finish by rememberUpdatedState { started = false; playing = false }
            AndroidView(
                factory = { host -> ReactionAtlasView(host, it, { begin() }, { finish() }) },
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
