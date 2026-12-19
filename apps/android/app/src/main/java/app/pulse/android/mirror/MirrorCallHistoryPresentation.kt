package app.pulse.android.mirror

import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle
import java.util.Locale

internal enum class CallHistoryStage { Loading, Rows, SavedWithError, Empty, Error }

internal fun callHistoryStage(hasRows: Boolean, loading: Boolean, confirmed: Boolean, failed: Boolean): CallHistoryStage =
    when {
        hasRows && failed -> CallHistoryStage.SavedWithError
        hasRows -> CallHistoryStage.Rows
        failed -> CallHistoryStage.Error
        loading || !confirmed -> CallHistoryStage.Loading
        else -> CallHistoryStage.Empty
    }

internal fun callHistoryBelongsTo(owner: String?, caller: String, callee: String): Boolean =
    !owner.isNullOrBlank() && (owner == caller || owner == callee)

internal enum class CallHistoryBucket(val title: String) {
    Today("Today"), Yesterday("Yesterday"), Earlier("Earlier"),
}

internal fun callHistoryBucket(iso: String, today: LocalDate, zone: ZoneId): CallHistoryBucket =
    when (runCatching { Instant.parse(iso).atZone(zone).toLocalDate() }.getOrNull()) {
        today -> CallHistoryBucket.Today
        today.minusDays(1) -> CallHistoryBucket.Yesterday
        else -> CallHistoryBucket.Earlier
    }

internal fun callHistoryStamp(iso: String, today: LocalDate, zone: ZoneId): String? {
    val zoned = runCatching { Instant.parse(iso).atZone(zone) }.getOrNull() ?: return null
    val day = zoned.toLocalDate()
    val time = DateTimeFormatter.ofLocalizedTime(FormatStyle.SHORT)
    return if (day == today || day == today.minusDays(1)) time.format(zoned)
    else DateTimeFormatter.ofLocalizedDateTime(FormatStyle.SHORT).format(zoned)
}

internal fun callHistoryDuration(seconds: Long): String? {
    if (seconds <= 0) return null
    val hours = seconds / 3600
    val minutes = (seconds / 60) % 60
    val remaining = seconds % 60
    return if (hours > 0) String.format(Locale.ROOT, "%d:%02d:%02d", hours, minutes, remaining)
           else String.format(Locale.ROOT, "%d:%02d", minutes, remaining)
}
