package app.pulse.protocol

import kotlinx.serialization.Serializable

enum class ProfilePostSection(val wire: String) {
    Posts("posts"), Replies("replies"), Media("media");

    internal fun admits(note: UpdateNote): Boolean = when (this) {
        Posts -> note.kind != "reply"
        Replies -> note.kind == "reply"
        Media -> note.kind in setOf("post", "quote") && note.media.isNotEmpty()
    }
}

private val authorIdPattern = Regex("[A-Za-z0-9_-]{1,128}")
private fun sequence(value: String): Long? =
    value.toLongOrNull()?.takeIf { it > 0L && it.toString() == value }

data class ProfilePostWindow(val author: String, val section: ProfilePostSection, val before: String? = null) {
    init {
        require(authorIdPattern.matches(author) && (before == null || sequence(before) != null)) {
            "Invalid profile timeline position."
        }
    }

    fun path(): String = "/api/v2/updates/authors/$author/posts?kind=" + section.wire +
        (before?.let { "&before=$it" } ?: "")
}

/** An author timeline is not a viewer's personal Saved collection, recommendation feed, or Spark/Flare graph. */
@Serializable data class ProfilePostPage(
    val authorId: String, val author: UpdateAuthor, val kind: String, val items: List<UpdateNote>,
    val nextBefore: String? = null,
) {
    fun checked(request: ProfilePostWindow): ProfilePostPage {
        val prior = request.before?.let(::sequence) ?: Long.MAX_VALUE
        require(authorId == request.author && author.id == authorId && kind == request.section.wire &&
            items.size <= 30 && items.map { it.id }.distinct().size == items.size &&
            items.all { it.author.id == authorId && it.allowedProjection() && it.followedReply == null && request.section.admits(it) &&
                (if (it.kind == "reply") it.parentId?.let { parent -> parent != it.id && authorIdPattern.matches(parent) } == true else it.parentId == null) } &&
            (nextBefore == null || (items.size == 30 && sequence(nextBefore)?.let { it < prior } == true))) {
            "Profile timeline response did not match the requested profile."
        }
        return this
    }
}
