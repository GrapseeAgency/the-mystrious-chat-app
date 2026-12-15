package app.pulse.ui.media

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import kotlin.math.min

/** Edge artwork, painted behind the conversation and on the same scale in the picker.
 * No frame clock: scrolling or leaving a conversation open consumes no animation loop. */
fun DrawScope.paintChatPaper(paper: String?) {
    val w = size.width
    val h = size.height
    val unit = min(w, h)
    if (unit <= 0f) return
    when (paper) {
        "forest" -> {
            for (side in 0..1) {
                val ink = if (side == 0) Color(0xFF238064) else Color(0xFF729849)
                fun point(x: Float, y: Float) = if (side == 0) Offset(x * unit, y * unit)
                    else Offset(w - x * unit, h - y * unit)
                val stem = Path().apply {
                    val start = point(-.02f, .59f)
                    val a = point(.19f, .32f)
                    val b = point(-.02f, .26f)
                    val end = point(.18f, -.03f)
                    moveTo(start.x, start.y)
                    cubicTo(a.x, a.y, b.x, b.y, end.x, end.y)
                }
                drawPath(stem, ink.copy(alpha = .20f), style = Stroke(width = .003f * unit))
                repeat(9) { i ->
                    val t = (i + 1) / 10f
                    val v = 1 - t
                    val x = -.02f*v*v*v + .57f*v*v*t - .06f*v*t*t + .18f*t*t*t
                    val y = .59f*v*v*v + .96f*v*v*t + .78f*v*t*t - .03f*t*t*t
                    val reach = (if (i % 2 == 0) 1f else -1f) * (.075f + .021f * (i % 4))
                    val start = point(x, y)
                    val tip = point(x + reach, y - .075f)
                    val a = point(x + reach * .16f, y - .079f)
                    val b = point(x + reach * .86f, y - .005f)
                    val leaf = Path().apply {
                        moveTo(start.x, start.y)
                        quadraticBezierTo(a.x, a.y, tip.x, tip.y)
                        quadraticBezierTo(b.x, b.y, start.x, start.y)
                        close()
                    }
                    drawPath(leaf, ink.copy(alpha = .075f + (i % 3) * .028f))
                    drawLine(ink.copy(alpha = .12f), start, tip, .0015f * unit)
                }
            }
        }
        "aurora" -> {
            repeat(3) { i ->
                val y = (.11f + .055f * i) * h
                val band = Path().apply {
                    moveTo(0f, y)
                    cubicTo(.38f * w, y + .21f * h, .56f * w, y - .22f * h, w, y + .04f * h)
                    lineTo(w, y + .10f * h)
                    cubicTo(.68f * w, y - .16f * h, .38f * w, y + .23f * h, 0f, y + .02f * h)
                    close()
                }
                drawPath(band, Brush.horizontalGradient(listOf(Color(0x0A14B8A6), Color(0x239787FF), Color(0x1110B981))))
            }
            repeat(33) { i ->
                val at = Offset(((i * 47 + 9) % 103) / 103f * w, ((i * i * 29 + 7) % 109) / 109f * .46f * h)
                drawCircle(Color(0x507F99CE), unit * (.0022f + .0011f * (i % 3)), at)
            }
        }
        "dusk" -> {
            val sun = Offset(w * .78f, h * .2f)
            drawCircle(Brush.radialGradient(listOf(Color(0x49FCBA67), Color.Transparent), sun, unit * .25f),
                unit * .25f, sun)
            drawCircle(Color(0x35F5A74B), .073f * unit, sun)
            repeat(4) { i ->
                val y = h - (.1f + .042f * i) * unit
                val ridge = Path().apply {
                    moveTo(0f, y)
                    cubicTo(.2f * w, y - unit * .21f, .64f * w, y + unit * .22f, w, y - unit * .035f * i)
                    lineTo(w, h); lineTo(0f, h); close()
                }
                drawPath(ridge, Color(0x0F9A536E))
            }
        }
    }
}
