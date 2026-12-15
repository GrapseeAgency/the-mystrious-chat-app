package app.pulse.ui.media

import androidx.compose.ui.geometry.Offset
import kotlin.math.exp

/** In-memory last-touch estimator. These local numbers never belong to a message payload. */
internal class TouchKinetics(initial: Offset, initialMillis: Long) {
    private var point = initial
    private var at = initialMillis
    private var smoothed = Offset.Zero

    fun move(next: Offset, now: Long, limit: Float): Offset {
        val elapsed = now - at
        if (elapsed <= 0) return smoothed
        val transient = if (elapsed > 105) Offset.Zero else (next - point) * (1000f / elapsed.toFloat())
        val cap = limit.coerceAtLeast(1f)
        val length = transient.getDistance()
        val bounded = if (length > cap) transient * (cap / length) else transient
        val weight = 1f - exp(-elapsed.toFloat() / 24f)
        smoothed = smoothed * (1f - weight) + bounded * weight
        point = next
        at = now
        return smoothed
    }

    fun release(now: Long): Offset =
        if (now - at > 86) Offset.Zero else smoothed * exp(-(now - at).coerceAtLeast(0).toFloat() / 57f)
}

/** A damped return with the actual release velocity, not a canned easing from a fixed origin. */
internal data class ContactReturn(val from: Offset, val velocity: Offset, val rate: Float, val serial: Any = Any()) {
    fun displacement(seconds: Float): Offset =
        (from + (velocity + from * rate) * seconds) * exp(-rate * seconds)
}
