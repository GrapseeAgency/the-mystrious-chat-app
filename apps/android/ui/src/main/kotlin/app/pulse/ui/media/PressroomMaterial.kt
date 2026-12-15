package app.pulse.ui.media

import android.content.res.AssetManager
import android.graphics.BitmapFactory
import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlin.math.floor
import kotlin.math.roundToInt

private const val PRESSROOM_TILE = 128
private const val PRESSROOM_COLUMNS = 8
private const val PRESSROOM_CELLS = 32

/** Shared transparent material atlas. The cell number comes from a real local input or
 * confirmed presentation state; this renderer owns no timebase and never sees chat data. */
private object PressroomAtlas {
    @Volatile var poster: ImageBitmap? = null
        private set
    private var didRead = false

    @Synchronized fun read(assets: AssetManager): ImageBitmap? {
        if (didRead) return poster
        didRead = true
        poster = runCatching {
            assets.open("anuxeve-pressroom-atlas.png").use { BitmapFactory.decodeStream(it) }
                ?.takeIf { it.width == 1024 && it.height == 512 }
                ?.asImageBitmap()
        }.getOrNull()
        return poster
    }
}

object PressroomCells {
    fun iris(progress: Float) = progress.coerceIn(0f, 1f) * 18f
    const val TypeRest = 19
    const val TypeLeft = 20
    const val TypeRight = 21
    const val Petal = 22
    const val Current = 23
    const val Facet = 24
    fun masque(avatar: String): Int? = when (avatar) {
        "hare" -> 25; "heron" -> 26; "moth" -> 27; "fox" -> 28; else -> null
    }
    fun inkSeal(progress: Float) = 29f + progress.coerceIn(0f, 1f) * 2f
}

@Composable
fun PressroomMaterial(
    cell: Float,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    light: Float = 1f,
    fallback: @Composable () -> Unit = {},
) {
    if (!enabled || !cell.isFinite()) { fallback(); return }
    val assets = LocalContext.current.applicationContext.assets
    val atlas by produceState(PressroomAtlas.poster, assets) {
        value = withContext(Dispatchers.IO) { PressroomAtlas.read(assets) }
    }
    val art = atlas
    if (art == null) { fallback(); return }
    Canvas(modifier) {
        val span = size.minDimension.roundToInt()
        if (span <= 0) return@Canvas
        val scale = IntSize(span, span)
        val destination = IntOffset(((size.width - span) / 2).roundToInt(), ((size.height - span) / 2).roundToInt())
        val fraction = cell.coerceIn(0f, PRESSROOM_CELLS - 1f)
        val left = floor(fraction).toInt()
        val right = (left + 1).coerceAtMost(PRESSROOM_CELLS - 1)
        fun deposit(slot: Int, alpha: Float) {
            drawImage(art, srcOffset = IntOffset(slot % PRESSROOM_COLUMNS * PRESSROOM_TILE, slot / PRESSROOM_COLUMNS * PRESSROOM_TILE),
                srcSize = IntSize(PRESSROOM_TILE, PRESSROOM_TILE), dstOffset = destination, dstSize = scale,
                alpha = alpha.coerceIn(0f, 1f), filterQuality = FilterQuality.Medium)
        }
        deposit(left, light)
        if (right != left && fraction > left) deposit(right, (fraction - left) * light)
    }
}
