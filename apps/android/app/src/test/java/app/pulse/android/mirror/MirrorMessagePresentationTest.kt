package app.pulse.android.mirror

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class MirrorMessagePresentationTest {
    @Test fun additiveWireDataKeepsTheStickerAndOnlyAbsentOrMalformedIdentityFallsBackToBody() {
        assertEquals("paw", mirrorStampFromMessage("""{"emoji":"paw","variant":"soft","pack":"Expressions"}""", ""))
        assertEquals("heart", mirrorStampFromMessage("""{"emoji":"heart","variant":{"step":1}}""", "rocket"))
        assertEquals("rocket", mirrorStampFromMessage("""{"emoji":"  "}""", "🚀"))
        assertEquals("gift", mirrorStampFromMessage("{broken", "gift"))
        assertEquals("sparkles", mirrorStampFromMessage("""{"emoji":"future-id"}""", "rocket"))
    }

    @Test fun clearingAnEditKeepsSaveWithoutExposingRecording() {
        val empty = mirrorComposerSlot(false, true, true)
        assertEquals(MirrorComposerIntent.Save, empty.intent)
        assertEquals("Save edit", empty.label(null))
        assertEquals("LCheck", empty.glyph); assertFalse(empty.enabled)
        assertTrue(mirrorComposerSlot(true, true, false).enabled)
    }
    @Test fun emptyPreparedOrAnonymousDraftCannotStartMicrophone() {
        val empty = mirrorComposerSlot(false, false, false)
        assertEquals(MirrorComposerIntent.Send, empty.intent)
        assertEquals("Send as Magic", empty.label("Magic")); assertFalse(empty.enabled)
        assertEquals(MirrorComposerIntent.Record, mirrorComposerSlot(false, false, true).intent)
        assertTrue(mirrorComposerSlot(true, false, false).enabled)
    }

    @Test fun stampIdentityResolvesWireBeforeBodyForBothSenderForms() {
        assertEquals("paw", mirrorStampIdentity("paw", ""))
        assertEquals("heart", mirrorStampIdentity("heart", "rocket"))
        assertEquals("rocket", mirrorStampIdentity(null, "🚀"))
        assertEquals("gift", mirrorStampIdentity(" ", "gift"))
        assertEquals("sparkles", mirrorStampIdentity(null, null))
    }
    @Test fun receiptConsumesOnlyTheOriginalReplyAndOnlyAfterSuccess() {
        val sent = MirrorStampDestination("room", "me", "session", null, "quoted", "token-a", true)
        assertEquals(MirrorStampOutcome.NotConfirmed, mirrorStampOutcome(false, sent, sent))
        assertEquals(MirrorStampOutcome.NotConfirmed, mirrorStampOutcome(false, sent, null))
        assertEquals(MirrorStampOutcome.CloseOnly, mirrorStampOutcome(true, sent, sent.copy(replyToken = "token-b")))
        assertEquals(MirrorStampOutcome.CloseOnly, mirrorStampOutcome(true, sent, null))
        assertEquals(MirrorStampOutcome.ConsumeReviewed, mirrorStampOutcome(true, sent, sent.copy()))
    }

    @Test fun stampReviewNeverRetargetsOrConsumesANewerReply() {
        val d = MirrorStampDestination("room", "me", "epoch", "topic", "message", "first-selection", true)
        assertTrue(d.owns(d.copy()))
        for (changed in listOf(null, d.copy(owner = "other"), d.copy(session = "next"),
            d.copy(room = "other"), d.copy(topic = null), d.copy(reply = null),
            d.copy(replyToken = "second-selection"), d.copy(anonymous = false))) assertFalse(d.owns(changed))
    }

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
        assertEquals(MirrorAnchorCorners(20, 16), mirrorBubbleCorners(true, true))
        assertEquals(MirrorAnchorCorners(20, 8), mirrorBubbleCorners(true, false))
        assertEquals(MirrorAnchorCorners(8, 8), mirrorBubbleCorners(false, false))
        assertEquals(MirrorAnchorCorners(8, 15), mirrorBubbleCorners(false, true))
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

    @Test fun reactionGridKeepsTargetsAndBalancesSevenActions() {
        assertEquals(4, mirrorBalancedColumns(268f, 7, 48f, 4f))
        assertEquals(4, mirrorBalancedColumns(308f, 7, 48f, 4f))
        assertEquals(7, mirrorBalancedColumns(388f, 7, 48f, 4f))
        assertEquals(1, mirrorBalancedColumns(47f, 7, 48f, 4f))
    }

    @Test fun toolsUseOneColumnWhenLargeTypeNeedsIt() {
        assertEquals(1, mirrorBalancedColumns(330f, 6, 170f, 7f, 2))
        assertEquals(2, mirrorBalancedColumns(360f, 6, 170f, 7f, 2))
        assertEquals(1, mirrorBalancedColumns(360f, 6, 255f, 7f, 2))
    }

    @Test fun openingOnePhotoExpandsTheWholeReviewedRun() {
        val run = listOf("a", "b", "c")
        assertTrue(mirrorAlbumCollapsed(run, emptySet()))
        assertTrue(mirrorAlbumCollapsed(run, setOf("outside")))
        assertFalse(mirrorAlbumCollapsed(run, setOf("b")))
        assertTrue(mirrorAlbumCollapsed(run, (setOf("a", "b", "c", "other") - run.toSet())))
    }

    @Test fun horizontalReplyDeltasFollowTheVisuallyAnchoredEdge() {
        assertEquals(-36f, mirrorLogicalDrag(-36f, rtl = false), 0f)
        assertEquals(+36f, mirrorLogicalDrag(+36f, rtl = false), 0f)
        assertEquals(-36f, mirrorLogicalDrag(+36f, rtl = true), 0f)
        assertEquals(+36f, mirrorLogicalDrag(-36f, rtl = true), 0f)
    }

    @Test fun emojiArtworkDoesNotCoverTextWhenTheImeConstrainsTheEditor() {
        assertTrue(mirrorDraftArtFits(80, 210, 80))
        assertFalse(mirrorDraftArtFits(81, 210, 80))
        assertFalse(mirrorDraftArtFits(211, 210, null))
        assertTrue(mirrorDraftArtFits(210, 210, null))
    }

    @Test fun draftArtworkIsOnlyEligibleWhenTheRealEditorIsIdle() {
        assertTrue(mirrorCanPreviewIdleDraft(false, false, true, true))
        assertFalse(mirrorCanPreviewIdleDraft(true, false, true, true))
        assertFalse(mirrorCanPreviewIdleDraft(false, true, true, true))
        assertFalse(mirrorCanPreviewIdleDraft(false, false, false, true))
        assertFalse(mirrorCanPreviewIdleDraft(false, false, true, false))
    }

    @Test fun roomQueueSummaryKeepsWaitingAndRejectedDistinctWithoutDuplicatingChrome() {
        assertEquals("", mirrorQueueStatusLabel(0, 0))
        assertEquals("2 waiting", mirrorQueueStatusLabel(2, 0))
        assertEquals("1 not sent", mirrorQueueStatusLabel(0, 1))
        assertEquals("1 not sent · 2 waiting", mirrorQueueStatusLabel(2, 1))
    }
}
