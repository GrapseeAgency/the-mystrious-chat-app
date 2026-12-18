package app.pulse.android

import android.content.Context
import app.pulse.data.local.ConversationEntity
import app.pulse.data.local.MessageEntity
import app.pulse.data.local.PulseDatabase
import app.pulse.domain.model.*
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.flowOf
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
    private val media = (0..3).associate { "qa_photo_$it" to art[it] }
    private val storyIds = (0..3).associate { "qa_story_$it" to art[it] }
    private val avatars = mapOf(peer(0) to "portrait", peer(1) to "street")
    // Normal avatar rendering accepts only content-address-shaped upload filenames.
    // Keep the production validator intact and hand it an exact allowlisted synthetic name.
    private fun leaf(name: String):String {
        val i=art.indexOf(name);require(i>=0)
        return (i+1).toString(16).padStart(32,'0')+".jpg"
    }
    suspend fun seed(db: PulseDatabase, owner: DemoIdentity) {
        require(owner.id == OWNER)
        if (db.conversationDao().byId(room(0)) != null) return
        val now = Instant.now().minusSeconds(20*60)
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
        // Real membership rows for the mutual stats; never invent a count in the UI.
        val shared=requireNotNull(db.conversationDao().byId(room(0)))
        db.conversationDao().upsertAll(listOf(
            shared.copy(id="g_reference_qa_crew",kind="GROUP",title="Field Notes Crew",otherUserId=null,
                lastMessagePreview=null,lastMessageAuthorName=null,lastMessageKind=null,lastActivityAt=now.minusSeconds(36000).toString()),
            shared.copy(id="s_reference_qa_studio",kind="SPACE",title="Evening Studio",otherUserId=null,
                lastMessagePreview=null,lastMessageAuthorName=null,lastMessageKind=null,lastActivityAt=now.minusSeconds(42000).toString()),
        ))
    }

    fun repository(ctx: Context, base: PulseRepository): PulseRepository {
        check(BuildConfig.DEBUG && BuildConfig.PULSE_REFERENCE_QA && ctx.packageName=="app.pulse.chat.demo.debug")
        check(ctx.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET)==android.content.pm.PackageManager.PERMISSION_DENIED)
        return ReviewRepo(ctx,base)
    }

    private class ReviewRepo(private val ctx:Context, private val real:PulseRepository):PulseRepository by real {
        private fun owned()= viewerId==OWNER && real.attachmentSessionKey()!=null
        private fun roomOwned(id:String)=owned() && names.indices.any { room(it)==id }
        override fun observeAccountRepository() = real.observeAccountRepository().map { ReviewRepo(ctx,it) as PulseRepository }
        override fun boundToCurrentAccount():PulseRepository=ReviewRepo(ctx,real.boundToCurrentAccount())
        override fun boundChatPhoto():PulseRepository?=takeIf { owned() }
        override fun boundStoryComposer():PulseRepository?=takeIf { owned() }
        override fun boundProfileAvatar():PulseRepository?=takeIf { owned() }
        private suspend fun bytes(key:String)=withContext(Dispatchers.IO) { check(owned() && key in art);ReviewPhotoStudio.photo(key) }
        private fun allowed(m:Message):String {
            val k=media.getValue(m.id)
            check(roomOwned(m.conversationId) && m.conversationId==room(0) && m.imagePath==leaf(k) && !m.isDeleted && !m.viewOnce &&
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
            art.indices.map { i -> StoryGroup(StoryUser(peer(i),names[i],color=inks[i]),false,false,listOf(
                StoryItem("qa_story_$i","image",leaf(art[i]),caption="Field notes",background=inks[i],
                    createdAtEpochMs=now-3600000L,expiresAtEpochMs=now+7200000L))) }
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
            Result.success(GroupMeta(null,false,0,false,0,false,myScreenPrivacy=false,inviteCode=null)) else real.groupMeta(conversationId)
        override fun observePersonalScreenPrivacy(conversationId:String) = if(roomOwned(conversationId)) flowOf(PersonalScreenPrivacy(on=false,origin="offline-fixture"))
            else real.observePersonalScreenPrivacy(conversationId)
    }
}
