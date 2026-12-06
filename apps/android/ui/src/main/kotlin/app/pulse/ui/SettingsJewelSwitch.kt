package app.pulse.ui

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner

/** Decorative face only; the parent keeps the single native Switch semantic and hit target. */
@Composable
fun SettingsJewelSwitch(checked: Boolean, enabled: Boolean, accent: Color, trackOff: Color, ink: Color, border: Color) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val reduced = LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val target = if (checked) 1f else 0f
    val position = remember { Animatable(target) }
    val animate = !reduced && phase.isAtLeast(Lifecycle.State.RESUMED)
    LaunchedEffect(checked, animate, gentle) {
        if (!animate) position.snapTo(target)
        else position.animateTo(target, tween(if (gentle) 150 else 235, easing = CubicBezierEasing(.2f, .78f, .24f, 1f)))
    }
    Canvas(Modifier.size(44.dp, 24.dp)) {
        val w = size.width
        val h = size.height
        val progress = if (animate) position.value.coerceIn(0f, 1f) else target
        val r = h * .35f
        val x = h * .5f + (w - h) * progress
        val face = if (checked) accent.copy(alpha = if (enabled) .38f else .20f) else trackOff
        drawRoundRect(Brush.verticalGradient(listOf(face, trackOff)), cornerRadius = CornerRadius(h / 2))
        drawRoundRect(if (checked && enabled) accent else border, cornerRadius = CornerRadius(h / 2),
            style = Stroke(1.dp.toPx()))
        val jewel = ink.copy(alpha = if (enabled) .94f else .64f)
        drawCircle(Brush.linearGradient(listOf(jewel, jewel.copy(alpha = .64f)), Offset(x-r, 0f), Offset(x+r,h)),
            r, Offset(x, h / 2))
        drawLine(Color.White.copy(alpha = .47f), Offset(x-r*.40f, h*.35f), Offset(x+r*.15f, h*.26f),
            1.dp.toPx())
        drawRoundRect(accent.copy(alpha = if (checked) .82f else .22f),
            topLeft = Offset(x-r*.28f,h*.54f), size = Size(r*.56f,h*.075f), cornerRadius = CornerRadius(1.dp.toPx()))
    }
}
