package app.pulse.domain.model

import app.pulse.protocol.PulseWave7Logic

/** Distinguish a note marker from an exact, authorized displayable note.
 * Never degrade a known private note to an ordinary text row. */
val Message.hasWhisperlineMarker: Boolean
    get() = PulseWave7Logic.hasWhisperlineMarker(kind.name, payload)

fun Message.mayPresentWhisperline(inPrivateConversation: String?, now: Long = System.currentTimeMillis()): Boolean =
    inPrivateConversation != null && inPrivateConversation == conversationId && id.isNotBlank() &&
        !id.startsWith(TEMP_MESSAGE_PREFIX) && kind == Message.Kind.TEXT && !isDeleted &&
        !viewOnce && imagePath == null && filePath == null && audioPath == null && fileName == null && !anon && !hasUnrevealedMask && (expiresAtEpochMs?.let { it > now } != false) &&
        PulseWave7Logic.receiptBoundEffect(payload) == "whisperline"

/** Conceal an invalid/private-looking wire row instead of mounting sensors, art, or a raw
 * label. The separate Whisperline check additionally needs a confirmed active direct room. */
fun Message.unavailableInteraction(now: Long = System.currentTimeMillis()): String? {
    val marker = PulseWave7Logic.declaredInteraction(kind.name, payload) ?: return null
    if (marker == "unreadable") return "Message details unavailable"
    val exact = id.isNotBlank() && !id.startsWith(TEMP_MESSAGE_PREFIX) && !isDeleted && !viewOnce &&
        !anon && !hasUnrevealedMask && imagePath == null && filePath == null && audioPath == null &&
        fileName == null && (expiresAtEpochMs?.let { it > now } != false) && PulseWave7Logic.receiptBoundEffect(payload) == marker
    if (exact) return null
    return when (marker) {
        "whisperline" -> "Private note unavailable"
        "magic" -> "Magic message unavailable"
        "explosive" -> "Explosive letters unavailable"
        else -> "Reaction object unavailable"
    }
}
