package app.pulse.protocol

import kotlinx.serialization.Serializable

// An Updates screen never persists post bodies or mixes two ranking snapshots.
private val updateID = Regex("[A-Za-z0-9_-]{1,128}")
enum class UpdateLane(val wire: String) { ForYou("for-you"), Following("following"), Saved("saved") }

data class UpdateWindow(
    val lane: UpdateLane, val snapshot: String? = null, val after: Int? = null,
    val before: String? = null, val anchor: String? = null,
) {
    fun query(): String {
        require(snapshot == null || updateID.matches(snapshot))
        require(anchor == null || updateID.matches(anchor))
        require(before == null || (before.toLongOrNull()?.let { it > 0 } == true && before.all(Char::isDigit)))
        require(after == null || after in 0..300)
        require(anchor == null || (before == null && after == null))
        require(if (lane == UpdateLane.ForYou) before == null && (snapshot == null) == (after == null && anchor == null)
                else snapshot == null && after == null)
        return buildString {
            append("mode=").append(lane.wire)
            snapshot?.let { append("&snapshot=").append(it) }; after?.let { append("&after=").append(it) }
            before?.let { append("&before=").append(it) }; anchor?.let { append("&anchor=").append(it) }
        }
    }
}
@Serializable data class UpdateAuthor(val id: String, val name: String, val username: String? = null, val avatar:String?=null)
@Serializable data class UpdateAttachment(val id: String, val mime: String, val description: String = "", val hasPoster: Boolean = false)
@Serializable data class UpdateOriginal(val id: String, val body: String, val audience:String?=null, val createdAt:String?=null, val author: UpdateAuthor, val media: List<UpdateAttachment> = emptyList(),val truncated:Boolean=false)
data class UpdateQuoteTarget(val quote:String,val original:String,val saved:Boolean){
    val surface:String get()=if(saved)"saved" else "feed"
    fun path():String{require(updateID.matches(quote) && updateID.matches(original) && quote!=original)
        return "/api/v2/updates/posts/$quote/quoted-original/$original?surface=$surface"}
}
@Serializable data class UpdateQuotedSource(val id:String,val kind:String,val audience:String,val createdAt:String,val body:String,val author:UpdateAuthor,val media:List<UpdateAttachment>)
@Serializable data class UpdateQuoteRead(val viewerId:String,val quoteId:String,val originalId:String,val surface:String,val source:UpdateQuotedSource){
    fun checked(owner:String,target:UpdateQuoteTarget):UpdateQuotedSource{
        require(owner.isNotBlank() && viewerId==owner && quoteId==target.quote && originalId==target.original && quoteId!=originalId && surface==target.surface &&
            source.id==originalId && source.kind=="post" && source.audience in setOf("public","connections") && updateID.matches(source.author.id) &&
            source.body.codePointCount(0,source.body.length)<=5000 && source.media.size<=8 && source.media.distinctBy{it.id}.size==source.media.size &&
            source.media.all{updateID.matches(it.id) && it.mime in setOf("image/jpeg","image/png","video/mp4") && it.description.codePointCount(0,it.description.length)<=1000})
        return source
    }
}
@Serializable data class UpdateReplyHint(val id: String, val name: String, val body: String, val mediaCount: Int = 0,
    val authorId:String?=null,val rootId:String?=null,val hasMoreText:Boolean=false)
@Serializable data class UpdateNote(val id: String, val kind: String, val audience: String, val body: String,
    val createdAt: String, val author: UpdateAuthor, val original: UpdateOriginal? = null,
    val originalUnavailable: Boolean = false, val media: List<UpdateAttachment> = emptyList(), val nodded: Boolean,
    val saved: Boolean, val followedReply: UpdateReplyHint? = null, val parentId:String?=null,
    val language:String?=null,val topics:List<String> = emptyList())
internal fun UpdateNote.allowedProjection():Boolean {
    fun mediaOK(items:List<UpdateAttachment>)=items.size<=8 && items.map{it.id}.distinct().size==items.size &&
        items.all{updateID.matches(it.id) && it.mime in setOf("image/jpeg","image/png","video/mp4")}
    return updateID.matches(id) && updateID.matches(author.id) && audience in setOf("public","connections") &&
        mediaOK(media) && when(kind){
            "post","reply"->original==null && !originalUnavailable
            "quote","repost"->if(originalUnavailable) kind=="quote" && original==null
                else original!=null && original.id!=id && updateID.matches(original.id) && updateID.matches(original.author.id) && mediaOK(original.media) &&
                    (!original.truncated || (kind=="quote" && original.body.codePointCount(0,original.body.length)==400))
            else->false
        }
}
@Serializable data class UpdatePage(val viewerId: String, val mode: String, val items: List<UpdateNote>,
    val snapshot: String? = null, val nextAfter: Int? = null, val nextBefore: String? = null, val anchorId: String? = null,
    val anchorIndex: Int? = null) {
    fun checked(owner: String, request: UpdateWindow): UpdatePage {
        require(owner.isNotBlank() && viewerId == owner && mode == request.lane.wire && items.size <= 30)
        require(items.all { it.allowedProjection() && (request.lane!=UpdateLane.Saved || it.saved) } &&
            items.map { it.id }.distinct().size == items.size)
        require(if (request.lane == UpdateLane.ForYou) snapshot != null && updateID.matches(snapshot) &&
            (request.snapshot == null || request.snapshot == snapshot) && nextBefore == null &&
            (nextAfter == null || nextAfter in ((request.after ?: 0)+1)..300)
            else snapshot == null && nextAfter == null && (nextBefore == null || (nextBefore.toLongOrNull()?.let { it > 0 && it < (request.before?.toLongOrNull() ?: Long.MAX_VALUE) } == true)))
        require(if (request.anchor == null) anchorId == null && anchorIndex == null
            else anchorId == request.anchor && anchorIndex != null && items.getOrNull(anchorIndex)?.id == anchorId)
        return this
    }
    fun continuation(lane: UpdateLane): UpdateWindow? = when (lane) {
        UpdateLane.ForYou -> nextAfter?.let { UpdateWindow(lane,snapshot=snapshot,after=it) }
        UpdateLane.Following,UpdateLane.Saved -> nextBefore?.let { UpdateWindow(lane,before=it) }
    }
}

private val updateSearchContinuation = Regex("s1\\.[0-9]{1,19}\\.[0-9]{1,7}\\.[0-9]{1,19}\\.[0-9a-f]{64}")
data class UpdateSearchRequest(val query:String,val requestId:String,val cursor:String="",val openId:String=""){
    fun valid()=query==query.trim() && query.codePointCount(0,query.length) in 2..100 && '\u0000' !in query &&
        Regex("[a-fA-F0-9]{8}(-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}").matches(requestId) &&
        (cursor.isEmpty() || updateSearchContinuation.matches(cursor)) && (openId.isEmpty() || (cursor.isEmpty() && updateID.matches(openId)))
}
@Serializable data class UpdateSearchPage(val viewerId:String,val requestId:String,val requestedCursor:String,val openId:String,
    val items:List<UpdateNote>,val next:String?=null){
    fun checked(owner:String,r:UpdateSearchRequest):UpdateSearchPage{
        require(r.valid() && owner.isNotEmpty() && viewerId==owner && requestId==r.requestId && requestedCursor==r.cursor && openId==r.openId)
        require(items.size<=30 && items.map{it.id}.distinct().size==items.size && items.all{it.allowedProjection() && it.kind in setOf("post","quote") &&
            it.audience=="public" && (it.original==null || it.original.audience=="public")})
        require((next==null || (items.size==30 && updateSearchContinuation.matches(next) && next!=requestedCursor)) &&
            (openId.isEmpty() || (next==null && items.singleOrNull()?.id==openId)))
        return this
    }
}

enum class UpdateSignal(val wire: String) { Nod("nod"), Save("save"), Hide("hide"), NotInterested("not-interested") }
@Serializable data class UpdateFreshness(val viewerId:String,val head:String,val count:Int,val hasMore:Boolean)
@Serializable data class UpdateSignalReceipt(val viewerId: String, val postId: String, val signal: String, val enabled: Boolean)
enum class UpdateRelationKind(val wire:String,val path:String){Following("following","following"),Muted("mute","mutes")}
@Serializable data class UpdateManagedAccount(val authorId:String,val profile:UpdateAuthor?=null)
@Serializable data class UpdateManagedPage(val viewerId:String,val relationship:String,val revision:Long,val requestedAfter:String?=null,val items:List<UpdateManagedAccount>,val nextAfter:String?=null){
    fun checked(owner:String,kind:UpdateRelationKind,after:String?,generation:Long?):UpdateManagedPage{
        val ids=items.map{it.authorId};require(owner.isNotBlank() && viewerId==owner && relationship==kind.wire && requestedAfter==after &&
            revision>=0 && (generation==null || generation==revision) && (after==null)==(generation==null) && items.size<=50 &&
            ids.distinct().sorted()==ids && items.all{updateID.matches(it.authorId) && it.authorId!=owner && (after==null || it.authorId>after) && (it.profile==null || it.profile.id==it.authorId)} &&
            (nextAfter==null || (items.size==50 && nextAfter==ids.lastOrNull())))
        return this
    }
}
@Serializable data class UpdateManagedReceipt(val viewerId:String,val authorId:String,val relationship:String,val revision:Long,val enabled:Boolean,val outcome:String){
    fun verified(owner:String,kind:UpdateRelationKind,entry:UpdateManagedAccount,from:UpdateManagedPage):Boolean =
        viewerId==owner && authorId==entry.authorId && relationship==kind.wire && !enabled && from.revision in 0 until Long.MAX_VALUE &&
        revision==from.revision+1 && outcome in setOf("removed","notPresent")
}
data class UpdateFollowTarget(val postId:String,val authorId:String,val role:String){
    fun valid(owner:String)=owner.isNotBlank() && authorId!=owner && updateID.matches(authorId) && updateID.matches(postId) && role in setOf("author","reposter")
}
@Serializable data class UpdateFollowReview(val viewerId:String,val authorId:String,val postId:String,val role:String,val relationship:String,val enabled:Boolean,val revision:Long){
    fun checked(owner:String,t:UpdateFollowTarget):UpdateFollowReview{
        require(t.valid(owner) && viewerId==owner && authorId==t.authorId && postId==t.postId && role==t.role && relationship=="following" && revision>=0);return this
    }
}
@Serializable data class UpdateFollowCard(val review:UpdateFollowReview,val author:UpdateAuthor){
    fun checked(owner:String,t:UpdateFollowTarget):UpdateFollowCard{review.checked(owner,t);require(author.id==t.authorId);return this}
}
@Serializable data class UpdateFollowReceipt(val review:UpdateFollowReview,val outcome:String){
    fun checked(owner:String,t:UpdateFollowTarget,expected:UpdateFollowReview,enabled:Boolean):UpdateFollowReview{
        review.checked(owner,t);expected.checked(owner,t)
        val changed=expected.enabled!=enabled
        require(expected.revision<Long.MAX_VALUE && review.enabled==enabled && review.revision==expected.revision+(if(changed)1L else 0L) &&
            (outcome=="alreadyCurrent" || (changed && outcome=="changed")))
        return review
    }
}
@Serializable data class UpdateRelationReceipt(val viewerId:String,val authorId:String,val relationship:String,val enabled:Boolean)
private val updateLanguageTag=Regex("[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}")
@Serializable data class UpdateRankControls(val viewerId:String,val revision:Long,val languages:List<String>,val learnFromActivity:Boolean,
    val recordFeedImpressions:Boolean,val sharePublicFollowsForDiscovery:Boolean,val canSharePublicFollows:Boolean){
    fun checked(owner:String):UpdateRankControls{
        require(owner.isNotBlank() && viewerId==owner && revision>=0 && languages.size<=8 && languages.distinct().sorted()==languages &&
            languages.all{updateLanguageTag.matches(it)} && (learnFromActivity || !recordFeedImpressions) &&
            (canSharePublicFollows || !sharePublicFollowsForDiscovery))
        return this
    }
}
@Serializable data class UpdateRankControlsReceipt(val preferences:UpdateRankControls,val resetApplied:Boolean)
@Serializable data class UpdateTopic(val id: String, val label: String)
@Serializable data class UpdatePostCatalog(val viewerId:String,val catalog:List<UpdateTopic>){
    fun checked(owner:String):List<UpdateTopic>{
        require(owner.isNotBlank() && viewerId==owner && catalog.distinctBy{it.id}.size==catalog.size &&
            catalog.all{updateTopicSlug.matches(it.id) && it.label.isNotBlank()})
        return catalog
    }
}
@Serializable data class UpdateInterestReview(val viewerId:String,val revision:Long,val topics:List<String>){
    fun checked(owner:String):UpdateInterestReview {
        require(owner.isNotBlank() && viewerId==owner && revision>=0 && topics.size<=25 &&
            topics.distinct().sorted()==topics && topics.all{updateTopicSlug.matches(it)})
        return this
    }
}
private val updateTopicSlug=Regex("[a-z0-9-]{1,48}")
@Serializable data class UpdateInterests(val catalog:List<UpdateTopic>,val review:UpdateInterestReview){
    fun checked(owner:String):UpdateInterests {
        review.checked(owner)
        val keys=catalog.map{it.id}.toSet()
        require(keys.size==catalog.size && catalog.all{updateTopicSlug.matches(it.id) && it.label.isNotBlank()} && keys.containsAll(review.topics))
        return this
    }
}

@Serializable data class UpdateActivityEvent(val eventId:String,val subjectId:String,val kind:String,val createdAt:String,val readAt:String?=null,val actor:UpdateAuthor){
    fun valid(owner:String)=updateID.matches(eventId) && updateID.matches(subjectId) && eventId!=subjectId && updateID.matches(actor.id) &&
        actor.id!=owner && actor.name.isNotBlank() && kind in setOf("reply","quote","repost") && createdAt.isNotBlank() && readAt?.isBlank()!=true
    val actionLabel:String get()=when(kind){"reply"->"replied to your update";"quote"->"quoted your update";else->"reposted your update"}
}
@Serializable data class UpdateActivityWindow(val viewerId:String,val unreadOnly:Boolean,val requestedBefore:String?=null,val items:List<UpdateActivityEvent>,val nextBefore:String?=null){
    fun checked(owner:String,unread:Boolean,before:String?):UpdateActivityWindow {
        require(owner.isNotBlank() && viewerId==owner && unreadOnly==unread && requestedBefore==before && items.size<=30 &&
            items.map{it.eventId}.distinct().size==items.size && items.all{it.valid(owner) && (!unread || it.readAt==null)} &&
            (nextBefore==null || (items.size==30 && nextBefore.toLongOrNull()?.let{it>0 && it<(before?.toLongOrNull()?:Long.MAX_VALUE)}==true)))
        return this
    }
}
@Serializable data class UpdateActivityDetail(val viewerId:String,val eventId:String,val subjectId:String,val event:UpdateNote,val subject:UpdateNote){
    fun checked(owner:String,from:UpdateActivityEvent):UpdateActivityDetail {
        require(from.valid(owner) && viewerId==owner && eventId==from.eventId && subjectId==from.subjectId && event.id==eventId &&
            subject.id==subjectId && subject.author.id==owner && event.author.id==from.actor.id && event.kind==from.kind &&
            event.allowedProjection() && subject.allowedProjection() && subject.kind in setOf("post","quote") &&
            (if(event.kind=="reply")event.parentId==subjectId else event.original?.id==subjectId && !event.originalUnavailable))
        return this
    }
}
@Serializable data class UpdateActivityReceipt(val viewerId:String,val requestedEventIds:List<String>,val readEventIds:List<String>){
    fun checked(owner:String,requested:List<String>):List<String>{
        require(viewerId==owner && requested==requestedEventIds && readEventIds==readEventIds.distinct().sorted() && requested.containsAll(readEventIds));return readEventIds
    }
}
enum class UpdateReplyOrder(val wire:String,val label:String){Latest("latest","Latest"),Relevant("relevant","Relevant")}
data class UpdateThreadWindow(val root:String,val order:UpdateReplyOrder,val cursor:String=""){
    fun valid()=updateID.matches(root) && (cursor.isEmpty() || threadCursor.matches(cursor))
    fun path():String{require(valid());return "/api/v2/updates/posts/"+root+"/discussion?order="+order.wire+(if(cursor.isEmpty())"" else "&cursor="+cursor)}
    companion object{val threadCursor=Regex("r1\\.[0-9]{1,19}\\.[0-3]\\.[0-9]{1,19}\\.[0-9a-f]{64}")}
}
@Serializable data class UpdateThreadHeader(val id:String,val kind:String,val body:String,val hasMore:Boolean,val audience:String,val author:UpdateAuthor)
internal fun UpdateThreadHeader.matchesRoot(root:String)=id==root && kind in setOf("post","quote") && audience in setOf("public","connections") && updateID.matches(author.id) &&
    body.codePointCount(0,body.length)<=360 && (!hasMore || body.codePointCount(0,body.length)==360)
fun UpdateThreadHeader.confirms(full:UpdateNote):Boolean = matchesRoot(full.id) && full.kind==kind && full.audience==audience && full.author.id==author.id &&
    (if(hasMore)full.body.codePointCount(0,full.body.length)>360 && full.body.startsWith(body) else full.body==body)
fun UpdateNote.checkedAsDetail(root:String):UpdateNote {
    require(updateID.matches(root) && id==root && kind in setOf("post","quote") && body.codePointCount(0,body.length)<=5000 && allowedProjection());return this
}
@Serializable data class UpdateThreadPage(val viewerId:String,val rootId:String,val order:String,val requestedCursor:String,
    val parent:UpdateThreadHeader,val items:List<UpdateNote>,val next:String?=null){
    fun checked(owner:String,r:UpdateThreadWindow):UpdateThreadPage{
        require(r.valid() && owner.isNotEmpty() && viewerId==owner && rootId==r.root && requestedCursor==r.cursor && order==r.order.wire)
        require(parent.matchesRoot(rootId))
        require(items.size<=30 && items.map{it.id}.distinct().size==items.size && items.all{it.id!=rootId && it.kind=="reply" && it.parentId==rootId && it.allowedProjection()})
        require(next==null || (items.size==30 && next!=requestedCursor && UpdateThreadWindow.threadCursor.matches(next)))
        return this
    }
}
@Serializable data class UpdateDiscussion(val viewerId:String,val rootId:String,val items:List<UpdateNote>,val nextBefore:String?=null) {
    fun checked(owner:String,root:String,before:String?):UpdateDiscussion{
        require(viewerId==owner && rootId==root && items.size<=30 && items.map{it.id}.distinct().size==items.size)
        require(items.all{it.kind=="reply" && it.parentId==root && it.allowedProjection()})
        require(nextBefore==null || (nextBefore.toLongOrNull()?.let{it>0 && it<(before?.toLongOrNull()?:Long.MAX_VALUE)}==true))
        return this
    }
}
enum class UpdatePublicationKind(val wire:String){Post("post"),Reply("reply"),Quote("quote"),Repost("repost")}
data class UpdateTarget(val kind:UpdatePublicationKind=UpdatePublicationKind.Post,val id:String?=null){
    fun valid() = if(kind==UpdatePublicationKind.Post) id==null else id!=null && updateID.matches(id)
}

@Serializable data class UpdateAttachmentInput(val id:String,val description:String="")
@Serializable data class UpdateDraftData(val body:String="",val audience:String="",val language:String?=null,val media:List<UpdateAttachmentInput>?=null,val topics:List<String>?=null){
    fun valid():Boolean{
        val attachments=media.orEmpty()
        return body.codePointCount(0,body.length)<=5000 && '\u0000' !in body && audience in setOf("","public","connections") &&
            (language.isNullOrEmpty() || Regex("[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}").matches(language)) &&
            topics.orEmpty().size<=5 && topics.orEmpty().all{Regex("[a-z0-9-]{1,48}").matches(it)} &&
            attachments.size<=8 && attachments.distinctBy{it.id}.size==attachments.size && attachments.all{updateID.matches(it.id) &&
                it.description.codePointCount(0,it.description.length)<=1000 && '\u0000' !in it.description}
    }
}
@Serializable data class UpdateDraftWindow(val viewerId:String,val revision:Long,val draft:UpdateDraftData?,val unavailableMediaIds:List<String>){
    fun checked(owner:String):UpdateDraftWindow{require(viewerId==owner && revision>=0 && (draft==null || revision>0 && draft.valid()) &&
        unavailableMediaIds.distinct().size==unavailableMediaIds.size && unavailableMediaIds.size<=8 && unavailableMediaIds.all{id->draft?.media?.any{it.id==id}==true});return this}
}
@Serializable data class UpdateOwnerEdit(val viewerId:String,val postId:String,val body:String,val revision:Long,val media:List<UpdateAttachmentInput>){
    fun checked(owner:String,post:String):UpdateOwnerEdit {
        require(owner.isNotBlank() && viewerId==owner && postId==post && updateID.matches(post) && revision>=0 &&
            UpdateDraftData(body=body,media=media).valid());return this
    }
}
enum class UpdateOwnerAction(val wire:String){Restrict("restrict"),Delete("delete")}
data class UpdateDraftSettings(val revision:Long?=null,val language:String?=null,val topics:List<String> = emptyList())
@Serializable data class UpdateUploadProof(val id:String,val mime:String,val viewerId:String,val clientId:String,val inputSha256:String)
@Serializable data class UpdatePublication(val id:String,val replayed:Boolean,val viewerId:String,val clientId:String,val parentId:String?=null)
enum class UpdateSendState(val wire:String){Committed("committed"),Cancelled("cancelled"),NotObserved("notObserved")}
@Serializable data class UpdatePublicationStatus(val viewerId:String,val clientId:String,val state:String){
    fun checked(owner:String,key:String):UpdateSendState{
        require(viewerId==owner && clientId==key);return UpdateSendState.values().single{it.wire==state}
    }
}
