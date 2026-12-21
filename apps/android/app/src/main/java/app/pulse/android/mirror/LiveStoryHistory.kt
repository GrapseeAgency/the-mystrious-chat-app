package app.pulse.android.mirror

import app.pulse.domain.model.StoryGroup

/** A projection of the current signed live feed, not a local viewing log. The
 * timestamp is publication time: the transport doesn't return when I watched. */
internal enum class StoryHistoryLane(val title: String) { Yours("Yours"), Viewed("Viewed") }

internal data class StoryHistoryEntry(
    val id: String, val author: String, val byline: String, val kind: String, val caption: String,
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
            StoryHistoryEntry(story.id, author.id, if (group.mine) "You" else author.name.ifBlank { "Story author" },
                if (story.isVideo) "Video" else if (story.isImage) "Photo" else "Text",
                story.caption.trim(), story.createdAtEpochMs, story.expiresAtEpochMs)
        }
    }.sortedWith(compareByDescending<StoryHistoryEntry> { it.posted }.thenBy { it.id })
}

/** Replaying history is one exact live item, not an author's first surviving item.
 * The ordinary viewer still obtains its own short-lived presentation permission. */
internal data class StoryHistoryTarget(val viewer:String,val author:String,val id:String,val lane:StoryHistoryLane) {
    fun reviewed(groups:List<StoryGroup>,currentViewer:String,now:Long):StoryGroup? {
        if(currentViewer!=viewer || viewer.isBlank() || author.isBlank() || id.isBlank())return null
        val group=groups.singleOrNull{it.user?.id==author} ?: return null
        if(group.mine!=(author==viewer) || group.mine!=(lane==StoryHistoryLane.Yours))return null
        val item=group.stories.singleOrNull{it.id==id} ?: return null
        if(item.createdAtEpochMs<=0 || item.createdAtEpochMs>=item.expiresAtEpochMs || item.expiresAtEpochMs<=now ||
            (!group.mine && !item.viewedByMe))return null
        return group.copy(stories=listOf(item),allSeen=item.viewedByMe)
    }
}
