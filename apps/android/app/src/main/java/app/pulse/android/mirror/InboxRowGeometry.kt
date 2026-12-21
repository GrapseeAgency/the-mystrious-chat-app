package app.pulse.android.mirror

/** All dimensions are pixels supplied by the mounted Compose row, after padding, avatar and insets. */
internal data class InboxRowChannels(val stacked: Boolean, val titleWidth: Int, val previewWidth: Int)

internal fun inboxRowChannels(width: Int, clock: Int, marks: Int, gap: Int, readingFloor: Int): InboxRowChannels {
    fun free(trailing: Int) = if (trailing > 0) (width - trailing - gap).coerceAtLeast(0) else width
    val title = free(clock)
    val preview = free(marks)
    return if (minOf(title, preview) < readingFloor) InboxRowChannels(true, width, width)
    else InboxRowChannels(false, title, preview)
}

/** Reserve a passage for the actual message, even when a sender or draft prefix is extremely long. */
internal fun inboxPreviewPrefixCap(lane: Int): Int = lane / 3
