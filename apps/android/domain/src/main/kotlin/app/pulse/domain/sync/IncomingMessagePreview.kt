package app.pulse.domain.sync

import app.pulse.domain.model.Message

data class IncomingMessagePreview(val senderName: String, val body: String)

/** No content disclosure for expired, foreign-room, deleted or single-use rows.
 * Threads retain their separate attention policy; this is a main-room alert. */
fun Message.incomingPreview(viewerId: String?, roomId: String, nowMillis: Long = System.currentTimeMillis()): IncomingMessagePreview? {
    if (viewerId.isNullOrBlank() || conversationId != roomId || isOutgoingFor(viewerId) ||
        id.startsWith("local_") || isDeleted || threadRootId != null || expiresAtEpochMs?.let { it <= nowMillis } == true ||
        (expiresAtRaw != null && expiresAtEpochMs == null)) return null
    return IncomingMessagePreview(displayAuthorName,
        if (viewOnce) "View-once message" else if (expiresAtEpochMs != null) "Disappearing message" else interactionPreview ?: body.ifBlank { "Sent an attachment" })
}

/** A covered effect is not a server-side access restriction. */
val Message.magicGesturePreview: String?
    get() = app.pulse.protocol.PulseWave7Logic.magicGesturePreview(kind.name, payload)

/** A presentation label, not a restriction on access to the message. */
val Message.interactionPreview: String?
    get() = app.pulse.protocol.PulseWave7Logic.interactionPreview(kind.name, payload)


/** Detached mini-chat never exposes the body of a room-only interaction. */
fun Message.miniChatPreview(room: String): String? {
    if (conversationId != room || threadRootId != null || id.startsWith("local_") ||
        expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true ||
        expiresAtRaw != null && expiresAtEpochMs == null) return null
    if (isDeleted) return "Message deleted"
    if (viewOnce) return "View-once message"
    if (expiresAtEpochMs != null) return "Disappearing message"
    interactionPreview?.let { return it }
    if (hasUnrevealedMask || anon) return "Anonymous message"
    return when (kind) {
        Message.Kind.TEXT -> body.take(160)
        Message.Kind.IMAGE -> "Photo"
        Message.Kind.VOICE -> "Voice message"
        Message.Kind.VIDEO -> "Video"
        Message.Kind.FILE -> "File"
        Message.Kind.POLL -> "Poll"
        else -> "Open chat to view"
    }
}
