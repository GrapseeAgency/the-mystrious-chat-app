package app.pulse.data.repository

import app.pulse.domain.model.Message
import app.pulse.domain.model.mayPrepareForward
import app.pulse.domain.model.TEMP_MESSAGE_PREFIX
import app.pulse.protocol.PulseJson
import kotlinx.serialization.json.*

/** A forward is a new owned message, not a copy of another room's routing,
 * reactions, pin, anonymous identity or delivery metadata. Timed sources do
 * not enter a durable forward queue. */
internal data class ForwardMessagePlan(val message: Message, val kind: String) {
    companion object {
        fun matchesReviewedSource(reviewed: Message, live: Message): Boolean =
            live.id == reviewed.id && live.conversationId == reviewed.conversationId &&
                live.threadRootId == reviewed.threadRootId && live.topicId == reviewed.topicId &&
                live.authorId == reviewed.authorId && live.createdAt == reviewed.createdAt && live.editedAt == reviewed.editedAt &&
                live.kind == reviewed.kind && live.body == reviewed.body && live.payload == reviewed.payload &&
                live.imagePath == reviewed.imagePath && live.audioPath == reviewed.audioPath && live.filePath == reviewed.filePath &&
                live.fileName == reviewed.fileName && live.fileSize == reviewed.fileSize && live.durationMs == reviewed.durationMs &&
                live.expiresAtEpochMs == reviewed.expiresAtEpochMs && live.expiresAtRaw == reviewed.expiresAtRaw && live.mask == reviewed.mask && live.anon == reviewed.anon &&
                live.viewOnce == reviewed.viewOnce && !live.isDeleted && !reviewed.isDeleted

        fun encodeReview(source: Message, forwardedPayload: String?): String = buildJsonObject {
            put("reviewedForwardSource", buildJsonObject {
                put("roomId", source.conversationId)
                put("messageId", source.id)
                put("updatedAt", source.editedAt ?: source.createdAt)
                source.threadRootId?.let { put("parentId", it) }
                source.topicId?.let { put("topicId", it) }
            })
            forwardedPayload?.let { put("reviewedForwardPayload", PulseJson.parseToJsonElement(it).jsonObject) }
        }.toString()

        fun create(source: Message, target: String, owner: String, clientId: String, now: Long): ForwardMessagePlan {
            require(target.isNotBlank() && owner.isNotBlank() && clientId.isNotBlank()) { "A forward destination and owner are required." }
            require(!source.id.startsWith(TEMP_MESSAGE_PREFIX) && !source.viewOnce && !source.isDeleted) { "This message can't be forwarded." }
            require(source.expiresAtEpochMs == null && source.expiresAtRaw == null) { "Disappearing messages stay in their original chat." }
            require(!source.hasUnrevealedMask) { "Masked messages stay in their original conversation." }
            val kind = when (source.kind) {
                Message.Kind.TEXT -> "text"
                Message.Kind.IMAGE -> "image"
                Message.Kind.VOICE -> "audio"
                Message.Kind.FILE -> "file"
                Message.Kind.STICKER -> "sticker"
                Message.Kind.LOCATION -> "location"
                else -> throw IllegalArgumentException("This message type can't be forwarded. Open its original conversation instead.")
            }
            require(source.body.length <= 2000 && (kind != "text" || source.body.isNotBlank())) { "The forwarded text is empty or too long." }
            require(kind != "image" || !source.imagePath.isNullOrBlank()) { "The image is unavailable." }
            require(kind != "audio" || (!source.audioPath.isNullOrBlank() && source.durationMs?.let { it in 1L..600_000L } == true)) {
                "The audio is unavailable."
            }
            require(kind != "file" || (!source.filePath.isNullOrBlank() && !source.fileName.isNullOrBlank() &&
                source.fileSize?.let { it > 0 } == true)) { "The file is unavailable." }
            require(source.mayPrepareForward(now)) { "This private or unavailable message stays in its original chat." }
            val payload = source.payload?.let {
                require(it.length <= 2048) { "Forward metadata is too large." }
                PulseJson.parseToJsonElement(it) as? JsonObject ?: throw IllegalArgumentException("Forward metadata is invalid.")
            }
            require((payload?.get("effect") as? JsonPrimitive)?.contentOrNull != "whisperline") {
                "Whisperline notes stay in their original private chat."
            }
            if (kind == "sticker") {
                val emoji = (payload?.get("emoji") as? JsonPrimitive)?.takeIf { it.isString }?.contentOrNull
                require(!emoji.isNullOrBlank() && emoji.length <= 12) { "The sticker is unavailable." }
            }
            if (kind == "location") {
                val lat = (payload?.get("lat") as? JsonPrimitive)?.takeUnless { it.isString }?.doubleOrNull
                val lng = (payload?.get("lng") as? JsonPrimitive)?.takeUnless { it.isString }?.doubleOrNull
                require(lat != null && lng != null && lat.isFinite() && lng.isFinite() && lat in -90.0..90.0 && lng in -180.0..180.0) { "The location is invalid." }
            }
            return ForwardMessagePlan(Message(
                id = TEMP_MESSAGE_PREFIX + clientId, conversationId = target, authorId = owner, authorName = owner,
                kind = source.kind, body = source.body, createdAt = java.time.Instant.ofEpochMilli(now).toString(),
                imagePath = source.imagePath, audioPath = source.audioPath, durationMs = source.durationMs,
                filePath = source.filePath, fileName = source.fileName, fileSize = source.fileSize, payload = app.pulse.domain.sync.MessageOrigin.forwardPayload(source.payload),
            ), kind)
        }
    }
}
