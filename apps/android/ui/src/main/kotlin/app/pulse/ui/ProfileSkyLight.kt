package app.pulse.ui

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.unit.IntSize
import kotlin.math.roundToInt
import kotlin.math.sin

/** Unitless light cues. No view, gesture, camera, account or clock access. */
internal fun profileOpeningLift(ageSeconds: Double?): Float {
    if (ageSeconds == null) return 0f
    val t = (ageSeconds / 1.15).coerceIn(0.0, 1.0)
    // Identical endpoints: claiming an opening after geometry measurement cannot flash.
    return (16.0 * t * t * (1.0 - t) * (1.0 - t)).toFloat()
}

internal fun DrawScope.drawProfileHalo(center: Offset, unit: Float, light: Color, night: Boolean, opening: Float) {
    if (unit <= 0f) return
    val radius = (if (night) 42f else 68f) * unit * (1f - .055f * opening)
    drawCircle(
        brush = Brush.radialGradient(
            0f to light.copy(alpha = if (night) .18f else .42f),
            .27f to light.copy(alpha = if (night) .10f else .28f),
            .62f to light.copy(alpha = if (night) .032f else .095f),
            1f to light.copy(alpha = 0f), center = center, radius = radius,
        ), radius = radius, center = center,
    )
}

internal fun DrawScope.drawProfileCirrus(plate: ImageBitmap, tone: ColorFilter, night: Boolean,
    phase: Double, opening: Float) {
    val w = size.width
    val h = size.height
    if (w <= 1 || h <= 1) return
    val width = maxOf(w * 1.055f, h * 2.90f)
    val height = width * .25f // keep the authored 4:1 projection, including on narrow covers
    val air = sin(phase * .095).toFloat()
    val x = (w - width) * .50f + w * (.006f * air - .016f * opening)
    val y = h * (.37f - .012f * opening) - height * .46f
    // Float translation preserves the subpixel drift on low-density screens.
    translate(x, y) {
        drawImage(plate, dstSize = IntSize(width.roundToInt(), height.roundToInt()),
            alpha = (if (night) .34f else .60f) * (1f - .24f * opening),
            colorFilter = tone)
    }
}
