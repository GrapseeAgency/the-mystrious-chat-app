package app.pulse.domain.model

import app.pulse.protocol.PulseWave7Logic
import org.junit.jupiter.api.Assertions.*
import org.junit.jupiter.api.Test

class PrivateNoteTest {
    private val note = Message(id = "n", conversationId = "room", authorId = "a", authorName = "A",
        kind = Message.Kind.TEXT, body = "note", createdAt = "2026-12-09T00:00:00Z", payload = """{"effect":"whisperline"}""")

    @Test fun onlyExactConfirmedEligibleNoteInOriginalDmCanShow() {
        assertTrue(note.mayPresentWhisperline("room", 100))
        assertFalse(note.mayPresentWhisperline(null, 100))
        assertFalse(note.mayPresentWhisperline("other", 100))
        for (withheld in listOf(note.copy(id = "local_1"), note.copy(authorId = "mask_123"),
            note.copy(deletedAt = "now"), note.copy(anon = true), note.copy(viewOnce = true),
            note.copy(expiresAtEpochMs = 100), note.copy(payload = """{"effect":"whisperline","other":1}"""))) {
            assertTrue(withheld.hasWhisperlineMarker)
            assertFalse(withheld.mayPresentWhisperline("room", 100))
        }
    }
    @Test fun evenNonCanonicalNoteHasANonContentPreview() {
        assertEquals("Whisperline", PulseWave7Logic.interactionPreview("text", """{"extra":4,"effect":"whisperline"}"""))
        assertFalse(note.copy(payload = null).hasWhisperlineMarker)
    }
    @Test fun onlyAnExactLiveInteractionMayArmAndOpaqueMetadataStaysCovered() {
        for (kind in listOf("magic", "explosive", "emoji_burst", "whisperline")) {
            val accepted = note.copy(payload = """{"effect":"$kind"}""")
            assertNull(accepted.unavailableInteraction(100))
            for (withheld in listOf(accepted.copy(id = "local_1"), accepted.copy(authorId = "mask_retired"),
                accepted.copy(deletedAt = "now"), accepted.copy(viewOnce = true), accepted.copy(filePath = "/file"),
                accepted.copy(expiresAtEpochMs = 100), accepted.copy(payload = """{"effect":"$kind","extra":1}"""))) {
                assertNotNull(withheld.unavailableInteraction(100))
            }
        }
        for (opaque in listOf("""{"effect":4}""", "{", " ".repeat(2050))) {
            assertEquals("Message details unavailable", note.copy(payload = opaque).unavailableInteraction(100))
            assertEquals("Message details unavailable", PulseWave7Logic.interactionPreview("text", opaque))
        }
        assertNull(note.copy(payload = null, body = "long ".repeat(1000)).unavailableInteraction(100))
    }
}
