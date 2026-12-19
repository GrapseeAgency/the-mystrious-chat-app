package app.pulse.android.mirror

import java.time.LocalDate
import java.time.ZoneId
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class MirrorCallHistoryPresentationTest {
    @Test fun emptyNeedsConfirmationAndCannotMasqueradeAsUnavailable() {
        assertEquals(CallHistoryStage.Loading, callHistoryStage(false, false, false, false))
        assertEquals(CallHistoryStage.Loading, callHistoryStage(false, true, true, false))
        assertEquals(CallHistoryStage.Empty, callHistoryStage(false, false, true, false))
        assertEquals(CallHistoryStage.Error, callHistoryStage(false, false, true, true))
        assertEquals(CallHistoryStage.SavedWithError, callHistoryStage(true, false, false, true))
        assertEquals(CallHistoryStage.Rows, callHistoryStage(true, true, false, false))
    }

    @Test fun cacheRequiresAnExactParticipant() {
        assertTrue(callHistoryBelongsTo("viewer", "viewer", "peer"))
        assertTrue(callHistoryBelongsTo("viewer", "peer", "viewer"))
        assertFalse(callHistoryBelongsTo("viewer", "other", "peer"))
        assertFalse(callHistoryBelongsTo(null, "other", "peer"))
        assertFalse(callHistoryBelongsTo("", "", "peer"))
    }

    @Test fun calendarBoundariesUseTheViewerZoneAndInvalidDatesStayUnknown() {
        val local = ZoneId.of("Asia/Dhaka")
        val today = LocalDate.of(2026, 12, 19)
        assertEquals(CallHistoryBucket.Today, callHistoryBucket("2026-12-18T20:10:00Z", today, local))
        assertEquals(CallHistoryBucket.Yesterday, callHistoryBucket("2026-12-18T17:55:00Z", today, local))
        assertEquals(CallHistoryBucket.Earlier, callHistoryBucket("1970-01-01T00:00:00Z", today, local))
        assertNull(callHistoryStamp("bad timestamp", today, local))
    }

    @Test fun completedDurationShowsSecondsInsteadOfRoundingDown() {
        assertNull(callHistoryDuration(0))
        assertEquals("0:12", callHistoryDuration(12))
        assertEquals("1:05", callHistoryDuration(65))
        assertEquals("1:01:01", callHistoryDuration(3661))
    }
}
