package app.pulse.ui.media

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.PulseMotionGate
import kotlin.math.*

/** A fresh orbit on each tap. The original emoji stays legible at rest. */
@Composable
fun ExplosiveEmoji(emoji: String, color: androidx.compose.ui.graphics.Color) {
    var replay by remember(emoji) { mutableIntStateOf(0) }
    val motion = !LocalPulseReducedMotion.current && !PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val phase = remember { Animatable(1f) }
    LaunchedEffect(replay, motion) {
        if (replay == 0 || !motion) { phase.snapTo(1f); return@LaunchedEffect }
        phase.snapTo(0f)
        phase.animateTo(1f, tween(870, easing = LinearEasing))
    }
    Box(Modifier.size(148.dp, 122.dp).clickable(role = Role.Button, onClickLabel = "Burst emoji") {
        replay++
    }, contentAlignment = Alignment.Center) {
        if (phase.value < 1f) repeat(10) { i ->
            Text(if (i % 3 == 0) "✨" else emoji, fontSize = (12 + i % 4 * 2).sp,
                modifier = Modifier.graphicsLayer {
                    val t = phase.value
                    val angle = 2 * PI * i / 10 + replay * .39
                    val distance = (1 - (1 - t).pow(3)) * (if (gentle) 34 else 54 + i % 3 * 4)
                    translationX = cos(angle).toFloat() * distance * density
                    translationY = (sin(angle).toFloat() * distance * .76f + 8 * t * t) * density
                    rotationZ = (if (i % 2 == 0) 1 else -1) * 44f * t
                    alpha = (1.6f - t * 1.6f).coerceIn(0f, 1f)
                })
        }
        Text(emoji, fontSize = 40.sp, modifier = Modifier.graphicsLayer {
            val p = phase.value
            val bump = 1f + .22f * sin(3f * PI.toFloat() * p) * (1 - p)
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
