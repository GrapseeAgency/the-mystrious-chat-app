package app.pulse.feature.stories

import android.graphics.BitmapFactory
import android.util.Base64
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.awaitTouchSlopOrCancellation
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.drag
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.AbsoluteAlignment
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlin.math.roundToInt
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext

/** Normalized coordinates inside the usable photo, not the surrounding screen or letterbox. */
data class StickerPlacement(val x: Float = 1f, val y: Float = 1f, val size: Float = .09f) {
    internal fun project(width: Float, height: Float): StoryStampPosition {
        val radius = minOf(width, height) * size.coerceIn(.04f, .18f)
        val margin = radius * 1.35f
        return StoryStampPosition(margin + (width - 2 * margin) * x.coerceIn(0f, 1f),
            margin + (height - 2 * margin) * y.coerceIn(0f, 1f), radius)
    }

    internal fun moveTo(px: Float, py: Float, width: Float, height: Float): StickerPlacement {
        if (width <= 0f || height <= 0f || !px.isFinite() || !py.isFinite()) return this
        val margin = project(width, height).radius * 1.35f
        return copy(x = ((px - margin) / (width - 2 * margin)).coerceIn(0f, 1f),
                    y = ((py - margin) / (height - 2 * margin)).coerceIn(0f, 1f))
    }
}
internal data class StoryStampPosition(val x: Float, val y: Float, val radius: Float)

/** Only the user opening placement decodes this preview. It contains a locally filtered
 * photo without the saved sticker; the movable mark is the only sticker drawn over it. */
@Composable
fun StoryStickerPlacementEditor(source: String, filter: PhotoFilter, sticker: PhotoSticker,
                                placement: StickerPlacement, enabled: Boolean, onMove: (StickerPlacement) -> Unit) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val foreground = phase.isAtLeast(Lifecycle.State.RESUMED)
    var expanded by remember(source, filter, sticker) { mutableStateOf(false) }
    LaunchedEffect(foreground, enabled) { if (!foreground || !enabled) expanded = false }
    if (sticker == PhotoSticker.NONE) return
    TextButton(enabled = enabled && foreground, onClick = { expanded = !expanded }) {
        Text(if (expanded) "Close positioning preview" else "Move sticker on photo")
    }
    if (!expanded || !foreground || !enabled) return
    key(source, filter, sticker) {
        var attempt by remember { mutableIntStateOf(0) }
        var failed by remember { mutableStateOf(false) }
        var image by remember { mutableStateOf<ImageBitmap?>(null) }
        LaunchedEffect(attempt) {
            image = null
            failed = false
            try {
                val result = withContext(Dispatchers.Default) {
                    val jpg = renderStoryFilter(source, filter, PhotoSticker.NONE, StickerPlacement())
                    currentCoroutineContext().ensureActive()
                    val prefix = "data:image/jpeg;base64,"
                    require(jpg.startsWith(prefix) && jpg.length <= prefix.length + 4_500_000)
                    val bytes = Base64.decode(jpg.substring(prefix.length), Base64.DEFAULT)
                    require(bytes.size in 1..3_375_000)
                    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
                    BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
                    require(bounds.outWidth in 1..1280 && bounds.outHeight in 1..1280)
                    // Keep source aspect exact; dimensions are already capped at import.
                    requireNotNull(BitmapFactory.decodeByteArray(bytes, 0, bytes.size)).asImageBitmap()
                }
                currentCoroutineContext().ensureActive()
                image = result
            } catch (cancel: CancellationException) { throw cancel }
            catch (_: Exception) { failed = true }
        }
        val ready = image
        when {
            failed -> TextButton(onClick = { attempt++ }) { Text("Preview unavailable. Retry") }
            ready == null -> Row(verticalAlignment = Alignment.CenterVertically) {
                CircularProgressIndicator(Modifier.size(18.dp)); Spacer(Modifier.width(8.dp)); Text("Preparing placement preview…")
            }
            else -> {
                Text("Tap the photo or drag the sticker. Use Apply to keep its position.",
                    style = MaterialTheme.typography.bodySmall)
                StickerPlacementCanvas(ready, sticker, placement, onMove)
            }
        }
    }
}

@Composable
private fun StickerPlacementCanvas(image: ImageBitmap, sticker: PhotoSticker, placement: StickerPlacement,
                                   onMove: (StickerPlacement) -> Unit) {
    val latest by rememberUpdatedState(placement)
    val change by rememberUpdatedState(onMove)
    val density = LocalDensity.current
    BoxWithConstraints(Modifier.fillMaxWidth().background(Color.Black.copy(alpha = .14f), RoundedCornerShape(8.dp)),
        contentAlignment = Alignment.Center) {
        val ratio = image.width.toFloat() / image.height
        val width = minOf(maxWidth, 224.dp * ratio)
        val height = width / ratio
        if (width.value <= 0f || height.value <= 0f) return@BoxWithConstraints
        val pxWidth = with(density) { width.toPx() }
        val pxHeight = with(density) { height.toPx() }
        val p = placement.project(pxWidth, pxHeight)
        Box(Modifier.size(width, height).clipToBounds()
            .clearAndSetSemantics { } // The labeled sliders offer the same operation without touch.
            .pointerInput(image) {
                detectTapGestures { point ->
                    change(latest.moveTo(point.x, point.y, size.width.toFloat(), size.height.toFloat()))
                }
            }
            .pointerInput(image) {
                awaitEachGesture {
                    val down = awaitFirstDown(requireUnconsumed = false)
                    val w = size.width.toFloat()
                    val h = size.height.toFloat()
                    val start = latest.project(w, h)
                    val offset = Offset(start.x, start.y) - down.position
                    if (offset.getDistance() > maxOf(start.radius, 24.dp.toPx())) return@awaitEachGesture
                    val crossing = awaitTouchSlopOrCancellation(down.id) { contact, _ -> contact.consume() }
                        ?: return@awaitEachGesture
                    fun update(position: Offset) {
                        val point = position + offset
                        change(latest.moveTo(point.x, point.y, w, h))
                    }
                    update(crossing.position)
                    drag(crossing.id) { contact -> update(contact.position); contact.consume() }
                }
            }, contentAlignment = AbsoluteAlignment.TopLeft) {
            Image(image, contentDescription = null, modifier = Modifier.fillMaxSize(), contentScale = ContentScale.FillBounds)
            VideoStoryStickerArtwork(sticker.name.lowercase(), Modifier.absoluteOffset {
                IntOffset((p.x - p.radius).roundToInt(), (p.y - p.radius).roundToInt())
            }.size(with(density) { (p.radius * 2).toDp() }))
            Canvas(Modifier.fillMaxSize()) {
                val pos = placement.project(size.width, size.height)
                val center = Offset(pos.x, pos.y)
                drawCircle(Color.Black.copy(alpha = .78f), pos.radius + 2.dp.toPx(), center, style = Stroke(2.dp.toPx()))
                drawCircle(Color.White, pos.radius + 2.dp.toPx(), center, style = Stroke(1.dp.toPx()))
            }
        }
    }
}
