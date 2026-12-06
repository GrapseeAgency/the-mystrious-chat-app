package app.pulse.core.result

/** Server-bound retirement, not a successful read and not inferred from status. */
data class ReadRetirement(val version: Int, val userId: String, val conversationId: String,
    val messageId: String, val readIntent: String) {
    fun matches(owner: String, room: String, message: String, intent: String): Boolean =
        version == 1 && owner.isNotBlank() && room.isNotBlank() && message.isNotBlank() && intent.isNotBlank() &&
            userId == owner && conversationId == room && messageId == message && readIntent == intent
}

data class GroupCallAdmissionRetirement(
    val ownerId: String, val conversationId: String, val callId: String,
    val joinAttemptId: String, val requestedAfter: Long, val reason: String,
) {
    fun confirms(owner: String, room: String, call: String, attempt: String, after: Long): Boolean =
        ownerId == owner && conversationId == room && callId == call && joinAttemptId == attempt &&
            requestedAfter == after && reason in setOf("call_ended", "admission_ended")
}

data class DeleteItemRefusal(val ownerId:String,val roomId:String,val messageId:String,val reason:String)
fun PulseResult.Failure.confirmedDeleteItemRefusal(owner:String,room:String,id:String):String? {
    val proof=deletionRefusal ?: return null
    if(code!="message_delete_item_refused" || proof.ownerId!=owner || proof.roomId!=room || proof.messageId!=id)return null
    return proof.reason.takeIf{(it=="window_closed" && status==403)||(it=="expired" && status==410)}
}

/** Only an authenticated refusal can retire the exact unused audio upload. */
data class ProfileAudioExpiry(val ownerId: String, val path: String, val mediaType: String, val uploadKey: String, val digest: String) {
    fun matches(owner: String, key: String, bytes: ByteArray, expectedPath: String?): Boolean {
        if (ownerId != owner || uploadKey != key || mediaType != "audio/wav" ||
            !path.matches(Regex("[a-f0-9]{32}[.]wav")) ||
            (expectedPath != null && path != expectedPath.removePrefix("/api/uploads/"))) return false
        return digest == java.security.MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
    }
}

class UnusedProfileAudioExpired(val proof: ProfileAudioExpiry) : IllegalStateException("The unused audio upload expired.")

/** A refusal scoped to an upload or publication; an HTTP status alone proves neither. */
data class StoryUploadExpiry(
    val ownerId: String, val path: String, val mediaType: String,
    val uploadKey: String?, val digest: String?, val publicationId: String?,
)

fun PulseResult.Failure.provesStoryUploadExpiry(owner: String, key: String, mime: String, bytes: ByteArray): Boolean {
    val proof = storyUploadExpiry ?: return false
    if (status != 410 || code != "story_upload_expired" || proof.publicationId != null ||
        proof.ownerId != owner || proof.uploadKey != key || proof.mediaType != mime) return false
    val extension = if (mime == "video/mp4") "mp4" else if (mime == "image/jpeg") "jpg" else return false
    if (!proof.path.matches(Regex("[a-f0-9]{32}[.]" + extension))) return false
    val digest = java.security.MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
    return proof.digest == digest
}

fun PulseResult.Failure.provesStoryPublicationUploadExpiry(owner: String, id: String, path: String?): Boolean {
    val proof = storyUploadExpiry ?: return false
    val raw = path?.removePrefix("/api/uploads/") ?: return false
    val extension = when (proof.mediaType) {
        "video/mp4" -> "mp4"
        "image/jpeg" -> "jpg"
        "image/png" -> "png"
        "image/webp" -> "webp"
        else -> return false
    }
    return status == 410 && code == "story_upload_expired" && proof.ownerId == owner &&
        proof.publicationId == id && proof.uploadKey == null && proof.digest == null &&
        proof.path == raw && raw.matches(Regex("[a-f0-9]{32}[.]" + extension))
}

/**
 * Railway-oriented error envelope shared by every Pulse layer.
 * `Failure.kind` maps 1:1 to the web API's error semantics (403 blocked pair,
 * 429 slow-mode, 404 gone, etc.) so native surfaces can show identical copy.
 */
sealed interface PulseResult<out T> {
    data class Success<T>(val value: T) : PulseResult<T>
    data class Failure(
        val kind: Kind,
        val message: String? = null,
        /** Machine code from the wire body (e.g. "username_taken") - null when absent. */
        val code: String? = null,
        /** Server-suggested alternative (username_taken flow). */
        val suggestion: String? = null,
        /** Raw HTTP status (409 name-clash vs username-taken branches need it). */
        val status: Int? = null,
        /**
         * Slow-mode window (R44/F-MS-20): seconds the server asked us to wait
         * on a 429 - parsed from the body's `retryAfter` (web ApiError.retryAfter
         * parity, src/lib/pulse-utils.ts). null = not a 429 / header absent.
         */
        val retryAfter: Int? = null,
        /** Echoed operation ID on a terminal receipt, never inferred from HTTP status alone. */
        val receiptClientId: String? = null,
        val readRetirement: ReadRetirement? = null,
        val storyUploadExpiry: StoryUploadExpiry? = null,
        val deletionRefusal: DeleteItemRefusal? = null,
        val profileAudioExpiry: ProfileAudioExpiry? = null,
        val groupCallRetirement: GroupCallAdmissionRetirement? = null,
    ) : PulseResult<Nothing> {
        fun retiresRead(owner: String, room: String, message: String, intent: String): Boolean =
            status in setOf(403, 404, 410) && readRetirement?.matches(owner, room, message, intent) == true
        // These refusals may be specific to one observation. They do not
        // authorize deletion, but must not poison every other room's replay.
        fun allowsFollowingReadObservation(): Boolean =
            kind != Kind.AUTH && kind != Kind.RATE_LIMITED && status in setOf(400, 403, 404, 409, 410, 422)

        enum class Kind { NETWORK, AUTH, FORBIDDEN, RATE_LIMITED, NOT_FOUND, VALIDATION, SERVER, UNKNOWN }
    }

    companion object {
        /** Map HTTP status → Failure kind (wire parity with the web client). */
        fun fromHttp(status: Int, message: String? = null): Failure = Failure(
            when (status) {
                401 -> Failure.Kind.AUTH
                403 -> Failure.Kind.FORBIDDEN
                404 -> Failure.Kind.NOT_FOUND
                422 -> Failure.Kind.VALIDATION
                429 -> Failure.Kind.RATE_LIMITED
                in 500..599 -> Failure.Kind.SERVER
                else -> Failure.Kind.UNKNOWN
            },
            message,
        )
    }
}

inline fun <T, R> PulseResult<T>.map(transform: (T) -> R): PulseResult<R> = when (this) {
    is PulseResult.Success -> PulseResult.Success(transform(value))
    is PulseResult.Failure -> this
}
