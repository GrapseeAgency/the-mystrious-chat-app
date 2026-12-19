package app.pulse.android.mirror

import app.pulse.domain.model.StoryGroup

/** A projection of the current signed live feed, not a local viewing log. The
 * timestamp is publication time: the transport doesn't return when I watched. */
internal enum class StoryHistoryLane(val title: String) { Yours("Yours"), Viewed("Viewed") }

internal data class StoryHistoryEntry(
    val id: String, val byline: String, val kind: String, val caption: String,
    val posted: Long, val expires: Long,
)

internal fun liveStoryHistory(groups: List<StoryGroup>, viewer: String, lane: StoryHistoryLane, now: Long): List<StoryHistoryEntry> {
    if (viewer.isBlank()) return emptyList()
    return groups.flatMap { group ->
        val author = group.user ?: return@flatMap emptyList()
        if (author.id.isBlank() || group.mine != (author.id == viewer)) return@flatMap emptyList()
        if (group.mine != (lane == StoryHistoryLane.Yours)) return@flatMap emptyList()
        group.stories.mapNotNull { story ->
            if (story.id.isBlank() || story.expiresAtEpochMs <= now || story.createdAtEpochMs <= 0 ||
                story.createdAtEpochMs >= story.expiresAtEpochMs || (!group.mine && !story.viewedByMe)) return@mapNotNull null
            StoryHistoryEntry(story.id, if (group.mine) "You" else author.name.ifBlank { "Story author" },
                if (story.isVideo) "Video" else if (story.isImage) "Photo" else "Text",
                story.caption.trim(), story.createdAtEpochMs, story.expiresAtEpochMs)
        }
    }.sortedWith(compareByDescending<StoryHistoryEntry> { it.posted }.thenBy { it.id })
}
