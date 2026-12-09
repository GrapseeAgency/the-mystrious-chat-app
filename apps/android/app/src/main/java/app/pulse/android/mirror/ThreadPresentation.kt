package app.pulse.android.mirror

import app.pulse.domain.model.Message
import app.pulse.domain.sync.interactionPreview

internal fun threadMessageLabel(message: Message): String = when {
    message.isDeleted -> "Message deleted"
    message.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true -> "Message expired"
    message.viewOnce -> "View-once message"
    else -> message.interactionPreview ?: message.body.ifBlank { "(media)" }
}

internal fun threadAuthorLabel(message: Message): String =
    message.displayAuthorName

/** One parent row precedes replies. A missing/expired/deleted target is not index zero. */
internal fun threadJumpIndex(replies: List<Message>, root: Message, target: String, now: Long): Int? =
    app.pulse.domain.sync.threadReplyTargetIndex(replies, root, target, now)?.plus(1)
