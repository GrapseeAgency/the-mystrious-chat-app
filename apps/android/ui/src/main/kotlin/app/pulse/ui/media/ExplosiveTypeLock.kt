package app.pulse.ui.media

import android.content.Context
import android.graphics.BitmapFactory
import android.os.SystemClock
import androidx.compose.foundation.Canvas
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlin.math.roundToInt

/** Offline printer's chase + independent moving quoin. No note characters, events or identities in the art. */
private object TypeLockPlates {
    const val width = 144
    const val height = 120
    private val cache = HashMap<String, ImageBitmap>(3)

    @Synchronized fun read(context: Context, name: String, atlas: Boolean = false): ImageBitmap? {
        cache[name]?.let { return it }
        val image = runCatching { context.assets.open("explosive-lock-$name.png").use { BitmapFactory.decodeStream(it) } }
            .getOrNull()?.takeIf { it.width == width * (if (atlas) 6 else 1) &&
                it.height == height * (if (atlas) 2 else 1) }?.asImageBitmap()
        if (image != null) cache[name] = image
        return image
    }
}

@Composable
internal fun ExplosiveTypeLock(strokeAt: Long?, mayMove: Boolean, modifier: Modifier) {
    val context = LocalContext.current.applicationContext
    val fixed by produceState<Pair<ImageBitmap, ImageBitmap>?>(null, context) {
        value = withContext(Dispatchers.IO) {
            val base = TypeLockPlates.read(context, "base")
            val rest = TypeLockPlates.read(context, "rest")
            if (base != null && rest != null) base to rest else null
        }
    }
    val sweep by produceState<ImageBitmap?>(null, context, mayMove) {
        value = if (mayMove) withContext(Dispatchers.IO) { TypeLockPlates.read(context, "stroke", true) } else null
    }
    val ready = sweep
    var index by remember(strokeAt, mayMove, ready) { mutableIntStateOf(-1) }
    LaunchedEffect(strokeAt, mayMove, ready) {
        val stamp = strokeAt ?: return@LaunchedEffect
        if (!mayMove || ready == null) return@LaunchedEffect
        while (true) {
            val age = SystemClock.elapsedRealtime() - stamp
            if (age !in 0L until 360L) { index = -1; break }
            index = (age / 30L).toInt()
            withFrameNanos { }
        }
    }
    Canvas(modifier) {
        val plates = fixed ?: return@Canvas
        val width = minOf(size.width, size.height * TypeLockPlates.width / TypeLockPlates.height)
        val dst = IntSize(width.roundToInt(), (width * TypeLockPlates.height / TypeLockPlates.width).roundToInt())
        if (dst.width <= 0 || dst.height <= 0) return@Canvas
        val dstAt = IntOffset(((size.width - dst.width) / 2).roundToInt(), ((size.height - dst.height) / 2).roundToInt())
        val tile = IntSize(TypeLockPlates.width, TypeLockPlates.height)
        drawImage(plates.first, srcSize = tile, dstOffset = dstAt, dstSize = dst, filterQuality = FilterQuality.Medium)
        val n = index
        val animated = mayMove && ready != null && n in 0..11
        drawImage(if (animated) checkNotNull(ready) else plates.second,
            srcOffset = if (animated) IntOffset(n % 6 * tile.width, n / 6 * tile.height) else IntOffset.Zero,
            srcSize = tile, dstOffset = dstAt, dstSize = dst, filterQuality = FilterQuality.Medium)
    }
}
