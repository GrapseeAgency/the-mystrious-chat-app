package app.pulse.protocol

import kotlinx.serialization.Serializable
import java.time.Instant

private val reportPost=Regex("[A-Za-z0-9_-]{1,128}")
private val reportContinuation=Regex("rr1\\.[0-9]{1,19}\\.0\\.[0-9]{1,19}\\.[0-9a-f]{64}")
private fun reportTime(value:String)=value.takeIf{it.length in 16..50}?.let{runCatching{Instant.parse(it)}.getOrNull()}

data class UpdateReportReviewPage(val cursor:String="",val after:String=""){
    fun valid()=if(cursor.isEmpty()) after.isEmpty() else reportContinuation.matches(cursor) && reportPost.matches(after)
}
@Serializable data class UpdateFiledReport(val postId:String,val status:String,val submittedAt:String,val reviewedAt:String?=null){
    fun valid():Boolean{
        if(!reportPost.matches(postId))return false
        val sent=reportTime(submittedAt) ?: return false
        return when(status){
            "received"->reviewedAt==null
            "reviewed"->reviewedAt?.let(::reportTime)?.let{!it.isBefore(sent)}==true
            else->false
        }
    }
}
@Serializable data class UpdateReportHistory(val viewerId:String,val requestedCursor:String,val requestedAfter:String,val items:List<UpdateFiledReport>,val next:String?=null){
    val older:UpdateReportReviewPage? get()=next?.let{token->items.lastOrNull()?.let{UpdateReportReviewPage(token,it.postId)}}
    fun checked(owner:String,r:UpdateReportReviewPage):UpdateReportHistory{
        require(owner.isNotEmpty() && viewerId==owner && r.valid() && requestedCursor==r.cursor && requestedAfter==r.after &&
            items.size<=30 && items.distinctBy{it.postId}.size==items.size && items.all{it.valid() && it.postId!=r.after} &&
            (next==null || (items.size==30 && next!=r.cursor && older?.valid()==true)))
        return this
    }
}
