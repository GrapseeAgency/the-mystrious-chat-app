package app.pulse.feature.chat

import app.pulse.domain.repository.PulseRepository
import app.pulse.ui.media.ReviewedLocationPin

/** Signer plus the originally reviewed route; no coordinates persist before Send. */
class RoomPinReview private constructor(
    private val receiver: PulseRepository,
    private val epoch: String,
    val roomId: String,
    val topicId: String?,
    private val replyId: String?,
) {
    private val operationId = java.util.UUID.randomUUID().toString()

    fun current(repository: PulseRepository): Boolean =
        receiver.attachmentSessionKey() == epoch && repository.attachmentSessionKey() == epoch

    suspend fun enqueue(repository: PulseRepository, pin: ReviewedLocationPin, label: String, isPresented: () -> Boolean) =
        receiver.queueReviewedRoomPin(roomId, operationId, pin.lat, pin.lng, label, topicId, replyId) {
            current(repository) && pin.stillFresh() && isPresented()
        }

    companion object {
        fun begin(repository: PulseRepository, roomId: String, topicId: String?, replyId: String?): RoomPinReview? {
            if (replyId?.startsWith("local_") == true) return null
            val signed = repository.boundRoomPin(roomId) ?: return null
            val epoch = signed.attachmentSessionKey() ?: return null
            if (repository.attachmentSessionKey() != epoch) return null
            return RoomPinReview(signed, epoch, roomId, topicId, replyId)
        }
    }
}
