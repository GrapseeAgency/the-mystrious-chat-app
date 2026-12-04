package app.pulse.protocol

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertFalse
import org.junit.jupiter.api.Assertions.assertThrows
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test

class AnuxeveGlobalWireTest {
    private val message = AnuxeveGlobalMessage(
        id = "a0000000-0000-4000-8000-000000000001", authorId = "owner", name = "Member",
        content = "🪶".repeat(1000), createdAt = "2026-12-04T10:00:00Z",
    )

    @Test fun acceptsServerLengthAndClipsWithoutBreakingSurrogates() {
        assertTrue(message.valid())
        assertFalse(message.copy(content = message.content + "a").valid())
        assertEquals(message.content, AnuxeveGlobalText.clip(message.content + "🧪"))
        assertEquals(1000, AnuxeveGlobalText.count(message.content))
        assertFalse(message.copy(id = "-".repeat(36)).valid())
    }

    @Test fun keepsSendIdentityAcrossWhitespaceNormalization() {
        val receipt = AnuxeveGlobalReceipt(viewerId = "owner", message = message, clientId = "send-id")
        val action = AnuxeveGlobalAction("send", content = "\u0085${message.content}\u3000", clientId = "send-id")
        assertEquals(receipt, receipt.confirmed("owner", action))
        assertThrows(IllegalArgumentException::class.java) {
            receipt.confirmed("owner", action.copy(clientId = "different-id"))
        }
    }

    @Test fun rejectsVisibleMessagesForSuspendedMembers() {
        val page = AnuxeveGlobalPage("owner", joined = true, suspended = true, rulesVersion = "global-v1", messages = listOf(message))
        assertThrows(IllegalArgumentException::class.java) { page.confirmed("owner") }
        val empty = page.copy(messages = emptyList())
        assertEquals(empty, empty.confirmed("owner"))
    }
}
