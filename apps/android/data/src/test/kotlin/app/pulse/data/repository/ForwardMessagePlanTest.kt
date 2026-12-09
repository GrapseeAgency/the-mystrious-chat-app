package app.pulse.data.repository

import app.pulse.domain.sync.canUseSavedLibrary
import app.pulse.domain.model.Message
import app.pulse.domain.model.allowsDetachedInteractionBody
import app.pulse.domain.model.mayPrepareForward
import app.pulse.domain.model.mayCopyReviewedBody
import org.junit.Assert.*
import org.junit.Test

class ForwardMessagePlanTest {
    private val source = Message("source", "old-room", "peer", "Peer", Message.Kind.TEXT, "hello", "2026-10-22T00:00:00Z",
        replyToId = "quote", threadRootId = "root", pinnedAt = "stamp", anon = true, anonAlias = "Alias", topicId = "topic")
    private fun plan(message: Message) = ForwardMessagePlan.create(message, "target", "me", "operation", 1000)

    @Test fun copiedMessageGetsNewIdentityWithoutSourceRoutingOrPrivateMetadata() {
        val result = plan(source).message
        assertEquals("local_operation", result.id); assertEquals("target", result.conversationId); assertEquals("me", result.authorId)
        assertNull(result.replyToId); assertNull(result.threadRootId); assertNull(result.topicId); assertNull(result.pinnedAt)
        assertFalse(result.anon); assertNull(result.anonAlias); assertTrue(result.reactions.isEmpty())
    }
    @Test fun stickerLocationAndStoredAttachmentRemainComplete() {
        for ((kind, payload) in listOf(Message.Kind.STICKER to """{"emoji":"spark","pack":"Signal"}""",
            Message.Kind.LOCATION to """{"lat":23.1,"lng":91.2,"label":"Feni"}""")) {
            val p = plan(source.copy(kind = kind, body = "", payload = payload))
            assertEquals(payload, p.message.payload); assertEquals(kind.name.lowercase(), p.kind)
        }
        val image = plan(source.copy(kind = Message.Kind.IMAGE, imagePath = "stored.jpg"))
        assertEquals("stored.jpg", image.message.imagePath)
        val voice = plan(source.copy(kind = Message.Kind.VOICE, audioPath = "stored.m4a", durationMs = 1300))
        assertEquals("audio", voice.kind); assertEquals(1300L, voice.message.durationMs)
    }
    @Test fun unavailableAndUnsupportedSourcesDoNotDowngradeToText() {
        for (bad in listOf(source.copy(viewOnce = true), source.copy(deletedAt = "stamp"), source.copy(expiresAtEpochMs = 1000), source.copy(expiresAtEpochMs = 2000),
            source.copy(id = "local_pending"), source.copy(kind = Message.Kind.POLL), source.copy(kind = Message.Kind.SYSTEM),
            source.copy(kind = Message.Kind.STICKER, payload = null), source.copy(kind = Message.Kind.LOCATION, payload = """{"lat":true,"lng":0}"""),
            source.copy(kind = Message.Kind.IMAGE, imagePath = null))) {
            try { plan(bad); fail("Expected an explicit refusal for $bad") } catch (_: IllegalArgumentException) {}
        }
    }

    @Test fun protectedEntriesCannotBecomeOrdinaryCopiesOrPendingForwards() {
        val plain = source.copy(anon = false, anonAlias = null)
        val protected = listOf(
            plain.copy(payload = """{"effect":"whisperline"}"""),
            plain.copy(payload = """{"effect":"whisperline","other":1}"""),
            plain.copy(payload = """{"effect":"explosive","extra":true}"""),
            plain.copy(payload = """{"effect":2}"""),
            plain.copy(payload = "{"),
            plain.copy(payload = """{"effect":"emoji_burst"}"""),
            plain.copy(payload = """{"effect":"magic"}""", authorId = "mask_legacy"),
        )
        protected.forEach { message ->
            assertFalse(message.allowsDetachedInteractionBody)
            assertFalse(message.canUseSavedLibrary)
            assertFalse(message.mayPrepareForward(1_000))
            assertThrows(IllegalArgumentException::class.java) { plan(message) }
        }
        val magic = plain.copy(payload = """{"effect":"magic"}""")
        assertFalse(magic.allowsDetachedInteractionBody)
        assertTrue(magic.mayPrepareForward(1_000))
        assertEquals(magic.payload, plan(magic).message.payload)
        val reaction = plain.copy(body = "Prism", payload = """{"effect":"emoji_burst"}""")
        assertTrue(reaction.canUseSavedLibrary)
        assertTrue(reaction.mayPrepareForward(1_000))
        assertFalse(plain.copy(editedAt = "now").mayCopyReviewedBody(plain, "me", 1_000))
        assertFalse(plain.copy(deletedAt = "now").mayCopyReviewedBody(plain, "me", 1_000))
        assertFalse(plain.mayCopyReviewedBody(plain, null, 1_000))
        assertTrue(plain.mayCopyReviewedBody(plain, "me", 1_000))
        assertTrue(plain.allowsDetachedInteractionBody)
        assertTrue(plain.mayPrepareForward(1_000))
        assertThrows(IllegalArgumentException::class.java) { plan(plain.copy(expiresAtRaw = "unknown")) }
    }

    @Test fun forwardedIntegrationBecomesAnOrdinaryOwnedMessage() {
        val result = plan(source.copy(viaAutomation = true, payload = """{"webhook":true,"webhookName":"Deploys","effect":"sparkles"}""")).message
        assertFalse(result.viaAutomation)
        assertNull(result.integrationLabel)
        assertEquals("""{"effect":"sparkles"}""", result.payload)
    }
}
