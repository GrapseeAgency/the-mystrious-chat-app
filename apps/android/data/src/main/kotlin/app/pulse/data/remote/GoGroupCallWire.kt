package app.pulse.data.remote

import app.pulse.domain.model.CallKind
import app.pulse.domain.model.GroupCallMember
import app.pulse.domain.model.GroupCallProbe
import app.pulse.domain.model.GroupCallSignalData
import kotlinx.serialization.Serializable
import kotlinx.serialization.SerializationException

private val identityPattern = Regex("^[a-zA-Z0-9_-]{16,128}$")
private val modes = setOf("voice", "video")

internal fun GoGroupState.verify(room: String): GoGroupState = apply {
    if (conversationId != room || kind !in modes || members.size > 8 ||
        members.map { it.id }.distinct().size != members.size ||
        members.any { it.id.isBlank() || !identityPattern.matches(it.participantVersion.orEmpty()) } ||
        (if (members.isEmpty()) callId.isNotEmpty() else
            !identityPattern.matches(callId) || (startedAt ?: -1) < 0 || hostId != members.first().id)
    ) throw SerializationException("Invalid group call state")
}

@Serializable
internal data class GoGroupState(
    val conversationId: String,
    val callId: String,
    val kind: String,
    val hostId: String? = null,
    val startedAt: Long? = null,
    val members: List<GroupCallMember>,
) {
    fun asProbe() = GroupCallProbe(callId.takeIf { it.isNotBlank() }, CallKind.of(kind), startedAt, members)
    fun asSignal() = GroupCallSignalData("gcall:state", callId = callId,
        conversationId = conversationId, kind = CallKind.of(kind), hostId = hostId, startedAt = startedAt, members = members)
}

@Serializable
internal data class GoGroupStateReceipt(val ownerId: String, val version: Int, val state: GoGroupState)

@Serializable
internal data class GoGroupAck(
    val ownerId: String, val version: Int, val conversationId: String, val callId: String,
    val joinAttemptId: String, val accepted: Boolean, val event: String? = null, val state: GoGroupState? = null,
) {
    fun verify(owner: String, room: String, expectedCall: String, attempt: String, signal: String?) = apply {
        val valid = if (signal == "gcall:join") {
            state?.verify(room)?.let { it.callId == callId && it.members.any { m ->
                m.id == owner && m.participantVersion == attempt
            } } == true
        } else callId == expectedCall && state == null
        if (ownerId != owner || version != 1 || conversationId != room || joinAttemptId != attempt ||
            !accepted || event != signal || !valid) throw SerializationException("Group call acknowledgement was not confirmed")
    }
}

@Serializable
internal data class GoGroupPeerSignal(
    val conversationId: String, val callId: String, val kind: String, val from: String, val to: String,
    val senderVersion: String, val recipientVersion: String,
    val sdp: String? = null, val candidate: String? = null, val sdpMid: String? = null, val sdpMLineIndex: Int? = null,
) {
    fun asSignal(event: String) = GroupCallSignalData(event, callId = callId, conversationId = conversationId,
        from = from, to = to, kind = CallKind.of(kind), sdp = sdp, candidate = candidate, sdpMid = sdpMid, sdpMLineIndex = sdpMLineIndex)
}

@Serializable
internal data class GoGroupEvent(val seq: Long, val event: String, val payload: GoGroupPeerSignal)

@Serializable
internal data class GoGroupFeed(
    val ownerId: String, val version: Int, val joinAttemptId: String, val state: GoGroupState,
    val signals: List<GoGroupEvent>, val nextCursor: Long, val hasMore: Boolean,
    val requestedAfter: Long? = null,
) {
    fun verify(owner: String, room: String, call: String, attempt: String, after: Long) = apply {
        state.verify(room)
        if (ownerId != owner || version != 1 || joinAttemptId != attempt || state.callId != call ||
            (requestedAfter != null && requestedAfter != after) || state.members.none { it.id == owner && it.participantVersion == attempt } ||
            signals.size > 64 || (hasMore && signals.size != 64)) {
            throw SerializationException("Group call feed identity was not confirmed")
        }
        val roster = state.members.associate { it.id to it.participantVersion }
        var cursor = after
        for (item in signals) {
            val p = item.payload
            val validPayload = when (item.event) {
                "gcall:offer", "gcall:answer" -> p.sdp?.startsWith("v=0") == true
                "gcall:ice" -> p.candidate?.startsWith("candidate:") == true
                else -> false
            }
            if (item.seq <= cursor || p.conversationId != room || p.callId != call || p.kind != state.kind ||
                p.from == owner || p.to != owner || p.recipientVersion != attempt ||
                roster[p.from] != p.senderVersion || !validPayload) throw SerializationException("Invalid group call peer signal")
            cursor = item.seq
        }
        if (nextCursor != cursor) throw SerializationException("Invalid group call cursor")
    }
}

@Serializable
internal data class GoGroupRing(
    val conversationId: String, val callId: String, val kind: String, val title: String,
    val expiresAt: String, val caller: GroupCallMember,
) {
    fun asSignal() = GroupCallSignalData("gcall:ring", callId = callId, conversationId = conversationId, from = caller.id,
        kind = CallKind.of(kind), title = title, expiresAt = expiresAt, callerName = caller.name,
        callerColor = caller.color, callerAvatar = caller.avatar)
    fun ended() = GroupCallSignalData("gcall:ended", callId = callId, conversationId = conversationId)
}

@Serializable
internal data class GoGroupRings(val ownerId: String, val version: Int, val rings: List<GoGroupRing>, val complete: Boolean? = null) {
    val confirmsAbsence: Boolean get() = complete ?: (rings.size < 20)
    fun verify(owner: String) = apply {
        if (ownerId != owner || version != 1 || rings.size > 20 ||
            rings.map { it.callId }.distinct().size != rings.size || rings.any {
                !it.conversationId.startsWith("g_") || !identityPattern.matches(it.callId) ||
                it.kind !in modes || it.caller.id.isBlank() || it.caller.id == owner ||
                app.pulse.domain.sync.messageExpiryEpochMs(it.expiresAt) == null
            }) throw SerializationException("Invalid group call rings")
    }
}
