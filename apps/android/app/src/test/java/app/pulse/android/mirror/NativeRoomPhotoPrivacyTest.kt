package app.pulse.android.mirror

import app.pulse.domain.model.Message
import org.junit.Assert.*
import org.junit.Test

class NativeRoomPhotoPrivacyTest {
    private fun photo(id: String) = Message(id, "room", "a", "A", Message.Kind.IMAGE, "",
        "2026-12-18T12:00:00Z", imagePath = "/uploads/$id.jpg")

    @Test fun protectedRowsStayIndividualAndCannotBecomeAnAlbumCover() {
        val first = photo("a"); val third = photo("c"); val base = photo("b")
        listOf(base.copy(viewOnce = true), base.copy(expiresAtEpochMs = Long.MAX_VALUE), base.copy(anon = true),
            base.copy(deletedAt = "now"), base.copy(authorId = "mask_private"), base.copy(body = "its own caption"),
            base.copy(threadRootId = "parent"), base.copy(replyToId = "quoted"),
            base.copy(pinnedAt = "now")).forEach { sensitive ->
            val rows = listOf(first, sensitive, third).map { RoomEntry.Msg(it, false) }
            assertTrue(roomPhotoStacks(rows, emptySet(), emptyMap()).isEmpty())
        }
        val ordinary = listOf(first, base, third).map { RoomEntry.Msg(it, false) }
        assertTrue(roomPhotoStacks(ordinary, setOf("b"), emptyMap()).isEmpty())
        assertTrue(roomPhotoStacks(ordinary, emptySet(), mapOf("b" to 2)).isEmpty())
        assertEquals(3, roomPhotoStacks(ordinary, emptySet(), emptyMap())["a"]?.size)
    }
}
