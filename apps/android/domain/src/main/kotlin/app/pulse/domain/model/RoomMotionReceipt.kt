package app.pulse.domain.model

/** A presentation hint only. Created after durable acknowledgement of a local operation. */
data class RoomMotionReceipt(
    val owner: String, val room: String, val topic: String?, val message: String, val localCreatedAtMs: Long,
)

fun Message.allowsOrdinaryRoomMotion():Boolean =
    deletedAt==null && threadRootId==null && !viewOnce && !anon && mask==null && !viaAutomation &&
        integrationLabel==null && payload==null && kind in setOf(Message.Kind.TEXT,Message.Kind.IMAGE,Message.Kind.VOICE,
            Message.Kind.FILE,Message.Kind.POLL,Message.Kind.STICKER,Message.Kind.LOCATION)
