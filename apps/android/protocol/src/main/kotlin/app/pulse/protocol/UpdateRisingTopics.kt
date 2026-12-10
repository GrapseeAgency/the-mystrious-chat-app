package app.pulse.protocol

import kotlinx.serialization.Serializable

private val trendID=Regex("[A-Za-z0-9_-]{1,128}")
private val trendLanguage=Regex("[a-z]{2,3}(?:-[a-z0-9]{2,8}){0,3}")
private val trendTopic=Regex("[a-z0-9-]{1,48}")
private val trendCursor=Regex("rt1\\.[0-9]{1,19}\\.0\\.[0-9]{1,19}\\.[0-9a-f]{64}")
private val trendRequest=Regex("[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}")

data class UpdateTrendRequest(val requestId:String,val language:String="",val topic:String="",val cursor:String="",val openId:String=""){
    companion object{fun acceptsLanguage(value:String)=value.isEmpty() || trendLanguage.matches(value)}
    fun valid()=trendRequest.matches(requestId) && acceptsLanguage(language) &&
        (topic.isEmpty() || trendTopic.matches(topic)) && (topic.isNotEmpty() || (cursor.isEmpty() && openId.isEmpty())) &&
        (cursor.isEmpty() || trendCursor.matches(cursor)) && (openId.isEmpty() || (cursor.isEmpty() && trendID.matches(openId)))
}
@Serializable data class UpdateRisingTopic(val topic:String,val label:String)
@Serializable data class UpdateTrendPage(val viewerId:String,val requestId:String,val language:String,val topic:String,val requestedCursor:String,
    val openId:String,val topics:List<UpdateRisingTopic>,val items:List<UpdateNote>,val next:String?=null){
    fun checked(owner:String,r:UpdateTrendRequest):UpdateTrendPage{
        require(owner.isNotBlank() && viewerId==owner && r.valid() && requestId==r.requestId && language==r.language && topic==r.topic &&
            requestedCursor==r.cursor && openId==r.openId && topics.size<=15 && topics.distinctBy{it.topic}.size==topics.size &&
            topics.all{trendTopic.matches(it.topic) && it.label.isNotBlank() && it.label.codePointCount(0,it.label.length)<=160})
        if(topic.isEmpty())require(items.isEmpty() && next==null) else{
            require(topics.singleOrNull()?.topic==topic && items.size<=30 && items.distinctBy{it.id}.size==items.size &&
                items.all{p->p.kind=="post" && p.audience=="public" && p.allowedProjection() && p.parentId==null && topic in p.topics &&
                    (language.isEmpty() || p.language?.let{trendLanguage.matches(it) && it.substringBefore('-')==language.substringBefore('-')}==true)} &&
                (next==null || (openId.isEmpty() && items.size==30 && next!=r.cursor && trendCursor.matches(next))) &&
                (openId.isEmpty() || (items.singleOrNull()?.id==openId && next==null)))
        };return this
    }
}
