package app.pulse.data.remote

import app.pulse.protocol.PulseJson
import app.pulse.protocol.VoicePeerDto
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.longOrNull

internal val goRoomId = Regex("[a-zA-Z0-9_-]{1,128}")
internal val goRoomAttempt = Regex("[a-f0-9]{32}")

@Serializable
internal data class GoRoomAck(
    val version: Int, val ownerId: String, val conversationId: String,
    val attempt: String, val instance: String, val event: String, val order: Long, val active: Boolean,
    val voicePlaneVersion: Int? = null,
    val stageHostReviewVersion: Int? = null,
    val stageRetired: Boolean = false,
) {
    fun confirmed(owner: String, room: String, join: String, gateway: String?, name: String, number: Long, restoringStage: Boolean = false) = apply {
        require(version == 1 && (voicePlaneVersion == null || voicePlaneVersion == 1) &&
            (stageHostReviewVersion == null || stageHostReviewVersion == 1) &&
            (!stageRetired || restoringStage && gateway != null && name == "stage:join" && stageHostReviewVersion == 1) && ownerId == owner && conversationId == room && attempt == join &&
            goRoomAttempt.matches(instance) && (gateway == null || instance == gateway) && event == name && order == number)
    }
}

@Serializable
internal data class GoRoomPeer(val id: String, val userId: String, val name: String, val username: String,
    val color: String, val joinedAt: Long, val admission: String) {
    fun voicePeer() = VoicePeerDto(userId, name, username, color, joinedAt)
}

@Serializable
internal data class GoRoomEvent(val cursor: Long, val event: String, val payload: JsonObject)

@Serializable
internal data class GoRoomPage(
    val version: Int, val ownerId: String, val conversationId: String, val attempt: String, val instance: String,
    val voiceJoined: Boolean, val spaceJoined: Boolean, val stageEnded: Boolean, val voice: List<GoRoomPeer>,
    val talking: List<String>, val stage: JsonObject?, val space: List<JsonObject>,
    val events: List<GoRoomEvent>, val next: Long, val revision: Long,
) {
    fun confirmed(owner: String, room: String, join: String, gateway: String, after: Long, since: Long) = apply {
        require(version == 1 && ownerId == owner && conversationId == room && attempt == join &&
            instance == gateway && next in after..(1L shl 53) && revision in since..(1L shl 53))
        require(voice.size <= 20 && talking.size <= 20 && space.size <= 20 && events.size <= 12)
        val ids = voice.map { it.userId }.toSet()
        require(ids.size == voice.size && voice.all { it.id == it.userId && goRoomId.matches(it.userId) && it.name.isNotBlank() &&
            it.admission.matches(Regex("[a-f0-9]{32}:[1-9][0-9]{0,15}")) })
        require(if (voiceJoined) owner in ids else voice.isEmpty() && events.isEmpty())
        require(talking.distinct().size == talking.size && talking.all { it in ids })
        require(stage == null || !stageEnded && stage["conversationId"] == JsonPrimitive(room))
        require(if (spaceJoined) space.any { it["id"] == JsonPrimitive(owner) } else space.isEmpty())
        var prior = after
        for (row in events) {
            require(row.cursor in (prior + 1)..next && row.payload["conversationId"] == JsonPrimitive(room))
            val origin = (row.payload["userId"] as? JsonPrimitive)?.contentOrNull
            require(origin != null && origin in ids)
            when (row.event) {
                "voice:chunk" -> {
                    require(origin != owner)
                    val seq = (row.payload["seq"] as? JsonPrimitive)?.longOrNull
                    val audio = (row.payload["data"] as? JsonPrimitive)?.contentOrNull
                    require(seq != null && seq in 1L..(1L shl 53) && audio != null && audio.length in 4..10668)
                }
                "voice:transcript" -> {
                    val transcript = (row.payload["text"] as? JsonPrimitive)?.contentOrNull
                    require(transcript != null && transcript.isNotBlank() && transcript.length <= 560)
                }
                else -> error("Unrecognized live room event")
            }
            prior = row.cursor
        }
    }
}
