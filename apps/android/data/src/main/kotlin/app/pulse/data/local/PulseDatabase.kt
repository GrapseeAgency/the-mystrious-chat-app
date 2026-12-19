package app.pulse.data.local

import androidx.room.ColumnInfo
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Embedded
import androidx.room.Entity
import androidx.room.Index
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.RoomDatabase
import androidx.room.Upsert
import app.pulse.domain.sync.restrictQuote
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.ConversationMember
import app.pulse.domain.model.LinkPreviewInfo
import app.pulse.domain.model.Message
import app.pulse.domain.model.PollInfo
import app.pulse.domain.model.PollOptionInfo
import app.pulse.protocol.LinkPreviewDto
import app.pulse.protocol.PollDto
import app.pulse.protocol.PollOptionDto
import app.pulse.protocol.TOPIC_ICON_IDS
import kotlinx.coroutines.flow.Flow
import kotlinx.serialization.json.booleanOrNull
import kotlinx.serialization.json.longOrNull

/**
 * Room cache - offline-first inbox. v2 added the UI-era columns: members,
 * accent color, streaks, drafts, reactions and reply denormalization.
 * v3 (N10) adds the home-page-era columns: manual unread, streak at-risk/lost,
 * last-message shape flags, mute window epoch, other-user id and channel flag.
 * v4 (Wave 0) adds the offline core WITHOUT touching v3 rows: the FIFO
 * `outbox` (queued sends) and the per-conversation `draft` table - migrated
 * non-destructively (MIGRATION_3_4).
 * v5 (Wave 1) adds the messaging-surface columns: message media
 * (imagePath/audioPath/filePath/fileName/fileSize/viewOnce) and the
 * conversation `membersJson` (id/name/color/lastReadAt/role per member -
 * powers read ticks + the info sheet) - all additive (MIGRATION_4_5).
 * v6 (Wave 2) adds the messaging-depth columns: viewedAt/transcript/
 * transcribedAt/pollJson/linkPreviewJson/topicId on messages, plus the NEW
 * `topics` rail and `savedMessages` library tables - all additive
 * (MIGRATION_5_6).
 * v7 (Wave 3) adds the call-history cache `callLogCache` and the single-writer
 * offline queue `callLogQueue` (MIGRATION_6_7).
 * v8 (Wave 4) adds the stories snapshot cache `story_cache` (one canonical
 * JSON blob per key mirroring the GET /api/stories DTO page) - additive
 * (MIGRATION_7_8).
 * v10 (R19-a) retires emoji values on the topics rail: the `emoji` column
 * default moves to 'chat' and legacy stored values backfill to topic-id
 * registry values (MIGRATION_9_10).
 */
@Entity(tableName = "conversations")
data class ConversationEntity(
    @PrimaryKey val id: String,
    val kind: String,
    val title: String,
    val lastMessagePreview: String?,
    val lastMessageAuthorName: String?,
    val lastMessageKind: String?,
    val lastActivityAt: String?,
    val unreadCount: Int,
    val firstUnreadMessageId: String? = null,
    val isPinned: Boolean,
    val isMuted: Boolean,
    val isArchived: Boolean,
    val memberIdsCsv: String,
    val memberNamesCsv: String,
    val accentColor: String?,
    val streakCount: Int,
    val myDraft: String?,
    val isSelf: Boolean,
    val myManualUnread: Boolean,
    val streakAtRiskCount: Int,
    val streakLost: Boolean,
    val lastMessageMine: Boolean,
    val lastMessageDeleted: Boolean,
    val lastMessageIsReply: Boolean,
    val lastMessageIsImage: Boolean,
    val lastMessageIsAudio: Boolean,
    val lastMessageIsFile: Boolean,
    val lastMessageFileName: String?,
    val mutedUntilEpoch: Long,
    val otherUserId: String?,
    val isChannel: Boolean,
    @ColumnInfo(defaultValue = "[]") val membersJson: String = "[]",
    val lastMessageExpiresAtEpochMs: Long? = null,
    @ColumnInfo(defaultValue = "'[]'") val unreadExpirationsJson: String = "[]",
) {
    fun toDomain() = Conversation(
        id = id,
        kind = Conversation.Kind.valueOf(kind),
        title = title,
        lastMessagePreview = lastMessagePreview,
        lastMessageAuthorName = lastMessageAuthorName,
        lastMessageKind = lastMessageKind,
        lastActivityAt = lastActivityAt,
        unreadCount = unreadCount,
        firstUnreadMessageId = firstUnreadMessageId,
        isPinned = isPinned,
        isMuted = isMuted,
        isArchived = isArchived,
        memberIds = memberIdsCsv.split(',').filter { it.isNotBlank() },
        memberNames = memberNamesCsv.split(',').filter { it.isNotBlank() },
        members = membersOf(membersJson),
        accentColor = accentColor,
        streakCount = streakCount,
        myDraft = myDraft,
        isSelf = isSelf,
        myManualUnread = myManualUnread,
        streakAtRiskCount = streakAtRiskCount,
        streakLost = streakLost,
        lastMessageMine = lastMessageMine,
        lastMessageDeleted = lastMessageDeleted,
        lastMessageIsReply = lastMessageIsReply,
        lastMessageIsImage = lastMessageIsImage,
        lastMessageIsAudio = lastMessageIsAudio,
        lastMessageIsFile = lastMessageIsFile,
        lastMessageFileName = lastMessageFileName,
        mutedUntilEpoch = mutedUntilEpoch,
        otherUserId = otherUserId,
        isChannel = isChannel,
        lastMessageExpiresAtEpochMs = lastMessageExpiresAtEpochMs,
        unreadExpirations = runCatching {
            app.pulse.protocol.PulseJson.decodeFromString(kotlinx.serialization.builtins.ListSerializer(app.pulse.domain.model.UnreadExpiration.serializer()), unreadExpirationsJson)
        }.getOrDefault(emptyList()),
    )

    companion object {
        fun from(m: Conversation) = ConversationEntity(
            id = m.id, kind = m.kind.name, title = m.title,
            lastMessagePreview = m.lastMessagePreview,
            lastMessageAuthorName = m.lastMessageAuthorName,
            lastMessageKind = m.lastMessageKind,
            lastActivityAt = m.lastActivityAt,
            unreadCount = m.unreadCount,
            firstUnreadMessageId = m.firstUnreadMessageId, isPinned = m.isPinned,
            isMuted = m.isMuted, isArchived = m.isArchived,
            memberIdsCsv = m.memberIds.joinToString(","),
            memberNamesCsv = m.memberNames.joinToString(","),
            accentColor = m.accentColor,
            streakCount = m.streakCount,
            myDraft = m.myDraft,
            isSelf = m.isSelf,
            myManualUnread = m.myManualUnread,
            streakAtRiskCount = m.streakAtRiskCount,
            streakLost = m.streakLost,
            lastMessageMine = m.lastMessageMine,
            lastMessageDeleted = m.lastMessageDeleted,
            lastMessageIsReply = m.lastMessageIsReply,
            lastMessageIsImage = m.lastMessageIsImage,
            lastMessageIsAudio = m.lastMessageIsAudio,
            lastMessageIsFile = m.lastMessageIsFile,
            lastMessageFileName = m.lastMessageFileName,
            mutedUntilEpoch = m.mutedUntilEpoch,
            otherUserId = m.otherUserId,
            isChannel = m.isChannel,
            lastMessageExpiresAtEpochMs = m.lastMessageExpiresAtEpochMs,
            unreadExpirationsJson = app.pulse.protocol.PulseJson.encodeToString(kotlinx.serialization.builtins.ListSerializer(app.pulse.domain.model.UnreadExpiration.serializer()), m.unreadExpirations),
            membersJson = app.pulse.protocol.PulseJson.encodeToString(
                kotlinx.serialization.builtins.ListSerializer(ConversationMember.serializer()),
                m.members,
            ),
        )
    }
}

/** membersJson ⇄ domain members (tolerant: corrupt JSON degrades to empty). */
private fun membersOf(json: String): List<ConversationMember> = runCatching {
    app.pulse.protocol.PulseJson.decodeFromString(
        kotlinx.serialization.builtins.ListSerializer(ConversationMember.serializer()),
        json,
    )
}.getOrDefault(emptyList())

@Entity(tableName = "messages", indices = [Index(value = ["replyToId"]), Index(value = ["threadRootId"]), Index(value = ["threadRootId", "createdAt", "id"]), Index(value = ["conversationId", "threadRootId", "createdAt", "id"])])
data class MessageEntity(
    @PrimaryKey val id: String,
    val conversationId: String,
    val authorId: String,
    val authorName: String,
    val kind: String,
    val body: String,
    val createdAt: String,
    val editedAt: String?,
    val deletedAt: String?,
    val replyToId: String?,
    val threadRootId: String?,
    val pinnedAt: String?,
    val reactionsJson: String?,
    val replyToBody: String?,
    val replyToAuthor: String?,
    val senderColor: String?,
    val viaAutomation: Boolean,
    val durationMs: Long?,
    // Wave 1 media columns (v5) - nullable TEXT / INTEGER, viewOnce render gate.
    val imagePath: String?,
    val audioPath: String?,
    val filePath: String?,
    val fileName: String?,
    val fileSize: Long?,
    @ColumnInfo(defaultValue = "0") val viewOnce: Boolean = false,
    // Wave 2 depth columns (v6) - nullable TEXT, ISO timestamps verbatim.
    val viewedAt: String? = null,
    val transcript: String? = null,
    val transcribedAt: String? = null,
    val pollJson: String? = null,
    val linkPreviewJson: String? = null,
    val topicId: String? = null,
    // Wave 7 (v9) - raw rich-object payload JSON (red packet / game / tournament).
    val payloadJson: String? = null,
    val quoteBoundsJson: String? = null,
    val expiresAtEpochMs: Long? = null,
) {
    fun toDomain(): Message {
        val reactionDtos = reactionsJson?.let { json ->
            runCatching {
                app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ReactionListSerializer, json)
            }.getOrDefault(emptyList())
        } ?: emptyList()
        val reactions = reactionDtos.mapNotNull { dto ->
            val emoji = dto.emoji ?: return@mapNotNull null
            val userId = dto.userId ?: return@mapNotNull null
            app.pulse.domain.model.Reaction(emoji = emoji, userId = userId)
        }
        // REM-A - reserved pulse:* keys ride payloadJson (schema v9 frozen);
        // pop them back out so the domain payload stays the clean wire blob.
        val (payloadClean, anon, anonAlias, expiresAt, expiresAtRaw) = payloadPulseKeys(payloadJson)
        // Section-5 "Old Android expiry loss": the stored min can be the
        // malformed sentinel when both writes collapsed to it. If the retained
        // raw wire string parses, it IS the authoritative deadline - rebuild
        // the parsed value from it instead of dropping the row into the
        // already-expired bucket forever.
        val storedExpiry = listOfNotNull(expiresAt, expiresAtEpochMs).minOrNull()
        val rawHealed = expiresAtRaw
            ?.let { runCatching { java.time.Instant.parse(it).toEpochMilli() }.getOrNull() }
            ?.takeIf { it != Long.MIN_VALUE }
        return app.pulse.domain.sync.mergeMessageState(null, Message(
            id = id, conversationId = conversationId, authorId = authorId,
            authorName = authorName, kind = Message.Kind.valueOf(kind), body = body,
            createdAt = createdAt, editedAt = editedAt, deletedAt = deletedAt,
            replyToId = replyToId, threadRootId = threadRootId, pinnedAt = pinnedAt,
            reactions = reactions, replyToBody = replyToBody, replyToAuthor = replyToAuthor,
            quoteBounds = quoteBoundsJson?.let { raw -> runCatching {
                app.pulse.protocol.PulseJson.decodeFromString(app.pulse.domain.model.QuoteBounds.serializer(), raw)
                    .copy(maskRevealAppliedAt = null)
            }.getOrNull() },
            senderColor = senderColor, viaAutomation = viaAutomation, durationMs = durationMs,
            imagePath = imagePath, audioPath = audioPath, filePath = filePath,
            fileName = fileName, fileSize = fileSize, viewOnce = viewOnce,
            viewedAt = epochOrNull(viewedAt),
            transcript = transcript,
            transcribedAt = epochOrNull(transcribedAt),
            poll = pollJson?.let { json ->
                runCatching {
                    app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.PollDto.serializer(), json).toInfo()
                }.getOrNull()
            },
            linkPreview = linkPreviewJson?.let { json ->
                runCatching {
                    app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.LinkPreviewDto.serializer(), json).toInfo()
                }.getOrNull()
            },
            topicId = topicId,
            readByMembershipIds = runCatching {
                val obj = app.pulse.protocol.PulseJson.parseToJsonElement(payloadJson ?: "{}") as? kotlinx.serialization.json.JsonObject
                (obj?.get(KEY_READERS) as? kotlinx.serialization.json.JsonArray)?.mapNotNull {
                    (it as? kotlinx.serialization.json.JsonPrimitive)?.takeIf { value -> value.isString }?.content
                }.orEmpty()
            }.getOrDefault(emptyList()),
            payload = payloadClean,
            anon = anon,
            anonAlias = anonAlias,
            expiresAtEpochMs = if (storedExpiry == Long.MIN_VALUE && rawHealed != null) rawHealed else storedExpiry,
            expiresAtRaw = expiresAtRaw,
            mask = readMask(payloadJson),
            reconciledMaskReveal = readMaskProof(payloadJson)?.takeIf { it.messageId == id },
        ), fromTrustedCache = true)
    }

    companion object {
        // REM-A reserved payload keys (Room v9 is FROZEN - no new columns)
        // incognito + disappearing fields persist inside payloadJson as
        // "pulse:*" keys. Every payload consumer (web + natives) reads known
        // keys only and ignores the rest, so the extras are inert on the wire.
        private const val KEY_READERS = "pulse:readMemberships"
        private const val KEY_ANON = "pulse:anon"
        private const val KEY_ALIAS = "pulse:anonAlias"
        private const val KEY_MASK = "pulse:ownedMaskProjection"
        private const val KEY_MASK_PROOF = "pulse:ownedMaskReveal"

        private fun readMaskProof(raw: String?): app.pulse.protocol.NativeMaskRevealProof? = runCatching {
            val obj = app.pulse.protocol.PulseJson.parseToJsonElement(raw ?: "{}") as? kotlinx.serialization.json.JsonObject
            obj?.get(KEY_MASK_PROOF)?.let {
                app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.NativeMaskRevealProof.serializer(), it.toString())
            }
        }.getOrNull()

        private fun readMask(raw: String?): app.pulse.domain.model.MessageMask? = runCatching {
            val obj = app.pulse.protocol.PulseJson.parseToJsonElement(raw ?: "{}") as? kotlinx.serialization.json.JsonObject
            obj?.get(KEY_MASK)?.let {
                app.pulse.protocol.PulseJson.decodeFromString(app.pulse.domain.model.MessageMask.serializer(), it.toString())
            }?.takeIf { it.isValid() }
        }.getOrNull()
        private const val KEY_EXPIRES = "pulse:expiresAtMs"
        // Section-5 "Old Android expiry loss": the raw wire string rides the
        // same frozen payload so a row whose deadline failed to parse can be
        // rebuilt from the authoritative value instead of staying poisoned.
        private const val KEY_EXPIRES_RAW = "pulse:expiresAtRaw"

        /** payloadJson → (clean payload, anon, anonAlias, expiresAtEpochMs). */
        internal fun expiryFromPayload(raw: String?): Long? = payloadPulseKeys(raw).expiresAtEpochMs

        private fun payloadPulseKeys(raw: String?): Tuple5 = run {
            val obj = raw?.let { r ->
                runCatching {
                    app.pulse.protocol.PulseJson.parseToJsonElement(r) as? kotlinx.serialization.json.JsonObject
                }.getOrNull()
            }
            if (obj == null) return@run Tuple5(raw, false, null, null, null)
            val anon = (obj[KEY_ANON] as? kotlinx.serialization.json.JsonPrimitive)?.booleanOrNull ?: false
            val alias = (obj[KEY_ALIAS] as? kotlinx.serialization.json.JsonPrimitive)?.takeIf { it.isString }?.content
            val expires = if (KEY_EXPIRES in obj)
                (obj[KEY_EXPIRES] as? kotlinx.serialization.json.JsonPrimitive)?.longOrNull ?: Long.MIN_VALUE
            else null
            val expiresRaw = (obj[KEY_EXPIRES_RAW] as? kotlinx.serialization.json.JsonPrimitive)?.takeIf { it.isString }?.content
            val clean = kotlinx.serialization.json.JsonObject(obj - KEY_ANON - KEY_ALIAS - KEY_MASK - KEY_MASK_PROOF - KEY_EXPIRES - KEY_EXPIRES_RAW - KEY_READERS)
                .let { if (it.isEmpty()) null else it.toString() }
            Tuple5(clean, anon, alias, expires, expiresRaw)
        }

        private data class Tuple5(
            val payload: String?,
            val anon: Boolean,
            val anonAlias: String?,
            val expiresAtEpochMs: Long?,
            val expiresAtRaw: String?,
        )

        /** Message → payloadJson with the reserved pulse:* keys merged in. */
        private fun payloadWithPulseKeys(m: Message): String? {
            val base = m.payload?.let { raw ->
                runCatching {
                    app.pulse.protocol.PulseJson.parseToJsonElement(raw) as? kotlinx.serialization.json.JsonObject
                }.getOrNull()
            } ?: kotlinx.serialization.json.JsonObject(emptyMap())
            val reserved = setOf(KEY_ANON, KEY_ALIAS, KEY_MASK, KEY_MASK_PROOF, KEY_EXPIRES, KEY_EXPIRES_RAW, KEY_READERS)
            val withKeys = kotlinx.serialization.json.buildJsonObject {
                base.forEach { (k, v) ->
                    if (k !in reserved) put(k, v)
                }
                put(KEY_READERS, kotlinx.serialization.json.JsonArray(m.readByMembershipIds.distinct().map { kotlinx.serialization.json.JsonPrimitive(it) }))
                m.mask?.takeIf { it.isValid() }?.let {
                    put(KEY_MASK, app.pulse.protocol.PulseJson.encodeToJsonElement(app.pulse.domain.model.MessageMask.serializer(), it))
                }
                if (m.anon) put(KEY_ANON, kotlinx.serialization.json.JsonPrimitive(true))
                if (!m.anonAlias.isNullOrBlank()) put(KEY_ALIAS, kotlinx.serialization.json.JsonPrimitive(m.anonAlias))
                m.expiresAtEpochMs?.let {
                    put(KEY_EXPIRES, kotlinx.serialization.json.JsonPrimitive(it))
                }
                // Section-5 "Old Android expiry loss": retain the authoritative
                // wire value verbatim so the parsed column can be rebuilt.
                if (!m.expiresAtRaw.isNullOrBlank()) put(KEY_EXPIRES_RAW, kotlinx.serialization.json.JsonPrimitive(m.expiresAtRaw))
            }
            return if (withKeys.isEmpty()) null else withKeys.toString()
        }

        fun from(m: Message, reactionsJson: String? = null) = MessageEntity(
            id = m.id, conversationId = m.conversationId, authorId = m.authorId,
            authorName = m.authorName, kind = m.kind.name, body = m.body,
            createdAt = m.createdAt, editedAt = m.editedAt, deletedAt = m.deletedAt,
            replyToId = m.replyToId, threadRootId = m.threadRootId, pinnedAt = m.pinnedAt,
            reactionsJson = reactionsJson, replyToBody = m.replyToBody,
            replyToAuthor = m.replyToAuthor, senderColor = m.senderColor,
            quoteBoundsJson = m.quoteBounds?.let {
                app.pulse.protocol.PulseJson.encodeToString(app.pulse.domain.model.QuoteBounds.serializer(), it)
            },
            viaAutomation = m.viaAutomation, durationMs = m.durationMs,
            imagePath = m.imagePath, audioPath = m.audioPath, filePath = m.filePath,
            fileName = m.fileName, fileSize = m.fileSize, viewOnce = m.viewOnce,
            viewedAt = m.viewedAt?.let { java.time.Instant.ofEpochMilli(it).toString() },
            transcript = m.transcript,
            transcribedAt = m.transcribedAt?.let { java.time.Instant.ofEpochMilli(it).toString() },
            // Wire-shape JSON (PollDto/LinkPreviewDto) - same compact form the
            // gateway emits, so the column decodes identically no matter which
            // upsert path wrote it (REST row, socket relay, optimistic copy).
            pollJson = m.poll?.let { poll ->
                app.pulse.protocol.PulseJson.encodeToString(app.pulse.protocol.PollDto.serializer(), poll.toDto())
            },
            linkPreviewJson = m.linkPreview?.let { preview ->
                app.pulse.protocol.PulseJson.encodeToString(app.pulse.protocol.LinkPreviewDto.serializer(), preview.toDto())
            },
            topicId = m.topicId,
            payloadJson = payloadWithPulseKeys(m),
            expiresAtEpochMs = m.expiresAtEpochMs,
        )

        /** ISO wire timestamp → epoch ms (null when absent/unparseable). */
        private fun epochOrNull(iso: String?): Long? =
            app.pulse.core.time.PulseTime.epochMs(iso).takeIf { it > 0L }
    }
}

// Wave 2 wire-shape ⇄ domain converters (poll + link preview)

fun PollDto.toInfo(): PollInfo = PollInfo(
    id = id,
    question = question,
    closed = closed,
    options = options.map { o ->
        PollOptionInfo(
            id = o.id,
            text = o.text,
            position = o.position,
            voteCount = o.voteCount,
            votedBy = o.votedBy,
        )
    },
    totalVotes = totalVotes,
    myOptionId = myOptionId,
)

fun PollInfo.toDto(): PollDto = PollDto(
    id = id,
    question = question,
    closed = closed,
    options = options.map { o ->
        PollOptionDto(
            id = o.id,
            text = o.text,
            position = o.position,
            voteCount = o.voteCount,
            votedBy = o.votedBy,
        )
    },
    totalVotes = totalVotes,
    myOptionId = myOptionId,
)

fun LinkPreviewDto.toInfo(): LinkPreviewInfo = LinkPreviewInfo(
    url = url,
    title = title,
    description = description,
    imageUrl = imageUrl,
    siteName = siteName,
)

fun LinkPreviewInfo.toDto(): LinkPreviewDto = LinkPreviewDto(
    url = url,
    title = title,
    description = description,
    imageUrl = imageUrl,
    siteName = siteName,
)

/**
 * One Zulip-style topic chip cached for the rail (Wave 2 v6). "General" is
 * NOT a row - it is the implicit whole room (messages with topicId = null).
 *
 * R18 icon-id contract: `emoji` carries a stable topic icon id. The Room
 * @ColumnInfo DDL default is deliberately FROZEN at the shipped value so the
 * compiled schema bundle (and the room_master_table identity hash) stays
 * byte-identical - changing it would brick every installed v9 database on
 * open. Correctness is owned at the boundaries instead: [toDomain] and
 * [from] normalize through the registry, so stale emoji never reaches the
 * UI and every cache rewrite persists ids.
 */
@Entity(
    tableName = "topics",
    indices = [Index(value = ["conversationId"])],
)
data class TopicEntity(
    @PrimaryKey val id: String,
    val conversationId: String,
    val name: String,
    @ColumnInfo(defaultValue = "chat") val emoji: String = app.pulse.protocol.TOPIC_ICON_DEFAULT,
    val lastMessageAt: String?,
    @ColumnInfo(defaultValue = "0") val messageCount: Int = 0,
    val unreadCount: Int? = null,
    val readStateJson: String? = null,
) {
    fun toDomain(): app.pulse.domain.model.Topic {
        val state = readStateJson?.let { runCatching { app.pulse.protocol.PulseJson.decodeFromString(
            app.pulse.domain.model.ReadScopeState.serializer(), it) }.getOrNull() }
        return app.pulse.domain.model.Topic(
        id = id,
        name = name,
        emoji = app.pulse.protocol.topicIconId(emoji),
        lastMessageAt = app.pulse.core.time.PulseTime.epochMs(lastMessageAt).takeIf { it > 0L },
        messageCount = messageCount,
        unreadCount = state?.unreadCount ?: unreadCount,
        firstUnreadMessageId = state?.firstUnreadMessageId,
        unreadExpirations = state?.unreadExpirations.orEmpty(),
        )
    }

    companion object {
        fun from(conversationId: String, t: app.pulse.domain.model.Topic) = TopicEntity(
            id = t.id,
            conversationId = conversationId,
            name = t.name,
            // Normalize on write too: ids only ever land in the cache.
            emoji = app.pulse.protocol.topicIconId(t.emoji),
            lastMessageAt = t.lastMessageAt?.let { java.time.Instant.ofEpochMilli(it).toString() },
            messageCount = t.messageCount,
            unreadCount = t.unreadCount,
            readStateJson = t.unreadCount?.let { app.pulse.protocol.PulseJson.encodeToString(
                app.pulse.domain.model.ReadScopeState.serializer(), app.pulse.domain.model.ReadScopeState(
                    it, t.firstUnreadMessageId, t.unreadExpirations)) },
        )
    }
}

/** One saved-library row (Wave 2 v6) - the message itself lives in `messages`. */
@Entity(
    tableName = "savedMessages",
    indices = [Index(value = ["conversationId"])],
)
data class SavedMessageEntity(
    @PrimaryKey val messageId: String,
    val conversationId: String,
    val savedAt: String,
)

/**
 * One cached call-history row (Wave 3 v7) - the offline mirror of
 * GET /api/calls (server cap 50, newest first). Peer identity is
 * denormalized exactly like the server resolves it: the OTHER party
 * relative to the viewer, so the cache renders offline precisely what the
 * endpoint renders online. Columns match the iOS callLogCache 1:1.
 */
@Entity(
    tableName = "callLogCache",
    indices = [Index(value = ["startedAt"])],
)
data class CallLogCacheEntity(
    @PrimaryKey val id: String,
    val conversationId: String,
    val callerId: String,
    val calleeId: String,
    @ColumnInfo(defaultValue = "voice") val kind: String = "voice",
    val status: String,
    @ColumnInfo(defaultValue = "0") val durationSec: Long = 0,
    val startedAt: String,
    @ColumnInfo(defaultValue = "0") val outgoing: Boolean = false,
    @ColumnInfo(defaultValue = "") val peerId: String = "",
    @ColumnInfo(defaultValue = "Unknown") val peerName: String = "Unknown",
    val peerUsername: String?,
    val peerColor: String?,
    val peerAvatar: String?,
) {
    fun toDomain(): app.pulse.domain.model.CallLogEntry = app.pulse.domain.model.CallLogEntry(
        id = id,
        conversationId = conversationId,
        callerId = callerId,
        calleeId = calleeId,
        kind = app.pulse.domain.model.CallKind.of(kind),
        status = app.pulse.domain.model.CallStatus.of(status),
        durationSec = durationSec,
        startedAt = startedAt,
        outgoing = outgoing,
        peer = app.pulse.domain.model.CallPeer(id = peerId, name = peerName, color = peerColor, avatar = peerAvatar)
            .takeIf { peerId.isNotBlank() },
    )

    companion object {
        fun from(e: app.pulse.domain.model.CallLogEntry) = CallLogCacheEntity(
            id = e.id,
            conversationId = e.conversationId,
            callerId = e.callerId,
            calleeId = e.calleeId,
            kind = e.kind.wire,
            status = e.status.wire,
            durationSec = e.durationSec,
            startedAt = e.startedAt,
            outgoing = e.outgoing,
            peerId = e.peer?.id ?: "",
            peerName = e.peer?.name ?: "Unknown",
            peerUsername = null,
            peerColor = e.peer?.color,
            peerAvatar = e.peer?.avatar,
        )
    }
}

/**
 * One queued single-writer POST /api/calls row (Wave 3 v7) - a call that
 * TERMINATED while the gateway was unreachable. `payloadJson` is UNIQUE:
 * it dedupes double-enqueues exactly like outbox.clientId. Flushed FIFO on
 * app start / socket reconnect (mirrors the outbox trigger style).
 */
@Entity(
    tableName = "callLogQueue",
    indices = [Index(value = ["payloadJson"], unique = true)],
)
data class CallLogQueueEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val payloadJson: String,
    @ColumnInfo(defaultValue = "0") val attempts: Int = 0,
    val createdAt: String,
)


/**
 * One queued outgoing message (Wave 0 offline core - web pulse-outbox parity).
 * `clientId` is UNIQUE: it links the optimistic `local_<clientId>` message row
 * to the queue row through enqueue → flush → resolve/drop.
 */
@Entity(
    tableName = "outbox",
    indices = [
        Index(value = ["conversationId"]),
        Index(value = ["clientId"], unique = true),
    ],
)
data class OutboxEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val conversationId: String,
    val clientId: String,
    val content: String,
    val kind: String = "text",
    val createdAt: String,
    val attempts: Int = 0,
    val failureReason: String? = null,
    val wirePayload: String? = null,
    val uploadKey: String? = null,
) {
    fun toEntry() = app.pulse.domain.model.OutboxEntry(
        id = id,
        conversationId = conversationId,
        clientId = clientId,
        content = content,
        kind = kind,
        createdAt = createdAt,
        attempts = attempts,
        failureReason = failureReason,
        wirePayload = wirePayload,
        uploadKey = uploadKey,
    )

    companion object {
        fun from(entry: app.pulse.domain.model.OutboxEntry) = OutboxEntity(
            id = entry.id,
            conversationId = entry.conversationId,
            clientId = entry.clientId,
            content = entry.content,
            kind = entry.kind,
            createdAt = entry.createdAt,
            attempts = entry.attempts,
            failureReason = entry.failureReason,
            wirePayload = entry.wirePayload,
            uploadKey = entry.uploadKey,
        )
    }
}

/** Bytes are separate from editable metadata: typing never rewrites a multi-MB blob. */
@Entity(tableName = "attachment_draft")
data class AttachmentDraftEntity(
    @PrimaryKey val conversationId: String,
    val selectionId: String,
    val fileKey: String,
    val metadataJson: String,
    val caption: String,
    val viewOnce: Boolean,
    val revision: Long,
) {
    fun toDomain(dataUrl: String): app.pulse.domain.model.AttachmentDraft =
        app.pulse.protocol.PulseJson.decodeFromString(app.pulse.domain.model.AttachmentDraft.serializer(), metadataJson)
            .copy(dataUrl = dataUrl, caption = caption, viewOnce = viewOnce, revision = revision)
    companion object {
        fun from(draft: app.pulse.domain.model.AttachmentDraft, fileKey: String) = AttachmentDraftEntity(
            draft.conversationId, draft.selectionId, fileKey,
            app.pulse.protocol.PulseJson.encodeToString(app.pulse.domain.model.AttachmentDraft.serializer(),
                draft.copy(dataUrl = "", caption = "", viewOnce = false, revision = 0)),
            draft.caption, draft.viewOnce, draft.revision)
    }
}

@Dao
interface AttachmentDraftDao {
    @Query("DELETE FROM attachment_draft WHERE conversationId = :room OR substr(conversationId, 1, length('thread-attachment:v1|' || :room || '|')) = 'thread-attachment:v1|' || :room || '|'")
    suspend fun deleteForRetiredDm(room:String)
    @Query("SELECT fileKey FROM attachment_draft UNION SELECT uploadKey AS fileKey FROM outbox WHERE uploadKey IS NOT NULL UNION SELECT fileKey FROM attachment_consumption WHERE outcome = 'queued'")
    suspend fun references(): List<String>
    @Query("SELECT * FROM attachment_draft WHERE conversationId = :conversationId")
    suspend fun get(conversationId: String): AttachmentDraftEntity?
    @Query("SELECT selectionId FROM attachment_draft WHERE conversationId=:conversationId")
    fun observeSelection(conversationId: String): Flow<String?>
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(draft: AttachmentDraftEntity)
    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertIfVacant(draft: AttachmentDraftEntity): Long
    @Query("SELECT * FROM attachment_draft WHERE substr(conversationId,1,21) = 'thread-attachment:v1|'")
    suspend fun reviewedThreadRows(): List<AttachmentDraftEntity>
    @Query("UPDATE attachment_draft SET caption=:caption, revision=:revision WHERE conversationId=:slot AND selectionId=:selectionId AND revision=:expected")
    suspend fun updateReviewedThreadCaption(slot: String, selectionId: String, caption: String, expected: Long, revision: Long): Int
    @Query("UPDATE attachment_draft SET caption = :caption, viewOnce = :viewOnce, revision = :revision WHERE conversationId = :conversationId AND selectionId = :selectionId AND revision < :revision")
    suspend fun edit(conversationId: String, selectionId: String, caption: String, viewOnce: Boolean, revision: Long): Int
    @Query("DELETE FROM attachment_draft WHERE conversationId = :conversationId AND selectionId = :selectionId")
    suspend fun delete(conversationId: String, selectionId: String): Int
}

/** Durable attachment-selection consumption receipt (R42). Written in the
 * SAME transaction that consumes a selection (queue or discard), so a
 * selection's file survives prune while its outcome is still in flight and
 * a stale UI can never silently resurrect a consumed selection. */
@Entity(
    tableName = "attachment_consumption",
    indices = [Index(value = ["fileKey"])],
)
data class AttachmentConsumptionEntity(
    @PrimaryKey val selectionId: String,
    val conversationId: String,
    val fileKey: String,
    val outcome: String, // "queued" | "discarded"
    val consumedAt: Long,
)

/** Durable active-recording journal (R42). One row per in-progress take,
 * written BEFORE MediaRecorder/AVAudioRecorder starts, so an abrupt process
 * death is reconstructible: a gracefully stopped take stages back as an
 * audio draft; a hard-killed take is swept (kept or dropped honestly, never
 * left as silent disk garbage). cancelledAt is the user's discard receipt. */
@Entity(
    tableName = "recording_journal",
    indices = [Index(value = ["conversationId"])],
)
data class RecordingJournalEntity(
    @PrimaryKey val id: String,
    val conversationId: String,
    val filePath: String,
    val ownerKey: String,
    val startedAt: Long,
    val stoppedAt: Long? = null,
    val cancelledAt: Long? = null,
)

@Dao
interface AttachmentConsumptionDao {
    @Query("DELETE FROM attachment_consumption WHERE conversationId = :room")
    suspend fun deleteForRetiredDm(room:String)
    @Query("SELECT fileKey FROM attachment_consumption")
    suspend fun references(): List<String>
    @Query("SELECT EXISTS(SELECT 1 FROM attachment_consumption WHERE selectionId=:selectionId)")
    suspend fun contains(selectionId: String): Boolean
    @Query("UPDATE attachment_consumption SET outcome='thread-uploaded', consumedAt=:now WHERE selectionId=:selectionId AND outcome='queued'")
    suspend fun rememberUploadedThreadSelection(selectionId: String, now: Long): Int
    @Query("DELETE FROM attachment_consumption WHERE outcome IN ('thread-uploaded','thread-discarded') AND consumedAt<:before")
    suspend fun pruneThreadReceipts(before: Long)
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(receipt: AttachmentConsumptionEntity)
    @Query("DELETE FROM attachment_consumption WHERE selectionId = :selectionId")
    suspend fun delete(selectionId: String)
    @Query("DELETE FROM attachment_consumption WHERE selectionId = :selectionId AND outcome = :outcome")
    suspend fun deleteOutcome(selectionId: String, outcome: String): Int
}

@Dao
interface RecordingJournalDao {
    @Query("UPDATE recording_journal SET cancelledAt = :now WHERE conversationId = :room AND cancelledAt IS NULL")
    suspend fun cancelForRetiredDm(room:String,now:Long)
    @Query("SELECT * FROM recording_journal ORDER BY startedAt ASC")
    suspend fun all(): List<RecordingJournalEntity>
    @Query("SELECT * FROM recording_journal WHERE id=:id")
    suspend fun byId(id: String): RecordingJournalEntity?
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(row: RecordingJournalEntity)
    @Query("UPDATE recording_journal SET stoppedAt = :stoppedAt WHERE id = :id AND cancelledAt IS NULL")
    suspend fun markStopped(id: String, stoppedAt: Long): Int
    @Query("UPDATE recording_journal SET cancelledAt = :cancelledAt WHERE id = :id")
    suspend fun markCancelled(id: String, cancelledAt: Long): Int
    @Query("DELETE FROM recording_journal WHERE id = :id")
    suspend fun delete(id: String)
}

/** Per-conversation composer draft (Wave 0 - web pulse-drafts parity). */
@Entity(tableName = "draft")
data class DraftEntity(
    @PrimaryKey val conversationId: String,
    val text: String,
    val updatedAt: String,
)

@Dao
interface ConversationDao {
    /** Used inside snapshot replacement's transaction; no SQL variable limit for large inboxes. */
    @Query("DELETE FROM conversations WHERE id != :localId")
    suspend fun clearServerSnapshot(localId: String)

    @Query("DELETE FROM conversations")
    suspend fun clearAllConversations()

    @Query("SELECT * FROM conversations ORDER BY isPinned DESC, lastActivityAt DESC")
    fun observeAll(): Flow<List<ConversationEntity>>

    @Query("SELECT * FROM conversations WHERE id = :id")
    suspend fun byId(id: String): ConversationEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(items: List<ConversationEntity>)

    @Query("DELETE FROM conversations WHERE id = :id")
    suspend fun delete(id: String)
}

@Dao
interface MessageDao {
    @Query("DELETE FROM messages WHERE conversationId = :room AND (id GLOB 'demo_seed_*' OR id GLOB 'demo_in_*')")
    suspend fun deleteGeneratedDemoMessages(room: String)

    @Query("DELETE FROM messages WHERE conversationId = :room")
    suspend fun deleteForRetiredDm(room:String)
    @Query("SELECT * FROM messages WHERE conversationId = :conversationId AND pinnedAt IS NOT NULL ORDER BY pinnedAt ASC, id ASC")
    suspend fun pinned(conversationId: String): List<MessageEntity>

    @Query("SELECT * FROM messages WHERE conversationId = :conversationId AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.`key` = 'thread-access-denied:v1|' || messages.threadRootId) AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) ORDER BY createdAt ASC, id ASC")
    fun observeFor(conversationId: String): Flow<List<MessageEntity>>

    /** The main river must not decode a whole cached thread behind its sheet. */
    @Query("SELECT * FROM messages WHERE conversationId = :room AND (threadRootId IS NULL OR id IN (:selected)) " +
        "AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.`key` = 'thread-access-denied:v1|' || messages.threadRootId) " +
        "AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) ORDER BY createdAt ASC, id ASC")
    fun observeRiver(room: String, selected: List<String>): Flow<List<MessageEntity>>

    @Query("SELECT COUNT(*) FROM messages WHERE conversationId = :room " +
        "AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.`key` = 'thread-access-denied:v1|' || messages.threadRootId) " +
        "AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL)")
    fun observeThreadCountInvalidations(room: String): Flow<Int>

    @Query("SELECT reply.threadRootId AS rootId, COUNT(*) AS cnt, " +
        "MIN(CASE WHEN reply.expiresAtEpochMs IS NULL THEN root.expiresAtEpochMs WHEN root.expiresAtEpochMs IS NULL THEN reply.expiresAtEpochMs " +
        "ELSE MIN(reply.expiresAtEpochMs, root.expiresAtEpochMs) END) AS nextExpiryMs " +
        "FROM messages reply JOIN messages root ON root.id = reply.threadRootId AND root.conversationId = reply.conversationId " +
        "WHERE reply.conversationId = :room AND root.threadRootId IS NULL AND substr(root.id, 1, 6) != 'local_' " +
        "AND root.deletedAt IS NULL AND reply.deletedAt IS NULL " +
        "AND (root.expiresAtEpochMs IS NULL OR root.expiresAtEpochMs > :now) " +
        "AND (reply.expiresAtEpochMs IS NULL OR reply.expiresAtEpochMs > :now) " +
        "AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.`key` = 'thread-access-denied:v1|' || root.id) " +
        "AND NOT EXISTS (SELECT 1 FROM outbox o WHERE reply.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) GROUP BY reply.threadRootId")
    suspend fun liveThreadCounts(room: String, now: Long): List<LiveThreadCountRow>

    /** The repository validates root/reply structure and lifetime in the same transaction. */
    @Query("SELECT * FROM messages WHERE conversationId = :roomId AND id IN (:rootId, :targetId) " +
        "AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.`key` = 'thread-access-denied:v1|' || :rootId) " +
        "AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL)")
    suspend fun cachedThreadTargetRows(roomId: String, rootId: String, targetId: String): List<MessageEntity>

    @Query("SELECT * FROM messages WHERE conversationId = :roomId AND id = :id")
    fun observeMessage(roomId: String, id: String): Flow<MessageEntity?>

    /** Keep a large persisted thread out of the UI heap. Pending local sends
     * remain visible; remote rows are only the selected page (or cached tail). */
    @Query("SELECT * FROM messages WHERE threadRootId = :rootId " +
        "AND (id IN (:ids) OR id LIKE 'local_%' OR (:latest = 1 AND id IN " +
        "(SELECT id FROM messages WHERE threadRootId = :rootId ORDER BY createdAt DESC, id DESC LIMIT 60))) " +
        "AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.`key` = 'thread-access-denied:v1|' || :rootId) " +
        "AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) " +
        "ORDER BY createdAt ASC, id ASC")
    fun observeThreadWindow(rootId: String, ids: List<String>, latest: Boolean): Flow<List<MessageEntity>>

    @Query("SELECT * FROM messages WHERE conversationId = :room AND threadRootId = :root AND substr(id, 1, 6) != 'local_' " +
        "AND (expiresAtEpochMs IS NULL OR expiresAtEpochMs > :now) " +
        "AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) " +
        "AND (:at IS NULL OR (:forward = 1 AND (createdAt > :at OR (createdAt = :at AND id > :id))) " +
        "OR (:forward = 0 AND (createdAt < :at OR (createdAt = :at AND id < :id)))) " +
        "ORDER BY CASE WHEN :forward = 1 THEN createdAt END ASC, CASE WHEN :forward = 1 THEN id END ASC, " +
        "CASE WHEN :forward = 0 THEN createdAt END DESC, CASE WHEN :forward = 0 THEN id END DESC LIMIT :size")
    suspend fun cachedThreadSlice(room: String, root: String, at: String?, id: String?, forward: Boolean, size: Int, now: Long): List<MessageEntity>

    /** Thread screen rehydration - replies asc from the Room cache. */
    @Query("SELECT * FROM messages WHERE threadRootId = :rootId AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.`key` = 'thread-access-denied:v1|' || :rootId) AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) ORDER BY createdAt ASC, id ASC")
    fun observeThread(rootId: String): Flow<List<MessageEntity>>

    @Query("SELECT COUNT(*) FROM messages WHERE threadRootId = :rootId AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.`key` = 'thread-access-denied:v1|' || :rootId) AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL)")
    suspend fun countByThread(rootId: String): Int

    /**
     * R2-C item 2 (D47 delta sync) - the newest SERVER row's ISO createdAt
     * for one conversation; the `since=` cursor. Optimistic temp bubbles
     * (`local_*` ids) never anchor the cursor - their fake stamps would skip
     * real rows. Null = the cache is empty → the caller keeps the full-window
     * first-load fetch.
     */
    @Query(
        "SELECT createdAt FROM messages WHERE conversationId = :conversationId " +
            "AND id NOT LIKE 'local_%' ORDER BY createdAt DESC LIMIT 1",
    )
    suspend fun latestServerCreatedAt(conversationId: String): String?

    @Query("SELECT createdAt FROM messages WHERE conversationId = :conversationId " +
        "AND substr(id, 1, 6) != 'local_' ORDER BY createdAt ASC, id ASC LIMIT 1")
    suspend fun earliestServerCreatedAt(conversationId: String): String?

    // Go emits UTC ISO timestamps. Truncate fractional precision at the
    // inclusive floor so differing fractional widths cannot exclude a row.
    @Query("SELECT MIN(substr(createdAt,1,19)) || 'Z' FROM messages WHERE conversationId = :conversationId AND substr(id,1,6) != 'local_'")
    suspend fun goRecoveryFloor(conversationId: String): String?

    /** R44 privacy revalidation round-robin: rooms that actually carry cached
     * server rows (bounded, deterministic order). */
    @Query("SELECT DISTINCT conversationId FROM messages WHERE substr(id, 1, 6) != 'local_' ORDER BY conversationId")
    suspend fun conversationsWithServerRows(): List<String>

    /** Section-5 "Old Android expiry loss": rooms still caching a row whose
     * deadline collapsed to the malformed sentinel. The revalidation loop
     * visits these FIRST, so the authoritative server value can rebuild the
     * poisoned column instead of the row staying invisible forever. */
    @Query("SELECT DISTINCT conversationId FROM messages WHERE expiresAtEpochMs = -9223372036854775808 " +
        "AND substr(id, 1, 6) != 'local_' LIMIT 16")
    suspend fun roomsWithMalformedExpiry(): List<String>

    /** Live media filenames still referenced by a non-deleted cached row. */
    @Query("SELECT DISTINCT imagePath FROM messages WHERE deletedAt IS NULL AND imagePath IN (:names) " +
        "UNION SELECT DISTINCT audioPath FROM messages WHERE deletedAt IS NULL AND audioPath IN (:names) " +
        "UNION SELECT DISTINCT filePath FROM messages WHERE deletedAt IS NULL AND filePath IN (:names)")
    suspend fun liveMediaPaths(names: List<String>): List<String>

    @Query("SELECT * FROM messages WHERE conversationId = :conversationId AND createdAt = :at " +
        "AND substr(id, 1, 6) != 'local_' ORDER BY id ASC LIMIT 1")
    suspend fun firstAtTimestamp(conversationId: String, at: String): MessageEntity?


    @Query("SELECT * FROM messages WHERE id = :id")
    suspend fun byId(id: String): MessageEntity?

    @Query("SELECT * FROM messages WHERE id IN (:ids)")
    suspend fun byIds(ids: List<String>): List<MessageEntity>

    /** All writers, including pending-delivery handoff, share monotonic privacy state. */
    @androidx.room.Transaction
    suspend fun upsertAll(items: List<MessageEntity>) {
        if (items.isEmpty()) return
        val current = items.map { it.id }.distinct().chunked(400).flatMap { byIds(it) }.associateBy { it.id }.toMutableMap()
        val merged = items.map { incoming ->
            val old = current[incoming.id]
            val candidate = incoming.toDomain()
            val safe = app.pulse.domain.sync.mergeMessageState(old?.toDomain(), candidate)
            val sanitized = MessageEntity.from(safe,
                if (safe.isDeleted) null else if (safe.reactions == candidate.reactions) incoming.reactionsJson else old?.reactionsJson)
            // Preserve raw timestamps and unknown JSON fields when no domain merge
            // changed them. Quote redaction still applies even if toDomain sanitized
            // the candidate before comparison (legacy snippets must not bypass it).
            val row = if (safe == candidate && !safe.isDeleted) incoming.copy(
                viewOnce = safe.viewOnce, replyToBody = safe.replyToBody,
                replyToAuthor = safe.replyToAuthor, quoteBoundsJson = sanitized.quoteBoundsJson,
            ) else sanitized
            current[row.id] = row
            row
        }
        replaceMerged(merged)
        // Resolve after ALL source rows commit to this transaction, so a page
        // containing a quote before its tombstone cannot resurrect that quote.
        for (changed in merged.map { it.id }.distinct().chunked(200)) {
            var after = ""
            while (true) {
                val owners = quoteDependents(changed, after)
                if (owners.isEmpty()) break
                val sources = byIds(owners.mapNotNull { it.replyToId }.distinct()).associateBy { it.id }
                val roots = byIds(sources.values.mapNotNull { it.threadRootId }.distinct()).associateBy { it.id }
                for (owner in owners) {
                    val source = sources[owner.replyToId]?.toDomain()
                    val safe = owner.toDomain().restrictQuote(source, roots[source?.threadRootId]?.toDomain())
                    val bounds = safe.quoteBounds?.let { app.pulse.protocol.PulseJson.encodeToString(app.pulse.domain.model.QuoteBounds.serializer(), it) }
                    if (owner.replyToBody != safe.replyToBody || owner.replyToAuthor != safe.replyToAuthor || owner.quoteBoundsJson != bounds)
                        updateQuote(owner.id, safe.replyToBody, safe.replyToAuthor, bounds)
                }
                after = owners.last().id
            }
        }
        // Section-5 root-only revocation for quotes whose learned sourceRootId
        // (v2) points at a just-deleted root while the child row is uncached:
        // the walk above cannot see them (no cached child to join through).
        for (rootId in merged.filter { it.threadRootId == null && it.deletedAt != null }.map { it.id }) {
            var after = ""
            while (true) {
                val owners = quoteDependentsOfRoot("%\"sourceRootId\":\"$rootId\"%", after)
                if (owners.isEmpty()) break
                for (owner in owners) {
                    val domain = owner.toDomain()
                    val bounds = domain.quoteBounds ?: continue
                    if (bounds.version != 1 || bounds.deleted) continue
                    // Only the root's tombstone is known here; tighten to
                    // "unavailable" without claiming more than we can prove.
                    val revoked = bounds.copy(deleted = true)
                    updateQuote(owner.id, "", "Unavailable message",
                        app.pulse.protocol.PulseJson.encodeToString(app.pulse.domain.model.QuoteBounds.serializer(), revoked))
                }
                after = owners.last().id
            }
        }
    }

    @Query("SELECT * FROM messages WHERE replyToId IS NOT NULL AND id > :after AND (id IN (:changed) OR replyToId IN (:changed) OR replyToId IN (SELECT id FROM messages WHERE threadRootId IN (:changed))) ORDER BY id LIMIT 200")
    suspend fun quoteDependents(changed: List<String>, after: String): List<MessageEntity>

    /** Quotes whose learned sourceRootId (QuoteBounds v2) points at a changed
     * root, even when the quoted child row itself is no longer cached.
     * Serializer key order is stable, so a LIKE on the encoded bounds is a
     * sound bounded scan for the small v2 population. */
    @Query("SELECT * FROM messages WHERE replyToId IS NOT NULL AND id > :after AND quoteBoundsJson LIKE :pattern ORDER BY id LIMIT 200")
    suspend fun quoteDependentsOfRoot(pattern: String, after: String): List<MessageEntity>


    @Query("UPDATE messages SET replyToBody = :body, replyToAuthor = :author, quoteBoundsJson = :bounds WHERE id = :id")
    suspend fun updateQuote(id: String, body: String?, author: String?, bounds: String?)

    /** Implementation primitive. Call upsertAll so terminal state is never bypassed. */
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun replaceMerged(items: List<MessageEntity>)

    @Query("DELETE FROM messages WHERE id = :id")
    suspend fun deleteById(id: String)

    /** Wave 8 - Data & Storage "Clear outbox": every optimistic temp bubble at once. */
    @Query("DELETE FROM messages WHERE id LIKE 'local_%'")
    suspend fun deleteAllTempMessages()

    @Query("DELETE FROM messages WHERE id IN (:ids)")
    suspend fun deleteByIds(ids: List<String>)

    /**
     * One batched "N replies ↳" lookup for the river - Room expands the IN
     * list; empty root list returns an empty sheet (Room requires non-empty).
     */
    @Query(
        "SELECT threadRootId AS rootId, COUNT(*) AS cnt FROM messages " +
            "WHERE threadRootId IN (:rootIds) AND NOT EXISTS (SELECT 1 FROM outbox o WHERE messages.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) GROUP BY threadRootId",
    )
    suspend fun countsByThread(rootIds: List<String>): List<ThreadCountRow>

    /** Optimistic-dedupe candidates: MY queued echoes with the same body (never the keeper). */
    @Query(
        "SELECT * FROM messages WHERE conversationId = :conversationId AND authorId = :authorId " +
            "AND body = :body AND id LIKE 'local_%' AND id != :keepId",
    )
    suspend fun tempEchoes(conversationId: String, authorId: String, body: String, keepId: String): List<MessageEntity>

    /**
     * Targeted ASR patch (Wave 2) - transcribe() writes ONLY the transcript
     * columns so reactions/media/poll JSON on the row are never rewritten.
     */
    @Query("UPDATE messages SET transcript = :transcript, transcribedAt = :transcribedAt WHERE id = :id")
    suspend fun updateTranscription(id: String, transcript: String, transcribedAt: String?)
}

/** Projection row for the batched thread-count query (river reply chips). */
data class LiveThreadCountRow(val rootId: String, val cnt: Int, val nextExpiryMs: Long?)

data class ThreadCountRow(val rootId: String, val cnt: Int)

@Dao
interface OutboxDao {
    @Query("DELETE FROM outbox WHERE conversationId = :room")
    suspend fun deleteForRetiredDm(room:String)
    @Query("SELECT o.id, o.conversationId, o.clientId, o.content, o.kind, o.createdAt, o.attempts, o.failureReason, o.wirePayload, NULL AS uploadKey FROM outbox o JOIN messages m ON m.id = 'local_' || o.clientId " +
        "WHERE o.conversationId = :room AND m.conversationId = :room AND m.authorId = :owner AND m.threadRootId = :rootId AND o.failureReason IS NOT NULL ORDER BY o.id ASC")
    fun observeFailedThread(owner: String, room: String, rootId: String): Flow<List<OutboxEntity>>

    @Query("DELETE FROM outbox WHERE clientId = :clientId AND conversationId = :room AND failureReason IS NOT NULL AND " +
        "EXISTS (SELECT 1 FROM messages m WHERE m.id = 'local_' || outbox.clientId AND m.conversationId = :room AND m.authorId = :owner AND m.threadRootId = :rootId)")
    suspend fun discardFailedThread(owner: String, room: String, rootId: String, clientId: String): Int

    @Query("DELETE FROM outbox WHERE clientId = :clientId AND conversationId = :room AND createdAt = :createdAt " +
        "AND failureReason IS :expectedFailure AND EXISTS (SELECT 1 FROM messages m " +
        "WHERE m.id = 'local_' || outbox.clientId AND m.authorId = :owner AND m.conversationId = outbox.conversationId)")
    suspend fun discardOwnedSnapshot(owner: String, room: String, clientId: String, createdAt: String, expectedFailure: String?): Int

    @Query("SELECT * FROM outbox WHERE clientId = :clientId")
    suspend fun byClientId(clientId: String): OutboxEntity?

    @Query("SELECT * FROM outbox WHERE clientId = :clientId AND failureReason IS NULL")
    suspend fun pendingByClientId(clientId: String): OutboxEntity?

    @Query("UPDATE outbox SET failureReason = :reason WHERE clientId = :clientId AND failureReason IS NULL")
    suspend fun markFailed(clientId: String, reason: String): Int

    @Query("UPDATE outbox SET failureReason = NULL, attempts = 0 WHERE clientId = :clientId AND failureReason IS NOT NULL " +
        "AND EXISTS (SELECT 1 FROM messages m WHERE m.id = 'local_' || outbox.clientId AND m.authorId = :owner AND m.conversationId = outbox.conversationId)")
    suspend fun retryFailed(clientId: String, owner: String): Int

    @Query("SELECT o.id, o.conversationId, o.clientId, o.content, o.kind, o.createdAt, o.attempts, o.failureReason, o.wirePayload, NULL AS uploadKey FROM outbox o JOIN messages m ON m.id = 'local_' || o.clientId " +
        "WHERE m.authorId = :owner AND m.conversationId = o.conversationId ORDER BY o.id ASC")
    fun observeOwned(owner: String): Flow<List<OutboxEntity>>

    @Query("""SELECT o.clientId, o.kind, o.createdAt, o.failureReason IS NOT NULL AS rejected
        FROM outbox o JOIN messages m ON m.id='local_' || o.clientId
        WHERE o.conversationId=:room AND m.conversationId=:room AND m.authorId=:owner
        ORDER BY rejected DESC, o.id ASC""")
    fun observeRoomQueue(owner: String, room: String): Flow<List<app.pulse.domain.model.RoomQueueStamp>>


    @Query("SELECT o.id, o.conversationId, o.clientId, o.content, o.kind, o.createdAt, o.attempts, o.failureReason, o.wirePayload, NULL AS uploadKey FROM outbox o JOIN messages m ON m.id = 'local_' || o.clientId " +
        "WHERE m.authorId = :owner AND m.conversationId = o.conversationId ORDER BY o.id ASC")
    suspend fun allOwned(owner: String): List<OutboxEntity>

    @Query("""SELECT o.* FROM outbox o JOIN messages m ON m.id='local_' || o.clientId
        WHERE m.authorId=:owner AND m.conversationId=o.conversationId
          AND o.wirePayload LIKE '%"reviewedForwardSource"%' ORDER BY o.id LIMIT 300""")
    suspend fun reviewedForwardsForCleanup(owner: String): List<OutboxEntity>

    @Query("UPDATE outbox SET uploadKey = NULL WHERE clientId = :clientId AND failureReason IS NULL")
    suspend fun finishUpload(clientId: String): Int

    /** Insert/replace by autoGenerate id - clientId uniqueness is enforced by the index. */
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(entry: OutboxEntity): Long

    @Query("SELECT * FROM outbox ORDER BY id ASC")
    fun observeAll(): Flow<List<OutboxEntity>>

    @Query("SELECT * FROM outbox ORDER BY id ASC")
    suspend fun all(): List<OutboxEntity>

    /** Unknown/foreign ownership is quarantined, never attributed to the current viewer. */
    @Query("SELECT o.id, o.conversationId, o.clientId, o.content, o.kind, o.createdAt, o.attempts, o.failureReason, o.wirePayload, NULL AS uploadKey FROM outbox o JOIN messages m ON m.id = 'local_' || o.clientId " +
        "WHERE m.authorId = :owner AND m.conversationId = o.conversationId AND o.failureReason IS NULL AND o.conversationId NOT IN (:excludedRooms) ORDER BY o.id ASC LIMIT 50")
    suspend fun allForOwner(owner: String, excludedRooms: List<String> = emptyList()): List<OutboxEntity>

    /** Choose only each room's oldest owned pending operation. Retry counts rank
     * room heads, never individual later messages, so fairness cannot break FIFO. */
    @Query("SELECT o.* FROM outbox o JOIN messages m ON m.id = 'local_' || o.clientId " +
        "WHERE m.authorId = :owner AND m.conversationId = o.conversationId AND o.failureReason IS NULL " +
        "AND o.conversationId NOT IN (:excludedRooms) AND NOT EXISTS (" +
        "SELECT 1 FROM wave7_cache journal WHERE journal.`key` = :maskStartPrefix || o.conversationId) AND NOT EXISTS (" +
        "SELECT 1 FROM outbox earlier JOIN messages em ON em.id = 'local_' || earlier.clientId " +
        "WHERE earlier.conversationId = o.conversationId AND earlier.id < o.id AND earlier.failureReason IS NULL " +
        "AND em.authorId = :owner AND em.conversationId = earlier.conversationId) " +
        "ORDER BY o.attempts ASC, o.id ASC LIMIT 1")
    suspend fun readyHeadsForOwner(owner: String, maskStartPrefix: String, excludedRooms: List<String> = emptyList()): List<OutboxEntity>

    @Query("SELECT COUNT(*) FROM outbox o JOIN messages m ON m.id = 'local_' || o.clientId " +
        "WHERE m.authorId = :owner AND m.conversationId = o.conversationId AND o.failureReason IS NULL")
    suspend fun pendingCountForOwner(owner: String): Int

    @Query("DELETE FROM outbox WHERE id = :id")
    suspend fun deleteById(id: Long)

    @Query("DELETE FROM outbox WHERE clientId = :clientId")
    suspend fun deleteByClientId(clientId: String)

    @Query("UPDATE outbox SET attempts = attempts + 1 WHERE clientId = :clientId")
    suspend fun incrementAttempts(clientId: String)

    @Query("SELECT COUNT(*) FROM outbox WHERE failureReason IS NULL")
    suspend fun count(): Int

    /** Wave 8 - Data & Storage "Clear outbox": drop every held row. */
    @Query("DELETE FROM outbox")
    suspend fun clearAll()

    /** FIFO cap - keep only the newest [max] rows (web MAX_QUEUE = 50). */
    @Query("DELETE FROM outbox WHERE id NOT IN (SELECT id FROM outbox ORDER BY id DESC LIMIT :max)")
    suspend fun trimBeyond(max: Int)
}

@Dao
interface DraftDao {
    @Query("DELETE FROM draft WHERE conversationId = :room OR substr(conversationId,1,length(:threadPrefix)) = :threadPrefix")
    suspend fun deleteForRetiredDm(room:String,threadPrefix:String)
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(draft: DraftEntity)

    @Query("SELECT * FROM draft WHERE conversationId = :conversationId")
    fun observe(conversationId: String): Flow<DraftEntity?>

    /** All drafts at once - the chats-list "Draft:" preview merge (local wins). */
    @Query("SELECT * FROM draft")
    fun observeAll(): Flow<List<DraftEntity>>

    @Query("SELECT * FROM draft")
    suspend fun all(): List<DraftEntity>

    @Query("SELECT * FROM draft WHERE conversationId = :conversationId")
    suspend fun get(conversationId: String): DraftEntity?

    @Query("DELETE FROM draft WHERE conversationId = :conversationId")
    suspend fun delete(conversationId: String)

    @Query("DELETE FROM draft")
    suspend fun clearAll()
}

/** Live topic rail for one conversation (Wave 2 - General is NOT a row). */
@Dao
interface TopicDao {
    @Upsert
    suspend fun upsertAll(items: List<TopicEntity>)

    /** Rail order = lastMessageAt DESC (the wire's own ordering). */
    @Query("SELECT * FROM topics WHERE conversationId = :conversationId ORDER BY lastMessageAt DESC")
    fun observeFor(conversationId: String): Flow<List<TopicEntity>>

    @Query("SELECT * FROM topics WHERE conversationId = :conversationId ORDER BY lastMessageAt DESC")
    suspend fun all(conversationId: String): List<TopicEntity>

    @Query("DELETE FROM topics WHERE id = :id")
    suspend fun deleteById(id: String)

    @Query("DELETE FROM topics WHERE conversationId = :conversationId")
    suspend fun deleteByConversation(conversationId: String)

    @Query("SELECT COUNT(*) FROM topics")
    suspend fun count(): Int
}

/**
 * Call-history store (Wave 3 v7) - cache mirror of GET /api/calls plus the
 * offline queue for the single-writer POST /api/calls.
 */
@Dao
interface CallLogDao {
    @Upsert
    suspend fun upsertAll(items: List<CallLogCacheEntity>)

    /** History order = startedAt DESC (the wire's own ordering, server cap 50). */
    @Query("SELECT * FROM callLogCache ORDER BY startedAt DESC")
    fun observeAll(): Flow<List<CallLogCacheEntity>>

    @Query("SELECT * FROM callLogCache ORDER BY startedAt DESC")
    suspend fun all(): List<CallLogCacheEntity>

    @Query("SELECT * FROM callLogCache WHERE id = :callId")
    suspend fun get(callId: String): CallLogCacheEntity?

    /** Prune after refresh - rows the server no longer lists. */
    @Query("DELETE FROM callLogCache WHERE id NOT IN (:keepIds)")
    suspend fun deleteNotIn(keepIds: List<String>)

    /** Upsert a locally-written terminal row (caller side) so the list is
     *  instant even before the next refresh. */
    @Upsert
    suspend fun upsert(item: CallLogCacheEntity)

    @Query("SELECT COUNT(*) FROM callLogCache")
    suspend fun count(): Int

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun enqueue(row: CallLogQueueEntity): Long

    @Query("SELECT * FROM callLogQueue ORDER BY id ASC LIMIT :max")
    suspend fun queued(max: Int = 50): List<CallLogQueueEntity>

    @Query("DELETE FROM callLogQueue WHERE id = :id")
    suspend fun dequeueById(id: Long)

    @Query("UPDATE callLogQueue SET attempts = attempts + 1 WHERE id = :id")
    suspend fun bumpAttempts(id: Long)

    @Query("SELECT COUNT(*) FROM callLogQueue")
    suspend fun queueCount(): Int
}

/** A single observed join invalidates on saved markers, message edits/deletes,
 * and conversation title changes; no N+1 reads of unobserved message rows. */
data class SavedLibraryRow(
    @Embedded val message: MessageEntity,
    val savedStamp: String,
    val savedConversationName: String?,
    val savedConversationKind: String?,
    val savedRootPayload: String? = null,
) {
    fun toDomain(): app.pulse.domain.model.SavedItem {
        val canonical = message.toDomain()
        val rootExpiry = MessageEntity.expiryFromPayload(savedRootPayload)
        // This is a preview projection only; never persist the parent's deadline
        // into the canonical reply row. The existing expiry flow owns its timer.
        val preview = if (rootExpiry == null) canonical else canonical.copy(
            expiresAtEpochMs = minOf(canonical.expiresAtEpochMs ?: rootExpiry, rootExpiry))
        return app.pulse.domain.model.SavedItem(
            savedAt = app.pulse.core.time.PulseTime.epochMs(savedStamp),
            conversationId = message.conversationId,
            conversationName = savedConversationName,
            isGroup = savedConversationKind?.let { it != "DM" } ?: false,
            message = preview,
        )
    }
}

/** Saved-library index; bounded online and offline keyset windows. */
@Dao
interface SavedDao {
    @Query("DELETE FROM savedMessages WHERE conversationId = :room")
    suspend fun deleteForRetiredDm(room:String)
    @Query("SELECT * FROM savedMessages WHERE :beforeAt IS NULL OR savedAt < :beforeAt OR (savedAt = :beforeAt AND messageId < :beforeId) ORDER BY savedAt DESC, messageId DESC LIMIT 101")
    suspend fun offlinePage(beforeAt: String?, beforeId: String?): List<SavedMessageEntity>

    @Query("SELECT m.*, s.savedAt AS savedStamp, c.title AS savedConversationName, c.kind AS savedConversationKind, p.payloadJson AS savedRootPayload FROM savedMessages s JOIN messages m ON m.id = s.messageId LEFT JOIN conversations c ON c.id = s.conversationId LEFT JOIN messages p ON p.id = m.threadRootId WHERE m.deletedAt IS NULL AND m.viewOnce = 0 AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.key = 'thread-access-denied:v1|' || m.threadRootId) AND (m.threadRootId IS NULL OR (p.id IS NULL AND EXISTS (SELECT 1 FROM wave7_cache a WHERE a.key = 'saved-root-policy:v1|' || m.id AND a.json = m.threadRootId)) OR (p.conversationId = m.conversationId AND p.threadRootId IS NULL AND p.deletedAt IS NULL AND p.expiresAtEpochMs IS NULL)) AND (s.messageId IN (:ids) OR (:latest = 1 AND s.messageId IN (SELECT messageId FROM savedMessages ORDER BY savedAt DESC, messageId DESC LIMIT 100))) ORDER BY s.savedAt DESC, s.messageId DESC")
    fun observePage(ids: List<String>, latest: Boolean): Flow<List<SavedLibraryRow>>

    @Query("SELECT m.*, s.savedAt AS savedStamp, c.title AS savedConversationName, c.kind AS savedConversationKind, p.payloadJson AS savedRootPayload FROM savedMessages s JOIN messages m ON m.id = s.messageId LEFT JOIN conversations c ON c.id = s.conversationId LEFT JOIN messages p ON p.id = m.threadRootId WHERE m.deletedAt IS NULL AND m.viewOnce = 0 AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.key = 'thread-access-denied:v1|' || m.threadRootId) AND (m.threadRootId IS NULL OR (p.id IS NULL AND EXISTS (SELECT 1 FROM wave7_cache a WHERE a.key = 'saved-root-policy:v1|' || m.id AND a.json = m.threadRootId)) OR (p.conversationId = m.conversationId AND p.threadRootId IS NULL AND p.deletedAt IS NULL AND p.expiresAtEpochMs IS NULL)) AND (s.messageId IN (:ids) OR (:latest = 1 AND s.messageId IN (SELECT messageId FROM savedMessages ORDER BY savedAt DESC, messageId DESC LIMIT 100))) ORDER BY s.savedAt DESC, s.messageId DESC")
    suspend fun page(ids: List<String>, latest: Boolean): List<SavedLibraryRow>

    @Query("SELECT m.*, s.savedAt AS savedStamp, c.title AS savedConversationName, c.kind AS savedConversationKind, p.payloadJson AS savedRootPayload FROM savedMessages s JOIN messages m ON m.id = s.messageId LEFT JOIN conversations c ON c.id = s.conversationId LEFT JOIN messages p ON p.id = m.threadRootId WHERE m.deletedAt IS NULL AND m.viewOnce = 0 AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.key = 'thread-access-denied:v1|' || m.threadRootId) AND (m.threadRootId IS NULL OR (p.id IS NULL AND EXISTS (SELECT 1 FROM wave7_cache a WHERE a.key = 'saved-root-policy:v1|' || m.id AND a.json = m.threadRootId)) OR (p.conversationId = m.conversationId AND p.threadRootId IS NULL AND p.deletedAt IS NULL AND p.expiresAtEpochMs IS NULL)) ORDER BY s.savedAt DESC, s.messageId DESC")
    fun observeLibrary(): Flow<List<SavedLibraryRow>>

    @Query("SELECT m.*, s.savedAt AS savedStamp, c.title AS savedConversationName, c.kind AS savedConversationKind, p.payloadJson AS savedRootPayload FROM savedMessages s JOIN messages m ON m.id = s.messageId LEFT JOIN conversations c ON c.id = s.conversationId LEFT JOIN messages p ON p.id = m.threadRootId WHERE m.deletedAt IS NULL AND m.viewOnce = 0 AND NOT EXISTS (SELECT 1 FROM wave7_cache a WHERE a.key = 'thread-access-denied:v1|' || m.threadRootId) AND (m.threadRootId IS NULL OR (p.id IS NULL AND EXISTS (SELECT 1 FROM wave7_cache a WHERE a.key = 'saved-root-policy:v1|' || m.id AND a.json = m.threadRootId)) OR (p.conversationId = m.conversationId AND p.threadRootId IS NULL AND p.deletedAt IS NULL AND p.expiresAtEpochMs IS NULL)) ORDER BY s.savedAt DESC, s.messageId DESC")
    suspend fun library(): List<SavedLibraryRow>

    @Query("DELETE FROM savedMessages")
    suspend fun clear()

    @Upsert
    suspend fun upsertAll(items: List<SavedMessageEntity>)

    @Query("SELECT * FROM savedMessages ORDER BY savedAt DESC")
    fun observeAll(): Flow<List<SavedMessageEntity>>

    @Query("SELECT * FROM savedMessages ORDER BY savedAt DESC")
    suspend fun all(): List<SavedMessageEntity>

    @Query("DELETE FROM savedMessages WHERE messageId = :messageId")
    suspend fun deleteById(messageId: String)

    /** Prune after refreshSavedLibrary - rows the server no longer lists. */
    @Query("DELETE FROM savedMessages WHERE messageId IN (:messageIds)")
    suspend fun deleteByIds(messageIds: List<String>)

    @Query("SELECT COUNT(*) FROM savedMessages")
    suspend fun count(): Int
}

/**
 * Stories offline cache (Wave 4 v8) - ONE canonical JSON blob per key
 * ("stories:<viewerId>") mirroring the exact GET /api/stories DTO page the
 * network returned. Stories are ephemeral 24h rows (no per-row Room table -
 * the whole page is replaced atomically on every refresh), so the cache is a
 * snapshot store: network success overwrites it, network failure serves it.
 */
@Entity(tableName = "story_cache")
data class StoryCacheEntity(
    @PrimaryKey val key: String,
    val groupsJson: String,
    val updatedAt: Long,
)

@Dao
interface StoryDao {
    @Upsert
    suspend fun upsert(item: StoryCacheEntity)

    @Query("SELECT * FROM story_cache WHERE `key` = :key")
    suspend fun get(key: String): StoryCacheEntity?

    @Query("SELECT COUNT(*) FROM story_cache")
    suspend fun allCount(): Int

    @Query("DELETE FROM story_cache WHERE `key` = :key")
    suspend fun delete(key: String)

    @Query("DELETE FROM story_cache")
    suspend fun clearAll()
}

/**
 * Wave 7 collaboration & hub offline cache (v9) - ONE canonical JSON blob per
 * key (story_cache precedent): `hub:wallet:<viewerId>`, `kanban:<convId>`,
 * `events:<convId>`, `whiteboard:<convId>`, `games:<convId>`, `tournaments:<convId>`,
 * `leaderboard:<scope>`, `hub:tasks:<viewerId>`, `hub:market`, `hub:logs`,
 * `hub:app:<appId>:<viewerId>`, `reminders:<viewerId>`. Network success
 * overwrites, network failure serves stale (surfaces stale-mark offline).
 */
@Entity(tableName = "wave7_cache")
data class Wave7CacheEntity(
    @PrimaryKey val key: String,
    val json: String,
    val updatedAt: Long,
)

@Dao
interface Wave7Dao {
    @Query("""SELECT * FROM wave7_cache WHERE `key` > :after AND (
        `key` GLOB ('composer-intent:v1|' || :ownerPattern || '|*') OR
        `key` GLOB ('composer-blocked:v1|' || :ownerPattern || '|*') OR
        `key` GLOB ('composer-local-edit:v1|' || :ownerPattern || '|*') OR
        `key` GLOB ('composer-schedule:v1|' || :ownerPattern || '|*') OR
        `key` GLOB ('composer-schedule-blocked:v1|' || :ownerPattern || '|*') OR
        `key` GLOB ('composer-schedule-ack:v1|' || :ownerPattern || '|*')
    ) ORDER BY `key` LIMIT 101""")
    suspend fun composerRecoveryPage(ownerPattern: String, after: String): List<Wave7CacheEntity>

    @Query("INSERT OR IGNORE INTO wave7_cache (`key`, json, updatedAt) SELECT :prefix || messageId, '0', 0 FROM savedMessages")
    suspend fun seedSavedVersions(prefix: String)

    @Query("SELECT * FROM wave7_cache WHERE substr(`key`, 1, length(:prefix)) = :prefix ORDER BY updatedAt, `key` LIMIT 100")
    suspend fun savedJournalPage(prefix: String): List<Wave7CacheEntity>
    @Query("SELECT * FROM wave7_cache WHERE substr(`key`, 1, length(:prefix)) = :prefix ORDER BY updatedAt DESC, `key` DESC LIMIT 1")
    suspend fun lastSavedIntent(prefix: String): Wave7CacheEntity?
    @Query("SELECT COALESCE(MAX(updatedAt), 0) + 1 FROM wave7_cache WHERE substr(`key`, 1, length(:prefix)) = :prefix")
    suspend fun nextSavedOrder(prefix: String): Long
    @Query("SELECT `key` FROM wave7_cache WHERE substr(`key`, 1, length(:prefix)) = :prefix AND `key` > :after ORDER BY `key` LIMIT 100")
    suspend fun savedVersionKeys(prefix: String, after: String): List<String>

    @androidx.room.Insert(onConflict = androidx.room.OnConflictStrategy.IGNORE)
    suspend fun insertReadIntent(item: Wave7CacheEntity)

    @Query("SELECT * FROM wave7_cache WHERE substr(`key`, 1, length(:prefix)) = :prefix ORDER BY updatedAt, `key`")
    suspend fun readJournal(prefix: String): List<Wave7CacheEntity>

    @Query("DELETE FROM wave7_cache WHERE `key` IN (SELECT `key` FROM wave7_cache WHERE substr(`key`,1,length(:prefix)) = :prefix AND updatedAt <= :now ORDER BY updatedAt LIMIT 500)")
    suspend fun pruneExpiredRetryHolds(prefix: String, now: Long)

    @Query("SELECT COUNT(*) FROM wave7_cache WHERE substr(`key`, 1, length(:prefix)) = :prefix")
    fun observeReadJournalCount(prefix: String): Flow<Int>

    // Retry order is durable metadata only. Never rewrite the original intent,
    // and do not let a stale attempt reorder a replacement record.
    @Query("UPDATE wave7_cache SET updatedAt = (SELECT COALESCE(MAX(updatedAt), 0) + 1 FROM wave7_cache WHERE substr(`key`, 1, length(:prefix)) = :prefix) WHERE `key` = :key AND json = :json")
    suspend fun deferReadIntent(key: String, json: String, prefix: String)

    @Query("DELETE FROM wave7_cache WHERE `key` = :key AND json = :json")
    suspend fun acknowledgeReadIntent(key: String, json: String)

    @Upsert
    suspend fun upsert(item: Wave7CacheEntity)

    @Query("SELECT * FROM wave7_cache WHERE `key` = :key")
    suspend fun get(key: String): Wave7CacheEntity?

    @Query("SELECT * FROM wave7_cache WHERE `key` = :key")
    fun observe(key: String): Flow<Wave7CacheEntity?>

    @Query("DELETE FROM wave7_cache WHERE `key` = :key")
    suspend fun delete(key: String)

    // Access refusals are durable metadata, not disposable feature snapshots.
    @Query("DELETE FROM wave7_cache WHERE substr(`key`, 1, 24) != 'thread-access-denied:v1|' AND substr(`key`, 1, 16) != 'read-journal:v1|' AND substr(`key`, 1, 14) != 'read-fence:v1|' AND `key` NOT LIKE 'saved-intent:v1|%' AND `key` NOT LIKE 'saved-version:v1|%' AND `key` NOT LIKE 'saved-canonical:v1|%' AND `key` NOT LIKE 'saved-head:v1|%' AND `key` NOT LIKE 'saved-sync-notice:v1|%' AND `key` NOT LIKE 'composer-%' AND `key` NOT LIKE 'anuxeve-retired-dm:v1|%' AND `key` NOT LIKE 'mask-start:v1|%' AND `key` NOT LIKE 'known-mask-active:v1|%' AND `key` NOT LIKE 'section8-intent:v1|%' AND `key` NOT LIKE 'native-password-operation:v1|%'")
    suspend fun clearAll()
}

@Database(
    entities = [
        ConversationEntity::class,
        MessageEntity::class,
        OutboxEntity::class,
        AttachmentDraftEntity::class,
        DraftEntity::class,
        TopicEntity::class,
        SavedMessageEntity::class,
        CallLogCacheEntity::class,
        CallLogQueueEntity::class,
        StoryCacheEntity::class,
        Wave7CacheEntity::class,
        AttachmentConsumptionEntity::class,
        RecordingJournalEntity::class,
    ],
    version = 20,
    exportSchema = true,
)
abstract class PulseDatabase : RoomDatabase() {
    abstract fun conversationDao(): ConversationDao
    abstract fun messageDao(): MessageDao
    abstract fun outboxDao(): OutboxDao
    abstract fun attachmentDraftDao(): AttachmentDraftDao
    abstract fun attachmentConsumptionDao(): AttachmentConsumptionDao
    abstract fun recordingJournalDao(): RecordingJournalDao
    abstract fun draftDao(): DraftDao
    abstract fun topicDao(): TopicDao
    abstract fun savedDao(): SavedDao
    abstract fun callLogDao(): CallLogDao
    abstract fun storyDao(): StoryDao
    abstract fun wave7Dao(): Wave7Dao

    companion object {
        const val NAME = "pulse.db"

        /**
         * v3 → v4 (Wave 0): add the outbox + draft tables. Non-destructive -
         * every deployed v3 conversation/message row survives untouched.
         * DDL mirrors Room's generated schema exactly (see schemas/4.json).
         */
        val MIGRATION_3_4: Migration = object : Migration(3, 4) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `outbox` (`id` INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, " +
                        "`conversationId` TEXT NOT NULL, `clientId` TEXT NOT NULL, `content` TEXT NOT NULL, " +
                        "`kind` TEXT NOT NULL, `createdAt` TEXT NOT NULL, `attempts` INTEGER NOT NULL)",
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_outbox_conversationId` ON `outbox` (`conversationId`)")
                db.execSQL("CREATE UNIQUE INDEX IF NOT EXISTS `index_outbox_clientId` ON `outbox` (`clientId`)")
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `draft` (`conversationId` TEXT NOT NULL, `text` TEXT NOT NULL, " +
                        "`updatedAt` TEXT NOT NULL, PRIMARY KEY(`conversationId`))",
                )
            }
        }

        /**
         * v4 → v5 (Wave 1): message media columns + conversation membersJson.
         * All ADD COLUMNs - every v4 row survives; NOT NULL columns carry
         * defaults so old rows backfill (viewOnce=0, members='[]').
         * DDL mirrors Room's generated schema exactly (see schemas/5.json).
         */
        val MIGRATION_4_5: Migration = object : Migration(4, 5) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `imagePath` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `audioPath` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `filePath` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `fileName` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `fileSize` INTEGER")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `viewOnce` INTEGER NOT NULL DEFAULT 0")
                db.execSQL("ALTER TABLE `conversations` ADD COLUMN `membersJson` TEXT NOT NULL DEFAULT '[]'")
            }
        }

        /**
         * v5 → v6 (Wave 2): message depth columns (view-once burn stamp,
         * ASR transcript, poll/linkPreview JSON, topic filing) + the NEW
         * `topics` and `savedMessages` tables. All additive - every v5 row
         * survives; nullable columns need no defaults. DDL mirrors Room's
         * generated schema exactly (see schemas/6.json).
         */
        val MIGRATION_5_6: Migration = object : Migration(5, 6) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `viewedAt` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `transcript` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `transcribedAt` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `pollJson` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `linkPreviewJson` TEXT")
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `topicId` TEXT")
                db.execSQL(
                    // The historical v6 default (a legacy glyph) stays byte-exact
                    // via its unicode escape; R19-a MIGRATION_9_10 retires it at v10.
                    "CREATE TABLE IF NOT EXISTS `topics` (`id` TEXT NOT NULL, `conversationId` TEXT NOT NULL, " +
                        "`name` TEXT NOT NULL, `emoji` TEXT NOT NULL DEFAULT '\ud83d\udcec', `lastMessageAt` TEXT, " +
                        "`messageCount` INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(`id`))",
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_topics_conversationId` ON `topics` (`conversationId`)")
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `savedMessages` (`messageId` TEXT NOT NULL, `conversationId` TEXT NOT NULL, " +
                        "`savedAt` TEXT NOT NULL, PRIMARY KEY(`messageId`))",
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_savedMessages_conversationId` ON `savedMessages` (`conversationId`)")
            }
        }

        /**
         * v6 → v7 (Wave 3): call history cache + offline call-log queue.
         * Two NEW tables - every v6 row survives untouched. DDL mirrors
         * Room's generated schema exactly (see schemas/7.json) and matches
         * the iOS callLogCache/callLogQueue columns 1:1.
         */
        val MIGRATION_6_7: Migration = object : Migration(6, 7) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `callLogCache` (`id` TEXT NOT NULL, `conversationId` TEXT NOT NULL, " +
                        "`callerId` TEXT NOT NULL, `calleeId` TEXT NOT NULL, `kind` TEXT NOT NULL DEFAULT 'voice', " +
                        "`status` TEXT NOT NULL, `durationSec` INTEGER NOT NULL DEFAULT 0, `startedAt` TEXT NOT NULL, " +
                        "`outgoing` INTEGER NOT NULL DEFAULT 0, `peerId` TEXT NOT NULL DEFAULT '', " +
                        "`peerName` TEXT NOT NULL DEFAULT 'Unknown', `peerUsername` TEXT, `peerColor` TEXT, " +
                        "`peerAvatar` TEXT, PRIMARY KEY(`id`))",
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_callLogCache_startedAt` ON `callLogCache` (`startedAt`)")
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `callLogQueue` (`id` INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, " +
                        "`payloadJson` TEXT NOT NULL, `attempts` INTEGER NOT NULL DEFAULT 0, `createdAt` TEXT NOT NULL)",
                )
                db.execSQL("CREATE UNIQUE INDEX IF NOT EXISTS `index_callLogQueue_payloadJson` ON `callLogQueue` (`payloadJson`)")
            }
        }

        /**
         * v7 → v8 (Wave 4): add the stories snapshot cache (one JSON blob per
         * key mirroring the GET /api/stories DTO page). Additive CREATE - every
         * deployed row survives untouched.
         */
        val MIGRATION_7_8: Migration = object : Migration(7, 8) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `story_cache` (`key` TEXT NOT NULL PRIMARY KEY, " +
                        "`groupsJson` TEXT NOT NULL, `updatedAt` INTEGER NOT NULL)",
                )
            }
        }

        /**
         * v8 → v9 (Wave 7): add the collaboration & hub snapshot cache.
         * Non-destructive - every deployed v8 row survives untouched.
         */
        val MIGRATION_8_9: Migration = object : Migration(8, 9) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `wave7_cache` (`key` TEXT NOT NULL PRIMARY KEY, " +
                        "`json` TEXT NOT NULL, `updatedAt` INTEGER NOT NULL)",
                )
                // Wave 7 rich-object carriers (red packet / game / tournament) -
                // the raw payload JSON must survive offline restarts.
                db.execSQL("ALTER TABLE `messages` ADD COLUMN `payloadJson` TEXT")
            }
        }

        /** Index reverse quote dependencies; retire previously cached quotes
         * whose source/root is already known deleted, without deleting replies. */
        val MIGRATION_18_19: Migration = object : Migration(18, 19) {
            override fun migrate(db: SupportSQLiteDatabase) {
                val hasProjection = db.query("PRAGMA table_info(messages)").use { cursor ->
                    var found = false
                    while (cursor.moveToNext()) if (cursor.getString(1) == "expiresAtEpochMs") found = true
                    found
                }
                if (!hasProjection) db.execSQL("ALTER TABLE messages ADD COLUMN expiresAtEpochMs INTEGER")
                // Android 21 SQLite has no guaranteed JSON extension. Decode only
                // a bounded scalar batch, preserving malformed-expiry refusal.
                var position: String? = null
                while (true) {
                    val batch = db.query("SELECT id, payloadJson FROM messages WHERE (? IS NULL OR id > ?) ORDER BY id LIMIT 200",
                        arrayOf<Any?>(position, position)).use { cursor ->
                        buildList<Pair<String, String?>> {
                            while (cursor.moveToNext()) add(cursor.getString(0) to if (cursor.isNull(1)) null else cursor.getString(1))
                        }
                    }
                    if (batch.isEmpty()) break
                    batch.forEach { (id, payload) ->
                        val expiry = MessageEntity.expiryFromPayload(payload)
                        if (expiry != null) db.execSQL("UPDATE messages SET expiresAtEpochMs = ? WHERE id = ? AND (expiresAtEpochMs IS NULL OR expiresAtEpochMs > ?)", arrayOf<Any>(expiry, id, expiry))
                    }
                    position = batch.last().first
                }
                db.execSQL("CREATE INDEX IF NOT EXISTS index_messages_threadRootId_createdAt_id ON messages(threadRootId, createdAt, id)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_messages_conversationId_threadRootId_createdAt_id ON messages(conversationId, threadRootId, createdAt, id)")
            }
        }

        /** R42 - durable attachment-selection consumption receipts + the
         * active-recording journal. Both are additive tables: no existing
         * row moves, no backfill needed (pre-R42 selections simply have no
         * receipt; their files keep the existing prune grace contract). */
        val MIGRATION_19_20: Migration = object : Migration(19, 20) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("CREATE TABLE IF NOT EXISTS `attachment_consumption` (`selectionId` TEXT NOT NULL PRIMARY KEY, `conversationId` TEXT NOT NULL, `fileKey` TEXT NOT NULL, `outcome` TEXT NOT NULL, `consumedAt` INTEGER NOT NULL)")
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_attachment_consumption_fileKey` ON `attachment_consumption` (`fileKey`)")
                db.execSQL("CREATE TABLE IF NOT EXISTS `recording_journal` (`id` TEXT NOT NULL PRIMARY KEY, `conversationId` TEXT NOT NULL, `filePath` TEXT NOT NULL, `ownerKey` TEXT NOT NULL, `startedAt` INTEGER NOT NULL, `stoppedAt` INTEGER, `cancelledAt` INTEGER)")
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_recording_journal_conversationId` ON `recording_journal` (`conversationId`)")
            }
        }

        val MIGRATION_17_18: Migration = object : Migration(17, 18) {
            override fun migrate(db: SupportSQLiteDatabase) {
                val exists = db.query("PRAGMA table_info(topics)").use { cursor ->
                    var found = false
                    while (cursor.moveToNext()) if (cursor.getString(1) == "readStateJson") found = true
                    found
                }
                if (!exists) db.execSQL("ALTER TABLE topics ADD COLUMN readStateJson TEXT")
            }
        }

        val MIGRATION_16_17: Migration = object : Migration(16, 17) {
            override fun migrate(db: SupportSQLiteDatabase) {
                val exists = db.query("PRAGMA table_info(conversations)").use { cursor ->
                    var found = false
                    while (cursor.moveToNext()) if (cursor.getString(1) == "firstUnreadMessageId") found = true
                    found
                }
                if (!exists) db.execSQL("ALTER TABLE conversations ADD COLUMN firstUnreadMessageId TEXT")
                val topicExists = db.query("PRAGMA table_info(topics)").use { cursor ->
                    var found = false
                    while (cursor.moveToNext()) if (cursor.getString(1) == "unreadCount") found = true
                    found
                }
                if (!topicExists) db.execSQL("ALTER TABLE topics ADD COLUMN unreadCount INTEGER")
            }
        }

        val MIGRATION_15_16: Migration = object : Migration(15, 16) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("CREATE INDEX IF NOT EXISTS index_messages_replyToId ON messages(replyToId)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_messages_threadRootId ON messages(threadRootId)")
                db.execSQL("UPDATE messages SET replyToBody = '', replyToAuthor = 'Unavailable message', quoteBoundsJson = '{\"version\":1,\"deleted\":true}' WHERE replyToId IN (SELECT id FROM messages WHERE deletedAt IS NOT NULL) OR replyToId IN (SELECT child.id FROM messages child JOIN messages root ON root.id = child.threadRootId WHERE root.deletedAt IS NOT NULL OR root.threadRootId IS NOT NULL OR root.conversationId <> child.conversationId) OR EXISTS (SELECT 1 FROM messages source WHERE source.id = messages.replyToId AND source.conversationId <> messages.conversationId)")
            }
        }

        /** Old inbox projections did not retain anonymous/view-once provenance.
         * Retire only the derived preview; preserve unread, drafts and outbox. */
        val MIGRATION_14_15: Migration = object : Migration(14, 15) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("UPDATE conversations SET lastMessagePreview = NULL, lastMessageAuthorName = NULL, lastMessageKind = NULL, lastMessageMine = 0, lastMessageDeleted = 0, lastMessageIsReply = 0, lastMessageIsImage = 0, lastMessageIsAudio = 0, lastMessageIsFile = 0, lastMessageFileName = NULL")
            }
        }

        /** v13 → v14: no trust in legacy cached quote authors/content. Keep the
         * source id for navigation and keep all messages, drafts and queued sends. */
        val MIGRATION_13_14: Migration = object : Migration(13, 14) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE messages ADD COLUMN quoteBoundsJson TEXT")
                db.execSQL("UPDATE messages SET replyToBody = NULL, replyToAuthor = NULL WHERE replyToId IS NOT NULL")
            }
        }

        /** Old preview caches lack expiry provenance; retire only derived inbox data. */
        val MIGRATION_12_13: Migration = object : Migration(12, 13) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE conversations ADD COLUMN lastMessageExpiresAtEpochMs INTEGER")
                db.execSQL("ALTER TABLE conversations ADD COLUMN unreadExpirationsJson TEXT NOT NULL DEFAULT '[]'")
                db.execSQL("UPDATE conversations SET lastMessagePreview = NULL, lastMessageAuthorName = NULL, lastMessageKind = NULL, unreadCount = 0, lastMessageMine = 0, lastMessageDeleted = 0, lastMessageIsReply = 0, lastMessageIsImage = 0, lastMessageIsAudio = 0, lastMessageIsFile = 0, lastMessageFileName = NULL")
            }
        }

        /** v11 → v12: unsent attachment drafts and resumable upload bytes. */
        val MIGRATION_11_12: Migration = object : Migration(11, 12) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE outbox ADD COLUMN uploadKey TEXT")
                db.execSQL("CREATE TABLE IF NOT EXISTS attachment_draft (conversationId TEXT NOT NULL PRIMARY KEY, selectionId TEXT NOT NULL, fileKey TEXT NOT NULL, metadataJson TEXT NOT NULL, caption TEXT NOT NULL, viewOnce INTEGER NOT NULL, revision INTEGER NOT NULL)")
            }
        }

        /** v10 → v11: recoverable refusals and exact rich payloads; no row deletion. */
        val MIGRATION_10_11: Migration = object : Migration(10, 11) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE outbox ADD COLUMN failureReason TEXT")
                db.execSQL("ALTER TABLE outbox ADD COLUMN wirePayload TEXT")
                // Older rich entries defaulted kind to text despite the echo
                // carrying the real kind. Repair that retry envelope on upgrade.
                db.execSQL("UPDATE outbox SET kind = (SELECT LOWER(m.kind) FROM messages m WHERE m.id = 'local_' || outbox.clientId) " +
                    "WHERE kind = 'text' AND EXISTS (SELECT 1 FROM messages m WHERE m.id = 'local_' || outbox.clientId AND m.kind IN ('STICKER', 'LOCATION'))")
            }
        }

        /**
         * v9 → v10 (R19-a): the topic icon column retires emoji values for the
         * stable topic-id registry (TOPIC_ICON_IDS). Two things must happen:
         * the column DEFAULT moves from the legacy glyph to 'chat', and stored
         * legacy values backfill to the nearest id (UPDATE semantics). SQLite
         * cannot ALTER a column DEFAULT, so the table is rebuilt with the new
         * default and the backfill rides the INSERT..SELECT CASE in the same
         * pass. Non-destructive: every row, key and index survives 1:1.
         */
        val MIGRATION_9_10: Migration = object : Migration(9, 10) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `topics_new` (`id` TEXT NOT NULL, `conversationId` TEXT NOT NULL, " +
                        "`name` TEXT NOT NULL, `emoji` TEXT NOT NULL DEFAULT 'chat', `lastMessageAt` TEXT, " +
                        "`messageCount` INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(`id`))",
                )
                val validIds = TOPIC_ICON_IDS.joinToString(",") { "'$it'" }
                db.execSQL(
                    "INSERT INTO `topics_new` (`id`,`conversationId`,`name`,`emoji`,`lastMessageAt`,`messageCount`) " +
                        "SELECT `id`,`conversationId`,`name`," +
                        "CASE WHEN `emoji` IN ($validIds) THEN `emoji` ELSE 'chat' END," +
                        "`lastMessageAt`,`messageCount` FROM `topics`",
                )
                db.execSQL("DROP TABLE `topics`")
                db.execSQL("ALTER TABLE `topics_new` RENAME TO `topics`")
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_topics_conversationId` ON `topics` (`conversationId`)")
            }
        }
    }
}
