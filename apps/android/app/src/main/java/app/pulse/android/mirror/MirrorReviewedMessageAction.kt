package app.pulse.android.mirror

import app.pulse.domain.model.Message

/** Re-check the message that the owner reviewed rather than deleting a replacement. */
internal fun Message.matchesReviewedDeletion(reviewed: Message, viewer: String, room: String, now: Long = System.currentTimeMillis()): Boolean =
    viewer.isNotBlank() && room.isNotBlank() && authorId == viewer && reviewed.authorId == viewer &&
    conversationId == room && reviewed.conversationId == room && id == reviewed.id &&
    !id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) && !isDeleted && !reviewed.isDeleted &&
    createdAt == reviewed.createdAt && editedAt == reviewed.editedAt && topicId == reviewed.topicId &&
    threadRootId == reviewed.threadRootId && kind == reviewed.kind && body == reviewed.body &&
    payload == reviewed.payload && imagePath == reviewed.imagePath && audioPath == reviewed.audioPath &&
    filePath == reviewed.filePath && fileSize == reviewed.fileSize && fileName == reviewed.fileName &&
    durationMs == reviewed.durationMs && mask == reviewed.mask && anon == reviewed.anon &&
    viewOnce == reviewed.viewOnce && expiresAtRaw == reviewed.expiresAtRaw && expiresAtEpochMs == reviewed.expiresAtEpochMs &&
    (expiresAtEpochMs?.let { it > now } ?: (expiresAtRaw == null))
