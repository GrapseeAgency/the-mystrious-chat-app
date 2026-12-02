package app.pulse.android.notify

import org.junit.Assert.*
import org.junit.Test

class IncomingAttentionOwnershipTest {
    @Test fun replayedAlertsAreBoundedAndScopedToAccountAndRoom() {
        val history = IncomingAlertHistory(capacity = 3)
        assertTrue(history.admit("a", "room", "message"))
        assertFalse(history.admit("a", "room", "message"))
        assertTrue(history.admit("b", "room", "message"))
        assertTrue(history.admit("a", "other", "message"))
        assertFalse(history.admit("a", "room", "message"))
        assertTrue(history.admit("a", "room", "next"))
        assertTrue(history.admit("a", "room", "message")) // oldest entry evicted
        assertFalse(history.admit("a", "room", "message"))
    }

    @Test fun closingObscuredRoomCannotClearThreadOrReplacementRoom() {
        val room = IncomingAttention.beginReading("room")
        val thread = IncomingAttention.beginReading("room")
        try {
            room()
            assertEquals("room", IncomingAttention.activeReadingRoom)
            val replacement = IncomingAttention.beginReading("other")
            try {
                thread()
                assertEquals("other", IncomingAttention.activeReadingRoom)
            } finally { replacement() }
            assertNull(IncomingAttention.activeReadingRoom)
            thread() // duplicate cleanup stays harmless
            assertNull(IncomingAttention.activeReadingRoom)
        } finally { thread(); room() }
    }
}
