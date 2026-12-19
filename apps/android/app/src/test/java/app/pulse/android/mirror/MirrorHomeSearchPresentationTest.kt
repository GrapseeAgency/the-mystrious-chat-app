package app.pulse.android.mirror

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class MirrorHomeSearchPresentationTest {
    @Test fun messageQueryMatchesTheCurrentRepositoryLengthContract() {
        assertEquals(MirrorInboxMessageQueryState.Blank, mirrorInboxMessageQueryState(""))
        assertEquals(MirrorInboxMessageQueryState.TooShort, mirrorInboxMessageQueryState("a"))
        assertEquals(MirrorInboxMessageQueryState.Ready, mirrorInboxMessageQueryState("ab"))
        assertEquals(MirrorInboxMessageQueryState.Ready, mirrorInboxMessageQueryState("x".repeat(64)))
        assertEquals(MirrorInboxMessageQueryState.TooLong, mirrorInboxMessageQueryState("x".repeat(65)))
        assertEquals(MirrorInboxMessageQueryState.TooLong, mirrorInboxMessageQueryState("🙂".repeat(33)))
    }

    @Test fun explicitPaginationCannotLoopOrInventAnotherPage() {
        val first = MirrorInboxSearchPosition()
        assertNull(first.newer())
        assertNull(first.older(false, "one"))
        assertNull(first.older(true, " "))
        val next = requireNotNull(first.older(true, "one"))
        assertNull(next.older(true, "one"))
        val third = requireNotNull(next.older(true, "two"))
        assertNull(third.older(true, "one"))
        assertEquals(next, third.newer())
        assertEquals(first, next.newer())
    }

    @Test fun retryKeepsTheSameOpaqueCursorAndNewerHistory() {
        val later = requireNotNull(MirrorInboxSearchPosition().older(true, "next"))
        assertEquals(later.copy(attempt = 1), later.retry())
    }

    @Test fun onlyAnAuthoritativeFirstTerminalPageCanSayNoMatches() {
        assertEquals(MirrorInboxMessageSummary.NoMatches, mirrorInboxMessageSummary(0, false, false, false, false))
        assertEquals(MirrorInboxMessageSummary.LaterPageEmpty, mirrorInboxMessageSummary(0, false, false, false, true))
        assertEquals(MirrorInboxMessageSummary.SavedPageEmpty, mirrorInboxMessageSummary(0, true, false, false, false))
        assertEquals(MirrorInboxMessageSummary.MoreHistory, mirrorInboxMessageSummary(0, false, true, true, false))
        assertEquals(MirrorInboxMessageSummary.PageUnavailable, mirrorInboxMessageSummary(0, false, true, false, false))
        assertEquals(MirrorInboxMessageSummary.SavedResults, mirrorInboxMessageSummary(2, true, false, false, false))
    }
}
