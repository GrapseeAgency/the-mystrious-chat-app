package app.pulse.android.mirror

import org.junit.Assert.assertEquals
import org.junit.Test

class UpdateMediaSelectionTest {
    private val review=UpdateMediaPickReview("session","draft",4)
    @Test fun acceptedBatchIsBoundToRemainingSlotsAtOpenAndAtReturn(){
        assertEquals(UpdateMediaPickReview.Result.Accept,review.decide("session","draft",4,4,true))
        assertEquals(UpdateMediaPickReview.Result.Overflow,review.decide("session","draft",8,5,true))
        assertEquals(UpdateMediaPickReview.Result.Overflow,review.decide("session","draft",1,2,true))
    }
    @Test fun revokedChangedAndFrozenEditorsNeverStage(){
        for(owner in listOf(null,"","new"))assertEquals(UpdateMediaPickReview.Result.Ignore,review.decide(owner,"draft",4,1,true))
        assertEquals(UpdateMediaPickReview.Result.Ignore,review.decide("session","next",4,1,true))
        assertEquals(UpdateMediaPickReview.Result.Ignore,review.decide("session","draft",4,1,false))
    }
    @Test fun cancelAndInvalidScopesNeverReplaceExistingQueue(){
        assertEquals(UpdateMediaPickReview.Result.Ignore,review.decide("session","draft",4,0,true))
        assertEquals(UpdateMediaPickReview.Result.Ignore,review.copy(slots=12).decide("session","draft",8,1,true))
    }

    @Test fun queuedHandleWaitsForForegroundAndJournalThenUsesItsOriginalIdentity(){
        fun check(owner:String?="session",draft:String="draft",fg:Boolean=true,ready:Boolean=true,
                  pending:Boolean=false,editable:Boolean=true,available:Int=4,remaining:Int=2)=
            review.stage(owner,draft,fg,ready,pending,editable,available,remaining)
        val wait=UpdateMediaPickReview.Stage.Wait;val discard=UpdateMediaPickReview.Stage.Discard
        assertEquals(wait,check(owner=null,fg=false));assertEquals(wait,check(ready=false))
        assertEquals(discard,check(owner=null));assertEquals(discard,check(owner="other"));assertEquals(discard,check(draft="next"))
        assertEquals(discard,check(pending=true));assertEquals(discard,check(editable=false));assertEquals(discard,check(available=1))
        assertEquals(UpdateMediaPickReview.Stage.Ready,check())
    }
    @Test fun sameStagingFunctionAsComposerNeverCrossesLostPermission()=kotlinx.coroutines.runBlocking {
        for(stop in 0..3){
            var count=0;val effects=mutableListOf<String>()
            stageReviewedUpdateMedia(cleared={count++<stop},
                read={effects+="read";"bytes"},
                upload={bytes->assertEquals("bytes",bytes);effects+="upload";"receipt"},
                attach={receipt->assertEquals("receipt",receipt);effects+="attach"})
            assertEquals(listOf("read","upload","attach").take(stop),effects)
        }
    }
    @Test fun failedUploadCannotBindOrRemoveItemAndKeepsTheReviewedRetryKey()=kotlinx.coroutines.runBlocking {
        val keys=mutableListOf<String>();val bound=mutableListOf<String>();val original="original-upload-key"
        for(attempt in 0..1){
            try {
                stageReviewedUpdateMedia(cleared={true},read={"bytes"},upload={keys+=original
                    if(attempt==0)throw IllegalStateException("No signed receipt")
                    "confirmed"
                },attach={bound+=it})
            }catch(_:IllegalStateException){assertEquals(emptyList<String>(),bound)}
        }
        assertEquals(listOf(original,original),keys);assertEquals(listOf("confirmed"),bound)
    }
}
