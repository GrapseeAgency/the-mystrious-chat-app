package app.pulse.android.mirror

/** Handles returned by an OS picker belong to one editor, including across
 * the native picker’s lifecycle transition. They are not a publication. */
internal data class UpdateMediaPickReview(val account:String,val draft:String,val slots:Int) {
    enum class Result { Ignore, Overflow, Accept }
    enum class Stage { Wait, Discard, Ready }
    /** A returned handle retains its ORIGINAL review, including across rechecks and retry. */
    fun stage(owner:String?,editor:String,foreground:Boolean,journalReady:Boolean,pending:Boolean,
              editable:Boolean,available:Int,remaining:Int):Stage = when {
        !foreground -> Stage.Wait
        account.isBlank() || account!=owner || draft.isBlank() || draft!=editor -> Stage.Discard
        !journalReady -> Stage.Wait
        pending || !editable || decide(owner,editor,available,remaining,true)!=Result.Accept -> Stage.Discard
        else -> Stage.Ready
    }
    fun decide(owner:String?,editor:String,available:Int,count:Int,editable:Boolean):Result = when {
        account.isBlank() || draft.isBlank() || account!=owner || draft!=editor || !editable ||
            slots !in 1..8 || available !in 0..8 || count<=0 -> Result.Ignore
        count>minOf(slots,available) -> Result.Overflow
        else -> Result.Accept
    }
}

/** Same gate for Photos and Files. No provider read, upload or local binding
 * may cross a boundary without rechecking the original selection and journal. */
internal suspend fun <Media, Receipt> stageReviewedUpdateMedia(
    cleared:suspend ()->Boolean, read:suspend ()->Media,
    upload:suspend (Media)->Receipt, attach:(Receipt)->Unit
) {
    if(!cleared())return
    val media=read()
    if(!cleared())return
    val receipt=upload(media)
    if(cleared())attach(receipt)
}
