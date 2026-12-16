package app.pulse.protocol

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject

/**
 * REAL wire DTOs - reverse-engineered from the live gateway (:81), the same
 * JSON the Next.js API emits today. Source of truth mirrored in
 * packages/protocol/src/contracts.ts. Kotlin, Swift and TypeScript parse
 * these exact shapes.
 */
@Serializable
data class SenderDto(
    val id: String,
    val name: String,
    val username: String? = null,
    val color: String? = null,
    val avatar: String? = null,
)

@Serializable
data class ReactionDto(
    val id: String? = null,
    val userId: String? = null,
    /** Live wire groups reactions: { emoji, userIds, count } (serializers.groupReactions). */
    val userIds: List<String>? = null,
    val count: Int? = null,
    val emoji: String? = null,
    val createdAt: String? = null,
)

/** The server sends a snippet, not a recursive ChatMessageDto. JsonNull for
 * expiresAt means explicitly permanent; a non-date sentinel means missing bounds. */
@Serializable
data class ReplySnippetDto(
    val id: String,
    val content: String,
    val senderName: String = "Reply",
    val deleted: Boolean? = null,
    val quoteVersion: Int? = null,
    val expiresAt: JsonElement = kotlinx.serialization.json.JsonPrimitive("__missing__"),
    val viewOnce: Boolean? = null,
    val maskSessionId: String? = null,
    val magicCovered: Boolean = false,
    val sourceRootId: String? = null,
    val sourceEditedAt: String? = null,
)

@Serializable
data class ChatMessageDto(
    val id: String,
    val conversationId: String,
    val senderId: String,
    val content: String,
    /** wire kinds are lowercase: text|image|voice|video|file|poll|system|sticker|location|… */
    val kind: String = "text",
    val payload: JsonElement? = null,
    val createdAt: String,
    val updatedAt: String? = null,
    val editedAt: String? = null,
    val deletedAt: String? = null,
    val sender: SenderDto? = null,
    val reactions: List<ReactionDto> = emptyList(),
    val replyTo: ReplySnippetDto? = null,
    val parentId: String? = null,
    val imagePath: String? = null,
    val audioPath: String? = null,
    val durationMs: Long? = null,
    val filePath: String? = null,
    val fileName: String? = null,
    val fileSize: Long? = null,
    val linkUrl: String? = null,
    val linkPreview: JsonElement? = null,
    val pinnedAt: String? = null,
    val pinnedBy: String? = null,
    val poll: JsonElement? = null,
    val topicId: String? = null,
    val transcript: String? = null,
    val transcribedAt: String? = null,
    val viaAutomation: Boolean? = null,
    val viewOnce: Boolean? = null,
    val viewedAt: String? = null,
    val viewedBy: JsonElement? = null,
    val anon: Boolean? = null,
    val anonAlias: String? = null,
    val expiresAt: String? = null,
    val readByMembershipIds: List<String> = emptyList(),
    // Present only for the authenticated sender on Go's recovery target.
    val sendClientId: String? = null,
    val mask: NativePublicMaskDto? = null,
    val sendMaskSessionId: String? = null,
    val retainedThread: Boolean? = null,
)

@Serializable
data class MessagesPageDto(
    val messages: List<ChatMessageDto>,
    val hasMore: Boolean = false,
    val total: Int = 0,
    val syncVersion: Int? = null,
    val nextSyncCursor: String? = null,
    val exportVersion: Int? = null,
    val exportPosition: MessageWindowPositionDto? = null,
)

@Serializable
data class MessageWindowPositionDto(val id: String, val createdAt: String)

@Serializable
data class MessageWindowDto(
    val messageWindowVersion: Int,
    val conversationId: String,
    val anchorId: String?,
    val threadId: String?,
    val parent: ChatMessageDto?,
    val messages: List<ChatMessageDto>,
    val hasOlder: Boolean,
    val hasNewer: Boolean,
    val olderCursor: MessageWindowPositionDto?,
    val newerCursor: MessageWindowPositionDto?,
)

/** Missing consumed on older gateways must never grant a reveal. */
@Serializable
data class ViewOnceReceiptDto(val message: ChatMessageDto, val consumed: Boolean = false,
                              val openURL: String? = null, val grantToken: String? = null) {
    // Intentionally omit the credential even if a caller logs this envelope.
    override fun toString(): String = "ViewOnceReceiptDto(consumed=$consumed)"
}

/** GET /api/messages/{id}/thread?userId= → { parent, replies } (replies ascending). */
@Serializable
data class ThreadPageDto(
    val parent: ChatMessageDto? = null,
    val replies: List<ChatMessageDto> = emptyList(),
)

/** Versioned bounded thread transport; all metadata is mandatory. */
@Serializable
data class ThreadSliceDto(
    val parent: ChatMessageDto,
    val replies: List<ChatMessageDto>,
    val threadPageVersion: Int,
    val hasMore: Boolean,
    val nextCursor: String? = null,
)

@Serializable
data class ManualUnreadReceiptDto(
    val ok: Boolean,
    val unreadReceiptVersion: Int,
    val conversationId: String,
    val userId: String,
    val manualUnread: Boolean,
    val readIntent: String,
)

@Serializable
data class ReadIntentDto(val readIntentVersion: Int, val conversationId: String, val userId: String, val readIntent: String)

/** Identity-bearing read receipt, not an arbitrary HTTP success. */
@Serializable
data class ReadReceiptDto(
    val ok: Boolean,
    val readReceiptVersion: Int,
    val conversationId: String,
    val userId: String,
    val mode: String,
    val lastReadAt: String,
    val messageId: String? = null,
    val readIntent: String,
)

/** GET /api/conversations/{id}/pinned?userId= → { messages } (pinnedAt ascending). */
@Serializable
data class PinnedPageDto(
    val messages: List<ChatMessageDto> = emptyList(),
)

@Serializable
data class UnpinAckDto(val unpinned: Boolean)

/** POST /api/messages/{id}/save { userId } → { saved } (per-user toggle). */
@Serializable
data class SavedToggleDto(
    val saved: Boolean,
)

/** Versioned explicit saved-state receipt; add preserves the server's first savedAt. */
@Serializable
data class SavedStateReceiptDto(
    val savedReceiptVersion: Int,
    val userId: String,
    val messageId: String,
    val saved: Boolean,
    val savedAt: String? = null,
    val revision: String? = null,
    val clientId: String? = null,
    val outcome: String? = null,
    val visible: Boolean? = null,
)

// R5-B: POST /api/conversations/[id]/messages response envelope
// Server truth (messages/route.ts:704-708): { message, streak?, xpAwarded } -
// streak rides ONLY when THIS send bumped the ConversationStreak row
// (same-day re-sends omit it; restarts carry continued=false, count=1).

/**
 * { count, best, continued } - the streak state AFTER the send. `continued`
 * is true when the row existed with lastDay == yesterdayUTC (the streak
 * GREW); a restart after a gap lands continued=false, count=1.
 */
@Serializable
data class MessageStreakDto(
    val count: Int = 0,
    val best: Int = 0,
    val continued: Boolean = false,
)

/**
 * Tolerant send envelope - `message` unwraps from `{message:{…}}` when
 * present and falls back to the ROOT for legacy bare-row bodies (the same
 * contract as [unwrapOrRoot]; an envelope with a non-object message fails
 * loudly instead of decoding an empty row - iOS R5 lesson mirrored).
 */
@Serializable
data class MessageSendEnvelopeDto(
    val message: ChatMessageDto? = null,
    val streak: MessageStreakDto? = null,
    val xpAwarded: Int? = null,
)

/** Decode a POST /messages body: `{message, streak?, xpAwarded}` or a bare row. */
fun decodeMessageSend(json: String): MessageSendEnvelopeDto {
    val root = PulseJson.parseToJsonElement(json)
    val message = PulseJson.decodeFromJsonElement(ChatMessageDto.serializer(), root.unwrapOrRoot("message"))
    val obj = root as? JsonObject
    val streak = obj?.get("streak")?.takeIf { it is JsonObject }?.let {
        PulseJson.decodeFromJsonElement(MessageStreakDto.serializer(), it)
    }
    val xpAwarded = (obj?.get("xpAwarded") as? kotlinx.serialization.json.JsonPrimitive)
        ?.content?.toIntOrNull()
    return MessageSendEnvelopeDto(message = message, streak = streak, xpAwarded = xpAwarded)
}

/**
 * Web-verbatim streak nudge (chat-room.tsx:1736-1745): fires ONLY when THIS
 * send GREW the streak - `continued && count >= 2`. Same-day re-sends never
 * reach the client (no streak key) and restarts (continued=false) stay
 * silent. Copy is byte-identical to the web toast (count === 2 keeps the
 * "keep it alive" variant).
 */
fun MessageStreakDto?.nudgeText(): String? {
    if (this == null || !continued || count < 2) return null
    return if (count == 2) "2-day streak - keep it alive" else "$count-day streak"
}

/** POST /api/uploads { dataUrl } → 201 { filePath, imagePath } - NOT multipart. */
@Serializable
data class UploadResultDto(
    val filePath: String? = null,
    /** Legacy alias the image flow uses - same value as filePath for images. */
    val imagePath: String? = null,
    val receipt:UploadMediaReceipt?=null,
)

@Serializable
data class UploadMediaReceipt(val version:Int,val ownerId:String,val clientKey:String,val mediaType:String,val digest:String){
    fun matches(owner:String,key:String,mime:String,bytes:ByteArray):Boolean{
        if(version!=1||ownerId!=owner||clientKey!=key||mediaType!=mime)return false
        val expected=java.security.MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") {
            (it.toInt() and 255).toString(16).padStart(2,'0')
        }
        return digest==expected
    }
}

@Serializable
data class ProfileVerificationDto(val viewerId: String, val subjectId: String, val assertion: VerificationBadgeDto? = null) {
    fun confirmed(viewer: String, subject: String): ProfileVerificationDto {
        require(viewer == viewerId && subject == subjectId)
        assertion?.let {
            require(it.kind in setOf("standard", "community", "premium"))
            require(java.time.Instant.parse(it.validUntil).isBefore(java.time.Instant.now().plusSeconds(180)))
        }
        return this
    }
}

@Serializable
data class VerificationBadgeDto(val kind: String, val validUntil: String)

@Serializable
data class ConversationMemberDto(
    val id: String,
    val name: String,
    val username: String? = null,
    val color: String? = null,
    val avatar: String? = null,
    val statusEmoji: String? = null,
    val statusText: String? = null,
    val lastReadAt: String? = null,
    val role: String? = null,
    val readMembershipId: String? = null,
    val readIntent: String? = null,
    val verificationBadge: VerificationBadgeDto? = null,
)

@Serializable
data class UnreadExpirationDto(val expiresAt: String, val count: Int)

@Serializable
data class ConversationSummaryDto(
    val id: String,
    @Serializable(with = RoomPolicyBoolean::class)
    val isGroup: Boolean = false,
    val name: String? = null,
    val photo: String? = null,
    // R70 - web ConversationDetail.description (serializers.ts L544) - the
    // channel purpose line the room-info hero renders. Summaries tolerate
    // the key (defaulted null) exactly like the other detail-only keys.
    val description: String? = null,
    val createdAt: String? = null,
    val updatedAt: String? = null,
    val members: List<ConversationMemberDto> = emptyList(),
    val lastMessage: ChatMessageDto? = null,
    @Serializable(with = OptionalRoomPolicyInteger::class)
    val unreadCount: Int? = null,
    val firstUnreadMessageId: String? = null,
    val unreadExpirations: List<UnreadExpirationDto> = emptyList(),
    val pinnedAt: String? = null,
    val mutedUntil: String? = null,
    val archivedAt: String? = null,
    @Serializable(with = OptionalRoomPolicyInteger::class)
    val ttlSeconds: Int? = null,
    val ttlRevision: Long? = null,
    @Serializable(with = OptionalRoomPolicyBoolean::class)
    val broadcastMode: Boolean? = null,
    @Serializable(with = OptionalRoomPolicyBoolean::class)
    val isSelf: Boolean? = null,
    val myDraft: String? = null,
    @Serializable(with = OptionalRoomPolicyBoolean::class)
    val myManualUnread: Boolean? = null,
    val myStreak: JsonElement? = null,
    val deadStreak: JsonElement? = null,
    val lostStreak: JsonElement? = null,
    // REM-A group-admin/slow-mode era - detail rows carry these (web
    // ConversationDetail); summaries tolerate the same keys (defaulted).
    /** Shareable join code - groups only, null = no active link. */
    val inviteCode: String? = null,
    /** R44 slow mode - members wait Ns between sends (0 = off). */
    @Serializable(with = OptionalRoomPolicyInteger::class)
    val slowModeSeconds: Int? = null,
    /** R38 Signal screen security (room-wide flag). */
    @Serializable(with = OptionalRoomPolicyBoolean::class)
    val screenPrivacy: Boolean? = null,
    /** R42 per-VIEWER screen security (the personal veil flag; detail rows). */
    @Serializable(with = OptionalRoomPolicyBoolean::class)
    val myScreenPrivacy: Boolean? = null,
    // R6 - M5: R47 DM dead-end flag (detail rows, web chat-room.tsx `dmBlocked`):
    // a UserBlock in EITHER direction between the DM pair. Detail-only -
    // summaries tolerate the key (defaulted null) exactly like screenPrivacy.
    @Serializable(with = OptionalRoomPolicyBoolean::class)
    val dmBlocked: Boolean? = null,
)

// REM-A group governance + scheduling DTOs

/** DELETE members (leave) / members/[userId] (kick) → { ok, remainingMembers, promotedUserId? }. */
@Serializable
data class GroupMutationAckDto(
    val ok: Boolean = false,
    val remainingMembers: Int = 0,
    /** Set when the leaver was the LAST admin - succession auto-promote. */
    val promotedUserId: String? = null,
)

/** POST /api/conversations/{id}/invite { requesterId, regenerate? } → { inviteCode }. */
@Serializable
data class InviteCodeDto(
    val inviteCode: String = "",
    val inviteVersion: Int? = null,
    val ownerId: String? = null,
    val conversationId: String? = null,
    val inviteExpiresAt: String? = null,
)

/** POST /api/conversations/{id}/members { requesterId, userIds[] } → { conversation, added[] }. */
@Serializable
data class MembersAddedDto(
    val added: List<String> = emptyList(),
)

/** PATCH /api/conversations/{id}/slow-mode { userId, seconds } → { ok, slowModeSeconds }. */
@Serializable
data class SlowModeAckDto(
    val ok: Boolean = false,
    val slowModeSeconds: Int = 0,
)

/**
 * One pending delayed-send row (GET/POST /api/conversations/{id}/scheduled,
 * DELETE /api/scheduled/{id} - web ScheduledItem parity, tolerant decode).
 */
@Serializable
data class ScheduledItemDto(
    val id: String = "",
    val conversationId: String = "",
    val content: String = "",
    val scheduledAt: String = "",
    val sentAt: String? = null,
    val cancelledAt: String? = null,
    val cancelledReason: String? = null,
)

@Serializable
data class ScheduledPageDto(
    val items: List<ScheduledItemDto> = emptyList(),
)

@Serializable
data class ScheduledItemEnvelopeDto(
    val item: ScheduledItemDto? = null,
)

@Serializable
data class ConversationsPageDto(
    val conversations: List<ConversationSummaryDto>,
    val inboxVersion: Int? = null,
    val ownerId: String? = null,
    val complete: Boolean? = null,
)

@Serializable
data class UserDto(
    val id: String,
    val name: String,
    val username: String? = null,
    val color: String? = null,
    val avatar: String? = null,
    val coverImage: String? = null,
    val bio: String? = null,
    val lastSeen: String? = null,
    val verified: Boolean? = null,
    val statusEmoji: String? = null,
    val statusText: String? = null,
    val xp: Int? = null,
    val level: Int? = null,
)

@Serializable
data class UsersPageDto(
    val users: List<UserDto> = emptyList(),
    /** Section 8 item 5: keyset continuation (null = end of directory). */
    val nextCursor: String? = null,
    val hasMore: Boolean = false,
)

/** GET /api/users/check-username - live @handle availability (onboarding picker). */
@Serializable
data class UsernameCheckDto(
    val available: Boolean = false,
    val suggestion: String? = null,
)

/** GET registry/handles.json - static-CDN availability source (offline-first onboarding). */
@Serializable
data class HandleRegistryDto(
    val reserved: List<String> = emptyList(),
    val taken: List<String> = emptyList(),
)

// N10 home-page era - search / stories / folders / mentions

/** GET /api/search - one message hit with the resolved conversation title. */
@Serializable
data class SearchHitDto(
    val id: String = "",
    val conversationId: String = "",
    val conversationName: String? = null,
    val isGroup: Boolean = false,
    val senderId: String = "",
    val content: String = "",
    val kind: String = "text",
    val createdAt: String = "",
    val deletedAt: String? = null,
    val imagePath: String? = null,
    val audioPath: String? = null,
    val filePath: String? = null,
    val fileName: String? = null,
    val sender: SenderDto? = null,
    val expiresAt: String? = null,
    val viewOnce: Boolean = false,
    val anon: Boolean = false,
    val anonAlias: String? = null,
    val payload: String? = null,
    val topicId: String? = null,
    val parentId: String? = null,
)

@Serializable
data class SearchPageDto(
    val messages: List<SearchHitDto>,
    val total: Int = 0,
    val feedPageVersion: Int? = null,
    val nextCursor: String? = null,
    val hasMore: Boolean? = null,
)

/** GET /api/folders - Signal-style folder rail (tolerant subset). */
@Serializable
data class FolderDto(
    val id: String = "",
    val name: String = "",
    val emoji: String = "",
    val position: Int? = null,
    /** Section 8 item 9: per-folder revision; every accepted edit increments it. */
    val rev: Int = 0,
    val conversationIds: List<String> = emptyList(),
)

@Serializable
data class FoldersPageDto(
    val folders: List<FolderDto> = emptyList(),
    /** Section 8 items 8/9: the rail's monotonic list revision. */
    val rev: Int = 0,
)

/** GET /api/mentions - one @mention row (tolerant subset; the list pill counts only). */
@Serializable
data class MentionDto(
    val messageId: String = "",
    val conversationId: String = "",
    val conversationName: String? = null,
    val isGroup: Boolean = false,
    val author: SenderDto? = null,
    val snippet: String = "",
    val createdAt: String = "",
    val expiresAt: String? = null,
)

@Serializable
data class MentionsPageDto(
    val nativeMentions: Boolean? = null,
    val items: List<MentionDto>,
    val feedPageVersion: Int? = null,
    val nextCursor: String? = null,
    val hasMore: Boolean? = null,
)

/**
 * GET /api/stories - 24h status rail. Tolerant: every field defaulted so a
 * shape drift can never crash the whole feed (house rule).
 *
 * StoryItem wire shape (web src/app/api/stories/route.ts mapStory):
 *   { id, kind: "image"|"text", imagePath, caption, background,
 *     createdAt: ISO, expiresAt: ISO (createdAt+24h), viewCount, viewedByMe }
 * `imagePath != null` ⇒ kind is "image" - the wire kind is advisory.
 */
@Serializable
data class StoryItemDto(
    val id: String = "",
    val kind: String? = null,
    val imagePath: String? = null,
    val caption: String = "",
    /** Palette key (emerald/rose/amber/violet/teal/orange/pink/cyan) - image stories are forced "emerald". */
    val background: String = "emerald",
    val createdAt: String? = null,
    val expiresAt: String? = null,
    val viewCount: Int = 0,
    val viewedByMe: Boolean = false,
    val music: String? = null,
    val videoPath: String? = null,
    val videoSticker: String? = null,
    val videoFilter: String? = null,
    val videoStickerAnchor: String? = null,
)

@Serializable
data class StarlinkOpenReceipt(
    val openVersion: Int,
    val viewerId: String,
    val rootId: String,
    val authorId: String,
    val story: StoryItemDto,
)

@Serializable
data class StoryGroupDto(
    val user: SenderDto? = null,
    val mine: Boolean = false,
    val allSeen: Boolean = false,
    val stories: List<StoryItemDto> = emptyList(),
)

@Serializable
data class StoriesPageDto(
    val groups: List<StoryGroupDto> = emptyList(),
    // Section 9 item 2: keyset continuation. Legacy full feeds carry
    // hasMore=false / null cursor; paged walks append until hasMore is false.
    val nextCursor: String? = null,
    val hasMore: Boolean = false,
)

/**
 * POST /api/stories → 201 { story, replayed: false } | 200 { story, replayed: true }.
 * Section 9 item 1: `replayed=true` means this exact (userId, clientId)
 * identity had ALREADY been accepted - the row is the SAME story, not a
 * duplicate, so the caller treats it as a confirmed publication.
 */
/** Select only tracks advertised for publication, but play all known tracks on authorized Stories. */
object StorySoundtrackCatalog {
    private val base = listOf("dawn", "tide", "starlight")
    private val expanded = base + listOf("rainlight", "emberwood")

    fun choices(version: Int?): List<String> = listOf("none") + (if (version == 2) expanded else base)
    fun playable(track: String?): String? = track?.takeIf { it in expanded }
}

@Serializable
data class StoryAudienceReview(val reviewVersion: Int, val ownerId: String, val mode: String, val revision: Long,
    val musicCatalogVersion: Int? = null, val videoStickerPlacementVersion: Int? = null) {
    fun confirmed(owner: String) = reviewVersion == 1 && ownerId == owner && revision >= 0 &&
        mode in setOf("connections", "close", "private")

    val label: String get() = when (mode) {
        "connections" -> "Connections"
        "close" -> "Close friends"
        "private" -> "Only me"
        else -> "Unconfirmed"
    }
}

@Serializable
data class StoryCreatedDto(
    val story: StoryItemDto? = null,
    val replayed: Boolean = false,
    val publication: StoryPublicationReceiptDto? = null,
)

@Serializable
data class StoryPublicationReceiptDto(
    val version: Int,
    val ownerId: String,
    val clientId: String,
    val storyId: String,
    val uploadPath: String,
    val visibility: String? = null,
)

/** POST /api/stories/{id}/view { requesterId } → { viewCount, receiptVisible, owner? }. */
@Serializable
data class StoryViewAckDto(
    val viewCount: Int = 0,
    // Section 9 item 3: whether THIS viewer's receipt discloses to the author
    // (their own live storyViewReceipts privacy). Legacy rows default true.
    val receiptVisible: Boolean = true,
    val owner: Boolean? = null,
    val viewReceiptVersion: Int? = null,
    val viewerId: String? = null,
    val storyId: String? = null,
)

/** GET /api/stories/{id}/view?requesterId= (owner-only 403) → { viewers } oldest-first. */
@Serializable
data class StoryViewerDto(
    val userId: String = "",
    val name: String = "",
    val username: String? = null,
    val color: String? = null,
    val viewedAt: String = "",
)

@Serializable
data class StoryViewersDto(
    val viewers: List<StoryViewerDto> = emptyList(),
    // Section 9 item 2: (createdAt,userId) keyset continuation for owner sheets.
    val nextCursor: String? = null,
    val hasMore: Boolean = false,
    val scope: StoryViewersScopeDto? = null,
)

@Serializable
data class StoryViewersScopeDto(
    val version: Int,
    val ownerId: String,
    val storyId: String,
    val cursor: String,
    val limit: Int,
    val validForMs: Int? = null,
)

// Wave 2 messaging depth - polls / link previews / saved / topics / ASR

/**
 * One option of a live poll (wire shape inside message.poll.options).
 * `votedBy` carries the voter ids - the ONLY trusted source for the viewer's
 * own pick (server myOptionId is actor-relative on relayed rows and null on
 * history GETs - spec §1 row 2).
 */
@Serializable
data class PollOptionDto(
    val id: String,
    val text: String,
    val position: Int = 0,
    val voteCount: Int = 0,
    val votedBy: List<String> = emptyList(),
)

/**
 * Wire poll tally (message.poll): { id, question, closed, options[],
 * totalVotes, myOptionId } - NO `multiple`, NO `closesAt` (server is
 * single-choice + manual close only).
 *
 * `myOptionId` is parsed but NEVER trusted by clients: it is computed
 * relative to the actor the server mapped the row for, so on poll:voted
 * relays every recipient would see the voter's pick as "mine", and it is
 * null on history GETs. Derive the viewer's pick from options[].votedBy.
 */
@Serializable
data class PollDto(
    val id: String,
    val question: String,
    val closed: Boolean = false,
    val options: List<PollOptionDto> = emptyList(),
    val totalVotes: Int = 0,
    val myOptionId: String? = null,
)

/** Wire Open-Graph preview (message.linkPreview) - all metadata nullable. */
@Serializable
data class LinkPreviewDto(
    val url: String,
    val title: String? = null,
    val description: String? = null,
    val imageUrl: String? = null,
    val siteName: String? = null,
)

/** Resolved conversation display info of one saved item (DM name server-side). */
@Serializable
data class SavedConversationDto(
    val id: String,
    val isGroup: Boolean = false,
    val name: String? = null,
)

/** GET /api/users/{id}/saved → items[] rows: { savedAt, conversation, message }. */
@Serializable
data class SavedItemDto(
    val revision: String? = null,
    val savedAt: String,
    val conversation: SavedConversationDto = SavedConversationDto(id = ""),
    val message: ChatMessageDto,
)

@Serializable
data class SavedPageDto(
    val items: List<SavedItemDto>,
    val feedPageVersion: Int? = null,
    val nextCursor: String? = null,
    val hasMore: Boolean? = null,
)

/** One Zulip-style topic chip (General is NOT a row - implicit whole room). */
@Serializable
data class TopicDto(
    val id: String,
    val name: String,
    /** R18 icon-id contract - stable topic icon id (web icon-ids.ts default). */
    val emoji: String = TOPIC_ICON_DEFAULT,
    val lastMessageAt: String? = null,
    val messageCount: Int = 0,
    val unreadCount: Int? = null,
    val firstUnreadMessageId: String? = null,
    val unreadExpirations: List<UnreadExpirationDto> = emptyList(),
)

/** GET /api/conversations/{id}/topics?userId= → { topics: [...] }. */
@Serializable
data class TopicsPageDto(
    val topics: List<TopicDto> = emptyList(),
)

/** POST /api/conversations/{id}/topics → 200 existing / 201 new - { topic }. */
@Serializable
data class TopicEnvelopeDto(
    val topic: TopicDto? = null,
)

// Wave 3 native calls - REST /api/calls (src/lib/call-types.ts parity)

/** Peer info resolved server-side for history rows (wire CallPeerInfo). */
@Serializable
data class CallPeerInfoDto(
    val id: String = "",
    val name: String = "Unknown",
    val username: String? = null,
    val color: String = "emerald",
    val avatar: String? = null,
)

/**
 * One call-history row as returned by GET /api/calls (wire CallLogItem).
 * `outgoing` is relative to the requesting viewer; `peer` is the OTHER party.
 */
@Serializable
data class CallLogItemDto(
    val id: String = "",
    val conversationId: String = "",
    val callerId: String = "",
    val calleeId: String = "",
    /** "voice" | "video" - tolerant decode. */
    val kind: String = "voice",
    /** "completed" | "missed" | "declined" - tolerant decode. */
    val status: String = "missed",
    val durationSec: Long = 0,
    /** ISO-8601 startedAt - verbatim. */
    val startedAt: String = "",
    val outgoing: Boolean = false,
    val peer: CallPeerInfoDto? = null,
)

/** GET /api/calls?userId= → { items: [...] } (newest first, cap 50). */
@Serializable
data class CallLogsPageDto(
    val items: List<CallLogItemDto> = emptyList(),
)

/** POST /api/calls → 201 { item }. SINGLE-WRITER: the viewer is the caller. */
@Serializable
data class CallLogCreatedDto(
    val item: CallLogItemDto? = null,
)

/** POST /api/messages/{id}/transcribe { requesterId } → { transcript, transcribedAt, cached }. */
@Serializable
data class TranscribeResultDto(
    val transcript: String,
    val transcribedAt: String? = null,
    val cached: Boolean = false,
)

/** DELETE /api/topics/{id}?userId= → { ok: true }. */
@Serializable
data class OkDto(
    val ok: Boolean = false,
)

/** Tolerant poll decode from message.poll (any JsonElement shape → null on mismatch). */
fun JsonElement?.decodePollDto(): PollDto? = runCatching {
    val el = this ?: return@runCatching null
    PulseJson.decodeFromJsonElement(PollDto.serializer(), el)
}.getOrNull()

/** Tolerant Open-Graph decode from message.linkPreview. */
fun JsonElement?.decodeLinkPreviewDto(): LinkPreviewDto? = runCatching {
    val el = this ?: return@runCatching null
    PulseJson.decodeFromJsonElement(LinkPreviewDto.serializer(), el)
}.getOrNull()

/** Carriers arrive as either an object or a JSON-encoded string. Never serialize
 * a JsonPrimitive string again: that quotes the entire object and the Room cache
 * subsequently drops every field. Non-object payloads cannot identify cards. */
fun JsonElement?.objectPayloadText(): String? {
    val objectValue = when (this) {
        is JsonObject -> this
        is kotlinx.serialization.json.JsonPrimitive -> if (isString) {
            runCatching { PulseJson.parseToJsonElement(content) as? JsonObject }.getOrNull()
        } else null
        else -> null
    }
    return objectValue?.takeIf { it.isNotEmpty() }?.toString()
}

/** One shared decoder for every Pulse client surface. */
val PulseJson: Json = Json {
    ignoreUnknownKeys = true
    explicitNulls = false
    isLenient = true
}

/** Tolerant unwrap: takes `{"<key>": …}` inner object when present, else the root. */
fun JsonElement.unwrapOrRoot(key: String): JsonElement =
    (this as? JsonObject)?.get(key)?.takeIf { it is JsonObject } ?: this

/** Serializer handle for the Room reactions column (shared by data mappers). */
val ReactionListSerializer = kotlinx.serialization.builtins.ListSerializer(ReactionDto.serializer())

@Serializable
data class ReadStateSnapshotDto(val readStateVersion: Int, val conversationId: String, val userId: String,
    val threadId: String? = null, val topicId: String? = null, val unreadCount: Int,
    val firstUnreadMessageId: String? = null, val unreadExpirations: List<UnreadExpirationDto> = emptyList())
