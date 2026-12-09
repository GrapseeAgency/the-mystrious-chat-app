package app.pulse.domain.model

import app.pulse.protocol.PulseWave7Logic

/** Distinguish a note marker from an exact, authorized displayable note.
 * Never degrade a known private note to an ordinary text row. */
val Message.hasWhisperlineMarker: Boolean
    get() = PulseWave7Logic.hasWhisperlineMarker(kind.name, payload)

fun Message.mayPresentWhisperline(inPrivateConversation: String?, now: Long = System.currentTimeMillis()): Boolean =
    inPrivateConversation != null && inPrivateConversation == conversationId && id.isNotBlank() &&
        !id.startsWith(TEMP_MESSAGE_PREFIX) && kind == Message.Kind.TEXT && !isDeleted &&
        !viewOnce && !anon && !hasUnrevealedMask && (expiresAtEpochMs?.let { it > now } != false) &&
        PulseWave7Logic.receiptBoundEffect(payload) == "whisperline"
