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
            val accepted = note.copy(body = if (kind == "emoji_burst") "Prism" else note.body,
                payload = """{"effect":"$kind"}""")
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
    @Test fun incompatibleCarriersCannotActivateAnInteractionOrExposeAnOrdinaryFallback() {
        for (marker in listOf("whisperline", "magic", "explosive", "emoji_burst")) {
            val normal = note.copy(body = if (marker == "emoji_burst") "Drift" else note.body,
                payload = """{"effect":"$marker"}""")
            for (mixed in listOf(normal.copy(kind = Message.Kind.IMAGE), normal.copy(kind = Message.Kind.SYSTEM),
                normal.copy(poll = PollInfo("p", "Question")), normal.copy(authorId = "system"),
                normal.copy(conversationId = ""))) {
                assertNotNull(mixed.unavailableInteraction(100))
                assertFalse(mixed.mayPresentWhisperline("room", 100))
                assertFalse(mixed.mayPrepareForward(100))
            }
        }
        assertNotNull(note.copy(body = "ordinary caption", payload = """{"effect":"emoji_burst"}""").unavailableInteraction(100))
        assertNull(PulseWave7Logic.interactionPreview("location", """{"lat":1,"lng":2}"""))
        assertNull(PulseWave7Logic.interactionPreview("sticker", "x".repeat(4_096)))
        assertNull(PulseWave7Logic.interactionPreview("image", """{"effect":"unrelated"}"""))
    }

}
