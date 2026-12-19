package app.pulse.android.mirror

/** Presentation only. A temporary row cannot promote itself to a receipt
 * while its outbox is loading; a canonical server row proves Sent, not delivery. */
internal enum class MirrorReceipt(val isPending: Boolean = false) {
    Pending(true), Queued(true), Rejected(true), Sent, Seen,
}

internal fun mirrorReceiptFor(
    hasLocalId: Boolean,
    localEntry: Boolean,
    rejected: Boolean,
    hasServerId: Boolean,
    exactSeen: Boolean,
): MirrorReceipt? = when {
    hasLocalId && localEntry && rejected -> MirrorReceipt.Rejected
    hasLocalId && localEntry -> MirrorReceipt.Queued
    hasLocalId -> MirrorReceipt.Pending
    !hasServerId -> null
    exactSeen -> MirrorReceipt.Seen
    else -> MirrorReceipt.Sent
}

internal data class MirrorAnchorCorners(val top: Int, val bottom: Int)
internal fun mirrorBubbleCorners(head: Boolean, tail: Boolean): MirrorAnchorCorners =
    MirrorAnchorCorners(top = if (head) 20 else 6, bottom = if (tail) 12 else 6)

internal fun mirrorCanJoinTime(earlierMs: Long, laterMs: Long): Boolean =
    earlierMs > 0 && laterMs >= earlierMs && laterMs - earlierMs <= 5 * 60 * 1000L

/** Replacement of a temporary echo must not impersonate a new append. */
internal fun mirrorOwnTailAppend(own: Boolean, previousTailWasLocal: Boolean, previousTailStillPresent: Boolean): Boolean =
    own && (!previousTailWasLocal || previousTailStillPresent)
