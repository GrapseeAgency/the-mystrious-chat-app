package app.pulse.protocol

import kotlinx.serialization.Serializable

@Serializable
data class NativePublicMaskDto(val id: String, val alias: String, val avatar: String)

@Serializable
data class NativeMaskSessionDto(
    val id: String,
    val avatar: String,
    val alias: String,
    val startedAt: String,
    val endedAt: String? = null,
    val revealedAt: String? = null,
)

@Serializable
data class NativeMaskSessionsDto(
    val ownerId: String,
    val roomId: String,
    val sessions: List<NativeMaskSessionDto>? = null,
    val session: NativeMaskSessionDto? = null,
    val replayed: Boolean? = null,
    val nextBefore: String? = null,
    val startClientId: String? = null,
    val transportAvailable: Boolean? = null,
    val retiredStartClientId: String? = null,
    val maskVersion: String? = null,
    val audienceEligible: Boolean? = null,
)

@Serializable
data class NativeMaskRevealReference(val messageId: String, val sessionId: String)

@Serializable
data class NativeMaskRevealProof(
    val messageId: String,
    val sessionId: String,
    val revealedAt: String,
    val authorId: String? = null,
    val authorName: String,
)

@Serializable
data class NativeMaskRevealEnvelope(
    val version: Int,
    val viewerId: String,
    val roomId: String,
    val proofs: List<NativeMaskRevealProof>,
)
