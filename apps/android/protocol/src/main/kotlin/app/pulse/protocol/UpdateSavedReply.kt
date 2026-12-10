package app.pulse.protocol

import kotlinx.serialization.Serializable

private val savedReplyID=Regex("[A-Za-z0-9_-]{1,128}")
data class UpdateSavedReplyTarget(val root:String,val reply:String){
    fun valid()=root!=reply && savedReplyID.matches(root) && savedReplyID.matches(reply)
    fun path():String{require(valid());return "/api/v2/updates/posts/$root/discussion/$reply/saved"}
}
@Serializable data class UpdateSavedReplyContext(val viewerId:String,val rootId:String,val replyId:String,val parent:UpdateThreadHeader,val reply:UpdateNote){
    fun checked(viewer:String,t:UpdateSavedReplyTarget):UpdateSavedReplyContext{
        require(viewer.isNotBlank() && viewerId==viewer && t.valid() && rootId==t.root && replyId==t.reply &&
            parent.matchesRoot(t.root) && reply.id==t.reply && reply.kind=="reply" && reply.parentId==t.root && reply.allowedProjection() && reply.saved)
        return this
    }
}
@Serializable data class UpdateReplySaveReceipt(val viewerId:String,val rootId:String,val replyId:String,val saved:Boolean){
    fun check(viewer:String,t:UpdateSavedReplyTarget,enabled:Boolean){
        require(viewer.isNotBlank() && viewerId==viewer && t.valid() && rootId==t.root && replyId==t.reply && saved==enabled)
    }
}
