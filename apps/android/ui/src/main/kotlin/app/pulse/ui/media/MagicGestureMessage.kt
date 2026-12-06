package app.pulse.ui.media

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.blur
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlin.math.abs

/** UI-only Magic message; an inactive room never retains a revealed body. */
@Composable
fun MagicGestureMessage(id: String, content: String, color: Color) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var revealed by remember(id, content, lifecycle) { mutableStateOf(false) }
    DisposableEffect(lifecycle, id, content) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!active) revealed = false
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            revealed = false
        }
    }
    val gestures by MagicGestureDeviceSettings.observe()
    val reveal: () -> Unit = { if (lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) revealed = true }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (!active || !revealed) {
            Column(Modifier.fillMaxWidth().heightIn(min = 48.dp)
                .border(1.dp, color.copy(alpha = .25f), RoundedCornerShape(12.dp))
                .clickable(enabled = active, role = Role.Button, onClickLabel = "Reveal message", onClick = reveal)
                .magicRevealSwipe(id, content, active && gestures.swipe, gestures.sensitivity, reveal).padding(12.dp)) {
                Text("✧ Magic reveal", color = color, fontSize = 14.sp)
                Column(Modifier.width(104.dp).blur(3.dp).padding(vertical = 7.dp),
                    verticalArrangement = Arrangement.spacedBy(5.dp)) {
                    Box(Modifier.fillMaxWidth().height(5.dp).background(color.copy(alpha = .36f), RoundedCornerShape(3.dp)))
                    Box(Modifier.fillMaxWidth(.63f).height(5.dp).background(color.copy(alpha = .27f), RoundedCornerShape(3.dp)))
                }
                Text(if (gestures.swipe) "Swipe or tap · visual only" else "Tap to reveal · visual only",
                    color = color.copy(alpha = .8f), fontSize = 11.sp)
            }
            key(id, content, lifecycle) {
                if (gestures.shake) AnuxeveShakeReveal(id, content, color, gestures.sensitivity, reveal)
                if (gestures.blow) AnuxeveBlowReveal(id, content, color, reveal)
            }
        } else {
            Text(content, color = color, fontSize = 15.sp, lineHeight = 20.sp)
            Text("Cover again", color = color, fontSize = 12.sp, modifier = Modifier.heightIn(min = 48.dp)
                .clickable(role = Role.Button) { revealed = false }.padding(vertical = 12.dp))
        }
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
