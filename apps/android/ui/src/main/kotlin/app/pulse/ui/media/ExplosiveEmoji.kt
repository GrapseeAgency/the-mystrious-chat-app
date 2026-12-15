package app.pulse.ui.media

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.LocalIndication
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.PressInteraction
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.unit.IntSize
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import kotlinx.coroutines.flow.collect
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.PulseMotionGate
import kotlin.math.*

/** A real tap puts energy into the seal; the readable emoji is never baked into the plate. */
@Composable
fun ExplosiveEmoji(emoji: String, color: Color) {
    var replay by remember(emoji) { mutableIntStateOf(0) }
    val lifecycle by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val focused = LocalWindowInfo.current.isWindowFocused
    val motion = lifecycle == Lifecycle.State.RESUMED && focused &&
        !LocalPulseReducedMotion.current && !PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val interactions = remember(emoji) { MutableInteractionSource() }
    var pressed by remember(emoji) { mutableStateOf<Offset?>(null) }
    var bounds by remember { mutableStateOf(IntSize.Zero) }
    var pivot by remember(emoji) { mutableStateOf(Offset(.50f, .46f)) }
    val phase = remember { Animatable(1f) }
    LaunchedEffect(interactions) {
        interactions.interactions.collect {
            when (it) {
                is PressInteraction.Press -> pressed = it.pressPosition
                is PressInteraction.Cancel -> pressed = null
                else -> Unit
            }
        }
    }
    LaunchedEffect(motion) {
        if (!motion) { replay = 0; pressed = null }
    }
    LaunchedEffect(replay, motion, gentle) {
        if (replay == 0 || !motion) { phase.snapTo(1f); return@LaunchedEffect }
        phase.snapTo(0f)
        phase.animateTo(1f, tween(if (gentle) 560 else 870, easing = LinearEasing))
    }
    Box(
        Modifier.size(148.dp, 122.dp).onSizeChanged { bounds = it }
            .clickable(interactionSource = interactions, indication = LocalIndication.current,
                role = Role.Button, onClickLabel = "Burst emoji") {
                pivot = pressed?.takeIf { it.x.isFinite() && it.y.isFinite() && bounds.width > 0 && bounds.height > 0 }
                    ?.let { Offset((it.x / bounds.width).coerceIn(.29f, .71f), (it.y / bounds.height).coerceIn(.29f, .60f)) }
                    ?: Offset(.50f, .46f)
                pressed = null
                replay++
            }, contentAlignment = Alignment.Center,
    ) {
        val inFlight = motion && phase.value < 1f
        if (inFlight && !gentle) {
            key(replay) {
                CinderFilm(CinderCue.Impact, Modifier.matchParentSize().graphicsLayer {
                    translationX = (pivot.x - .50f) * size.width * .67f
                    translationY = (pivot.y - .46f) * size.height
                    rotationZ = (replay % 5 - 2) * 8f
                })
            }
        }
        if (inFlight) Canvas(Modifier.matchParentSize()) {
            val t = phase.value
            val origin = Offset(size.width * pivot.x, size.height * pivot.y)
            val distance = (1 - (1 - t).pow(3)) * size.minDimension
            val glow = sin(PI * t).toFloat().coerceAtLeast(0f)
            for (i in 0 until (if (gentle) 5 else 9)) {
                val angle = i * 2.399963 + (replay % 11) * .43
                val vector = Offset(cos(angle).toFloat(), sin(angle).toFloat() * .72f)
                val span = distance * (if (gentle) .23f else .32f + .045f * (i % 4))
                val tip = origin + vector * span + Offset(0f, size.height * .05f * t * t)
                val ink = if (i % 3 == 0) color else Color(0xFFF2C38D)
                drawLine(ink.copy(alpha = .68f * glow), tip - vector * (3.dp.toPx() + 7.dp.toPx() * glow),
                    tip, (if (i % 3 == 0) 1.8.dp else 1.15.dp).toPx(), StrokeCap.Round)
            }
        }
        Text(emoji, fontSize = 40.sp, modifier = Modifier.graphicsLayer {
            val p = if (motion) phase.value else 1f
            val bump = 1f + .17f * sin(3f * PI.toFloat() * p) * (1 - p)
            scaleX = bump
            scaleY = bump
        })
        Text(if (motion) "Tap to burst" else if (replay % 2 == 0) "Tap for ✨" else "✨  ✨  ✨",
            color = color, fontSize = 11.sp, modifier = Modifier.align(Alignment.BottomCenter))
    }
}

@Composable
fun ExplosiveEmojiPicker(color: androidx.compose.ui.graphics.Color, enabled: Boolean, onPick: (String) -> Unit) {
    androidx.compose.foundation.layout.Column {
        Text("Explosive emoji · tap to send", fontSize = 13.sp, color = color)
        androidx.compose.foundation.layout.Row(Modifier.horizontalScroll(rememberScrollState())) {
            app.pulse.protocol.PulseWave7Logic.popEmoji.forEach { emoji ->
                Box(Modifier.size(50.dp).clickable(enabled = enabled, role = Role.Button,
                    onClickLabel = "Send explosive emoji", onClick = { onPick(emoji) }),
                    contentAlignment = Alignment.Center) { Text(emoji, fontSize = 27.sp) }
            }
        }
    }
}
