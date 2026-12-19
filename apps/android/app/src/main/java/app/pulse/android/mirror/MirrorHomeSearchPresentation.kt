package app.pulse.android.mirror

internal enum class MirrorInboxMessageQueryState { Blank, TooShort, TooLong, Ready }

internal fun mirrorInboxMessageQueryState(trimmed: String): MirrorInboxMessageQueryState = when {
    trimmed.isEmpty() -> MirrorInboxMessageQueryState.Blank
    trimmed.length == 1 -> MirrorInboxMessageQueryState.TooShort
    trimmed.length > 64 -> MirrorInboxMessageQueryState.TooLong
    else -> MirrorInboxMessageQueryState.Ready
}

/** Cursors remain opaque, belong to the current reviewed query/account, and
 * cannot loop back through history. Retry leaves the current page intact. */
internal data class MirrorInboxSearchPosition(
    val cursor: String? = null,
    val previous: List<String?> = emptyList(),
    val attempt: Long = 0,
) {
    fun older(hasMore: Boolean, next: String?): MirrorInboxSearchPosition? {
        if (!hasMore || next.isNullOrBlank() || next == cursor || next in previous) return null
        return MirrorInboxSearchPosition(cursor = next, previous = previous + cursor)
    }

    fun newer(): MirrorInboxSearchPosition? =
        if (previous.isEmpty()) null else MirrorInboxSearchPosition(previous.last(), previous.dropLast(1))

    fun retry(): MirrorInboxSearchPosition = copy(attempt = attempt + 1)
}

internal enum class MirrorInboxMessageSummary { CurrentResults, SavedResults, SavedPageEmpty, MoreHistory, PageUnavailable, LaterPageEmpty, NoMatches }

internal fun mirrorInboxMessageSummary(
    visibleCount: Int,
    cached: Boolean,
    hasMore: Boolean,
    canOpenOlder: Boolean,
    onLaterPage: Boolean,
): MirrorInboxMessageSummary = when {
    visibleCount > 0 -> if (cached) MirrorInboxMessageSummary.SavedResults else MirrorInboxMessageSummary.CurrentResults
    cached -> MirrorInboxMessageSummary.SavedPageEmpty
    hasMore && canOpenOlder -> MirrorInboxMessageSummary.MoreHistory
    hasMore -> MirrorInboxMessageSummary.PageUnavailable
    onLaterPage -> MirrorInboxMessageSummary.LaterPageEmpty
    else -> MirrorInboxMessageSummary.NoMatches
}
