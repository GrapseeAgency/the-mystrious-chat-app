package app.pulse.protocol

import kotlinx.serialization.Serializable
import java.time.Instant

private val authorCaseId=Regex("[A-Za-z0-9_-]{1,128}")
private val authorCaseToken=Regex("ac1\\.[0-9]{1,19}\\.0\\.[0-9]{1,19}\\.[0-9a-f]{64}")
private fun validCaseDate(s:String)=s.length in 16..50 && runCatching{Instant.parse(s)}.isSuccess

enum class UpdateCaseScope(val wire:String,val label:String) {
    Active("active","Active holds"), Submitted("submitted","My appeals")
}
data class UpdateCaseRequest(val scope:UpdateCaseScope,val cursor:String=""){
    fun path():String{require(cursor.isEmpty() || authorCaseToken.matches(cursor));return "/api/v2/updates/moderation?receipt=1&scope="+scope.wire+
        if(cursor.isEmpty())"" else "&cursor="+cursor}
}
data class UpdateCaseTarget(val post:String,val hold:String){
    fun valid()=authorCaseId.matches(post) && hold.toLongOrNull()?.let{it>0 && it.toString()==hold}==true
    fun path():String{require(valid());return "/api/v2/updates/posts/$post/appeal/$hold?receipt=1"}
}
@Serializable data class UpdateAuthorCase(val postId:String,val holdVersion:String,val held:Boolean,val status:String,
    val heldAt:String,val submittedAt:String?=null,val resolvedAt:String?=null){
    val target:UpdateCaseTarget get()=UpdateCaseTarget(postId,holdVersion)
    fun valid():Boolean=target.valid() && validCaseDate(heldAt) && submittedAt?.let(::validCaseDate)!=false &&
        resolvedAt?.let(::validCaseDate)!=false && when(status){
            "eligible" -> held && submittedAt==null && resolvedAt==null
            "pending" -> held && submittedAt!=null && resolvedAt==null
            "accepted" -> !held && submittedAt!=null && resolvedAt!=null
            "denied" -> submittedAt!=null && resolvedAt!=null
            "closed" -> !held && ((submittedAt==null)==(resolvedAt==null))
            else -> false
        }
}
@Serializable data class UpdateAuthorCases(val viewerId:String,val scope:String,val requestedCursor:String,val items:List<UpdateAuthorCase>,val next:String?=null){
    fun checked(viewer:String,r:UpdateCaseRequest):UpdateAuthorCases{
        require(viewer.isNotBlank() && viewerId==viewer && scope==r.scope.wire && requestedCursor==r.cursor && items.size<=30 &&
            items.distinctBy{it.target}.size==items.size && items.all{it.valid() && if(r.scope==UpdateCaseScope.Active) it.held else it.submittedAt!=null} &&
            (next==null || (items.size==30 && authorCaseToken.matches(next) && next!=r.cursor)))
        return this
    }
}
@Serializable data class UpdateAuthorCaseReceipt(val viewerId:String,val item:UpdateAuthorCase){
    fun checked(viewer:String,t:UpdateCaseTarget,submitted:Boolean=false):UpdateAuthorCase{
        require(viewer.isNotBlank() && viewerId==viewer && item.target==t && item.valid() && (!submitted || item.submittedAt!=null))
        return item
    }
}
