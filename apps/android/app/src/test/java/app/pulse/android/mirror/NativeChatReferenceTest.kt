package app.pulse.android.mirror

import org.junit.Assert.*
import org.junit.Test

class NativeChatReferenceTest {
    @Test fun everyPhotoHasTheSameAlbumAndItsOwnJumpIdentity() {
        val photos = (1..6).map { AlbumPhoto("p$it", "alice", null, it * 1000L, it) }
        val stacks = nativePhotoStacks(photos)
        assertEquals((1..6).toList(), stacks["p1"])
        assertSame(stacks["p1"], stacks["p6"])
        assertEquals(6, stacks.size)
    }

    @Test fun privateOrUnreadBoundaryCannotBridgeTwoAlbums() {
        fun p(id: Int) = AlbumPhoto("p$id", "a", null, id.toLong(), id)
        val stacks = nativePhotoStacks(listOf(p(1), p(2), null, p(3), p(4), null, p(5)))
        assertEquals(listOf(1, 2), stacks["p1"])
        assertEquals(listOf(3, 4), stacks["p4"])
        assertFalse(stacks.containsKey("p5"))
    }

    @Test fun differentSendersTopicsOrTimesDoNotMerge() {
        val items = listOf(AlbumPhoto("a","first",null,1L,1), AlbumPhoto("b","other",null,2L,2),
            AlbumPhoto("c","other","topic",3L,3), AlbumPhoto("d","other","topic",90_004L,4),
            AlbumPhoto("e","other","topic",90_003L,5))
        assertTrue(nativePhotoStacks(items).isEmpty())
    }

    @Test fun boundedQueueDoesNotMaterializeOrSendOtherPhotosUntilReviewed() {
        val queue = PhotoReviewQueue.start("first", listOf("a","a","b","c","d","e","f","g"))
        assertEquals(6, queue.size)
        assertEquals("a", queue.current)
        assertNull(queue.afterConfirmed("stale", "second"))
        assertNull(queue.afterConfirmed("first", "first"))
        val next = queue.afterConfirmed("first", "second")!!
        assertEquals("b", next.current)
        assertEquals(2, next.position)
        assertNull(next.afterConfirmed("first", "third"))
    }

    @Test fun confirmingLastReviewedPhotoEndsTheBatch() {
        val q = PhotoReviewQueue.start("first", listOf("only"))
        assertNull(q.afterConfirmed("first", "another"))
    }
}
