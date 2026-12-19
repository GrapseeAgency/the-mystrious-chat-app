package app.pulse.android.mirror

import app.pulse.domain.model.StoryGroup
import app.pulse.domain.model.StoryItem
import app.pulse.domain.model.StoryUser
import org.junit.Assert.*
import org.junit.Test

class LiveStoryHistoryTest {
    private fun item(id:String,seen:Boolean=false,posted:Long=40,expires:Long=100)=StoryItem(id,"text",caption="  synthetic  ",viewedByMe=seen,createdAtEpochMs=posted,expiresAtEpochMs=expires)
    private fun group(id:String,mine:Boolean,vararg stories:StoryItem)=StoryGroup(StoryUser(id,id),mine,true,stories.toList())
    @Test fun viewedUsesEachReceiptNotTheAuthorRing() {
        val groups=listOf(group("alice",false,item("never"),item("seen",true)),group("me",true,item("mine",true)))
        val rows=liveStoryHistory(groups,"me",StoryHistoryLane.Viewed,45)
        assertEquals(listOf("seen"),rows.map{it.id}); assertEquals("synthetic",rows.single().caption)
    }
    @Test fun ownHistoryBindsBothOwnerFieldsAndDoesNotRequireAView() {
        val groups=listOf(group("me",true,item("mine")),group("alien",true,item("counterfeit")),group("me",false,item("wrong",true)))
        assertEquals(listOf("mine"),liveStoryHistory(groups,"me",StoryHistoryLane.Yours,45).map{it.id})
        assertTrue(liveStoryHistory(groups,"",StoryHistoryLane.Yours,45).isEmpty())
    }
    @Test fun expiresAtTheBoundaryAndRejectsMissingDates() {
        val groups=listOf(group("me",true,item("ends",expires=50),item("bad",posted=0),item("impossible",posted=110)))
        assertTrue(liveStoryHistory(groups,"me",StoryHistoryLane.Yours,50).isEmpty())
        assertEquals("ends",liveStoryHistory(groups,"me",StoryHistoryLane.Yours,49).single().id)
    }
    @Test fun chronologyIsPostTimeNotImaginaryWatchTime() {
        val groups=listOf(group("a",false,item("z",true,30),item("c",true,35)),group("b",false,item("b",true,35)))
        assertEquals(listOf("b","c","z"),liveStoryHistory(groups,"me",StoryHistoryLane.Viewed,45).map{it.id})
    }
    @Test fun replayIsExactlyTheChosenItemNotTheFirstOfTheAuthor() {
        val target=StoryHistoryTarget("me","alice","second",StoryHistoryLane.Viewed)
        val group=group("alice",false,item("first",true),item("second",true))
        assertEquals(listOf("second"),target.reviewed(listOf(group),"me",45)?.stories?.map{it.id})
        assertNull(target.reviewed(listOf(group.copy(stories=group.stories.take(1))),"me",45))
        assertNull(target.reviewed(listOf(group.copy(stories=group.stories+group.stories.last())),"me",45))
    }
    @Test fun replayCannotSubstituteAnotherAccountOwnerOrExpiredReceipt() {
        val target=StoryHistoryTarget("me","alice","same",StoryHistoryLane.Viewed)
        val seen=group("alice",false,item("same",true))
        assertNull(target.reviewed(listOf(seen),"elsewhere",45))
        assertNull(target.reviewed(listOf(group("bob",false,item("same",true))),"me",45))
        assertNull(target.reviewed(listOf(group("alice",false,item("same",false))),"me",45))
        assertNull(target.reviewed(listOf(seen),"me",100))
        assertNull(target.reviewed(listOf(seen.copy(mine=true)),"me",45))
        assertEquals("own",StoryHistoryTarget("me","me","own",StoryHistoryLane.Yours)
            .reviewed(listOf(group("me",true,item("own"))),"me",45)?.stories?.single()?.id)
    }
}
