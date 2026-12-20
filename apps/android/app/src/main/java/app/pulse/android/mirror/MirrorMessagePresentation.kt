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

/** What the picker originally displayed. Never retarget a pending stamp to another room,
 * account, topic or quote; selecting the same quote again starts a new selection. */
internal data class MirrorStampDestination(
    val room: String, val owner: String, val session: String,
    val topic: String?, val reply: String?, val replyToken: String?, val anonymous: Boolean,
) {
    fun owns(current: MirrorStampDestination?) = current == this
}

internal enum class MirrorStampOutcome { NotConfirmed, CloseOnly, ConsumeReviewed }
internal fun mirrorStampOutcome(accepted: Boolean, submitted: MirrorStampDestination, current: MirrorStampDestination?) =
    when {
        !accepted -> MirrorStampOutcome.NotConfirmed
        submitted.owns(current) -> MirrorStampOutcome.ConsumeReviewed
        else -> MirrorStampOutcome.CloseOnly
    }

/** Decode through the protocol's tolerant reader: additive metadata must not erase a stored sticker. */
internal fun mirrorStampFromMessage(payload: String?, body: String?): String =
    mirrorStampIdentity(app.pulse.protocol.PulseWave7Logic.stickerPayload(payload)?.emoji, body)

internal fun mirrorStampIdentity(payloadStamp: String?, body: String?): String =
    app.pulse.protocol.stampId(payloadStamp?.takeIf { it.isNotBlank() } ?: body)

internal data class MirrorAnchorCorners(val top: Int, val bottom: Int)
internal fun mirrorBubbleCorners(head: Boolean, tail: Boolean): MirrorAnchorCorners =
    MirrorAnchorCorners(
        top = if (head) 20 else 8,
        bottom = when { !tail -> 8; head -> 16; else -> 15 },
    )

internal fun mirrorCanJoinTime(earlierMs: Long, laterMs: Long): Boolean =
    earlierMs > 0 && laterMs >= earlierMs && laterMs - earlierMs <= 5 * 60 * 1000L

/** Replacement of a temporary echo must not impersonate a new append. */
internal fun mirrorOwnTailAppend(own: Boolean, previousTailWasLocal: Boolean, previousTailStillPresent: Boolean): Boolean =
    own && (!previousTailWasLocal || previousTailStillPresent)

/** Share a predictable grid in action and sticker shelves. First honor the
 * minimum touch width, then distribute the content across balanced rows. */
internal fun mirrorBalancedColumns(
    widthDp: Float,
    itemCount: Int,
    minimumWidthDp: Float,
    gapDp: Float,
    columnCap: Int = Int.MAX_VALUE,
): Int {
    if (itemCount <= 1 || !widthDp.isFinite() || widthDp <= 0f || minimumWidthDp <= 0f) return 1
    val gap = gapDp.coerceAtLeast(0f)
    val fits = ((widthDp + gap) / (minimumWidthDp + gap)).toInt().coerceIn(1, minOf(itemCount, columnCap.coerceAtLeast(1)))
    val rows = (itemCount - 1) / fits + 1
    return (itemCount - 1) / rows + 1
}

/** Opening or jumping to any member exposes the entire reviewed run.
 * A collapsed album never swallows a jump target or just some of its siblings. */
internal fun mirrorAlbumCollapsed(ids: List<String>, expandedIds: Set<String>): Boolean =
    ids.none { it in expandedIds }

/** Modifier.offset resolves a logical offset; gesture detector deltas are physical. */
internal fun mirrorLogicalDrag(physicalPx: Float, rtl: Boolean): Float = if (rtl) -physicalPx else physicalPx

/** The packed-emoji overlay must never hide the live scrolling text field. */
internal fun mirrorDraftArtFits(measuredHeightPx: Int, maxLinesHeightPx: Int, availableHeightPx: Int?): Boolean =
    measuredHeightPx <= maxLinesHeightPx && (availableHeightPx == null || measuredHeightPx <= availableHeightPx)

/** Packed artwork is a read-only decoration. Active keyboards must draw their
 * own text, including marked text, selection and directional cursor feedback. */
internal fun mirrorCanPreviewIdleDraft(focused: Boolean, composing: Boolean, collapsed: Boolean, nonempty: Boolean): Boolean =
    nonempty && !focused && !composing && collapsed

/** A single quiet status row even when both states are present. Never call
 * a queued or rejected operation sent, delivered, or read. */
internal fun mirrorQueueStatusLabel(waiting: Int, rejected: Int): String =
    listOfNotNull(rejected.takeIf { it > 0 }?.let { "$it not sent" },
        waiting.takeIf { it > 0 }?.let { "$it waiting" }).joinToString(" · ")

/** An empty edit or prepared effect still belongs to the text editor, not to the microphone. */
internal enum class MirrorComposerIntent { Save, Send, Record }
internal data class MirrorComposerSlot(val intent: MirrorComposerIntent, val enabled: Boolean) {
    val glyph get() = when (intent) {
        MirrorComposerIntent.Save -> "LCheck"
        MirrorComposerIntent.Send -> "LSendHorizontal"
        MirrorComposerIntent.Record -> "LMic"
    }
    fun label(effectTitle: String?) = when (intent) {
        MirrorComposerIntent.Save -> "Save edit"
        MirrorComposerIntent.Send -> effectTitle?.let { "Send as $it" } ?: "Send message"
        MirrorComposerIntent.Record -> "Record voice message"
    }
}
internal fun mirrorComposerSlot(hasText: Boolean, editing: Boolean, allowVoice: Boolean): MirrorComposerSlot = when {
    editing -> MirrorComposerSlot(MirrorComposerIntent.Save, hasText)
    hasText || !allowVoice -> MirrorComposerSlot(MirrorComposerIntent.Send, hasText)
    else -> MirrorComposerSlot(MirrorComposerIntent.Record, true)
}
