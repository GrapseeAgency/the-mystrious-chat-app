package app.pulse.domain.model

import app.pulse.protocol.PulseWave7Logic

/** Distinguish a note marker from an exact, authorized displayable note.
 * Never degrade a known private note to an ordinary text row. */
val Message.hasWhisperlineMarker: Boolean
    get() = PulseWave7Logic.hasWhisperlineMarker(kind.name, payload)

fun Message.mayPresentWhisperline(inPrivateConversation: String?, now: Long = System.currentTimeMillis()): Boolean =
    !inPrivateConversation.isNullOrBlank() && inPrivateConversation == conversationId && id.isNotBlank() &&
        !id.startsWith(TEMP_MESSAGE_PREFIX) && kind == Message.Kind.TEXT && !isDeleted &&
        authorId.isNotBlank() && authorId != "system" && poll == null && !viewOnce && imagePath == null && filePath == null && audioPath == null && fileName == null && !anon && !hasUnrevealedMask && hasLiveInteractionDeadline(now) &&
        PulseWave7Logic.receiptBoundEffect(payload) == "whisperline"

/** An owner's queued carrier is not a failed or confirmed interaction. It never exposes the body. */
fun Message.queuedInteractionLabel(viewer: String?, now: Long = System.currentTimeMillis()): String? {
    if (viewer.isNullOrBlank() || viewer != authorId || !id.startsWith(TEMP_MESSAGE_PREFIX) ||
        kind != Message.Kind.TEXT || isDeleted || viewOnce || anon || mask != null || poll != null ||
        imagePath != null || filePath != null || audioPath != null || fileName != null ||
        !hasLiveInteractionDeadline(now)) return null
    return when (PulseWave7Logic.receiptBoundEffect(payload)) {
        "whisperline" -> "Whisperline queued"
        "magic" -> "Magic message queued"
        "explosive" -> "Explosive letters queued"
        "soundword" -> "SoundWord queued"
        "emoji_pop" -> "Explosive emoji queued"
        "emoji_burst" -> "Reaction object queued"
        else -> null
    }
}

/** Conceal an invalid/private-looking wire row instead of mounting sensors, art, or a raw
 * label. The separate Whisperline check additionally needs a confirmed active direct room. */
fun Message.unavailableInteraction(now: Long = System.currentTimeMillis()): String? {
    val marker = PulseWave7Logic.declaredInteraction(kind.name, payload) ?: return null
    if (marker == "unreadable") return "Message details unavailable"
    val exact = kind == Message.Kind.TEXT && poll == null && conversationId.isNotBlank() &&
        authorId.isNotBlank() && authorId != "system" && id.isNotBlank() &&
        !id.startsWith(TEMP_MESSAGE_PREFIX) && !isDeleted && !viewOnce && !anon && !hasUnrevealedMask && imagePath == null && filePath == null && audioPath == null &&
        fileName == null && hasLiveInteractionDeadline(now) && PulseWave7Logic.receiptBoundEffect(payload) == marker &&
        (marker != "emoji_burst" || PulseWave7Logic.isReactionObjectBody(body)) &&
        (marker != "emoji_pop" || body in PulseWave7Logic.popEmoji) &&
        (marker != "soundword" || body.isNotBlank())
    if (exact) return null
    return when (marker) {
        "whisperline" -> "Private note unavailable"
        "magic" -> "Magic message unavailable"
        "explosive" -> "Explosive letters unavailable"
        "soundword" -> "SoundWord unavailable"
        "emoji_pop" -> "Explosive emoji unavailable"
        else -> "Reaction object unavailable"
    }
}

/** A malformed supplied deadline is not the absence of a deadline. */
private fun Message.hasLiveInteractionDeadline(now: Long): Boolean =
    expiresAtEpochMs?.let { it > now } ?: (expiresAtRaw == null)

/** Detached actions do not know which reader opened a covered message. A valid
 * reaction object may still be copied as text; it is never a private note. */
val Message.allowsDetachedInteractionBody: Boolean
    get() = when (PulseWave7Logic.declaredInteraction(kind.name, payload)) {
        null -> true
        "soundword", "emoji_pop", "emoji_burst" -> unavailableInteraction() == null
        else -> false
    }

/** Valid Magic/Explosive messages retain their interaction when deliberately
 * forwarded. A Whisperline never leaves its DM, even after it was read. */
fun Message.mayPrepareForward(now: Long = System.currentTimeMillis()): Boolean =
    id.isNotBlank() && !id.startsWith(TEMP_MESSAGE_PREFIX) && !isDeleted && !viewOnce &&
        !hasUnrevealedMask && expiresAtEpochMs == null && expiresAtRaw == null &&
        !hasWhisperlineMarker && unavailableInteraction(now) == null

/** Re-read the exact row before materializing its text in the system clipboard:
 * an open action sheet is not proof that the source or its lifetime survived. */
fun Message.mayCopyReviewedBody(reviewed: Message, viewer: String?, now: Long = System.currentTimeMillis()): Boolean =
    !viewer.isNullOrBlank() && id.isNotBlank() && id == reviewed.id && conversationId == reviewed.conversationId &&
        authorId == reviewed.authorId && createdAt == reviewed.createdAt && editedAt == reviewed.editedAt &&
        kind == reviewed.kind && body == reviewed.body && payload == reviewed.payload && viewOnce == reviewed.viewOnce &&
        expiresAtEpochMs == reviewed.expiresAtEpochMs && expiresAtRaw == reviewed.expiresAtRaw &&
        mask == reviewed.mask && anon == reviewed.anon && !isDeleted && !reviewed.isDeleted && hasLiveInteractionDeadline(now) &&
        (!viewOnce || authorId == viewer) && allowsDetachedInteractionBody
