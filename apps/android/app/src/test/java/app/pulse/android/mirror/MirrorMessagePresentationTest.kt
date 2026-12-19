package app.pulse.android.mirror

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class MirrorMessagePresentationTest {
    @Test fun temporaryRowNeverHasAReceiptEvenIfProjectionIsOutOfOrder() {
        assertEquals(MirrorReceipt.Pending, mirrorReceiptFor(true, false, false, true, true))
        assertEquals(MirrorReceipt.Queued, mirrorReceiptFor(true, true, false, true, true))
        assertEquals(MirrorReceipt.Rejected, mirrorReceiptFor(true, true, true, true, true))
    }

    @Test fun canonicalRowSaysSentNotSeenWithoutExactProof() {
        assertNull(mirrorReceiptFor(false, false, false, false, true))
        assertEquals(MirrorReceipt.Sent, mirrorReceiptFor(false, false, false, true, false))
        assertEquals(MirrorReceipt.Seen, mirrorReceiptFor(false, false, false, true, true))
    }

    @Test fun anchoredCornersVaryAcrossOrdinaryRun() {
        assertEquals(MirrorAnchorCorners(20, 12), mirrorBubbleCorners(true, true))
        assertEquals(MirrorAnchorCorners(20, 6), mirrorBubbleCorners(true, false))
        assertEquals(MirrorAnchorCorners(6, 6), mirrorBubbleCorners(false, false))
        assertEquals(MirrorAnchorCorners(6, 12), mirrorBubbleCorners(false, true))
    }

    @Test fun runWindowHasAnExactInclusiveFiveMinuteBoundary() {
        assertTrue(mirrorCanJoinTime(1000, 301_000))
        assertFalse(mirrorCanJoinTime(1000, 301_001))
        assertFalse(mirrorCanJoinTime(1000, 999))
        assertFalse(mirrorCanJoinTime(0, 999))
    }

    @Test fun lateAcknowledgementDoesNotPullReaderOutOfHistory() {
        assertFalse(mirrorOwnTailAppend(own = true, previousTailWasLocal = true, previousTailStillPresent = false))
        assertTrue(mirrorOwnTailAppend(own = true, previousTailWasLocal = true, previousTailStillPresent = true))
        assertFalse(mirrorOwnTailAppend(own = false, previousTailWasLocal = false, previousTailStillPresent = true))
    }
}
