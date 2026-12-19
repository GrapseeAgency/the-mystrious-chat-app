package app.pulse.android.mirror

import org.junit.Assert.*
import org.junit.Test

class UpdateThreadPlanTest {
    @Test fun singlePostNeverInventsAThread() {
        assertEquals(UpdateThreadPlan.Step.Finished(null), UpdateThreadPlan().confirmed("real-post"))
    }
    @Test fun statusWithoutRootCannotPublishOrDropAnotherPart() {
        val plan=UpdateThreadPlan(waiting=listOf(UpdateThreadPlan.Part(text="keep me")))
        assertSame(UpdateThreadPlan.Step.NeedsRoot,plan.confirmed(null))
        assertSame(UpdateThreadPlan.Step.NeedsRoot,plan.confirmed(""))
        assertEquals(listOf("keep me"),plan.waiting.map{it.text})
    }
    @Test fun eachPartKeepsTheOriginalConfirmedRoot() {
        val p=UpdateThreadPlan(waiting=listOf(UpdateThreadPlan.Part(text="two"),UpdateThreadPlan.Part(text="three")))
        val second=p.confirmed("server-root") as UpdateThreadPlan.Step.Next
        assertEquals("two",second.body);assertEquals(2,second.plan.current);assertEquals(3,second.plan.total)
        val third=second.plan.confirmed("reply-id") as UpdateThreadPlan.Step.Next
        assertEquals("three",third.body);assertEquals("server-root",third.plan.root)
        assertEquals(UpdateThreadPlan.Step.Finished("server-root"),third.plan.confirmed(null))
    }
    @Test fun blankAndInvalidFollowupsCannotStartPublication() {
        assertFalse(UpdateThreadPlan().add().valid)
        for(text in listOf(" \n ","x\u0000","a".repeat(5001))) assertFalse(UpdateThreadPlan(waiting=listOf(UpdateThreadPlan.Part(text=text))).valid)
        assertTrue(UpdateThreadPlan(waiting=listOf(UpdateThreadPlan.Part(text="😀".repeat(5000)))).valid)
    }
    @Test fun capIncludesAlreadyPublishedParts() {
        var p=UpdateThreadPlan()
        repeat(18){p=p.add()}
        assertEquals(8,p.total)
        val second=p.confirmed("signed") as UpdateThreadPlan.Step.Next
        assertEquals(second.plan,second.plan.add())
    }
    @Test fun appendEmojiNeverSplitsMultiScalarSequencesOrConfusesUtf16Length() {
        assertEquals("Hi👩🏽‍💻",appendUpdateEmoji("Hi","👩🏽‍💻"))
        assertNotNull(appendUpdateEmoji("😀".repeat(4998),"❤️"))
        assertNull(appendUpdateEmoji("😀".repeat(4999),"❤️"))
        assertNull(appendUpdateEmoji("kept",""));assertNull(appendUpdateEmoji("kept","\u0000"))
    }
}
