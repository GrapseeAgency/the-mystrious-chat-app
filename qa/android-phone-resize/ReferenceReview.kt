package app.pulse.android

import android.content.Context
import app.pulse.data.local.ConversationEntity
import app.pulse.data.local.DraftEntity
import app.pulse.data.local.MessageEntity
import app.pulse.data.local.PulseDatabase
import app.pulse.domain.model.*
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.checkedAsDetail
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.withContext
import kotlinx.serialization.builtins.ListSerializer
import java.security.MessageDigest
import java.time.Instant

/**
 * Only attached by explicit build flag, in the INTERNET-less demo DEBUG package.
 * The package reads the same Room database and composes the same MirrorRoot routes
 * as the connected app. This adapter substitutes only data normally needing a
 * signed server, never a composable, an arbitrary URI, a real account or media.
 */
internal object ReferenceReview {
    const val OWNER = "local_anuxeve_demo"
    private val names = listOf("Mira Sen", "Nico Vale", "Tess Park", "Ilan Roy", "Ari Cruz", "Sana Noor", "Lena Ray")
    private val inks = listOf("amber","teal","rose","violet","emerald","pink","cyan")
    private val art = listOf("valley","portrait","street","dunes")
    private fun room(i: Int) = "c_reference_qa_$i"
    private fun peer(i: Int) = "qa_contact_$i"
    private fun member(i: Int) = User(peer(i), names[i], names[i].lowercase().replace(" ","."), color = inks[i])
    private const val CREW="g_reference_qa_crew"
    private const val STICKER_CONTEXT_PHOTO = "qa_sticker_context_photo"
    private val media = mapOf(STICKER_CONTEXT_PHOTO to "street") + (0..3).associate { "qa_photo_$it" to art[it] } + (0..2).associate { "qa_group_photo_$it" to art[it] }
    private val storyIds = (0..3).associate { "qa_story_$it" to art[it] } + mapOf("qa_own_story" to "dunes", "qa_viewed_second" to "street")
    private val avatars = ReviewPhotoStudio.identityKeys.mapIndexed { index, key -> peer(index) to key }.toMap()
    private val assets = art + ReviewPhotoStudio.identityKeys
    // Normal avatar rendering accepts only content-address-shaped upload filenames.
    // Keep the production validator intact and hand it an exact allowlisted synthetic name.
    private fun leaf(name: String):String {
        val i=assets.indexOf(name);require(i>=0)
        return (i+1).toString(16).padStart(32,'0')+".jpg"
    }
    suspend fun seed(db: PulseDatabase, owner: DemoIdentity) {
        require(owner.id == OWNER)
        if (db.conversationDao().byId(room(0)) != null) return
        val now = Instant.now().minusSeconds(20*60)
        var basis:MessageEntity?=null
        val folder = "qa_photo_"
        names.indices.forEach { i ->
            val mine = owner.id
            val author = peer(i)
            val at = now.minusSeconds(i*320L)
            val records = mutableListOf<MessageEntity>()
            fun msg(body: String="", me: Boolean=false, kind: String="TEXT", id: String="qa_line_${i}_${records.size}",
                    asset: String?=null, payload: String?=null, heart: Boolean=false) {
                records.add(MessageEntity(id=id,conversationId=room(i),authorId=if(me) mine else author,authorName=if(me) owner.name else names[i],
                    kind=kind,body=body,createdAt=at.plusSeconds(records.size*11L).toString(),editedAt=null,deletedAt=null,
                    replyToId=null,threadRootId=null,pinnedAt=null,reactionsJson=if (heart) """[{"emoji":"❤","userId":"$mine"}]""" else null,
                    replyToBody=null,replyToAuthor=null,senderColor=if(me) owner.color else inks[i], viaAutomation=false,durationMs=null,
                    imagePath=asset,audioPath=null,filePath=null,fileName=null,fileSize=null,payloadJson=payload))
            }
            when(i) {
                0 -> {
                    msg("Have you seen these yet?",me=true)
                    msg("The observatory sent its field notes.")
                    msg(kind="IMAGE",id=folder+3,asset=leaf(art[3]))
                    msg("And here are my favorite three.")
                    repeat(3) { j -> msg(kind="IMAGE",id=folder+j,asset=leaf(art[j]),heart=j==0) }
                    msg("The first one is going on my wall.",me=true)
                    msg("I thought you would pick that one.")
                }
                1 -> {
                    msg(kind="IMAGE", id=STICKER_CONTEXT_PHOTO, asset=leaf("street"))
                    msg("Want to grab dinner tonight?",me=true);msg("Depends.");msg("Are you buying?")
                    msg(me=true,kind="STICKER",payload="""{"emoji":"paw","pack":"Nature"}""")
                    msg("Only if you pick the place.",me=true);msg("Dangerous deal 😏")
                    msg("Perfect, let's risk it.",me=true)
                }
                2 -> msg("The prints are ready whenever you are.")
                3 -> msg("See you at the studio.")
                4 -> msg("That light is perfect.")
                5 -> msg("The evening edit is up.")
                else -> msg("Saved you a seat.")
            }
            if (i==0) basis=records.first()
            val last=records.last()
            val members = listOf(ConversationMember(mine,owner.name,owner.color),ConversationMember(author,names[i],inks[i],avatar=avatars[author]?.let(::leaf)))
            db.conversationDao().upsertAll(listOf(ConversationEntity(id=room(i),kind="DM",title=names[i],lastMessagePreview=last.body,
                lastMessageAuthorName=last.authorName,lastMessageKind=last.kind,lastActivityAt=last.createdAt,
                unreadCount=if(i==2)1 else 0,isPinned=false,isMuted=false,isArchived=false,memberIdsCsv="$mine,$author",
                memberNamesCsv="${owner.name},${names[i]}",accentColor=inks[i],streakCount=0,myDraft=null,isSelf=false,
                myManualUnread=false,streakAtRiskCount=0,streakLost=false,lastMessageMine=last.authorId==mine,lastMessageDeleted=false,
                lastMessageIsReply=false,lastMessageIsImage=false,lastMessageIsAudio=false,lastMessageIsFile=false,
                lastMessageFileName=null,mutedUntilEpoch=0,otherUserId=author,isChannel=false,
                membersJson=app.pulse.protocol.PulseJson.encodeToString(ListSerializer(ConversationMember.serializer()),members))))
            db.messageDao().upsertAll(records)
        }
        // The album reference is a group, while the no-cover contact reference is
        // a different, direct room. Reuse the real conversation/member/message types.
        val shared=requireNotNull(db.conversationDao().byId(room(0)))
        val base=requireNotNull(basis)
        val members=listOf(ConversationMember(owner.id,owner.name,color=owner.color))+
            (0..2).map { i -> ConversationMember(peer(i),names[i],inks[i],avatar=avatars[peer(i)]?.let(::leaf)) }
        val groupFeed=mutableListOf<MessageEntity>()
        fun groupLine(person:Int, body:String="", photo:Int?=null){
            val name=if(person<0)owner.name else names[person]
            groupFeed.add(base.copy(id=if(photo!=null)"qa_group_photo_$photo" else "qa_group_line_${groupFeed.size}",
                conversationId=CREW,authorId=if(person<0)owner.id else peer(person),authorName=name,
                kind=if(photo!=null)"IMAGE" else "TEXT",body=body,createdAt=now.plusSeconds(300L+groupFeed.size*17L).toString(),
                senderColor=if(person<0)owner.color else inks[person],imagePath=photo?.let { leaf(art[it]) },
                reactionsJson=if(photo==0) """[{"emoji":"heart","userId":"${peer(1)}"},{"emoji":"heart","userId":"${peer(2)}"}]""" else null))
        }
        groupLine(-1,"Do we need to prepare a van?")
        groupLine(1,"Okay, I like this plan.");groupLine(0,"We can use my dad’s van.")
        repeat(3) { groupLine(0, photo=it) }
        groupLine(2,"That first view is the one.");groupLine(-1,"Meet at the studio?")
        val last=groupFeed.last()
        db.conversationDao().upsertAll(listOf(
            shared.copy(id=CREW,kind="GROUP",title="Field Notes Crew",otherUserId=null,
                memberIdsCsv=members.joinToString(","){it.id},memberNamesCsv=members.joinToString(","){it.name},
                membersJson=app.pulse.protocol.PulseJson.encodeToString(ListSerializer(ConversationMember.serializer()),members),
                lastMessagePreview=last.body,lastMessageAuthorName=owner.name,lastMessageKind=last.kind,lastMessageMine=true,
                lastActivityAt=last.createdAt),
            shared.copy(id="s_reference_qa_studio",kind="SPACE",title="Evening Studio",otherUserId=null,
                lastMessagePreview=null,lastMessageAuthorName=null,lastMessageKind=null,lastActivityAt=now.minusSeconds(42000).toString()),
        ))
        db.messageDao().upsertAll(groupFeed)
        // Synthetic offline fixture only. The native composer restores it through the ordinary Room draft DAO.
        db.draftDao().upsert(DraftEntity(CREW, "QA draft keep this unsent", now.toString()))
    }

    fun repository(ctx: Context, base: PulseRepository): PulseRepository {
        check(BuildConfig.DEBUG && BuildConfig.PULSE_REFERENCE_QA && ctx.packageName=="app.pulse.chat.demo.debug")
        check(ctx.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET)==android.content.pm.PackageManager.PERMISSION_DENIED)
        return ReviewRepo(ctx,base)
    }

    private val treatmentLock = Any()
    private val localPrivacy = mutableMapOf<String, MutableStateFlow<PersonalScreenPrivacy>>()
    @Synchronized private fun privacy(context:Context,room:String):MutableStateFlow<PersonalScreenPrivacy> =
        localPrivacy.getOrPut(room) {
            val on=context.getSharedPreferences("reference-qa-room-privacy",Context.MODE_PRIVATE).getBoolean(room,false)
            MutableStateFlow(PersonalScreenPrivacy(on=on,origin="offline-fixture"))
        }

    private class ReviewRepo(private val ctx:Context, private val real:PulseRepository):PulseRepository by real {
        private fun owned()= viewerId==OWNER && real.attachmentSessionKey()!=null
        private fun roomOwned(id:String)=owned() && (id==CREW || names.indices.any { room(it)==id })
        override fun observeAccountRepository() = real.observeAccountRepository().map { ReviewRepo(ctx,it) as PulseRepository }
        override fun boundToCurrentAccount():PulseRepository=ReviewRepo(ctx,real.boundToCurrentAccount())
        override fun completeLocalRoomHistory(conversationId:String) = roomOwned(conversationId)
        override fun composerTreatmentScope(room:String):app.pulse.domain.push.PushRegistrationScope? {
            val epoch=real.attachmentSessionKey() ?: return null
            if(!roomOwned(room)) return null
            return app.pulse.domain.push.PushRegistrationScope(OWNER,epoch,"local:reference-draft")
        }
        private fun readLocalTreatment(room:String):ComposerTreatment? {
            val raw=ctx.getSharedPreferences("reference-qa-interactive-drafts",Context.MODE_PRIVATE).getString(room,null) ?: return null
            val tokens=raw.split('|')
            check(tokens.size==2) { "Saved choice is unreadable" }
            return ComposerTreatment(tokens[0],tokens[1]).also { check(it.valid()) { "Saved choice is invalid" } }
        }
        override suspend fun savedComposerTreatment(scope:app.pulse.domain.push.PushRegistrationScope,room:String):Result<ComposerTreatment?> =
            withContext(Dispatchers.IO) { runCatching { synchronized(treatmentLock) {
                check(composerTreatmentScope(room)==scope);val value=readLocalTreatment(room)
                check(composerTreatmentScope(room)==scope);value
            } } }
        override suspend fun changeComposerTreatment(scope:app.pulse.domain.push.PushRegistrationScope,room:String,
            expected:ComposerTreatment?,replacement:ComposerTreatment?):Result<Unit> =
            withContext(Dispatchers.IO) { runCatching { synchronized(treatmentLock) {
                check(composerTreatmentScope(room)==scope && readLocalTreatment(room)==expected)
                require(replacement?.valid()!=false)
                val editor=ctx.getSharedPreferences("reference-qa-interactive-drafts",Context.MODE_PRIVATE).edit()
                if(replacement==null) editor.remove(room) else editor.putString(room,replacement.effect+"|"+replacement.id)
                check(editor.commit());check(composerTreatmentScope(room)==scope)
            } } }
        // QA only. The app's guard requires the disposable DEBUG package and denies INTERNET.
        private val feedLikes=mutableSetOf<String>()
        private val feedNotes by lazy {
            fun writer(i:Int)=app.pulse.protocol.UpdateAuthor(peer(i),names[i],avatar=avatars[peer(i)]?.let(::leaf))
            val stamp=Instant.now().minusSeconds(47*60)
            fun note(id:String,i:Int,body:String,art:List<Pair<String,String>>,minutes:Long)=
                app.pulse.protocol.UpdateNote(id,"post",if(i<2)"public" else "connections",body,
                    stamp.minusSeconds(minutes*60).toString(),writer(i),nodded=false,saved=false,
                    media=art.map{(key,label)->app.pulse.protocol.UpdateAttachment("qa_feed_"+key,"image/jpeg",label)})
            listOf(note("qa_press_1",0,"The last light found the valley before we did.",listOf("valley" to "Valley after dusk"),0),
                note("qa_press_2",1,"Two frames from the walk to the studio.",listOf("street" to "Street at dawn","dunes" to "Dune shadows"),12),
                note("qa_press_3",2,"A quieter corner of the studio today.",emptyList(),21))
        }
        private fun qaNote(id:String)=feedNotes.single{it.id==id}.copy(nodded=id in feedLikes)
        override fun boundUpdateReader():PulseRepository?=takeIf{owned()}
        override suspend fun readUpdates(window:app.pulse.protocol.UpdateWindow):Result<app.pulse.protocol.UpdatePage> = runCatching {
            check(owned());window.query()
            val list=when(window.lane){app.pulse.protocol.UpdateLane.ForYou->feedNotes;app.pulse.protocol.UpdateLane.Following->feedNotes.drop(1);else->emptyList()}.map{qaNote(it.id)}
            app.pulse.protocol.UpdatePage(OWNER,window.lane.wire,list,snapshot="qa_soft_inventory".takeIf{window.lane==app.pulse.protocol.UpdateLane.ForYou},
                anchorId=window.anchor,anchorIndex=window.anchor?.let{id->list.indexOfFirst{it.id==id}.takeIf{it>=0}}).checked(OWNER,window)
        }
        override suspend fun updatesWaiting(head:String)=runCatching{check(owned());app.pulse.protocol.UpdateFreshness(OWNER,head,0,false)}
        override suspend fun updatePicture(id:String,mime:String,poster:Boolean):Result<ByteArray> = runCatching {
            check(owned() && mime=="image/jpeg" && !poster && feedNotes.any{n->n.media.any{it.id==id}})
            bytes(id.removePrefix("qa_feed_"))
        }
        override suspend fun readDiscussionPost(root:String)=runCatching {check(owned());qaNote(root).checkedAsDetail(root)}
        override suspend fun readUpdateThread(request:app.pulse.protocol.UpdateThreadWindow)=runCatching {
            check(owned());val n=qaNote(request.root)
            val parent=app.pulse.protocol.UpdateThreadHeader(n.id,n.kind,n.body,false,n.audience,n.author)
            val items=listOf("I can see the light change.","That ridge almost disappears.","The walk was worth it.").mapIndexed{ i,body->
                app.pulse.protocol.UpdateNote("qa_reply_"+i,"reply","public",body,n.createdAt,
                    app.pulse.protocol.UpdateAuthor(peer(i+1),names[i+1]),parentId=n.id,nodded=false,saved=false)
            }
            app.pulse.protocol.UpdateThreadPage(OWNER,n.id,request.order.wire,request.cursor,parent,items).checked(OWNER,request)
        }
        override suspend fun markUpdate(post:String,signal:app.pulse.protocol.UpdateSignal,enabled:Boolean):Result<Unit> = runCatching {
            check(owned() && signal==app.pulse.protocol.UpdateSignal.Nod && feedNotes.any{it.id==post})
            if(enabled)feedLikes.add(post) else feedLikes.remove(post);Unit
        }
        override suspend fun pendingUpdatePublication():Result<String?> = runCatching{check(owned());null}
        override suspend fun readUpdateDraft()=runCatching{check(owned());app.pulse.protocol.UpdateDraftWindow(OWNER,0L,null,emptyList()).checked(OWNER)}
        override suspend fun searchPublicUpdates(request:app.pulse.protocol.UpdateSearchRequest)=runCatching {
            check(owned() && request.valid())
            val rows=feedNotes.filter{it.audience=="public" && it.body.contains(request.query,true) && (request.openId.isEmpty() || it.id==request.openId)}
            app.pulse.protocol.UpdateSearchPage(viewerId=OWNER,requestId=request.requestId,requestedCursor=request.cursor,openId=request.openId,items=rows).checked(OWNER,request)
        }
        override suspend fun liveUpdatesStories()=stories()
        override fun boundChatPhoto():PulseRepository?=takeIf { owned() }
        override fun boundStoryComposer():PulseRepository?=takeIf { owned() }
        override fun boundProfileAvatar():PulseRepository?=takeIf { owned() }
        private suspend fun bytes(key:String)=withContext(Dispatchers.IO) { check(owned() && key in assets);ReviewPhotoStudio.photo(key) }
        private fun allowed(m:Message):String {
            val k=media.getValue(m.id)
            val expected=when { m.id==STICKER_CONTEXT_PHOTO -> room(1); m.id.startsWith("qa_group_photo_") -> CREW; else -> room(0) }
            check(roomOwned(m.conversationId) && m.conversationId==expected && m.imagePath==leaf(k) && !m.isDeleted && !m.viewOnce &&
                !m.hasUnrevealedMask && m.threadRootId==null && m.expiresAtEpochMs==null && m.kind==Message.Kind.IMAGE)
            return k
        }
        override suspend fun downloadChatPhoto(message:Message,requireUnmetered:Boolean)=runCatching { bytes(allowed(message)) }
        override suspend fun confirmChatPhoto(message:Message,length:Int,digest:String):Result<Long?> = runCatching {
            val payload=bytes(allowed(message)); check(payload.size==length && MessageDigest.getInstance("SHA-256").digest(payload).joinToString("") { "%02x".format(it) }==digest);null
        }
        override suspend fun readProfileAvatar(subject:String?,path:String):Result<ByteArray> = runCatching {
            val k=avatars.getValue(requireNotNull(subject));check(path==leaf(k));bytes(k)
        }
        override suspend fun downloadStoryPhoto(storyId:String,imagePath:String)=runCatching {
            val k=storyIds.getValue(storyId);check(imagePath==leaf(k));bytes(k)
        }
        override suspend fun stories():Result<List<StoryGroup>> = runCatching {
            check(owned());val now=System.currentTimeMillis()
            listOf(StoryGroup(StoryUser(OWNER,"Anuxeve Demo",color="emerald"),true,false,listOf(
                StoryItem("qa_own_story","image",leaf("dunes"),caption="Notes from my desk",createdAtEpochMs=now-4000000L,expiresAtEpochMs=now+7200000L)))) +
            art.indices.map { i ->
                val first=StoryItem("qa_story_$i","image",leaf(art[i]),caption=if(i==0)"Valley in the blue hour" else "A new field note",
                    background=inks[i],viewedByMe=i==0,createdAtEpochMs=now-3600000L,expiresAtEpochMs=now+7200000L)
                val second=first.copy(id="qa_viewed_second",imagePath=leaf("street"),caption="Street lights after rain",viewedByMe=true,createdAtEpochMs=now-1800000L)
                StoryGroup(StoryUser(peer(i),names[i],color=inks[i]),false,i==0,if(i==0)listOf(first,second) else listOf(first)) }
        }
        override suspend fun users(query:String):Result<List<User>> = runCatching { check(owned());names.indices.map(::member).filter { it.name.contains(query,true) } }
        override suspend fun userProfile(userId:String):Result<UserProfile> = runCatching {
            check(owned())
            if (userId==OWNER) UserProfile(OWNER,"Anuxeve Demo",handle="anuxeve.demo",about="Local reference review",color="emerald")
            else {
                val user=names.indices.map(::member).first { it.id==userId }
                UserProfile(user.id,user.name,user.handle,color=user.color,avatar=avatars[user.id]?.let(::leaf))
            }
        }
        override suspend fun groupMeta(conversationId:String):Result<GroupMeta> = if (roomOwned(conversationId))
            Result.success(GroupMeta(if(conversationId==CREW)"member" else null,conversationId==CREW,0,false,0,false,
                myScreenPrivacy=privacy(ctx,conversationId).value.on==true,inviteCode=null)) else real.groupMeta(conversationId)
        override fun observePersonalScreenPrivacy(conversationId:String) = if(roomOwned(conversationId))
            privacy(ctx,conversationId).asStateFlow() else real.observePersonalScreenPrivacy(conversationId)
        // The review starts without protection only for the owner's synthetic rooms.
        // If someone enables it, route changes and process restarts must keep the real
        // window protection on. Never override privacy flags in a connected package.
        override suspend fun setMyScreenPrivacy(conversationId:String,on:Boolean):Result<Unit> {
            if(!roomOwned(conversationId)) return real.setMyScreenPrivacy(conversationId,on)
            return withContext(Dispatchers.IO) { runCatching {
                check(roomOwned(conversationId))
                check(ctx.getSharedPreferences("reference-qa-room-privacy",Context.MODE_PRIVATE).edit().putBoolean(conversationId,on).commit())
                privacy(ctx,conversationId).value=PersonalScreenPrivacy(on=on,origin="offline-fixture")
            } }
        }
    }
}
