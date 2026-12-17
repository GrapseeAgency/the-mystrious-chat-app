package app.pulse.protocol

import java.time.Instant
import kotlinx.serialization.Serializable

private val crossId = Regex("[a-zA-Z0-9_-]{1,128}")
private val crossOperation = Regex("[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}")
private val crossCursor = Regex("[a-zA-Z0-9_.-]{1,512}")

data class CrossStarlinkPair(
    val storyId: String,
    val authorId: String,
    val targetStoryId: String,
    val targetAuthorId: String,
    val revision: Long,
) {
    fun validIds() = storyId != targetStoryId && authorId != targetAuthorId &&
        listOf(storyId, authorId, targetStoryId, targetAuthorId).all(crossId::matches)
}

data class CrossStarlinkChoice(val pair: CrossStarlinkPair, val action: String, val operationId: String) {
    fun isValid(owner: String): Boolean = pair.validIds() && pair.authorId == owner &&
        crossOperation.matches(operationId) && when (action) {
            "offer" -> pair.revision == 0L
            "accept" -> pair.revision == 1L
            "revoke" -> pair.revision in 1L..2L
            else -> false
        }
}

@Serializable
data class CrossStarlinkNode(
    val id: String,
    val authorId: String,
    val authorName: String,
    val authorColor: String? = null,
    val label: String,
    val expiresAt: String,
    val revision: Long,
    val state: String,
) {
    fun pair(root: String, rootAuthor: String) = CrossStarlinkPair(root, rootAuthor, id, authorId, revision)
    fun isLive(now: Long) = runCatching { Instant.parse(expiresAt).toEpochMilli() > now }.getOrDefault(false)
    internal fun valid(root: String, rootAuthor: String, now: Long): Boolean =
        pair(root, rootAuthor).validIds() && authorName.isNotBlank() && authorName.length <= 160 &&
            (authorColor?.length ?: 0) <= 24 && label.isNotBlank() && label.length <= 80 && isLive(now) &&
            when (state) {
                "candidate" -> revision == 0L
                "incoming", "outgoing" -> revision == 1L
                "linked" -> revision == 2L
                else -> false
            }
}

@Serializable
data class CrossStarlinkPage(
    val version: Int,
    val viewerId: String,
    val storyId: String,
    val authorId: String,
    val displayForMs: Long,
    val canManage: Boolean,
    val links: List<CrossStarlinkNode>,
    val requests: List<CrossStarlinkNode>,
    val candidates: List<CrossStarlinkNode>,
    val nextCursor: String? = null,
) {
    fun confirmed(viewer: String, root: String, author: String, after: String?): CrossStarlinkPage {
        val all = links + requests + candidates
        val now = System.currentTimeMillis()
        require(version == 1 && viewerId == viewer && storyId == root && authorId == author &&
            canManage == (viewer == author) && displayForMs in 1L..30_000L &&
            all.size <= 36 && all.distinctBy { it.id }.size == all.size &&
            all.all { it.valid(root, author, now) } &&
            links.size <= 3 && links.all { it.state == "linked" } &&
            requests.size <= 8 && requests.all { it.state in setOf("incoming", "outgoing") } &&
            candidates.size <= 24 && candidates.all { it.state == "candidate" } &&
            (nextCursor == null || (crossCursor.matches(nextCursor) && nextCursor != after)) &&
            (canManage || (requests.isEmpty() && candidates.isEmpty() && nextCursor == null))
        ) { "Shared constellation could not be confirmed." }
        return this
    }
}

@Serializable
data class CrossStarlinkReceipt(
    val version: Int,
    val viewerId: String,
    val storyId: String,
    val authorId: String,
    val peerStoryId: String,
    val peerAuthorId: String,
    val action: String,
    val operationId: String,
    val revision: Long,
    val state: String,
) {
    fun confirmed(viewer: String, choice: CrossStarlinkChoice): CrossStarlinkReceipt {
        val p = choice.pair
        require(version == 1 && viewerId == viewer && storyId == p.storyId && authorId == p.authorId &&
            peerStoryId == p.targetStoryId && peerAuthorId == p.targetAuthorId && action == choice.action &&
            operationId == choice.operationId && revision == p.revision + 1 &&
            state == when (action) { "offer" -> "pending"; "accept" -> "active"; "revoke" -> "revoked"; else -> "" }
        ) { "Shared link change could not be confirmed." }
        return this
    }
}

@Serializable
data class CrossStarlinkAuthor(val id: String, val name: String, val color: String? = null)

@Serializable
data class CrossStarlinkOpenReceipt(
    val version: Int,
    val viewerId: String,
    val storyId: String,
    val authorId: String,
    val targetStoryId: String,
    val targetAuthorId: String,
    val revision: Long,
    val validForMs: Int,
    val targetAuthor: CrossStarlinkAuthor,
    val story: StoryItemDto,
) {
    fun confirmed(viewer: String, p: CrossStarlinkPair): CrossStarlinkOpenReceipt {
        val targetPath = "/api/v2/stories/${p.targetStoryId}/media"
        val mediaMatches = when (story.kind) {
            "image" -> story.imagePath == targetPath && story.videoPath == null
            "video" -> story.videoPath == targetPath && story.imagePath == null
            "text" -> story.imagePath == null && story.videoPath == null
            else -> false
        }
        val expiry = runCatching { Instant.parse(story.expiresAt).toEpochMilli() }.getOrDefault(0L)
        require(version == 1 && viewerId == viewer && storyId == p.storyId && authorId == p.authorId &&
            targetStoryId == p.targetStoryId && targetAuthorId == p.targetAuthorId && revision == p.revision &&
            validForMs in 1..8000 && targetAuthor.id == p.targetAuthorId && targetAuthor.name.isNotBlank() &&
            targetAuthor.name.length <= 160 && (targetAuthor.color?.length ?: 0) <= 24 &&
            story.id == p.targetStoryId && mediaMatches && expiry > System.currentTimeMillis()
        ) { "Linked Story could not be confirmed." }
        return this
    }
}
