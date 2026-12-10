package app.pulse.protocol

import kotlinx.serialization.Serializable

private val followedID=Regex("[A-Za-z0-9_-]{1,128}")
data class UpdateFollowedReplyTarget(val carrier:String,val root:String,val reply:String,val author:String,val surface:String,val snapshot:String?){
    fun valid()=listOf(carrier,root,reply,author).all(followedID::matches) && reply!=root && reply!=carrier && surface in setOf("for-you","following","saved") && (if(surface=="for-you") snapshot?.let(followedID::matches)==true else snapshot==null)
    fun path():String{require(valid());return "/api/v2/updates/posts/$carrier/followed-replies/$reply?surface=$surface"+(snapshot?.let{"&snapshot=$it"} ?: "")}
}
fun UpdateNote.followedTarget(lane:UpdateLane,snapshot:String?):UpdateFollowedReplyTarget?{
    val hint=followedReply ?: return null
    val expected=when(kind){"post","quote"->id;"repost"->original?.id;else->null} ?: return null
    if((lane==UpdateLane.Saved && !saved) || hint.rootId!=expected || hint.authorId==null || hint.name.isBlank() || hint.body.codePointCount(0,hint.body.length)>240 || hint.mediaCount !in 0..8)return null
    return UpdateFollowedReplyTarget(id,expected,hint.id,hint.authorId,lane.wire,if(lane==UpdateLane.ForYou)snapshot else null).takeIf{it.valid()}
}
@Serializable data class UpdateFollowedReplyRead(val viewerId:String,val carrierId:String,val rootId:String,val replyId:String,
    val authorId:String,val surface:String,val snapshot:String?=null,val parent:UpdateThreadHeader,val reply:UpdateNote){
    fun checked(owner:String,t:UpdateFollowedReplyTarget):UpdateFollowedReplyRead{
        require(owner.isNotEmpty() && viewerId==owner && t.valid() && carrierId==t.carrier && rootId==t.root && replyId==t.reply &&
            authorId==t.author && surface==t.surface && snapshot==t.snapshot && parent.matchesRoot(t.root) && reply.id==t.reply && reply.author.id==t.author &&
            reply.kind=="reply" && reply.parentId==t.root && reply.allowedProjection());return this
    }
}
