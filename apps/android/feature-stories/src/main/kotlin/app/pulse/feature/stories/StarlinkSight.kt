package app.pulse.feature.stories

import android.os.SystemClock
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import kotlin.math.PI
import kotlin.math.sin

private val SightPaper = Color(0xFFFFF1CF)
private val SightShadow = Color(0xFF101722)
private val SightCopper = Color(0xFFF4B679)

internal fun starPositions(chart: StarMapLayout.Chart, size: Size): Map<String, Offset> {
    val center = Offset(size.width * .5f, size.height * .5f)
    val scale = minOf(size.width, size.height) * .45f / 1000f
    return chart.points.mapValues { (_, p) -> center + Offset(p.x * scale, p.y * scale) }
}

/** Runs in the base canvas between the network strokes and the author’s numbered stars. */
internal fun DrawScope.engraveSightRoute(route: List<String>, points: Map<String, Offset>, raised: Boolean) {
    if (route.size < 2) return
    val contour = Path()
    route.forEachIndexed { i, id ->
        val p = points[id] ?: return
        if (i == 0) contour.moveTo(p.x, p.y) else contour.lineTo(p.x, p.y)
    }
    drawPath(contour, SightShadow, style = Stroke(5.dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
    drawPath(contour, if (raised) Color.White else SightPaper,
        style = Stroke(2.dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
}

private fun DrawScope.sightJaws(at: Offset, scale: Float, raised: Boolean, glint: Float) {
    val q = 1.dp.toPx() * scale
    // Two opposing engraved jaws leave the title below and the star's fill visible.
    val frame = Path()
    for (hand in listOf(-1f, 1f)) {
        fun x(v: Float) = at.x + hand * v * q
        fun y(v: Float) = at.y + v * q
        frame.moveTo(x(7f), y(-9f)); frame.lineTo(x(10f), y(-9f))
        frame.quadraticBezierTo(x(14f), y(-9f), x(14f), y(-5f))
        frame.lineTo(x(14f), y(5f))
        frame.quadraticBezierTo(x(14f), y(9f), x(10f), y(9f))
        frame.lineTo(x(7f), y(9f))
        frame.moveTo(x(14f), y(0f)); frame.lineTo(x(17f), y(0f))
    }
    drawPath(frame, SightShadow, style = Stroke(4.dp.toPx(), cap = StrokeCap.Round))
    drawPath(frame, if (raised) Color.White else SightCopper, style = Stroke(1.6.dp.toPx(), cap = StrokeCap.Round))
    if (!raised && glint > .01f) for (hand in listOf(-1f, 1f)) {
        val p = at + Offset(hand * 14f * q, 0f)
        drawLine(SightPaper.copy(alpha = glint), p + Offset(0f, -3f * q), p + Offset(0f, 3f * q),
            1.8.dp.toPx(), StrokeCap.Round)
    }
}

/** A single engraved sight is the entry mark, not an illustration of unconfirmed graph links. */
@Composable
internal fun StarlinkEntryMark(raised: Boolean, modifier: Modifier = Modifier) {
    Canvas(modifier.semantics { contentDescription = "Starlink constellation" }) {
        val r = 5.dp.toPx()
        val gem = Path().apply {
            moveTo(center.x, center.y - r)
            quadraticBezierTo(center.x + .2f*r, center.y - .2f*r, center.x + r, center.y)
            quadraticBezierTo(center.x + .2f*r, center.y + .2f*r, center.x, center.y + r)
            quadraticBezierTo(center.x - .2f*r, center.y + .2f*r, center.x - r, center.y)
            quadraticBezierTo(center.x - .2f*r, center.y - .2f*r, center.x, center.y - r)
            close()
        }
        drawPath(gem, SightShadow, style = Stroke(3.dp.toPx()))
        drawPath(gem, if (raised) Color.White else SightPaper)
        sightJaws(center, .58f, raised, 0f)
    }
}

/** Foreground plate has no gesture/semantics modifier. It can neither open a story nor take a tap. */
@Composable
internal fun StarlinkSightPlate(chart: StarMapLayout.Chart, focus: String, route: List<String>,
                                eventMs: Long?, gentle: Boolean, raised: Boolean, modifier: Modifier) {
    val duration = if (gentle) 400 else 1560
    val progress = remember(eventMs, duration) { Animatable(if (eventMs == null) 1f else 0f) }
    LaunchedEffect(eventMs, duration) {
        val elapsed = eventMs?.let { (SystemClock.elapsedRealtime() - it).coerceAtLeast(0L) }
        if (elapsed == null || elapsed >= duration) progress.snapTo(1f)
        else {
            progress.snapTo(elapsed.toFloat() / duration)
            progress.animateTo(1f, tween(duration - elapsed.toInt(), easing = LinearEasing))
        }
    }
    Canvas(modifier) {
        val point = chart.points[focus] ?: return@Canvas
        val scale = size.minDimension * .45f / 1000f
        fun location(p: StarMapLayout.Point) = center + Offset(p.x * scale, p.y * scale)
        val here = location(point)
        val t = progress.value
        // Starting positions come from an actual selected route, never from decorative random stars.
        if (!gentle && !raised && eventMs != null && t < .57f && route.size >= 2) {
            val scaled = (t / .57f) * (route.size - 1)
            val index = scaled.toInt().coerceIn(0, route.size - 2)
            val a = chart.points[route[index]] ?: return@Canvas
            val b = chart.points[route[index + 1]] ?: return@Canvas
            val p = location(a) + (location(b) - location(a)) * (scaled - index).coerceIn(0f, 1f)
            drawCircle(SightShadow, 3.5.dp.toPx(), p)
            drawCircle(SightPaper, 1.9.dp.toPx(), p)
        }
        val glint = if (gentle) .28f * sin(PI * t).toFloat()
            else sin(PI * ((t - .57f) / .43f).coerceIn(0f, 1f)).toFloat()
        sightJaws(here, if (chart.points[focus] == StarMapLayout.Point(0, 0)) 1.26f else 1f, raised, glint)
    }
}
