package app.pulse.ui

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.Easing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.width
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathMeasure
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlin.math.pow

private val motionStudyTicks = floatArrayOf(7f, 33.5f, 60f, 86.5f, 113f)

/** A standalone study; replay never changes the active setting. */
@Composable
fun SettingsMotionStudy(mode: String, ink: Color) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val canPlay = mode != "still" && phase == Lifecycle.State.RESUMED &&
        !LocalPulseReducedMotion.current && !PulseMotionGate.quiet
    val height = when {
        !canPlay -> 0f
        mode == "gentle" -> 5f
        else -> 13f
    }
    var take by remember(mode, canPlay) { mutableIntStateOf(0) }
    val reveal = remember(mode, canPlay) { Animatable(1f) }
    LaunchedEffect(take, canPlay, mode) {
        if (canPlay && take != 0) {
            reveal.snapTo(0f)
            reveal.animateTo(1f, tween(
                durationMillis = if (mode == "gentle") 360 else 620,
                easing = Easing { fraction -> 1f - (1f - fraction).pow(2.2f) },
            ))
        }
    }

    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        val path = remember { Path() }
        val segment = remember { Path() }
        val measure = remember { PathMeasure() }
        Canvas(Modifier.width(120.dp).height(44.dp)) {
            val u = size.width / 120f
            val baseline = size.height * .65f
            val start = Offset(7f * u, baseline)
            val end = Offset(113f * u, baseline)
            path.reset()
            path.moveTo(start.x, start.y)
            path.cubicTo(28f*u, baseline, 33f*u, baseline - height*u, 51f*u, baseline - height*u)
            path.cubicTo(71f*u, baseline - height*u, 78f*u, baseline, end.x, end.y)
            for (x in motionStudyTicks) {
                drawLine(ink, Offset(x*u, baseline + 5f*u), Offset(x*u, baseline + 8f*u),
                    strokeWidth = u, alpha = .46f)
            }
            drawPath(path, ink, alpha = .30f, style = Stroke(1.2f*u, cap = StrokeCap.Round))
            val progress = if (canPlay) reveal.value else 1f
            measure.setPath(path, false)
            segment.reset()
            measure.getSegment(0f, measure.length * progress, segment, true)
            drawPath(segment, ink, style = Stroke(1.8f*u, cap = StrokeCap.Round))
            drawCircle(ink, 2.2f*u, start)
            if (progress >= .995f) drawCircle(ink, 2.2f*u, end)
        }
        if (canPlay) {
            TextButton(onClick = { take += 1 }) { Text("Preview motion", color = ink) }
        } else {
            Text("Still preview", color = ink)
        }
    }
}
