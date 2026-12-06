package app.pulse.ui.media

import android.content.Context
import android.graphics.Canvas
import android.graphics.Movie
import android.os.SystemClock
import android.view.View
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.core.media.AnuxeveGif
import app.pulse.ui.LocalPulseReducedMotion
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import kotlinx.coroutines.sync.Mutex

// Never retain multiple fully decoded animated compositions in a chat river.
private val gifPlayback = Mutex()

/** No autoplay, external viewer, persistent cache, or advance after leaving this view. */
@Suppress("DEPRECATION")
@Composable
fun GifPreview(key: String, loadBytes: suspend () -> ByteArray, remote: Boolean = false,
               confirmDisplay: (suspend (Int, String) -> Long)? = null) {
    val reduced = LocalPulseReducedMotion.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val loader by rememberUpdatedState(loadBytes)
    val confirm by rememberUpdatedState(confirmDisplay)
    val phase by lifecycle.currentStateFlow.collectAsState()
    val foreground = phase.isAtLeast(Lifecycle.State.RESUMED)
    var displayUntil by remember(key) { mutableLongStateOf(0L) }
    var request by remember(key) { mutableIntStateOf(0) }
    var wantsPlay by remember(key) { mutableStateOf(false) }
    var movie by remember(key) { mutableStateOf<Movie?>(null) }
    var poster by remember(key) { mutableStateOf<android.graphics.Bitmap?>(null) }
    var busy by remember(key) { mutableStateOf(false) }
    var failed by remember(key) { mutableStateOf(false) }
    var otherPlaying by remember(key) { mutableStateOf(false) }
    LaunchedEffect(key, lifecycle) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            try { kotlinx.coroutines.awaitCancellation() }
            finally {
                if (remote) { poster = null; displayUntil = 0L }
                request = 0; wantsPlay = false; movie = null
            }
        }
    }
    LaunchedEffect(key, displayUntil) {
        val end = displayUntil
        if (end <= 0L) return@LaunchedEffect
        delay((end - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (displayUntil == end) { poster = null; movie = null; displayUntil = 0L }
    }
    LaunchedEffect(key, request, reduced) {
        if (remote && request == 0) return@LaunchedEffect
        if (!lifecycle.currentState.isAtLeast(if (remote) Lifecycle.State.RESUMED else Lifecycle.State.STARTED)) return@LaunchedEffect
        val animate = wantsPlay && !reduced
        busy = true; failed = false; movie = null; otherPlaying = false
        val lease = animate && gifPlayback.tryLock()
        if (animate && !lease) { busy = false; otherPlaying = true; return@LaunchedEffect }
        try {
            val media = withContext(Dispatchers.IO) {
                val bytes = loader()
                val bitmap = checkNotNull(AnuxeveGif.poster(bytes)) { "GIF unavailable." }
                val decoded = if (animate) Movie.decodeByteArray(bytes, 0, bytes.size) else null
                val receipt = if (remote) bytes.size to java.security.MessageDigest.getInstance("SHA-256").digest(bytes)
                    .joinToString("") { "%02x".format(it) } else null
                Triple(bitmap, decoded, receipt)
            }
            if (remote) {
                if (!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@LaunchedEffect
                val (length, digest) = checkNotNull(media.third)
                val end = checkNotNull(confirm).invoke(length, digest)
                if (!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@LaunchedEffect
                check(end > SystemClock.elapsedRealtime())
                displayUntil = end
            }
            poster = media.first
            if (animate && media.second != null && media.second!!.duration() > 0) {
                busy = false
                movie = media.second
                val duration = media.second!!.duration().coerceAtMost(12_000).toLong()
                delay(if (remote) minOf(duration, (displayUntil - SystemClock.elapsedRealtime()).coerceAtLeast(0L)) else duration)
            }
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            poster = null; displayUntil = 0L; failed = true
        } finally {
            if (lease) gifPlayback.unlock()
            movie = null; busy = false
        }
    }
    Column {
        val visible = !remote || (foreground && SystemClock.elapsedRealtime() < displayUntil)
        val playing = movie.takeIf { visible }
        val still = poster.takeIf { visible }
        if (playing != null && !reduced) {
            AndroidView(
                factory = { context -> BoundedGifView(context) },
                update = { it.setMovie(playing, if (remote) displayUntil else Long.MAX_VALUE) },
                modifier = Modifier.width(240.dp).height(160.dp),
            )
        } else if (still != null) {
            Image(still.asImageBitmap(), "GIF still preview", Modifier.width(240.dp).heightIn(max = 160.dp),
                contentScale = ContentScale.Fit)
        }
        when {
            playing != null -> TextButton(onClick = { wantsPlay = false; request = if (remote) 0 else request + 1 }) { Text("Stop GIF") }
            busy -> Text("Loading GIF…")
            failed -> TextButton(onClick = { wantsPlay = !reduced; request++ }) { Text("Retry GIF") }
            otherPlaying && !reduced -> TextButton(onClick = { wantsPlay = true; request++ }) { Text("Another GIF is playing · Retry") }
            reduced && still == null && remote -> TextButton(onClick = { wantsPlay = false; request++ }) { Text("Show GIF still") }
            !reduced -> TextButton(onClick = { wantsPlay = true; request++ }) { Text("Play GIF") }
        }
    }
}

/** Movie is the platform's compositing decoder, including on API 21–27. */
@Suppress("DEPRECATION")
private class BoundedGifView(context: Context) : View(context) {
    private var movie: Movie? = null
    private var start = 0L
    private var until = Long.MAX_VALUE
    init { setLayerType(LAYER_TYPE_SOFTWARE, null); contentDescription = "GIF playing" }

    fun setMovie(value: Movie, deadline: Long) {
        until = deadline
        if (movie !== value) { movie = value; start = SystemClock.uptimeMillis(); invalidate() }
    }

    override fun onDraw(canvas: Canvas) {
        if (SystemClock.elapsedRealtime() >= until) return
        val current = movie ?: return
        if (current.width() <= 0 || current.height() <= 0) return
        val end = current.duration().coerceIn(1, 12_000) - 1
        val at = (SystemClock.uptimeMillis() - start).coerceIn(0L, end.toLong()).toInt()
        val scale = minOf(width.toFloat() / current.width(), height.toFloat() / current.height())
        current.setTime(at)
        val save = canvas.save()
        canvas.translate((width - current.width() * scale) / 2f, (height - current.height() * scale) / 2f)
        canvas.scale(scale, scale)
        current.draw(canvas, 0f, 0f)
        canvas.restoreToCount(save)
        if (at < end) postInvalidateOnAnimation()
    }
}
