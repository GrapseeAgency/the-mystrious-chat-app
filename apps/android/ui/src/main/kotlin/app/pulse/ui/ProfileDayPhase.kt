package app.pulse.ui

import java.time.Duration
import java.time.LocalTime
import java.time.ZonedDateTime

/** Presentation only. The viewing device's clock never leaves this layer. */
internal enum class ProfileDayPhase {
    Morning, Daylight, Dusk, Night;

    companion object {
        fun forHour(hour: Int): ProfileDayPhase = when (hour) {
            in 5..9 -> Morning
            in 10..16 -> Daylight
            in 17..20 -> Dusk
            else -> Night
        }

        // The night occupies eight civil hours across midnight.
        fun nightFraction(minute: Int): Float =
            ((minute - 21 * 60 + 1440) % 1440 / 480f).coerceIn(0f, 1f)

        fun millisUntilNext(now: ZonedDateTime): Long {
            val today = now.toLocalDate()
            val zone = now.zone
            val target = sequenceOf(5, 10, 17, 21)
                .map { today.atTime(LocalTime.of(it, 0)).atZone(zone) }
                .firstOrNull { it.toInstant().isAfter(now.toInstant()) }
                ?: today.plusDays(1).atTime(5, 0).atZone(zone)
            return Duration.between(now.toInstant(), target.toInstant()).toMillis().coerceAtLeast(1)
        }
    }
}
