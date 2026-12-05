package app.pulse.ui

import java.time.Duration
import java.time.LocalTime
import java.time.ZonedDateTime

/** Presentation only. The viewing device's clock never leaves this layer. */
internal enum class ProfileDayPhase {
    Morning, Daylight, Dusk, Night;

    companion object {
        fun forHour(hour: Int): ProfileDayPhase = when (hour) {
            in 7..9 -> Morning
            in 10..16 -> Daylight
            in 17..19 -> Dusk
            else -> Night
        }

        fun millisUntilNext(now: ZonedDateTime): Long {
            val today = now.toLocalDate()
            val zone = now.zone
            val target = sequenceOf(7, 10, 17, 20)
                .map { today.atTime(LocalTime.of(it, 0)).atZone(zone) }
                .firstOrNull { it.toInstant().isAfter(now.toInstant()) }
                ?: today.plusDays(1).atTime(7, 0).atZone(zone)
            return Duration.between(now.toInstant(), target.toInstant()).toMillis().coerceAtLeast(1)
        }
    }
}
