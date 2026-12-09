package app.pulse.feature.stories

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.util.VelocityTracker
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlin.math.abs

@Composable
internal fun StoryReadingControl(paused: Boolean, enabled: Boolean, onChoose: () -> Unit) {
    TextButton(onClick = onChoose, enabled = enabled,
        modifier = Modifier.defaultMinSize(minHeight = 48.dp).background(Color(0xEA101722), CircleShape)
            .semantics { contentDescription = if (paused) "Resume story playback" else "Pause story playback" }) {
        Canvas(Modifier.size(15.dp)) {
            val x = size.width; val y = size.height
            val ink = Color(0xFFFFF1CF)
            if (paused) {
                val mark = Path().apply { moveTo(.27f*x,.14f*y); lineTo(.82f*x,.5f*y); lineTo(.27f*x,.86f*y); close() }
                drawPath(mark, ink)
            } else for (k in listOf(.32f,.68f)) {
                drawLine(ink, Offset(k*x,.16f*y), Offset(k*x,.84f*y), .16f*x, StrokeCap.Round)
            }
        }
        Spacer(Modifier.width(6.dp))
        Text(if (paused) "Resume" else "Pause", color = Color.White)
    }
}

/** When reading is latched, let the Story content scroll normally. Only buttons change pages. */
@Composable
internal fun StoryReadingStep(forward: Boolean, enabled: Boolean, onStep: () -> Unit) {
    androidx.compose.material3.IconButton(onClick = onStep, enabled = enabled,
        modifier = Modifier.semantics { contentDescription = if (forward) "Next story" else "Previous story" }) {
        Canvas(Modifier.size(29.dp)) {
            drawCircle(Color(0xEA101722))
            val k = if (forward) 1f else -1f
            val r = size.minDimension * .17f
            val ink = if (enabled) Color.White else Color.LightGray
            drawLine(ink, center + Offset(-k*r*.48f,-r), center + Offset(k*r*.54f,0f), 1.8.dp.toPx(), StrokeCap.Round)
            drawLine(ink, center + Offset(k*r*.54f,0f), center + Offset(-k*r*.48f,r), 1.8.dp.toPx(), StrokeCap.Round)
        }
    }
}

/** The Story body owns one contact. Buttons are siblings or consuming children, never navigation zones.
 * A hold, a drag, any second contact, cancellation, and an ordinary tap are mutually exclusive. */
internal fun Modifier.storyReadingTouch(
    storyId: String?, enabled: Boolean, scope: CoroutineScope, exact: () -> Boolean,
    contact: (Boolean) -> Unit, hold: (Boolean) -> Unit, move: (Float) -> Unit,
    settle: () -> Unit, dismiss: () -> Unit, step: (Boolean) -> Unit,
): Modifier = pointerInput(storyId, enabled) {
    if (storyId == null || !enabled) return@pointerInput
    awaitEachGesture {
        val down = awaitFirstDown() // ignore a press already owned by a media button
        if (!exact()) return@awaitEachGesture
        val finger = down.id
        var held = false
        var pulled = false
        var cancelled = false
        var displacement = Offset.Zero
        val tracker = VelocityTracker()
        tracker.addPosition(down.uptimeMillis, down.position)
        contact(true)
        val timer = scope.launch {
            delay(StoryViewerStateMachine.State.HOLD_THRESHOLD_MS)
            if (!cancelled && !pulled && exact()) { held = true; hold(true) }
        }
        try {
            while (true) {
                val event = awaitPointerEvent()
                val touch = event.changes.firstOrNull { it.id == finger } ?: break
                if (touch.isConsumed || !exact() || event.changes.any { it.id != finger && (it.pressed || it.previousPressed) }) {
                    cancelled = true
                    break
                }
                displacement = touch.position - down.position
                tracker.addPosition(touch.uptimeMillis, touch.position)
                if (!pulled && displacement.getDistance() > viewConfiguration.touchSlop) {
                    if (displacement.y > 0 && displacement.y > abs(displacement.x) * 1.4f) {
                        pulled = true
                        timer.cancel()
                        if (!held) { held = true; hold(true) }
                    } else {
                        cancelled = true; break
                    }
                }
                if (pulled) { move(displacement.y.coerceAtLeast(0f)); touch.consume() }
                if (!touch.pressed) touch.consume()
                if (!touch.pressed) {
                    if (pulled) {
                        if (displacement.y > StoryViewerStateMachine.State.DISMISS_DISTANCE_PX ||
                            tracker.calculateVelocity().y > StoryViewerStateMachine.State.DISMISS_VELOCITY_PXPS) dismiss()
                    } else if (!held && touch.uptimeMillis - down.uptimeMillis < StoryViewerStateMachine.State.HOLD_THRESHOLD_MS) {
                        step(down.position.x >= size.width * .32f)
                    }
                    break
                }
            }
        } finally {
            cancelled = true
            timer.cancel()
            if (held) hold(false)
            if (pulled) settle()
            contact(false)
        }
    }
}
