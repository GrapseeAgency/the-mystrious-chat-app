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

    @Test fun inlineReviewSharesExactlyOneDraftKeyAndBlocksLateInput() {
        val initial=UpdatePostDraft("signed");val key=initial.key
        val written=initial.editInline("from feed","signed",key,initial.field,true)!!
        assertNull(written.beginReview("other",true))
        assertNull(written.beginReview(null,true))
        assertNull(written.beginReview("signed",false))
        val review=written.beginReview("signed",true)!!
        assertEquals(initial.owner,review.owner);assertEquals(key,review.key);assertEquals("from feed",review.text)
        assertNotEquals(written.field,review.field)
        assertNull(review.editInline("stale","signed",key,initial.field,true))
        assertNull(review.editInline("changed","other",key,review.field,true))
        assertNull(review.editInline("covered","signed",key,review.field,false))
        assertNull(review.editInline("😀".repeat(5001),"signed",key,review.field,true))
        val reset=UpdatePostDraft("signed");assertNotEquals(key,reset.key);assertEquals("",reset.text)
    }
    @Test fun inlineFocusLossCannotWriteIntoTheOpenedOrReturnedDraft() {
        val focused=UpdatePostDraft("signed",key="durable-journal-key",text="Composing")
        val editor=focused.beginReview("signed",true)!!
        assertNull(editor.editInline("late composition",focused.owner,focused.key,focused.field,true))
        val returned=editor.handOff()
        assertEquals("durable-journal-key",returned.key)
        assertEquals("Composing",returned.text)
        assertNull(returned.editInline("stale editor",editor.owner,editor.key,editor.field,true))
        assertEquals("Continue composing",returned.editInline("Continue composing",returned.owner,returned.key,returned.field,true)?.text)
    }

    @Test fun onlyGenuinePublicationIdsBecomePostDestinations() {
        assertEquals("post",confirmedUpdateDestination(null,"post",true))
        assertEquals("root",confirmedUpdateDestination("root","child",true))
        assertNull(confirmedUpdateDestination(null,null,true));assertNull(confirmedUpdateDestination(null,"",true))
        assertNull(confirmedUpdateDestination(null,"reply",false))
    }
}
