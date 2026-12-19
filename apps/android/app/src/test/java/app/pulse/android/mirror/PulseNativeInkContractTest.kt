package app.pulse.android.mirror

import org.junit.Assert.*
import org.junit.Test

/** Pure JVM: content/status semantics survive a change in vector styling. */
class PulseNativeInkContractTest {
    @Test fun onlyAnExplicitlySelectedConversationMarkFillsIn() {
        val plain = requireNotNull(PulseInkPaths.find("LInstantChat"))
        val active = requireNotNull(PulseInkPaths.find("LInstantChat", selected = true))
        assertEquals(plain.d, active.d)
        assertFalse(plain.filled)
        assertTrue(active.filled)
        assertFalse(requireNotNull(PulseInkPaths.find("LMessageTools", selected = true)).filled)
    }

    @Test fun sameActionsUseOneCenterlineAcrossAndroidCompatibilityKeys() {
        listOf("LPhone" to "PPhone", "LShare2" to "PShare", "LSettings" to "PGearSix",
            "LMessageTools" to "LSticker", "LSendHorizontal" to "PSend").forEach { (a, b) ->
            val mark = requireNotNull(PulseInkPaths.find(a))
            assertEquals(mark, PulseInkPaths.find(b))
        }
        assertNull(PulseInkPaths.find("unknown-specialist-mark"))
    }

    @Test fun distinctDeliveryAndSafetyMeaningsDoNotCollapseIntoOneGlyph() {
        val statuses = listOf("LClock", "LCheck", "LCheckCheck", "LTriangleAlert", "LRefreshCw")
        assertEquals(statuses.size, statuses.map { requireNotNull(PulseInkPaths.find(it)).d }.toSet().size)
        assertNotEquals(PulseInkPaths.find("LBell"), PulseInkPaths.find("LBellOff"))
        assertNotEquals(PulseInkPaths.find("LShieldCheck"), PulseInkPaths.find("LLock"))
        assertNotEquals(PulseInkPaths.find("LPhoneOutgoing"), PulseInkPaths.find("LPhoneIncoming"))
    }

    @Test fun onlyReadingActionsChangeDirection() {
        for (id in listOf("LChevronLeft", "LChevronRight", "LReply", "LForward", "LSend")) {
            assertTrue(id, requireNotNull(PulseInkPaths.find(id)).followsDirection)
        }
        for (id in listOf("LMessageTools", "LCheck", "LCheckCheck", "LCamera", "LMic", "LPhone", "LShare2")) {
            assertFalse(id, requireNotNull(PulseInkPaths.find(id)).followsDirection)
        }
    }
}
