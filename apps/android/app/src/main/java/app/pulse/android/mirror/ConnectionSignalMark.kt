package app.pulse.android.mirror

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.Easing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathMeasure
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.unit.dp
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.PulseMotionGate

/** Hand-drawn relationship marks. The wire state alone selects the final silhouette. */
@Composable
internal fun ConnectionSignalMark(
    signal: String?, state: String?, tint: Color, modifier: Modifier = Modifier.size(22.dp),
    receiptCue: String? = null, receiptAtUptimeMs: Long? = null,
) {
    val progress = remember(receiptCue) { Animatable(1f) }
    // A mounted row may already contain a receipt from an earlier visit. Only a
    // subsequent, different receipt is a new animation event for this view.
    val consumed = remember { mutableStateOf(if (receiptAtUptimeMs == null) receiptCue else null) }
    val host = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val phase by host.currentStateFlow.collectAsState()
    val focus = androidx.compose.ui.platform.LocalWindowInfo.current.isWindowFocused
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    val allowed = focus && phase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
        !LocalPulseReducedMotion.current && !PulseMotionGate.quiet
    LaunchedEffect(receiptCue, receiptAtUptimeMs, allowed, gentle) {
        val duration = if (gentle) 230 else 320
        val age = receiptAtUptimeMs?.let { android.os.SystemClock.uptimeMillis() - it } ?: 0L
        val play = receiptCue != null && receiptCue != consumed.value && allowed && age in 0L until duration.toLong()
        if (receiptCue != null) consumed.value = receiptCue
        if (!play) { progress.snapTo(1f); return@LaunchedEffect }
        // A newly mounted confirmation uses the original receipt clock; remounts can never replay it.
        val remaining = (duration - age).toFloat() / duration
        progress.snapTo(1f - (if (gentle) .22f else 1f) * remaining * remaining * remaining)
        progress.animateTo(1f, tween(duration - age.toInt(), easing = Easing { fraction ->
            val left = 1f - fraction
            1f - left * left * left
        }))
    }

    val flare = signal == "flare"
    val accepted = state == "connected"
    val sent = state == "incoming" || state == "outgoing"
    val design = remember(flare, accepted, sent) { signalDesign(flare, accepted, sent) }
    Canvas(modifier) {
        val percent = if (allowed && receiptCue != null) progress.value else 1f
        val unit = minOf(size.width, size.height) / 24f
        val pen = Stroke(width = 1.55f, cap = StrokeCap.Round, join = StrokeJoin.Round)
        val reveal = PathMeasure()
        val segment = Path()
        fun trace(path: Path, amount: Float, ink: Color) {
            if (amount >= 1f) {
                drawPath(path, ink, style = pen)
            } else if (amount > 0f) {
                reveal.setPath(path, false)
                segment.reset()
                if (reveal.getSegment(0f, reveal.length * amount, segment, true)) {
                    drawPath(segment, ink, style = pen)
                }
            }
        }
        translate((size.width - 24f * unit) / 2f, (size.height - 24f * unit) / 2f) {
            scale(unit, unit, pivot = Offset.Zero) {
                trace(design.body, percent, tint)
                val inset = ((percent - .25f) / .75f).coerceIn(0f, 1f)
                trace(design.detail, inset, tint.copy(alpha = tint.alpha * .82f))
                design.facet?.let { drawPath(it, tint.copy(alpha = tint.alpha * .24f * inset)) }
            }
        }
    }
}

private data class SignalDesign(val body: Path, val detail: Path, val facet: Path? = null)

private fun signalDesign(flare: Boolean, accepted: Boolean, sent: Boolean): SignalDesign {
    if (flare) {
        val body = Path().apply {
            moveTo(12.2f, 8.8f)
            cubicTo(15.8f, 4.4f, 20.8f, 5f, 21f, 9.2f)
            cubicTo(21.1f, 13f, 16.3f, 16.7f, 11.3f, 15.1f)
        }
        val detail = Path().apply {
            moveTo(11.6f, 15f)
            cubicTo(8f, 19.4f, 3.2f, 18.8f, 3f, 14.7f)
            cubicTo(2.8f, 11.4f, 6.7f, 7.7f, 11.4f, 8.7f)
            if (accepted) cubicTo(13.2f, 9.1f, 14.4f, 10.2f, 15f, 11.8f)
            else if (sent) cubicTo(12.6f, 9.1f, 13.2f, 9.6f, 13.7f, 10.2f)
        }
        return SignalDesign(body, detail)
    }
    val body = Path().apply {
        moveTo(14.8f, 2.9f)
        lineTo(5.3f, 12.9f)
        lineTo(10.5f, 12.9f)
        lineTo(8.8f, 21.1f)
        lineTo(18.9f, 10.5f)
        lineTo(13.6f, 10.5f)
        close()
    }
    val detail = Path().apply {
        moveTo(if (accepted || sent) 17.7f else 18.5f, if (accepted || sent) 4.4f else 5.2f)
        lineTo(if (accepted || sent) 21.4f else 20.5f, if (accepted || sent) 7.8f else 7.2f)
    }
    val facet = if (!accepted) null else Path().apply {
        moveTo(10.5f, 12.9f); lineTo(13.6f, 10.5f); lineTo(18.9f, 10.5f); lineTo(8.8f, 21.1f); close()
    }
    return SignalDesign(body, detail, facet)
}
