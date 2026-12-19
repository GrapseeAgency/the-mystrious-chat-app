package app.pulse.android.mirror

import app.pulse.protocol.*
import org.junit.Assert.*
import org.junit.Test

class UpdateDetailBindingTest {
    private val author=UpdateAuthor("a","A")
    private val note=UpdateNote(id="root",kind="post",audience="connections",body="Original",createdAt="2026-01-01T00:00:00Z",author=author,nodded=false,saved=false)
    private val h=UpdateThreadHeader("root","post","Original",false,"connections",author)
    @Test fun validSourceBindsOnlyToItsCurrentThread() {
        assertTrue(h.confirms(note.checkedAsDetail("root")))
        assertFalse(h.confirms(note.copy(id="different")))
        assertFalse(h.confirms(note.copy(kind="quote")))
        assertFalse(h.confirms(note.copy(author=author.copy(id="other"))))
        assertFalse(h.confirms(note.copy(audience="public")))
        assertFalse(h.confirms(note.copy(body="Edited")))
    }
    @Test fun truncatedHeaderMatchesUnicodeScalarsNotUtf16Units() {
        val text="😀".repeat(360)
        val header=h.copy(body=text,hasMore=true)
        assertTrue(header.confirms(note.copy(body=text+"more")))
        assertFalse(header.confirms(note.copy(body=text)))
        assertFalse(header.confirms(note.copy(body="wrong"+text)))
    }
    @Test fun rejectReplyOrWrongRootOrOutOfBoundsDetail(){
        assertThrows(IllegalArgumentException::class.java){note.checkedAsDetail("not-root")}
        assertThrows(IllegalArgumentException::class.java){note.copy(kind="reply").checkedAsDetail("root")}
        assertThrows(IllegalArgumentException::class.java){note.copy(body="x".repeat(5001)).checkedAsDetail("root")}
    }
}
