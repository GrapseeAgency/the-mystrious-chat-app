package app.pulse.ui.media

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.LocalPulseGentleMotion
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

/** UI-only Magic message; an inactive room never retains a revealed body. */
@Composable
fun MagicGestureMessage(id: String, content: String, color: Color) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var revealed by remember(id, content, lifecycle) { mutableStateOf(false) }
    var opening by remember(id, content, lifecycle) { mutableStateOf(false) }
    val aperture = remember(id, content, lifecycle) { Animatable(0f) }
    val reduced = LocalPulseReducedMotion.current
    val gentle = LocalPulseGentleMotion.current
    DisposableEffect(lifecycle, id, content) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!active) { revealed = false; opening = false }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            revealed = false
            opening = false
        }
    }
    LaunchedEffect(opening, active, reduced, gentle) {
        if (!opening || !active) {
            aperture.snapTo(0f)
            return@LaunchedEffect
        }
        if (!reduced) aperture.animateTo(1f, tween(if (gentle) 220 else 380, easing = CubicBezierEasing(.2f, .72f, .22f, 1f)))
        if (lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) revealed = true
        opening = false
    }
    val gestures by MagicGestureDeviceSettings.observe()
    val reveal: () -> Unit = {
        if (!opening && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
            if (reduced) revealed = true else opening = true
        }
    }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (!active || !revealed) {
            Row(Modifier.fillMaxWidth().heightIn(min = 52.dp)
                .background(color.copy(alpha = .045f), RoundedCornerShape(12.dp))
                .border(1.dp, color.copy(alpha = .25f), RoundedCornerShape(12.dp))
                .clickable(enabled = active && !opening, role = Role.Button, onClickLabel = "Reveal message", onClick = reveal)
                .magicRevealSwipe(id, content, active && !opening && gestures.swipe, gestures.sensitivity, reveal)
                .padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp),
                verticalAlignment = Alignment.CenterVertically) {
                MagicAperture(color, aperture.value, Modifier.size(37.dp))
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("MAGIC REVEAL", color = color, fontSize = 11.sp, letterSpacing = 1.5.sp,
                        fontWeight = FontWeight.SemiBold)
                    Text(if (opening) "Opening…" else if (gestures.swipe) "Swipe or tap · visual cover" else "Tap to read · visual cover",
                        color = color.copy(alpha = .9f), fontSize = 12.sp)
                }
            }
            if (!opening && active) key(id, content, lifecycle) {
                if (gestures.shake) AnuxeveShakeReveal(id, content, color, gestures.sensitivity, reveal)
                if (gestures.blow) AnuxeveBlowReveal(id, content, color, reveal)
            }
        } else {
            androidx.compose.foundation.text.selection.SelectionContainer {
                Text(content, color = color, fontSize = 15.sp, lineHeight = 22.sp)
            }
            Text("Cover again", color = color, fontSize = 12.sp, modifier = Modifier.heightIn(min = 48.dp)
                .clickable(role = Role.Button) { revealed = false }.padding(vertical = 12.dp))
        }
    }
}

/** Original vector iris. The covered composition never receives the message body. */
@Composable
private fun MagicAperture(ink: Color, progress: Float, modifier: Modifier) {
    Canvas(modifier) {
        val radius = size.minDimension * .44f
        val center = Offset(size.width / 2f, size.height / 2f)
        fun point(angle: Float, ring: Float) = center + Offset(cos(angle) * radius * ring, sin(angle) * radius * ring)
        val gold = Color(0xFFC99662)
        drawCircle(ink.copy(alpha = .07f), radius * 1.1f, center)
        drawCircle(ink.copy(alpha = .38f), radius, center, style = Stroke(1.dp.toPx()))
        repeat(6) { blade ->
            val angle = (blade * Math.PI / 3f).toFloat() + .54f * progress
            drawPath(Path().apply {
                val a = point(angle - .45f, .91f)
                val b = point(angle + .48f, .91f)
                val c = point(angle + .74f, .28f + .51f * progress)
                moveTo(a.x, a.y)
                lineTo(b.x, b.y)
                lineTo(c.x, c.y)
                close()
            }, if (blade % 2 == 0) gold.copy(alpha = .78f) else ink.copy(alpha = .51f))
        }
        drawCircle(gold.copy(alpha = .46f * progress), radius * (.18f + .38f * progress), center,
            style = Stroke(1.dp.toPx()))
    }
}

private fun Modifier.magicRevealSwipe(
    id: String,
    content: String,
    enabled: Boolean,
    sensitivity: MagicGestureSensitivity,
    onReveal: () -> Unit,
): Modifier {
    if (!enabled) return this
    return pointerInput(id, content, sensitivity) {
        val threshold = sensitivity.swipeDp.dp.toPx()
        var distance = 0f
        detectHorizontalDragGestures(
            onDragStart = { distance = 0f },
            onDragCancel = { distance = 0f },
            onDragEnd = { if (abs(distance) >= threshold) onReveal() },
        ) { change, delta -> change.consume(); distance += delta }
    }
}

/** Local practice uses the same swipe recognizer as a covered message. */
@Composable
fun MagicGestureSwipePractice(modifier: Modifier = Modifier) {
    val options by MagicGestureDeviceSettings.observe()
    var revealed by remember(options.swipe, options.sensitivity) { mutableStateOf(false) }
    val reveal: () -> Unit = { revealed = true }
    val accent = androidx.compose.material3.MaterialTheme.colorScheme.onSurface
    val shape = RoundedCornerShape(12.dp)
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("Practice on this device. No motion sensor or microphone is used.", fontSize = 12.sp, color = accent)
        Text(
            when {
                revealed -> "Revealed · Tap to reset"
                options.swipe -> "Practice reveal · Swipe or tap"
                else -> "Swipe is off · Tap to practice"
            },
            modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)
                .border(1.dp, accent.copy(alpha = .6f), shape)
                .clickable(role = Role.Button, onClickLabel = if (revealed) "Reset practice" else "Reveal practice") {
                    revealed = !revealed
                }
                .magicRevealSwipe("practice", "", options.swipe && !revealed, options.sensitivity, reveal)
                .padding(12.dp),
            color = accent,
        )
    }
}
