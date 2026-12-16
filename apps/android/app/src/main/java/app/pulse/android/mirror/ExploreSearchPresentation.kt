package app.pulse.android.mirror

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.snap
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.material3.LocalContentColor
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.PulseMotionGate

/** Reject invalid drafts rather than silently opening a shorter, different search. */
internal fun exploreSearchIssue(needle: String): String? {
    if (needle.startsWith('@')) {
        val handle = needle.drop(1)
        return when {
            handle.length < 3 -> "Enter the full username after @ (3–32 characters)."
            handle.length > 32 -> "A username can have up to 32 characters after @."
            !handle.all { it in 'a'..'z' || it in 'A'..'Z' || it in '0'..'9' || it == '_' } ->
                "Use letters, numbers or underscores after @."
            else -> null
        }
    }
    return when {
        needle.any { Character.isISOControl(it) } -> "Use a single line for a name."
        needle.toByteArray(Charsets.UTF_8).size > 128 -> "That name is too long. Try a shorter part."
        else -> null
    }
}

/** A registration mark closes on the row whose access is being rechecked.
 * It does not emit a confirmation of its own and has no separate hit target. */
@Composable
internal fun ExploreProfileIndexMark(checking: Boolean) {
    val still = LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val p by animateFloatAsState(if (checking) 1f else 0f,
        animationSpec = if (still) snap() else tween(if (gentle) 220 else 155), label = "Index registration")
    val ink = LocalContentColor.current
    Canvas(Modifier.size(20.dp)) {
        val u = size.minDimension / 20f
        val slide = p * 2f
        val line = Path().apply {
            moveTo((3 + slide)*u, 9*u); lineTo((3 + slide)*u, 5*u); lineTo((8 + slide)*u, 5*u)
            moveTo((17 - slide)*u, 11*u); lineTo((17 - slide)*u, 15*u); lineTo((12 - slide)*u, 15*u)
            moveTo((8 + p)*u, 10*u); lineTo((12 - p)*u, 10*u)
        }
        drawPath(line, ink, style = Stroke(1.4f*u, cap = StrokeCap.Round, join = StrokeJoin.Round))
    }
}
