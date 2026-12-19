package app.pulse.data.repository

import app.pulse.domain.model.allowsOrdinaryRoomMotion
import app.pulse.protocol.validateSavedJournalRow
import app.pulse.protocol.validateSavedState
import app.pulse.domain.sync.withConversationExpiry
import app.pulse.domain.sync.canUseSavedLibrary
import app.pulse.domain.sync.withSavedMessageExpiry
import app.pulse.domain.sync.messageExpiryEpochMs
import kotlinx.coroutines.async
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.filter
import kotlinx.coroutines.flow.transformLatest
import app.pulse.domain.sync.withMessageExpiry
import app.pulse.domain.sync.withTopicUnreadExpiry

import app.pulse.protocol.objectPayloadText
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.flatMapLatest

import androidx.room.withTransaction
import app.pulse.data.local.PulseDatabase
import android.content.Context
import android.util.Log
import app.pulse.core.result.provesStoryUploadExpiry
import app.pulse.core.result.provesStoryPublicationUploadExpiry
import app.pulse.domain.model.StoryUploadExpired
import app.pulse.core.result.confirmedDeleteItemRefusal
import app.pulse.domain.repository.ClearOwnMessagesOutcome
import app.pulse.core.result.PulseResult
import app.pulse.core.time.PulseTime
import app.pulse.data.local.CallLogDao
import app.pulse.data.local.CallLogCacheEntity
import app.pulse.data.local.CallLogQueueEntity
import app.pulse.data.local.ConversationDao
import app.pulse.data.local.ConversationEntity
import app.pulse.data.local.DraftDao
import app.pulse.data.local.DraftEntity
import app.pulse.data.local.MessageDao
import app.pulse.data.local.MessageEntity
import app.pulse.data.local.OutboxDao
import app.pulse.data.local.OutboxEntity
import app.pulse.data.local.PulsePrefsLocalStore
import app.pulse.data.local.SavedDao
import app.pulse.data.local.SessionTokenStore
import app.pulse.data.local.StoryCacheEntity
import app.pulse.data.local.Wave7CacheEntity
import app.pulse.data.local.StoryDao
import app.pulse.data.local.SavedMessageEntity
import app.pulse.data.local.TopicDao
import app.pulse.data.local.TopicEntity
import app.pulse.data.local.toInfo
import app.pulse.data.remote.PulseApi
import app.pulse.data.remote.PulseSocketClient
import app.pulse.domain.model.BlockedAccount
import app.pulse.domain.model.Automation
import app.pulse.domain.model.CallKind
import app.pulse.domain.model.CallLogEntry
import app.pulse.domain.model.CallPeer
import app.pulse.domain.model.CallSignalOut
import app.pulse.domain.model.CallStatus
import app.pulse.domain.model.Channel
// R1-W2F - per-conversation themes (F-FX-05).
import app.pulse.domain.model.ConvTheme
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.ConversationMember
import app.pulse.domain.model.FlushReport
import app.pulse.domain.model.FolderSummary
import app.pulse.domain.model.GroupLeave
import app.pulse.domain.model.GroupCallMember
import app.pulse.domain.model.GroupCallProbe
import app.pulse.domain.model.GroupMeta
import app.pulse.domain.model.HandleCheck
import app.pulse.domain.model.InviteJoinOutcome
import app.pulse.domain.model.InvitePreview
import app.pulse.domain.model.Message
import app.pulse.domain.model.MessageHit
import app.pulse.domain.model.MentionItem
import app.pulse.domain.model.OutboxDeliveryException
import app.pulse.domain.model.OutboxEntry
import app.pulse.domain.model.OutboxFailureClass
import app.pulse.domain.model.ProfilePatch
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.model.QuickPhrase
import app.pulse.domain.model.Reaction
import app.pulse.domain.model.SavedItem
import app.pulse.domain.model.SafetyState
import app.pulse.domain.model.ScheduledItem
import app.pulse.domain.model.SendReceipt
import app.pulse.domain.model.StoryGroup
import app.pulse.domain.model.StoryItem
import app.pulse.domain.model.StoryUser
import app.pulse.domain.model.StoryViewer
import app.pulse.domain.model.StreakSnapshot
import app.pulse.domain.model.Topic
import app.pulse.domain.model.TranscribeOutcome
import app.pulse.domain.model.User
import app.pulse.domain.model.UserProfile
import app.pulse.domain.model.UserStats
import app.pulse.domain.model.Webhook
import app.pulse.domain.model.IntegrationPage
import app.pulse.domain.repository.PulseEvent
import app.pulse.domain.repository.PulseRepository
import app.pulse.domain.usecase.FlushOutboxUseCase
import app.pulse.protocol.ChatMessageDto
import app.pulse.protocol.PulseWave8Logic
import app.pulse.protocol.settingsFields
import app.pulse.protocol.selectSettingsFields
import app.pulse.protocol.WirePulsePrefs
import app.pulse.protocol.CallAnswerDto
import app.pulse.protocol.AiRecapDto
import app.pulse.protocol.CallCancelDto
import app.pulse.protocol.CallHangupDto
import app.pulse.protocol.CallIceDto
import app.pulse.protocol.CallLogCreatedDto
import app.pulse.protocol.CallLogItemDto
import app.pulse.protocol.CallOfferDto
import app.pulse.protocol.CallRejectDto
import app.pulse.protocol.ChannelDto
import app.pulse.protocol.CheckinResultDto
import app.pulse.protocol.CheckinWalletResultDto
import app.pulse.protocol.ConversationSummaryDto
import app.pulse.protocol.EventRsvpDto
import app.pulse.protocol.EventsPageDto
import app.pulse.protocol.AppCommunityDto
import app.pulse.protocol.AppInstallResultDto
import app.pulse.protocol.AppInstallStateDto
import app.pulse.protocol.AppInstallsBatchDto
import app.pulse.protocol.FolderDto
import app.pulse.protocol.GameDetailDto
import app.pulse.protocol.GameMatchCreateResultDto
import app.pulse.protocol.GamesPageDto
import app.pulse.protocol.GroupEventDto
import app.pulse.protocol.GroupCallAnswerDto
import app.pulse.protocol.GroupCallEvents
import app.pulse.protocol.GroupCallIceDto
import app.pulse.protocol.GroupCallMemberDto
import app.pulse.protocol.GroupCallOfferDto
import app.pulse.protocol.GroupCallRingPayload
import app.pulse.protocol.GroupCallStatePayload
import app.pulse.protocol.HubLogDto
import app.pulse.protocol.HubLogsPageDto
import app.pulse.protocol.HubTaskDto
import app.pulse.protocol.HubTasksPageDto
import app.pulse.protocol.KanbanCardDto
import app.pulse.protocol.KanbanPageDto
import app.pulse.protocol.LeaderboardPageDto
import app.pulse.protocol.MarketBuyResultDto
import app.pulse.protocol.MarketListingDto
import app.pulse.protocol.MarketPageDto
import app.pulse.protocol.ReminderItemDto
import app.pulse.protocol.ReminderResolveDto
import app.pulse.protocol.RemindersPageDto
import app.pulse.protocol.RedPacketCreateResultDto
import app.pulse.protocol.RedPacketDetailDto
import app.pulse.protocol.RedPacketGrabResultDto
import app.pulse.protocol.RsvpResultDto
import app.pulse.protocol.SwapPageDto
import app.pulse.protocol.SwapResultDto
import app.pulse.protocol.TournamentCreateResultDto
import app.pulse.protocol.TournamentJoinResultDto
import app.pulse.protocol.TournamentSummaryDto
import app.pulse.protocol.TournamentsPageDto
import app.pulse.protocol.TransferResultDto
import app.pulse.protocol.WalletPageDto
import app.pulse.protocol.WhiteboardClearResultDto
import app.pulse.protocol.WhiteboardPageDto
import app.pulse.protocol.WhiteboardPostResultDto
import app.pulse.protocol.WhiteboardStrokePostDto
import app.pulse.protocol.WhiteboardUndoResultDto
import app.pulse.protocol.FullUserDto
import app.pulse.protocol.PulseJson
import app.pulse.protocol.PulseVoiceUser
import app.pulse.protocol.SavedItemDto
import app.pulse.protocol.SpaceStatePayload
import app.pulse.protocol.StageEndedPayload
import app.pulse.protocol.StageStatePayload
import app.pulse.protocol.StoriesPageDto
import app.pulse.protocol.StoryItemDto
import app.pulse.protocol.ScheduledItemDto
import app.pulse.protocol.TopicDto
import app.pulse.protocol.UserDto
import app.pulse.protocol.VoiceChunkPayload
import app.pulse.protocol.VoicePttPayload
import app.pulse.protocol.VoiceRosterPayload
import app.pulse.protocol.VoiceTranscriptPayload
import app.pulse.protocol.VoiceTranscriptResultDto
import app.pulse.protocol.decodeLinkPreviewDto
import app.pulse.protocol.decodePollDto
import app.pulse.protocol.folderIconId
import app.pulse.protocol.topicIconId
import dagger.hilt.android.qualifiers.ApplicationContext
import java.io.File
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.coroutines.cancelChildren
import kotlinx.coroutines.CoroutineScope
import app.pulse.domain.model.threadDraftKey
import app.pulse.domain.model.isThreadDraftKey
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.flow.emitAll
import app.pulse.domain.sync.withSearchHitExpiry
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import kotlinx.serialization.json.intOrNull
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.longOrNull

/** Stories live exactly 24h - the same TTL the gateway stamps (route.ts STORY_TTL_MS). */
private const val STORY_TTL_MS: Long = 24L * 60 * 60 * 1000

/**
 * Section 9 item 2 - bounded pagination constants. The feed walks story rows
 * (server cap 60/page) and the owner sheet walks viewer rows (cap 100/page);
 * the walk caps keep a pathological feed honest instead of unbounded.
 */
private const val STORY_FEED_PAGE_LIMIT = 60
private const val STORY_FEED_PAGE_WALK_MAX = 12
private const val STORY_VIEWERS_PAGE_LIMIT = 100
private const val STORY_VIEWERS_WALK_MAX = 20

/**
 * Section 12 - the integration lists page on the server default (a legacy
 * first page = 100 rows) and the full-list walk caps at 20 page hops so a
 * pathological conversation cannot loop the cursor forever.
 */
private const val INTEGRATION_PAGE_LIMIT = 100
private const val INTEGRATION_PAGE_WALK_MAX = 20

/** Section 13 item 3 - automatic pending-settings retry policy (web prefs.ts
 * RETRY_BASE_MS/RETRY_MAX_MS parity): immediate first flush, doubling backoff
 * capped at 30s, and a stop after 5 consecutive failures - the intent stays
 * queued and the next repository start / reconnect re-arms the flush. */
private const val SETTINGS_RETRY_BASE_MS = 4_000L
private const val SETTINGS_RETRY_MAX_MS = 30_000L
private const val SETTINGS_RETRY_MAX_ATTEMPTS = 5

/**
 * REAL remote-first, Room-cached repository (N3 UI-era surface).
 * Reads flow from Room; refreshes pull the gateway and upsert; writes POST
 * and cache the returned row. The socket pump turns relay signals into
 * Room upserts + [PulseEvent]s so every screen is live without polling.
 */
class PulseRepositoryImpl constructor(
    private val api: PulseApi,
    private val database: PulseDatabase,
    private val conversationDao: ConversationDao,
    private val messageDao: MessageDao,
    private val outboxDao: OutboxDao,
    private val draftDao: DraftDao,
    private val topicDao: TopicDao,
    private val savedDao: SavedDao,
    private val callLogDao: CallLogDao,
    private val storyDao: StoryDao,
    private val wave7Dao: app.pulse.data.local.Wave7Dao,
    private val attachmentConsumptionDao: app.pulse.data.local.AttachmentConsumptionDao,
    private val recordingJournalDao: app.pulse.data.local.RecordingJournalDao,
    private val socket: PulseSocketClient,
    private val prefsLocalStore: PulsePrefsLocalStore,
    private val sessionTokenStore: SessionTokenStore,
    @ApplicationContext private val context: Context,
    private val reminderEffects: app.pulse.domain.notify.ReminderEffects = app.pulse.domain.notify.ReminderEffects.None,
    private val reminderOwner: app.pulse.domain.notify.ReminderOwner? = null,
) : PulseRepository {

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val deliveryMotion = MutableSharedFlow<app.pulse.domain.model.RoomMotionReceipt>(extraBufferCapacity=32)
    private fun markRoomDelivery(local:Message?,accepted:Message){
        if(local==null||!accepted.allowsOrdinaryRoomMotion()||local.authorId!=accepted.authorId||
            local.conversationId!=accepted.conversationId||local.topicId!=accepted.topicId)return
        val created=app.pulse.core.time.PulseTime.epochMs(local.createdAt)
        if(created<=0)return
        deliveryMotion.tryEmit(app.pulse.domain.model.RoomMotionReceipt(accepted.authorId,
            accepted.conversationId,accepted.topicId,accepted.id,created))
    }
    private val eventsBus = MutableSharedFlow<PulseEvent>(
        replay = 0, extraBufferCapacity = 128,
    )
    private val onlineIds = MutableStateFlow<Set<String>>(emptySet())
    private val readStateRevisions = app.pulse.domain.sync.ReadStateInvalidations()
    override fun observeReadStateRevision(conversationId: String): Flow<Long> = readStateRevisions.observe(conversationId)

    private fun noteReadStateChanged(room: String) = invalidateReadProjections(room)

    override fun invalidateReadProjections(conversationId: String) {
        if (viewerId == null || conversationId.isBlank()) return
        conversationSnapshots.invalidate(conversationId)
        inboxRefreshVersion.incrementAndGet() // retire GETs started before this invalidation
        readStateRevisions.settled(conversationId)
        scheduleConversationsRefresh()
        scope.launch { refreshTopics(conversationId) }
    }


    /**
     * Relay connection truth for the room offline banner. Seeded from the
     * configured-endpoint state (offline-first deployments ARE offline) and
     * corrected by every socket CONNECT/DISCONNECT/ERROR signal.
     */
    private val connectedFlow = MutableStateFlow(app.pulse.core.PulseEndpoints.isConfigured)

    /** Backoff so a dead network doesn't re-pay the timeout on every keystroke. */
    @Volatile private var offlineUntil: Long = 0L


    private val queueOwner = MutableStateFlow<String?>(null)

    @Volatile override var viewerId: String? = null
        private set

    private val conversationSnapshots = ConversationSnapshotFence()

    @Volatile private var attachmentSession = java.util.UUID.randomUUID().toString()
    @Volatile private var pumpStarted = false

    private val dispatchGate = app.pulse.domain.sync.MessageDispatchGate()
    private val outboxRetryJournal = OutboxRetryJournal(database, dispatchGate)

    /** Section 8 items 6/7/8/10: durable offline intents (block/report/folder/phrase). */
    private val section8Journal = app.pulse.data.repository.Section8IntentJournal(database)

    /** Section 12 items 2/4/6/7/8: durable integration intents (automation
     * create/delete, webhook create/rotate/delete). */
    private val section12Journal = app.pulse.data.repository.Section12IntegrationJournal(database)

    /** A permanent refusal can never succeed on retry; transport-class
     * failures (network/auth/rate/server) keep the row for the next flush. */
    private val PERMANENT_SECTION8_FAILURES = setOf(
        PulseResult.Failure.Kind.VALIDATION, PulseResult.Failure.Kind.NOT_FOUND,
        PulseResult.Failure.Kind.FORBIDDEN,
    )

    /** Restore-time flush: replay every pending section-8 intent with its
     * ORIGINAL identity; only a confirmed receipt removes the journal row. */
    private suspend fun flushSection8Intents() {
        val owner = viewerId ?: return
        val epoch = attachmentSession
        val publicationScope = pushRegistrationScope()?.takeIf { it.owner == owner && it.epoch == epoch }
        for (intent in section8Journal.pending(owner)) {
            if (viewerId != owner || attachmentSession != epoch) return
            if (intent.kind == "profile-patch") {
                val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch } ?: return
                val fields = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                if (intent.targetId != owner || (fields["_gateway"] as? JsonPrimitive)?.content != binding.account.gateway) continue
                val revision = (fields["_revision"] as? JsonPrimitive)?.content?.toLongOrNull() ?: continue
                val result = inSignedGateway(binding) { it.patchUser(owner, section8Journal.toProfilePatchBody(intent), revision) }
                requireSignedRoomRead(binding)
                if (result is PulseResult.Success || result is PulseResult.Failure && result.status in setOf(400, 409)) {
                    database.withTransaction {
                        requireSignedRoomRead(binding)
                        section8Journal.confirm(owner, intent.clientId)
                        requireSignedRoomRead(binding)
                    }
                    eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
                } else return
                continue
            }
            if (intent.kind in setOf("block", "unblock", "report")) {
                val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch } ?: return
                val body = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                val storedGateway = (body["_gateway"] as? JsonPrimitive)?.takeIf { it.isString }?.content
                // Older rows live in this account/gateway's own journal. New
                // rows also explicitly carry their original server identity.
                if (storedGateway != null && storedGateway != binding.account.gateway) continue
                val receipt = inSignedGateway(binding) { bound ->
                    val stamp = java.time.Instant.ofEpochMilli(intent.intentAtMs).toString()
                    when (intent.kind) {
                        "block" -> bound.blockUser(intent.targetId, owner, intent.clientId, stamp)
                        "unblock" -> bound.unblockUser(intent.targetId, owner, intent.clientId, stamp)
                        else -> {
                            val reason = (body["reason"] as? JsonPrimitive)?.content
                            val details = (body["details"] as? JsonPrimitive)?.content
                            if (reason.isNullOrBlank()) PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Invalid report intent")
                            else bound.reportUser(intent.targetId, owner, reason, details, intent.clientId)
                        }
                    }
                }
                requireSignedRoomRead(binding)
                when (receipt) {
                    is PulseResult.Success -> database.withTransaction {
                        requireSignedRoomRead(binding)
                        section8Journal.confirm(owner, intent.clientId)
                        requireSignedRoomRead(binding)
                    }
                    is PulseResult.Failure -> {
                        // A server refusal is not an ambiguous/malformed acknowledgment.
                        if (receipt.status !in setOf(400, 403, 404, 409, 422)) return
                        database.withTransaction {
                            requireSignedRoomRead(binding)
                            section8Journal.confirm(owner, intent.clientId)
                            requireSignedRoomRead(binding)
                        }
                    }
                }
                continue
            }
            val receipt = when (intent.kind) {
                "folder-create" -> {
                    val binding = captureSignedGateway() ?: continue
                    val body = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                    if (binding.account.owner != owner || binding.account.epoch != epoch ||
                        (body["_gateway"] as? JsonPrimitive)?.content != binding.account.gateway) continue
                    val name = (body["name"] as? JsonPrimitive)?.content ?: continue
                    val result = inSignedGateway(binding) {
                        it.createFolder(owner, name, (body["emoji"] as? JsonPrimitive)?.content.orEmpty(), intent.clientId)
                    }
                    if (!signedGatewayCurrent(binding)) return
                    if (result is PulseResult.Failure && result.status == 410 &&
                        result.code == "folder_creation_gone" && result.receiptClientId == intent.clientId) {
                        section8Journal.confirm(owner, intent.clientId)
                        continue
                    }
                    result
                }
                "phrase-create", "phrase-edit", "phrase-delete" -> {
                    val binding = captureSignedGateway() ?: continue
                    val body = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                    if (binding.account.owner != owner || binding.account.epoch != epoch ||
                        (body["_gateway"] as? JsonPrimitive)?.content != binding.account.gateway) continue
                    val expected = (body["revision"] as? JsonPrimitive)?.content?.toLongOrNull()
                    val words = (body["text"] as? JsonPrimitive)?.content.orEmpty()
                    val result = inSignedGateway(binding) {
                        when (intent.kind) {
                            "phrase-create" -> it.createPhrase(owner, words, intent.clientId)
                            "phrase-edit" -> it.editPhrase(owner, intent.targetId, words, expected, intent.clientId)
                            else -> it.deletePhrase(owner, intent.targetId, intent.clientId, expected)
                        }
                    }
                    if (!signedGatewayCurrent(binding)) return
                    if (result is PulseResult.Failure && result.status == 410 &&
                        result.code == "phrase_operation_gone" && result.receiptClientId == intent.clientId) {
                        section8Journal.confirm(owner, intent.clientId)
                        continue
                    }
                    result
                }
                // Section 9: durable story operations replay with the SAME
                // identity - publish (item 1/4), view mark (item 9) and the
                // delete tombstone (item 5). The server answers are idempotent
                // by identity (publish) or by (storyId, userId) (view).
                "story-publish" -> {
                    val scope = publicationScope ?: continue
                    val body = runCatching { PulseJson.parseToJsonElement(intent.payload) as? kotlinx.serialization.json.JsonObject }
                        .getOrNull() ?: continue
                    // An older publication without a proven destination must
                    // never send its caption or media path to the active server.
                    if ((body["_gateway"] as? kotlinx.serialization.json.JsonPrimitive)?.content != scope.gateway ||
                        pushRegistrationScope() != scope) continue
                    inBoundGateway(scope.gateway, { pushRegistrationScope() == scope }) { client ->
                        client.postStory(owner,
                            (body["caption"] as? kotlinx.serialization.json.JsonPrimitive)?.content,
                            (body["background"] as? kotlinx.serialization.json.JsonPrimitive)?.content,
                            (body["imagePath"] as? kotlinx.serialization.json.JsonPrimitive)?.content,
                            intent.clientId, (body["music"] as? kotlinx.serialization.json.JsonPrimitive)?.content ?: "none",
                            (body["videoPath"] as? kotlinx.serialization.json.JsonPrimitive)?.content,
                            (body["videoSticker"] as? kotlinx.serialization.json.JsonPrimitive)?.content ?: "none",
                            (body["videoFilter"] as? kotlinx.serialization.json.JsonPrimitive)?.content ?: "original",
                            body["audience"]?.let {
                                app.pulse.protocol.PulseJson.decodeFromJsonElement(app.pulse.protocol.StoryAudienceReview.serializer(), it)
                                    .also { stored -> check(stored.confirmed(owner)) }
                            })
                    }
                }
                "story-view", "story-delete" -> {
                    val scope = publicationScope ?: continue
                    val body = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                    if ((body["_gateway"] as? kotlinx.serialization.json.JsonPrimitive)?.content != scope.gateway ||
                        pushRegistrationScope() != scope) continue
                    if (intent.kind == "story-view") {
                        val stamp = body["expiresAtEpochMs"] as? JsonPrimitive ?: continue
                        val expires = stamp.takeUnless { it.isString }?.longOrNull ?: continue
                        if (expires <= System.currentTimeMillis()) {
                            section8Journal.confirm(owner, intent.clientId)
                            continue
                        }
                        if (expires - System.currentTimeMillis() > STORY_TTL_MS + 300_000L) continue
                        val policy = (body["receiptPolicy"] as? JsonPrimitive)?.takeIf { it.isString }?.content ?: continue
                        inBoundGateway(scope.gateway, { pushRegistrationScope() == scope }) {
                            if (expires <= System.currentTimeMillis()) {
                                PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Story expired.")
                            } else it.markStoryViewed(intent.targetId, owner, policy)
                        }
                    } else {
                        inBoundGateway(scope.gateway, { pushRegistrationScope() == scope }) {
                            it.deleteStory(intent.targetId, owner)
                        }
                    }
                }
                // Section 10: durable creation identities replay to the SAME
                // server row (events, tasks, kanban, reminders, packets).
                "event-create" -> {
                    val binding = captureSignedGateway() ?: continue
                    val body = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                    if (binding.account.owner != owner || binding.account.epoch != epoch ||
                        (body["_gateway"] as? JsonPrimitive)?.content != binding.account.gateway) continue
                    val title = (body["title"] as? JsonPrimitive)?.content ?: continue
                    val date = (body["startsAtIso"] as? JsonPrimitive)?.content ?: continue
                    val result = inSignedGateway(binding) {
                        it.createEvent(intent.targetId, owner, title, date,
                            (body["description"] as? JsonPrimitive)?.content, (body["location"] as? JsonPrimitive)?.content,
                            intent.clientId)
                    }
                    if (!signedGatewayCurrent(binding)) return
                    if (result is PulseResult.Failure && result.status == 410 &&
                        result.code == "calendar_creation_gone" && result.receiptClientId == intent.clientId) {
                        section8Journal.confirm(owner, intent.clientId)
                        continue
                    }
                    result
                }
                "task-create" -> {
                    val binding = captureSignedGateway() ?: continue
                    val body = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                    if (binding.account.owner != owner || binding.account.epoch != epoch ||
                        (body["_gateway"] as? JsonPrimitive)?.content != binding.account.gateway) continue
                    val title = (body["title"] as? JsonPrimitive)?.content ?: continue
                    if (!signedGatewayCurrent(binding)) return
                    wave7Dao.delete(personalTaskCacheKey(binding))
                    val result = inSignedGateway(binding) { it.createHubTask(owner, title,
                        (body["status"] as? JsonPrimitive)?.content, intent.clientId) }
                    if (!signedGatewayCurrent(binding)) return
                    if (result is PulseResult.Failure && result.status == 410 &&
                        result.code == "task_creation_gone" && result.receiptClientId == intent.clientId) {
                        section8Journal.confirm(owner, intent.clientId)
                        continue
                    }
                    result
                }
                "kanban-create" -> {
                    val binding = captureSignedGateway() ?: continue
                    val body = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                    if (binding.account.owner != owner || binding.account.epoch != epoch ||
                        (body["_gateway"] as? JsonPrimitive)?.content != binding.account.gateway) continue
                    val result = inSignedGateway(binding) {
                        it.createKanbanCard(intent.targetId, owner, (body["title"] as? JsonPrimitive)?.content,
                            (body["column"] as? JsonPrimitive)?.content, (body["assigneeId"] as? JsonPrimitive)?.content,
                            (body["messageId"] as? JsonPrimitive)?.content, intent.clientId)
                    }
                    if (!signedGatewayCurrent(binding)) return
                    if (result is PulseResult.Failure && result.status == 410 &&
                        result.code == "kanban_creation_gone" && result.receiptClientId == intent.clientId) {
                        section8Journal.confirm(owner, intent.clientId)
                        continue
                    }
                    result
                }
                "reminder-create" -> {
                    val binding = captureSignedGateway() ?: continue
                    val body = runCatching { PulseJson.parseToJsonElement(intent.payload).jsonObject }.getOrNull() ?: continue
                    if (binding.account.owner != owner || binding.account.epoch != epoch ||
                        (body["_gateway"] as? JsonPrimitive)?.content != binding.account.gateway) continue
                    val time = (body["remindAtIso"] as? JsonPrimitive)?.content ?: continue
                    val result = inSignedGateway(binding) {
                        it.createReminder(owner, intent.targetId, (body["messageId"] as? JsonPrimitive)?.content,
                            (body["note"] as? JsonPrimitive)?.content, time, intent.clientId)
                    }
                    if (!signedGatewayCurrent(binding)) return
                    if (result is PulseResult.Failure && result.status == 410 &&
                        result.code == "reminder_creation_gone" && result.receiptClientId == intent.clientId) {
                        section8Journal.confirm(owner, intent.clientId)
                        continue
                    }
                    result
                }
                "redpacket-create" -> api.createRedPacket(owner, intent.targetId,
                    (kotlinx.serialization.json.Json.parseToJsonElement(intent.payload).jsonObject["total"] as kotlinx.serialization.json.JsonPrimitive).content.toLong(),
                    (kotlinx.serialization.json.Json.parseToJsonElement(intent.payload).jsonObject["count"] as kotlinx.serialization.json.JsonPrimitive).content.toInt(),
                    (kotlinx.serialization.json.Json.parseToJsonElement(intent.payload).jsonObject["note"] as? kotlinx.serialization.json.JsonPrimitive)?.content,
                    intent.clientId)
                // Section 11: durable marketplace and app-connection identities
                // replay to the SAME server row (listing create, connect,
                // disconnect) - a late retry is an acknowledgement, never a
                // duplicate board row or a newer toggle.
                "market-create" -> {
                    val body = kotlinx.serialization.json.Json.parseToJsonElement(intent.payload).let { it as kotlinx.serialization.json.JsonObject }
                    api.createListing(owner,
                        (body["title"] as kotlinx.serialization.json.JsonPrimitive).content,
                        (body["description"] as? kotlinx.serialization.json.JsonPrimitive)?.content,
                        (body["price"] as kotlinx.serialization.json.JsonPrimitive).content.toLong(),
                        intent.clientId)
                }
                "app-connect" -> api.installApp(intent.targetId, owner, intent.clientId)
                "app-disconnect" -> api.uninstallApp(intent.targetId, owner, intent.clientId)
                // Section 13 item 9 - a journaled profile patch replays with the
                // SAME clientId: the server answers from its stored receipt
                // (replayed=true) or re-applies the identical instructions.
                else -> null
            }
            if (viewerId != owner || attachmentSession != epoch) return
            if (intent.kind.startsWith("story-") && pushRegistrationScope() != publicationScope) return
            when (receipt) {
                is PulseResult.Success -> {
                    if (intent.kind == "story-view") {
                        val view = receipt.value as? app.pulse.protocol.StoryViewAckDto ?: continue
                        val gateway = publicationScope?.gateway ?: continue
                        try { storySnapshots.viewed(storySnapshotKey(owner, gateway), intent.targetId, view.viewCount) }
                        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                        catch (_: Exception) { continue }
                    }
                    // A replayed delete is complete only after local purge.
                    if (intent.kind == "story-delete") {
                        val gateway = publicationScope?.gateway ?: continue
                        if (!purgeStorySnapshot(owner, gateway, intent.targetId)) continue
                    }
                    if (intent.kind.startsWith("story-") && pushRegistrationScope() != publicationScope) return
                    section8Journal.confirm(owner, intent.clientId)
                }
                is PulseResult.Failure -> if (intent.kind == "story-delete") {
                    // Neither a proxy refusal nor a missing/malformed acknowledgement authorizes a local purge.
                    continue
                } else if (intent.kind == "story-view") {
                    if (receipt.kind in setOf(PulseResult.Failure.Kind.NOT_FOUND, PulseResult.Failure.Kind.FORBIDDEN)) {
                        section8Journal.confirm(owner, intent.clientId)
                    }
                    // An unconfirmed acknowledgement is not a confirmed mark.
                    continue
                } else if (intent.kind == "story-publish" && receipt.code == "story_upload_expired") {
                    val body = kotlinx.serialization.json.Json.parseToJsonElement(intent.payload).jsonObject
                    val path = ((body["videoPath"] ?: body["imagePath"]) as? kotlinx.serialization.json.JsonPrimitive)?.content
                    if (receipt.provesStoryPublicationUploadExpiry(owner, intent.clientId, path)) {
                        section8Journal.confirm(owner, intent.clientId)
                    } else return
                } else if (receipt.kind in PERMANENT_SECTION8_FAILURES ||
                    // A profile patch refused with a 4xx verdict (durable-identity
                    // mismatch, taken handle, malformed field) can never succeed on
                    // replay - drop the intent honestly and let the profile feed
                    // refresh converge on server truth.
                    (intent.kind == "profile-patch" && receipt.status in setOf(400, 409)) ||
                    (intent.kind == "story-publish" && receipt.status in setOf(409, 410))) {
                    // A permanent refusal can never succeed; retire the row honestly.
                    section8Journal.confirm(owner, intent.clientId)
                    if (intent.kind == "profile-patch") eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
                } else return // transport-class failure: keep the row for the next flush
                null -> return // unknown intent kind: leave it for a newer binary
            }
        }
    }

    /** Section 12 restart flush: replay every pending integration intent with
     * its ORIGINAL clientId; only a confirmed receipt removes the journal row.
     * The body comes from the journal's builders so a replay can never drift
     * from the journaled request. */
    private suspend fun flushSection12Intents() {
        val owner = viewerId ?: return
        for (intent in section12Journal.pending(owner)) {
            val body = when (intent.kind) {
                "automation-create" -> section12Journal.toAutomationCreateBody(intent)
                "automation-delete" -> section12Journal.toAutomationDeleteBody(intent)
                "webhook-create" -> section12Journal.toWebhookCreateBody(intent)
                "webhook-delete" -> section12Journal.toWebhookDeleteBody(intent)
                "webhook-rotate" -> section12Journal.toWebhookRotateBody(intent)
                else -> return // unknown intent kind: leave it for a newer binary
            }
            val receipt = when (intent.kind) {
                "automation-create" -> api.createAutomation(intent.targetId,
                    body.textField("userId"), body.textField("trigger"), body.textField("reply"), intent.clientId)
                "automation-delete" -> api.deleteAutomation(intent.targetId, body.textField("userId"), intent.clientId)
                "webhook-create" -> api.createWebhook(intent.targetId, body.textField("name"), body.textField("requesterId"), intent.clientId)
                "webhook-delete" -> api.deleteWebhook(intent.targetId, body.textField("requesterId"), intent.clientId)
                else -> api.rotateWebhook(intent.targetId, body.textField("requesterId"), intent.clientId)
            }
            when (receipt) {
                is PulseResult.Success -> section12Journal.confirm(owner, intent.clientId)
                is PulseResult.Failure -> if (receipt.kind in PERMANENT_SECTION8_FAILURES) {
                    // A permanent refusal can never succeed; retire the row honestly.
                    section12Journal.confirm(owner, intent.clientId)
                } else return // transport-class failure: keep the row for the next flush
            }
        }
    }

    private fun JsonObject.textField(name: String): String = (this[name] as JsonPrimitive).content
    private var selfHealJob: Job? = null
    @Volatile private var goLiveMode=false
    private val directCallReady=MutableStateFlow(false)
    @Volatile private var directCallBinding: SignedGatewayBinding? = null
    private data class LocalDirectCallLease(val epoch: String, val callId: String, val ownsMedia: Boolean, val freshUntil: Long)
    @Volatile private var localDirectCallLease: LocalDirectCallLease? = null
    private val localDirectCallId = Regex("[A-Za-z0-9_-]{16,64}")

    @Synchronized
    override fun updateLocalDirectCallLease(owner: String, callId: String?, ownsMedia: Boolean) {
        if (viewerId != owner || !goLiveMode) return
        localDirectCallLease = callId?.takeIf(localDirectCallId::matches)?.let {
            LocalDirectCallLease(attachmentSession, it, ownsMedia, android.os.SystemClock.elapsedRealtime() + 4_000L)
        }
    }
    private val groupCallReady=MutableStateFlow(false)
    @Volatile private var goGroupCallTransport: GoGroupCallTransport? = null
    @Volatile private var goCallIceJson:String?=null
    private val goCallSendMutex=Mutex()
    private val observedLiveRooms=java.util.concurrent.ConcurrentHashMap<String,Int>()
    private fun <T> trackLiveRoom(room:String,source:Flow<T>):Flow<T> = kotlinx.coroutines.flow.flow{
        val epoch=attachmentSession
        observedLiveRooms.compute(room){_,n->(n?:0)+1}
        try{emitAll(source)}finally{
            if(attachmentSession==epoch)observedLiveRooms.computeIfPresent(room){_,n->if(n<=1)null else n-1}
        }
    }
    private fun foregroundProcess():Boolean{
        val info=android.app.ActivityManager.RunningAppProcessInfo()
        android.app.ActivityManager.getMyMemoryState(info)
        return info.importance==android.app.ActivityManager.RunningAppProcessInfo.IMPORTANCE_FOREGROUND
    }
    @Volatile private var goRoomRelay: GoRoomRelay? = null
    private val roomRelayHealth = MutableStateFlow<Boolean?>(null)

    private suspend fun runNativeTransport(owner:String,epoch:String){
        val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch } ?: return
        fun current() = signedGatewayCurrent(binding)
        var legacySelected = false
        var discoveryDelay = 1_000L
        while(current()){
            val go = when (val probe = inSignedGateway(binding) { PulseResult.Success(it.anuxeveGoBackend()) }) {
                is PulseResult.Success -> probe.value
                is PulseResult.Failure -> null
            }
            if(!current())return
            if(go==true){
                synchronized(this@PulseRepositoryImpl){
                    if(!current())return
                    goLiveMode=true;socket.disconnect();connectedFlow.value=false;onlineIds.value=emptySet()
                    directCallReady.value=false;groupCallReady.value=false
                }
                break
            }
            if (go == false && (!legacySelected || !socket.isJoined)) {
                synchronized(this@PulseRepositoryImpl) {
                    if (!current()) return
                    socket.connect(owner, binding.account.gateway) {
                        // This also runs on the relay's callback queue, which
                        // can race the account graph retiring its API client.
                        try {
                            binding.credential.takeIf { !goLiveMode && current() }
                        } catch (_: kotlinx.coroutines.CancellationException) {
                            null
                        }
                    }
                    legacySelected = true
                }
            }
            // A confirmed legacy gateway stays usable during brief probe failures,
            // and can move to Go without requiring the user to sign out.
            if (legacySelected && socket.isJoined) {
                delay(500)
                kotlinx.coroutines.withTimeoutOrNull(29_500L) { connectedFlow.first { !it } }
            } else {
                delay((if (legacySelected) 8_000L else discoveryDelay) + kotlin.random.Random.nextLong(250))
            }
            discoveryDelay = (discoveryDelay * 2).coerceAtMost(20_000L)
        }
        if(!current()||!goLiveMode)return
        scope.launch { runGoCallTransport(owner,epoch) }
        scope.launch {
            inSignedGateway(binding) { client ->
                val relay = GoRoomRelay(client, owner, current = { current() && goLiveMode },
                    available = { foregroundProcess() },
                    readiness = { connected -> if (current()) roomRelayHealth.value = connected },
                    deliver = { event -> if (current() && foregroundProcess()) eventsBus.emit(event) })
                synchronized(this@PulseRepositoryImpl) {
                    if (current() && goLiveMode) goRoomRelay = relay
                }
                try { relay.run() }
                finally {
                    synchronized(this@PulseRepositoryImpl) {
                        if (goRoomRelay === relay) {
                            goRoomRelay = null
                            roomRelayHealth.value = false
                        }
                    }
                }
                PulseResult.Success(Unit)
            }
        }
        scope.launch {
            inSignedGateway(binding) { client ->
                fun groupSessionCurrent() = current() && goLiveMode
                val bridge = GoGroupCallTransport(client, owner,
                    current = ::groupSessionCurrent,
                    available = { foregroundProcess() && goCallIceJson != null },
                    ready = { value -> if (groupSessionCurrent()) groupCallReady.value = value },
                    deliver = { signal -> if (groupSessionCurrent()) eventsBus.emit(PulseEvent.GroupCallSignal(signal)) })
                synchronized(this@PulseRepositoryImpl) {
                    if (groupSessionCurrent()) goGroupCallTransport = bridge
                }
                try { bridge.run() }
                finally {
                    synchronized(this@PulseRepositoryImpl) {
                        if (goGroupCallTransport === bridge) {
                            goGroupCallTransport = null
                            groupCallReady.value = false
                        }
                    }
                }
                PulseResult.Success(Unit)
            }
        }
        var fingerprint:String?=null
        var nextFull=0L
        var nextHintRepair=0L
        var repairPending = true
        var repair: kotlinx.coroutines.Deferred<Long>? = null
        var lastRepairRoom: String? = null
        var nextHeartbeat=0L
        var activityRevision=0L
        var publishedProfileAudio=false
        var failures=0
        var oldTypers=emptyList<app.pulse.protocol.AnuxeveLiveTyper>()
        val hints = kotlinx.coroutines.channels.Channel<Unit>(kotlinx.coroutines.channels.Channel.CONFLATED)
        val worker = CoroutineScope(kotlinx.coroutines.currentCoroutineContext())
        var stream: Job? = null
        var reconnectFlush: Job? = null
        var heartbeat: kotlinx.coroutines.Deferred<Pair<Boolean, PulseResult<Long>>>? = null
        var heartbeatFailures = 0
        try {
            while(current()){
                if(!foregroundProcess()){
                    stream?.cancel()
                    stream = null
                    hints.tryReceive()
                    repair?.cancel()
                    if (repair?.isCompleted == true) repair = null
                    repairPending = true
                    nextFull = 0L
                    nextHintRepair = 0L
                    heartbeat?.cancel()
                    heartbeat = null
                    nextHeartbeat=0L;publishedProfileAudio=false;activityRevision=0L;heartbeatFailures=0
                    connectedFlow.value=false;onlineIds.value=emptySet()
                    oldTypers.forEach{eventsBus.tryEmit(PulseEvent.Typing(it.roomId,it.userId,it.name,false))}
                    oldTypers=emptyList();fingerprint=null
                    delay(3_000);continue
                }
                if (stream?.isActive != true) {
                    stream = worker.launch {
                        var reconnectDelay = 1_000L
                        while (current() && foregroundProcess()) {
                            val started = android.os.SystemClock.elapsedRealtime()
                            val result = inSignedGateway(binding) { bound ->
                                PulseResult.Success(bound.anuxeveRefreshStream(owner) {
                                    if (current() && foregroundProcess()) {
                                        retireProfileAudience()
                                        hints.trySend(Unit)
                                    }
                                })
                            }
                            val confirmed = result is PulseResult.Success && result.value
                            if (!current() || !foregroundProcess()) break
                            val held = android.os.SystemClock.elapsedRealtime() - started
                            val stable = confirmed && held >= 12_000L
                            if (stable) reconnectDelay = 1_000L
                            delay(reconnectDelay + kotlin.random.Random.nextLong(250L, 750L))
                            if (!stable) reconnectDelay = (reconnectDelay * 2).coerceAtMost(30_000L)
                        }
                    }
                }
                val liveRequestedAt = android.os.SystemClock.elapsedRealtime()
                val result = inSignedGateway(binding) { it.anuxeveLive(owner) }
                if(!current())return
                if(!foregroundProcess())continue
                if(result is PulseResult.Failure){
                    connectedFlow.value=false;onlineIds.value=emptySet();fingerprint=null
                    oldTypers.forEach{eventsBus.tryEmit(PulseEvent.Typing(it.roomId,it.userId,it.name,false))}
                    oldTypers=emptyList()
                    // Only the fresh signed session route can retire the token.
                    // A bare live-read refusal remains a reconnectable outage.
                    if (!current()) return
                    failures=(failures+1).coerceAtMost(5)
                    delay(maxOf((1_000L shl failures).coerceAtMost(30_000L),(result.retryAfter?:0).toLong()*1000));continue
                }
                val snapshot=when(result){is PulseResult.Success->result.value;is PulseResult.Failure->continue}
                val reconnected=!connectedFlow.value
                connectedFlow.value=true;onlineIds.value=snapshot.onlineIds.toSet();failures=0
                val now=android.os.SystemClock.elapsedRealtime()
                val profileAudio=app.pulse.core.audio.AudioOwnership.shared.isProfileAudioPlaying(epoch)
                if (!app.pulse.core.presence.AnuxeveForegroundActivity.canRenewPresence(profileAudio)) {
                    // Presence expires independently of chat readiness.
                    heartbeat?.cancel()
                    heartbeat = null
                    if (heartbeatFailures == 0) nextHeartbeat = 0L
                    publishedProfileAudio = false
                    activityRevision = 0L
                } else {
                    val completed = heartbeat?.takeIf { it.isCompleted }
                    if (completed != null) {
                        heartbeat = null
                        val (audioSent, outcome) = completed.await()
                        if (!current()) return
                        if (!foregroundProcess()) continue
                        when (outcome) {
                            is PulseResult.Success -> {
                                val newConsent = outcome.value > 0L && outcome.value != activityRevision
                                activityRevision = outcome.value
                                nextHeartbeat = now + (if (newConsent) 2_000L else 15_000L)
                                publishedProfileAudio = audioSent
                                heartbeatFailures = 0
                            }
                            is PulseResult.Failure -> {
                                heartbeatFailures = (heartbeatFailures + 1).coerceAtMost(6)
                                val backoff = (1_000L shl heartbeatFailures).coerceAtMost(60_000L)
                                nextHeartbeat = now + maxOf(backoff, (outcome.retryAfter ?: 0).toLong() * 1_000L)
                            }
                        }
                    }
                    if (heartbeat == null && (now >= nextHeartbeat ||
                        (heartbeatFailures == 0 && profileAudio != publishedProfileAudio))) {
                        val reviewedRevision = activityRevision
                        heartbeat = worker.async {
                            profileAudio to inSignedGateway(binding) {
                                it.anuxevePresence(owner, profileAudio, reviewedRevision)
                            }
                        }
                    }
                }
                if(!current())return
                val shownAt = android.os.SystemClock.elapsedRealtime()
                val liveTypers = snapshot.typers.mapNotNull { typer ->
                    val deadline = liveRequestedAt + (typer.visibleForMillis ?: 1_500)
                    if (deadline > shownAt) typer to deadline else null
                }
                val liveKeys = liveTypers.map { (it, _) -> it.roomId to it.userId }.toSet()
                oldTypers.filter { (it.roomId to it.userId) !in liveKeys }.forEach {
                    eventsBus.tryEmit(PulseEvent.Typing(it.roomId, it.userId, it.name, false))
                }
                for ((typer, deadline) in liveTypers) {
                    eventsBus.tryEmit(PulseEvent.Typing(typer.roomId, typer.userId, typer.name, true, deadline))
                }
                oldTypers = liveTypers.map { it.first }
                if (reconnected) {
                    readStateRevisions.reconnected()
                    scheduleSettingsRetry()
                    // A read outage must not strand sends after an authenticated
                    // reconnect. The existing dispatch gate still serializes them.
                    if (reconnectFlush?.isActive != true) reconnectFlush = worker.launch {
                        try {
                            if (current()) flushOutbox()
                        } catch (cancelled: kotlinx.coroutines.CancellationException) {
                            throw cancelled
                        } catch (failure: Exception) {
                            if (current()) scheduleSelfHeal()
                            Log.w(TAG, "Reconnect outbox deferred", failure)
                        }
                    }
                }
                if (reconnected || snapshot.fingerprint != fingerprint) repairPending = true
                fingerprint = snapshot.fingerprint
                val completedRepair = repair?.takeIf { it.isCompleted }
                if (completedRepair != null) {
                    repair = null
                    if (!completedRepair.isCancelled) {
                        val retryIn = completedRepair.await()
                        val settledAt = android.os.SystemClock.elapsedRealtime()
                        nextFull = settledAt + retryIn
                        nextHintRepair = settledAt + minOf(retryIn, 10_000L)
                    } else {
                        repairPending = true
                    }
                }
                if (repair == null && (now >= nextFull || (repairPending && now >= nextHintRepair))) {
                    val invalidateInbox = repairPending
                    repairPending = false
                    val ordered = observedLiveRooms.keys.toList().sorted()
                    val start = lastRepairRoom?.let { after -> ordered.indexOfFirst { it > after } }
                        ?.takeIf { it >= 0 } ?: 0
                    val batch = ordered.drop(start).take(12)
                    val moreRooms = start + batch.size < ordered.size
                    lastRepairRoom = if (moreRooms) batch.lastOrNull() else null
                    repair = worker.async {
                        fun eligible() = current() && foregroundProcess()
                        suspend fun requireRepair() {
                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                            if (!eligible()) throw kotlinx.coroutines.CancellationException("Foreground repair ended")
                        }
                        try {
                            requireRepair()
                            // Invalidate at the repair boundary, not for every
                            // live signal while this signed inbox read is running.
                            if (invalidateInbox) inboxRefreshVersion.incrementAndGet()
                            val moreRetirements = reconcileDmReceiptPage(owner, epoch, binding, ::eligible)
                            requireRepair()
                            val inbox = refreshBoundConversations(binding, ::eligible)
                            var roomsOK = true
                            var moreMessages = false
                            for (room in batch) {
                                requireRepair()
                                if ((observedLiveRooms[room] ?: 0) > 0 && !dmRetired(room)) {
                                    if (refreshMessagesWindow(room, limit = 200, pageBudget = 2,
                                            onContinuation = { moreMessages = true },
                                            allowed = ::eligible).isFailure) {
                                        roomsOK = false
                                    }
                                    requireRepair()
                                    if ((observedLiveRooms[room] ?: 0) > 0 && room.startsWith("g_") && !dmRetired(room) &&
                                        refreshBoundTopics(room, binding, ::eligible).isFailure) roomsOK = false
                                }
                            }
                            requireRepair()
                            fetchSettings(::eligible)
                            requireRepair()
                            eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
                            when {
                                !roomsOK || inbox.isFailure -> 5_000L
                                moreRetirements || moreMessages || moreRooms -> 2_000L
                                else -> 30_000L
                            }
                        } catch (cancelled: kotlinx.coroutines.CancellationException) {
                            throw cancelled
                        } catch (error: Exception) {
                            Log.w(TAG, "Go reconciliation deferred", error)
                            5_000L
                        }
                    }
                }
                // Preserve the periodic presence/typing read and cap wakeups
                // from bursty invalidations. A lost hint only delays the next read.
                delay(500)
                if (kotlinx.coroutines.withTimeoutOrNull(1_500) { hints.receive() } != null) repairPending = true
            }
        } finally {
            stream?.cancel()
            reconnectFlush?.cancel()
            heartbeat?.cancel()
            repair?.cancel()
            hints.cancel()
            if (current() || (viewerId == owner && attachmentSession == epoch && sessionTokenStore.invalidated.value)) {
                connectedFlow.value = false
                onlineIds.value = emptySet()
                oldTypers.forEach { eventsBus.tryEmit(PulseEvent.Typing(it.roomId, it.userId, it.name, false)) }
            }
        }
    }

    private suspend fun runGoCallTransport(owner:String,epoch:String){
        val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch } ?: return
        fun current() = signedGatewayCurrent(binding) && goLiveMode
        var cursor=0L
        var active=emptyMap<String,app.pulse.protocol.AnuxeveNativeCallPayload>()
        val retired=mutableSetOf<String>()
        var nextConfig=0L
        var failures=0
        var lastFeedAt = -1L
        fun toleratesInterruption(failure: PulseResult.Failure): Boolean {
            val status = failure.status
            return directCallReady.value && active.isNotEmpty() && lastFeedAt >= 0L &&
                android.os.SystemClock.elapsedRealtime() - lastFeedAt < 8_000L &&
                (failure.kind == PulseResult.Failure.Kind.NETWORK || status == 401 || status == 429 ||
                    (status != null && status >= 500))
        }
        suspend fun deliver(event:String,p:app.pulse.protocol.AnuxeveNativeCallPayload){
            requireSignedRoomRead(binding)
            if (!goLiveMode) throw kotlinx.coroutines.CancellationException("Call signaling retired")
            eventsBus.emit(PulseEvent.CallSignal(app.pulse.domain.model.CallSignalData(
                event=event,callId=p.callId,conversationId=p.conversationId,from=p.from,to=p.to,
                kind=CallKind.of(p.kind),sdp=p.sdp,candidate=p.candidate,sdpMid=p.sdpMid,
                sdpMLineIndex=p.sdpMLineIndex,reason=p.reason,durationSec=p.durationSec,
                callerName=p.callerName,callerColor=p.callerColor,callerAvatar=p.callerAvatar)))
        }
        fun loseTransport(){
            directCallBinding = null
            directCallReady.value=false
            retired.addAll(active.keys);active=emptyMap()
        }
        try{
            while(current()){
                if(!foregroundProcess()){
                    loseTransport();goCallIceJson=null;nextConfig=0L
                    delay(2_000);continue
                }
                val now=android.os.SystemClock.elapsedRealtime()
                if(now>=nextConfig){
                    when(val config=inSignedGateway(binding) { it.anuxeveCallConfig(owner) }){
                        is PulseResult.Success -> {
                            if(!current())return
                            if (!foregroundProcess()) continue
                            goCallIceJson=config.value
                            nextConfig=now+if(config.value==null)60_000L else 1_800_000L
                            if(config.value==null)loseTransport()
                        }
                        is PulseResult.Failure -> {
                            if(!current())return
                            if (toleratesInterruption(config)) {
                                nextConfig = now + maxOf(1_000L, (config.retryAfter ?: 0).toLong() * 1000)
                                continue
                            }
                            loseTransport();goCallIceJson=null;nextConfig=0L
                            // A verified retirement invalidates current(); an
                            // unconfirmed 401 only makes signaling unavailable.
                            if (!current()) return
                            delay(maxOf(5_000L,(config.retryAfter?:0).toLong()*1000));continue
                        }
                    }
                }
                if(goCallIceJson==null){delay(5_000);continue}
                val retained = localDirectCallLease?.takeIf { it.epoch == epoch && it.ownsMedia &&
                    android.os.SystemClock.elapsedRealtime() < it.freshUntil }?.callId
                when(val response=inSignedGateway(binding) { it.anuxeveCallFeed(owner, cursor, retained) }){
                    is PulseResult.Success -> {
                        if(!current())return
                        if (!foregroundProcess()) continue
                        val page=response.value
                        lastFeedAt = android.os.SystemClock.elapsedRealtime()
                        directCallBinding = binding
                        directCallReady.value=true;failures=0
                        val complete = page.activeComplete ?: (page.active.size < 10)
                        val latest = (if (complete) emptyMap() else active) + page.active.associateBy { it.callId }
                        val terminalEvents = setOf("call:reject", "call:cancel", "call:hangup")
                        val terminal = page.signals.filter { it.event in terminalEvents }.map { it.payload.callId }.toSet()
                        for (signal in page.signals) {
                            if (!current() || !foregroundProcess()) break
                            val id = signal.payload.callId
                            if (signal.event in terminalEvents) {
                                if (retired.add(id)) deliver(signal.event, signal.payload)
                            } else if (id !in retired && id !in terminal && (!complete || id in latest)) {
                                deliver(signal.event, signal.payload)
                            }
                            cursor = signal.seq
                        }
                        if (!current()) return
                        if (!foregroundProcess()) continue
                        for((id,p) in active){
                            if(id !in latest && id !in terminal && id !in retired){
                                deliver("call:cancel",p.copy(reason="offline"));deliver("call:hangup",p)
                                retired.add(id)
                            }
                        }
                        if(active.keys!=latest.keys || terminal.isNotEmpty())refreshCallLog()
                        active = latest - terminal
                        if(retired.size>2048){retired.retainAll(latest.keys)}
                        delay(if(page.signals.size==100)100L else if(latest.isNotEmpty())750L else 2_000L)
                    }
                    is PulseResult.Failure -> {
                        if(!current())return
                        val retry = maxOf((1_000L shl (failures + 1).coerceAtMost(5)).coerceAtMost(30_000L),
                            (response.retryAfter ?: 0).toLong() * 1000)
                        if (!toleratesInterruption(response) || failures > 0 ||
                            android.os.SystemClock.elapsedRealtime() - lastFeedAt + retry >= 8_000L) loseTransport()
                        if (!current()) return
                        failures=(failures+1).coerceAtMost(5)
                        delay(retry)
                    }
                }
            }
        }finally{
            if (directCallBinding === binding) directCallBinding = null
            if(attachmentSession==epoch){directCallReady.value=false;goCallIceJson=null}
        }
    }

    @Synchronized
    override fun stop() {
        attachmentSession = java.util.UUID.randomUUID().toString()
        viewerId = null
        queueOwner.value = null
        messageCacheChanges.value = messageEventClock.incrementAndGet()
        conversationSnapshots.clear()
        readStateRevisions.clear()
        socket.disconnect()
        goLiveMode=false;goGroupCallTransport=null;observedLiveRooms.clear();nativeTypingLanes.clear()
        goRoomRelay=null;roomRelayHealth.value=null
        localDirectCallLease = null
        directCallBinding=null;directCallReady.value=false;groupCallReady.value=false;goCallIceJson=null
        synchronized(foregroundInboxFlightLock) {
            foregroundInboxFlight?.read?.cancel()
            foregroundInboxFlight = null
        }
        scope.coroutineContext.cancelChildren()
        pumpStarted = false
        selfHealJob = null
        savedScanAfter = ""
        onlineIds.value = emptySet()
        connectedFlow.value = false
    }

    @Synchronized
    override fun start(userId: String) {
        // The relay owns reconnects. Repeated UI/worker bootstrap calls must
        // not create a second set of reconciliation and outbox loops.
        if (viewerId == userId) return
        stop()
        viewerId = userId
        queueOwner.value = userId
        val startupEpoch = attachmentSession
        scope.launch {
            // One ordering barrier, shared by UI and cold-process workers.
            sessionTokenStore.load()
            synchronized(this@PulseRepositoryImpl) {
                if (viewerId != userId || attachmentSession != startupEpoch ||
                    sessionTokenStore.invalidated.value) return@launch
                startPump()
            }
            launch { runNativeTransport(userId,startupEpoch) }
            launch {
                if (reminderOwner != null) runCatching {
                    val references = database.withTransaction {
                        requireAttachmentSession(startupEpoch)
                        pruneThreadAttachmentRows()
                        attachmentConsumptionDao.pruneThreadReceipts(System.currentTimeMillis() - 7L * 24 * 60 * 60 * 1000)
                        database.attachmentDraftDao().references().toSet()
                    }
                    withContext(Dispatchers.IO) { attachmentFiles().prune(references) }
                }.onFailure { Log.w(TAG, "Attachment cleanup deferred", it) }
            }
            // R42 - interrupted-recording reconstruction: journal rows from an
            // abrupt process death are staged back into their room (gracefully
            // stopped takes) or dropped honestly (unfinalized containers).
            launch {
                if (reminderOwner != null) runCatching { sweepRecordingJournal() }
                    .onFailure { Log.w(TAG, "Recording recovery deferred", it) }
                // R44 - retained download copies obey the 24h/tombstone policy.
                runCatching { sweepDownloadCopies() }
                    .onFailure { Log.w(TAG, "Download copy sweep deferred", it) }
                // Section-5 "Copies outside message storage": exported chat
                // files are retained plain-text copies with a 24h TTL.
                runCatching { sweepExportCopies() }
                    .onFailure { Log.w(TAG, "Export copy sweep deferred", it) }
            }
            val cleanupEpoch = attachmentSession
            launch {
                try {
                    removeGeneratedDemoCache(userId, cleanupEpoch)
                } catch (cancelled: kotlinx.coroutines.CancellationException) {
                    throw cancelled
                } catch (error: Exception) {
                    Log.w(TAG, "Old demo cache cleanup deferred", error)
                }
            }
            launch {
                runCatching { fetchSettings() }
                    .onFailure { Log.w(TAG, "settings snapshot deferred", it) }
                // Section 13 item 3 - intents queued before the last process
                // death replay right after the startup snapshot lands.
                scheduleSettingsRetry()
            }
            launch { refreshConversations() }
            val savedEpoch = attachmentSession
            launch {
                while (viewerId == userId && attachmentSession == savedEpoch) {
                    runCatching { flushSavedIntents(); synchronizeSavedCache(userId, savedEpoch) }
                    kotlinx.coroutines.delay(15_000)
                }
            }
            launch {
                while (viewerId == userId && attachmentSession == savedEpoch) {
                    flushComposerIntents()
                    kotlinx.coroutines.delay(15_000)
                }
            }
            // R44 section-5 "Unknown offline revocation" + "Privacy propagation
            // delay": a missed socket event (offline gap, relay restart) leaves
            // deletions/tombstones undiscovered until a room is re-opened. This
            // bounded round-robin revalidates ONE cached room per 60s beat, so
            // every cached room converges within N minutes without a per-room
            // poller storm. The existing syncFrom window re-checks edits AND
            // tombstones across the whole cached range (not just new rows).
            launch {
                var cursor = 0
                while (viewerId == userId && attachmentSession == savedEpoch) {
                    reconcileDmReceiptPage(userId, savedEpoch)
                    // Section-5 "Old Android expiry loss": rooms still holding a
                    // malformed-deadline row are visited FIRST so the next
                    // authoritative fetch rebuilds the poisoned value instead
                    // of the row staying invisible until its natural turn.
                    val rooms = (messageDao.roomsWithMalformedExpiry() + messageDao.conversationsWithServerRows())
                        .distinct().filterNot(app.pulse.domain.model.PulseDemo::isDemoConversation)
                    if (rooms.isNotEmpty()) {
                        val room = rooms[cursor % rooms.size]
                        cursor = (cursor + 1) % rooms.size
                        try {
                            refreshMessagesWindow(room, limit = 200, pageBudget = 6)
                                .getOrThrow()
                        } catch (e: kotlinx.coroutines.CancellationException) {
                            throw e
                        } catch (e: Exception) {
                            Log.w(TAG, "privacy revalidation failed", e)
                        }
                        // Tombstones that arrived during the beat retire their
                        // retained download copies immediately.
                        runCatching { sweepDownloadCopies() }
                            .onFailure { Log.w(TAG, "Download copy sweep deferred", it) }
                        runCatching { sweepExportCopies() }
                            .onFailure { Log.w(TAG, "Export copy sweep deferred", it) }
                    }
                    kotlinx.coroutines.delay(60_000)
                }
            }
            launch { runCatching { flushOutbox() } }
            launch { runCatching { if (callLogDao.queueCount() > 0) flushCallLogQueue() } }
        }
    }

    /**
     * Wave 8 - server prefs fetch (GET /api/settings). The server blob is
     * already defaults-merged + clamped; the tolerant resolve keeps the local
     * store junk-proof even when a proxy mangles the envelope. Failure is a
     * no-op (offline-first: the local blob stays authoritative).
     */
    private val settingsReadSequence = java.util.concurrent.atomic.AtomicLong()
    private suspend fun fetchSettings(allowed: () -> Boolean = { true }) {
        val binding = captureSignedGateway() ?: return
        val readSequence = settingsReadSequence.incrementAndGet()
        fun ownsRead() = allowed() && signedGatewayCurrent(binding) && settingsReadSequence.get() == readSequence
        if (!ownsRead()) return
        prefsLocalStore.parkLegacyRoomTheme(binding.account.owner, binding.account.gateway, ::ownsRead)
        val readTicket = prefsLocalStore.settingsReadTicket()
        if (!ownsRead()) return
        val response = inSignedGateway(binding) { it.settings(binding.account.owner, fresh = true) }
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!ownsRead()) return
        when (response) {
            is PulseResult.Success -> response.value.preferences?.let { prefs ->
                prefsLocalStore.replaceFromServer(
                    server = prefs, readTicket = readTicket, owns = ::ownsRead, revision = response.value.revision,
                )
            }
            is PulseResult.Failure -> Log.i(TAG, "Settings refresh skipped: ${response.kind}")
        }
    }

    override val pulsePrefs: Flow<WirePulsePrefs> = prefsLocalStore.prefs

    // R1-W2F - F-FX-05 per-conversation themes (`chat.convThemes`)

    override val convThemes: Flow<Map<String, ConvTheme>> = prefsLocalStore.convThemes

    override suspend fun setConvTheme(conversationId: String, theme: ConvTheme?) {
        throw IllegalStateException("Review the current chat theme first.")
    }

    private val reviewedThemeWrites = Mutex()

    private fun roomThemeReviewScope(binding: SignedGatewayBinding): String {
        val identity = binding.account
        val input = "${identity.epoch.length}:${identity.epoch}${identity.gateway.length}:${identity.gateway}${identity.owner.length}:${identity.owner}${binding.credential}"
        return java.security.MessageDigest.getInstance("SHA-256").digest(input.toByteArray(Charsets.UTF_8))
            .joinToString("") { "%02x".format(it) }
    }

    private suspend fun acceptRoomTheme(binding: SignedGatewayBinding, room: String, state: PulseApi.ConfirmedRoomTheme):
        app.pulse.domain.model.ConvThemeReview {
        requireSignedRoomRead(binding)
        prefsLocalStore.adoptConfirmedRoomTheme(room, state.value, state.settingsRevision) { signedGatewayCurrent(binding) }
        requireSignedRoomRead(binding)
        return app.pulse.domain.model.ConvThemeReview(room, state.value, state.revision, roomThemeReviewScope(binding))
    }

    override suspend fun refreshConvTheme(conversationId: String): Result<app.pulse.domain.model.ConvThemeReview> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to review this chat theme."))
        return reviewedThemeWrites.withLock {
            val result = inSignedGateway(binding) { it.confirmedRoomTheme(binding.account.owner, conversationId) }
            requireSignedRoomRead(binding)
            signedGatewayResult(result).map {
                val accepted = acceptRoomTheme(binding, conversationId, it)
                val pending = prefsLocalStore.pendingRoomTheme(binding.account.owner, binding.account.gateway, conversationId)
                requireSignedRoomRead(binding)
                accepted.copy(unconfirmed = pending != null)
            }
        }
    }

    override suspend fun setReviewedConvTheme(conversationId: String, value: ConvTheme?,
        reviewed: app.pulse.domain.model.ConvThemeReview): Result<app.pulse.domain.model.ConvThemeReview> =
        sendReviewedConvTheme(conversationId, value, reviewed, retry = false)

    override suspend fun retryReviewedConvTheme(reviewed: app.pulse.domain.model.ConvThemeReview): Result<app.pulse.domain.model.ConvThemeReview> =
        sendReviewedConvTheme(reviewed.roomId, null, reviewed, retry = true)

    private suspend fun sendReviewedConvTheme(conversationId: String, value: ConvTheme?,
        reviewed: app.pulse.domain.model.ConvThemeReview, retry: Boolean): Result<app.pulse.domain.model.ConvThemeReview> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to change this chat theme."))
        if (reviewed.roomId != conversationId || reviewed.signedScope != roomThemeReviewScope(binding)) {
            return Result.failure(IllegalStateException("Reopen the chat theme in its original session."))
        }
        if (value != null && (value.wallpaper !in ConvTheme.WALLPAPERS || (value.tint != null && value.tint !in ConvTheme.TINTS))) {
            return Result.failure(IllegalArgumentException("Unsupported chat theme."))
        }
        return reviewedThemeWrites.withLock {
            requireSignedRoomRead(binding)
            val owner = binding.account.owner
            val origin = binding.account.gateway
            val pending = prefsLocalStore.pendingRoomTheme(owner, origin, conversationId)
            val intent = if (retry) pending
                ?: return@withLock Result.failure(IllegalStateException("No unconfirmed change for this chat."))
            else if (pending != null) {
                if (pending.desired != value || pending.reviewed != reviewed.value || pending.expected != reviewed.revision) {
                    return@withLock Result.failure(IllegalStateException("Confirm the earlier chat theme change before choosing another."))
                }
                pending
            } else PulsePrefsLocalStore.RoomThemeIntent(java.util.UUID.randomUUID().toString(),
                reviewed.revision, reviewed.value, value)
            prefsLocalStore.storeRoomThemeIntent(owner, origin, conversationId, intent) { signedGatewayCurrent(binding) }
            val reply = inSignedGateway(binding) {
                it.updateReviewedRoomTheme(owner, conversationId, intent.clientId, intent.expected, intent.reviewed, intent.desired)
            }
            requireSignedRoomRead(binding)
            when (reply) {
                is PulseResult.Success -> {
                    val state = acceptRoomTheme(binding, conversationId, reply.value)
                    prefsLocalStore.storeRoomThemeIntent(owner, origin, conversationId, null) { signedGatewayCurrent(binding) }
                    if (reply.value.superseded) Result.failure(IllegalStateException("A newer chat theme is already active."))
                    else Result.success(state)
                }
                is PulseResult.Failure -> {
                    if (reply.status in setOf(400, 409)) {
                        prefsLocalStore.storeRoomThemeIntent(owner, origin, conversationId, null) { signedGatewayCurrent(binding) }
                        val latest = inSignedGateway(binding) { it.confirmedRoomTheme(owner, conversationId) }
                        if (latest is PulseResult.Success) acceptRoomTheme(binding, conversationId, latest.value)
                    }
                    Result.failure(apiExceptionOf(reply))
                }
            }
        }
    }

    private val settingsWrites = SettingsWriteQueue(scope)
    override fun observePendingSettings(): Flow<Boolean> = prefsLocalStore.hasPendingSettings
    override fun observePendingWhisperlineSetting(): Flow<Boolean> = prefsLocalStore.hasPendingWhisperlineSetting
    override suspend fun retryPendingSettings(): Result<Unit> = submitSettings(null)
    override suspend fun updatePulsePrefs(patch: WirePulsePrefs): Result<Unit> = submitSettings(patch)

    override fun boundGroupPhoto(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun readGroupPhoto(room: String, path: String): Result<ByteArray> =
                signedGatewayResult(inSignedGateway(binding) { it.downloadGroupPhoto(binding.account.owner, room, path) })
            override suspend fun confirmGroupPhoto(room: String, path: String): Result<Unit> =
                signedGatewayResult(inSignedGateway(binding) { it.confirmGroupPhoto(binding.account.owner, room, path) })
            override suspend fun saveReviewedGroupPhoto(room: String, expected: String?, jpeg: String): Result<Unit> =
                saveSignedReviewedGroupPhoto(binding, room, expected, jpeg)
        }
    }

    private suspend fun saveSignedReviewedGroupPhoto(binding: SignedGatewayBinding, room: String,
        expectedPhoto: String?, dataUrl: String): Result<Unit> {
        val owner = binding.account.owner
        val expected = expectedPhoto?.takeIf { it.isNotEmpty() }?.let(::normalizeUploadPath).orEmpty()
        val pathPattern = Regex("/api/uploads/[a-f0-9]{32}[.](jpg|png|webp)")
        val prefix = "data:image/jpeg;base64,"
        if (!signedGatewayCurrent(binding) || !room.matches(Regex("g_[A-Za-z0-9_-]{1,126}")) ||
            (expected.isNotEmpty() && !pathPattern.matches(expected)) ||
            !dataUrl.startsWith(prefix) || dataUrl.length > prefix.length + 4_500_000)
            return Result.failure(IllegalArgumentException("Reopen the group or choose a smaller photo."))
        return try {
            val jpeg = android.util.Base64.decode(dataUrl.substring(prefix.length), android.util.Base64.DEFAULT)
            check(jpeg.isNotEmpty()) { "The selected photo could not be read." }
            val uploadID = java.util.UUID.randomUUID().toString().replace("-", "")
            val staged = signedGatewayResult(inSignedGateway(binding) { it.uploadMedia(dataUrl, uploadID) }).getOrThrow()
            check(staged.receipt?.matches(owner, uploadID, "image/jpeg", jpeg) == true) { "The selected photo was not confirmed." }
            val file = staged.filePath?.removePrefix("/api/uploads/")
            check(file != null && file.matches(Regex("[a-f0-9]{32}[.]jpg"))) { "The uploaded photo path was not confirmed." }
            val selected = "/api/uploads/$file"
            check(selected != expected) { "This photo is already current." }
            withRoomMutation(room, binding) { _, epoch ->
                if (!foregroundProcess()) return@withRoomMutation Result.failure(IllegalStateException("Reopen the group to review your photo."))
                val write = inSignedGateway(binding) { it.patchReviewedGroupPhoto(room, owner, expected, selected) }
                val updated = when (write) {
                    is PulseResult.Success -> write.value
                    is PulseResult.Failure -> {
                        val status = write.status
                        val uncertain = status == 408 || (status != null && status in 500..599) ||
                            (status == null && write.kind in setOf(PulseResult.Failure.Kind.NETWORK,
                                PulseResult.Failure.Kind.VALIDATION, PulseResult.Failure.Kind.SERVER, PulseResult.Failure.Kind.UNKNOWN))
                        if (!uncertain || !foregroundProcess() || !signedGatewayCurrent(binding)) throw apiExceptionOf(write)
                        // Never resend a possibly committed replacement. Match both
                        // the live room projection and ownership of this unique file.
                        val latest = inSignedGateway(binding) { it.conversationDetail(room, owner) }
                        val detail = when (latest) {
                            is PulseResult.Success -> latest.value
                            is PulseResult.Failure -> throw apiExceptionOf(write)
                        }
                        if (detail.id != room || !detail.isGroup || detail.photo != selected ||
                            detail.members.count { it.id == owner } != 1 || !foregroundProcess() ||
                            !signedGatewayCurrent(binding)) throw apiExceptionOf(write)
                        val confirmation = inSignedGateway(binding) {
                            it.confirmGroupPhoto(owner, room, selected, requireOwnSelection = true)
                        }
                        if (confirmation !is PulseResult.Success || !foregroundProcess()) throw apiExceptionOf(write)
                        detail
                    }
                }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                requireSignedRoomRead(binding)
                cacheConversation(updated, owner, epoch, binding = binding)
                Result.success(Unit)
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: Exception) {
            Result.failure(failure)
        }
    }

    override fun boundProfileCover(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun readProfileCover(subject: String, path: String): Result<ByteArray> =
                signedGatewayResult(inSignedGateway(binding) { it.downloadProfileCover(subject, path) })
        }
    }

    override fun boundProfileAvatar(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundProfileAvatar(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun readProfileAvatar(subject: String?, path: String): Result<ByteArray> =
                signedGatewayResult(inSignedGateway(binding) { it.downloadReviewedProfileAvatar(binding.account.owner, subject, path) })
        }
    }

    override fun boundPrivateAccount(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun observePrivateAccountIntent() = prefsLocalStore.privateAccountIntent
            override suspend fun readPrivateAccount(atLeastRevision: Long?): Result<Boolean> =
                signedGatewayResult(inSignedGateway(binding) { it.settings(binding.account.owner, fresh = true) })
                    .mapCatching {
                        check((it.revision ?: -1L) >= (atLeastRevision ?: 0L)) { "Older privacy state returned." }
                        privateAccountValue(binding.account.owner, it)
                    }
            override suspend fun updatePulsePrefs(patch: WirePulsePrefs): Result<Unit> {
                if (patch.privateAccount == null || patch.settingsFields().size != 1)
                    return Result.failure(IllegalArgumentException("Expected only the Private Account setting."))
                return submitSettings(patch, binding)
            }
        }
    }

    private fun privateAccountValue(owner: String, response: app.pulse.protocol.SettingsEnvelopeDto): Boolean {
        require(response.ownerId == owner && (response.revision ?: -1L) >= 0L) { "Private account owner not confirmed." }
        return requireNotNull(response.preferences?.privateAccount) { "Private account value not confirmed." }
    }

    private suspend fun submitSettings(patch: WirePulsePrefs?, binding: SignedGatewayBinding? = captureSignedGateway()): Result<Unit> {
        val id = viewerId ?: return Result.failure(IllegalStateException("No viewer identity"))
        if (patch?.convThemes != null) return Result.failure(IllegalStateException("Review the current chat theme first."))
        val epoch = attachmentSession
        fun owns() = viewerId == id && attachmentSession == epoch
        fun ownsSigned() = owns() && binding != null && binding.account.owner == id && signedGatewayCurrent(binding)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        // Preparation and HTTP have separate ordered lanes. New local choices
        // are durable immediately, even while an earlier request is offline.
        return settingsWrites.submit(
            prepare = {
                if (!owns()) throw kotlinx.coroutines.CancellationException("Settings session ended")
                try {
                    if (binding != null && ownsSigned()) {
                        prefsLocalStore.parkLegacyRoomTheme(id, binding.account.gateway, ::ownsSigned)
                    }
                    if (patch == null) prefsLocalStore.pendingSettingsTicket()
                    else prefsLocalStore.stageSettings(patch, if (patch.privateAccount != null) ::ownsSigned else ::owns)
                } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
                    throw app.pulse.domain.repository.SettingsPersistenceFailure(error)
                }
            },
            send = { ticket ->
                if (!owns()) throw kotlinx.coroutines.CancellationException("Settings session ended")
                val active = prefsLocalStore.currentSettingsPatch(ticket)
                val sent = active.selectSettingsFields(active.settingsFields().keys - "chat.convThemes")
                if (!owns()) throw kotlinx.coroutines.CancellationException("Settings session ended")
                if (sent.settingsFields().isEmpty()) Result.success(Unit) // superseded before dispatch
                else {
                    // Section 13 item 1 - the durable receipt identity rides the
                    // SAME instructions: the stored envelope is reused when it was
                    // minted for exactly this field set (a lost-ACK retry then gets
                    // the server's stored result, replayed=true); anything else
                    // mints a fresh identity so a mismatch 409 stays unreachable.
                    val activeBinding = binding?.takeIf { ownsSigned() }
                        ?: return@submit Result.failure(IllegalStateException("Settings are kept on this device. Sign in to sync them."))
                    val identity = prefsLocalStore.settingsReceiptIdentity(sent.settingsFields().keys)
                    if (!ownsSigned()) throw kotlinx.coroutines.CancellationException("Settings session ended")
                    val desired = sent.privateAccount
                    val response = inSignedGateway(activeBinding) {
                        it.updateSettings(id, sent, identity.clientId, identity.intentAtMs, identity.fieldTimesMs)
                    }
                    if (!ownsSigned()) throw kotlinx.coroutines.CancellationException("Settings session ended")
                    when (response) {
                        is PulseResult.Success -> {
                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                            val receipt = response.value
                            var settlement = receipt
                            var confirmed = receipt.preferences ?: error("The server did not confirm these settings")
                            if (desired != null) {
                                val value = privateAccountValue(id, receipt)
                                val applied = "privateAccount" in receipt.applied
                                val superseded = "privateAccount" in receipt.superseded
                                check(applied != superseded && (!applied || (value == desired && receipt.privateAccountWriter == identity.clientId))) {
                                    "The server did not confirm this privacy change."
                                }
                                // A receipt proves the original operation, not what another device
                                // may have changed since it. Adopt a fresh signed snapshot instead.
                                val current = signedGatewayResult(inSignedGateway(activeBinding) { it.settings(id, fresh = true) }).getOrThrow()
                                check((current.revision ?: -1L) >= requireNotNull(receipt.revision)) { "Older privacy state returned." }
                                confirmed = confirmed.copy(privateAccount = privateAccountValue(id, current))
                                settlement = receipt.copy(revision = current.revision)
                            }
                            val storedRevision = prefsLocalStore.storedServerRevision()
                            if (storedRevision != null && (receipt.revision ?: -1L) < storedRevision) {
                                // A replay confirms the old operation but cannot
                                // restore settings now superseded by another device.
                                val current = signedGatewayResult(inSignedGateway(activeBinding) { it.settings(id, fresh = true) }).getOrThrow()
                                check((current.revision ?: -1L) >= storedRevision) { "Older settings state returned." }
                                confirmed = current.preferences ?: error("The server did not confirm current settings")
                                settlement = receipt.copy(revision = current.revision)
                            }
                            prefsLocalStore.acknowledgeSettings(ticket, sent, confirmed, settlement,
                                ::ownsSigned)
                            Result.success(Unit)
                        }
                        is PulseResult.Failure -> Result.failure(IllegalStateException(response.message ?: "Settings were not confirmed"))
                    }
                }
            },
        ).await()
    }

    /** Section 13 item 3 - the pending settings journal (PulsePrefsLocalStore's
     * pending tokens) IS the durable queue; this policy is its automatic flush:
     * replay on repository start (after the replaceFromServer snapshot) and on
     * regaining connectivity, with a bounded exponential backoff while attempts
     * keep failing. The attempt cap stops the loop - a still-failing intent
     * stays PENDING and the next start / reconnect re-arms the flush. */
    private var settingsRetryJob: Job? = null
    private fun scheduleSettingsRetry() {
        if (viewerId == null || settingsRetryJob?.isActive == true) return
        settingsRetryJob = scope.launch {
            var delayMs = SETTINGS_RETRY_BASE_MS
            var attempts = 0
            while (attempts < SETTINGS_RETRY_MAX_ATTEMPTS) {
                val result = runCatching { retryPendingSettings() }
                    .getOrDefault(Result.failure(IllegalStateException("settings retry interrupted")))
                if (result.isSuccess) return@launch // queue drained (or nothing pending)
                attempts += 1
                kotlinx.coroutines.delay(delayMs)
                delayMs = (delayMs * 2).coerceAtMost(SETTINGS_RETRY_MAX_MS)
            }
            Log.i(TAG, "settings retry paused after $attempts failed attempts; the intent stays queued")
        }
    }

    private fun protectedOrigin(): String? = app.pulse.core.PulseEndpoints.gatewayHttpUrl.takeIf { it.startsWith("https://",ignoreCase=true) && viewerId==null }
    override suspend fun anuxeveAuthMode(): Result<Boolean> = when(val r=api.anuxeveAuthMode()){
        is PulseResult.Success -> if(r.value.enabled && r.value.available!=true) Result.failure(IllegalStateException("Account verification is unavailable")) else Result.success(r.value.enabled)
        is PulseResult.Failure -> Result.failure(IllegalStateException(r.message ?: "Account service unavailable"))
    }
    override suspend fun anuxeveAuthStart(action:String,fields:Map<String,String>,expectedOrigin:String?): Result<app.pulse.protocol.AnuxeveChallengeDto> {
        val origin=protectedOrigin() ?: return Result.failure(IllegalStateException("Protected accounts require HTTPS and a signed-out session"))
        if(action !in setOf("signup-start","reset-start"))return Result.failure(IllegalArgumentException("Unknown account action"))
        if(expectedOrigin!=null&&expectedOrigin!=origin)return Result.failure(IllegalStateException("Server changed"))
        val result=api.onProtectedAccountOrigin(origin){it.anuxeveAuthStart(action,fields)}
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(origin!=protectedOrigin())return Result.failure(IllegalStateException("Server changed"))
        return when(result){
            is PulseResult.Success->Result.success(result.value)
            is PulseResult.Failure->Result.failure(OnboardingError.of(result))
        }
    }
    override suspend fun anuxeveAuthEnter(action:String,fields:Map<String,String>): Result<User> =
        enterProtected(action,fields,null).map{it.user}

    override suspend fun anuxeveSignupWithAvatar(fields:Map<String,String>,avatarDataUrl:String?,expectedOrigin:String,expectedColor:String):
        Result<PulseRepository.ProtectedSignupResult> =
        enterProtected("signup-verify",fields,avatarDataUrl,expectedOrigin,expectedColor)

    private suspend fun enterProtected(action:String,fields:Map<String,String>,avatarDataUrl:String?,expectedOrigin:String?=null,expectedColor:String?=null):
        Result<PulseRepository.ProtectedSignupResult> {
        if(avatarDataUrl!=null&&(!avatarDataUrl.startsWith("data:image/jpeg;base64,")||avatarDataUrl.length>4_500_000)){
            return Result.failure(IllegalArgumentException("Choose a valid profile photo."))
        }
        val origin=protectedOrigin() ?: return Result.failure(IllegalStateException("Protected accounts require HTTPS and a signed-out session"))
        if(action !in setOf("signup-verify","login"))return Result.failure(IllegalArgumentException("Unknown account action"))
        if(expectedOrigin!=null&&origin!=expectedOrigin)return Result.failure(IllegalStateException("Server changed. Restart sign up."))
        if(expectedColor!=null&&expectedColor !in app.pulse.protocol.ProfileAvatarPalette.choices.values)
            return Result.failure(IllegalArgumentException("Choose an avatar color."))
        val result=if(action=="signup-verify")api.onProtectedAccountOrigin(origin){it.anuxeveAuthEnter(action,fields)}
            else api.anuxeveAuthEnter(action,fields)
        return when(val r=result){
            is PulseResult.Success->{
                val user=r.value.user ?: return Result.failure(IllegalStateException("Account not confirmed"))
                val token=r.value.token?.takeIf{Regex("^[a-f0-9]{64}$").matches(it)}
                    ?: return Result.failure(IllegalStateException("Session not confirmed"))
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if(origin!=protectedOrigin())return Result.failure(IllegalStateException("Account or server changed"))
                if(expectedColor!=null&&!expectedColor.equals(user.color,ignoreCase=true)){
                    return Result.failure(IllegalStateException("Account created, but the avatar color wasn’t confirmed. Sign in to finish your profile."))
                }
                try{
                    val avatarSaved = avatarDataUrl!=null&&action=="signup-verify"&&try{
                        api.attachOnboardingAvatar(origin,token,user.id,avatarDataUrl)
                    }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}catch(_:Exception){false}
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    if(origin!=protectedOrigin())return Result.failure(IllegalStateException("Account or server changed"))
                    sessionTokenStore.save(token)
                    Result.success(PulseRepository.ProtectedSignupResult(user.toDomain(),avatarSaved))
                }catch(e:kotlinx.coroutines.CancellationException){throw e}
                catch(e:Exception){Result.failure(IllegalStateException("Could not save your session",e))}
            }
            is PulseResult.Failure->Result.failure(OnboardingError.of(r))
        }
    }
    override suspend fun anuxeveResetStart(email:String,expectedOrigin:String):Result<app.pulse.protocol.AnuxeveChallengeDto> {
        if(expectedOrigin!=protectedOrigin())return Result.failure(IllegalStateException("Account or server changed"))
        val result=api.onProtectedAccountOrigin(expectedOrigin){it.anuxeveAuthStart("reset-start",mapOf("email" to email))}
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(expectedOrigin!=protectedOrigin())return Result.failure(IllegalStateException("Account or server changed"))
        return when(result){
            is PulseResult.Success->Result.success(result.value)
            is PulseResult.Failure->Result.failure(OnboardingError.of(result))
        }
    }
    override suspend fun anuxeveAuthReset(fields:Map<String,String>,expectedOrigin:String): Result<Unit> {
        if(expectedOrigin!=protectedOrigin())return Result.failure(IllegalStateException("Account or server changed"))
        val r=api.onProtectedAccountOrigin(expectedOrigin){it.anuxeveAuthReset(fields)}
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(expectedOrigin!=protectedOrigin())return Result.failure(IllegalStateException("Account or server changed"))
        return when(r){
            is PulseResult.Success->if(r.value.ok)Result.success(Unit) else Result.failure(IllegalStateException("Password reset not confirmed"))
            is PulseResult.Failure->Result.failure(OnboardingError.of(r))
        }
    }

    override suspend fun login(name: String): Result<User> =
        when (val r = api.login(name)) {
            is PulseResult.Success -> {
                val user = r.value.user
                    ?: return Result.failure(IllegalStateException("Malformed login response"))
                // A successful login is not usable until its credential is durable.
                val credential = r.value.token?.takeIf { it.isNotBlank() }
                    ?: return Result.failure(IllegalStateException("The gateway did not issue a session credential"))
                try {
                    sessionTokenStore.save(credential)
                    Result.success(user.toDomain())
                } catch (cancelled: kotlinx.coroutines.CancellationException) {
                    throw cancelled
                } catch (failure: Exception) {
                    Result.failure(IllegalStateException("Could not securely save the session credential", failure))
                }
            }
            is PulseResult.Failure ->
                // 404 copy "No identity with that name on this Pulse." rides verbatim
                Result.failure(OnboardingError.of(r))
        }

    /** Identity forget/switch - the credential must not outlive the identity. */
    override suspend fun clearSessionToken() {
        sessionTokenStore.clear()
    }

    /** Data & Storage - user-initiated drop of one held outbox row (no verdict event). */
    override suspend fun discardOutboxEntry(clientId: String) {
        val owner = viewerId ?: return
        val pending = outboxDao.byClientId(clientId)
        database.withTransaction {
            val temp = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId) ?: return@withTransaction
            if (temp.authorId != owner) return@withTransaction
            outboxDao.deleteByClientId(clientId)
            messageDao.deleteById(temp.id)
        }
        finishAttachmentDiscard(clientId, pending?.uploadKey)
    }

    override suspend fun discardOutboxEntryIfUnchanged(entry: OutboxEntry): Boolean {
        val owner = viewerId ?: return false
        val removed = database.withTransaction {
            val current = outboxDao.byClientId(entry.clientId) ?: return@withTransaction null
            // The manager projection intentionally omits private attachment storage keys.
            if (current.toEntry().copy(uploadKey = null) != entry.copy(uploadKey = null)) return@withTransaction null
            val rows = outboxDao.discardOwnedSnapshot(owner, entry.conversationId, entry.clientId, entry.createdAt, entry.failureReason)
            if (rows == 0) return@withTransaction null
            messageDao.deleteById(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + entry.clientId)
            current
        } ?: return false
        finishAttachmentDiscard(entry.clientId, removed.uploadKey)
        return true
    }

    /** R42 - a user-discarded attachment entry drops its consumption receipt
     * and (if the upload never acked) its still-local bytes. Server-side
     * orphans wait for the hourly upload sweep's grace window instead. */
    private suspend fun finishAttachmentDiscard(clientId: String, uploadKey: String?) {
        attachmentConsumptionDao.delete(clientId)
        if (uploadKey != null) {
            withContext(Dispatchers.IO) { runCatching { attachmentFiles().remove(uploadKey) } }
        }
    }

    override suspend fun retryOutboxEntry(clientId: String): Result<Unit> = retryLocalOutboxEntry(clientId, null)

    override suspend fun retryOutboxEntryIfUnchanged(entry: OutboxEntry): Result<Unit> =
        retryLocalOutboxEntry(entry.clientId, entry)

    private suspend fun retryLocalOutboxEntry(clientId: String, reviewed: OutboxEntry?): Result<Unit> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("Sign in to the original account"))
        return try {
            val retried = database.withTransaction {
                if (reviewed != null) {
                    val current = outboxDao.byClientId(clientId)?.toEntry()?.copy(uploadKey = null)
                    check(reviewed.failureReason != null && current == reviewed.copy(uploadKey = null)) {
                        "This saved send changed. Review its current state before retrying."
                    }
                }
                val saved = outboxDao.byClientId(clientId)
                if (saved?.failureReason?.startsWith("Notification reply exceeds") == true) {
                    return@withTransaction 0
                }
                val echo = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId)
                if (echo != null && echo.authorId == owner) {
                    if (saved?.kind == MaskedTextKind) requireResolvedMaskStart(owner, echo.conversationId)
                    else requireNamedMaskClear(owner, echo.conversationId)
                }
                echo?.threadRootId?.let { rootId ->
                    check(!threadIsDenied(rootId) && app.pulse.domain.sync.threadRootAvailable(
                        messageDao.byId(rootId)?.toDomain(), echo.conversationId, rootId)) {
                        "Reopen this thread to check access. Your saved reply is kept."
                    }
                }
                outboxDao.retryFailed(clientId, owner)
            }
            if (retried == 0) {
                Result.failure(IllegalStateException("This saved message is no longer available for retry"))
            } else {
                scope.launch {
                    try { flushOutbox() } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Log.w(TAG, "Retried message remains queued", error); scheduleSelfHeal() }
                }
                Result.success(Unit)
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }
    }

    override suspend fun clearOutbox() {
        val owner = viewerId ?: return
        val pending = database.withTransaction {
            val uploadKeys = mutableListOf<String>()
            outboxDao.allOwned(owner).forEach { row ->
                outboxDao.deleteByClientId(row.clientId)
                messageDao.deleteById(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + row.clientId)
                row.uploadKey?.let { uploadKeys.add(it) }
            }
            uploadKeys
        }
        pending.forEach { key -> withContext(Dispatchers.IO) { runCatching { attachmentFiles().remove(key) } } }
    }

    /** Data & Storage - drop every composer draft at once. */
    override suspend fun clearAllDrafts() {
        draftMutex.withLock {
            // Cancellation after SQLite commit must not skip the in-memory fence:
            // old journal tasks intentionally outlive the composing UI.
            kotlinx.coroutines.withContext(kotlinx.coroutines.NonCancellable) {
                val recovered = draftCheckpoints.scopes().filterNot { it.startsWith("composer-local-edit:v1|") }
                    .filter { recoverableDraftCheckpoint(it) != null }
                val rooms = draftDao.all().map { it.conversationId }.toSet() + draftVersions.keys + recovered
                val revisions = rooms.associateWith { room ->
                    draftVersions.getOrPut(room) { java.util.concurrent.atomic.AtomicLong() }.get()
                }
                database.withTransaction {
                    rooms.forEach { persistDraftWithMirror(it, "") }
                }
                revisions.forEach { (room, revision) ->
                    if (draftVersions[room]?.compareAndSet(revision, revision + 1) == true) {
                        threadDraftBuffers.computeIfPresent(room) { _, buffered -> buffered.takeIf { it.first > revision } }
                        scope.launch { mirrorDraft(room, "", revision + 1) }
                    }
                }
            }
        }
    }

    /** One collector, started once per process: signals → Room + events. */
    private fun startPump() {
        if (pumpStarted) return
        pumpStarted = true
        // Subscribe before the transport can deliver its first join or message.
        scope.launch(start = kotlinx.coroutines.CoroutineStart.UNDISPATCHED) {
            socket.signals.collect { signal ->
                if(goLiveMode)return@collect
                try {
                    when (signal) {
                        is PulseSocketClient.Signal.Connection -> {
                            connectedFlow.value = signal.connected
                            directCallReady.value=signal.connected;groupCallReady.value=signal.connected
                            if (!signal.connected) onlineIds.value = emptySet()
                            if (signal.connected) {
                                // Rejoining cannot replay missed read/unread events.
                                // Repair projections even when both journals are empty.
                                readStateRevisions.reconnected()
                                // Section-5 "Privacy propagation delay": own privacy
                                // preferences are fetched once per session bind; a
                                // toggle made on another device must land here on
                                // reconnect too, not only on cold start.
                                scope.launch { runCatching { fetchSettings() } }
                                // Section 13 item 3 - the relay came back: pending
                                // settings intents replay automatically.
                                scheduleSettingsRetry()
                                val savedOwner = viewerId
                                val savedEpoch = attachmentSession
                                if (savedOwner != null) scope.launch { flushSavedIntents(); synchronizeSavedCache(savedOwner, savedEpoch) }
                                scheduleConversationsRefresh()
                                // Flush trigger: the relay came back - drain the outbox first
                                // so queued sends overtake anything new.
                                scope.launch {
                                    runCatching { flushOutbox() }
                                        .onFailure { Log.w(TAG, "reconnect flush failed", it) }
                                }
                                scope.launch {
                                    runCatching { if (callLogDao.queueCount() > 0) flushCallLogQueue() }
                                        .onFailure { Log.w(TAG, "reconnect call-log flush failed", it) }
                                }
                            }
                        }
                        is PulseSocketClient.Signal.SessionRejected -> {
                            // The verified legacy relay itself can be unable to
                            // reach its identity service. Its hint is not logout.
                            eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
                        }
                        is PulseSocketClient.Signal.Joined -> onlineIds.value = signal.onlineUserIds.toSet()
                        is PulseSocketClient.Signal.PresenceSnapshot -> onlineIds.value = signal.onlineUserIds.toSet()
                        is PulseSocketClient.Signal.MessageEnvelope -> onMessageEnvelope(signal)
                        is PulseSocketClient.Signal.Read -> {
                            signal.readerMembershipId?.takeIf { it.isNotBlank() }?.let { membership ->
                                messageCacheMutex.withLock {
                                    signal.messageIds.distinct().forEach { id ->
                                        val old = messageDao.byId(id)?.toDomain() ?: return@forEach
                                        if (old.conversationId != signal.conversationId) return@forEach
                                        val updated = old.copy(readByMembershipIds = (old.readByMembershipIds + membership).distinct())
                                        messageEventRevisions[id] = messageEventClock.incrementAndGet()
                                        messageDao.upsertAll(listOf(MessageEntity.from(updated, reactionsJsonOf(updated))))
                                    }
                                    messageCacheChanges.value = messageEventClock.get()
                                }
                            }
                            scope.launch { refreshTopics(signal.conversationId) }
                            if (signal.all) scope.launch { refreshMessages(signal.conversationId, limit = 200) }

                            conversationSnapshots.invalidate(signal.conversationId)
                            inboxRefreshVersion.incrementAndGet()
                            eventsBus.tryEmit(PulseEvent.MessageRead(signal.conversationId, signal.userId, signal.lastReadAt))
                            scheduleConversationsRefresh()
                        }
                        is PulseSocketClient.Signal.Typing -> {
                            if (connectedFlow.value && signal.conversationId.isNotBlank() &&
                                !signal.conversationId.startsWith("g_") &&
                                signal.userId.isNotBlank() && signal.userId != viewerId) {
                                eventsBus.tryEmit(PulseEvent.Typing(signal.conversationId, signal.userId, signal.userName, signal.isTyping))
                            }
                        }
                        is PulseSocketClient.Signal.PrivateFeedsChanged -> {
                            if (signal.userId == viewerId) eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
                        }
                        is PulseSocketClient.Signal.SettingsChanged -> {
                            if (signal.userId == viewerId) {
                                eventsBus.tryEmit(PulseEvent.SettingsChanged(signal.revision))
                                // Section 13 item 7 - re-pull the snapshot through the
                                // existing read-ticket path (replaceFromServer never
                                // erases a pending intent, so queued local writes survive
                                // the refresh and their own receipt settles them).
                                scope.launch { runCatching { fetchSettings() } }
                            }
                        }
                        is PulseSocketClient.Signal.SavedChanged -> {
                            if (signal.userId == viewerId) {
                                eventsBus.tryEmit(PulseEvent.SavedChanged(signal.messageId))
                                scope.launch { refreshSavedStates(listOf(signal.messageId)) }
                            }
                        }
                        is PulseSocketClient.Signal.ConversationUpdated -> {
                            // Every update is only a hint. Authenticate the deletion receipt before pruning.
                            scope.launch { runCatching { anuxeveDmDeletion(signal.conversationId) } }
                            eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
                            conversationSnapshots.invalidate(signal.conversationId)
                            inboxRefreshVersion.incrementAndGet()
                            scheduleConversationsRefresh()
                        }
                        is PulseSocketClient.Signal.VoiceRoster -> eventsBus.tryEmit(
                            PulseEvent.VoiceRoster(
                                VoiceRosterPayload(conversationId = signal.conversationId, roster = signal.roster),
                            ),
                        )
                        is PulseSocketClient.Signal.VoicePtt -> eventsBus.tryEmit(
                            PulseEvent.VoicePtt(
                                VoicePttPayload(signal.conversationId, signal.userId, signal.active),
                            ),
                        )
                        is PulseSocketClient.Signal.VoiceChunk -> eventsBus.tryEmit(
                            PulseEvent.VoiceChunk(
                                VoiceChunkPayload(signal.conversationId, signal.userId, signal.seq, signal.data),
                            ),
                        )
                        is PulseSocketClient.Signal.VoiceTranscript -> eventsBus.tryEmit(
                            PulseEvent.VoiceTranscript(
                                VoiceTranscriptPayload(signal.conversationId, signal.speakerId, signal.text),
                            ),
                        )
                        is PulseSocketClient.Signal.StageState -> eventsBus.tryEmit(
                            PulseEvent.StageState(StageStatePayload(signal.conversationId, signal.state)),
                        )
                        is PulseSocketClient.Signal.StageEnded -> eventsBus.tryEmit(
                            PulseEvent.StageEnded(StageEndedPayload(signal.conversationId)),
                        )
                        is PulseSocketClient.Signal.SpaceState -> eventsBus.tryEmit(
                            PulseEvent.SpaceState(SpaceStatePayload(signal.conversationId, signal.state)),
                        )
                        is PulseSocketClient.Signal.CallSignal -> eventsBus.tryEmit(
                            PulseEvent.CallSignal(callSignalToDomain(signal.signal)),
                        )
                        // R8 Task 3-c - group call (mesh) signals → domain events
                        is PulseSocketClient.Signal.GroupCallState -> eventsBus.tryEmit(
                            PulseEvent.GroupCallSignal(signal.payload.toDomainSignal(app.pulse.protocol.GroupCallEvents.STATE)),
                        )
                        is PulseSocketClient.Signal.GroupCallOffer -> eventsBus.tryEmit(
                            PulseEvent.GroupCallSignal(signal.dto.toDomainSignal(app.pulse.protocol.GroupCallEvents.OFFER)),
                        )
                        is PulseSocketClient.Signal.GroupCallAnswer -> eventsBus.tryEmit(
                            PulseEvent.GroupCallSignal(signal.dto.toDomainSignal(app.pulse.protocol.GroupCallEvents.ANSWER)),
                        )
                        is PulseSocketClient.Signal.GroupCallIce -> eventsBus.tryEmit(
                            PulseEvent.GroupCallSignal(signal.dto.toDomainSignal(app.pulse.protocol.GroupCallEvents.ICE)),
                        )
                        is PulseSocketClient.Signal.GroupCallRing -> eventsBus.tryEmit(
                            PulseEvent.GroupCallSignal(signal.payload.toDomainRingSignal()),
                        )
                        is PulseSocketClient.Signal.GroupCallEnded -> eventsBus.tryEmit(
                            PulseEvent.GroupCallSignal(
                                app.pulse.domain.model.GroupCallSignalData(
                                    event = app.pulse.protocol.GroupCallEvents.ENDED,
                                    joinAttemptId = signal.payload.joinAttemptId,
                                    conversationId = signal.payload.conversationId,
                                    callId = signal.payload.callId,
                                    reason = signal.payload.reason,
                                ),
                            ),
                        )
                        is PulseSocketClient.Signal.GroupCallFull -> eventsBus.tryEmit(
                            PulseEvent.GroupCallSignal(
                                app.pulse.domain.model.GroupCallSignalData(
                                    event = app.pulse.protocol.GroupCallEvents.FULL,
                                    joinAttemptId = signal.payload.joinAttemptId,
                                    conversationId = signal.payload.conversationId,
                                    callId = signal.payload.callId,
                                    max = signal.payload.max,
                                ),
                            ),
                        )
                    }
                } catch (cancelled: kotlinx.coroutines.CancellationException) {
                    throw cancelled
                } catch (error: Exception) {
                    // A single failed local write must not permanently kill inbound delivery.
                    Log.w(TAG, "Realtime event processing failed; scheduling reconciliation", error)
                    val room = when (signal) {
                        is PulseSocketClient.Signal.MessageEnvelope -> signal.conversationId
                        is PulseSocketClient.Signal.Read -> signal.conversationId
                        else -> null
                    }
                    if (!room.isNullOrBlank()) scope.launch {
                        runCatching { refreshMessages(room, limit = 200) }
                            .onFailure { Log.w(TAG, "Realtime room reconciliation deferred", it) }
                    }
                    scheduleConversationsRefresh()
                }
            }
        }
    }

    /** Typed per-event socket union → the domain envelope the engine consumes. */
    private fun callSignalToDomain(s: PulseSocketClient.CallSignal): app.pulse.domain.model.CallSignalData =
        when (s) {
            is PulseSocketClient.CallSignal.Offer -> app.pulse.domain.model.CallSignalData(
                event = app.pulse.protocol.SocketEvents.CALL_OFFER,
                callId = s.dto.callId, conversationId = s.dto.conversationId,
                from = s.dto.from, to = s.dto.to, kind = app.pulse.domain.model.CallKind.of(s.dto.kind),
                sdp = s.dto.sdp, callerName = s.dto.callerName,
                callerColor = s.dto.callerColor, callerAvatar = s.dto.callerAvatar,
            )
            is PulseSocketClient.CallSignal.Answer -> app.pulse.domain.model.CallSignalData(
                event = app.pulse.protocol.SocketEvents.CALL_ANSWER,
                callId = s.dto.callId, conversationId = s.dto.conversationId,
                from = s.dto.from, to = s.dto.to, kind = app.pulse.domain.model.CallKind.of(s.dto.kind),
                sdp = s.dto.sdp,
            )
            is PulseSocketClient.CallSignal.Ice -> app.pulse.domain.model.CallSignalData(
                event = app.pulse.protocol.SocketEvents.CALL_ICE,
                callId = s.dto.callId, conversationId = s.dto.conversationId,
                from = s.dto.from, to = s.dto.to, kind = app.pulse.domain.model.CallKind.of(s.dto.kind),
                candidate = s.dto.candidate, sdpMid = s.dto.sdpMid, sdpMLineIndex = s.dto.sdpMLineIndex,
            )
            is PulseSocketClient.CallSignal.Reject -> app.pulse.domain.model.CallSignalData(
                event = app.pulse.protocol.SocketEvents.CALL_REJECT,
                callId = s.dto.callId, conversationId = s.dto.conversationId,
                from = s.dto.from, to = s.dto.to, kind = app.pulse.domain.model.CallKind.of(s.dto.kind),
                reason = s.dto.reason,
            )
            is PulseSocketClient.CallSignal.Cancel -> app.pulse.domain.model.CallSignalData(
                event = app.pulse.protocol.SocketEvents.CALL_CANCEL,
                callId = s.dto.callId, conversationId = s.dto.conversationId,
                from = s.dto.from, to = s.dto.to, kind = app.pulse.domain.model.CallKind.of(s.dto.kind),
                reason = s.dto.reason,
            )
            is PulseSocketClient.CallSignal.Hangup -> app.pulse.domain.model.CallSignalData(
                event = app.pulse.protocol.SocketEvents.CALL_HANGUP,
                callId = s.dto.callId, conversationId = s.dto.conversationId,
                from = s.dto.from, to = s.dto.to, kind = app.pulse.domain.model.CallKind.of(s.dto.kind),
                durationSec = s.dto.durationSec,
            )
        }

    // R8 Task 3-c - gcall:* socket union → the domain envelope

    private fun GroupCallStatePayload.toDomainSignal(event: String) = app.pulse.domain.model.GroupCallSignalData(
        event = event,
        callId = callId, conversationId = conversationId,
        kind = app.pulse.domain.model.CallKind.of(kind),
        hostId = hostId.takeIf { it.isNotBlank() },
        startedAt = startedAt,
        members = members.map { app.pulse.domain.model.GroupCallMember(it.id, it.name, it.color, it.avatar) },
    )

    private fun GroupCallOfferDto.toDomainSignal(event: String) = app.pulse.domain.model.GroupCallSignalData(
        event = event,
        callId = callId, conversationId = conversationId,
        from = from, to = to, kind = app.pulse.domain.model.CallKind.of(kind), sdp = sdp,
    )

    private fun GroupCallAnswerDto.toDomainSignal(event: String) = app.pulse.domain.model.GroupCallSignalData(
        event = event,
        callId = callId, conversationId = conversationId,
        from = from, to = to, sdp = sdp,
    )

    private fun GroupCallIceDto.toDomainSignal(event: String) = app.pulse.domain.model.GroupCallSignalData(
        event = event,
        callId = callId, conversationId = conversationId,
        from = from, to = to,
        candidate = candidate, sdpMid = sdpMid, sdpMLineIndex = sdpMLineIndex,
    )

    private fun GroupCallRingPayload.toDomainRingSignal() = app.pulse.domain.model.GroupCallSignalData(
        event = app.pulse.protocol.GroupCallEvents.RING,
        callId = callId,
        expiresAt = expiresAt,
        conversationId = conversationId,
        kind = app.pulse.domain.model.CallKind.of(kind),
        title = title,
        from = caller?.id ?: "",
        callerName = caller?.name ?: "Someone",
        callerColor = caller?.color ?: "emerald",
        callerAvatar = caller?.avatar,
    )

    /**
     * Broadcast message rows carry public receipt projections, not an owner's
     * private negative proof. Preserve only already-confirmed own membership;
     * message:deleted keeps its tombstone semantics.
     */
    private val messageCacheMutex = Mutex()
    private val messageEventClock = java.util.concurrent.atomic.AtomicLong()
    private val messageCacheChanges = MutableStateFlow(0L)
    private val messageEventRevisions = mutableMapOf<String, Long>()
    // Read-only page commits are not socket mutations. Still fence an older
    // exact-proof GET, including when the committed proof did not change.
    private val messageSnapshotVersions = mutableMapOf<String, Long>() // messageCacheMutex
    private val messageSnapshotRequests = mutableMapOf<String, Long>() // messageCacheMutex
    private val messageSnapshotClock = java.util.concurrent.atomic.AtomicLong()
    private data class MessageFetchFence(val event: Long, val request: Long, val owner: String, val epoch: String)
    private fun messageFetchFence() = MessageFetchFence(messageEventClock.get(), messageSnapshotClock.incrementAndGet(),
        viewerId ?: throw kotlinx.coroutines.CancellationException("No active account"), attachmentSession)
    private fun acceptsMessageSnapshot(id: String, fence: MessageFetchFence) =
        (messageEventRevisions[id] ?: 0L) <= fence.event && (messageSnapshotRequests[id] ?: 0L) <= fence.request
    private fun noteMessageSnapshots(rows: List<Message>, fence: MessageFetchFence) {
        rows.map { it.id }.distinct().forEach { id ->
            messageSnapshotVersions[id] = (messageSnapshotVersions[id] ?: 0L) + 1L
            messageSnapshotRequests[id] = fence.request
        }
    }


    private suspend fun onMessageEnvelope(signal: PulseSocketClient.Signal.MessageEnvelope) {
        val dto = signal.dto ?: return
        if (dto.conversationId != signal.conversationId) return
        val owner = viewerId ?: return
        val epoch = attachmentSession
        val message = messageCacheMutex.withLock {
            database.withTransaction {
                requireConversationOwner(owner, epoch)
                if(dmRetired(signal.conversationId))return@withTransaction null
                val membership = conversationDao.byId(signal.conversationId)?.toDomain()?.members
                    ?.firstOrNull { it.id == owner }?.readMembershipId
                val message = app.pulse.domain.sync.retainOwnSocketReadObservation(
                    messageDao.byId(dto.id)?.toDomain(), dto.toDomain(), membership)
                requireConversationOwner(owner, epoch)
                messageEventRevisions[message.id] = messageEventClock.incrementAndGet()
                // Persist tombstones too; an event-only deletion resurrects after restart.
                messageDao.upsertAll(listOf(MessageEntity.from(message, reactionsJsonOf(message))))
                requireConversationOwner(owner, epoch)
                checkNotNull(messageDao.byId(message.id)).toDomain()
            }.also { messageCacheChanges.value = messageEventClock.get() }
        } ?: return
        requireConversationOwner(owner, epoch) // the commit/lock release can suspend before UI fanout
        app.pulse.domain.sync.messageEnvelopeEvent(signal.event, signal.conversationId, message)?.let {
            eventsBus.tryEmit(it)
        }
        scheduleConversationsRefresh()
    }

    /** Request-start order is separate from mutation order: a page cannot
     * retire an edit/send ACK, but an older overlapping page cannot undo it. */
    private suspend fun cacheFetchedMessages(
        rows: List<Message>, watermark: MessageFetchFence, binding: SignedGatewayBinding? = null,
    ): List<Message> {
        val stored = messageCacheMutex.withLock { cacheFetchedMessagesLocked(rows, watermark, binding) }
        if (binding != null) requireSignedRoomRead(binding)
        requireConversationOwner(watermark.owner, watermark.epoch)
        return stored
    }

    /** Caller holds messageCacheMutex; nested Room transactions remain atomic. */
    private suspend fun cacheFetchedMessagesLocked(
        rows: List<Message>, watermark: MessageFetchFence, binding: SignedGatewayBinding? = null,
    ): List<Message> =
        database.withTransaction {
            kotlin.coroutines.coroutineContext.ensureActive()
            if (binding != null) requireSignedRoomRead(binding)
            requireConversationOwner(watermark.owner, watermark.epoch)
            val blockedRooms=rows.map{it.conversationId}.distinct().filter{dmRetired(it)}.toSet()
            val fresh = rows.filter { it.conversationId !in blockedRooms && acceptsMessageSnapshot(it.id, watermark) }
            messageDao.upsertAll(fresh.map { MessageEntity.from(it, reactionsJsonOf(it)) })
            val stored = rows.map { it.id }.distinct().chunked(400).flatMap { messageDao.byIds(it) }.associateBy { it.id }
            if (binding != null) requireSignedRoomRead(binding)
            requireConversationOwner(watermark.owner, watermark.epoch)
            noteMessageSnapshots(fresh, watermark)
            rows.mapNotNull { incoming ->
                stored[incoming.id]?.takeIf {
                    incoming.conversationId !in blockedRooms && it.conversationId == incoming.conversationId
                }?.toDomain()
            }
        }

    private val refreshScheduled = java.util.concurrent.atomic.AtomicBoolean(false)

    /** A background cache failure must not crash the app after an acknowledged action. */
    private fun scheduleConversationsRefresh(invalidate: Boolean = true) {
        // Mutation/event callers retire old snapshots immediately, even when a
        // fetch is already queued. Metadata repair is a fetch, not a mutation.
        if (invalidate) inboxRefreshVersion.incrementAndGet()
        if (!refreshScheduled.compareAndSet(false, true)) return
        val awaitingDelay = java.util.concurrent.atomic.AtomicBoolean(true)
        val job = scope.launch {
            try {
                delay(500)
                awaitingDelay.set(false)
                refreshScheduled.set(false)
                if (isActive) refreshConversations()
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                Log.w(TAG, "Inbox refresh remains unconfirmed", error)
            }
        }
        job.invokeOnCompletion {
            // Also runs when cancellation prevents the coroutine body from starting.
            // A completed old request must not clear a newer debounce slot.
            if (awaitingDelay.compareAndSet(true, false)) refreshScheduled.set(false)
        }
    }

    // reads
    override fun observeConversations(query: String): Flow<List<Conversation>> =
        kotlinx.coroutines.flow.combine(conversationDao.observeAll(), draftDao.observeAll()) { rows, drafts ->
            val local = drafts.associate { it.conversationId to it.text }
            rows.filterNot { app.pulse.domain.model.PulseDemo.isDemoConversation(it.id) }.map { row ->
                val conversation = row.toDomain()
                local[conversation.id]?.let { conversation.copy(myDraft = it) } ?: conversation
            }.filter { query.isBlank() || it.title.contains(query, ignoreCase = true) }
        }.withConversationExpiry()

    override fun observeMessages(conversationId: String): Flow<List<Message>> =
        if (app.pulse.domain.model.PulseDemo.isDemoConversation(conversationId)) kotlinx.coroutines.flow.flowOf(emptyList())
        else trackLiveRoom(conversationId,messageDao.observeFor(conversationId).map { rows -> rows.map { it.toDomain() } }.withMessageExpiry())

    override fun observeRiverMessages(conversationId: String, selectedIds: List<String>): Flow<List<Message>> =
        if (app.pulse.domain.model.PulseDemo.isDemoConversation(conversationId)) kotlinx.coroutines.flow.flowOf(emptyList())
        else trackLiveRoom(conversationId,messageDao.observeRiver(conversationId, selectedIds).map { rows -> rows.map { it.toDomain() } }.withMessageExpiry())

    @OptIn(kotlinx.coroutines.ExperimentalCoroutinesApi::class)
    override fun observeThreadReplyCounts(conversationId: String): Flow<Map<String, Int>> =
        messageDao.observeThreadCountInvalidations(conversationId).transformLatest {
            while (true) {
                val now = System.currentTimeMillis()
                val rows = messageDao.liveThreadCounts(conversationId, now)
                emit(rows.associate { it.rootId to it.cnt })
                val next = rows.mapNotNull { it.nextExpiryMs }.filter { it > now }.minOrNull() ?: break
                kotlinx.coroutines.delay((next - now).coerceIn(1L, 30_000L))
            }
        }.distinctUntilChanged()

    override fun observeSignedThreadCounts(conversationId: String, roots: List<String>): Flow<Map<String, Int>> =
        kotlinx.coroutines.flow.flow {
            if (roots.isEmpty() || roots.size > 48 || roots.toSet().size != roots.size) return@flow
            val binding = captureSignedGateway() ?: return@flow
            val owner = binding.account.owner
            kotlinx.coroutines.delay(380)
            while (signedGatewayCurrent(binding) && !dmRetired(conversationId)) {
                val began = android.os.SystemClock.elapsedRealtime()
                val watermark = messageEventClock.get()
                val response = inSignedGateway(binding) { it.threadCounts(owner, conversationId, roots) }
                if (!signedGatewayCurrent(binding) || dmRetired(conversationId)) { emit(emptyMap()); return@flow }
                var wait = 8_000L
                when (response) {
                    is PulseResult.Success -> {
                        val lifetime = (response.value.validForMs - (android.os.SystemClock.elapsedRealtime() - began)).coerceAtLeast(0L)
                        emit(if (lifetime >= 500 && watermark == messageEventClock.get()) response.value.counts else emptyMap())
                        wait = lifetime.coerceAtLeast(500L)
                    }
                    is PulseResult.Failure -> {
                        emit(emptyMap())
                        if (response.status in setOf(401, 403, 404, 410)) return@flow
                    }
                }
                if (watermark == messageEventClock.get()) {
                    kotlinx.coroutines.withTimeoutOrNull(wait) {
                        events().first { event -> when (event) {
                            is PulseEvent.MessageReceived -> event.conversationId == conversationId
                            is PulseEvent.MessageUpdated -> event.conversationId == conversationId
                            is PulseEvent.MessageDeleted -> event.conversationId == conversationId
                            else -> false
                        } }
                    }
                }
                emit(emptyMap())
                kotlinx.coroutines.delay(380)
            }
        }

    override fun observeMessage(conversationId: String, messageId: String): Flow<Message?> =
        messageDao.observeMessage(conversationId, messageId).map { listOfNotNull(it?.toDomain()) }.withMessageExpiry().map { it.firstOrNull() }

    override fun observeThreadWindow(rootId: String, selectedIds: List<String>?): Flow<List<Message>> =
        messageDao.observeThreadWindow(rootId, selectedIds.orEmpty(), selectedIds == null).map { rows -> rows.map { it.toDomain() } }.withMessageExpiry()

    override fun observeThreadMessages(rootId: String): Flow<List<Message>> =
        messageDao.observeThread(rootId).map { rows -> rows.map { it.toDomain() } }.withMessageExpiry()

    override fun observeDrafts(): Flow<Map<String, String>> = recoveringDraftObservation(
        buffers = draftWrites.bufferChanges, database = { draftDao.observeAll() },
        onFailure = { Log.w(TAG, "Draft list observation will retry", it) },
    ) {
        draftMutex.withLock {
            val result = draftDao.all().associate { it.conversationId to it.text }.toMutableMap()
            for (key in draftCheckpoints.scopes().filterNot { it.startsWith("composer-local-edit:v1|") })
                recoverableDraftCheckpoint(key)?.let { result[key] = it.text }
            for ((key, snapshot) in threadDraftBuffers) if (draftVersions[key]?.get() == snapshot.first)
                result[key] = snapshot.second
            result.toMap()
        }
    }

    override suspend fun anuxeveRoomPresence(room: String): Result<app.pulse.protocol.AnuxeveRoomPresence> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        val response = inSignedGateway(binding) { it.anuxeveRoomPresence(binding.account.owner, room) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(response)
    }
    override fun observePresence(): Flow<Set<String>> = onlineIds.asStateFlow()

    override fun observeConnected(): Flow<Boolean> = connectedFlow.asStateFlow()
    override fun canGenerateLiveRoomCaptions(): Boolean = !goLiveMode

    override fun observeRoomRelayConnected(): Flow<Boolean> =
        kotlinx.coroutines.flow.combine(connectedFlow, roomRelayHealth) { session, rooms -> session && rooms != false }
            .distinctUntilChanged()

    override fun observeCallConnected(): Flow<Boolean> = directCallReady.asStateFlow()
    override fun observeGroupCallConnected(): Flow<Boolean> = groupCallReady.asStateFlow()
    override fun callIceServersJson(): String? = if(goLiveMode)goCallIceJson else null
    override fun requiresGroupCallRelay(): Boolean = goLiveMode

    override fun events(): Flow<PulseEvent> = eventsBus.asSharedFlow()
    override fun roomMotionReceipts() = deliveryMotion.asSharedFlow()

    // Mutation authority and GET ordering are different clocks. Merely starting
    // another GET (which may fail) cannot retire a valid pending snapshot.
    private val inboxRefreshVersion = java.util.concurrent.atomic.AtomicLong()
    private val inboxRequestSequence = java.util.concurrent.atomic.AtomicLong()
    private val inboxSnapshotMutex = Mutex()
    private var inboxCommittedRequest = 0L // guarded by inboxSnapshotMutex
    private val foregroundInboxFlightLock = Any()
    private data class ForegroundInboxFlight(
        val signed: SignedGatewayBinding, val read: kotlinx.coroutines.Deferred<Result<Unit>>,
    )
    private var foregroundInboxFlight: ForegroundInboxFlight? = null

    private class InboxChangedDuringRead : IllegalStateException("Inbox changed while refreshing. Retry to reconcile.")


    private class SupersededConversationSnapshot : Exception()

    private fun requireConversationOwner(owner: String, epoch: String) {
        if (viewerId != owner || attachmentSession != epoch) {
            throw kotlinx.coroutines.CancellationException("Conversation response belongs to a retired account session")
        }
    }

    private suspend fun cacheConversation(
        dto: ConversationSummaryDto, owner: String, epoch: String,
        read: ConversationSnapshotFence.Read? = null,
        binding: SignedGatewayBinding? = null,
    ): Conversation {
        fun requireSnapshot() {
            if (binding != null) requireSignedRoomRead(binding)
            requireConversationOwner(owner, epoch)
            if (read != null && !conversationSnapshots.isCurrent(read)) throw SupersededConversationSnapshot()
        }
        val cached = database.withTransaction {
            requireSnapshot()
            if(dmRetired(dto.id))throw SupersededConversationSnapshot()
            kotlin.coroutines.coroutineContext.ensureActive()
            if (read == null) conversationSnapshots.invalidate(dto.id)
            inboxRefreshVersion.incrementAndGet()
            val previous = conversationDao.byId(dto.id)?.toDomain()
            requireSnapshot()
            val mapped = dto.toDomain(owner, previous)
            conversationDao.upsertAll(listOf(ConversationEntity.from(mapped)))
            requireSnapshot() // retirement/supersession during storage => roll back
            kotlin.coroutines.coroutineContext.ensureActive()
            mapped
        }
        requireSnapshot()
        return cached
    }

    /** Re-read once if a local mutation/relay event retired an in-flight snapshot.
     * Do not turn an old pre-join 404 or pre-leave success into current room truth. */
    private suspend fun <T> readConversationSnapshot(
        room: String, original: SignedGatewayBinding? = null,
        project: (ConversationSummaryDto, String) -> Result<T>,
    ): Result<Pair<T, Conversation>> {
        val binding = original ?: captureSignedGateway()
            ?: return Result.failure(IllegalStateException("No signed-in room session"))
        val owner = binding.account.owner
        val epoch = binding.account.epoch
        repeat(2) {
            requireSignedRoomRead(binding)
            val read = conversationSnapshots.beginRead(room)
            val response = inSignedGateway(binding) { it.conversationDetail(room, owner) }
            requireSignedRoomRead(binding)
            if (!conversationSnapshots.isCurrent(read)) return@repeat
            when (response) {
                is PulseResult.Failure -> return Result.failure(apiExceptionOf(response))
                is PulseResult.Success -> {
                    val dto = response.value
                    if (dto.id != room || dto.members.none { it.id == owner }) {
                        return Result.failure(PulseApiException("SERVER", "Room response did not confirm your membership"))
                    }
                    val value = project(dto, owner).getOrElse { return Result.failure(it) }
                    try {
                        val cached = cacheConversation(dto, owner, epoch, read, binding)
                        return Result.success(value to cached)
                    } catch (_: SupersededConversationSnapshot) {
                        // Rollback happened inside Room; retry with the current generation.
                    }
                }
            }
        }
        return Result.failure(PulseApiException("SERVER", "Room settings changed while loading. Refresh and try again."))
    }

    private suspend fun <T> withRoomMutation(
        room: String, binding: SignedGatewayBinding? = null, action: suspend (String, String) -> Result<T>,
    ): Result<T> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        return conversationActionLocks.computeIfAbsent(room) { Mutex() }.withLock {
            requireConversationOwner(owner, epoch)
            if (binding != null) requireSignedRoomRead(binding)
            conversationSnapshots.invalidate(room)
            inboxRefreshVersion.incrementAndGet()
            try {
                val result = action(owner, epoch)
                requireConversationOwner(owner, epoch)
                if (binding != null) requireSignedRoomRead(binding)
                result
            } finally {
                if (viewerId == owner && attachmentSession == epoch &&
                    (binding == null || signedGatewayCurrent(binding))) {
                    conversationSnapshots.invalidate(room)
                    inboxRefreshVersion.incrementAndGet()
                    scheduleConversationsRefresh() // lost replies may still follow committed writes
                }
            }
        }
    }

    override suspend fun refreshConversations(): Result<Unit> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to refresh the inbox."))
        return refreshBoundConversations(binding)
    }

    private suspend fun refreshBoundConversations(
        binding: SignedGatewayBinding, allowed: () -> Boolean = { true },
    ): Result<Unit> {
        fun current() = signedGatewayCurrent(binding)
        fun foregroundCurrent() = current() && foregroundProcess()
        if (!allowed() || !current()) return Result.failure(IllegalStateException("The original inbox gateway changed."))
        // OS-granted cold outbox/badge work has a distinct lifecycle. It uses
        // the same durable commit order, but never joins foreground-only work.
        if (!foregroundProcess()) return readInboxSnapshot(binding, allowed)
        val read = synchronized(foregroundInboxFlightLock) {
            val existing = foregroundInboxFlight
            if (existing != null && !existing.read.isCompleted && existing.signed.account == binding.account &&
                existing.signed.credential == binding.credential) existing.read
            else {
                existing?.read?.cancel()
                scope.async(start = kotlinx.coroutines.CoroutineStart.LAZY) {
                    val first = readInboxSnapshot(binding, ::foregroundCurrent)
                    if (first.exceptionOrNull() is InboxChangedDuringRead && foregroundCurrent()) {
                        readInboxSnapshot(binding, ::foregroundCurrent)
                    } else first
                }.also { foregroundInboxFlight = ForegroundInboxFlight(binding, it) }
            }
        }
        return try {
            val outcome = read.await()
            if (!allowed() || !foregroundCurrent()) Result.failure(IllegalStateException("Inbox refresh left its signed foreground."))
            else outcome
        } finally {
            if (read.isCompleted) synchronized(foregroundInboxFlightLock) {
                if (foregroundInboxFlight?.read === read) foregroundInboxFlight = null
            }
        }
    }

    private suspend fun readInboxSnapshot(
        binding: SignedGatewayBinding, allowed: () -> Boolean,
    ): Result<Unit> {
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!allowed() || !signedGatewayCurrent(binding))
            return Result.failure(IllegalStateException("The original inbox gateway changed."))
        val version = inboxRefreshVersion.get()
        val request = inboxRequestSequence.incrementAndGet()
        val owner = binding.account.owner
        val epoch = binding.account.epoch
        return when (val r = inSignedGateway(binding) { it.conversations(owner) }) {
            is PulseResult.Success -> {
                try {
                    inboxSnapshotMutex.withLock {
                        val accepted = database.withTransaction {
                            requireConversationOwner(owner, epoch)
                            if (!allowed() || !signedGatewayCurrent(binding) || version != inboxRefreshVersion.get()) throw SupersededConversationSnapshot()
                            if (request < inboxCommittedRequest) return@withTransaction false
                            val rows = r.value.conversations.filterNot{dmRetired(it.id)}.map { ConversationEntity.from(it.toDomain(owner)) }
                            conversationDao.clearAllConversations()
                            conversationDao.upsertAll(rows)
                            requireConversationOwner(owner, epoch)
                            if (!allowed() || !signedGatewayCurrent(binding) || version != inboxRefreshVersion.get()) throw SupersededConversationSnapshot()
                            true
                        }
                        // Record only a committed transaction. A failed write or
                        // another request starting must not suppress older work.
                        if (accepted) inboxCommittedRequest = request
                    }
                } catch (_: SupersededConversationSnapshot) {
                    // No canonical projection was accepted for this mutation
                    // epoch. Background callers must retain their retry rather
                    // than reporting a converged inbox from a discarded reply.
                    return Result.failure(InboxChangedDuringRead())
                }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!allowed() || !signedGatewayCurrent(binding))
                    Result.failure(IllegalStateException("The original inbox gateway changed."))
                else if (version != inboxRefreshVersion.get()) Result.failure(InboxChangedDuringRead())
                else Result.success(Unit)
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }
    }

    override suspend fun refreshMessages(conversationId: String, limit: Int): Result<Unit> =
        refreshMessagesWindow(conversationId, limit = limit)

    /** Wave 2 topic-filtered refresh - only rows filed under `topicId`. */
    override suspend fun refreshMessages(conversationId: String, topicId: String?): Result<Unit> =
        refreshMessagesWindow(conversationId, topicId = topicId)

    private val messageRefreshLocks = java.util.concurrent.ConcurrentHashMap<String, Mutex>()

    private fun recoveryKey(owner: String, gateway: String, go: Boolean, room: String): String {
        val scope = listOf(owner, gateway, if (go) "go" else "legacy", room)
            .joinToString("") { "${it.toByteArray(Charsets.UTF_8).size}:$it" }
        val digest = java.security.MessageDigest.getInstance("SHA-256")
            .digest(scope.toByteArray(Charsets.UTF_8))
            .joinToString("") { "%02x".format(it.toInt() and 0xff) }
        return "message-recovery:v1|$digest"
    }

    private suspend fun refreshMessagesWindow(
        conversationId: String,
        limit: Int = 200,
        topicId: String? = null,
        pageBudget: Int = Int.MAX_VALUE,
        onContinuation: () -> Unit = {},
        allowed: () -> Boolean = { true },
    ): Result<Unit> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        val owner = binding.account.owner
        val gateway = binding.account.gateway
        val go = goLiveMode
        fun requireScope() {
            requireSignedRoomRead(binding)
            if (goLiveMode != go || !allowed()) {
                throw kotlinx.coroutines.CancellationException("Recovery gateway or foreground scope changed")
            }
        }
        return messageRefreshLocks.getOrPut(conversationId) { Mutex() }.withLock {
            requireScope()
            if (dmRetired(conversationId)) return@withLock Result.success(Unit)
            val key = recoveryKey(owner, gateway, go, conversationId)
            // Revisit the entire cached range; an edit/delete can affect the
            // oldest cached row, not just messages created since reconnect.
            val from = if (go) messageDao.goRecoveryFloor(conversationId)
                ?: (if (topicId == null && pageBudget != Int.MAX_VALUE) app.pulse.data.remote.CompleteHistory.START else null)
            else messageDao.earliestServerCreatedAt(conversationId)
            var cursor = wave7Dao.get(key)?.json
            val seenCursors = mutableSetOf<String>()
            cursor?.let { seenCursors.add(it) }
            var pages = 0
            do {
                requireScope()
                val watermark = messageFetchFence()
                val syncing = from != null || cursor != null
                val result = inSignedGateway(binding) { bound ->
                    bound.messages(conversationId, limit = limit, topicId = if (!syncing) topicId else null,
                        syncFrom = if (cursor == null) from else null, syncCursor = cursor, expectedOwner = owner)
                }
                requireScope()
                val page = when (result) {
                    is PulseResult.Success -> result.value
                    is PulseResult.Failure -> {
                        if (go && cursor != null && result.status == 400 && result.message == "Invalid sync cursor.") {
                            // A signing-key rotation is an explicit reset, not
                            // permission to discard progress on ordinary I/O failure.
                            database.withTransaction {
                                requireScope()
                                if (wave7Dao.get(key)?.json == cursor) wave7Dao.delete(key)
                                requireScope()
                            }
                        }
                        return@withLock Result.failure(apiExceptionOf(result))
                    }
                }
                if (syncing && page.syncVersion != 1) {
                    return@withLock Result.failure(IllegalStateException("Gateway needs the paged message-sync update"))
                }
                if (page.messages.any { it.conversationId != conversationId || it.id.isBlank() || it.id.startsWith("local_") }) {
                    return@withLock Result.failure(IllegalStateException("Message sync returned an unrelated row"))
                }
                val next = if (syncing && page.hasMore) {
                    page.nextSyncCursor?.takeIf { it.isNotBlank() && seenCursors.add(it) }
                        ?: return@withLock Result.failure(IllegalStateException("Message sync returned a missing/repeated cursor"))
                } else null
                val recovered = messageCacheMutex.withLock {
                    database.withTransaction {
                        kotlin.coroutines.coroutineContext.ensureActive()
                        requireScope()
                        if (dmRetired(conversationId)) return@withTransaction emptyList<Triple<String,Message,Message>>()
                        check(wave7Dao.get(key)?.json == cursor) { "Recovery checkpoint changed" }
                        val stored = cacheFetchedMessagesLocked(page.messages.map { it.toDomain() }, watermark, binding)
                            .associateBy { it.id }
                        val settled = mutableListOf<Triple<String,Message,Message>>()
                        if (go) for (wire in page.messages) {
                            val clientId = wire.sendClientId ?: continue
                            if (wire.senderId != owner) continue
                            val canonical = stored[wire.id] ?: continue
                            if (canonical.authorId != owner || canonical.conversationId != conversationId) continue
                            val queued = outboxDao.byClientId(clientId) ?: continue
                            if (queued.conversationId != conversationId) continue
                            val localId = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId
                            val local = messageDao.byId(localId) ?: continue
                            if (local.authorId != owner || local.conversationId != conversationId) continue
                            // A reused operation ID alone never proves masked delivery.
                            val saved = local.toDomain()
                            val mask = saved.mask
                            val received = wire.mask
                            if (queued.kind == MaskedTextKind || mask != null) {
                                if (queued.kind != MaskedTextKind || mask == null || !mask.isValid() ||
                                    received?.id != mask.id || received?.alias != mask.alias ||
                                    received?.avatar != mask.avatar || wire.anon != true ||
                                    wire.anonAlias != mask.alias || canonical.mask != mask) continue
                            } else if (received != null || canonical.mask != null) {
                                continue
                            }
                            if (reviewedForwardSource(queued.wirePayload) != null) continue
                            val observed = wire.toDomain()
                            val terminal = settlesRetiredThreadExpression(queued.kind, queued.wirePayload, saved, observed,
                                canonical, ThreadExpressionProof(clientId, ThreadExpressionProof.Source.SIGNED_HISTORY))
                            if (!terminal && !matchesStructuredDelivery(queued.kind, queued.wirePayload, saved, observed, canonical)) continue
                            outboxDao.deleteByClientId(clientId)
                            messageDao.deleteById(localId)
                            attachmentConsumptionDao.deleteOutcome(clientId, "queued")
                            // Committed but no longer viewable: settle recovery without delivery motion or success fanout.
                            if (!terminal) settled.add(Triple(clientId,canonical,saved))
                        }
                        requireScope()
                        if (next == null) wave7Dao.delete(key)
                        else wave7Dao.upsert(Wave7CacheEntity(key, next, System.currentTimeMillis()))
                        requireScope()
                        settled
                    }
                }
                requireScope()
                if (dmRetired(conversationId)) break
                for ((clientId, canonical, local) in recovered) {
                    markRoomDelivery(local,canonical)
                    eventsBus.tryEmit(PulseEvent.OutboxFlushed(clientId, canonical))
                }
                if (next == null) break
                cursor = next
                pages++
            } while (pages < pageBudget)
            // The cursor and rows are durable; give the foreground loop a
            // reason to resume soon instead of waiting for a new server change.
            if (pages >= pageBudget && !dmRetired(conversationId)) onContinuation()
            requireScope()
            Result.success(Unit)
        }
    }

    // users / identity
    override suspend fun users(query: String): Result<List<User>> {
        val term = query.trim()
        val binding = captureSignedGateway()
        val reply = if (binding != null) {
            inSignedGateway(binding) { it.users(term, binding.account.owner) }.also { requireSignedRoomRead(binding) }
        } else {
            if (viewerId != null) return Result.failure(IllegalStateException("Sign in to browse the contact directory."))
            api.users(term) // unsigned legacy identity picker, not a native signed directory
        }
        return signedGatewayResult(reply).map { page ->
            page.users.map { it.toDomain() }.filter {
                when {
                    term.isBlank() -> true
                    term.startsWith("@") -> it.handle.startsWith(term.drop(1), ignoreCase = true)
                    else -> it.name.contains(term, ignoreCase = true) || it.handle.contains(term, ignoreCase = true)
                }
            }
        }
    }

    override suspend fun createIdentity(name: String, color: String?, username: String?): Result<User> =
        when (val r = api.createUser(name, color, username)) {
            is PulseResult.Success -> {
                val user = r.value.user
                    ?: return Result.failure(IllegalStateException("Malformed create response"))
                val credential = r.value.token?.takeIf { it.isNotBlank() }
                    ?: return Result.failure(IllegalStateException("The gateway did not issue a session credential"))
                try {
                    sessionTokenStore.save(credential)
                    Result.success(user.toDomain())
                } catch (cancelled: kotlinx.coroutines.CancellationException) {
                    throw cancelled
                } catch (failure: Exception) {
                    Result.failure(IllegalStateException("Could not securely save the session credential", failure))
                }
            }
            is PulseResult.Failure ->
                when {
                    // Definitive live-server verdicts surface untouched -
                    // 409 name clash / username_taken keep the web flows.
                    r.status == 400 || r.status == 409 -> Result.failure(OnboardingError.of(r))
                    // No reachable server → local identity. Onboarding completes
                    // offline; the inbox renders the honest offline state.
                    else -> {
                        offlineUntil = System.currentTimeMillis() + OFFLINE_BACKOFF_MS
                        Result.success(localIdentity(name, color, username))
                    }
                }
        }

    /** Offline identity - stable random id, kept in prefs like a server row. */
    private fun localIdentity(name: String, color: String?, username: String?): User = User(
        id = "local_" + java.util.UUID.randomUUID().toString().replace("-", "").take(12),
        name = name,
        handle = username ?: "",
        color = color ?: "emerald",
    )

    // Only generated Nova rows are disposable. Keep any text the user typed
    // in that local-only room, but do not show or sync it as real chat history.
    private suspend fun removeGeneratedDemoCache(owner: String, epoch: String) {
        val room = app.pulse.domain.model.PulseDemo.CONVERSATION_ID
        database.withTransaction {
            requireConversationOwner(owner, epoch)
            conversationDao.delete(room)
            messageDao.deleteGeneratedDemoMessages(room)
            requireConversationOwner(owner, epoch)
        }
    }

    /**
     * Availability never blocks onboarding: server → static CDN registry →
     * local rules. The worst case (fully offline) still answers in one blink
     * after the backoff, instead of spinning forever like a dead gateway.
     */
    override suspend fun checkHandle(handle: String): Result<HandleCheck> =
        when (val r = api.checkUsername(handle)) {
            is PulseResult.Success ->
                Result.success(HandleCheck(available = r.value.available, suggestion = r.value.suggestion))
            is PulseResult.Failure ->
                // 400 invalid / 409 taken are definitive live-server verdicts -
                // never second-guess them. Anything else (unreachable host,
                // route-less static CDN, 5xx) falls through to the registry.
                if (r.status == 400 || r.status == 409) {
                    Result.failure(OnboardingError.of(r))
                } else {
                    registryOrLocalVerdict(handle)
                }
        }

    /** Fresh registry verdict unless a recent attempt already proved offline. */
    private suspend fun registryOrLocalVerdict(handle: String): Result<HandleCheck> {
        if (System.currentTimeMillis() < offlineUntil) {
            return Result.success(localVerdict(handle))
        }
        return when (val reg = api.fetchHandleRegistry()) {
            is PulseResult.Success -> {
                val claimed = (reg.value.taken + reg.value.reserved).map { it.lowercase() }
                if (handle.lowercase() in claimed) {
                    Result.success(HandleCheck(available = false, suggestion = "${handle}_"))
                } else {
                    Result.success(HandleCheck(available = true, suggestion = null))
                }
            }
            is PulseResult.Failure -> {
                // fully offline - stop paying the timeout on every keystroke
                offlineUntil = System.currentTimeMillis() + OFFLINE_BACKOFF_MS
                Result.success(localVerdict(handle))
            }
        }
    }

    /** Local rules - the last line of defense so onboarding always completes. */
    private fun localVerdict(handle: String): HandleCheck =
        if (handle.lowercase() in BUILT_IN_RESERVED) {
            HandleCheck(available = false, suggestion = "${handle}_")
        } else {
            HandleCheck(available = true, suggestion = null)
        }

    override suspend fun lookupUserByName(name: String): Result<User?> =
        when (val r = api.lookupUserByName(name)) {
            is PulseResult.Success -> Result.success(r.value.toDomain())
            is PulseResult.Failure ->
                // 404 = the name is free - the caller decides what that means
                if (r.kind == PulseResult.Failure.Kind.NOT_FOUND) Result.success(null)
                else Result.failure(OnboardingError.of(r))
        }

    override fun boundProfilePresentation(): PulseRepository? {
        val binding=captureSignedGateway() ?: return null
        val owner=binding.account.owner
        val epoch=binding.account.epoch
        fun active()=foregroundProcess()&&signedGatewayCurrent(binding)
        fun unavailable()=IllegalStateException("Reopen this profile in the original signed-in session.")
        fun matches(dto:ConversationSummaryDto,peer:String,group:Boolean):Boolean{
            val ids=dto.members.map{it.id}
            return dto.id.isNotBlank()&&dto.isSelf!=true&&dto.isGroup==group&&owner in ids&&peer in ids&&
                ids.distinct().size==ids.size&&(group||ids.size==2)
        }
        return object:PulseRepository by this@PulseRepositoryImpl{
            override fun attachmentSessionKey():String?=epoch.takeIf{signedGatewayCurrent(binding)}
            override fun boundProfilePresentation():PulseRepository?=this.takeIf{signedGatewayCurrent(binding)}
            override suspend fun userProfile(userId:String):Result<UserProfile>{
                if(!active())return Result.failure(unavailable())
                val response=inSignedGateway(binding){it.fullUser(userId,owner)}
                return if(active())signedGatewayResult(response).map{it.toUserProfile()} else Result.failure(unavailable())
            }
            override suspend fun blockSnapshot(userId:String):Result<Pair<Boolean,String?>>{
                if(!active())return Result.failure(unavailable())
                val response=inSignedGateway(binding){it.blockState(userId,owner)}
                return if(active())signedGatewayResult(response).map{state->
                    state.blocked to state.blockedAt?.takeIf{state.blocked&&runCatching{java.time.Instant.parse(it)}.isSuccess}
                } else Result.failure(unavailable())
            }
            override suspend fun block(userId:String):Result<Unit>{
                if(!active())return Result.failure(unavailable())
                return section8Intent("block",userId,binding=binding){api,actor,receipt->
                    api.blockUser(userId,actor,receipt.clientId,java.time.Instant.ofEpochMilli(receipt.intentAtMs).toString())
                }.mapCatching{check(it.blocked){"The block changed elsewhere. Review it again."}}.onSuccess { retireProfileAudience() }
            }
            override suspend fun unblockReviewed(userId:String,blockedAt:String):Result<Unit>{
                if(!active())return Result.failure(unavailable())
                return signedGatewayResult(inSignedGateway(binding){it.unblockReviewed(userId,owner,blockedAt)}).map{Unit}
            }
            override suspend fun report(userId:String,reason:String,details:String?):Result<Unit>{
                if(!active())return Result.failure(unavailable())
                return section8Intent("report",userId,payload=buildJsonObject{
                    put("reason",reason)
                    if(details!=null)put("details",details)
                },binding=binding){api,actor,receipt->api.reportUser(userId,actor,reason,details,receipt.clientId)}.map{Unit}
            }
            override suspend fun profileRooms(peer:String):Result<List<Conversation>>{
                if(!active()||peer.isBlank()||peer==owner)return Result.failure(unavailable())
                val result=refreshBoundConversations(binding,::active)
                if(result.isFailure)return Result.failure(requireNotNull(result.exceptionOrNull()))
                if(!active())return Result.failure(unavailable())
                val rows=conversationDao.observeAll().first().map{it.toDomain()}
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if(!active())return Result.failure(unavailable())
                return Result.success(rows.filter{room->
                    val ids=room.members.map{it.id}
                    !room.isSelf&&owner in ids&&peer in ids&&ids.distinct().size==ids.size&&(room.isGroupish||ids.size==2)
                })
            }
            override suspend fun confirmProfileRoom(peer:String,room:String,group:Boolean):Result<Conversation>{
                if(!active()||peer.isBlank()||peer==owner||room.isBlank())return Result.failure(unavailable())
                val review=conversationSnapshots.beginRead(room)
                val result=signedGatewayResult(inSignedGateway(binding){it.conversationDetail(room,owner)})
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if(!active()||!conversationSnapshots.isCurrent(review))return Result.failure(unavailable())
                val dto=result.getOrElse{return Result.failure(it)}
                if(dto.id!=room||!matches(dto,peer,group))return Result.failure(IllegalStateException("Both memberships couldn’t be confirmed."))
                return try{
                    Result.success(cacheConversation(dto,owner,epoch,read=review,binding=binding))
                }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
                 catch(failure:Exception){Result.failure(failure)}
            }
            override suspend fun openProfileDm(peer:String,owns:()->Boolean):Result<Conversation>{
                if(!active()||!owns()||peer.isBlank()||peer==owner)return Result.failure(unavailable())
                val receipt=inSignedGateway(binding){client->
                    if(!active()||!owns()) PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Review the original profile.")
                    else client.createConversation(owner,listOf(peer),false,null)
                }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if(!active()||!owns())return Result.failure(unavailable())
                return when(receipt){
                    is PulseResult.Success->{
                        if(!matches(receipt.value,peer,false))Result.failure(IllegalStateException("Direct chat participants weren’t confirmed."))
                        else try{
                            Result.success(cacheConversation(receipt.value,owner,epoch,binding=binding))
                        }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
                         catch(failure:Exception){Result.failure(failure)}
                    }
                    is PulseResult.Failure->Result.failure(apiExceptionOf(receipt))
                }
            }
        }
    }

    override suspend fun createDm(otherUserId: String): Result<Conversation> = createConversation(listOf(otherUserId), isGroup = false, name = null)
    override suspend fun createGroup(name: String, memberIds: List<String>): Result<Conversation> = createConversation(memberIds, isGroup = true, name = name)

    private suspend fun createConversation(memberIds: List<String>, isGroup: Boolean, name: String?): Result<Conversation> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        val members = (memberIds + owner).distinct().sorted()
        val normalizedName = name?.trim()?.ifBlank { "Group of ${members.size}" }
        val intent = kotlinx.serialization.json.JsonArray((listOf(owner, "conversation-group", normalizedName.orEmpty()) + members).map { JsonPrimitive(it) }).toString()
        if (isGroup) return persistentConversationCreation(intent, owner, epoch,
            send = { api.createConversation(owner, members, true, normalizedName, it) },
            accept = { cacheConversation(it, owner, epoch) })
        val binding=captureSignedGateway()?.takeIf{it.account.owner==owner&&it.account.epoch==epoch}
            ?: return Result.failure(IllegalStateException("Open the original signed-in account to start a direct chat."))
        if(members.size!=2||members.any{it.isBlank()})return Result.failure(IllegalArgumentException("Choose one other person."))
        val reply=inSignedGateway(binding){it.createConversation(owner,memberIds,false,name)}
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        requireSignedRoomRead(binding)
        return when(reply){
            is PulseResult.Success->try{
                Result.success(cacheConversation(reply.value,owner,epoch,binding=binding))
            }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
             catch(failure:Exception){Result.failure(failure)}
            is PulseResult.Failure->Result.failure(apiExceptionOf(reply))
        }
    }

    /** Account/gateway-scoped journal survives cancellation/restart. Clear only
     * after a matching server receipt and the local room have both been accepted. */
    private suspend fun <T, R> persistentConversationCreation(intent: String, owner: String, epoch: String,
        send: suspend (String) -> PulseResult<T>, accept: suspend (T) -> R): Result<R> {
        return try {
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireConversationOwner(owner, epoch)
            val id = prefsLocalStore.beginRoomCreation(intent)
            requireConversationOwner(owner, epoch)
            when (val result = send(id)) {
                is PulseResult.Success -> {
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    requireConversationOwner(owner, epoch)
                    val accepted = accept(result.value)
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    requireConversationOwner(owner, epoch)
                    prefsLocalStore.finishRoomCreation(intent, id)
                    scheduleConversationsRefresh()
                    Result.success(accepted)
                }
                is PulseResult.Failure -> {
                    if (result.status == 410 && result.code == "creation_gone" && result.receiptClientId == id) {
                        requireConversationOwner(owner, epoch)
                        prefsLocalStore.finishRoomCreation(intent, id)
                    }
                    Result.failure(IllegalStateException("${result.kind}: ${result.message}"))
                }
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }
    }

    override suspend fun me(): User? = null // no /me route on the wire yet - viewer lives in prefs

    // writes
    override suspend fun sendMessage(
        conversationId: String,
        body: String,
        replyToId: String?,
        parentId: String?,
        topicId: String?,
        draftToken: app.pulse.domain.model.ComposerDraftToken?,
    ): Result<SendReceipt> = sendTextMessage(conversationId, body, replyToId, parentId, topicId, draftToken)

    private fun notificationReplyBinding(owner: app.pulse.domain.sync.NotificationReplyOwner): SignedGatewayBinding? {
        val scope = captureSignedGateway() ?: return null
        val key = app.pulse.domain.sync.NotificationGateway.key(scope.account.gateway) ?: return null
        return scope.takeIf { owner.gatewayKey != null && owner.matches(scope.account.owner, scope.account.epoch, key) }
    }

    override suspend fun holdNotificationReply(conversationId: String, body: String,
        owner: app.pulse.domain.sync.NotificationReplyOwner, reason: String): Result<Unit> {
        val binding = notificationReplyBinding(owner)
            ?: return Result.failure(IllegalStateException("Open the original account to reply."))
        if (body.isBlank() || body.length > 16_000) return Result.failure(IllegalArgumentException("Reply is too long."))
        val client = java.util.UUID.randomUUID().toString()
        val at = java.time.Instant.now().toString()
        val echo = Message(id = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + client, conversationId = conversationId,
            authorId = owner.userId, authorName = owner.userId, kind = Message.Kind.TEXT, body = body, createdAt = at)
        return runCatching {
            database.withTransaction {
                requireSignedRoomRead(binding)
                check(!dmRetired(conversationId)) { "Conversation retired." }
                messageDao.upsertAll(listOf(MessageEntity.from(echo)))
                outboxDao.insert(OutboxEntity(conversationId = conversationId, clientId = client,
                    content = body, createdAt = at, failureReason = reason.take(180)))
                requireSignedRoomRead(binding)
            }
        }.onFailure { if (it is kotlinx.coroutines.CancellationException) throw it }
    }

    override suspend fun sendNotificationReply(conversationId: String, body: String,
        owner: app.pulse.domain.sync.NotificationReplyOwner): Result<SendReceipt> {
        val text = body.trim()
        if (text.isEmpty() || text.length > app.pulse.domain.usecase.SendMessageUseCase.MAX_LENGTH) {
            return Result.failure(IllegalArgumentException("Reply must contain 1–2000 characters; nothing was sent"))
        }
        return try {
            sendTextMessage(conversationId, text, null, null, null, null, owner)
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            Result.failure(error)
        }
    }

    private suspend fun sendTextMessage(conversationId: String, body: String, replyToId: String?,
        parentId: String?, topicId: String?, draftToken: app.pulse.domain.model.ComposerDraftToken?,
        notificationOwner: app.pulse.domain.sync.NotificationReplyOwner? = null,
    ): Result<SendReceipt> {
        val originalNotificationBinding = notificationOwner?.let(::notificationReplyBinding)
        if (notificationOwner != null && originalNotificationBinding == null) {
            return Result.failure(IllegalStateException("The notification account changed; nothing was queued"))
        }

        if (app.pulse.domain.model.PulseDemo.isDemoConversation(conversationId)) {
            return Result.failure(IllegalStateException("This demo conversation is no longer available"))
        }
        // Optimistic echo FIRST (spec §2 row 2): the bubble appears on the very
        // keystroke-to-send beat, not after the round-trip. The same clientId
        // then either reconciles with the real row, rides the outbox, or is
        // retracted on a definitive failure.
        val owner = notificationOwner?.userId ?: viewerId ?: return Result.failure(IllegalStateException("Sign in before sending"))
        val epoch = originalNotificationBinding?.account?.epoch ?: attachmentSession
        val binding = originalNotificationBinding
            ?: captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch }
        if (draftToken != null && !draftToken.owns(conversationId, owner, parentId)) {
            return Result.failure(IllegalStateException("The composer account changed; nothing was queued"))
        }
        val clientId = java.util.UUID.randomUUID().toString().replace("-", "")
        val nowIso = java.time.OffsetDateTime.now()
            .format(java.time.format.DateTimeFormatter.ISO_OFFSET_DATE_TIME)
        val temp = Message(
            id = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId,
            conversationId = conversationId,
            authorId = owner,
            authorName = owner,
            kind = Message.Kind.TEXT,
            body = body,
            createdAt = nowIso,
            replyToId = replyToId,
            threadRootId = parentId,
            topicId = if (parentId == null) topicId else null,
        )
        persistComposerSend(draftToken) {
            requireConversationOwner(owner, epoch)
            requireNamedMaskClear(owner, conversationId, binding?.account?.gateway ?: api.recoveryGateway())
            if (originalNotificationBinding != null) requireSignedRoomRead(originalNotificationBinding)
            check(parentId == null || !threadIsDenied(parentId)) { "This thread is unavailable. Your draft is still saved." }
            check(!dmRetired(temp.conversationId)){"Conversation retired"}
            messageDao.upsertAll(listOf(MessageEntity.from(temp)))
            outboxDao.insert(OutboxEntity(
                conversationId = conversationId, clientId = clientId, content = body, createdAt = nowIso,
            ))
            if (originalNotificationBinding != null) requireSignedRoomRead(originalNotificationBinding)
        }
        return sendPersistedNowOrQueue(temp, clientId, epoch, binding) { bound ->
            bound.sendMessage(
                conversationId = conversationId,
                senderId = owner,
                content = body,
                clientId = clientId,
                replyToId = replyToId,
                // THREAD REPLY rides `parentId` - NEVER conflated with replyToId (spec §1.1).
                parentId = parentId,
                // Wave 2 topic filing (spec §1 row 10): never on thread replies.
                topicId = if (parentId == null) topicId else null,
            )
        }
    }

    /**
     * REM-A - rich TEXT-kind send (F-MS-17/24/23): carries the incognito flag
     * (group-only server-side) and the sticker/effects payload blob. Optimistic
     * echo + offline-outbox semantics mirror [sendMessage] exactly.
     */
    override suspend fun sendRichMessage(
        conversationId: String,
        body: String,
        kind: String,
        payload: String?,
        anon: Boolean,
        anonAliasPreview: String?,
        replyToId: String?,
        parentId: String?,
        topicId: String?,
        draftToken: app.pulse.domain.model.ComposerDraftToken?,
    ): Result<SendReceipt> {
        if (app.pulse.domain.model.PulseDemo.isDemoConversation(conversationId)) {
            return Result.failure(IllegalStateException("This demo conversation is no longer available"))
        }
        if (kind !in setOf("text", "image", "audio", "file", "sticker", "location", "poll")) {
            return Result.failure(IllegalArgumentException("Unsupported message kind"))
        }
        val richPayload = payload?.let {
            runCatching { PulseJson.parseToJsonElement(it) as? kotlinx.serialization.json.JsonObject }.getOrNull()
                ?: return Result.failure(IllegalArgumentException("Message payload must be a JSON object"))
        }
        val owner = viewerId ?: return Result.failure(IllegalStateException("Sign in before sending"))
        val epoch = attachmentSession
        val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch }
        if (draftToken != null && !draftToken.owns(conversationId, owner, parentId)) {
            return Result.failure(IllegalStateException("The composer account changed; nothing was queued"))
        }
        val wireTreatment = if (kind == "text" && !anon) app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(payload) else null
        val threadExpression = if (parentId == null) null else {
            (richPayload?.get("effect") as? kotlinx.serialization.json.JsonPrimitive)
                ?.takeIf { it.isString }?.content?.takeIf(::isReviewedThreadExpressionEffect)
        }
        val typedThreadExpression = threadExpression != null && threadExpression != "emoji_pop"
        if (threadExpression != null && (wireTreatment != threadExpression || replyToId != null || topicId != null ||
                (draftToken != null) != typedThreadExpression)) {
            return Result.failure(IllegalArgumentException("Review this thread effect again. Nothing was queued."))
        }
        fun requireCurrentThreadExpressionDraft() {
            if (!typedThreadExpression) return
            val reviewed = checkNotNull(draftToken)
            check(draftVersions[reviewed.storageKey]?.get() == reviewed.revision) {
                "The thread draft changed. Review the reply again. Nothing was queued."
            }
        }
        val clientId = java.util.UUID.randomUUID().toString().replace("-", "")
        val nowIso = java.time.OffsetDateTime.now()
            .format(java.time.format.DateTimeFormatter.ISO_OFFSET_DATE_TIME)
        val temp = Message(
            id = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId,
            conversationId = conversationId,
            authorId = owner,
            authorName = viewerId ?: "",
            kind = Message.Kind.TEXT,
            body = body,
            createdAt = nowIso,
            replyToId = replyToId,
            threadRootId = parentId,
            topicId = if (parentId == null) topicId else null,
            anon = anon,
            // R3-B item 4 - the optimistic row wears the deterministic alias
            // the server will store (web optimistic-mask parity).
            anonAlias = anonAliasPreview.takeIf { anon },
        )
        persistComposerSend(draftToken, wireTreatment, requiresCurrentThreadDraft = typedThreadExpression) {
            requireConversationOwner(owner, epoch)
            if (parentId != null) {
                check(!threadIsDenied(parentId) && app.pulse.domain.sync.threadRootAvailable(
                    messageDao.byId(parentId)?.toDomain(), conversationId, parentId)) {
                    "This thread is unavailable. Your draft is still saved."
                }
            }
            check(!dmRetired(temp.conversationId)){"Conversation retired"}
            requireNamedMaskClear(owner, conversationId, binding?.account?.gateway ?: api.recoveryGateway())
            requireCurrentThreadExpressionDraft()
            messageDao.upsertAll(listOf(MessageEntity.from(temp.copy(payload = payload)).copy(kind = if (kind == "audio") "VOICE" else kind.uppercase(java.util.Locale.ROOT))))
            // DAO work can suspend inside this transaction. A stale review rolls back its echo too.
            requireCurrentThreadExpressionDraft()
            outboxDao.insert(OutboxEntity(
                conversationId = conversationId, clientId = clientId, content = body, createdAt = nowIso,
                kind = kind, wirePayload = payload,
            ))
        }
        return sendPersistedNowOrQueue(temp.copy(payload = payload, kind = kindOf(kind)), clientId, epoch, binding,
            requiresExactClientId = threadExpression != null) { bound ->
            bound.sendMessage(
                conversationId = conversationId,
                senderId = owner,
                content = body,
                clientId = clientId,
                replyToId = replyToId,
                parentId = parentId,
                kind = kind,
                topicId = if (parentId == null) topicId else null,
                anon = anon.takeIf { it },
                payload = richPayload,
            )
        }
    }

    // Bound live state reads and local changes are ordered per room. A paged
    // archive neither waits for these requests nor writes the privacy hold.
    private val ownedMaskStateLanes = Array(16) { Mutex() }
    private fun ownedMaskStateLane(room: String): Mutex = ownedMaskStateLanes[room.hashCode() and 15]

    override suspend fun ownedMaskSessions(roomId: String, before: String?, pendingStart: String?) =
        if (before == null) ownedMaskStateLane(roomId).withLock {
            readOwnedMasks(roomId, before, pendingStart)
        } else readOwnedMasks(roomId, before, pendingStart)

    private suspend fun readOwnedMasks(roomId: String, before: String?, pendingStart: String?) =
        ownedMaskRequest(roomId) { bound, owner ->
            val epoch = attachmentSession
            val page = bound.maskSessions(roomId, owner, before, pendingStart).confirmedMaskResult()
            val sessions = checkNotNull(page.sessions)
            check(sessions.size <= 30 && sessions.count { it.endedAt == null } <= (if (before == null) 1 else 0) &&
                sessions.distinctBy { it.id }.size == sessions.size && sessions.none { it.id == before } &&
                (page.nextBefore == null || (sessions.size == 30 && page.nextBefore == sessions.last().id))) {
                "Mask history could not be confirmed."
            }
            val verified = sessions.map { it.ownedMaskSession(roomId, owner) }
            // Only a recognized v2 recent page proves absence. A versionless,
            // disabled fallback can confirm a positive but must not clear a hold.
            val knownActiveHold = before == null && reconcileKnownMaskHold(
                bound, owner, epoch, roomId,
                when {
                    verified.any { !it.ended } -> true
                    page.maskVersion == "2" -> false
                    else -> null
                },
            )
            app.pulse.domain.model.OwnedMaskPage(
                verified, page.nextBefore,
                transportAvailable = page.transportAvailable == true, retiredStartClientId = page.retiredStartClientId,
                audienceEligible = page.transportAvailable == true && page.audienceEligible == true,
                knownActiveHold = knownActiveHold,
            )
        }

    private fun knownMaskHoldKey(owner: String, room: String, origin: String): String {
        val gateway = checkNotNull(app.pulse.domain.sync.NotificationGateway.canonical(origin)) {
            "Confirm the original chat gateway before sending."
        }
        return "known-mask-active:v1|" + recoveryKey(owner, gateway, true, room)
    }

    private suspend fun reconcileKnownMaskHold(bound: PulseApi, owner: String, epoch: String, room: String, active: Boolean?): Boolean {
        val key = knownMaskHoldKey(owner, room, bound.recoveryGateway())
        return database.withTransaction {
            requireConversationOwner(owner, epoch)
            check(api.authenticatedBindingMatches(bound) && !dmRetired(room)) { "The original signed-in group changed." }
            val held = when (active) {
                true -> {
                    wave7Dao.upsert(Wave7CacheEntity(key, "1", System.currentTimeMillis()))
                    true
                }
                false -> {
                    wave7Dao.delete(key)
                    false
                }
                null -> wave7Dao.get(key) != null
            }
            requireConversationOwner(owner, epoch)
            check(api.authenticatedBindingMatches(bound)) { "The original signed-in group changed." }
            held
        }
    }

    private suspend fun hasKnownMaskHold(owner: String, room: String, origin: String): Boolean =
        room.startsWith("g_") && wave7Dao.get(knownMaskHoldKey(owner, room, origin)) != null

    override suspend fun knownActiveOwnedMask(roomId: String): Result<Boolean> = try {
        val owner = checkNotNull(viewerId)
        val epoch = attachmentSession
        val gateway = api.recoveryGateway()
        requireConversationOwner(owner, epoch)
        val active = hasKnownMaskHold(owner, roomId, gateway)
        requireConversationOwner(owner, epoch)
        check(api.recoveryGateway() == gateway) { "The original chat gateway changed." }
        Result.success(active)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    private fun ownedMaskStartPrefix(owner: String) = maskStartJournalPrefix(owner)
    private fun ownedMaskStartKey(owner: String, room: String) = ownedMaskStartPrefix(owner) + room

    private suspend fun hasPendingMaskStart(owner: String, room: String) =
        room.startsWith("g_") && wave7Dao.get(ownedMaskStartKey(owner, room)) != null

    private suspend fun requireResolvedMaskStart(owner: String, room: String) {
        check(!hasPendingMaskStart(owner, room)) { "Confirm the pending mask change in this chat before sending." }
    }

    private suspend fun requireNamedMaskClear(owner: String, room: String, origin: String = api.recoveryGateway()) {
        requireResolvedMaskStart(owner, room)
        check(!hasKnownMaskHold(owner, room, origin)) {
            "Refresh or end your mask in this chat before sending under your name. Nothing was queued."
        }
    }

    private fun validPendingMaskStart(avatar: String, clientId: String) =
        avatar in setOf("hare", "heron", "moth", "fox") &&
            clientId.matches(Regex("[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}"))

    override suspend fun pendingOwnedMaskStart(roomId: String): Result<Pair<String, String>?> = try {
        val owner = checkNotNull(viewerId)
        val epoch = attachmentSession
        requireConversationOwner(owner, epoch)
        val raw = wave7Dao.get(ownedMaskStartKey(owner, roomId))?.json
        requireConversationOwner(owner, epoch)
        Result.success(raw?.let {
            val avatar = it.substringBefore('|')
            val operation = it.substringAfter('|', "")
            check(validPendingMaskStart(avatar, operation)) { "Mask journal could not be read." }
            avatar to operation
        })
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    override suspend fun finishOwnedMaskStart(roomId: String, avatar: String, clientId: String): Result<Unit> = try {
        val owner = checkNotNull(viewerId)
        val epoch = attachmentSession
        require(validPendingMaskStart(avatar, clientId))
        database.withTransaction {
            requireConversationOwner(owner, epoch)
            val key = ownedMaskStartKey(owner, roomId)
            val raw = "$avatar|$clientId"
            check(wave7Dao.get(key)?.json == raw) { "The saved mask change was superseded." }
            wave7Dao.acknowledgeReadIntent(key, raw)
            requireConversationOwner(owner, epoch)
        }
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    override suspend fun startOwnedMask(roomId: String, avatar: String, clientId: String) =
        ownedMaskStateLane(roomId).withLock { startOwnedMaskInLane(roomId, avatar, clientId) }

    private suspend fun startOwnedMaskInLane(roomId: String, avatar: String, clientId: String) =
        ownedMaskRequest(roomId) { bound, owner ->
            require(validPendingMaskStart(avatar, clientId)) { "Choose a mask before starting." }
            val epoch = attachmentSession
            val key = ownedMaskStartKey(owner, roomId)
            val raw = "$avatar|$clientId"
            database.withTransaction {
                requireConversationOwner(owner, epoch)
                wave7Dao.insertReadIntent(Wave7CacheEntity(key, raw, System.currentTimeMillis()))
                check(wave7Dao.get(key)?.json == raw) { "Refresh the previous mask change before retrying." }
                requireConversationOwner(owner, epoch)
            }
            requireConversationOwner(owner, epoch)
            check(api.authenticatedBindingMatches(bound)) { "Your signed-in session changed." }
            val result = bound.startMask(roomId, owner, avatar, clientId)
            if (result is PulseResult.Failure &&
                ((result.code == "mask_audience" && result.status in setOf(403, 409)) ||
                    (result.code == "mask_start_conflict" && result.status == 409))) {
                throw app.pulse.domain.model.MaskStartRefusal(
                    result.message ?: "Mask selection refused. Refresh before choosing a mask.",
                )
            }
            val session = result.confirmedMaskResult()
            // Write the confirmed hold before the start journal can be resolved.
            // An ended retry never clears it; only the next signed recent page can.
            session.ownedMaskSession(roomId, owner).also {
                if (!it.ended) reconcileKnownMaskHold(bound, owner, epoch, roomId, true)
            }
        }

    override suspend fun endOwnedMask(selection: app.pulse.domain.model.OwnedMaskSelection, reveal: Boolean) =
        ownedMaskStateLane(selection.roomId).withLock { endOwnedMaskInLane(selection, reveal) }

    private suspend fun endOwnedMaskInLane(selection: app.pulse.domain.model.OwnedMaskSelection, reveal: Boolean) =
        ownedMaskRequest(selection.roomId) { bound, owner ->
            require(owner == selection.ownerId && selection.presentation.isValid()) {
                "Return to the original account and group."
            }
            val response = bound.endMask(selection.roomId, owner, selection.presentation.id, reveal).confirmedMaskResult()
            check(response.ownedMask(selection.roomId, owner) == selection) { "The updated mask was not confirmed." }
        }

    private fun app.pulse.protocol.NativeMaskSessionDto.ownedMaskSession(room: String, owner: String) =
        app.pulse.domain.model.OwnedMaskSession(ownedMask(room, owner), endedAt != null, revealedAt != null)
            .also { check(!it.revealed || it.ended) }

    private fun app.pulse.protocol.NativeMaskSessionDto.ownedMask(room: String, owner: String) =
        app.pulse.domain.model.OwnedMaskSelection(room, owner,
            app.pulse.domain.model.MessageMask(id, alias, avatar).also { check(it.isValid()) })

    private fun <T> PulseResult<T>.confirmedMaskResult(): T = when (this) {
        is PulseResult.Success -> value
        is PulseResult.Failure -> throw IllegalStateException("The mask state could not be confirmed. Try again.")
    }

    private suspend fun <T> ownedMaskRequest(
        room: String,
        request: suspend (PulseApi, String) -> T,
    ): Result<T> = try {
        val owner = checkNotNull(viewerId) { "Sign in to use Mask Mode." }
        val epoch = attachmentSession
        require(room.matches(Regex("g_[A-Za-z0-9_-]{1,126}"))) { "Mask Mode is available in eligible groups." }
        val conversation = conversationDao.byId(room)?.toDomain()
        check(conversation != null && conversation.kind == app.pulse.domain.model.Conversation.Kind.GROUP &&
            owner in conversation.memberIds && !dmRetired(room)) { "Refresh the group and try again." }
        requireConversationOwner(owner, epoch)
        val bound = checkNotNull(api.boundAuthenticatedClient()) { "Sign in to use Mask Mode." }
        requireConversationOwner(owner, epoch)
        val result = request(bound, owner)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        requireConversationOwner(owner, epoch)
        check(api.authenticatedBindingMatches(bound)) { "Your signed-in session changed. Refresh the group." }
        Result.success(result)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    override suspend fun reportMaskedMessage(
        roomId: String, messageId: String, maskId: String, content: String, reason: String,
    ): Result<Unit> = ownedMaskRequest(roomId) { bound, owner ->
        bound.reportMaskedMessage(roomId, owner, messageId, maskId, content, reason).confirmedMaskResult()
    }

    override suspend fun readMaskRevealProofs(
        roomId: String,
        references: List<app.pulse.protocol.NativeMaskRevealReference>,
    ): Result<List<app.pulse.protocol.NativeMaskRevealProof>> = ownedMaskRequest(roomId) { bound, owner ->
        if (references.isEmpty()) return@ownedMaskRequest emptyList()
        val epoch = attachmentSession
        val proofs = bound.maskRevealProofs(roomId, owner, references).confirmedMaskResult()
        // No name or account ID from a reveal response belongs in Room.
        // Check the current cached membership again after the network wait.
        database.withTransaction {
            requireConversationOwner(owner, epoch)
            check(api.authenticatedBindingMatches(bound) && !dmRetired(roomId)) { "Refresh the current group." }
            val room = conversationDao.byId(roomId)?.toDomain()
            check(room != null && room.kind == app.pulse.domain.model.Conversation.Kind.GROUP && owner in room.memberIds) {
                "Group membership changed."
            }
        }
        proofs
    }

    override suspend fun enqueueMaskedText(
        selection: app.pulse.domain.model.OwnedMaskSelection,
        body: String,
        draftToken: app.pulse.domain.model.ComposerDraftToken?,
    ): Result<SendReceipt> = try {
        val owner = checkNotNull(viewerId) { "Sign in before sending." }
        val epoch = attachmentSession
        val room = selection.roomId
        val mask = selection.presentation
        val origin = api.recoveryGateway()
        require(selection.ownerId == owner && mask.isValid() && room.matches(Regex("g_[A-Za-z0-9_-]{1,126}")) &&
            origin.isNotBlank()) { "Return to the account and group that own this mask." }
        require(draftToken == null || draftToken.owns(room, owner, null)) { "Your original draft is still saved." }
        val content = body.trim()
        require(content.isNotBlank() && Character.codePointCount(content, 0, content.length) <= 8000) { "Enter a valid text message." }
        val clientId = java.util.UUID.randomUUID().toString()
        val temp = Message(
            id = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId, conversationId = room,
            authorId = owner, authorName = mask.alias, kind = Message.Kind.TEXT, body = content,
            createdAt = java.time.Instant.now().toString(), mask = mask, anon = true, anonAlias = mask.alias,
        )
        val intent = kotlinx.serialization.json.buildJsonObject {
            put("maskSessionId", kotlinx.serialization.json.JsonPrimitive(mask.id))
            put("origin", kotlinx.serialization.json.JsonPrimitive(origin))
        }.toString()
        persistComposerSend(draftToken) {
            requireConversationOwner(owner, epoch)
            requireResolvedMaskStart(owner, room)
            check(api.recoveryGateway() == origin) { "The message gateway changed; nothing was queued." }
            val conversation = conversationDao.byId(room)?.toDomain()
            check(conversation != null && conversation.kind == app.pulse.domain.model.Conversation.Kind.GROUP &&
                owner in conversation.memberIds && !dmRetired(room)) { "Refresh this group before sending." }
            messageDao.upsertAll(listOf(MessageEntity.from(temp)))
            outboxDao.insert(OutboxEntity(conversationId = room, clientId = clientId, content = content,
                createdAt = temp.createdAt, kind = MaskedTextKind, wirePayload = intent))
            requireConversationOwner(owner, epoch)
        }
        eventsBus.tryEmit(PulseEvent.OutboxQueued(clientId, room))
        scope.launch {
            try { flushOutbox() }
            catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (error: Exception) { Log.w(TAG, "Masked message remains queued", error); scheduleSelfHeal() }
        }
        Result.success(SendReceipt(message = temp, streak = null))
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    private suspend fun attemptMaskedOutbox(
        row: OutboxEntity, stored: MessageEntity, owner: String, epoch: String,
    ): Result<Message> {
        val queued = stored.toDomain()
        val intent = runCatching {
            PulseJson.parseToJsonElement(row.wirePayload.orEmpty()) as? kotlinx.serialization.json.JsonObject
        }.getOrNull()
        fun string(key: String): String? = (intent?.get(key) as? kotlinx.serialization.json.JsonPrimitive)
            ?.takeIf { it.isString }?.content
        val mask = queued.mask
        val maskId = string("maskSessionId")
        val origin = string("origin")
        if (intent?.keys != setOf("maskSessionId", "origin") || mask == null || mask.id != maskId ||
            origin.isNullOrBlank() || row.uploadKey != null || row.content != queued.body ||
            queued.kind != Message.Kind.TEXT || queued.replyToId != null || queued.threadRootId != null ||
            queued.topicId != null || queued.payload != null || queued.imagePath != null ||
            queued.audioPath != null || queued.filePath != null || queued.viewOnce ||
            !row.conversationId.matches(Regex("g_[A-Za-z0-9_-]{1,126}"))
        ) return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Saved mask intent is invalid. Nothing was sent."))
        if (outboxDao.pendingByClientId(row.clientId) != row) {
            return Result.failure(OutboxDeliveryException(OutboxFailureClass.RETRY, "The queued mask operation changed."))
        }
        requireConversationOwner(owner, epoch)
        val credential = sessionTokenStore.cached
        if (credential.isNullOrBlank() || sessionTokenStore.invalidated.value || api.recoveryGateway() != origin) {
            return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP,
                "Return to the original signed-in gateway, then retry from your outbox."))
        }
        if (hasPendingMaskStart(owner, row.conversationId)) return maskStartHeld()
        return when (val response = api.sendMaskedText(row.conversationId, owner, row.content,
            row.clientId, mask.id, origin, credential)) {
            is PulseResult.Success -> {
                requireConversationOwner(owner, epoch)
                val message = response.value.messageOrThrow()
                // Even after reveal, the durable acknowledgement uses the original alias.
                if (message.mask != mask) return Result.failure(
                    OutboxDeliveryException(OutboxFailureClass.RETRY, "The mask receipt is unconfirmed."))
                Result.success(message.copy(mask = mask, anon = true, anonAlias = mask.alias,
                    authorName = mask.alias, senderColor = null, readByMembershipIds = emptyList()))
            }
            is PulseResult.Failure -> {
                requireConversationOwner(owner, epoch)
                holdMessageRetries(response, row.conversationId)
                Result.failure(OutboxDeliveryException(response.outboxFailureClass(messageEndpoint = true),
                    response.message ?: "Masked delivery was not confirmed."))
            }
        }
    }

    private fun composerTreatmentKey(owner: String, gateway: String, room: String) =
        "composer-treatment:v1|${owner.length}:$owner|${gateway.length}:$gateway|$room"

    private fun decodeComposerTreatment(raw: String): app.pulse.domain.model.ComposerTreatment {
        val choice = app.pulse.domain.model.ComposerTreatment(raw.substringBefore('|'), raw.substringAfter('|', ""))
        check(choice.valid()) { "Interactive draft choice could not be read." }
        return choice
    }

    override suspend fun savedComposerTreatment(scope: app.pulse.domain.push.PushRegistrationScope, room: String):
        Result<app.pulse.domain.model.ComposerTreatment?> = try {
        check(pushRegistrationScope() == scope && room.isNotBlank() && !dmRetired(room)) { "The composer is no longer available." }
        val raw = wave7Dao.get(composerTreatmentKey(scope.owner, scope.gateway, room))?.json
        check(pushRegistrationScope() == scope) { "The composer account changed." }
        Result.success(raw?.let(::decodeComposerTreatment))
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (failure: Exception) { Result.failure(failure) }

    override suspend fun changeComposerTreatment(scope: app.pulse.domain.push.PushRegistrationScope, room: String,
        expected: app.pulse.domain.model.ComposerTreatment?,
        replacement: app.pulse.domain.model.ComposerTreatment?,
    ): Result<Unit> = try {
        require(room.isNotBlank() && (expected?.valid() != false) && (replacement?.valid() != false))
        database.withTransaction {
            check(pushRegistrationScope() == scope && !dmRetired(room)) { "The review no longer belongs to this chat." }
            val key = composerTreatmentKey(scope.owner, scope.gateway, room)
            val row = wave7Dao.get(key)
            check(row?.json?.let(::decodeComposerTreatment) == expected) { "Another composer changed this effect. Review the saved choice." }
            if (replacement != null) {
                wave7Dao.upsert(app.pulse.data.local.Wave7CacheEntity(key, "${replacement.effect}|${replacement.id}", System.currentTimeMillis()))
            } else if (row != null) {
                wave7Dao.acknowledgeReadIntent(key, row.json)
            }
            check(pushRegistrationScope() == scope) { "The composer account changed." }
        }
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (failure: Exception) { Result.failure(failure) }

    /** Queue + explicit draft clear commit together; late journal writes share this lock. */
    private suspend fun persistComposerSend(
        token: app.pulse.domain.model.ComposerDraftToken?, wireTreatment: String? = null,
        requiresCurrentThreadDraft: Boolean = false, write: suspend () -> Unit,
    ) {
        draftMutex.withLock {
            // Cancellation after SQLite commit must not skip the in-memory fence:
            // old journal tasks intentionally outlive the composing UI.
            kotlinx.coroutines.withContext(kotlinx.coroutines.NonCancellable) {
                val counter = token?.let { draftVersions[it.storageKey] }
                fun currentDraftRevision() = token != null && counter?.get() == token.revision
                val consume = currentDraftRevision()
                var consumedDraft = false
                database.withTransaction {
                    // A known interactive draft must not silently become text or a masked send
                    // after a reconnect, stale composer, or second window changed its choice.
                    val root = token?.takeIf { it.parentId == null }
                    val treatment = root?.let {
                        val gateway = api.recoveryGateway()
                        check(it.localGateway == null || it.localGateway == gateway) { "The composer gateway changed. Nothing was queued." }
                        if (gateway.isBlank()) null else wave7Dao.get(composerTreatmentKey(it.ownerId, gateway, it.conversationId))
                    }
                    if (treatment != null || token?.reviewedTreatmentId != null) {
                        val choice = treatment?.json?.let(::decodeComposerTreatment)
                        check(consume && root != null && choice != null &&
                            root.reviewedTreatmentId == choice.id && wireTreatment == choice.effect) {
                            "Review the saved interactive draft before sending. Nothing was queued."
                        }
                    }
                    write()
                    // A reviewed thread effect must not clear a draft edited while its echo/outbox writes suspend.
                    if (consume && (!requiresCurrentThreadDraft || currentDraftRevision())) {
                        persistDraftWithMirror(checkNotNull(token).storageKey, "")
                        if (treatment != null) wave7Dao.acknowledgeReadIntent(treatment.key, treatment.json)
                        consumedDraft = true
                    }
                }
                if (consumedDraft) {
                    val consumed = checkNotNull(token)
                    threadDraftBuffers.computeIfPresent(consumed.storageKey) { _, buffered ->
                        buffered.takeIf { it.first > consumed.revision }
                    }
                    if (counter?.compareAndSet(consumed.revision, consumed.revision + 1) == true && consumed.parentId == null) {
                        scope.launch { mirrorDraft(consumed.conversationId, "", consumed.revision + 1) }
                    }
                }
            }
        }
    }

    override fun captureDraftToken(conversationId: String): app.pulse.domain.model.ComposerDraftToken? {
        val owner = viewerId ?: return null
        val counter = draftVersions.getOrPut(conversationId) { java.util.concurrent.atomic.AtomicLong() }
        return app.pulse.domain.model.ComposerDraftToken(conversationId, owner, counter.get(),
            localGateway = api.recoveryGateway().takeIf { it.isNotBlank() })
    }

    private suspend fun sendPersistedNowOrQueue(
        temp: Message,
        clientId: String,
        deliveryEpoch: String,
        binding: SignedGatewayBinding?,
        requiresExactClientId: Boolean = false,
        send: suspend (PulseApi) -> PulseResult<app.pulse.protocol.MessageSendEnvelopeDto>,
    ): Result<SendReceipt> {
        requireConversationOwner(temp.authorId, deliveryEpoch)
        if(dmRetired(temp.conversationId))return Result.failure(IllegalStateException("Conversation retired"))
        val immediate = try {
            outboxRetryJournal.restore(temp.authorId)
            dispatchGate.tryImmediate(
                isHead = {
                    binding != null && signedGatewayCurrent(binding) &&
                        outboxDao.allForOwner(temp.authorId, dispatchGate.blockedConversations().toList()).firstOrNull()?.clientId == clientId
                },
                conversationId = temp.conversationId,
            ) {
                if (temp.threadRootId?.let { threadIsDenied(it) } == true) {
                    val reason = "Thread access was refused. Reopen the thread before retrying this saved reply."
                    dropOutboxEntry(clientId, reason, binding)
                    return@tryImmediate Result.failure<SendReceipt>(IllegalStateException(reason))
                }
                if (hasPendingMaskStart(temp.authorId, temp.conversationId)) {
                    eventsBus.tryEmit(PulseEvent.OutboxQueued(clientId, temp.conversationId))
                    return@tryImmediate Result.success(SendReceipt(message = temp, streak = null))
                }
                val original = checkNotNull(binding)
                requireSignedRoomRead(original)
                val watermark = messageFetchFence()
                val response = inSignedGateway(original, send)
                requireSignedRoomRead(original)
                when (response) {
                    is PulseResult.Success -> {
                        check(!requiresExactClientId || response.value.message?.sendClientId == clientId) {
                            "The thread effect receipt wasn't confirmed."
                        }
                        val receipt = response.value.toReceipt()
                        val proof = if (requiresExactClientId)
                            ThreadExpressionProof(clientId, ThreadExpressionProof.Source.SEND_ACK) else null
                        val retained = commitSendAcknowledgement(clientId, receipt.message, temp.conversationId,
                            temp.authorId, deliveryEpoch, original, watermark, proof)
                        scheduleConversationsRefresh()
                        Result.success(receipt.copy(message = retained))
                    }
                    is PulseResult.Failure -> {
                        holdMessageRetries(response, temp.conversationId)
                        if (response.outboxFailureClass() == OutboxFailureClass.DROP) {
                            dropOutboxEntry(clientId, response.message ?: "Message rejected", original)
                            Result.failure(apiExceptionOf(response))
                        } else {
                            scheduleSelfHeal()
                            if (response.outboxFailureClass(messageEndpoint = true) == OutboxFailureClass.ROOM_RETRY) {
                                scope.launch { runCatching { flushOutbox() }.onFailure { scheduleSelfHeal() } }
                            }
                            eventsBus.tryEmit(PulseEvent.OutboxQueued(clientId, temp.conversationId))
                            Result.success(SendReceipt(message = temp, streak = null))
                        }
                    }
                }
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            // An unknown response or failed local ACK write is not proof of
            // rejection. The committed operation must retry under its SAME ID.
            Log.w(TAG, "Message acknowledgement is unconfirmed; retained for retry", error)
            null
        } finally {
            if (viewerId == temp.authorId) scheduleSelfHeal()
        }
        requireConversationOwner(temp.authorId, deliveryEpoch)
        if (immediate != null) return immediate
        eventsBus.tryEmit(PulseEvent.OutboxQueued(clientId, temp.conversationId))
        // Bytes/metadata are already durable. Never wait for a large upload to
        // finish before acknowledging that the next text is safely queued.
        scope.launch {
            try { flushOutbox() } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) { Log.w(TAG, "Message remains queued", error); scheduleSelfHeal() }
        }
        return Result.success(SendReceipt(message = temp, streak = null))
    }

    private suspend fun holdMessageRetries(failure: PulseResult.Failure, conversationId: String? = null) {
        if (failure.status == 429 || failure.kind == PulseResult.Failure.Kind.RATE_LIMITED ||
            (failure.status == 503 && failure.retryAfter != null)) {
            val room = conversationId.takeIf { failure.status == 429 && failure.code == "slow_mode" }
            val owner = checkNotNull(viewerId) { "Account ended before retry admission could be saved" }
            outboxRetryJournal.hold(owner, failure.retryAfter, room)
        }
    }

    /** Legacy error text (`"KIND: message"`) + the typed retryAfter carrier. */
    private fun apiExceptionOf(f: PulseResult.Failure): PulseApiException = PulseApiException(
        kind = f.kind.name,
        message = f.message?.let { "${f.kind.name}: $it" } ?: f.kind.name,
        status = f.status,
        retryAfter = f.retryAfter,
        code = f.code,
    )

    // R5-B - send-envelope mapping (server { message, streak?, xpAwarded })

    /** Envelope → domain receipt: the real row + the streak bump when present. */
    private fun app.pulse.protocol.MessageSendEnvelopeDto.toReceipt(): SendReceipt = SendReceipt(
        message = messageOrThrow(),
        streak = streak?.let { StreakSnapshot(count = it.count, best = it.best, continued = it.continued) },
    )

    /**
     * The envelope's message row - null must fail loudly (VALIDATION), never
     * decode as an empty success (iOS R5 lesson: envelope-nil ≠ bare row).
     */
    private fun app.pulse.protocol.MessageSendEnvelopeDto.messageOrThrow(): Message =
        message?.toDomain() ?: throw IllegalStateException("VALIDATION: send response carried no message")

    // Wave 1 messaging surface (spec §1.1 - every route exists today)

    /**
     * Media is saved before upload. Drafts restore without sending; explicit
     * Send transfers their immutable file reference into the existing outbox.
     */
    private fun attachmentFiles(): app.pulse.data.local.AttachmentFiles {
        val owner = checkNotNull(reminderOwner) { "A verified account is required for attachment storage" }
        val namespace = app.pulse.data.local.AccountStorageKey.namespace(owner.origin, owner.userId)
        return app.pulse.data.local.AttachmentFiles(File(context.filesDir, "attachments/$namespace"))
    }

    override fun attachmentSessionKey(): String? = attachmentSession.takeIf { viewerId != null && reminderOwner?.userId == viewerId }

    private fun requireAttachmentSession(key: String): String {
        val owner = viewerId
        if (owner == null || reminderOwner?.userId != owner || key != attachmentSession) throw kotlinx.coroutines.CancellationException("Attachment session ended")
        return owner
    }

    override fun boundRoomQuotes(conversationId: String): PulseRepository? {
        val room = conversationId
        val validId = Regex("[A-Za-z0-9_-]{1,128}")
        if (!validId.matches(room)) return null
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }

            override fun observeMessage(conversationId: String, messageId: String): Flow<Message?> {
                if (conversationId != room || !validId.matches(messageId) || !signedGatewayCurrent(binding))
                    return kotlinx.coroutines.flow.flowOf(null)
                return this@PulseRepositoryImpl.observeMessage(room, messageId)
                    .map { if (signedGatewayCurrent(binding) && !dmRetired(room)) it else null }
            }

            override fun observeRoomSearchPage(conversationId: String, topicId: String?, query: String, cursor: String?):
                Flow<Result<app.pulse.domain.model.FeedPage<MessageHit>>> {
                if (conversationId != room || (topicId != null && !validId.matches(topicId)))
                    return kotlinx.coroutines.flow.flowOf(Result.failure(IllegalStateException("The original search room changed.")))
                return observeBoundSearchPage(query, cursor, binding, room, topicId)
            }

            override suspend fun focusedRoomQuote(conversationId: String, messageId: String): app.pulse.domain.sync.MessageWindow {
                check(conversationId == room && validId.matches(messageId) && !messageId.startsWith("local_"))
                requireSignedRoomRead(binding)
                check(!dmRetired(room)) { "The conversation is unavailable." }
                return fetchBoundMessageWindow(binding, room, messageId, null, null, null, focusedQuote = true)
            }

            override suspend fun threadWindow(conversationId: String, rootId: String, anchorId: String?,
                before: app.pulse.domain.sync.MessageHistoryCursor?, after: app.pulse.domain.sync.MessageHistoryCursor?,
                center: app.pulse.domain.sync.MessageHistoryCursor?): app.pulse.domain.sync.MessageWindow {
                check(conversationId == room && validId.matches(rootId) && anchorId != null && validId.matches(anchorId))
                requireSignedRoomRead(binding)
                check(!dmRetired(room)) { "The conversation is unavailable." }
                return fetchBoundThreadWindow(binding, room, rootId, anchorId, before, after, center, allowOffline = false)
            }
        }
    }

    override fun boundRoomPin(conversationId: String): PulseRepository? {
        if (!conversationId.matches(Regex("[A-Za-z0-9_-]{1,128}"))) return null
        val review = captureSignedGateway() ?: return null
        val room = conversationId
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = review.account.epoch.takeIf { signedGatewayCurrent(review) }

            override suspend fun queueReviewedRoomPin(conversationId: String, operationId: String, latitude: Double,
                longitude: Double, label: String, topicId: String?, replyToId: String?, isPresented: () -> Boolean): Result<Message> =
                reviewedThreadDraftResult {
                    val id = Regex("[A-Za-z0-9_-]{1,128}")
                    check(conversationId == room && operationId.matches(Regex("[A-Za-z0-9_-]{16,128}")) &&
                        (topicId == null || id.matches(topicId)) &&
                        (replyToId == null || (id.matches(replyToId) && !replyToId.startsWith("local_")))) {
                        "Reopen the original chat to review a new pin."
                    }
                    require(latitude.isFinite() && longitude.isFinite() && latitude in -90.0..90.0 && longitude in -180.0..180.0)
                    fun rounded(v: Double): Double = (kotlin.math.round(v * 100) / 100).let { if (it == 0.0) 0.0 else it }
                    val text = label.trim().ifEmpty { "Approximate location" }
                    require(text.length <= 80 && text.none { Character.isISOControl(it) }) { "Choose a shorter location label." }
                    fun requireReview() {
                        requireSignedRoomRead(review)
                        if (!isPresented()) throw kotlinx.coroutines.CancellationException("Location review ended")
                    }
                    val owner = review.account.owner
                    val payload = PulseJson.encodeToString(app.pulse.domain.model.LocationPayload.serializer(),
                        app.pulse.domain.model.LocationPayload(rounded(latitude), rounded(longitude), text))
                    val localId = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + operationId
                    val queued = database.withTransaction {
                        requireReview()
                        check(!dmRetired(room)) { "This chat is no longer available." }
                        requireNamedMaskClear(owner, room, review.account.gateway)
                        val existing = outboxDao.byClientId(operationId)
                        if (existing != null) {
                            val local = messageDao.byId(localId)?.toDomain()
                            check(existing.conversationId == room && existing.kind == "location" && existing.wirePayload == payload &&
                                local?.authorId == owner && local.topicId == topicId && local.replyToId == replyToId &&
                                existing.failureReason == null) { "Check the previous pin in Outbox before sending again." }
                            requireReview()
                            return@withTransaction checkNotNull(local)
                        }
                        val message = Message(id = localId, conversationId = room, authorId = owner, authorName = owner,
                            kind = Message.Kind.LOCATION, body = text, payload = payload, topicId = topicId, replyToId = replyToId,
                            createdAt = java.time.Instant.now().toString())
                        messageDao.upsertAll(listOf(MessageEntity.from(message)))
                        outboxDao.insert(OutboxEntity(conversationId = room, clientId = operationId, content = text,
                            kind = "location", wirePayload = payload, createdAt = message.createdAt))
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        requireReview()
                        message
                    }
                    eventsBus.tryEmit(PulseEvent.OutboxQueued(operationId, room))
                    scope.launch {
                        try { flushOutbox() }
                        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                        catch (_: Exception) { scheduleSelfHeal() }
                    }
                    queued
                }
        }
    }

    override fun observeRoomAttachmentSelection(conversationId: String): Flow<String?> =
        database.attachmentDraftDao().observeSelection(conversationId).distinctUntilChanged()

    override fun boundRoomAttachments(conversationId: String): PulseRepository? {
        if (!conversationId.matches(Regex("[A-Za-z0-9_-]{1,128}"))) return null
        val binding = captureSignedGateway() ?: return null
        val reviewedRoom = conversationId
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? =
                binding.account.epoch.takeIf { signedGatewayCurrent(binding) }

            override suspend fun saveAttachmentDraft(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Unit> {
                check(draft.conversationId == conversationId) { "Attachment belongs to another chat." }
                return this@PulseRepositoryImpl.saveAttachmentDraft(draft, sessionKey, binding)
            }

            override suspend fun loadAttachmentDraft(conversationId: String, sessionKey: String): Result<app.pulse.domain.model.AttachmentDraft?> {
                check(conversationId == reviewedRoom)
                return this@PulseRepositoryImpl.loadAttachmentDraft(conversationId, sessionKey, binding)
            }

            override suspend fun editAttachmentDraft(conversationId: String, selectionId: String, caption: String,
                viewOnce: Boolean, revision: Long, sessionKey: String): Result<Unit> {
                check(conversationId == reviewedRoom)
                return this@PulseRepositoryImpl.editAttachmentDraft(conversationId, selectionId, caption, viewOnce, revision, sessionKey, binding)
            }

            override suspend fun discardAttachmentDraft(conversationId: String, selectionId: String, sessionKey: String): Result<Unit> {
                check(conversationId == reviewedRoom)
                return this@PulseRepositoryImpl.discardAttachmentDraft(conversationId, selectionId, sessionKey, binding)
            }

            override suspend fun queuePreparedAttachment(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Message> {
                check(draft.conversationId == reviewedRoom && draft.threadRootId == null)
                return this@PulseRepositoryImpl.queuePreparedAttachment(draft, sessionKey, binding)
            }

            override suspend fun recordingJournalStart(id: String, conversationId: String, file: java.io.File,
                sessionKey: String, route: app.pulse.domain.model.RoomRecordingRoute?): Result<Unit> {
                check(conversationId == reviewedRoom && route != null)
                return this@PulseRepositoryImpl.recordingJournalStart(id, conversationId, file, sessionKey, route, binding)
            }

            override suspend fun recordingJournalStopped(id: String, sessionKey: String): Result<Unit> {
                requireRoomAttachmentOwner(sessionKey, binding)
                return this@PulseRepositoryImpl.recordingJournalStopped(id, sessionKey)
            }

            override suspend fun recordingJournalCancelled(id: String, sessionKey: String): Result<Unit> {
                requireRoomAttachmentOwner(sessionKey, binding)
                return this@PulseRepositoryImpl.recordingJournalCancelled(id, sessionKey)
            }

            override suspend fun recordingJournalConsumed(id: String, sessionKey: String): Result<Unit> {
                requireRoomAttachmentOwner(sessionKey, binding)
                return this@PulseRepositoryImpl.recordingJournalConsumed(id, sessionKey)
            }

            override suspend fun queueAttachmentDraft(conversationId: String, selectionId: String, caption: String,
                viewOnce: Boolean, topicId: String?, sessionKey: String, reviewedRevision: Long?): Result<Message> {
                check(conversationId == reviewedRoom)
                return this@PulseRepositoryImpl.queueAttachmentDraft(conversationId, selectionId, caption, viewOnce,
                    topicId, sessionKey, reviewedRevision, binding)
            }
        }
    }

    private fun requireRoomAttachmentOwner(key: String, binding: SignedGatewayBinding?): String {
        val owner = requireAttachmentSession(key)
        if (binding != null) {
            check(binding.account.owner == owner && binding.account.epoch == key)
            requireSignedRoomRead(binding)
        }
        return owner
    }

    override suspend fun saveAttachmentDraft(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Unit> =
        saveAttachmentDraft(draft, sessionKey, null)

    private suspend fun saveAttachmentDraft(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String,
                                            binding: SignedGatewayBinding?): Result<Unit> = try {
        requireRoomAttachmentOwner(sessionKey, binding)
        require(draft.threadRootId == null) { "Thread attachments have a separate review slot." }
        val validated = withContext(Dispatchers.IO) { app.pulse.data.local.AttachmentValidation.validated(draft) }
        val files = attachmentFiles()
        val key = withContext(Dispatchers.IO) { files.put(draft.selectionId, validated.dataUrl) }
        database.withTransaction {
            requireRoomAttachmentOwner(sessionKey, binding)
            check(!dmRetired(draft.conversationId)){"Conversation retired"}
            val dao = database.attachmentDraftDao()
            val row = app.pulse.data.local.AttachmentDraftEntity.from(validated, key)
            if (binding == null) dao.upsert(row)
            else {
                check(!validated.anon) { "Turn off Incognito before saving a named attachment." }
                val existing = dao.get(draft.conversationId)
                if (existing == null) {
                    check(!attachmentConsumptionDao.contains(draft.selectionId) && outboxDao.byClientId(draft.selectionId) == null)
                    check(dao.insertIfVacant(row) != -1L) { "Review or discard the existing attachment first." }
                } else {
                    check(existing.selectionId == row.selectionId && existing.fileKey == row.fileKey &&
                        existing.metadataJson == row.metadataJson) { "Review or discard the existing attachment first." }
                }
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireRoomAttachmentOwner(sessionKey, binding)
        }
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }

    override suspend fun loadAttachmentDraft(conversationId: String, sessionKey: String): Result<app.pulse.domain.model.AttachmentDraft?> =
        loadAttachmentDraft(conversationId, sessionKey, null)

    private suspend fun loadAttachmentDraft(conversationId: String, sessionKey: String,
                                            binding: SignedGatewayBinding?): Result<app.pulse.domain.model.AttachmentDraft?> = try {
        requireRoomAttachmentOwner(sessionKey, binding)
        val saved = if(dmRetired(conversationId))null else database.attachmentDraftDao().get(conversationId)
        val files = attachmentFiles()
        val draft = saved?.let { withContext(Dispatchers.IO) { it.toDomain(files.read(it.fileKey)) } }
        check(draft == null || draft.conversationId == conversationId && draft.threadRootId == null)
        requireRoomAttachmentOwner(sessionKey, binding)
        Result.success(draft)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }

    override suspend fun editAttachmentDraft(conversationId: String, selectionId: String, caption: String, viewOnce: Boolean, revision: Long, sessionKey: String): Result<Unit> =
        editAttachmentDraft(conversationId, selectionId, caption, viewOnce, revision, sessionKey, null)

    private suspend fun editAttachmentDraft(conversationId: String, selectionId: String, caption: String, viewOnce: Boolean,
                                            revision: Long, sessionKey: String, binding: SignedGatewayBinding?): Result<Unit> = try {
        requireRoomAttachmentOwner(sessionKey, binding)
        require(caption.length <= 2000) { "Caption is too long" }
        database.withTransaction {
            requireRoomAttachmentOwner(sessionKey, binding)
            check(!dmRetired(conversationId))
            database.attachmentDraftDao().edit(conversationId, selectionId, caption, viewOnce, revision)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireRoomAttachmentOwner(sessionKey, binding)
        }
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }

    override suspend fun discardAttachmentDraft(conversationId: String, selectionId: String, sessionKey: String): Result<Unit> =
        discardAttachmentDraft(conversationId, selectionId, sessionKey, null)

    private suspend fun discardAttachmentDraft(conversationId: String, selectionId: String, sessionKey: String,
                                                binding: SignedGatewayBinding?): Result<Unit> = try {
        requireRoomAttachmentOwner(sessionKey, binding)
        val files = attachmentFiles()
        val snapshot = database.attachmentDraftDao().get(conversationId)
        val consumed = database.withTransaction {
            requireRoomAttachmentOwner(sessionKey, binding)
            val current = database.attachmentDraftDao().get(conversationId)
            val matches = current?.selectionId == selectionId
            if (matches) {
                database.attachmentDraftDao().delete(conversationId, selectionId)
                // R42 - the discard is a durable consumption receipt: a stale UI
                // can never resurrect this selection, and the sweep below can
                // reclaim the file immediately instead of waiting for prune.
                attachmentConsumptionDao.upsert(app.pulse.data.local.AttachmentConsumptionEntity(
                    selectionId = selectionId, conversationId = conversationId,
                    fileKey = current.fileKey, outcome = "discarded",
                    consumedAt = java.lang.System.currentTimeMillis()))
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireRoomAttachmentOwner(sessionKey, binding)
            matches
        }
        if (consumed) {
            // Multi-MB file cleanup never holds Room's writer lock.
            snapshot?.let { withContext(Dispatchers.IO) { runCatching { files.remove(it.fileKey) } } }
        }
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }

    override suspend fun queueAttachmentDraft(conversationId: String, selectionId: String, caption: String,
        viewOnce: Boolean, topicId: String?, sessionKey: String, reviewedRevision: Long?): Result<Message> =
        queueAttachmentDraft(conversationId, selectionId, caption, viewOnce, topicId, sessionKey, reviewedRevision, null)

    private suspend fun queueAttachmentDraft(conversationId: String, selectionId: String, caption: String, viewOnce: Boolean,
        topicId: String?, sessionKey: String, reviewedRevision: Long?, binding: SignedGatewayBinding?): Result<Message> = try {
        val owner = requireRoomAttachmentOwner(sessionKey, binding)
        val files = attachmentFiles()
        val snapshot = database.attachmentDraftDao().get(conversationId)
        val prepared = snapshot?.takeIf { it.selectionId == selectionId }?.let { record ->
            withContext(Dispatchers.IO) {
                app.pulse.data.local.AttachmentValidation.validated(
                    record.toDomain(files.read(record.fileKey)).copy(caption = caption, viewOnce = viewOnce))
            }
        }
        val message = database.withTransaction {
            requireRoomAttachmentOwner(sessionKey, binding)
            val saved = database.attachmentDraftDao().get(conversationId)
            if (saved?.selectionId != selectionId) {
                val pending = outboxDao.pendingByClientId(selectionId)
                val echo = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + selectionId)
                check(pending?.conversationId == conversationId && pending.content == caption && echo?.authorId == owner &&
                    echo.conversationId == conversationId && echo.topicId == topicId && echo.viewOnce == viewOnce &&
                    echo.threadRootId == null) { "Attachment changed or was already queued; check the original chat and topic." }
                return@withTransaction checkNotNull(echo).toDomain()
            }
            requireNamedMaskClear(owner, conversationId, binding?.account?.gateway ?: api.recoveryGateway())
            val record = checkNotNull(saved)
            // Hashing/decoding multi-MB files must not hold Room's writer lock.
            // The immutable reference and metadata must still match that read.
            check(record.fileKey == snapshot?.fileKey && record.metadataJson == snapshot?.metadataJson) { "Attachment changed while preparing Send" }
            val draft = checkNotNull(prepared) { "Attachment is no longer ready" }
            check(draft.conversationId == conversationId && draft.threadRootId == null && draft.topicId == topicId) {
                "This attachment belongs to another chat or topic. Reopen the original composer."
            }
            if (binding != null) {
                check(!draft.anon) { "This saved Incognito attachment can’t be sent under your name." }
                check(record.revision == reviewedRevision && record.viewOnce == viewOnce &&
                    record.caption.trim() == caption.trim()) { "The saved caption or one-time choice changed. Review it again." }
            }
            val temp = Message(id = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + selectionId,
                conversationId = conversationId, authorId = owner, authorName = owner, kind = kindOf(draft.kind),
                body = caption, createdAt = java.time.Instant.now().toString(), durationMs = draft.durationMs,
                fileName = draft.fileName.takeIf { draft.kind == "file" }, fileSize = draft.fileSize.takeIf { draft.kind == "file" },
                viewOnce = viewOnce, topicId = draft.topicId, replyToId = draft.replyToId,
                anon = draft.anon, anonAlias = if (draft.anon) app.pulse.protocol.IncognitoAlias.aliasFor(owner, conversationId) else null)
            check(!dmRetired(temp.conversationId)){"Conversation retired"}
            messageDao.upsertAll(listOf(MessageEntity.from(temp)))
            outboxDao.insert(OutboxEntity(conversationId = conversationId, clientId = selectionId,
                content = caption, kind = draft.kind, createdAt = temp.createdAt, uploadKey = record.fileKey))
            database.attachmentDraftDao().delete(conversationId, selectionId)
            attachmentConsumptionDao.upsert(app.pulse.data.local.AttachmentConsumptionEntity(
                selectionId = selectionId, conversationId = conversationId, fileKey = record.fileKey,
                outcome = "queued", consumedAt = java.lang.System.currentTimeMillis()))
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireRoomAttachmentOwner(sessionKey, binding)
            temp
        }
        scope.launch {
            try { flushOutbox() } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Log.w(TAG, "Attachment remains queued", error); scheduleSelfHeal() }
        }
        Result.success(message)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }

    override suspend fun queueSharedImage(conversationId: String, clientId: String, dataUrl: String, sessionKey: String): Result<Message> =
        queuePreparedAttachment(app.pulse.domain.model.AttachmentDraft(clientId, conversationId, "image", dataUrl), sessionKey)

    @kotlinx.serialization.Serializable
    private data class RecordedRoomRoute(
        val namespace: String, val room: String, val process: String, val topic: String?, val reply: String?,
    )

    private fun recordedRoomKey(id: String) = "room-recording-route:v1|$id"

    private fun recordingNamespace(owner: String): String {
        val account = checkNotNull(reminderOwner)
        check(account.userId == owner)
        return app.pulse.data.local.AccountStorageKey.namespace(account.origin, owner)
    }

    private fun exactRoomRecordingFile(id: String, path: String): java.io.File? {
        if (!id.matches(Regex("[A-Za-z0-9_-]{16,128}"))) return null
        val supplied = java.io.File(path)
        if (supplied.name != "$id.m4a" && supplied.name != "voice-note-$id.m4a") return null
        if (!supplied.name.startsWith("voice-")) return null
        return supplied.canonicalFile.takeIf { it.parentFile == context.cacheDir.canonicalFile && it.name == supplied.name }
    }

    override suspend fun recordingJournalStart(id: String, conversationId: String, file: java.io.File, sessionKey: String,
        route: app.pulse.domain.model.RoomRecordingRoute?): Result<Unit> =
        recordingJournalStart(id, conversationId, file, sessionKey, route, null)

    private suspend fun recordingJournalStart(id: String, conversationId: String, file: java.io.File, sessionKey: String,
        route: app.pulse.domain.model.RoomRecordingRoute?, binding: SignedGatewayBinding?): Result<Unit> = try {
        val owner = requireRoomAttachmentOwner(sessionKey, binding)
        val now = System.currentTimeMillis()
        val proof = route?.let {
            val idSyntax = Regex("[A-Za-z0-9_-]{1,128}")
            val topic = it.topicId
            val reply = it.replyToId
            check(idSyntax.matches(conversationId) && (topic == null || idSyntax.matches(topic)) &&
                (reply == null || (idSyntax.matches(reply) && !reply.startsWith("local_"))))
            checkNotNull(exactRoomRecordingFile(id, file.absolutePath))
            RecordedRoomRoute(recordingNamespace(owner), conversationId, roomRecordingProcess, it.topicId, it.replyToId)
        }
        database.withTransaction {
            requireRoomAttachmentOwner(sessionKey, binding)
            check(!dmRetired(conversationId))
            check(recordingJournalDao.byId(id) == null) { "This recording already has a journal." }
            recordingJournalDao.upsert(app.pulse.data.local.RecordingJournalEntity(
                id = id, conversationId = conversationId, filePath = file.absolutePath,
                ownerKey = proof?.namespace ?: sessionKey, startedAt = now))
            if (proof != null) wave7Dao.upsert(Wave7CacheEntity(recordedRoomKey(id),
                PulseJson.encodeToString(RecordedRoomRoute.serializer(), proof), now))
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireRoomAttachmentOwner(sessionKey, binding)
        }
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    override suspend fun recordingJournalStopped(id: String, sessionKey: String): Result<Unit> = try {
        requireAttachmentSession(sessionKey)
        recordingJournalDao.markStopped(id, System.currentTimeMillis())
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    override suspend fun recordingJournalCancelled(id: String, sessionKey: String): Result<Unit> = try {
        requireAttachmentSession(sessionKey)
        recordingJournalDao.markCancelled(id, System.currentTimeMillis())
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    private suspend fun removeRoomRecordingJournal(id: String) {
        recordingJournalDao.delete(id)
        wave7Dao.delete(recordedRoomKey(id))
    }

    override suspend fun recordingJournalConsumed(id: String, sessionKey: String): Result<Unit> = try {
        database.withTransaction {
            requireAttachmentSession(sessionKey)
            removeRoomRecordingJournal(id)
            requireAttachmentSession(sessionKey)
        }
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    private suspend fun sweepRecordingJournal() {
        val signed = captureSignedGateway() ?: return
        val key = signed.account.epoch
        val namespace = recordingNamespace(signed.account.owner)
        val files = attachmentFiles()
        for (row in recordingJournalDao.all()) {
            try {
                requireRoomAttachmentOwner(key, signed)
                val saved = wave7Dao.get(recordedRoomKey(row.id)) ?: continue
                val route = PulseJson.decodeFromString(RecordedRoomRoute.serializer(), saved.json)
                // Never guess a room/topic for legacy rows and never adopt a
                // take that may still be held by this running process.
                if (row.ownerKey != namespace || route.namespace != namespace || route.room != row.conversationId ||
                    route.process == roomRecordingProcess && row.cancelledAt == null) continue
                val file = exactRoomRecordingFile(row.id, row.filePath) ?: continue
                suspend fun retireIfUnchanged(): Boolean = database.withTransaction {
                    requireRoomAttachmentOwner(key, signed)
                    if (recordingJournalDao.byId(row.id) != row || wave7Dao.get(recordedRoomKey(row.id))?.json != saved.json) {
                        return@withTransaction false
                    }
                    removeRoomRecordingJournal(row.id)
                    requireRoomAttachmentOwner(key, signed)
                    true
                }
                if (row.cancelledAt != null || dmRetired(route.room) ||
                    attachmentConsumptionDao.contains(row.id) || outboxDao.byClientId(row.id) != null ||
                    database.attachmentDraftDao().get(route.room)?.selectionId == row.id) {
                    if (retireIfUnchanged()) withContext(Dispatchers.IO) { file.delete() }
                    continue
                }
                // Another explicit draft wins. Recovery never replaces it.
                if (database.attachmentDraftDao().get(route.room) != null) continue
                val prepared = withContext(Dispatchers.IO) {
                    if (!file.isFile || file.length() !in 1L..3_374_900L) return@withContext null
                    val retriever = android.media.MediaMetadataRetriever()
                    val duration = try {
                        retriever.setDataSource(file.absolutePath)
                        if (retriever.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_HAS_AUDIO) != "yes" ||
                            retriever.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_HAS_VIDEO) == "yes") null
                        else retriever.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_DURATION)?.toLongOrNull()
                    } catch (_: Exception) { null } finally { runCatching { retriever.release() } }
                    if (duration == null || duration !in 600L..600_000L) return@withContext null
                    val bytes = file.inputStream().use { source ->
                        val buffer = ByteArray(32 * 1024)
                        val output = java.io.ByteArrayOutputStream()
                        while (true) {
                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                            val n = source.read(buffer)
                            if (n < 0) break
                            if (n == 0 || n > 3_374_900 - output.size()) return@withContext null
                            output.write(buffer, 0, n)
                        }
                        output.toByteArray()
                    }
                    if (bytes.isEmpty()) return@withContext null
                    val dataUrl = "data:audio/mp4;base64," + android.util.Base64.encodeToString(bytes, android.util.Base64.NO_WRAP)
                    app.pulse.data.local.AttachmentValidation.validated(app.pulse.domain.model.AttachmentDraft(
                        selectionId = row.id, conversationId = route.room, kind = "audio", dataUrl = dataUrl,
                        durationMs = duration, topicId = route.topic, replyToId = route.reply))
                }
                if (prepared == null) {
                    if (retireIfUnchanged()) withContext(Dispatchers.IO) { file.delete() }
                    continue
                }
                val fileKey = withContext(Dispatchers.IO) { files.put(row.id, prepared.dataUrl) }
                val adopted = database.withTransaction {
                    requireRoomAttachmentOwner(key, signed)
                    if (recordingJournalDao.byId(row.id) != row || wave7Dao.get(recordedRoomKey(row.id))?.json != saved.json ||
                        dmRetired(route.room) || attachmentConsumptionDao.contains(row.id) || outboxDao.byClientId(row.id) != null) {
                        return@withTransaction false
                    }
                    if (database.attachmentDraftDao().insertIfVacant(
                            app.pulse.data.local.AttachmentDraftEntity.from(prepared, fileKey)) == -1L) return@withTransaction false
                    removeRoomRecordingJournal(row.id)
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    requireRoomAttachmentOwner(key, signed)
                    true
                }
                if (adopted) withContext(Dispatchers.IO) { file.delete() }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) { Log.w(TAG, "Private recording recovery deferred") }
        }
    }

    /**
     * R44 section-5 "Copies outside message storage": downloads under
     * cacheDir/downloads are RETAINED COPIES. Policy: a copy outlives its
     * usefulness after 24h OR the moment its referencing message is
     * tombstoned/deleted. The message table is the only authority for the
     * stored filename, so the sweep maps each cached row's media path back
     * to liveness and deletes the local copy otherwise.
     */
    private suspend fun sweepDownloadCopies() {
        val dir = java.io.File(context.cacheDir, "downloads")
        val files = withContext(Dispatchers.IO) { dir.listFiles() } ?: return
        if (files.isEmpty()) return
        val names = files.filter { it.isFile }.map { it.name }.toSet()
        // Live references: any non-deleted cached row still carrying the path.
        val referenced = messageDao.liveMediaPaths(names.toList())
        val now = System.currentTimeMillis()
        withContext(Dispatchers.IO) {
            for (file in files) {
                if (!file.isFile) continue
                val stale = now - file.lastModified() > 24 * 60 * 60 * 1000L
                if (stale || file.name !in referenced) runCatching { file.delete() }
            }
        }
    }

    /**
     * Section-5 "Copies outside message storage": chat exports under
     * cacheDir/exports are retained plain-text copies the user handed to the
     * share sheet. Policy: 24h TTL - long enough to share, short enough not
     * to become a shadow archive the tombstone sweep cannot see.
     */
    private suspend fun sweepExportCopies() {
        val dir = java.io.File(context.cacheDir, "exports")
        val files = withContext(Dispatchers.IO) { dir.listFiles() } ?: return
        if (files.isEmpty()) return
        val now = System.currentTimeMillis()
        withContext(Dispatchers.IO) {
            for (file in files) {
                if (!file.isFile) continue
                if (now - file.lastModified() > 24 * 60 * 60 * 1000L) runCatching { file.delete() }
            }
        }
    }

    override suspend fun queueSharedDocument(conversationId: String, clientId: String, dataUrl: String, fileName: String, fileSize: Long, sessionKey: String): Result<Message> =
        queuePreparedAttachment(app.pulse.domain.model.AttachmentDraft(
            selectionId = clientId, conversationId = conversationId, kind = "file", dataUrl = dataUrl,
            fileName = fileName, fileSize = fileSize), sessionKey)

    private fun reviewedThreadAttachmentKey(room: String, root: String): String {
        val id = Regex("[A-Za-z0-9_-]{1,128}")
        require(id.matches(room) && id.matches(root) && !root.startsWith("local_"))
        return "thread-attachment:v1|$room|$root"
    }

    private suspend fun checkReviewedThreadAttachment(binding: SignedGatewayBinding, room: String, root: String): String {
        requireSignedRoomRead(binding)
        requireAttachmentSession(binding.account.epoch)
        check(!dmRetired(room) && !threadIsDenied(root) &&
            app.pulse.domain.sync.threadRootAvailable(messageDao.byId(root)?.toDomain(), room, root)) {
            "This thread is no longer available."
        }
        requireSignedRoomRead(binding)
        return reviewedThreadAttachmentKey(room, root)
    }

    private fun currentThreadDraft(draft: app.pulse.domain.model.AttachmentDraft): Boolean =
        draft.threadPreparedAtMs?.let { it >= System.currentTimeMillis() - 7L * 24 * 60 * 60 * 1000 } == true

    private suspend fun pruneThreadAttachmentRows(): Int {
        val dao = database.attachmentDraftDao()
        var kept = 0
        for (row in dao.reviewedThreadRows()) {
            val meta = runCatching { row.toDomain("") }.getOrNull()
            if (meta != null && currentThreadDraft(meta)) kept++
            else dao.delete(row.conversationId, row.selectionId)
        }
        return kept
    }

    private fun ordinaryThreadAttachment(draft: app.pulse.domain.model.AttachmentDraft): Boolean =
        draft.kind in setOf("image", "file", "audio") && draft.threadRootId != null && draft.topicId == null &&
            draft.replyToId == null && !draft.anon && !draft.viewOnce

    private inline fun <T> reviewedThreadDraftResult(action: () -> T): Result<T> = try {
        Result.success(action())
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    override fun boundThreadAttachments(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }

            override suspend fun stageReviewedThreadAttachment(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Unit> =
                reviewedThreadDraftResult {
                    check(sessionKey == binding.account.epoch && ordinaryThreadAttachment(draft))
                    val root = checkNotNull(draft.threadRootId)
                    val slot = checkReviewedThreadAttachment(binding, draft.conversationId, root)
                    database.withTransaction {
                        checkReviewedThreadAttachment(binding, draft.conversationId, root)
                        check(pruneThreadAttachmentRows() < 12) { "Review or discard one of your saved thread attachments first." }
                        check(database.attachmentDraftDao().get(slot) == null) { "Review the existing thread attachment first." }
                    }
                    val prepared = withContext(Dispatchers.IO) {
                        app.pulse.data.local.AttachmentValidation.validated(draft.copy(threadPreparedAtMs = System.currentTimeMillis()))
                    }
                    val files = attachmentFiles()
                    val fileKey = withContext(Dispatchers.IO) { files.put(draft.selectionId, prepared.dataUrl) }
                    database.withTransaction {
                        checkReviewedThreadAttachment(binding, draft.conversationId, root)
                        check(pruneThreadAttachmentRows() < 12) { "Review or discard one of your saved thread attachments first." }
                        check(!attachmentConsumptionDao.contains(draft.selectionId) && outboxDao.byClientId(draft.selectionId) == null) {
                            "This selection was already sent or discarded."
                        }
                        val entity = app.pulse.data.local.AttachmentDraftEntity.from(prepared, fileKey).copy(conversationId = slot)
                        check(database.attachmentDraftDao().insertIfVacant(entity) != -1L) { "Review the existing thread attachment first." }
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        requireSignedRoomRead(binding)
                    }
                }

            override suspend fun loadReviewedThreadAttachment(roomId: String, rootId: String, sessionKey: String): Result<app.pulse.domain.model.AttachmentDraft?> =
                reviewedThreadDraftResult {
                    check(sessionKey == binding.account.epoch)
                    val slot = checkReviewedThreadAttachment(binding, roomId, rootId)
                    val saved = database.attachmentDraftDao().get(slot) ?: return@reviewedThreadDraftResult null
                    if (!currentThreadDraft(saved.toDomain(""))) {
                        database.attachmentDraftDao().delete(slot, saved.selectionId)
                        return@reviewedThreadDraftResult null
                    }
                    val files = attachmentFiles()
                    val draft = withContext(Dispatchers.IO) { saved.toDomain(files.read(saved.fileKey)) }
                    check(draft.conversationId == roomId && draft.threadRootId == rootId && ordinaryThreadAttachment(draft))
                    checkReviewedThreadAttachment(binding, roomId, rootId)
                    draft
                }

            override suspend fun editReviewedThreadAttachment(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Unit> =
                reviewedThreadDraftResult {
                    check(sessionKey == binding.account.epoch && ordinaryThreadAttachment(draft) &&
                        draft.caption.length <= 2000 && draft.revision > 0)
                    val root = checkNotNull(draft.threadRootId)
                    database.withTransaction {
                        val slot = checkReviewedThreadAttachment(binding, draft.conversationId, root)
                        val dao = database.attachmentDraftDao()
                        val current = dao.get(slot)?.takeIf { it.selectionId == draft.selectionId }?.toDomain("")
                        check(current != null && currentThreadDraft(current))
                        check(dao.updateReviewedThreadCaption(slot, draft.selectionId, draft.caption, draft.revision - 1, draft.revision) == 1) {
                            "The saved caption changed."
                        }
                        requireSignedRoomRead(binding)
                    }
                }

            override suspend fun discardReviewedThreadAttachment(roomId: String, rootId: String, selectionId: String, revision: Long, sessionKey: String): Result<Unit> =
                reviewedThreadDraftResult {
                    requireSignedRoomRead(binding)
                    check(sessionKey == binding.account.epoch)
                    val slot = reviewedThreadAttachmentKey(roomId, rootId)
                    val files = attachmentFiles()
                    val removed = database.withTransaction {
                        requireSignedRoomRead(binding)
                        val row = database.attachmentDraftDao().get(slot)
                        check(row != null && row.selectionId == selectionId && row.revision == revision) { "The thread attachment changed." }
                        check(database.attachmentDraftDao().delete(slot, selectionId) == 1)
                        attachmentConsumptionDao.upsert(app.pulse.data.local.AttachmentConsumptionEntity(
                            selectionId, roomId, row.fileKey, "thread-discarded", System.currentTimeMillis()))
                        requireSignedRoomRead(binding)
                        row.fileKey
                    }
                    withContext(Dispatchers.IO) { files.remove(removed) }
                }

            override suspend fun queuePreparedAttachment(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Message> {
                requireSignedRoomRead(binding)
                check(draft.threadRootId != null && sessionKey == binding.account.epoch)
                return this@PulseRepositoryImpl.queuePreparedAttachment(draft, sessionKey, binding)
            }
        }
    }

    override suspend fun queuePreparedAttachment(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Message> =
        queuePreparedAttachment(draft, sessionKey, null)

    private suspend fun queuePreparedAttachment(
        draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String, reviewed: SignedGatewayBinding?,
    ): Result<Message> = try {
        val clientId = draft.selectionId
        val conversationId = draft.conversationId
        val owner = requireRoomAttachmentOwner(sessionKey, reviewed)
        val thread = draft.threadRootId
        val delivery = reviewed
        if (thread != null) {
            require(ordinaryThreadAttachment(draft) && delivery != null) { "Reopen this thread in the original account." }
        } else if (delivery != null) {
            check(!draft.anon) { "Turn off Incognito before sending a named attachment." }
        }
        suspend fun requireReview(): String? {
            if (thread == null || delivery == null) return null
            return checkReviewedThreadAttachment(delivery, conversationId, thread)
        }
        requireReview()
        val files = attachmentFiles() // Capture the original account's directory before suspending.
        val validated = withContext(Dispatchers.IO) {
            app.pulse.data.local.AttachmentValidation.validated(draft.copy(caption = draft.caption.trim()))
        }
        val key = withContext(Dispatchers.IO) { files.put(clientId, validated.dataUrl) }
        val message = database.withTransaction {
            requireRoomAttachmentOwner(sessionKey, reviewed)
            val reviewedSlot = requireReview()
            val existing = outboxDao.byClientId(clientId)
            val echo = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId)
            if (existing != null) {
                check(existing.conversationId == conversationId && existing.kind == validated.kind && existing.content == validated.caption &&
                    echo != null && echo.authorId == owner && echo.conversationId == conversationId &&
                    echo.topicId == validated.topicId && echo.replyToId == validated.replyToId && echo.threadRootId == thread &&
                    echo.viewOnce == validated.viewOnce && echo.toDomain().anon == validated.anon &&
                    echo.fileName == validated.fileName.takeIf { validated.kind == "file" } &&
                    echo.fileSize == validated.fileSize.takeIf { validated.kind == "file" } && echo.durationMs == validated.durationMs &&
                    (existing.uploadKey == null || existing.uploadKey == key)) { "This attachment was already queued with different details. Check the chat." }
                check(existing.failureReason == null) { "This attachment is already in the chat and needs attention there" }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                requireRoomAttachmentOwner(sessionKey, reviewed)
                return@withTransaction checkNotNull(echo).toDomain()
            }
            if (reviewedSlot != null) {
                val saved = database.attachmentDraftDao().get(reviewedSlot)
                check(saved != null && saved.selectionId == clientId && saved.fileKey == key) { "The thread attachment changed before Send." }
                val meta = saved.toDomain("")
                check(currentThreadDraft(meta) &&
                    meta.copy(caption = "", revision = 0, threadPreparedAtMs = null) ==
                        validated.copy(dataUrl = "", caption = "", revision = 0, threadPreparedAtMs = null) &&
                    saved.revision == validated.revision && saved.caption.trim() == validated.caption) {
                    "The reviewed thread attachment changed before Send."
                }
                check(database.attachmentDraftDao().delete(reviewedSlot, clientId) == 1)
            }
            requireNamedMaskClear(owner, conversationId, reviewed?.account?.gateway ?: api.recoveryGateway())
            val temp = Message(id = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId,
                conversationId = conversationId, authorId = owner, authorName = owner, kind = kindOf(validated.kind),
                body = validated.caption, createdAt = java.time.Instant.now().toString(),
                fileName = validated.fileName.takeIf { validated.kind == "file" },
                fileSize = validated.fileSize.takeIf { validated.kind == "file" }, durationMs = validated.durationMs,
                topicId = validated.topicId, replyToId = validated.replyToId, viewOnce = validated.viewOnce, threadRootId = thread,
                anon = validated.anon, anonAlias = if (validated.anon) app.pulse.protocol.IncognitoAlias.aliasFor(owner, conversationId) else null)
            check(!dmRetired(temp.conversationId)){"Conversation retired"}
            messageDao.upsertAll(listOf(MessageEntity.from(temp)))
            outboxDao.insert(OutboxEntity(conversationId = conversationId, clientId = clientId,
                content = validated.caption, kind = validated.kind, createdAt = temp.createdAt, uploadKey = key))
            attachmentConsumptionDao.upsert(app.pulse.data.local.AttachmentConsumptionEntity(
                selectionId = clientId, conversationId = conversationId, fileKey = key,
                outcome = "queued", consumedAt = java.lang.System.currentTimeMillis()))
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireRoomAttachmentOwner(sessionKey, reviewed)
            delivery?.let { requireSignedRoomRead(it) }
            temp
        }
        // Do not touch attachmentDraftDao: an existing room composer draft is unrelated.
        eventsBus.tryEmit(PulseEvent.OutboxQueued(clientId, conversationId))
        scope.launch {
            try { flushOutbox() } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
                Log.w(TAG, "Prepared attachment remains queued", error); scheduleSelfHeal()
            }
        }
        Result.success(message)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }

    override suspend fun sendMediaMessage(
        conversationId: String,
        body: String,
        imagePath: String?,
        audioPath: String?,
        durationMs: Long?,
        filePath: String?,
        fileName: String?,
        fileSize: Long?,
        kind: String?,
        viewOnce: Boolean?,
        topicId: String?,
        clientId: String?,
    ): Result<Message> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("Sign in before sending"))
        val operationId = clientId ?: java.util.UUID.randomUUID().toString()
        val wireKind = kind ?: when {
            imagePath != null -> "image"
            audioPath != null -> "audio"
            filePath != null -> "file"
            else -> return Result.failure(IllegalArgumentException("Attachment path is missing"))
        }
        if (wireKind !in setOf("image", "audio", "file") ||
            (wireKind == "image" && imagePath.isNullOrBlank()) ||
            (wireKind == "audio" && (audioPath.isNullOrBlank() || (durationMs != null && durationMs !in 1L..600_000L))) ||
            (wireKind == "file" && (filePath.isNullOrBlank() || fileName.isNullOrBlank() || fileName.length > 120)) ||
            (viewOnce == true && wireKind != "image")) {
            return Result.failure(IllegalArgumentException("Attachment metadata is incomplete or invalid"))
        }
        val temp = Message(
            id = app.pulse.domain.model.TEMP_MESSAGE_PREFIX + operationId,
            conversationId = conversationId, authorId = owner, authorName = owner,
            kind = kindOf(wireKind), body = body, createdAt = java.time.Instant.now().toString(),
            imagePath = imagePath, audioPath = audioPath, durationMs = durationMs,
            filePath = filePath, fileName = fileName, fileSize = fileSize,
            viewOnce = viewOnce == true, topicId = topicId,
        )
        try {
            database.withTransaction {
                requireNamedMaskClear(owner, conversationId)
                check(!dmRetired(temp.conversationId)){"Conversation retired"}
                messageDao.upsertAll(listOf(MessageEntity.from(temp)))
                outboxDao.insert(OutboxEntity(conversationId = conversationId, clientId = operationId,
                    content = body, kind = wireKind, createdAt = temp.createdAt))
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { return Result.failure(error) }
        // One account-owned drainer, not an independent screen POST. Its existing
        // retry envelope reads the exact media metadata from the optimistic row.
        eventsBus.tryEmit(PulseEvent.OutboxQueued(operationId, conversationId))
        scope.launch {
            try { flushOutbox() } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Log.w(TAG, "Attachment remains queued", error); scheduleSelfHeal() }
        }
        return Result.success(temp)
    }

    /** GET /api/uploads/{file} → bytes written under cacheDir/downloads. */
    override fun boundChatPhoto(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun confirmChatPhoto(message: app.pulse.domain.model.Message, length: Int,
                digest: String): Result<Long?> {
                fun allowed() = signedGatewayCurrent(binding) && foregroundProcess() && !message.viewOnce &&
                    !message.isDeleted && message.kind == app.pulse.domain.model.Message.Kind.IMAGE &&
                    (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
                val path = message.imagePath
                if (!allowed() || path.isNullOrEmpty() || message.id.startsWith("local_"))
                    return Result.failure(IllegalStateException("Photo unavailable"))
                val response = kotlinx.coroutines.withTimeoutOrNull(6_000L) {
                    inSignedGateway(binding) {
                        it.confirmReviewedRoomPhoto(binding.account.owner, message.conversationId, message.id,
                            message.threadRootId, path, length, digest)
                    }
                }
                return if (allowed() && response != null) signedGatewayResult(response)
                    else Result.failure(IllegalStateException("Photo unavailable"))
            }
            override suspend fun downloadChatPhoto(message: app.pulse.domain.model.Message, requireUnmetered: Boolean): Result<ByteArray> {
                fun allowed() = signedGatewayCurrent(binding) && !message.viewOnce && !message.isDeleted &&
                    (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
                val room = message.conversationId
                val id = message.id
                val path = message.imagePath
                if (!allowed() || message.kind != app.pulse.domain.model.Message.Kind.IMAGE || path.isNullOrEmpty() || id.startsWith("local_"))
                    return Result.failure(IllegalStateException("Photo unavailable"))
                val response = inSignedGateway(binding) {
                    it.downloadReviewedRoomPhoto(context, room, id, path, requireUnmetered, ::allowed)
                }
                return if (allowed()) signedGatewayResult(response) else Result.failure(IllegalStateException("Photo unavailable"))
            }
        }
    }

    override fun boundChatGif(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundChatGif(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            private fun reviewedPath(message: app.pulse.domain.model.Message): String? {
                val room = message.conversationId
                if (!room.matches(Regex("[A-Za-z0-9_-]{1,128}")) ||
                    !message.id.matches(Regex("[a-f0-9]{32}")) || message.isDeleted || message.viewOnce ||
                    message.kind != app.pulse.domain.model.Message.Kind.IMAGE ||
                    (message.expiresAtRaw != null && message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } != true)) return null
                val route = "/api/v2/rooms/$room/attachments/${message.id}?media=gif"
                val asset = app.pulse.core.media.AnuxeveGif.remotePath(message.imagePath) ?: return null
                return route.takeIf { asset == route || asset.startsWith("/api/uploads/") }
            }
            private fun current() = signedGatewayCurrent(binding) && foregroundProcess()

            override suspend fun downloadReviewedChatGif(message: app.pulse.domain.model.Message): Result<ByteArray> {
                val path = reviewedPath(message)
                if (path == null || !current()) return Result.failure(IllegalStateException("GIF unavailable."))
                val result = inSignedGateway(binding) { it.downloadChatGif(path) }
                return if (current() && reviewedPath(message) == path) signedGatewayResult(result)
                    else Result.failure(IllegalStateException("GIF unavailable."))
            }

            override suspend fun confirmReviewedChatGif(message: app.pulse.domain.model.Message, length: Int, digest: String): Result<Long> {
                fun unavailable() = Result.failure<Long>(IllegalStateException("GIF access could not be confirmed."))
                if (!current() || reviewedPath(message) == null || length !in 1..8_388_608) return unavailable()
                val began = android.os.SystemClock.elapsedRealtime()
                val proof = kotlinx.coroutines.withTimeoutOrNull(3_500L) {
                    inSignedGateway(binding) {
                        it.confirmDownloadedRoomAttachment(binding.account.owner, message.conversationId,
                            message.id, "image/gif", length.toLong(), digest)
                    }
                }
                if (!current() || reviewedPath(message) == null || proof == null) return unavailable()
                return signedGatewayResult(proof).mapCatching { expires ->
                    val now = android.os.SystemClock.elapsedRealtime()
                    val wall = listOfNotNull(expires, message.expiresAtEpochMs).minOrNull()
                    val end = minOf(began + 12_000L,
                        wall?.let { now + (it - System.currentTimeMillis()).coerceIn(0L, 12_000L) } ?: Long.MAX_VALUE)
                    check(end > now) { "GIF access expired." }
                    end
                }
            }
        }
    }

    override fun boundChatDocuments(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundChatDocuments(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun openChatDocument(message: app.pulse.domain.model.Message): Result<app.pulse.domain.repository.ChatDocumentCopy> =
                fetchChatAttachment(binding, message, audio = false)
            override suspend fun confirmChatDocumentHandoff(message: app.pulse.domain.model.Message,
                copy: app.pulse.domain.repository.ChatDocumentCopy): Result<Unit> {
                val copyScope = PrivateRoomCopies.scope(binding.account.gateway, binding.account.owner, binding.credential)
                fun current() = signedGatewayCurrent(binding) && foregroundProcess() && PrivateRoomCopies.available(copyScope) &&
                    !message.isDeleted && !message.viewOnce && message.kind == app.pulse.domain.model.Message.Kind.FILE &&
                    !message.id.startsWith("local_") &&
                    (message.expiresAtRaw == null || message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } == true)
                fun unavailable() = Result.failure<Unit>(IllegalStateException("Document access could not be confirmed."))
                if (!current() || copy.mime.startsWith("audio/")) return unavailable()
                val proof = kotlinx.coroutines.withTimeoutOrNull(3_500L) {
                    inSignedGateway(binding) {
                        it.confirmDownloadedRoomAttachment(binding.account.owner, message.conversationId,
                            message.id, copy.mime, copy.byteLength, copy.digest)
                    }
                }
                if (!current() || proof == null) return unavailable()
                return signedGatewayResult(proof).mapCatching { end ->
                    check(end == null || end > System.currentTimeMillis()) { "Document access expired." }
                }
            }
        }
    }

    override fun boundChatAudio(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundChatAudio(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun openChatAudio(message: app.pulse.domain.model.Message) =
                fetchChatAttachment(binding, message, audio = true)
            override suspend fun renewChatAudio(message: app.pulse.domain.model.Message,
                copy: app.pulse.domain.repository.ChatDocumentCopy): Result<Long?> {
                fun current() = signedGatewayCurrent(binding) && foregroundProcess() && !message.isDeleted &&
                    !message.viewOnce && message.kind == app.pulse.domain.model.Message.Kind.VOICE &&
                    !message.id.startsWith("local_") && message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } != false
                fun unavailable() = Result.failure<Long?>(IllegalStateException("Voice note unavailable."))
                if (!current() || !copy.mime.startsWith("audio/")) return unavailable()
                val proof = kotlinx.coroutines.withTimeoutOrNull(3_500L) {
                    inSignedGateway(binding) {
                        it.confirmDownloadedRoomAttachment(binding.account.owner, message.conversationId,
                            message.id, copy.mime, copy.byteLength, copy.digest)
                    }
                }
                return if (current() && proof != null) signedGatewayResult(proof) else unavailable()
            }
        }
    }

    private suspend fun fetchChatAttachment(binding: SignedGatewayBinding, message: app.pulse.domain.model.Message, audio: Boolean):
            Result<app.pulse.domain.repository.ChatDocumentCopy> = withContext(Dispatchers.IO) {
        val room = message.conversationId
        val id = message.id
        val route = "/api/v2/rooms/$room/attachments/$id"
        val citedPath = if (audio) message.audioPath else message.filePath
        val expectedKind = if (audio) app.pulse.domain.model.Message.Kind.VOICE else app.pulse.domain.model.Message.Kind.FILE
        val suffixes = if (audio) "m4a|aac|webm|mp3|ogg|wav" else "pdf|zip|txt|csv|bin"
        val mediaScope = PrivateRoomCopies.scope(binding.account.gateway, binding.account.owner, binding.credential)
        fun live() = PrivateRoomCopies.available(mediaScope) && signedGatewayCurrent(binding) && !message.isDeleted && !message.viewOnce &&
            (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
        fun unavailable() = Result.failure<app.pulse.domain.repository.ChatDocumentCopy>(IllegalStateException("Document unavailable."))
        if (!live() || message.kind != expectedKind ||
            !room.matches(Regex("[A-Za-z0-9_-]{1,128}")) || !id.matches(Regex("[A-Za-z0-9_-]{1,128}")) ||
            id.startsWith("local_") || citedPath == null || (citedPath != route && !citedPath.removePrefix("/api/uploads/")
                .matches(Regex("[a-f0-9]{32}[.]($suffixes)")))) return@withContext unavailable()
        val temporary = PrivateRoomCopies.newDirectory(context, mediaScope, audio, ::live)
            ?: return@withContext unavailable()
        var keep = false
        try {
            val response = inSignedGateway(binding) {
                it.downloadChatAttachment(route, temporary, if (audio) "voice" else message.fileName.orEmpty(), message.fileSize, audio, binding.account.owner)
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!live()) return@withContext unavailable()
            signedGatewayResult(response).also { keep = it.isSuccess }
        } finally { if (!keep) PrivateRoomCopies.discard(temporary) }
    }

    override suspend fun downloadMedia(filePath: String): Result<String> = withContext(Dispatchers.IO) {
        runCatching {
            val bytes = when (val r = api.downloadMedia(filePath)) {
                is PulseResult.Success -> r.value
                is PulseResult.Failure -> throw IllegalStateException("${r.kind}: ${r.message}")
            }
            val safeName = filePath.substringAfterLast('/').ifBlank {
                "pulse-${java.util.UUID.randomUUID()}"
            }
            val dir = File(context.cacheDir, "downloads").apply { mkdirs() }
            File(dir, safeName).apply { writeBytes(bytes) }.absolutePath
        }
    }

    /** Batched "N replies ↳" counts for the river - one grouped Room query. */
    override suspend fun threadReplyCounts(rootIds: List<String>): Map<String, Int> {
        if (rootIds.isEmpty()) return emptyMap()
        return runCatching {
            messageDao.countsByThread(rootIds).associate { it.rootId to it.cnt }
        }.getOrDefault(emptyMap())
    }

    private val composerJournal by lazy { ComposerJournal(database) }
    private val scheduledJournal by lazy { ScheduledJournal(database) }
    override fun observePendingComposer(): Flow<Boolean> = queueOwner.flatMapLatest { owner ->
        if (owner == null) kotlinx.coroutines.flow.flowOf(false)
        else kotlinx.coroutines.flow.combine(wave7Dao.observeReadJournalCount("composer-intent:v1|$owner|"),
            wave7Dao.observeReadJournalCount("composer-schedule:v1|$owner|")) { drafts, schedules -> drafts + schedules > 0 }
    }
    private fun localEditKey(owner: String, id: String) = "composer-local-edit:v1|$owner|$id"
    private suspend fun localEditRoom(
        owner: String, key: String, value: app.pulse.protocol.ComposerLocalEditDto,
    ): String? {
        val prefix = localEditKey(owner, "")
        if (!key.startsWith(prefix)) return null
        val id = key.removePrefix(prefix).takeIf { it.isNotBlank() } ?: return null
        val cached = messageDao.byId(id)
        if (cached != null && cached.authorId != owner) return null
        val room = value.conversationId ?: cached?.conversationId ?: return null
        return room.takeIf { it.isNotBlank() && (cached == null || cached.conversationId == it) }
    }

    private suspend fun purgeRetiredLocalEdits(owner: String, room: String) {
        val prefix = localEditKey(owner, "")
        var cursor = ""
        while (true) {
            val keys = wave7Dao.savedVersionKeys(prefix, cursor)
            for (key in keys) {
                val row = wave7Dao.get(key) ?: continue
                val value = runCatching {
                    app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(), row.json)
                }.getOrNull() ?: continue
                if (localEditRoom(owner, key, value) != room) continue
                runCatching { draftCheckpoints.read(key) }.getOrNull()?.let {
                    wave7Dao.upsert(Wave7CacheEntity(draftCheckpoints.receiptKey(key), it.id, 0))
                }
                wave7Dao.delete(key)
            }
            if (keys.size < 100) break
            cursor = keys.last()
        }
        draftWrites.editBuffers.keys.filter { it.startsWith(prefix) }.forEach { key ->
            draftWrites.editBuffers.computeIfPresent(key) { _, edit -> edit.takeUnless { it.second.conversationId == room } }
        }
    }

    override fun stageEditDraft(message: Message, text: String) {
        val owner = viewerId ?: return
        if (message.authorId != owner || message.id.startsWith("local_")) return
        val key = localEditKey(owner,message.id)
        val epoch = attachmentSession
        val revision = draftWrites.editVersions.getOrPut(key) { java.util.concurrent.atomic.AtomicLong() }.incrementAndGet()
        val buffered = draftWrites.editBuffers[key]?.second
        val snapshot = app.pulse.protocol.ComposerLocalEditDto(text,buffered?.baseText ?: message.body,
            if (buffered != null) buffered.baseEditedAt else message.editedAt,conversationId=message.conversationId)
        draftWrites.editBuffers[key] = revision to snapshot
        draftWriteScope.launch {
            try { draftMutex.withLock {
                if (draftWrites.editVersions[key]?.get() != revision) return@withLock
                val previous = recoverableDraftCheckpoint(key)?.let { app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(),it.text) }
                    ?: wave7Dao.get(key)?.let { app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(),it.json) }
                val local = snapshot.copy(baseText=previous?.baseText ?: snapshot.baseText,
                    baseEditedAt=if (previous != null) previous.baseEditedAt else snapshot.baseEditedAt)
                draftWrites.editBuffers.computeIfPresent(key) { _, current ->
                    if (current.first == revision) revision to local else current
                }
                val raw = app.pulse.protocol.PulseJson.encodeToString(app.pulse.protocol.ComposerLocalEditDto.serializer(),local)
                val checkpoint = database.withTransaction {
                    requireConversationOwner(owner,epoch)
                    if (dmRetired(message.conversationId)) return@withTransaction null
                    val disk = runCatching { draftCheckpoints.write(key,raw) }.getOrNull()
                    wave7Dao.upsert(Wave7CacheEntity(key,raw,System.currentTimeMillis()))
                    draftCheckpoints.read(key)?.let { wave7Dao.upsert(Wave7CacheEntity(draftCheckpoints.receiptKey(key),it.id,0)) }
                    disk
                }
                checkpoint?.let { runCatching { draftCheckpoints.remove(key,it.id) } }
                draftWrites.editBuffers.computeIfPresent(key) { _, value -> value.takeIf { it.first != revision } }
            } } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (error: Exception) {
                Log.w(TAG,"Edited text could not be saved",error)
                if (attachmentSession == epoch && viewerId == owner && draftWrites.editVersions[key]?.get() == revision) {
                    eventsBus.emit(PulseEvent.ComposerSaveFailed(message.conversationId,message.id,
                        "Chat storage could not save the edit. Keep this screen open and check device storage; reopening can recover it only if the independent checkpoint was saved."))
                }
            }
        }
    }
    override suspend fun recoveredEditDraft(messageId: String): String? {
        val owner = viewerId ?: return null
        val key = localEditKey(owner,messageId)
        return draftMutex.withLock {
            val local = draftWrites.editBuffers[key]?.second ?: recoverableDraftCheckpoint(key)?.let {
                app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(),it.text)
            } ?: wave7Dao.get(key)?.let {
                app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(),it.json)
            }
            if (local != null) {
                val room = localEditRoom(owner, key, local) ?: return@withLock null
                return@withLock local.text.takeUnless { dmRetired(room) }
            }
            val stored = messageDao.byId(messageId)?.takeIf { it.authorId == owner } ?: return@withLock null
            if (dmRetired(stored.conversationId)) null else composerJournal.editText(owner,messageId)
        }
    }
    override suspend fun editMessage(messageId: String, content: String): Result<Message> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch }
        val key = localEditKey(owner,messageId)
        val requestedVersion = draftWrites.editVersions[key]?.get()
        return try {
            val message = messageDao.byId(messageId)?.toDomain() ?: error("Refresh this message before editing")
            requireConversationOwner(owner,epoch)
            check(message.authorId == owner && !message.id.startsWith("local_")) { "Only a delivered message from this account can be edited" }
            draftMutex.withLock {
                val buffered = draftWrites.editBuffers[key]
                database.withTransaction {
                    requireConversationOwner(owner,epoch)
                    val checkpoint = recoverableDraftCheckpoint(key)
                    val durable = checkpoint?.let {
                        app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(),it.text)
                    } ?: wave7Dao.get(key)?.let {
                        app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(),it.json)
                    }
                    // A just-staged writer may not have loaded the original
                    // baseline yet. Preserve durable baseline + newest text/UUID.
                    val local = buffered?.second?.let { value ->
                        if (durable == null) value else value.copy(baseText=durable.baseText,baseEditedAt=durable.baseEditedAt)
                    } ?: durable
                    if (local != null) wave7Dao.upsert(Wave7CacheEntity(key,
                        app.pulse.protocol.PulseJson.encodeToString(app.pulse.protocol.ComposerLocalEditDto.serializer(),local),System.currentTimeMillis()))
                    checkpoint?.let { wave7Dao.upsert(Wave7CacheEntity(draftCheckpoints.receiptKey(key),it.id,0)) }
                    composerJournal.stage(owner,"edit",message.id,message.conversationId,null,content.trim(),local?.baseText ?: message.body,
                        if (local != null) local.baseEditedAt else message.editedAt,localEditRevision=draftWrites.acknowledgedEditRevision(key,requestedVersion,local))
                }
                if (buffered != null) {
                    // Invalidate an older finite typing writer too: it must not
                    // recreate the edit snapshot after a fast server ACK.
                    draftWrites.editVersions[key]?.compareAndSet(buffered.first,buffered.first + 1)
                    draftWrites.editBuffers.remove(key,buffered)
                }
            }
            flushComposerIntents(binding).getOrThrow()
            requireConversationOwner(owner,epoch)
            check(composerJournal.editText(owner,messageId) == null) { "Your edit is saved on this device but is not confirmed. Reopen it to recover the text." }
            val edited = checkNotNull(messageDao.byId(messageId)).toDomain()
            requireConversationOwner(owner, epoch)
            if (binding != null) requireSignedRoomRead(binding)
            Result.success(edited)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (error: Exception) { Result.failure(error) }
    }
    override suspend fun flushComposerIntents(): Result<Int> = flushComposerIntents(captureSignedGateway())

    private suspend fun flushComposerIntents(binding: SignedGatewayBinding?): Result<Int> = try {
        try { pruneConsumedDraftCheckpoints() }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (error: Exception) { Log.w(TAG,"Deferred checkpoint cleanup",error) }
        if (binding == null) Result.success(0)
        else {
            val owner = binding.account.owner
            val result = inSignedGateway(binding) { bound ->
                PulseResult.Success(kotlinx.coroutines.coroutineScope {
                    val schedules = async {
                        scheduledJournal.flush(owner, bound) { signedGatewayCurrent(binding) }
                    }
                    composerJournal.flush(owner, bound, { signedGatewayCurrent(binding) }) { intent, receipt ->
                        if (intent.kind == "edit") messageCacheMutex.withLock {
                            database.withTransaction {
                                requireSignedRoomRead(binding)
                                val current = messageDao.byId(intent.targetId)?.toDomain()
                                if (current != null && current.conversationId == intent.conversationId && current.authorId == owner && current.deletedAt == null) {
                                    val oldAt = current.editedAt?.let(::messageExpiryEpochMs) ?: Long.MIN_VALUE
                                    val newAt = receipt.editedAt?.let(::messageExpiryEpochMs) ?: error("Edit receipt has no timestamp")
                                    if (newAt >= oldAt) {
                                        val updated = current.copy(body = receipt.text, editedAt = receipt.editedAt)
                                        messageDao.upsertAll(listOf(MessageEntity.from(updated, reactionsJsonOf(updated))))
                                        requireSignedRoomRead(binding)
                                        messageEventRevisions[current.id] = messageEventClock.incrementAndGet()
                                        messageCacheChanges.value = messageEventClock.get()
                                    }
                                }
                            }
                        }
                    } + schedules.await()
                })
            }
            requireSignedRoomRead(binding)
            signedGatewayResult(result)
        }
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    override suspend fun refreshComposerDraft(conversationId: String, rootId: String?): Result<String?> {
        val binding = captureSignedGateway() ?: return Result.success(null)
        val owner = binding.account.owner
        val key = if (rootId == null) conversationId else threadDraftKey(conversationId,rootId)
        val revision = draftVersions.getOrPut(key) { java.util.concurrent.atomic.AtomicLong() }.get()
        return try {
            val before = draftMutex.withLock {
                if (threadDraftBuffers[key]?.first == revision) return Result.success(null)
                if (recoverableDraftCheckpoint(key) != null) return Result.success(null)
                draftDao.get(key)
            }
            if (composerJournal.hasIntent(owner,conversationId,rootId)) return Result.success(null)
            val intent = app.pulse.protocol.ComposerIntentDto(owner,"draft",conversationId,conversationId,rootId,
                java.util.UUID.randomUUID().toString(),"",before?.text ?: "")
            val state = when(val response = inSignedGateway(binding) { it.composerState(intent) }) {
                is PulseResult.Success -> response.value
                is PulseResult.Failure -> throw IllegalStateException(response.message ?: "Draft could not be refreshed")
            }
            app.pulse.protocol.validateComposerReceipt(state,intent)
            val imported = draftMutex.withLock {
                requireSignedRoomRead(binding)
                if (draftVersions[key]?.get() != revision || threadDraftBuffers[key]?.first == revision) return@withLock false
                database.withTransaction {
                    if (draftDao.get(key) != before || composerJournal.hasIntent(owner,conversationId,rootId)) false
                    else {
                        requireSignedRoomRead(binding)
                        draftDao.upsert(DraftEntity(key,state.text,java.time.OffsetDateTime.now().toString()))
                        composerJournal.recordBaseline(state)
                        requireSignedRoomRead(binding)
                        true
                    }
                }.also { if (it) nextDraftVersion(key) }
            }
            requireSignedRoomRead(binding)
            Result.success(state.text.takeIf { imported })
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (error: Exception) { Result.failure(error) }
    }

    private fun recoveryVersion(json: String): String = java.security.MessageDigest.getInstance("SHA-256").digest(json.toByteArray()).joinToString("") { "%02x".format(it) }
    override suspend fun composerRecoveryPage(after: String?): Result<app.pulse.domain.model.ComposerRecoveryPage> = try {
        val owner = viewerId ?: error("No active account")
        pruneConsumedDraftCheckpoints()
        val pattern = owner.map { when(it) { '[' -> "[[]"; '*' -> "[*]"; '?' -> "[?]"; else -> it.toString() } }.joinToString("")
        val rows = wave7Dao.composerRecoveryPage(pattern,after ?: "")
        val items = rows.take(100).mapNotNull { row ->
            val version = recoveryVersion(row.json)
            try {
                when {
                    row.key.startsWith("composer-local-edit:") -> {
                        val value = app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(),row.json)
                        val id = row.key.substringAfter("|$owner|")
                        val room = localEditRoom(owner, row.key, value) ?: return@mapNotNull null
                        if (dmRetired(room)) return@mapNotNull null
                        app.pulse.domain.model.ComposerRecoveryEntry(row.key,version,"Unsubmitted edit",id,room,value.text,"Kept on this device. Reopen the message to edit; typing is never sent automatically.")
                    }
                    row.key.startsWith("composer-schedule-ack:") -> {
                        val receipt = app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ScheduledCommandAckDto.serializer(),row.json)
                        check(receipt.owner == owner && receipt.version == 1)
                        val cancel = receipt.kind == "cancel" || receipt.cancelled
                        val value = receipt.item
                        if (value != null && dmRetired(value.conversationId)) return@mapNotNull null
                        app.pulse.domain.model.ComposerRecoveryEntry(row.key,version,"Schedule receipt",value?.id ?: "",value?.conversationId ?: "",value?.content ?: "",if (cancel) "Cancellation was confirmed." else "Scheduled for ${value?.scheduledAt}. Check Scheduled messages for its current status.")
                    }
                    row.key.startsWith("composer-schedule") -> {
                        val value = app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ScheduledCommandDto.serializer(),row.json)
                        check(value.owner == owner)
                        if (value.conversationId.isNotEmpty() && dmRetired(value.conversationId)) return@mapNotNull null
                        app.pulse.domain.model.ComposerRecoveryEntry(row.key,version,if (value.kind == "cancel") "Pending cancellation" else "Pending schedule",value.clientId,value.conversationId,value.text,
                            if (value.kind == "cancel") value.notice ?: "NOT cancelled yet. It may still send before cancellation arrives."
                            else "Original time: ${value.scheduledAt}. " + (value.notice ?: "Not confirmed. The original instructions will be retried."),canRetry=row.key.startsWith("composer-schedule-blocked:"))
                    }
                    else -> {
                        val value = app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerIntentDto.serializer(),row.json)
                        check(value.owner == owner)
                        if (dmRetired(value.conversationId)) return@mapNotNull null
                        app.pulse.domain.model.ComposerRecoveryEntry(row.key,version,if (value.kind == "edit") "Saved edit" else if (value.rootId != null) "Thread draft" else "Draft mirror",value.targetId,value.conversationId,value.text,
                            value.blocked ?: "Waiting for server confirmation.",canRetry=value.blocked != null,canReplace=value.blocked != null && value.flight == null)
                    }
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) { app.pulse.domain.model.ComposerRecoveryEntry(row.key,version,"Unreadable recovery","","","","Original recovery bytes are kept on this device. Nothing has been sent or discarded.") }
        }
        Result.success(app.pulse.domain.model.ComposerRecoveryPage(items,rows.getOrNull(100)?.let { rows[99].key }))
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    override suspend fun recoverComposer(entry: app.pulse.domain.model.ComposerRecoveryEntry, action: String): Result<Unit> = try {
        val owner = viewerId ?: error("No active account")
        val epoch = attachmentSession
        check(listOf("composer-intent","composer-blocked","composer-local-edit","composer-schedule","composer-schedule-blocked","composer-schedule-ack").any { entry.key.startsWith("$it:v1|$owner|") }) { "Recovery belongs to another account" }
        val row = wave7Dao.get(entry.key) ?: error("Already resolved; refresh this list")
        check(recoveryVersion(row.json) == entry.version) { "Recovery changed; refresh this list" }
        if (action == "remove") draftMutex.withLock { database.withTransaction {
            requireConversationOwner(owner,epoch)
            check(wave7Dao.get(row.key)?.json == row.json) { "Recovery changed; refresh this list" }
            if (row.key.startsWith("composer-schedule:") || row.key.startsWith("composer-schedule-blocked:")) {
                val command = runCatching { app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ScheduledCommandDto.serializer(),row.json) }.getOrNull()
                if (command?.owner == owner && command.kind == "create") wave7Dao.acknowledgeReadIntent("composer-schedule-head:v1|$owner|${command.conversationId}",command.clientId)
            }
            if (row.key.startsWith("composer-schedule-ack:")) {
                val receipt = runCatching { app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ScheduledCommandAckDto.serializer(),row.json) }.getOrNull()
                val accepted = receipt?.item
                if (receipt != null && receipt.owner == owner && receipt.kind == "create" && accepted != null) {
                    wave7Dao.acknowledgeReadIntent("composer-schedule-head:v1|$owner|${accepted.conversationId}",receipt.clientId)
                    wave7Dao.delete("composer-schedule-reference:v1|$owner|${accepted.id}")
                }
            }
            if (row.key.startsWith("composer-local-edit:")) {
                check(draftWrites.editBuffers[row.key] == null) { "Recover the edit still open in its composer first" }
                val snapshot = recoverableDraftCheckpoint(row.key)
                check(snapshot == null || snapshot.text == row.json) { "A newer edit is saved separately; reopen the message first" }
                if (snapshot != null) wave7Dao.upsert(Wave7CacheEntity(draftCheckpoints.receiptKey(row.key),snapshot.id,0))
            }
            wave7Dao.acknowledgeReadIntent(row.key,row.json)
        } } else if (row.key.startsWith("composer-schedule-blocked:") && action == "retry") {
            val command = app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ScheduledCommandDto.serializer(),row.json)
            check(command.owner == owner); scheduledJournal.stage(command.copy(notice=null))
        } else {
            check(action == "retry" || action == "replace")
            if (action == "replace") {
                val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch }
                    ?: error("Sign in to the original gateway before replacing this draft or edit.")
                signedGatewayResult(inSignedGateway(binding) { bound ->
                    composerJournal.recover(row, true, bound) { signedGatewayCurrent(binding) }
                    PulseResult.Success(Unit)
                }).getOrThrow()
                requireSignedRoomRead(binding)
            } else composerJournal.recover(row, false, api) { viewerId == owner && attachmentSession == epoch }
        }
        if (action != "remove") scope.launch { flushComposerIntents() }
        Result.success(Unit)
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
    catch (error: Exception) { Result.failure(error) }

    private suspend fun persistDraftWithMirror(key: String, text: String) = database.withTransaction {
        val (retiredRoom,_)=app.pulse.domain.model.composerDraftScope(key)
        if(dmRetired(retiredRoom))throw kotlinx.coroutines.CancellationException("Conversation retired")
        val before = draftDao.get(key)?.text ?: ""
        draftDao.upsert(DraftEntity(key,text,java.time.OffsetDateTime.now().toString()))
        // Same transaction as save / queue+clear: late checkpoint files cannot
        // revive an acknowledged or consumed draft after a crash.
        draftCheckpoints.read(key)?.let { checkpoint ->
            wave7Dao.upsert(app.pulse.data.local.Wave7CacheEntity(draftCheckpoints.receiptKey(key), checkpoint.id, 0))
        }
        val owner = reminderOwner?.userId ?: viewerId
        if (owner != null) {
            val (room,root) = app.pulse.domain.model.composerDraftScope(key)
            if (!app.pulse.domain.model.PulseDemo.isDemoConversation(room))
                composerJournal.stage(owner,"draft",room,room,root,text,before)
        }
    }

    override suspend fun pinMessage(messageId: String): Result<Message> =
        mutateOwnedMessage(messageId, app.pulse.domain.sync.MessageMutationKind.PIN)

    private val messageActions = java.util.concurrent.ConcurrentHashMap.newKeySet<String>()

    private suspend fun mutateOwnedMessage(messageId: String, kind: app.pulse.domain.sync.MessageMutationKind,
        content: String? = null, presentationScope: Pair<String,String?>? = null,
        onFreshDeletion: (() -> Unit)? = null): Result<Message> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        val owner = binding.account.owner
        if (!messageActions.add(messageId)) return Result.failure(IllegalStateException("This message is still updating."))
        try {
            kotlin.coroutines.coroutineContext.ensureActive()
            val requested = messageDao.byId(messageId)?.toDomain()
                ?: return Result.failure(IllegalStateException("Refresh this message before changing it."))
            requireSignedRoomRead(binding)
            check(!messageId.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) { "Wait for this message to finish sending." }
            if (kind != app.pulse.domain.sync.MessageMutationKind.PIN) {
                check(requested.authorId == owner) { "Only the sender can change this message." }
            }
            if(presentationScope!=null)check(requested.conversationId==presentationScope.first && requested.topicId==presentationScope.second) {
                "The message moved. Open it again before deleting."
            }
            var deletionProof:app.pulse.data.remote.PulseApi.DeletionReceipt?=null
            val watermark = messageEventClock.get()
            val response = when (kind) {
                app.pulse.domain.sync.MessageMutationKind.EDIT -> error("Edits must use the durable composer journal")
                app.pulse.domain.sync.MessageMutationKind.PIN -> inSignedGateway(binding) { it.pinMessage(messageId, owner, requested.conversationId) }
                app.pulse.domain.sync.MessageMutationKind.DELETE -> when (val result = inSignedGateway(binding) { it.deleteMessageWithReceipt(messageId, owner, requested.conversationId) }) {
                    is PulseResult.Success->{
                        deletionProof=result.value.receipt
                        PulseResult.Success(result.value.message)
                    }
                    is PulseResult.Failure->result
                }
            }
            requireSignedRoomRead(binding)
            val incoming = when (response) {
                is PulseResult.Failure -> return Result.failure(apiExceptionOf(response))
                is PulseResult.Success -> response.value.toDomain()
            }
            app.pulse.domain.sync.validateMessageMutationReceipt(requested, incoming, owner, kind, content)
            if (kind == app.pulse.domain.sync.MessageMutationKind.DELETE && (goLiveMode || deletionProof != null)) {
                check(deletionProof?.matches(owner, incoming.conversationId, messageId, incoming.topicId, incoming.deletedAt) == true) {
                    "Message deletion receipt did not match."
                }
            }
            val retained = messageCacheMutex.withLock {
                database.withTransaction {
                    requireSignedRoomRead(binding)
                    kotlin.coroutines.coroutineContext.ensureActive()
                    val current = messageDao.byId(messageId)?.toDomain()
                    check(current == null || current.conversationId == requested.conversationId) { "The message changed conversations." }
                    val accepted = app.pulse.domain.sync.mergeMessageMutationReceipt(current, incoming, kind,
                        (messageEventRevisions[messageId] ?: 0L) > watermark)
                    messageDao.upsertAll(listOf(MessageEntity.from(accepted, reactionsJsonOf(accepted))))
                    requireSignedRoomRead(binding)
                    checkNotNull(messageDao.byId(messageId)).toDomain()
                }.also {
                    messageEventRevisions[messageId] = messageEventClock.incrementAndGet()
                    messageCacheChanges.value = messageEventClock.get()
                }
            }
            requireSignedRoomRead(binding)
            if(onFreshDeletion!=null && presentationScope!=null && !requested.isDeleted && retained.isDeleted &&
                retained.topicId==presentationScope.second &&
                deletionProof?.proves(owner,presentationScope.first,messageId,presentationScope.second,retained.deletedAt)==true)
                onFreshDeletion()
            return Result.success(retained)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
            return Result.failure(error)
        } finally { messageActions.remove(messageId) }
    }

    private val savedOperations = Mutex()
    private val savedTransport = Mutex()
    private val savedReplay = Mutex()
    private val savedScan = Mutex()
    private var savedScanAfter = ""
    private fun savedVersionKey(owner: String, id: String) = "saved-version:v1|$owner|$id"
    private fun savedIntentPrefix(owner: String, id: String? = null) = "saved-intent:v1|$owner|" + (id?.let { "$it|" } ?: "")
    private fun decodeSavedIntent(row: Wave7CacheEntity) = app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.SavedIntentDto.serializer(), row.json)

    override fun observePendingSaved(): Flow<Boolean> = queueOwner.flatMapLatest { owner ->
        if (owner == null) kotlinx.coroutines.flow.flowOf(false)
        else wave7Dao.observeReadJournalCount(savedIntentPrefix(owner)).map { it > 0 }
    }
    override fun observeSavedSyncStatus(): Flow<String?> = queueOwner.flatMapLatest { owner ->
        if (owner == null) kotlinx.coroutines.flow.flowOf(null)
        else kotlinx.coroutines.flow.combine(wave7Dao.observeReadJournalCount(savedIntentPrefix(owner)), wave7Dao.observe("saved-sync-notice:v1|$owner")) { count, notice ->
            listOfNotNull(if (count > 0) "Saved changes are waiting to sync." else null, notice?.json).joinToString(" ").takeIf { it.isNotEmpty() }
        }
    }

    /** Commit intent and local projection together, before any network request.
     * Ordered immutable identities survive response loss, restart and clock skew. */
    override suspend fun setMessageSaved(messageId: String, saved: Boolean): Result<Boolean> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        return try {
            savedOperations.withLock {
                requireConversationOwner(owner, epoch)
                database.withTransaction {
                    val current = messageDao.byId(messageId)?.toDomain()
                    if (current != null) check(!dmRetired(current.conversationId)) { "Conversation retired." }
                    if (saved) {
                        check(current != null && !messageId.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) {
                            "Refresh this message before saving it."
                        }
                        check(savedMessageVisible(current)) { "Protected messages stay in their original chat." }
                        current.threadRootId?.let { id ->
                            val root=messageDao.byId(id)?.toDomain()
                            check(app.pulse.domain.sync.threadRootAvailable(root, current.conversationId, id)) {
                                "Reopen the thread before adding this reply to Saved."
                            }
                            check(root?.expiresAtEpochMs == null) { "Protected messages stay in their original chat." }
                        }
                    }
                    val headKey = "saved-head:v1|$owner|$messageId"
                    val prior = wave7Dao.get(headKey)?.json?.let { wave7Dao.get(savedIntentPrefix(owner, messageId) + it) }?.let(::decodeSavedIntent)
                    val version = wave7Dao.get(savedVersionKey(owner, messageId))?.json ?: "0"
                    val intent = app.pulse.protocol.SavedIntentDto(owner, messageId, current?.conversationId.orEmpty(), saved,
                        java.util.UUID.randomUUID().toString(), if (prior == null) version else null, prior?.clientId)
                    val json = app.pulse.protocol.PulseJson.encodeToString(app.pulse.protocol.SavedIntentDto.serializer(), intent)
                    wave7Dao.upsert(Wave7CacheEntity(intent.key, json, wave7Dao.nextSavedOrder(savedIntentPrefix(owner))))
                    wave7Dao.upsert(Wave7CacheEntity(headKey, intent.clientId, 0))
                    wave7Dao.upsert(Wave7CacheEntity(savedVersionKey(owner, messageId), version, System.currentTimeMillis()))
                    wave7Dao.delete("saved-sync-notice:v1|$owner")
                    if (saved) savedDao.upsertAll(listOf(SavedMessageEntity(messageId, checkNotNull(current).conversationId, java.time.format.DateTimeFormatterBuilder().appendInstant(3).toFormatter().format(java.time.Instant.now()))))
                    else savedDao.deleteById(messageId)
                    requireConversationOwner(owner, epoch)
                }
            }
            scope.launch { flushSavedIntents() }
            Result.success(saved)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }
    }

    private suspend fun acceptSavedState(owner: String, incoming: app.pulse.protocol.SavedStateReceiptDto) {
        val key = "saved-canonical:v1|$owner|${incoming.messageId}"
        val previous = wave7Dao.get(key)?.let { app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.SavedStateReceiptDto.serializer(), it.json) }
        previous?.validateSavedState(owner, incoming.messageId)
        val state = if (previous != null && app.pulse.protocol.compareSavedRevisions(checkNotNull(previous.revision), checkNotNull(incoming.revision)) > 0) previous else incoming
        wave7Dao.upsert(Wave7CacheEntity(key, app.pulse.protocol.PulseJson.encodeToString(app.pulse.protocol.SavedStateReceiptDto.serializer(), state), 0))
        wave7Dao.upsert(Wave7CacheEntity(savedVersionKey(owner, state.messageId), checkNotNull(state.revision), System.currentTimeMillis()))
        if (wave7Dao.lastSavedIntent(savedIntentPrefix(owner, state.messageId)) != null) return
        if (!state.saved || state.visible == false) savedDao.deleteById(state.messageId)
        else messageDao.byId(state.messageId)?.let { row ->
            savedDao.upsertAll(listOf(SavedMessageEntity(row.id, row.conversationId, checkNotNull(state.savedAt))))
        }
    }

    override suspend fun flushSavedIntents(): Result<Int> {
        if (viewerId == null) return Result.success(0)
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in saved session"))
        val owner = binding.account.owner
        return try {
            savedReplay.withLock {
                requireSignedRoomRead(binding)
                val rows = wave7Dao.savedJournalPage(savedIntentPrefix(owner))
                val blocked = mutableSetOf<String>()
                for (row in rows) {
                    requireSignedRoomRead(binding)
                    val intent = try { decodeSavedIntent(row).also { it.validateSavedJournalRow(owner, row.key) } } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (_: Exception) {
                        // Keep the exact unreadable row, but rotate it behind other
                        // work instead of making one damaged record block the owner.
                        database.withTransaction {
                            requireSignedRoomRead(binding)
                            wave7Dao.deferReadIntent(row.key, row.json, savedIntentPrefix(owner))
                            wave7Dao.upsert(Wave7CacheEntity("saved-sync-notice:v1|$owner", "Some saved changes could not be read from storage. They are retained on this device; other changes can still sync.", 0))
                            requireSignedRoomRead(binding)
                        }
                        continue
                    }
                    if (intent.messageId in blocked) continue
                    var halt = false
                    savedTransport.withLock {
                        requireSignedRoomRead(binding)
                        when (val response = inSignedGateway(binding) { it.applySavedIntent(intent) }) {
                            is PulseResult.Success -> savedOperations.withLock {
                                requireSignedRoomRead(binding)
                                var notice: String? = null
                                database.withTransaction {
                                    requireSignedRoomRead(binding)
                                    wave7Dao.acknowledgeReadIntent(row.key, row.json)
                                    acceptSavedState(owner, response.value)
                                    if (response.value.outcome in setOf("conflict", "rejected")) {
                                        val text = if (response.value.outcome == "conflict") "Saved state changed on another device. Review it before trying again."
                                            else "A saved change was refused because the message or access changed."
                                        wave7Dao.upsert(Wave7CacheEntity("saved-sync-notice:v1|$owner", text, System.currentTimeMillis()))
                                        notice = text
                                    } else if (wave7Dao.get("saved-head:v1|$owner|${intent.messageId}")?.json == intent.clientId) {
                                        wave7Dao.delete("saved-sync-notice:v1|$owner")
                                    }
                                    requireSignedRoomRead(binding)
                                }
                                requireSignedRoomRead(binding)
                                notice?.let { eventsBus.tryEmit(PulseEvent.SavedSyncNotice(it)) }
                                eventsBus.tryEmit(PulseEvent.SavedChanged(intent.messageId))
                            }
                            is PulseResult.Failure -> {
                                blocked.add(intent.messageId)
                                database.withTransaction {
                                    requireSignedRoomRead(binding)
                                    wave7Dao.deferReadIntent(row.key, row.json, savedIntentPrefix(owner))
                                    requireSignedRoomRead(binding)
                                }
                                // Preserve an unbound error, including proxy 4xx. Only an
                                // owner/action-bound terminal verdict may retire this row.
                                if (response.kind in setOf(PulseResult.Failure.Kind.NETWORK, PulseResult.Failure.Kind.AUTH, PulseResult.Failure.Kind.RATE_LIMITED) || response.status == null || (response.status ?: 0) >= 500) halt = true
                            }
                        }
                    }
                    if (halt) break
                }
                Result.success(wave7Dao.savedJournalPage(savedIntentPrefix(owner)).size)
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }
    }

    override suspend fun refreshSavedStates(ids: List<String>): Result<Unit> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in saved session"))
        val owner = binding.account.owner
        return try {
            savedTransport.withLock {
                requireSignedRoomRead(binding)
                for (batch in ids.distinct().chunked(100)) {
                    when (val response = inSignedGateway(binding) { it.savedStates(owner, batch) }) {
                        is PulseResult.Failure -> return@withLock Result.failure(apiExceptionOf(response))
                        is PulseResult.Success -> savedOperations.withLock {
                            requireSignedRoomRead(binding)
                            database.withTransaction {
                                requireSignedRoomRead(binding)
                                response.value.states.forEach { acceptSavedState(owner, it) }
                                requireSignedRoomRead(binding)
                            }
                        }
                    }
                }
                Result.success(Unit)
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }
    }

    private suspend fun synchronizeSavedCache(owner: String, epoch: String) {
        if (!savedScan.tryLock()) return
        try {
            requireConversationOwner(owner, epoch)
            val prefix = "saved-version:v1|$owner|"
            if (savedScanAfter.isEmpty()) wave7Dao.seedSavedVersions(prefix)
            repeat(10) {
                requireConversationOwner(owner, epoch)
                val keys = wave7Dao.savedVersionKeys(prefix, savedScanAfter)
                if (keys.isEmpty()) { savedScanAfter = ""; return }
                if (refreshSavedStates(keys.map { it.removePrefix(prefix) }).isFailure) return
                requireConversationOwner(owner, epoch)
                savedScanAfter = if (keys.size < 100) "" else keys.last()
                if (savedScanAfter.isEmpty()) return
            }
            // The next repair pass resumes here. A large library cannot keep
            // this worker inside a complete-history loop forever.
        } finally { savedScan.unlock() }
    }

    private val pinRefreshLocks = java.util.concurrent.ConcurrentHashMap<String, Mutex>()
    override suspend fun pinnedMessages(conversationId: String): List<Message> {
        val binding = captureSignedGateway() ?: throw kotlinx.coroutines.CancellationException("No signed-in room session")
        return pinRefreshLocks.computeIfAbsent(conversationId) { Mutex() }.withLock {
            requireSignedRoomRead(binding)
            val watermark = messageFetchFence()
            val page = when (val r = inSignedGateway(binding) { it.pinnedMessages(conversationId, binding.account.owner) }) {
                is PulseResult.Success -> r.value
                is PulseResult.Failure -> throw apiExceptionOf(r)
            }
            val result = messageCacheMutex.withLock {
                database.withTransaction {
                    requireSignedRoomRead(binding)
                    kotlin.coroutines.coroutineContext.ensureActive()
                    if (dmRetired(conversationId)) return@withTransaction emptyList()
                    val ids = page.messages.map { it.id }.toSet()
                    val missing = messageDao.pinned(conversationId).filter {
                        it.id !in ids && acceptsMessageSnapshot(it.id, watermark)
                    }
                    messageDao.upsertAll(missing.map { it.copy(pinnedAt = null) })
                    cacheFetchedMessagesLocked(page.messages.map { it.toDomain() }, watermark, binding)
                    val current = messageDao.pinned(conversationId).map { it.toDomain() }.filter { savedMessageVisible(it) }
                    requireSignedRoomRead(binding)
                    kotlin.coroutines.coroutineContext.ensureActive()
                    noteMessageSnapshots(missing.map { it.toDomain() }, watermark)
                    current
                }
            }
            requireSignedRoomRead(binding)
            result
        }
    }

    override suspend fun unpinMessage(messageId: String): Result<Unit> =
        Result.failure(IllegalStateException("Review the current pin before removing it."))

    override suspend fun unpinReviewedMessage(message: Message): Result<Unit> {
        val messageId = message.id
        val expected = message.pinnedAt?.takeIf { runCatching { java.time.Instant.parse(it) }.isSuccess }
            ?: return Result.failure(IllegalStateException("Review the current pin before removing it."))
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        if (!messageActions.add(messageId)) return Result.failure(IllegalStateException("This message is still updating."))
        try {
            kotlin.coroutines.coroutineContext.ensureActive()
            requireSignedRoomRead(binding)
            val original = messageDao.byId(messageId) ?: return Result.failure(IllegalStateException("Refresh this message before changing its pin."))
            if (original.conversationId != message.conversationId || original.pinnedAt != expected ||
                original.deletedAt != null || message.viewOnce ||
                (original.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true)) {
                return Result.failure(IllegalStateException("The pin changed. Review it before removing it."))
            }
            val watermark = messageEventClock.get()
            val response = inSignedGateway(binding) {
                it.unpinReviewedMessage(messageId, binding.account.owner, original.conversationId, expected)
            }
            requireSignedRoomRead(binding)
            when (response) {
                is PulseResult.Failure -> return Result.failure(apiExceptionOf(response))
                is PulseResult.Success -> messageCacheMutex.withLock {
                    val cleared = database.withTransaction {
                        requireSignedRoomRead(binding)
                        kotlin.coroutines.coroutineContext.ensureActive()
                        // A later relayed or snapshotted re-pin wins over this ACK.
                        val latest = messageDao.byId(messageId)
                        val canApply = (messageEventRevisions[messageId] ?: 0L) <= watermark && latest != null &&
                            latest.conversationId == original.conversationId && latest.pinnedAt == expected && latest.deletedAt == null
                        if (canApply) messageDao.upsertAll(listOf(checkNotNull(latest).copy(pinnedAt = null)))
                        requireSignedRoomRead(binding)
                        canApply
                    }
                    if (cleared) {
                        messageEventRevisions[messageId] = messageEventClock.incrementAndGet()
                        messageCacheChanges.value = messageEventClock.get()
                    }
                }
            }
            requireSignedRoomRead(binding)
            return Result.success(Unit)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
            return Result.failure(error)
        } finally { messageActions.remove(messageId) }
    }

    override fun observeFailedThreadReplies(conversationId: String, rootId: String): Flow<List<OutboxEntry>> {
        val owner = viewerId ?: return kotlinx.coroutines.flow.flowOf(emptyList())
        return outboxDao.observeFailedThread(owner, conversationId, rootId).map { rows -> rows.map { it.toEntry() } }
    }

    override suspend fun retryThreadReply(conversationId: String, rootId: String, clientId: String): Result<Unit> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("Original account is unavailable"))
        return try {
            kotlinx.coroutines.withContext(kotlinx.coroutines.NonCancellable) {
                database.withTransaction {
                    check(!threadIsDenied(rootId)) { "This thread is unavailable. Your reply is still saved." }
                    val root = messageDao.byId(rootId)?.toDomain()
                    check(app.pulse.domain.sync.threadRootAvailable(root, conversationId, rootId)) { "This thread is unavailable. Your reply is still saved." }
                    val echo = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId)
                    check(echo != null && echo.authorId == owner && echo.conversationId == conversationId && echo.threadRootId == rootId) { "This reply does not belong to this thread" }
                    requireNamedMaskClear(owner, conversationId)
                    check(outboxDao.retryFailed(clientId, owner) == 1) { "This reply is no longer awaiting recovery" }
                }
                // Keep the original clientId, envelope and upload receipt. Never create another send.
                scope.launch {
                    try {
                        flushOutbox()
                    } catch (cancelled: kotlinx.coroutines.CancellationException) {
                        throw cancelled
                    } catch (error: Exception) {
                        Log.w(TAG, "Thread reply remains queued", error)
                        scheduleSelfHeal()
                    }
                }
            }
            Result.success(Unit)
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            Result.failure(error)
        }
    }

    override suspend fun discardFailedThreadReply(conversationId: String, rootId: String, clientId: String): Result<Unit> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("Original account is unavailable"))
        return try {
            database.withTransaction {
                // A stale Discard tap must not remove a message already queued for retry.
                check(outboxDao.discardFailedThread(owner, conversationId, rootId, clientId) == 1) { "This saved reply changed; nothing was discarded" }
                messageDao.deleteById(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId)
            }
            Result.success(Unit)
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            Result.failure(error)
        }
    }

    private val threadValidationFence = app.pulse.domain.sync.ThreadValidationFence()
    private val deniedThreads = MutableStateFlow<Set<String>>(emptySet())

    override fun observeThreadAccessDenied(rootId: String): Flow<Boolean> = kotlinx.coroutines.flow.combine(
        wave7Dao.observe(app.pulse.domain.sync.threadDenialKey(rootId)), deniedThreads,
    ) { persisted, memory -> persisted != null || rootId in memory }.distinctUntilChanged()

    private suspend fun threadIsDenied(rootId: String): Boolean = rootId in deniedThreads.value ||
        wave7Dao.get(app.pulse.domain.sync.threadDenialKey(rootId)) != null

    override suspend fun cachedThreadTarget(roomId: String, rootId: String, targetId: String): Pair<Message, Message>? =
        messageCacheMutex.withLock {
            database.withTransaction {
                if (viewerId == null || threadIsDenied(rootId)) return@withTransaction null
                val rows = messageDao.cachedThreadTargetRows(roomId, rootId, targetId).map { it.toDomain() }
                app.pulse.domain.sync.cachedThreadTarget(rows.firstOrNull { it.id == rootId },
                    rows.firstOrNull { it.id == targetId }, roomId, rootId, targetId, denied = false)
            }
        }

    override suspend fun readRetainedReplies(roomId: String, rootId: String): List<PulseRepository.RetainedReply> {
        val binding = captureSignedGateway() ?: throw kotlinx.coroutines.CancellationException("No active account")
        if (dmRetired(roomId)) throw PulseApiException("NOT_FOUND", "Replies are unavailable.", 410)
        val page = when (val response = inSignedGateway(binding) { it.thread(rootId, binding.account.owner, retainedOnly = true) }) {
            is PulseResult.Success -> response.value
            is PulseResult.Failure -> throw apiExceptionOf(response)
        }
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!signedGatewayCurrent(binding) || dmRetired(roomId)) throw kotlinx.coroutines.CancellationException("Room changed")
        val parent = checkNotNull(page.parent) { "Replies are unavailable." }
        check(parent.id == rootId && parent.conversationId == roomId && parent.retainedThread == true) { "Replies are unavailable." }
        val rootDeadline = parent.expiresAt?.let { java.time.Instant.parse(it).toEpochMilli() }
        val now = java.time.Instant.now()
        return page.replies.filter { row ->
            row.deletedAt == null && row.expiresAt?.let { java.time.Instant.parse(it).isAfter(now) } != false
        }.map { row ->
            val plain = row.kind == "text" && row.payload == null && row.viewOnce != true &&
                row.imagePath == null && row.audioPath == null && row.filePath == null
            val deadline = listOfNotNull(rootDeadline, row.expiresAt?.let { java.time.Instant.parse(it).toEpochMilli() }).minOrNull()
            val photo = row.imagePath.takeIf { row.kind == "image" && row.viewOnce != true && row.audioPath == null && row.filePath == null }
            val kind = when {
                row.viewOnce == true -> null
                row.kind == "audio" && row.audioPath != null -> "voice"
                row.kind == "file" && row.filePath != null && row.fileName?.substringAfterLast('.')?.lowercase() in setOf("txt", "csv", "pdf") -> "file"
                else -> null
            }
            PulseRepository.RetainedReply(row.id, if (plain) row.content else "Message content is unavailable in this view.", deadline, photo, kind)
        }
    }

    override suspend fun loadRetainedAttachment(roomId: String, rootId: String, reply: PulseRepository.RetainedReply): PulseRepository.RetainedAttachment {
        val binding = checkNotNull(captureSignedGateway())
        val kind = checkNotNull(reply.attachmentKind)
        check(foregroundProcess() && !dmRetired(roomId)) { "Attachment unavailable." }
        val result = inSignedGateway(binding) { it.retainedAttachment(roomId, rootId, reply.id, kind) }
        check(signedGatewayCurrent(binding) && foregroundProcess() && !dmRetired(roomId)) { "Attachment unavailable." }
        return signedGatewayResult(result).getOrThrow()
    }

    override suspend fun renewRetainedAttachment(roomId: String, rootId: String, reply: PulseRepository.RetainedReply,
        attachment: PulseRepository.RetainedAttachment): Long? {
        val binding = checkNotNull(captureSignedGateway())
        check(foregroundProcess() && !dmRetired(roomId)) { "Attachment unavailable." }
        val result = inSignedGateway(binding) { it.retainedAttachmentProof(binding.account.owner, roomId, rootId, reply.id, attachment) }
        check(signedGatewayCurrent(binding) && foregroundProcess() && !dmRetired(roomId)) { "Attachment unavailable." }
        return signedGatewayResult(result).getOrThrow()
    }

    private suspend fun retainedPhotoReview(binding: SignedGatewayBinding, roomId: String, rootId: String,
        reply: PulseRepository.RetainedReply, size: Int, digest: String): Long? {
        val path = checkNotNull(reply.photo)
        val response = inSignedGateway(binding) {
            it.confirmReviewedRoomPhoto(binding.account.owner, roomId, reply.id, rootId, path, size, digest, retained = true)
        }
        check(signedGatewayCurrent(binding) && foregroundProcess() && !dmRetired(roomId)) { "Photo unavailable." }
        return signedGatewayResult(response).getOrThrow()
    }

    override suspend fun readRetainedPhoto(roomId: String, rootId: String, reply: PulseRepository.RetainedReply): PulseRepository.RetainedPhoto {
        val binding = checkNotNull(captureSignedGateway())
        val path = checkNotNull(reply.photo)
        fun current() = signedGatewayCurrent(binding) && foregroundProcess()
        check(current() && !dmRetired(roomId)) { "Photo unavailable." }
        val response = inSignedGateway(binding) {
            // The read-only viewer is foreground-only and never falls back
            // from the approved unmetered network to a mobile connection.
            it.downloadReviewedRoomPhoto(context, roomId, reply.id, path, true, ::current, retainedRoot = rootId)
        }
        val bytes = signedGatewayResult(response).getOrThrow()
        val digest = java.security.MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        val expiry = retainedPhotoReview(binding, roomId, rootId, reply, bytes.size, digest)
        return PulseRepository.RetainedPhoto(bytes, digest, expiry)
    }

    override suspend fun confirmRetainedPhoto(roomId: String, rootId: String, reply: PulseRepository.RetainedReply,
        photo: PulseRepository.RetainedPhoto): Long? {
        val binding = checkNotNull(captureSignedGateway())
        check(foregroundProcess() && !dmRetired(roomId)) { "Photo unavailable." }
        return retainedPhotoReview(binding, roomId, rootId, reply, photo.bytes.size, photo.digest)
    }

    override suspend fun loadThread(rootId: String): Pair<Message, List<Message>> {
        val owner = viewerId ?: throw kotlinx.coroutines.CancellationException("No active account")
        val epoch = attachmentSession
        val ticket = messageCacheMutex.withLock { requireConversationOwner(owner, epoch); threadValidationFence.begin(rootId) }
        val watermark = messageFetchFence()
        try {
            requireConversationOwner(owner, epoch)
            val page = when (val r = api.thread(rootId, owner)) {
                is PulseResult.Success -> r.value
                is PulseResult.Failure -> throw apiExceptionOf(r)
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireConversationOwner(owner, epoch)
            return messageCacheMutex.withLock {
                requireConversationOwner(owner, epoch)
                if (!threadValidationFence.isCurrent(rootId, ticket)) throw PulseApiException("CONFLICT", "A newer thread check superseded this one. Try again.", 409)
                val parent = page.parent?.toDomain() ?: throw IllegalStateException("Thread parent missing")
                if (parent.id != rootId || parent.threadRootId != null) throw IllegalStateException("Unexpected thread parent")
                val known = messageDao.byId(rootId)
                check(known == null || known.conversationId == parent.conversationId) { "Unexpected thread room" }
                val accepted = database.withTransaction {
                    requireConversationOwner(owner, epoch)
                    val raw = listOf(parent) + page.replies.map { it.toDomain() }.filter {
                        it.threadRootId == rootId && it.conversationId == parent.conversationId
                    }
                    val merged = cacheFetchedMessagesLocked(raw, watermark)
                    val currentParent = merged.firstOrNull { it.id == rootId }
                    if (!app.pulse.domain.sync.threadRootAvailable(currentParent, parent.conversationId, rootId)) {
                        throw PulseApiException("NOT_FOUND", "This thread is no longer available", 410)
                    }
                    wave7Dao.delete(app.pulse.domain.sync.threadDenialKey(rootId))
                    requireConversationOwner(owner, epoch)
                    checkNotNull(currentParent) to merged.filter { it.threadRootId == rootId }
                }
                deniedThreads.value = deniedThreads.value - rootId
                accepted
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            if (app.pulse.domain.sync.threadAccessDenied((error as? PulseApiException)?.status)) {
                // Navigation cancellation must not forget an explicit refusal already received.
                kotlinx.coroutines.withContext(kotlinx.coroutines.NonCancellable) {
                    messageCacheMutex.withLock {
                        if (viewerId == owner && attachmentSession == epoch && threadValidationFence.isCurrent(rootId, ticket)) {
                            deniedThreads.value = deniedThreads.value + rootId
                            try {
                                wave7Dao.upsert(Wave7CacheEntity(app.pulse.domain.sync.threadDenialKey(rootId), "denied", System.currentTimeMillis()))
                            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                throw cancelled
                            } catch (storage: Exception) {
                                Log.w(TAG, "Thread refusal could not be persisted", storage)
                            }
                        }
                    }
                }
            }
            throw error
        } finally { threadValidationFence.finish(rootId, ticket) }
    }

    /** Transport-only fallback. Never renews authorization or clears a denial. */
    private suspend fun cachedThreadWindow(room: String, rootId: String, anchorId: String?,
        before: app.pulse.domain.sync.MessageHistoryCursor?, after: app.pulse.domain.sync.MessageHistoryCursor?,
        center: app.pulse.domain.sync.MessageHistoryCursor?): app.pulse.domain.sync.MessageWindow? {
        if (threadIsDenied(rootId)) return null
        val parent = messageDao.byId(rootId)?.toDomain() ?: return null
        if (!app.pulse.domain.sync.threadRootAvailable(parent, room, rootId)) return null
        val now = System.currentTimeMillis()
        val anchor = (anchorId ?: center?.id)?.let { messageDao.byId(it)?.toDomain() }
            ?.takeIf { it.conversationId == room && it.threadRootId == rootId && (center == null || it.createdAt == center.createdAt) }
        if (anchorId != null && app.pulse.domain.sync.cachedThreadTarget(parent, anchor, room, rootId, anchorId, false, now) == null) return null
        suspend fun slice(position: app.pulse.domain.sync.MessageHistoryCursor?, forward: Boolean, size: Int) =
            messageDao.cachedThreadSlice(room, rootId, position?.createdAt, position?.id, forward, size, now).map { it.toDomain() }
        val midpoint = anchor?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) } ?: center
        val rows = if (midpoint != null) slice(midpoint, false, 30).reversed() + listOfNotNull(anchor) + slice(midpoint, true, 30)
            else if (after != null) slice(after, true, 60) else slice(before, false, 60).reversed()
        val older = rows.firstOrNull()?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) } ?: before ?: after ?: center
        val newer = rows.lastOrNull()?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) } ?: after ?: before ?: center
        return app.pulse.domain.sync.MessageWindow(rows, parent, rootId, older, newer,
            older != null && slice(older, false, 1).isNotEmpty(), newer != null && slice(newer, true, 1).isNotEmpty(), cachedOnly = true)
    }

    override suspend fun threadWindow(conversationId: String, rootId: String, anchorId: String?,
        before: app.pulse.domain.sync.MessageHistoryCursor?, after: app.pulse.domain.sync.MessageHistoryCursor?, center: app.pulse.domain.sync.MessageHistoryCursor?): app.pulse.domain.sync.MessageWindow {
        val binding = captureSignedGateway() ?: throw kotlinx.coroutines.CancellationException("No signed-in room session")
        return fetchBoundThreadWindow(binding, conversationId, rootId, anchorId, before, after, center)
    }

    private suspend fun fetchBoundThreadWindow(binding: SignedGatewayBinding, conversationId: String, rootId: String, anchorId: String?,
        before: app.pulse.domain.sync.MessageHistoryCursor?, after: app.pulse.domain.sync.MessageHistoryCursor?,
        center: app.pulse.domain.sync.MessageHistoryCursor?, allowOffline: Boolean = true): app.pulse.domain.sync.MessageWindow {
        val owner = binding.account.owner
        val ticket = messageCacheMutex.withLock { requireSignedRoomRead(binding); threadValidationFence.begin(rootId) }
        val watermark = messageFetchFence()
        try {
            requireSignedRoomRead(binding)
            val page = when (val r = inSignedGateway(binding) { it.messageWindow(conversationId, anchorId, rootId, before, after, center, owner) }) {
                is PulseResult.Success -> r.value
                is PulseResult.Failure -> throw apiExceptionOf(r)
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireSignedRoomRead(binding)
            return messageCacheMutex.withLock {
                requireSignedRoomRead(binding)
                if (!threadValidationFence.isCurrent(rootId, ticket)) throw PulseApiException("CONFLICT", "A newer thread check superseded this one. Try again.", 409)
                check(page.messageWindowVersion == 1 && page.conversationId == conversationId && page.threadId == rootId &&
                    page.anchorId == anchorId && page.messages.size <= 200 &&
                    page.messages.all { it.conversationId == conversationId && it.parentId == rootId } &&
                    (anchorId == null || page.messages.any { it.id == anchorId })) { "Unexpected thread window" }
                val parent = page.parent?.toDomain() ?: throw IllegalStateException("Thread parent missing")
                if (parent.id != rootId || parent.threadRootId != null || parent.conversationId != conversationId) throw IllegalStateException("Unexpected thread parent")
                val known = messageDao.byId(rootId)
                check(known == null || known.conversationId == parent.conversationId) { "Unexpected thread room" }
                val accepted = database.withTransaction {
                    requireSignedRoomRead(binding)
                    val raw = listOf(parent) + page.messages.map { it.toDomain() }.filter {
                        it.threadRootId == rootId && it.conversationId == parent.conversationId
                    }
                    val merged = cacheFetchedMessagesLocked(raw, watermark, binding)
                    val currentParent = merged.firstOrNull { it.id == rootId }
                    if (!app.pulse.domain.sync.threadRootAvailable(currentParent, parent.conversationId, rootId)) {
                        throw PulseApiException("NOT_FOUND", "This thread is no longer available", 410)
                    }
                    wave7Dao.delete(app.pulse.domain.sync.threadDenialKey(rootId))
                    requireSignedRoomRead(binding)
                    checkNotNull(currentParent) to merged.filter { it.threadRootId == rootId }
                }
                requireSignedRoomRead(binding)
                deniedThreads.value = deniedThreads.value - rootId
                app.pulse.domain.sync.MessageWindow(accepted.second, accepted.first, rootId,
                    page.olderCursor?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) },
                    page.newerCursor?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) }, page.hasOlder, page.hasNewer)
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            requireSignedRoomRead(binding)
            if (allowOffline && app.pulse.domain.sync.mayUseOfflineThread(error)) {
                val cached = messageCacheMutex.withLock {
                    requireSignedRoomRead(binding)
                    if (!threadValidationFence.isCurrent(rootId, ticket)) throw error
                    database.withTransaction { cachedThreadWindow(conversationId, rootId, anchorId, before, after, center) }
                }
                requireSignedRoomRead(binding)
                if (cached != null) return cached
            }
            if (app.pulse.domain.sync.threadAccessDenied((error as? PulseApiException)?.status)) {
                // Navigation cancellation must not forget an explicit refusal already received.
                kotlinx.coroutines.withContext(kotlinx.coroutines.NonCancellable) {
                    messageCacheMutex.withLock {
                        if (signedGatewayCurrent(binding) && threadValidationFence.isCurrent(rootId, ticket)) {
                            deniedThreads.value = deniedThreads.value + rootId
                            try {
                                wave7Dao.upsert(Wave7CacheEntity(app.pulse.domain.sync.threadDenialKey(rootId), "denied", System.currentTimeMillis()))
                            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                                throw cancelled
                            } catch (storage: Exception) {
                                Log.w(TAG, "Thread refusal could not be persisted", storage)
                            }
                        }
                    }
                }
            }
            throw error
        } finally { threadValidationFence.finish(rootId, ticket) }
    }

    override suspend fun messagesPage(conversationId: String, before: String?, limit: Int): Pair<List<Message>, Boolean> {
        val anchor = before?.let { messageDao.byId(it)?.takeIf { row -> row.conversationId == conversationId }
            ?: messageDao.firstAtTimestamp(conversationId, it) }
        return fetchMessagePage(conversationId, anchor?.createdAt ?: before, anchor?.id, limit)
    }

    override suspend fun messagesBefore(conversationId: String, beforeId: String, beforeCreatedAt: String, limit: Int): Pair<List<Message>, Boolean> =
        fetchMessagePage(conversationId, beforeCreatedAt, beforeId, limit)

    override suspend fun historyPage(conversationId: String, before: app.pulse.domain.sync.MessageHistoryCursor?, limit: Int): app.pulse.domain.sync.MessageHistoryPage =
        fetchHistoryPage(conversationId, before?.createdAt, before?.id, limit)

    override fun boundRoomHistory(conversationId: String): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val id = Regex("[A-Za-z0-9_-]{1,128}")
        if (!id.matches(conversationId)) return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }

            override suspend fun roomTopicHistoryPage(conversationId: String, topicId: String?,
                before: app.pulse.domain.sync.MessageHistoryCursor?, limit: Int): app.pulse.domain.sync.MessageHistoryPage {
                check(conversationId == thisRoom && (topicId == null || id.matches(topicId)))
                requireSignedRoomRead(binding)
                check(!dmRetired(thisRoom)) { "The conversation is unavailable." }
                return fetchBoundHistoryPage(binding, thisRoom, before?.createdAt, before?.id, limit, topicId)
            }

            private val thisRoom = conversationId
        }
    }

    private suspend fun fetchMessagePage(conversationId: String, before: String?, beforeId: String?, limit: Int): Pair<List<Message>, Boolean> {
        val page = fetchHistoryPage(conversationId, before, beforeId, limit)
        return page.messages to page.hasMore
    }

    private suspend fun fetchHistoryPage(conversationId: String, before: String?, beforeId: String?, limit: Int): app.pulse.domain.sync.MessageHistoryPage {
        val binding = captureSignedGateway() ?: throw kotlinx.coroutines.CancellationException("No signed-in room session")
        return fetchBoundHistoryPage(binding, conversationId, before, beforeId, limit, null)
    }

    private suspend fun fetchBoundHistoryPage(binding: SignedGatewayBinding, conversationId: String, before: String?, beforeId: String?,
        limit: Int, topicId: String?): app.pulse.domain.sync.MessageHistoryPage {
        val watermark = messageFetchFence()
        val page = when (val r = inSignedGateway(binding) {
            it.messages(conversationId, limit, before, topicId = topicId, beforeId = beforeId, expectedOwner = binding.account.owner)
        }) {
            is PulseResult.Success -> r.value
            is PulseResult.Failure -> throw apiExceptionOf(r)
        }
        requireSignedRoomRead(binding)
        val raw = page.messages.map { it.toDomain() }
        val positions = raw.map { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) }
        if (before != null && beforeId != null) {
            val limitPosition = app.pulse.domain.sync.MessageHistoryCursor(beforeId, before)
            check(positions.all { it.precedes(limitPosition) }) { "History returned a repeated page." }
        }
        require(positions.all { runCatching { java.time.Instant.parse(it.createdAt) }.isSuccess })
        val result = app.pulse.domain.sync.MessageHistoryPage.fromResponse(raw, cacheFetchedMessages(raw, watermark, binding), page.hasMore)
        requireSignedRoomRead(binding)
        return result
    }

    override suspend fun messageWindow(conversationId: String, anchorId: String?, threadId: String?,
        before: app.pulse.domain.sync.MessageHistoryCursor?, after: app.pulse.domain.sync.MessageHistoryCursor?
    ): app.pulse.domain.sync.MessageWindow {
        val binding = captureSignedGateway() ?: throw kotlinx.coroutines.CancellationException("No signed-in room session")
        return fetchBoundMessageWindow(binding, conversationId, anchorId, threadId, before, after)
    }

    private suspend fun fetchBoundMessageWindow(binding: SignedGatewayBinding, conversationId: String, anchorId: String?, threadId: String?,
        before: app.pulse.domain.sync.MessageHistoryCursor?, after: app.pulse.domain.sync.MessageHistoryCursor?,
        focusedQuote: Boolean = false): app.pulse.domain.sync.MessageWindow {
        val watermark = messageFetchFence()
        val page = when (val response = inSignedGateway(binding) { it.messageWindow(conversationId, anchorId, threadId, before, after, expectedOwner = binding.account.owner) }) {
            is PulseResult.Success -> response.value
            is PulseResult.Failure -> throw apiExceptionOf(response)
        }
        requireSignedRoomRead(binding)
        check(page.messageWindowVersion == 1 && page.conversationId == conversationId && page.anchorId == anchorId &&
            (threadId == null || page.threadId == threadId) && page.messages.size <= 200 &&
            page.messages.all { it.conversationId == conversationId && it.parentId == page.threadId } &&
            (anchorId == null || page.messages.any { it.id == anchorId })) { "Unexpected message window" }
        if (page.threadId != null) check(page.parent?.id == page.threadId && page.parent?.conversationId == conversationId && page.parent?.parentId == null) { "Unexpected thread parent" }
        if (focusedQuote) {
            // An isolated quote is not an earlier page or a thread admission.
            // Only a single top-level row reaches cache; a child is admitted
            // through the separate canonical signed thread check.
            val raw = page.messages.single { it.id == anchorId }.toDomain()
            val rows = if (page.threadId == null) cacheFetchedMessages(listOf(raw), watermark, binding) else listOf(raw)
            requireSignedRoomRead(binding)
            return app.pulse.domain.sync.MessageWindow(rows, null, page.threadId, null, null, false, false)
        }
        val incoming = (listOfNotNull(page.parent) + page.messages).map { it.toDomain() }
        val current = cacheFetchedMessages(incoming, watermark, binding)
        return app.pulse.domain.sync.MessageWindow(
            current.filter { it.threadRootId == page.threadId }, current.firstOrNull { it.id == page.threadId }, page.threadId,
            page.olderCursor?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) },
            page.newerCursor?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) }, page.hasOlder, page.hasNewer)
    }

    override suspend fun searchInConversation(conversationId: String, query: String): List<Message> {
        if (query.isBlank()) return emptyList()
        val binding = captureSignedGateway() ?: throw kotlinx.coroutines.CancellationException("No signed-in room session")
        val watermark = messageFetchFence()
        val page = when (val r = inSignedGateway(binding) { it.searchInConversation(conversationId, query, expectedOwner = binding.account.owner) }) {
            is PulseResult.Success -> r.value
            is PulseResult.Failure -> throw IllegalStateException("${r.kind}: ${r.message}")
        }
        requireSignedRoomRead(binding)
        val rows = page.messages.map { it.toDomain() }
        return cacheFetchedMessages(rows, watermark, binding)
    }

    override suspend fun uploadMedia(dataUrl: String): Result<String> =
        when (val r = api.uploadMedia(dataUrl)) {
            is PulseResult.Success -> {
                val path = r.value.filePath
                if (path.isNullOrBlank()) {
                    Result.failure(IllegalStateException("upload returned no filePath"))
                } else {
                    Result.success(path)
                }
            }
            is PulseResult.Failure -> Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
        }

    override suspend fun uploadStoryPhoto(dataUrl: String, clientKey: String): Result<String> =
        boundStoryComposer()?.uploadStoryPhoto(dataUrl, clientKey) ?: storyScopeUnavailable()

    private suspend fun uploadBoundStoryPhoto(scope: SignedGatewayBinding, dataUrl: String, clientKey: String): Result<String> {
        val prefix = "data:image/jpeg;base64,"
        if (!dataUrl.startsWith(prefix) || dataUrl.length > prefix.length + 4_500_000 ||
            !clientKey.matches(Regex("[a-zA-Z0-9_-]{16,128}"))) {
            return Result.failure(IllegalArgumentException("Choose a smaller story photo."))
        }
        val bytes = try {
            android.util.Base64.decode(dataUrl.substring(prefix.length), android.util.Base64.DEFAULT)
        } catch (invalid: IllegalArgumentException) {
            return Result.failure(invalid)
        }
        val owner = scope.account.owner
        return when (val response = inSignedGateway(scope) { it.uploadMedia(dataUrl, clientKey) }) {
            is PulseResult.Success -> runCatching {
                val receipt = response.value
                receipt.receipt?.let { proof ->
                    check(proof.matches(owner, clientKey, "image/jpeg", bytes)) { "Story photo upload did not match the request" }
                }
                val path = checkNotNull(receipt.filePath)
                check(path.removePrefix("/api/uploads/").matches(Regex("[a-zA-Z0-9][a-zA-Z0-9._-]{0,180}"))) {
                    "Story photo upload not confirmed"
                }
                path
            }
            is PulseResult.Failure -> Result.failure(
                if (response.provesStoryUploadExpiry(owner, clientKey, "image/jpeg", bytes)) StoryUploadExpired()
                else apiExceptionOf(response)
            )
        }
    }

    override fun boundMessageForward(source: Message): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        if (source.isDeleted || source.viewOnce || source.hasUnrevealedMask || source.id.startsWith("local_")) return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override val viewerId get() = binding.account.owner
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun forwardMessage(targetConversationId: String, source: Message): Result<Message> =
                enqueueReviewedForward(binding, targetConversationId, source, expected = thisReviewedSource)

            private val thisReviewedSource = source
        }
    }

    /** Only a picker bound at review can enqueue a forward. */
    override suspend fun forwardMessage(targetConversationId: String, source: Message): Result<Message> =
        Result.failure(IllegalStateException("Reopen the original message before forwarding."))

    private suspend fun enqueueReviewedForward(binding: SignedGatewayBinding, targetConversationId: String,
        source: Message, expected: Message): Result<Message> {
        val owner = binding.account.owner
        val epoch = binding.account.epoch
        val clientId = java.util.UUID.randomUUID().toString()
        try {
            kotlin.coroutines.coroutineContext.ensureActive()
            val temp = database.withTransaction {
                requireConversationOwner(owner, epoch)
                requireSignedRoomRead(binding)
                val current = messageDao.byId(expected.id)?.toDomain()
                    ?: throw IllegalStateException("Refresh the original message before forwarding it.")
                check(ForwardMessagePlan.matchesReviewedSource(expected, source) &&
                    ForwardMessagePlan.matchesReviewedSource(expected, current)) {
                    "The original message changed. Open it again before forwarding."
                }
                check(!dmRetired(current.conversationId) && !dmRetired(targetConversationId)) {
                    "Refresh the source and destination chats before forwarding."
                }
                current.threadRootId?.let { rootId ->
                    val root=messageDao.byId(rootId)?.toDomain()
                    check(!threadIsDenied(rootId) && app.pulse.domain.sync.threadRootAvailable(
                        root, current.conversationId, rootId)) { "This thread is unavailable. Nothing was forwarded." }
                    check(root?.expiresAtEpochMs == null) { "Disappearing messages stay in their original chat." }
                }
                val sourceRoom = conversationDao.byId(current.conversationId)?.toDomain()
                val targetRoom = conversationDao.byId(targetConversationId)?.toDomain()
                check(sourceRoom?.memberIds?.contains(owner) == true && targetRoom?.memberIds?.contains(owner) == true) {
                    "Refresh the source and destination chats before forwarding."
                }
                requireNamedMaskClear(owner, targetConversationId)
                val plan = ForwardMessagePlan.create(current, targetConversationId, owner, clientId, System.currentTimeMillis())
                messageDao.upsertAll(listOf(MessageEntity.from(plan.message)))
                outboxDao.insert(OutboxEntity(conversationId = targetConversationId, clientId = clientId,
                    content = plan.message.body, kind = plan.kind, createdAt = plan.message.createdAt,
                    wirePayload = ForwardMessagePlan.encodeReview(expected, plan.message.payload)))
                requireSignedRoomRead(binding)
                requireConversationOwner(owner, epoch)
                kotlin.coroutines.coroutineContext.ensureActive()
                plan.message
            }
            // The account-owned dispatcher survives closing this picker. Its saved
            // clientId/media/payload remain identical after lost replies or restart.
            eventsBus.tryEmit(PulseEvent.OutboxQueued(clientId, targetConversationId))
            scope.launch {
                try { flushOutbox() } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
                    Log.w(TAG, "Forward remains queued", error); scheduleSelfHeal()
                }
            }
            return Result.success(temp)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { return Result.failure(error) }
    }

    override suspend fun setServerDraft(conversationId: String, draft: String) {
        // Ancillary writers use the same local journal rather than bypass CAS.
        saveDraft(conversationId,draft)
    }

    override suspend fun myRole(conversationId: String): Result<String?> =
        readConversationSnapshot(conversationId) { dto, owner ->
            Result.success(dto.members.firstOrNull { it.id == owner }?.role)
        }.map { it.first }

    override fun boundNativeCallAlerts(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override val viewerId: String get() = binding.account.owner
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundNativeCallAlerts(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }

            override suspend fun confirmNativeCallAlert(alert: app.pulse.domain.model.NativeCallAlert): Result<Long> =
                nativeCallAlertState(alert).mapCatching { checkNotNull(it) { "Call alert unavailable." } }

            override suspend fun nativeCallAlertState(alert: app.pulse.domain.model.NativeCallAlert): Result<Long?> =
                signedCallAlertState(binding, alert)
        }
    }

    override suspend fun nativeCallAlertState(alert: app.pulse.domain.model.NativeCallAlert): Result<Long?> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Call alert unavailable."))
        return signedCallAlertState(binding, alert)
    }

    private suspend fun signedCallAlertState(
        binding: SignedGatewayBinding, alert: app.pulse.domain.model.NativeCallAlert,
    ): Result<Long?> {
        requireSignedRoomRead(binding)
        if (!alert.validFor(binding.account.owner, binding.account.gateway)) {
            return Result.failure(IllegalStateException("Call alert unavailable."))
        }
        val response = inSignedGateway(binding) { it.nativeCallAlertState(alert) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(response)
    }

    override suspend fun conversationDetail(conversationId: String): Result<Conversation> =
        readConversationSnapshot(conversationId) { _, _ -> Result.success(Unit) }.map { it.second }

    // REM-A group governance + scheduling (web group-info-sheet parity)

    /** Live group meta - ALSO upserts the Room conversation cache (rename TTL etc. flow into the list). */
    override suspend fun groupMeta(conversationId: String): Result<GroupMeta> {
        return try {
            val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
            val owner = binding.account.owner
            val epoch = binding.account.epoch
            val privacyRead = prefsLocalStore.roomPrivacy.readTicket(conversationId)
            requireConversationOwner(owner, epoch)
            val result = readConversationSnapshot(conversationId, binding) { dto, owner ->
                val ttl = dto.ttlSeconds
                val slow = dto.slowModeSeconds
                val broadcast = dto.broadcastMode
                val roomPrivacy = dto.screenPrivacy
                val personalPrivacy = dto.myScreenPrivacy
                if (dto.id != conversationId || dto.members.none { it.id == owner } ||
                    ttl == null || slow == null || broadcast == null || roomPrivacy == null || personalPrivacy == null ||
                    dto.ttlRevision?.let { it < 0 } == true ||
                    ttl !in listOf(0, 86_400, 604_800, 2_592_000) || slow !in listOf(0, 5, 10, 30, 60, 300)) {
                    Result.failure(PulseApiException("SERVER", "Room settings were incomplete. Refresh before changing them."))
                } else {
                    Result.success(
                        GroupMeta(
                            myRole = dto.members.firstOrNull { it.id == owner }?.role,
                            isGroup = dto.isGroup,
                            ttlSeconds = ttl,
                            broadcastMode = broadcast,
                            slowModeSeconds = slow,
                            screenPrivacy = roomPrivacy,
                            myScreenPrivacy = personalPrivacy,
                            inviteCode = dto.inviteCode,
                            // R6 - M5: the server computes dmBlocked for DM details
                            // only (src/lib/serializers.ts buildConversationDetail).
                            dmBlocked = dto.dmBlocked == true,
                            // R70 - the web room-info page's live detail fields.
                            description = dto.description,
                            photo = dto.photo,
                            myMutedUntilIso = dto.mutedUntil,
                            myStreakCount = streakCountOf(dto.myStreak),
                            myStreakBest = streakBestOf(dto.myStreak),
                            deadStreakCount = streakCountOf(dto.deadStreak),
                            lostStreakCount = streakCountOf(dto.lostStreak),
                            lostStreakBest = streakBestOf(dto.lostStreak),
                            ttlRevision = dto.ttlRevision,
                            roomTimerReview = dto.ttlRevision?.takeIf { dto.isSelf != true && it >= 0 && it < Long.MAX_VALUE }
                                ?.let { signedTimerReview(binding, conversationId, ttl, it) },
                        ),
                    )
                }
            }.map { it.first }

            result.map { meta ->
                prefsLocalStore.roomPrivacy.mergeSnapshot(privacyRead, meta.myScreenPrivacy) {
                    signedGatewayCurrent(binding)
                }
                val local = prefsLocalStore.roomPrivacy.observe(conversationId).first()
                requireSignedRoomRead(binding)
                meta.copy(myScreenPrivacy = local.on ?: true)
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
            Result.failure(error)
        }
    }

    /** PATCH /api/conversations/{id} - every success carries the updated detail; refresh the cache. */
    private suspend fun patchGroupMeta(
        conversationId: String,
        name: String? = null,
        broadcast: Boolean? = null,
    ): Result<Unit> = withRoomMutation(conversationId) { owner, epoch ->
        when (val r = api.patchConversation(conversationId, owner, name = name, broadcast = broadcast)) {
            is PulseResult.Success -> {
                requireConversationOwner(owner, epoch)
                cacheConversation(r.value, owner, epoch)
                Result.success(Unit)
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }
    }

    override suspend fun renameGroup(conversationId: String, name: String): Result<Unit> =
        patchGroupMeta(conversationId, name = name)

    override suspend fun setGroupBroadcast(conversationId: String, broadcast: Boolean): Result<Unit> =
        patchGroupMeta(conversationId, broadcast = broadcast)

    override suspend fun setScreenPrivacy(conversationId: String, on: Boolean): Result<Unit> =
        Result.failure(IllegalStateException("Review the current room screen-security setting."))

    override suspend fun setScreenPrivacy(conversationId: String, on: Boolean, reviewed: Boolean): Result<Unit> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to change room screen security."))
        return withRoomMutation(conversationId, binding) { owner, epoch ->
            when (val response = inSignedGateway(binding) { it.setReviewedRoomScreenPrivacy(conversationId, owner, reviewed, on) }) {
                is PulseResult.Success -> {
                    cacheConversation(response.value, owner, epoch, binding = binding)
                    Result.success(Unit)
                }
                is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
            }
        }
    }

    // R2-A - round-2 parity (automations · webhooks · recap · privacy · photo)

    private val roomPrivacyWrites = SettingsWriteQueue(scope)
    private data class ScreenPrivacyReview(val binding: SignedGatewayBinding,
        val room: String, val original: String, val remoteOn: Boolean, val revision: String, val reviewedAt: Long)
    private val screenPrivacyReview = java.util.concurrent.atomic.AtomicReference<ScreenPrivacyReview?>()

    override fun observePersonalScreenPrivacy(conversationId: String) = prefsLocalStore.roomPrivacy.observe(conversationId)
    override suspend fun setMyScreenPrivacy(conversationId: String, on: Boolean): Result<Unit> = writePersonalPrivacy(conversationId, on)
    override suspend fun retryPersonalScreenPrivacy(conversationId: String): Result<Unit> = writePersonalPrivacy(conversationId, null)

    private suspend fun writePersonalPrivacy(room: String, on: Boolean?): Result<Unit> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        fun owns() = viewerId == owner && attachmentSession == epoch
        val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch }
        // Only an explicit retry can acknowledge a conflict already shown to the user.
        val confirmation = if (on == null) screenPrivacyReview.get()?.takeIf {
            it.room == room && it.binding.account == binding?.account && signedGatewayCurrent(it.binding) &&
                System.nanoTime() - it.reviewedAt < 120_000_000_000L
        } else {
            screenPrivacyReview.get()?.takeIf { it.room == room }?.let { screenPrivacyReview.compareAndSet(it, null) }
            null
        }
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        return roomPrivacyWrites.submit(
            prepare = {
                requireConversationOwner(owner, epoch)
                conversationSnapshots.invalidate(room)
                if (on == null) prefsLocalStore.roomPrivacy.pending(room)
                else prefsLocalStore.roomPrivacy.stage(room, on, ::owns)
            },
            send = { ticket ->
                requireConversationOwner(owner, epoch)
                if (ticket == null || !prefsLocalStore.roomPrivacy.current(ticket)) Result.success(Unit)
                else if (binding == null) Result.failure(IllegalStateException(
                    "Your local screen-security choice is kept. Sign in and retry syncing it."))
                else withRoomMutation(room, binding) { _, _ ->
                    if (!prefsLocalStore.roomPrivacy.current(ticket)) Result.success(Unit)
                    else synchronizePersonalScreenPrivacy(binding, ticket, confirmation)
                }
            },
        ).await()
    }

    private suspend fun synchronizePersonalScreenPrivacy(binding: SignedGatewayBinding,
        requested: app.pulse.data.local.RoomPrivacyLocalStore.Write, confirmation: ScreenPrivacyReview?): Result<Unit> {
        val room = requested.room
        val owner = binding.account.owner
        val journal = prefsLocalStore.roomPrivacy
        val state = when (val result = inSignedGateway(binding) { it.reviewedPersonalPrivacy(room, owner) }) {
            is PulseResult.Success -> result.value
            is PulseResult.Failure -> return Result.failure(if (result.status == 404)
                IllegalStateException("This server couldn't confirm reviewed screen security. Your local choice is kept.")
                else apiExceptionOf(result))
        }
        requireSignedRoomRead(binding)
        // A queued retry may have captured the ticket before the first send bound it.
        var ticket = journal.pending(room)?.takeIf { it.id == requested.id } ?: return Result.success(Unit)
        fun conflict(): Result<Unit> {
            screenPrivacyReview.set(ScreenPrivacyReview(binding, room, ticket.id, state.on, state.revision, System.nanoTime()))
            val server = if (state.on) "on" else "off"
            return Result.failure(IllegalStateException(
                "Server screen security is $server. Your local choice is kept. Tap Retry to apply it to the server."))
        }
        fun clearReview() {
            screenPrivacyReview.get()?.takeIf { it.room == room && it.original == ticket.id }?.let {
                screenPrivacyReview.compareAndSet(it, null)
            }
        }
        if ((ticket.remoteRevision == null && state.on == ticket.on) ||
            (ticket.remoteRevision != null && state.operation == ticket.id &&
                state.previous == ticket.remoteRevision && state.on == ticket.on)) {
            journal.acknowledge(ticket, ticket.on) { signedGatewayCurrent(binding) }
            clearReview()
            return Result.success(Unit)
        }
        if (confirmation != null && confirmation.original == ticket.id &&
            confirmation.revision == state.revision && confirmation.remoteOn == state.on &&
            screenPrivacyReview.compareAndSet(confirmation, null)) {
            ticket = journal.restageReviewed(ticket, state.on, state.revision) { signedGatewayCurrent(binding) }
                ?: return Result.success(Unit)
        }
        val revision = if (ticket.remoteRevision != null) {
            val pinned = checkNotNull(ticket.remoteRevision)
            if (pinned != state.revision) return conflict()
            pinned
        } else {
            if (state.on != ticket.reviewedOn) return conflict()
            if (!journal.bindRemote(ticket, state.revision) { signedGatewayCurrent(binding) }) return Result.success(Unit)
            state.revision
        }
        requireSignedRoomRead(binding)
        if (!journal.current(ticket)) return Result.success(Unit)
        return when (val result = inSignedGateway(binding) {
            it.setReviewedPersonalPrivacy(room, owner, ticket.on, revision, ticket.id)
        }) {
            is PulseResult.Success -> {
                requireSignedRoomRead(binding)
                journal.acknowledge(ticket, ticket.on) { signedGatewayCurrent(binding) }
                clearReview()
                Result.success(Unit)
            }
            is PulseResult.Failure -> if (result.status == 409) {
                clearReview()
                Result.failure(IllegalStateException("Server screen security changed. Tap Retry to see the new setting before applying yours."))
            } else Result.failure(apiExceptionOf(result))
        }
    }

    override suspend fun setGroupPhoto(conversationId: String, photoPath: String): Result<Unit> = withRoomMutation(conversationId) { owner, epoch ->
        when (val r = api.patchConversation(conversationId, owner, photo = normalizeUploadPath(photoPath))) {
            is PulseResult.Success -> {
                requireConversationOwner(owner, epoch)
                cacheConversation(r.value, owner, epoch)
                Result.success(Unit)
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }
    }

    /** Section 12 item 1 - the full automations list, walked over the keyed
     * pages (bounded); the server orders createdAt DESC, id DESC. */
    override suspend fun automations(conversationId: String): Result<List<Automation>> =
        walkIntegrationPages(
            fetch = { owner, cursor -> api.automations(conversationId, owner, cursor, INTEGRATION_PAGE_LIMIT) },
            rows = { page -> page.automations.map { it.toDomain() } },
            pageMeta = { it.page },
        )

    /** Section 12 item 1 - ONE keyed page (cursor null = first page, limit 1..200). */
    override suspend fun automationsPage(conversationId: String, cursor: String?, limit: Int?): Result<IntegrationPage<Automation>> =
        ownedAccountRequest { api.automations(conversationId, it, cursor, limit) }.map { page ->
            IntegrationPage(
                rows = page.automations.map { it.toDomain() },
                revision = page.revision,
                nextCursor = page.page?.nextCursor,
                hasMore = page.page?.hasMore ?: false,
            )
        }

    /** Section 12 item 2 - the create identity is journaled BEFORE the wire; a
     * lost ACK replays the SAME clientId so the server answers the same rule
     * (replayed=true) instead of duplicating it. */
    override suspend fun createAutomation(conversationId: String, trigger: String, reply: String): Result<Automation> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val intent = runCatching {
            section12Journal.enqueue(owner, "automation-create", conversationId,
                kotlinx.serialization.json.buildJsonObject {
                    put("userId", owner)
                    put("trigger", trigger)
                    put("reply", reply)
                })
        }.getOrNull()
        return when (val r = api.createAutomation(conversationId, owner, trigger, reply, intent?.clientId)) {
            is PulseResult.Success -> {
                intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.success(r.value.automation.toDomain())
            }
            is PulseResult.Failure -> {
                if (r.kind in PERMANENT_SECTION8_FAILURES) intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }

    override suspend fun setAutomationEnabled(automationId: String, enabled: Boolean): Result<Automation> =
        ownedAccountRequest { api.patchAutomation(automationId, it, enabled = enabled, trigger = null) }.map { it.automation.toDomain() }

    override suspend fun setAutomationTrigger(automationId: String, trigger: String): Result<Automation> =
        ownedAccountRequest { api.patchAutomation(automationId, it, enabled = null, trigger = trigger) }.map { it.automation.toDomain() }

    /** Section 12 item 4 - the delete identity is journaled BEFORE the wire; a
     * lost-ACK retry replays the SAME verdict even though the row is gone. */
    override suspend fun deleteAutomation(automationId: String): Result<Unit> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val intent = runCatching {
            section12Journal.enqueue(owner, "automation-delete", automationId,
                kotlinx.serialization.json.buildJsonObject { put("userId", owner) })
        }.getOrNull()
        return when (val r = api.deleteAutomation(automationId, owner, intent?.clientId)) {
            is PulseResult.Success -> {
                intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.success(Unit)
            }
            is PulseResult.Failure -> {
                if (r.kind in PERMANENT_SECTION8_FAILURES) intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }

    /** Section 12 item 5 - the full webhook list (createdAt ASC), walked over
     * the keyed pages (bounded). */
    override suspend fun webhooks(conversationId: String): Result<List<Webhook>> =
        walkIntegrationPages(
            fetch = { owner, cursor -> api.webhooks(conversationId, owner, cursor, INTEGRATION_PAGE_LIMIT) },
            rows = { page -> page.webhooks.map { it.toDomain() } },
            pageMeta = { it.page },
        )

    /** Section 12 item 5 - ONE keyed page (cursor null = first page, limit 1..200). */
    override suspend fun webhooksPage(conversationId: String, cursor: String?, limit: Int?): Result<IntegrationPage<Webhook>> =
        ownedAccountRequest { api.webhooks(conversationId, it, cursor, limit) }.map { page ->
            IntegrationPage(
                rows = page.webhooks.map { it.toDomain() },
                revision = page.revision,
                nextCursor = page.page?.nextCursor,
                hasMore = page.page?.hasMore ?: false,
            )
        }

    /** Section 12 item 6 - the create identity is journaled BEFORE the wire. */
    override suspend fun createWebhook(conversationId: String, name: String): Result<Webhook> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val intent = runCatching {
            section12Journal.enqueue(owner, "webhook-create", conversationId,
                kotlinx.serialization.json.buildJsonObject {
                    put("name", name)
                    put("requesterId", owner)
                })
        }.getOrNull()
        return when (val r = api.createWebhook(conversationId, name, owner, intent?.clientId)) {
            is PulseResult.Success -> {
                intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.success(r.value.toDomain())
            }
            is PulseResult.Failure -> {
                if (r.kind in PERMANENT_SECTION8_FAILURES) intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }

    /** Section 12 item 7 - the rotation identity is journaled BEFORE the wire;
     * a lost-ACK retry carries the OLD token and replays the SAME fresh token
     * (replayed=true) instead of rotating twice. */
    override suspend fun rotateWebhook(token: String): Result<Webhook> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val intent = runCatching {
            section12Journal.enqueue(owner, "webhook-rotate", token,
                kotlinx.serialization.json.buildJsonObject { put("requesterId", owner) })
        }.getOrNull()
        return when (val r = api.rotateWebhook(token, owner, intent?.clientId)) {
            is PulseResult.Success -> {
                intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.success(r.value.toDomain())
            }
            is PulseResult.Failure -> {
                if (r.kind in PERMANENT_SECTION8_FAILURES) intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }

    /** Section 12 item 8 - the delete identity is journaled BEFORE the wire. */
    override suspend fun deleteWebhook(token: String): Result<Unit> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val intent = runCatching {
            section12Journal.enqueue(owner, "webhook-delete", token,
                kotlinx.serialization.json.buildJsonObject { put("requesterId", owner) })
        }.getOrNull()
        return when (val r = api.deleteWebhook(token, owner, intent?.clientId)) {
            is PulseResult.Success -> {
                intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.success(Unit)
            }
            is PulseResult.Failure -> {
                if (r.kind in PERMANENT_SECTION8_FAILURES) intent?.let { section12Journal.confirm(owner, it.clientId) }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }

    override suspend fun aiRecap(conversationId: String): Result<AiRecapDto> =
        when (val r = api.aiRecap(viewerId ?: "", conversationId)) {
            is PulseResult.Success -> Result.success(r.value)
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }

    /**
     * Section 12 - bounded full-list walk over the shared keyed pages: fetch a
     * page, follow nextCursor while hasMore, cap [INTEGRATION_PAGE_WALK_MAX]
     * hops; the account guard rides every hop like a single request. A legacy
     * unpaged response (page == null) is the first AND last page.
     */
    private suspend fun <W, T> walkIntegrationPages(
        fetch: suspend (owner: String, cursor: String?) -> PulseResult<W>,
        rows: (W) -> List<T>,
        pageMeta: (W) -> app.pulse.protocol.IntegrationPageDto?,
    ): Result<List<T>> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        var cursor: String? = null
        val collected = mutableListOf<T>()
        var pages = 0
        while (pages < INTEGRATION_PAGE_WALK_MAX) {
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (viewerId != owner || attachmentSession != epoch) throw kotlinx.coroutines.CancellationException("Account changed")
            val page = when (val r = fetch(owner, cursor)) {
                is PulseResult.Success -> r.value
                is PulseResult.Failure -> return Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
            collected += rows(page)
            val meta = pageMeta(page)
            val next = meta?.nextCursor?.takeIf { meta.hasMore }
            if (next == null) return Result.success(collected)
            cursor = next
            pages++
        }
        return Result.failure(IllegalStateException("Integration list exceeded the safe page limit. Retry."))
    }

    /** Wire automation row → domain (AutomationDto/Room2Dtos.kt). */
    private fun app.pulse.protocol.AutomationDto.toDomain(): Automation = Automation(
        id = id,
        conversationId = conversationId,
        trigger = trigger,
        reply = reply,
        enabled = enabled,
        hits = hits,
        lastFiredAtIso = lastFiredAt,
        createdAtIso = createdAt,
        createdByName = createdBy?.name,
    )

    /** Wire webhook row → domain (WebhookDto/Room2Dtos.kt). */
    private fun app.pulse.protocol.WebhookDto.toDomain(): Webhook = Webhook(
        id = id,
        name = name,
        token = token,
        avatarColor = avatarColor,
        url = url,
        createdAtIso = createdAt,
        createdBy = createdBy,
        rotatedAtIso = rotatedAt,
    )

    /** Section 12 - webhook mutation receipt (bare DTO) → domain row. */
    private fun app.pulse.protocol.WebhookMutationDto.toDomain(): Webhook = Webhook(
        id = id,
        name = name,
        token = token,
        avatarColor = avatarColor,
        url = url,
        createdAtIso = createdAt,
        createdBy = createdBy,
        rotatedAtIso = rotatedAt,
    )

    override suspend fun addGroupMembers(conversationId: String, userIds: List<String>): Result<List<String>> =
        boundReviewedGroupMembers()?.addGroupMembers(conversationId, userIds)
            ?: Result.failure(IllegalStateException("Reopen the group in the signed-in account."))

    override suspend fun setMemberRole(conversationId: String, userId: String, promote: Boolean): Result<Unit> = withRoomMutation(conversationId) { owner, epoch ->
        when (val r = api.promoteDemote(conversationId, owner, userId, promote)) {
            is PulseResult.Success -> {
                requireConversationOwner(owner, epoch)
                cacheConversation(r.value, owner, epoch)
                Result.success(Unit)
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }
    }

    override suspend fun kickMember(conversationId: String, userId: String): Result<Unit> = withRoomMutation(conversationId) { owner, epoch ->
        when (val r = api.kickMember(conversationId, owner, userId)) {
            is PulseResult.Success -> {
                mutateConversation(conversationId, checkOwner = { requireConversationOwner(owner, epoch) }) { current ->
                    val members = current.members.filterNot { it.id == userId }
                    current.copy(members = members, memberIds = members.map { it.id }, memberNames = members.map { it.name })
                }
                Result.success(Unit)
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }
    }

    override suspend fun leaveGroup(conversationId: String): Result<GroupLeave> =
        boundReviewedGroupMembers()?.leaveGroup(conversationId)
            ?: Result.failure(IllegalStateException("Reopen the group in the signed-in account."))

    private suspend fun patchSignedReviewedMetadata(binding: SignedGatewayBinding, room: String, field: String,
        previous: JsonPrimitive, current: JsonPrimitive): Result<Unit> {
        if (!room.matches(Regex("g_[A-Za-z0-9_-]{1,126}")))
            return Result.failure(IllegalArgumentException("Review the current group settings."))
        val owner = binding.account.owner
        return when (val result = inSignedGateway(binding) {
            it.patchReviewedGroupMetadata(room, owner, field, previous, current)
        }) {
            is PulseResult.Success -> {
                if (!signedGatewayCurrent(binding)) throw kotlinx.coroutines.CancellationException("Group session ended")
                cacheConversation(result.value, owner, binding.account.epoch)
                Result.success(Unit)
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(result))
        }
    }

    override fun boundReviewedGroupMembers(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun reviewedGroupRename(room: String, previous: String, name: String): Result<Unit> {
                val selected = name.trim()
                if (selected.isEmpty() || Character.codePointCount(selected, 0, selected.length) > 60 || previous.isBlank())
                    return Result.failure(IllegalArgumentException("Choose a group name from 1 through 60 characters."))
                return patchSignedReviewedMetadata(binding, room, "name", JsonPrimitive(previous), JsonPrimitive(selected))
            }
            override suspend fun reviewedGroupAnnouncement(room: String, previous: Boolean, broadcast: Boolean): Result<Unit> =
                patchSignedReviewedMetadata(binding, room, "broadcast", JsonPrimitive(previous), JsonPrimitive(broadcast))
            override suspend fun addGroupMembers(conversationId: String, userIds: List<String>): Result<List<String>> {
                val selected = userIds.toList()
                if (selected.isEmpty() || selected.size > 250 || selected.distinct().size != selected.size ||
                    binding.account.owner in selected) return Result.failure(IllegalArgumentException("Review the selected group members."))
                return when (val receipt = inSignedGateway(binding) { it.addMembers(conversationId, binding.account.owner, selected) }) {
                    is PulseResult.Success -> { scheduleConversationsRefresh(); Result.success(receipt.value.added) }
                    is PulseResult.Failure -> Result.failure(apiExceptionOf(receipt))
                }
            }
            override suspend fun leaveGroup(conversationId: String): Result<GroupLeave> {
                val owner = binding.account.owner
                return when (val receipt = inSignedGateway(binding) { it.leaveGroup(conversationId, owner) }) {
                    is PulseResult.Success -> {
                        database.withTransaction {
                            if (!signedGatewayCurrent(binding)) throw kotlinx.coroutines.CancellationException("The group session ended")
                            inboxRefreshVersion.incrementAndGet()
                            conversationDao.delete(conversationId)
                        }
                        Result.success(GroupLeave(receipt.value.remainingMembers, receipt.value.promotedUserId))
                    }
                    is PulseResult.Failure -> Result.failure(apiExceptionOf(receipt))
                }
            }
            override suspend fun reviewedGroupMemberChange(room: String, memberId: String, priorRole: String, role: String?): Result<Unit> {
                val owner = binding.account.owner
                if (!room.matches(Regex("g_[A-Za-z0-9_-]{1,126}")) || memberId == owner ||
                    !memberId.matches(Regex("[A-Za-z0-9_-]{1,128}")) || priorRole !in setOf("admin", "member") ||
                    (role == null && priorRole != "member") || (role != null && (role == priorRole || role !in setOf("admin", "member"))))
                    return Result.failure(IllegalArgumentException("Review this member's current role."))
                return when (val response = inSignedGateway(binding) {
                    it.reviewedGroupMemberChange(room, owner, memberId, priorRole, role)
                }) {
                    is PulseResult.Success -> {
                        scheduleConversationsRefresh()
                        Result.success(Unit)
                    }
                    is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
                }
            }
        }
    }

    override suspend fun createGroupInvite(conversationId: String, regenerate: Boolean): Result<String> =
        createReviewedGroupInvite(conversationId, regenerate, null)

    override suspend fun createReviewedGroupInvite(conversationId: String, regenerate: Boolean, reviewedCode: String?): Result<String> =
        boundGroupInvites()?.createReviewedGroupInvite(conversationId, regenerate, reviewedCode)
            ?: Result.failure(IllegalStateException("Reopen group info in the original account."))

    private suspend fun createSignedGroupInvite(binding: SignedGatewayBinding, conversationId: String,
        regenerate: Boolean, reviewedCode: String?): Result<String> {
        if (conversationId.startsWith("g_") && regenerate && reviewedCode.isNullOrBlank())
            return Result.failure(IllegalStateException("Review the current group link before replacing it."))
        return when (val receipt = inSignedGateway(binding) {
            it.createInvite(conversationId, binding.account.owner, regenerate, reviewedCode)
        }) {
            is PulseResult.Success -> Result.success(receipt.value.inviteCode)
            is PulseResult.Failure -> Result.failure(apiExceptionOf(receipt))
        }
    }

    override suspend fun revokeReviewedGroupInvite(conversationId: String, reviewedCode: String): Result<Unit> =
        boundGroupInvites()?.revokeReviewedGroupInvite(conversationId, reviewedCode)
            ?: Result.failure(IllegalStateException("Sign in to manage this group link."))

    private suspend fun revokeSignedGroupInvite(binding: SignedGatewayBinding, conversationId: String,
        reviewedCode: String): Result<Unit> {
        val exact = app.pulse.core.link.PulseDeepLink.inviteCode(reviewedCode)
        if (!conversationId.matches(Regex("g_[A-Za-z0-9_-]{1,126}")) || exact == null || exact != reviewedCode)
            return Result.failure(IllegalArgumentException("Review the current group link before disabling it."))
        return when (val r = inSignedGateway(binding) {
            it.revokeReviewedGroupInvite(conversationId, binding.account.owner, exact)
        }) {
            is PulseResult.Success -> Result.success(Unit)
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }
    }

    override fun boundRoomTimerSettings(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        fun active() = signedGatewayCurrent(binding) && foregroundProcess()
        fun stale() = IllegalStateException("Open the timer settings again from the current sign-in.")
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { active() }

            override suspend fun roomTimerChoices(): Result<List<Conversation>> {
                if (!active()) return Result.failure(stale())
                val refresh = refreshBoundConversations(binding, ::active)
                if (refresh.isFailure) return Result.failure(requireNotNull(refresh.exceptionOrNull()))
                val rows = conversationDao.observeAll().first().map { it.toDomain() }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!active()) return Result.failure(stale())
                return Result.success(rows.filter { room ->
                    !room.isSelf && room.members.count { it.id == owner } == 1 &&
                        room.kind in setOf(Conversation.Kind.DM, Conversation.Kind.GROUP, Conversation.Kind.CHANNEL)
                })
            }

            override suspend fun roomTimerReview(conversationId: String): Result<app.pulse.domain.model.RoomTimerReview> {
                if (!active()) return Result.failure(stale())
                return readConversationSnapshot(conversationId, binding) { dto, viewer ->
                    val seconds = dto.ttlSeconds
                    val revision = dto.ttlRevision
                    if (!active() || dto.members.count { it.id == viewer } != 1 || dto.isSelf == true ||
                        seconds == null || seconds !in listOf(0, 86_400, 604_800, 2_592_000) ||
                        revision == null || revision < 0 || revision == Long.MAX_VALUE) {
                        Result.failure(IllegalStateException("A current timer couldn't be confirmed for this chat."))
                    } else Result.success(signedTimerReview(binding, conversationId, seconds, revision))
                }.map { it.first }.let { if (active()) it else Result.failure(stale()) }
            }

            override suspend fun setDisappearingTtl(conversationId: String, ttlSeconds: Int,
                reviewed: app.pulse.domain.model.RoomTimerReview): Result<app.pulse.domain.model.RoomTimerReview> {
                if (!active()) return Result.failure(stale())
                return writeReviewedRoomTimer(binding, conversationId, ttlSeconds, reviewed, ::active)
            }
        }
    }

    override suspend fun setDisappearingTtl(conversationId: String, ttlSeconds: Int): Result<Int> =
        Result.failure(IllegalStateException("Review the current disappearing-message timer."))

    override suspend fun setDisappearingTtl(conversationId: String, ttlSeconds: Int,
        reviewed: app.pulse.domain.model.RoomTimerReview): Result<app.pulse.domain.model.RoomTimerReview> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to change this timer."))
        return writeReviewedRoomTimer(binding, conversationId, ttlSeconds, reviewed)
    }

    private val timerReviewSessionSalt = java.util.UUID.randomUUID().toString()

    private fun signedTimerReview(binding: SignedGatewayBinding, room: String, seconds: Int, revision: Long):
        app.pulse.domain.model.RoomTimerReview {
        val digest = java.security.MessageDigest.getInstance("SHA-256")
        for (field in listOf(timerReviewSessionSalt, binding.account.owner, binding.account.epoch, binding.account.gateway,
            binding.credential, room, seconds.toString(), revision.toString())) {
            val bytes = field.toByteArray(Charsets.UTF_8)
            digest.update(java.nio.ByteBuffer.allocate(Int.SIZE_BYTES).putInt(bytes.size).array())
            digest.update(bytes)
        }
        val scope = digest.digest().joinToString("") { "%02x".format(it) }
        return app.pulse.domain.model.RoomTimerReview(seconds, revision, scope)
    }

    private suspend fun writeReviewedRoomTimer(binding: SignedGatewayBinding, conversationId: String, ttlSeconds: Int,
        reviewed: app.pulse.domain.model.RoomTimerReview, allowed: () -> Boolean = { true }): Result<app.pulse.domain.model.RoomTimerReview> {
        val revision = reviewed.revision
        if (revision == null || revision < 0 || revision == Long.MAX_VALUE ||
            reviewed != signedTimerReview(binding, conversationId, reviewed.seconds, revision)) return Result.failure(
            IllegalStateException("Refresh the disappearing-message timer on this sign-in before changing it."))
        return withRoomMutation(conversationId, binding) { owner, epoch ->
            if (!allowed()) return@withRoomMutation Result.failure(IllegalStateException("Reopen the timer settings."))
            when (val r = inSignedGateway(binding) {
                if (allowed()) it.setDisappearingTtl(conversationId, owner, ttlSeconds, reviewed)
                else PulseResult.Failure(PulseResult.Failure.Kind.FORBIDDEN, "Reopen the timer settings.")
            }) {
                is PulseResult.Success -> {
                    cacheConversation(r.value, owner, epoch, binding = binding)
                    val next = r.value.ttlRevision
                        ?: return@withRoomMutation Result.failure(IllegalStateException("Timer revision wasn't confirmed."))
                    Result.success(signedTimerReview(binding, conversationId, ttlSeconds, next))
                }
                is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
            }
        }
    }

    override suspend fun setSlowMode(conversationId: String, seconds: Int): Result<Int> =
        Result.failure(IllegalStateException("Review the current slow-mode setting."))

    override suspend fun setSlowMode(conversationId: String, seconds: Int, reviewedSeconds: Int): Result<Int> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to change slow mode."))
        return withRoomMutation(conversationId, binding) { owner, _ ->
            when (val r = inSignedGateway(binding) { it.setSlowMode(conversationId, owner, seconds, reviewedSeconds) }) {
                is PulseResult.Success -> Result.success(r.value.slowModeSeconds)
                is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
            }
        }
    }

    override suspend fun scheduledMessages(conversationId: String): Result<List<ScheduledItem>> {
        val binding = captureSignedGateway() ?: return Result.failure(
            app.pulse.domain.sync.PrivateScheduleUnavailableException("Sign in to the original schedule gateway."))
        return ownedAccountRequest(denyScheduledRead = true) { owner ->
            requireSignedRoomRead(binding)
            check(owner == binding.account.owner)
            val result = inSignedGateway(binding) { bound ->
                bound.scheduledMessages(conversationId, owner) { signedGatewayCurrent(binding) }
            }
            requireSignedRoomRead(binding)
            result
        }.map { page -> page.items.map { it.toDomainScheduled() } }
    }

    private suspend fun flushScheduledIntent(binding: SignedGatewayBinding?, owner: String, epoch: String) {
        // Offline staging does not require a token. Never adopt a replacement
        // credential during this action; the original durable command can replay later.
        if (binding == null || binding.account.owner != owner || binding.account.epoch != epoch) return
        signedGatewayResult(inSignedGateway(binding) { bound ->
            PulseResult.Success(scheduledJournal.flush(owner, bound) { signedGatewayCurrent(binding) })
        }).getOrThrow()
        requireSignedRoomRead(binding)
    }

    override suspend fun scheduleMessage(conversationId: String, content: String, scheduledAtIso: String): Result<ScheduledItem> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        val binding = captureSignedGateway()
        return try {
            requireConversationOwner(owner, epoch)
            requireNamedMaskClear(owner, conversationId)
            val key = composerTreatmentKey(owner, api.recoveryGateway(), conversationId)
            check(wave7Dao.get(key) == null) { "Remove the prepared treatment before scheduling plain text. Nothing was queued." }
            val intent = scheduledCreationIntent(owner, conversationId, content, scheduledAtIso)
            val id = prefsLocalStore.beginRoomCreation(intent)
            requireConversationOwner(owner, epoch)
            val command = app.pulse.protocol.ScheduledCommandDto(owner,id,"create",conversationId,content.trim(),java.time.Instant.parse(scheduledAtIso).toString())
            database.withTransaction {
                requireConversationOwner(owner, epoch)
                requireNamedMaskClear(owner, conversationId, binding?.account?.gateway ?: api.recoveryGateway())
                check(wave7Dao.get(key) == null) { "Remove the prepared treatment before scheduling plain text. Nothing was queued." }
                scheduledJournal.stage(command)
            }
            flushScheduledIntent(binding, owner, epoch)
            requireConversationOwner(owner,epoch)
            val item = scheduledJournal.result(command) ?: error("Your scheduling request is saved on this device but is not confirmed. Its original time and text will be retried; review it in Drafts & outbox.")
            if (binding != null) requireSignedRoomRead(binding)
            Result.success(item.toDomainScheduled().copy(creationClientId=id))
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
        } catch (error: Exception) { Result.failure(error) }
    }

    override suspend fun acknowledgeScheduledCreation(item: ScheduledItem): Result<Unit> {
        val id = item.creationClientId ?: return Result.success(Unit)
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        return try {
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireConversationOwner(owner, epoch)
            val pending = draftMutex.withLock { threadDraftBuffers[item.conversationId] }
            if (pending != null) check(writeLocalDraft(item.conversationId,pending.second,pending.first)) {
                "Scheduled, but the newer draft is still saving. The original schedule identity is retained."
            }
            requireConversationOwner(owner,epoch)
            prefsLocalStore.finishRoomCreation(scheduledCreationIntent(owner, item.conversationId, item.content, item.scheduledAtIso), id)
            requireConversationOwner(owner,epoch)
            scheduledJournal.acknowledge(owner,id,item.id,item.conversationId)
            Result.success(Unit)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
        } catch (error: Exception) { Result.failure(error) }
    }

    override suspend fun cancelScheduled(scheduledId: String): Result<Unit> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        val binding = captureSignedGateway()
        return try {
            val command = app.pulse.protocol.ScheduledCommandDto(owner,scheduledId,"cancel")
            database.withTransaction {
                requireConversationOwner(owner, epoch)
                scheduledJournal.stage(command)
            }
            flushScheduledIntent(binding, owner, epoch)
            requireConversationOwner(owner,epoch)
            check(scheduledJournal.cancelled(command)) { "Cancellation is saved for retry but is NOT confirmed. The server may still send this message before cancellation reaches it." }
            if (binding != null) requireSignedRoomRead(binding)
            Result.success(Unit)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (error: Exception) { Result.failure(error) }
    }

    // offline outbox engine (Wave 0 - web pulse-outbox parity)

    override suspend fun enqueueOutbox(entry: OutboxEntry): Result<Unit> = try {
        val owner = checkNotNull(viewerId) { "Sign in to the original account." }
        val epoch = attachmentSession
        database.withTransaction {
            requireConversationOwner(owner, epoch)
            if (entry.kind == MaskedTextKind) requireResolvedMaskStart(owner, entry.conversationId)
            else requireNamedMaskClear(owner, entry.conversationId)
            check(!dmRetired(entry.conversationId)){"Conversation retired"}
            outboxDao.insert(OutboxEntity.from(entry))
        }
        Result.success(Unit)
    } catch (e: Exception) {
        Result.failure(e)
    }

    @OptIn(kotlinx.coroutines.ExperimentalCoroutinesApi::class)
    override fun observeOutbox(): Flow<List<OutboxEntry>> = queueOwner.flatMapLatest { owner ->
        if (owner == null) kotlinx.coroutines.flow.flowOf(emptyList())
        else outboxDao.observeOwned(owner).map { rows -> rows.map { it.toEntry() } }
    }

    @OptIn(kotlinx.coroutines.ExperimentalCoroutinesApi::class)
    override fun observePendingReads(): Flow<Boolean> = queueOwner.flatMapLatest { owner ->
        if (owner == null) kotlinx.coroutines.flow.flowOf(false)
        else wave7Dao.observeReadJournalCount("read-journal:v1|$owner|").map { it > 0 }
    }

    override suspend fun outboxPending(): List<OutboxEntry> {
        val owner = viewerId ?: return emptyList()
        return outboxDao.allForOwner(owner).map { it.toEntry() }
    }

    override suspend fun outboxReady(excludingRooms: Set<String>): List<OutboxEntry> {
        val owner = viewerId ?: return emptyList()
        return outboxDao.readyHeadsForOwner(owner, ownedMaskStartPrefix(owner),
            (excludingRooms + dispatchGate.blockedConversations()).toList()).map { it.toEntry() }
    }

    private suspend fun discardKnownDisappearingForwards(binding: SignedGatewayBinding) {
        database.withTransaction {
            requireSignedRoomRead(binding)
            val owner = binding.account.owner
            for (entry in outboxDao.reviewedForwardsForCleanup(owner)) {
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                val raw = entry.wirePayload ?: continue
                if (raw.length > 8192) continue
                val review = runCatching {
                    (PulseJson.parseToJsonElement(raw) as? JsonObject)?.get("reviewedForwardSource") as? JsonObject
                }.getOrNull() ?: continue
                val sourceId = (review["messageId"] as? JsonPrimitive)?.takeIf { it.isString }?.content ?: continue
                val room = (review["roomId"] as? JsonPrimitive)?.takeIf { it.isString }?.content ?: continue
                val rootId = (review["parentId"] as? JsonPrimitive)?.takeIf { it.isString }?.content
                val source = messageDao.byId(sourceId) ?: continue
                if (source.conversationId != room || source.threadRootId != rootId) continue
                val root = rootId?.let { messageDao.byId(it) }
                if (source.expiresAtEpochMs == null && (root == null || root.conversationId != room || root.expiresAtEpochMs == null)) continue
                outboxDao.deleteByClientId(entry.clientId)
                messageDao.deleteById(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + entry.clientId)
            }
            requireSignedRoomRead(binding)
        }
    }

    override suspend fun pendingOutboxCount(): Int = viewerId?.let { outboxDao.pendingCountForOwner(it) } ?: 0

    /** ONE POST attempt - classification rides on OutboxDeliveryException. */
    override suspend fun attemptOutboxSend(entry: OutboxEntry): Result<Message> {
        val binding = captureSignedGateway() ?: return Result.failure(
            OutboxDeliveryException(OutboxFailureClass.RETRY, "Sign in to the original message account."))
        return attemptOutboxSend(entry, binding)
    }

    private suspend fun attemptOutboxSend(
        entry: OutboxEntry, binding: SignedGatewayBinding,
        recordThreadProof: (ThreadExpressionProof) -> Unit = {},
    ): Result<Message> {
        requireSignedRoomRead(binding)
        if(dmRetired(entry.conversationId))return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP,"Conversation retired"))
        val current = outboxDao.pendingByClientId(entry.clientId)
            ?: return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Operation is no longer pending"))
        val owner = binding.account.owner
        val stored = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + entry.clientId)
        requireSignedRoomRead(binding)
        if (stored == null || stored.authorId != owner || stored.conversationId != entry.conversationId) return Result.failure(OutboxDeliveryException(OutboxFailureClass.RETRY, "Sign in to the message's original account to send it"))
        if (current.conversationId != entry.conversationId || current.clientId != entry.clientId) {
            return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Saved operation scope changed."))
        }
        if (hasPendingMaskStart(owner, entry.conversationId)) return maskStartHeld()
        var temp = checkNotNull(stored)
        if (current.kind == MaskedTextKind || entry.kind == MaskedTextKind || temp.toDomain().hasUnrevealedMask) {
            if (current.kind != MaskedTextKind || entry.kind != MaskedTextKind) return Result.failure(
                OutboxDeliveryException(OutboxFailureClass.DROP, "Saved mask intent changed. Nothing was sent."))
            return attemptMaskedOutbox(current, temp, owner, binding.account.epoch)
        }
        suspend fun threadCanSend(): Boolean {
            val root = temp.threadRootId ?: return true
            if (threadIsDenied(root)) return false
            // Check locally known removal or expiry, while retaining an offline
            // operation whose history page has merely been evicted.
            val currentRoot = messageDao.byId(root)?.toDomain()
            return currentRoot == null || app.pulse.domain.sync.threadRootAvailable(currentRoot, entry.conversationId, root)
        }
        if (!threadCanSend()) {
            return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP,
                "Thread access is unavailable. Your original reply is kept for recovery."))
        }
        if (current.uploadKey != null) {
            if (current.kind !in setOf("image", "audio", "file")) return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Saved upload kind is invalid"))
            val bytes = try { withContext(Dispatchers.IO) { attachmentFiles().read(current.uploadKey) } } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, error.message ?: "Saved attachment is unavailable")) }
            val upload = inSignedGateway(binding) { it.uploadMedia(bytes, entry.clientId) }
            requireSignedRoomRead(binding)
            val path = when (upload) {
                is PulseResult.Success -> {
                    val confirmed = upload.value.filePath?.takeIf { it.isNotBlank() }
                    val proof = upload.value.receipt
                    val reviewedThread = temp.threadRootId != null && current.kind in setOf("image", "file", "audio")
                    val exactThreadAsset = !reviewedThread || matchesThreadUploadAsset(confirmed, proof?.mediaType)
                    if (confirmed == null || (reviewedThread && (proof == null || !exactThreadAsset)) ||
                        (proof != null && !confirmedOutboxUpload(proof, bytes, owner, entry.clientId))) {
                        return Result.failure(OutboxDeliveryException(OutboxFailureClass.RETRY,
                            "Upload receipt was not confirmed; original attachment is kept"))
                    }
                    confirmed
                }
                is PulseResult.Failure -> {
                    holdMessageRetries(upload)
                    val classification = upload.outboxFailureClass()
                    return Result.failure(OutboxDeliveryException(classification, upload.message ?: "Upload was not confirmed"))
                }
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            requireSignedRoomRead(binding)
            val uploaded = database.withTransaction {
                if (outboxDao.pendingByClientId(entry.clientId) != current) return@withTransaction null
                requireSignedRoomRead(binding)
                if (dmRetired(entry.conversationId)) return@withTransaction null
                val original = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + entry.clientId)
                    ?: return@withTransaction null
                if (original.authorId != owner || original.conversationId != entry.conversationId) return@withTransaction null
                val updated = original.copy(imagePath = path.takeIf { current.kind == "image" },
                    audioPath = path.takeIf { current.kind == "audio" }, filePath = path.takeIf { current.kind == "file" })
                messageDao.upsertAll(listOf(updated))
                outboxDao.finishUpload(entry.clientId)
                // The durable server path has replaced the local bytes: the
                // queued consumption receipt (whose only job was keeping the
                // file alive through any pre-upload process death) retires
                // with the uploadKey in the same transaction.
                if (original.threadRootId != null) {
                    attachmentConsumptionDao.rememberUploadedThreadSelection(entry.clientId, System.currentTimeMillis())
                } else {
                    attachmentConsumptionDao.deleteOutcome(entry.clientId, "queued")
                }
                requireSignedRoomRead(binding)
                updated
            } ?: return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Attachment was discarded during upload"))
            temp = uploaded
            // The durable path has replaced the upload bytes. A cleanup failure
            // must not turn that successful receipt into a failed send.
            withContext(Dispatchers.IO) { runCatching { attachmentFiles().remove(current.uploadKey) } }
        }
        val queued = temp.toDomain()
        var forwardReview: kotlinx.serialization.json.JsonObject? = null
        val payload = try {
            (entry.wirePayload ?: queued.payload)?.let {
                val saved = PulseJson.parseToJsonElement(it) as? kotlinx.serialization.json.JsonObject
                    ?: return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Saved message payload is invalid"))
                if (saved.containsKey("reviewedForwardSource")) {
                    forwardReview = saved["reviewedForwardSource"] as? kotlinx.serialization.json.JsonObject
                        ?: return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "The original forward review is damaged"))
                    saved["reviewedForwardPayload"]?.let { payload -> payload as kotlinx.serialization.json.JsonObject }
                } else saved
            }
        } catch (_: Exception) {
            return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Saved message payload is damaged"))
        }
        // Receipt cleanup suspends; a user may discard the row during it.
        // Do not start a POST for an intent observed to have been removed.
        if (outboxDao.pendingByClientId(entry.clientId) == null) {
            return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Message was discarded before sending"))
        }
        // Access can be revoked while an attachment upload/receipt write is suspended.
        if (!threadCanSend()) {
            return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP,
                "Thread access is unavailable. The uploaded receipt and saved reply are kept for recovery."))
        }
        if (hasPendingMaskStart(owner, entry.conversationId)) return maskStartHeld()
        if (dmRetired(entry.conversationId)) return Result.failure(
            OutboxDeliveryException(OutboxFailureClass.DROP, "Conversation retired"))
        val r = inSignedGateway(binding) { bound -> bound.sendMessage(
            entry.conversationId, owner, entry.content, clientId = entry.clientId,
            replyToId = temp.replyToId, parentId = temp.threadRootId,
            topicId = temp.topicId, kind = entry.kind,
            anon = queued.anon.takeIf { it }, payload = payload,
            imagePath = queued.imagePath, audioPath = queued.audioPath, durationMs = queued.durationMs,
            filePath = queued.filePath, fileName = queued.fileName, fileSize = queued.fileSize,
            viewOnce = queued.viewOnce.takeIf { it }, forwardReview = forwardReview,
        ) }
        requireSignedRoomRead(binding)
        if (forwardReview != null && r is PulseResult.Failure && r.status == 410 &&
            r.code == "forward_source_disappearing" && r.receiptClientId == entry.clientId) {
            val purged = database.withTransaction {
                requireSignedRoomRead(binding)
                val pending = outboxDao.pendingByClientId(entry.clientId) ?: return@withTransaction false
                val local = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + entry.clientId)
                    ?: return@withTransaction false
                if (pending.wirePayload != entry.wirePayload || pending.conversationId != entry.conversationId ||
                    local.authorId != owner || local.conversationId != entry.conversationId) return@withTransaction false
                messageDao.deleteById(local.id)
                outboxDao.deleteByClientId(entry.clientId)
                requireSignedRoomRead(binding)
                true
            }
            if (!purged) return Result.failure(OutboxDeliveryException(OutboxFailureClass.RETRY,
                "The forward privacy decision could not be recorded."))
            eventsBus.tryEmit(PulseEvent.OutboxDropped(entry.clientId, "Disappearing messages stay in their original chat.",
                entry.conversationId, null))
            return Result.failure(OutboxDeliveryException(OutboxFailureClass.DROP, "Disappearing message was not forwarded."))
        }
        return when (r) {
            is PulseResult.Success -> {
                val returned = r.value.message
                val threadAttachment = queued.threadRootId != null && entry.kind in setOf("image", "file", "audio")
                val threadExpression = queued.threadRootId != null && entry.kind == "text" &&
                    isReviewedThreadExpressionEffect(app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(entry.wirePayload ?: queued.payload))
                if ((threadAttachment || threadExpression) && returned?.sendClientId != entry.clientId) {
                    val label = if (threadExpression) "effect" else "attachment"
                    Result.failure(OutboxDeliveryException(OutboxFailureClass.RETRY, "The thread $label receipt wasn't confirmed."))
                } else {
                    val real = r.value.messageOrThrow()
                    if (threadExpression) recordThreadProof(ThreadExpressionProof(entry.clientId, ThreadExpressionProof.Source.SEND_ACK))
                    Result.success(real)
                }
            }
            is PulseResult.Failure -> {
                holdMessageRetries(r, entry.conversationId)
                val classification = r.outboxFailureClass(messageEndpoint = true)
                Result.failure(OutboxDeliveryException(classification, r.message ?: r.kind.name))
            }
        }
    }

    private fun matchesThreadUploadAsset(path: String?, mime: String?): Boolean {
        val suffix = when (mime) {
            "image/jpeg" -> "jpg"; "image/png" -> "png"; "image/webp" -> "webp"
            "application/pdf" -> "pdf"; "application/zip" -> "zip"; "text/plain" -> "txt"; "text/csv" -> "csv"
            "audio/mpeg" -> "mp3"; "audio/mp4" -> "m4a"; "audio/wav" -> "wav"
            else -> return false
        }
        return path?.removePrefix("/api/uploads/")?.matches(Regex("[a-f0-9]{32}[.]$suffix")) == true
    }

    private fun confirmedOutboxUpload(receipt: app.pulse.protocol.UploadMediaReceipt, dataUrl: String,
        owner: String, clientId: String): Boolean {
        val header = dataUrl.substringBefore(',')
        if (!header.startsWith("data:") || !header.endsWith(";base64")) return false
        val mime = header.removePrefix("data:").removeSuffix(";base64")
        return runCatching {
            val bytes = java.util.Base64.getDecoder().decode(dataUrl.substringAfter(',', ""))
            receipt.matches(owner, clientId, mime, bytes)
        }.getOrDefault(false)
    }

    private fun maskStartHeld(): Result<Message> = Result.failure(OutboxDeliveryException(
        OutboxFailureClass.ROOM_RETRY, "Confirm the pending mask change in this chat before sending."))

    private fun reviewedForwardSource(raw: String?): kotlinx.serialization.json.JsonObject? = raw?.let {
        runCatching { (PulseJson.parseToJsonElement(it) as? kotlinx.serialization.json.JsonObject)
            ?.get("reviewedForwardSource") as? kotlinx.serialization.json.JsonObject }.getOrNull()
    }

    private fun isReviewedThreadExpressionEffect(effect: String?): Boolean = when (effect) {
        "magic", "explosive", "soundword", "whisperline", "emoji_pop" -> true
        else -> false
    }

    /** Created only after comparing a raw, authenticated own sendClientId. */
    private data class ThreadExpressionProof(val clientId: String, val source: Source) {
        enum class Source { SEND_ACK, SIGNED_HISTORY }
    }

    private fun settlesRetiredThreadExpression(
        queuedKind: String?, queuedPayload: String?, local: Message?, received: Message, canonical: Message,
        proof: ThreadExpressionProof?,
    ): Boolean {
        if (proof == null || queuedKind != "text" || local == null || !canonical.isDeleted ||
            local.id != app.pulse.domain.model.TEMP_MESSAGE_PREFIX + proof.clientId) return false
        val parent = local.threadRootId ?: return false
        val effect = app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(queuedPayload)
        if (!isReviewedThreadExpressionEffect(effect) ||
            app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(local.payload) != effect ||
            local.kind != Message.Kind.TEXT || local.isDeleted || local.viewOnce || local.anon ||
            local.mask != null || local.topicId != null || local.replyToId != null ||
            received.id.isBlank() || received.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) ||
            canonical.id != received.id) return false

        fun sameNamedThread(row: Message): Boolean =
            row.conversationId == local.conversationId && row.authorId == local.authorId &&
                row.threadRootId == parent && row.topicId == local.topicId && row.createdAt == received.createdAt &&
                row.kind == Message.Kind.TEXT && !row.viewOnce && !row.anon && row.mask == null && row.replyToId == null
        fun redactedTombstone(row: Message): Boolean {
            val deletedAt = app.pulse.core.time.PulseTime.epochMs(row.deletedAt)
            val createdAt = app.pulse.core.time.PulseTime.epochMs(row.createdAt)
            return row.isDeleted && createdAt > 0L && deletedAt >= createdAt &&
                row.payload == null && (row.body.isEmpty() || row.body == "Deleted message") &&
                row.imagePath == null && row.audioPath == null && row.filePath == null &&
                row.fileName == null && row.fileSize == null && row.durationMs == null &&
                row.poll == null && row.linkPreview == null && row.replyToBody == null &&
                row.replyToAuthor == null && row.quoteBounds == null
        }

        if (!sameNamedThread(received) || !sameNamedThread(canonical) || !redactedTombstone(canonical)) return false
        return if (received.isDeleted) {
            // Neither a bare 410 nor a tombstone-shaped send response proves the original operation.
            proof.source == ThreadExpressionProof.Source.SIGNED_HISTORY && redactedTombstone(received)
        } else {
            // A delayed exact live receipt settles, but it never replaces the canonical tombstone.
            app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(received.payload) == effect &&
                received.body == local.body.trim()
        }
    }

    private fun matchesStructuredDelivery(
        queuedKind: String?, queuedPayload: String?, local: Message?, received: Message, canonical: Message = received,
    ): Boolean {
        if (queuedKind == "poll" || local?.kind == Message.Kind.POLL || received.kind == Message.Kind.POLL ||
            canonical.kind == Message.Kind.POLL || received.poll != null || canonical.poll != null) {
            if (queuedKind != "poll" || local == null || local.kind != Message.Kind.POLL || received.id != canonical.id) return false
            val definition = app.pulse.protocol.PulseWave7Logic.receiptBoundPoll(queuedPayload) ?: return false
            if (app.pulse.protocol.PulseWave7Logic.receiptBoundPoll(local.payload) != definition || local.body.trim() != definition.question) return false
            return listOf(received, canonical).all { row ->
                val poll = row.poll ?: return@all false
                row.kind == Message.Kind.POLL && row.id.isNotBlank() && !row.id.startsWith("local_") &&
                    row.conversationId == local.conversationId && row.authorId == local.authorId && !row.isDeleted &&
                    row.mask == null && !row.viewOnce && row.body == definition.question && row.threadRootId == local.threadRootId &&
                    (local.threadRootId != null || row.topicId == local.topicId) &&
                    definition.matches(row.id, poll.id, poll.question, poll.options.map { Triple(it.id, it.text, it.position) })
            }
        }
        val threadRoot = local?.threadRootId
        if (local != null && threadRoot != null && (queuedKind in setOf("image", "file", "audio") ||
                local.kind in setOf(Message.Kind.IMAGE, Message.Kind.FILE, Message.Kind.VOICE))) {
            val source = local
            val expectedKind = when (queuedKind) {
                "image" -> Message.Kind.IMAGE
                "file" -> Message.Kind.FILE
                "audio" -> Message.Kind.VOICE
                else -> return false
            }
            fun media(m: Message): String? = when (expectedKind) {
                Message.Kind.IMAGE -> m.imagePath
                Message.Kind.VOICE -> m.audioPath
                else -> m.filePath
            }?.removePrefix("/api/uploads/")
            fun sameRoute(m: Message) = m.id.isNotBlank() && !m.id.startsWith("local_") &&
                m.conversationId == source.conversationId && m.authorId == source.authorId && m.threadRootId == threadRoot
            fun sameMedia(m: Message) = m.kind == expectedKind && !m.viewOnce && m.mask == null && !m.anon &&
                media(m) == media(source) && m.fileName == source.fileName && m.fileSize == source.fileSize &&
                m.durationMs == source.durationMs
            return source.kind == expectedKind && media(source) != null && received.id == canonical.id &&
                sameRoute(received) && sameRoute(canonical) && !received.isDeleted && sameMedia(received) &&
                received.body == source.body.trim() && (canonical.isDeleted || sameMedia(canonical))
        }
        fun effect(message: Message?) = app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(message?.payload)
        val submittedPayload = if (reviewedForwardSource(queuedPayload) != null) local?.payload else queuedPayload ?: local?.payload
        val queued = app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(submittedPayload)
        if (queued == null && effect(local) == null && effect(received) == null && effect(canonical) == null) return true
        if (queued == null || local == null || effect(local) != queued || received.id != canonical.id ||
            received.id.isBlank() || received.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) return false
        return listOf(received, canonical).all {
            effect(it) == queued && it.kind == Message.Kind.TEXT && !it.isDeleted && !it.viewOnce && it.mask == null &&
                it.conversationId == local.conversationId && it.authorId == local.authorId &&
                (queued != "emoji_burst" || it.body == local.body.trim()) &&
                ((local.threadRootId == null && queued != "magic" && queued != "whisperline" &&
                    queued != "soundword" && queued != "emoji_pop") ||
                    (it.body == local.body.trim() && it.threadRootId == local.threadRootId && it.topicId == local.topicId))
        }
    }

    private suspend fun commitSendAcknowledgement(clientId: String, real: Message, room: String,
        owner: String, epoch: String, binding: SignedGatewayBinding? = null, startedAt: MessageFetchFence? = null,
        threadProof: ThreadExpressionProof? = null): Message {
        fun requireScope() {
            requireConversationOwner(owner, epoch)
            if (binding != null) requireSignedRoomRead(binding)
        }
        check(real.conversationId == room && real.authorId == owner && !real.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) {
            "The send acknowledgement returned another message owner or conversation."
        }
        val retained = messageCacheMutex.withLock {
            val committed = database.withTransaction {
                kotlin.coroutines.coroutineContext.ensureActive()
                requireScope()
                if(dmRetired(room))throw kotlinx.coroutines.CancellationException("Conversation retired before acknowledgement")
                val local=messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX+clientId)?.toDomain()
                if (local != null && (local.mask != null || real.mask != null)) {
                    check(local.mask != null && real.mask == local.mask &&
                        local.conversationId == room && local.authorId == owner) {
                        "The saved Mask does not match the delivery acknowledgement."
                    }
                }
                val prior = messageDao.byId(real.id)?.toDomain()
                check(prior == null || prior.conversationId == room) { "Delivery conflicts with an existing room identity." }
                val retainedProjection = if (startedAt != null && prior != null && prior.authorId == owner &&
                    prior.mask == null && real.mask == null && !acceptsMessageSnapshot(real.id, startedAt) &&
                    !real.isDeleted) prior else real
                val accepted = app.pulse.domain.sync.retainAcknowledgedReadState(prior,
                    app.pulse.domain.sync.mergeMessageState(prior, retainedProjection))
                val queued = outboxDao.byClientId(clientId)
                if (queued != null || local != null) {
                    val terminal = settlesRetiredThreadExpression(queued?.kind, queued?.wirePayload, local, real, accepted, threadProof)
                    check(terminal || matchesStructuredDelivery(queued?.kind, queued?.wirePayload, local, real, accepted)) {
                        "The saved message does not match the delivery acknowledgement."
                    }
                }
                messageDao.upsertAll(listOf(MessageEntity.from(accepted, reactionsJsonOf(accepted))))
                messageDao.deleteById(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId)
                outboxDao.deleteByClientId(clientId)
                val current = checkNotNull(messageDao.byId(real.id)).toDomain()
                requireScope()
                current to local
            }
            messageEventRevisions[real.id] = messageEventClock.incrementAndGet()
            messageCacheChanges.value = messageEventClock.get()
            committed
        }
        requireScope()
        markRoomDelivery(retained.second, retained.first)
        return retained.first
    }

    override suspend fun resolveOutboxDelivery(entry: OutboxEntry, real: Message) {
        val owner = viewerId ?: throw kotlinx.coroutines.CancellationException("No active account")
        val retained = commitSendAcknowledgement(entry.clientId, real, entry.conversationId, owner, attachmentSession)
        scheduleConversationsRefresh()
        eventsBus.tryEmit(PulseEvent.OutboxFlushed(entry.clientId, retained))
    }

    override suspend fun dropOutboxEntry(clientId: String, reason: String) = dropOutboxEntry(clientId, reason, null)

    private suspend fun dropOutboxEntry(clientId: String, reason: String, binding: SignedGatewayBinding?) {
        // Keep the durable echo for recovery. An invalidated transport is not a rejection.
        val (message, changed) = database.withTransaction {
            if (binding != null) requireSignedRoomRead(binding)
            val current = messageDao.byId(app.pulse.domain.model.TEMP_MESSAGE_PREFIX + clientId)
            val marked = outboxDao.markFailed(clientId, reason) > 0
            if (binding != null) requireSignedRoomRead(binding)
            current to marked
        }
        if (binding != null) requireSignedRoomRead(binding)
        if (changed) {
            eventsBus.tryEmit(PulseEvent.OutboxDropped(clientId, "Saved in Drafts & outbox: $reason", message?.conversationId, message?.threadRootId))
        }
    }

    override suspend fun bumpOutboxAttempts(clientId: String) {
        outboxDao.incrementAttempts(clientId)
    }

    /**
     * Every trigger funnels here (start / reconnect / foreground / worker /
     * self-heal). The drain policy itself is FlushOutboxUseCase - single
     * source of truth, unit-tested at the domain layer.
     */
    override suspend fun flushOutbox(): FlushReport {
        scheduleReadReplay()
        return dispatchGate.serialized(
            onFailure = { if (viewerId != null) scheduleSelfHeal() },
        ) {
            if (viewerId == null || sessionTokenStore.cached.isNullOrBlank() || sessionTokenStore.invalidated.value) {
                return@serialized FlushReport(sent = 0, dropped = 0, pending = pendingOutboxCount())
            }
            captureSignedGateway()?.let { discardKnownDisappearingForwards(it) }
            outboxRetryJournal.restore(checkNotNull(viewerId))
            flushSection8Intents()
            flushSection12Intents()
            if (dispatchGate.remainingDelayMillis() > 0L) {
                scheduleSelfHeal()
                return@serialized FlushReport(pending = pendingOutboxCount())
            }
            val binding = captureSignedGateway() ?: return@serialized FlushReport(pending = pendingOutboxCount())
            val owner = binding.account.owner
            val epoch = binding.account.epoch
            val original = this@PulseRepositoryImpl
            val scoped = object : PulseRepository by original {
                var watermark: MessageFetchFence? = null
                var threadProof: ThreadExpressionProof? = null
                override suspend fun attemptOutboxSend(entry: OutboxEntry): Result<Message> {
                    requireSignedRoomRead(binding)
                    watermark = messageFetchFence()
                    threadProof = null
                    return original.attemptOutboxSend(entry, binding) { threadProof = it }
                }
                override suspend fun resolveOutboxDelivery(entry: OutboxEntry, real: Message) {
                    val proof = threadProof?.takeIf { it.clientId == entry.clientId }
                    threadProof = null
                    val retained = commitSendAcknowledgement(entry.clientId, real, entry.conversationId, owner, epoch, binding, watermark, proof)
                    requireSignedRoomRead(binding)
                    scheduleConversationsRefresh()
                    if (proof == null || !retained.isDeleted) {
                        eventsBus.tryEmit(PulseEvent.OutboxFlushed(entry.clientId, retained))
                    }
                }
                override suspend fun dropOutboxEntry(clientId: String, reason: String) {
                    original.dropOutboxEntry(clientId, reason, binding)
                }
                override suspend fun bumpOutboxAttempts(clientId: String) {
                    database.withTransaction {
                        requireSignedRoomRead(binding)
                        original.bumpOutboxAttempts(clientId)
                        requireSignedRoomRead(binding)
                    }
                }
            }
            val report = FlushOutboxUseCase(scoped).invoke()
            if (report.pending > 0 && signedGatewayCurrent(binding)) scheduleSelfHeal()
            report
        }
    }

    /** 20s self-heal - a pending queue never waits longer than one beat. */
    private fun scheduleSelfHeal() {
        if (selfHealJob?.isActive == true) return
        selfHealJob = scope.launch {
            delay(maxOf(SELF_HEAL_MS, dispatchGate.remainingDelayMillis()))
            // Release the scheduling slot before flush requests its next retry.
            selfHealJob = null
            runCatching { flushOutbox() }
                .onFailure { Log.w(TAG, "self-heal flush failed", it) }
        }
    }

    // drafts (Wave 0 - web pulse-drafts parity)

    private val draftCheckpoints = DraftCheckpointJournal(database.openHelper.databaseName?.let {
        java.io.File(context.noBackupFilesDir, "draft-checkpoints/" + java.io.File(it).name)
    })
    private suspend fun pruneConsumedDraftCheckpoints() = draftMutex.withLock {
        val cursorKey = "draft-checkpoint-scan:v1"
        val cursor = wave7Dao.get(cursorKey)?.json ?: ""
        val page = draftCheckpoints.page(cursor)
        if (page.snapshots.isEmpty() && cursor.isEmpty() && page.next.isEmpty()) return@withLock
        for (snapshot in page.snapshots) {
            val owner = reminderOwner?.userId ?: viewerId
            val ownerPrefix = owner?.let { localEditKey(it, "") }
            val isEdit = ownerPrefix != null && snapshot.scope.startsWith(ownerPrefix)
            database.withTransaction {
                if (draftCheckpoints.read(snapshot.scope)?.id != snapshot.id ||
                    wave7Dao.get(draftCheckpoints.receiptKey(snapshot.scope))?.json == snapshot.id) return@withTransaction
                val room = if (isEdit && owner != null) {
                    val value = runCatching {
                        app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.ComposerLocalEditDto.serializer(),snapshot.text)
                    }.getOrNull() ?: return@withTransaction
                    localEditRoom(owner,snapshot.scope,value) ?: return@withTransaction
                } else if (!snapshot.scope.startsWith("composer-")) {
                    runCatching { app.pulse.domain.model.composerDraftScope(snapshot.scope).first }.getOrNull()
                        ?: return@withTransaction
                } else return@withTransaction
                if (dmRetired(room)) {
                    if (isEdit) wave7Dao.delete(snapshot.scope)
                } else if (isEdit) {
                    // Restore an unsubmitted snapshot, not an automatic send.
                    wave7Dao.upsert(Wave7CacheEntity(snapshot.scope,snapshot.text,System.currentTimeMillis()))
                } else return@withTransaction
                wave7Dao.upsert(Wave7CacheEntity(draftCheckpoints.receiptKey(snapshot.scope),snapshot.id,0))
            }
            if (wave7Dao.get(draftCheckpoints.receiptKey(snapshot.scope))?.json == snapshot.id) {
                draftCheckpoints.remove(snapshot.scope,snapshot.id)
            }
        }
        wave7Dao.upsert(Wave7CacheEntity(cursorKey,page.next,0))
    }
    private suspend fun recoverableDraftCheckpoint(key: String): DraftCheckpointJournal.Snapshot? {
        if(dmRetired(app.pulse.domain.model.composerDraftScope(key).first)){
            kotlinx.coroutines.withContext(Dispatchers.IO){draftCheckpoints.read(key)?.let{runCatching{draftCheckpoints.remove(key,it.id)}}}
            return null
        }
        val snapshot = kotlinx.coroutines.withContext(Dispatchers.IO) { draftCheckpoints.read(key) } ?: return null
        if (wave7Dao.get(draftCheckpoints.receiptKey(key))?.json == snapshot.id) {
            kotlinx.coroutines.withContext(Dispatchers.IO) { runCatching { draftCheckpoints.remove(key, snapshot.id) } }
            return null
        }
        return snapshot
    }
    private suspend fun persistedDraftOrCheckpoint(key: String): String? {
        if(dmRetired(app.pulse.domain.model.composerDraftScope(key).first))return null
        return recoverableDraftCheckpoint(key)?.text ?: draftDao.get(key)?.text
    }

    private val draftWrites = DraftWriteCoordinator.forDatabase(database)
    private val draftVersions = draftWrites.versions
    private val draftMutex = draftWrites.localMutex
    private val draftServerMutex = draftWrites.serverMutex
    // Finite local journal writes outlive UI/transport teardown; no network work
    // runs in this scope. Every write remains bound to this account's database.
    private val draftWriteScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    // Front buffer makes a rapid reopen see the last keystroke before Room commits.
    private val threadDraftBuffers = draftWrites.threadBuffers
    private val threadDraftFailures = draftWrites.threadFailures

    override fun stageThreadDraft(conversationId: String, rootId: String, text: String): app.pulse.domain.model.ComposerDraftToken? {
        val owner = viewerId ?: return null
        val key = threadDraftKey(conversationId, rootId)
        val revision = nextDraftVersion(key)
        val snapshot = draftWrites.bufferSnapshot(key, revision, text)
        threadDraftFailures.update { if ((it[key] ?: -1L) <= revision) it - key else it }
        draftWriteScope.launch {
            try {
                writeLocalDraft(key, snapshot.second, revision)
                threadDraftBuffers.remove(key, snapshot)
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                Log.w(TAG, "Thread draft could not be saved", error)
                if (draftVersions[key]?.get() == revision) threadDraftFailures.update { it + (key to revision) }
            }
        }
        return app.pulse.domain.model.ComposerDraftToken(conversationId, owner, revision, rootId)
    }

    override suspend fun loadThreadDraft(conversationId: String, rootId: String): String? = draftMutex.withLock {
        val key = threadDraftKey(conversationId, rootId)
        draftWrites.currentSnapshot(key, null) ?: persistedDraftOrCheckpoint(key)
    }

    override fun observeDraftSnapshot(conversationId: String): Flow<app.pulse.domain.model.ThreadDraftSnapshot> =
        recoveringDraftObservation(buffers=draftWrites.bufferChanges, database={ draftDao.observe(conversationId) },
            onFailure={ Log.w(TAG,"Composer snapshot observation will retry",it) }) {
            draftMutex.withLock {
                val revision = draftVersions[conversationId]?.get() ?: 0L
                val buffered = threadDraftBuffers[conversationId]?.takeIf { it.first == revision }
                app.pulse.domain.model.ThreadDraftSnapshot(buffered?.second ?: persistedDraftOrCheckpoint(conversationId),revision)
            }
        }.onStart { scope.launch { refreshComposerDraft(conversationId,null) } }

    override fun observeThreadDraft(conversationId: String, rootId: String): Flow<app.pulse.domain.model.ThreadDraftSnapshot> {
        val key = threadDraftKey(conversationId, rootId)
        return recoveringDraftObservation(
            buffers = kotlinx.coroutines.flow.combine(draftWrites.bufferChanges, threadDraftFailures) { _, _ -> Unit },
            database = { draftDao.observe(key) },
            onFailure = { Log.w(TAG, "Thread draft observation will retry", it) },
        ) {
            val failures = threadDraftFailures.value
            draftMutex.withLock {
                val revision = draftVersions[key]?.get() ?: 0L
                val buffered = threadDraftBuffers[key]?.takeIf { it.first == revision }
                // Re-read under the handoff lock: the triggering Room emission may be older.
                if (buffered != null) app.pulse.domain.model.ThreadDraftSnapshot(buffered.second, buffered.first, failures[key] == buffered.first)
                else app.pulse.domain.model.ThreadDraftSnapshot(persistedDraftOrCheckpoint(key), revision, failures[key] == revision)
            }
        }.onStart { scope.launch { refreshComposerDraft(conversationId,rootId) } }
    }

    override fun captureThreadDraftToken(conversationId: String, rootId: String): app.pulse.domain.model.ComposerDraftToken? {
        val owner = viewerId ?: return null
        val counter = draftVersions.getOrPut(threadDraftKey(conversationId, rootId)) { java.util.concurrent.atomic.AtomicLong() }
        return app.pulse.domain.model.ComposerDraftToken(conversationId, owner, counter.get(), rootId)
    }

    private fun nextDraftVersion(id: String): Long = draftVersions
        .getOrPut(id) { java.util.concurrent.atomic.AtomicLong() }.incrementAndGet()

    private suspend fun writeLocalDraft(id: String, text: String, version: Long) = draftMutex.withLock {
        if (draftVersions[id]?.get() != version) return@withLock false
        if(dmRetired(app.pulse.domain.model.composerDraftScope(id).first))return@withLock false
        val value = DraftWriteCoordinator.localSnapshot(text)
        // Checkpoint before SQLite. Either durable medium may fail independently;
        // if SQLite fails, the successful checkpoint remains for the next process.
        val checkpoint = runCatching { draftCheckpoints.write(id, value) }.getOrNull()
        // Empty is an explicit local clear, not permission to restore stale server text.
        persistDraftWithMirror(id, value)
        checkpoint?.let { runCatching { draftCheckpoints.remove(id, it.id) } }
        draftWrites.finishSnapshot(id, version)
        true
    }

    override fun stageDraft(conversationId: String, text: String) {
        val version = nextDraftVersion(conversationId)
        draftWrites.bufferSnapshot(conversationId, version, text)
        draftWriteScope.launch {
            try { writeLocalDraft(conversationId, text, version) }
            catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (error: Exception) {
                Log.w(TAG, "Local draft could not be saved", error)
                eventsBus.emit(PulseEvent.ComposerSaveFailed(conversationId, "", "Draft storage failed. Keep the composer open and check device storage; recovery is available only if the independent checkpoint was saved."))
            }
        }
    }

    override suspend fun saveDraft(conversationId: String, text: String) {
        val revision = nextDraftVersion(conversationId)
        draftWrites.bufferSnapshot(conversationId, revision, text)
        if (writeLocalDraft(conversationId, text, revision)) mirrorDraft(conversationId, text, revision)
    }

    override suspend fun saveStagedDraft(conversationId: String, text: String, token: app.pulse.domain.model.ComposerDraftToken) {
        if (token.ownerId != viewerId || token.conversationId != conversationId) return
        if (writeLocalDraft(conversationId, text, token.revision)) {
            mirrorDraft(conversationId, text, token.revision)
        }
    }

    private suspend fun mirrorDraft(conversationId: String, text: String, revision: Long) {
        // The local transaction already journaled the exact desired state. Never
        // recreate an old mirror from a debounce callback after a newer write.
        if (draftVersions[conversationId]?.get() == revision) flushComposerIntents()
    }

    override suspend fun captureDraftReview(storageKey: String, displayedText: String): app.pulse.domain.model.ComposerDraftToken? =
        draftMutex.withLock {
            val owner = viewerId ?: return@withLock null
            val epoch = attachmentSession
            if (displayedText.isBlank()) return@withLock null
            val (room, root) = app.pulse.domain.model.composerDraftScope(storageKey)
            if (room.isBlank() || app.pulse.domain.model.threadDraftKey(room, root) != storageKey) return@withLock null
            val counter = draftVersions.getOrPut(storageKey) { java.util.concurrent.atomic.AtomicLong() }
            val revision = counter.get()
            val actual = draftWrites.currentSnapshot(storageKey, null) ?: persistedDraftOrCheckpoint(storageKey)
            if (counter.get() != revision || displayedText != actual || viewerId != owner || attachmentSession != epoch || dmRetired(room))
                return@withLock null
            app.pulse.domain.model.ComposerDraftToken(room, owner, revision, root)
        }

    override suspend fun clearDraftIfUnchanged(token: app.pulse.domain.model.ComposerDraftToken, text: String): Boolean =
        draftMutex.withLock {
            if (token.ownerId != viewerId) return@withLock false
            val counter = draftVersions[token.storageKey] ?: return@withLock false
            val current = draftWrites.currentSnapshot(token.storageKey, null)
                ?: persistedDraftOrCheckpoint(token.storageKey)
            // Recheck after the disk read: staging a newer edit is synchronous.
            if (counter.get() != token.revision || current != DraftWriteCoordinator.localSnapshot(text)) return@withLock false
            kotlinx.coroutines.withContext(kotlinx.coroutines.NonCancellable) {
                database.withTransaction { persistDraftWithMirror(token.storageKey, "") }
                threadDraftBuffers.computeIfPresent(token.storageKey) { _, buffered ->
                    buffered.takeIf { it.first > token.revision }
                }
                if (counter.compareAndSet(token.revision, token.revision + 1)) {
                    scope.launch { mirrorDraft(token.storageKey, "", token.revision + 1) }
                }
                true
            }
        }

    override suspend fun clearDraft(conversationId: String) = saveDraft(conversationId, "")

    override fun observeDraft(conversationId: String): Flow<String?> = recoveringDraftObservation(
        buffers = draftWrites.bufferChanges,
        database = { draftDao.observe(conversationId) },
        onFailure = { Log.w(TAG, "Draft observation will retry", it) },
    ) { draftWrites.readSnapshot(conversationId) { persistedDraftOrCheckpoint(conversationId) } }

    override suspend fun markRead(conversationId: String): Result<Unit> = acknowledgeRead(conversationId, null)

    private suspend fun <T> signedRoomAttention(request: suspend (PulseApi, String) -> PulseResult<T>): Result<T> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        val response = inSignedGateway(binding) { request(it, binding.account.owner) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(response)
    }

    override suspend fun readStateSnapshot(conversationId: String, threadId: String?, topicId: String?): Result<Int> =
        signedRoomAttention { bound, owner -> bound.readStateSnapshot(conversationId, owner, threadId, topicId) }

    override fun boundMessageNotificationProofs(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override val viewerId: String get() = binding.account.owner
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundMessageNotificationProofs(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun notificationMessageUnread(conversationId: String, messageId: String): Result<Boolean> =
                signedMessageNotificationProof(binding, conversationId, messageId)
            override suspend fun notificationMessagesUnread(
                targets: List<app.pulse.domain.sync.MessageNotificationTarget>,
            ): Result<List<Boolean>> = signedNotificationProofBatch(binding, targets)
        }
    }

    override suspend fun notificationMessageUnread(conversationId: String, messageId: String): Result<Boolean> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in notification session"))
        return signedMessageNotificationProof(binding, conversationId, messageId)
    }

    private suspend fun signedNotificationProofBatch(
        binding: SignedGatewayBinding, targets: List<app.pulse.domain.sync.MessageNotificationTarget>,
    ): Result<List<Boolean>> {
        if (targets.size !in 1..32 || targets.distinct().size != targets.size) {
            return Result.failure(IllegalArgumentException("Invalid notification proof batch."))
        }
        requireSignedRoomRead(binding)
        val response = inSignedGateway(binding) { it.notificationMessagesUnread(binding.account.owner, targets) }
        requireSignedRoomRead(binding)
        if (response !is PulseResult.Failure || response.status != 404) return signedGatewayResult(response)

        // Only a missing route permits fallback, never an invalid or partial receipt.
        val legacy = ArrayList<Boolean>(targets.size)
        for (target in targets) {
            val proof = signedMessageNotificationProof(binding, target.conversationId, target.messageId)
            legacy.add(proof.getOrElse { return Result.failure(it) })
        }
        return Result.success(legacy)
    }

    private suspend fun signedMessageNotificationProof(
        binding: SignedGatewayBinding, room: String, message: String,
    ): Result<Boolean> {
        requireSignedRoomRead(binding)
        val response = inSignedGateway(binding) { it.notificationMessageUnread(room, binding.account.owner, message) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(response)
    }

    override suspend fun readScopeState(conversationId: String, threadId: String?, topicId: String?): Result<app.pulse.domain.model.ReadScopeState> =
        signedRoomAttention { bound, owner -> bound.readScopeState(conversationId, owner, threadId, topicId) }.map { snapshot ->
            app.pulse.domain.model.ReadScopeState(snapshot.unreadCount, snapshot.firstUnreadMessageId,
                snapshot.unreadExpirations.map { app.pulse.domain.model.UnreadExpiration(
                    messageExpiryEpochMs(it.expiresAt) ?: Long.MIN_VALUE, it.count) })
        }

    // Capture is LOCAL: the fence must describe authority known when the row
    // was observed, not a later network response after a new manual marker.
    override fun requestReadMembershipRefresh(conversationId: String) {
        if (viewerId != null && conversationId.isNotBlank()) scheduleConversationsRefresh(invalidate = false)
    }

    override suspend fun captureReadIntent(conversationId: String): Result<String> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        val member = conversationDao.byId(conversationId)?.toDomain()?.members?.firstOrNull { it.id == owner }
        requireConversationOwner(owner, epoch)
        val membership = member?.readMembershipId?.takeIf { it.isNotBlank() }
            ?: run {
                scheduleConversationsRefresh(invalidate = false)
                return Result.failure(IllegalStateException("Waiting for current room membership"))
            }
        return Result.success(member?.readIntent ?: "offline.$membership")
    }

    @kotlinx.serialization.Serializable
    private data class QueuedRead(val owner: String, val room: String, val message: String,
        val minimumReadAt: String, val intent: String, val shareReceipt: Boolean = false)
    private val readReplayMutex = Mutex()
    private var readReplayRetryAt = 0L // guarded by readReplayMutex

    private fun scheduleReadReplay() {
        if (viewerId == null || sessionTokenStore.cached.isNullOrBlank() || sessionTokenStore.invalidated.value) return
        scope.launch {
            try { flushReadJournal() } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Log.w(TAG, "Read observation remains queued", error); scheduleSelfHeal() }
        }
    }

    override suspend fun flushReadReceipts(): Result<Int> = try {
        val owner = viewerId
        val epoch = attachmentSession
        if (owner == null) Result.success(0) else {
            flushReadJournal()
            requireConversationOwner(owner, epoch)
            Result.success(wave7Dao.readJournal("read-journal:v1|$owner|").size)
        }
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }

    override suspend fun refreshMessageReadState(conversationId: String, messageId: String): Result<Boolean> =
        refreshMessageReceiptSnapshot(conversationId, messageId).map { it.available }

    override suspend fun refreshMessageReceiptSnapshot(conversationId: String, messageId: String): Result<app.pulse.domain.sync.MessageReceiptSnapshot> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        if (messageId.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX))
            return Result.success(app.pulse.domain.sync.MessageReceiptSnapshot(true, emptyList()))
        val binding = captureSignedGateway()?.takeIf { it.account.owner == owner }
            ?: return Result.failure(IllegalStateException("No signed-in room session"))
        return try {
            val (watermark, snapshotVersion) = messageCacheMutex.withLock {
                requireSignedRoomRead(binding)
                messageEventClock.get() to (messageSnapshotVersions[messageId] ?: 0L)
            }
            val response = inSignedGateway(binding) { it.messageReadState(conversationId, owner, messageId) }
            requireSignedRoomRead(binding)
            val available: Boolean
            val proof: List<String>
            when (response) {
                is PulseResult.Success -> { available = response.value.available; proof = response.value.memberships }
                is PulseResult.Failure -> return Result.failure(apiExceptionOf(response))
            }
            messageCacheMutex.withLock {
                database.withTransaction {
                    kotlin.coroutines.coroutineContext.ensureActive()
                    requireSignedRoomRead(binding)
                    // A later exact ACK/event owns this row; never replace it with
                    // an earlier GET, even if another message has also changed.
                    if ((messageEventRevisions[messageId] ?: 0L) > watermark ||
                        (messageSnapshotVersions[messageId] ?: 0L) != snapshotVersion)
                        return@withTransaction false
                    val current = messageDao.byId(messageId)?.toDomain()
                    if (current != null && current.conversationId == conversationId && current.readByMembershipIds != proof) {
                        val updated = current.copy(readByMembershipIds = proof)
                        messageDao.upsertAll(listOf(MessageEntity.from(updated, reactionsJsonOf(updated))))
                    }
                    // Even an unchanged/uncached negative is a newer observation.
                    // Otherwise a page already in flight can reinstall older proof.
                    messageEventRevisions[messageId] = messageEventClock.incrementAndGet()
                    requireSignedRoomRead(binding)
                    true
                }.also { messageCacheChanges.value = messageEventClock.get() }
            }.let { accepted ->
                requireSignedRoomRead(binding)
                if (accepted) Result.success(app.pulse.domain.sync.MessageReceiptSnapshot(available, proof))
                else Result.failure(IllegalStateException("Message read snapshot was superseded"))
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }
    }

    private suspend fun acknowledgeConfirmedRead(entry: Wave7CacheEntity, read: QueuedRead, binding: SignedGatewayBinding) {
        messageCacheMutex.withLock {
            database.withTransaction {
                requireSignedRoomRead(binding)
                val current = messageDao.byId(read.message)?.toDomain()
                val updated = app.pulse.domain.sync.confirmedReadObservation(current, read.room, read.message, read.intent)
                if (updated != null) {
                    messageEventRevisions[updated.id] = messageEventClock.incrementAndGet()
                    messageDao.upsertAll(listOf(MessageEntity.from(updated, reactionsJsonOf(updated))))
                }
                wave7Dao.acknowledgeReadIntent(entry.key, entry.json)
                requireSignedRoomRead(binding)
            }
            messageCacheChanges.value = messageEventClock.get()
        }
    }

    private suspend fun flushReadJournal() = readReplayMutex.withLock {
        val binding = captureSignedGateway() ?: return@withLock
        val owner = binding.account.owner
        suspend fun journalWrite(action: suspend () -> Unit) {
            database.withTransaction {
                requireSignedRoomRead(binding)
                action()
                requireSignedRoomRead(binding)
            }
        }
        if (android.os.SystemClock.elapsedRealtime() < readReplayRetryAt) {
            scheduleSelfHeal()
            return@withLock
        }
        val settledRooms = linkedSetOf<String>()
        var deferred = 0
        try {
            for (entry in wave7Dao.readJournal("read-journal:v1|$owner|")) {
                requireSignedRoomRead(binding)
                val read = runCatching { PulseJson.decodeFromString(QueuedRead.serializer(), entry.json) }.getOrNull()
                if (read == null || read.owner != owner) {
                    journalWrite { wave7Dao.acknowledgeReadIntent(entry.key, entry.json) }
                    continue
                }
                // Replay only the durable original intent, never prepare a fresh fence.
                val privateRead = !read.shareReceipt || pulsePrefs.first().readReceipts != true
                requireSignedRoomRead(binding)
                val response = inSignedGateway(binding) {
                    it.markRead(read.room, owner, read.message, read.minimumReadAt, read.intent, privateRead)
                }
                requireSignedRoomRead(binding)
                val failure = (response as? PulseResult.Failure)?.let { apiExceptionOf(it) }
                if (response is PulseResult.Success || (response as? PulseResult.Failure)
                    ?.retiresRead(read.owner, read.room, read.message, read.intent) == true) {
                    settledRooms += read.room
                    conversationSnapshots.invalidate(read.room)
                    if (response is PulseResult.Success) acknowledgeConfirmedRead(entry, read, binding)
                    else journalWrite { wave7Dao.acknowledgeReadIntent(entry.key, entry.json) }
                } else {
                    // Keep the failed observation, but move it behind untouched
                    // work even across process death. Refusal is never Seen.
                    journalWrite { wave7Dao.deferReadIntent(entry.key, entry.json, "read-journal:v1|$owner|") }
                    requireSignedRoomRead(binding)
                    readReplayRetryAt = maxOf(readReplayRetryAt, android.os.SystemClock.elapsedRealtime() + maxOf(SELF_HEAL_MS,
                        app.pulse.domain.sync.visibleReadRetryDelay(failure, 1) ?: SELF_HEAL_MS))
                    scheduleSelfHeal()
                    deferred += 1
                    // Bound a pass against an entirely incompatible gateway.
                    // Global/auth/rate failures stop immediately, not one request per row.
                    if (deferred >= 16 || (response as? PulseResult.Failure)?.allowsFollowingReadObservation() != true) break
                }
            }
        } finally {
            // Publish once per room/batch, including a valid server settlement
            // whose local journal deletion failed. No optimistic count or Seen.
            if (signedGatewayCurrent(binding)) settledRooms.forEach(::noteReadStateChanged)
        }
    }

    override suspend fun markReadThrough(conversationId: String, messageId: String, readIntent: String?): Result<Unit> =
        acknowledgeRead(conversationId, messageId, readIntent)

    private suspend fun acknowledgeRead(conversationId: String, messageId: String?, readIntent: String? = null): Result<Unit> {
        return try {
            if (app.pulse.domain.model.PulseDemo.isDemoConversation(conversationId)) {
                return Result.failure(IllegalStateException("This demo conversation is no longer available"))
            }
            val owner = viewerId ?: return Result.failure(IllegalStateException("The account is no longer active"))
            val epoch = attachmentSession
            kotlin.coroutines.coroutineContext.ensureActive()
            val anchor = if (messageId == null) null else messageDao.byId(messageId)?.toDomain()
            requireConversationOwner(owner, epoch)
            if (messageId != null && (anchor == null || anchor.conversationId != conversationId || anchor.isDeleted ||
                    anchor.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) ||
                    anchor.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true)) {
                return Result.failure(PulseApiException("VALIDATION", "The displayed read boundary is no longer available.", 400))
            }
            val shareReceipt = pulsePrefs.first().readReceipts == true
            requireConversationOwner(owner, epoch)
            val journal = if (messageId != null && anchor != null) {
                val intent = readIntent ?: captureReadIntent(conversationId).getOrThrow()
                kotlin.coroutines.coroutineContext.ensureActive()
                requireConversationOwner(owner, epoch)
                val key = app.pulse.domain.sync.readObservationJournalKey(owner, messageId, intent)
                val json = PulseJson.encodeToString(QueuedRead.serializer(), QueuedRead(owner, conversationId, messageId, anchor.createdAt, intent, shareReceipt))
                kotlinx.coroutines.withContext(kotlinx.coroutines.NonCancellable) {
                    wave7Dao.insertReadIntent(Wave7CacheEntity(key, json, System.currentTimeMillis()))
                    requireNotNull(wave7Dao.get(key))
                }
            } else null
            // Success here means durable observation, NOT a guessed server Seen.
            // Network delivery belongs to the session and cannot stall the composer.
            if (journal != null) {
                scheduleSelfHeal()
                scheduleReadReplay()
                return Result.success(Unit)
            }
            val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch }
                ?: return Result.failure(IllegalStateException("No signed-in room session"))
            requireSignedRoomRead(binding)
            conversationSnapshots.invalidate(conversationId)
            val result = try {
                val response = inSignedGateway(binding) {
                    it.markRead(conversationId, owner, messageId, anchor?.createdAt, readIntent, privateRead = !shareReceipt)
                }
                requireSignedRoomRead(binding)
                when (response) {
                    is PulseResult.Success -> Result.success(Unit)
                    is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
                }
            } finally {
                if (signedGatewayCurrent(binding)) {
                    // A lost response can follow a committed frozen-ID mark-all.
                    // Refresh truth on either outcome; never invent a local zero
                    // or automatically prepare/retry a newer user intent.
                    noteReadStateChanged(conversationId)
                    scope.launch {
                        requireSignedRoomRead(binding)
                        refreshMessages(conversationId, limit = 200)
                    }
                }
            }
            requireConversationOwner(owner, epoch)
            result
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
            Result.failure(error)
        }
    }

    private class NativeTypingLane {
        val revision = java.util.concurrent.atomic.AtomicLong()
        val mutex = Mutex()
    }
    private val nativeTypingLanes = java.util.concurrent.ConcurrentHashMap<String, NativeTypingLane>()

    private suspend fun pendingTypingPrivacy(owner: String, room: String): Boolean =
        try { hasPendingMaskStart(owner, room) }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (_: Exception) { true }

    override suspend fun setTyping(conversationId: String, userName: String, typing: Boolean) {
        // R2-A - the relay fans typing out to `recipients` user rooms and DROPS
        // empty recipient lists (pulse-socket/index.ts: recipients.length===0 →
        // no relay). The web room computes members-minus-me (chat-room.tsx:1238)
        // for this same payload; the cached conversation row supplies the ids.
        val owner = viewerId ?: return
        val epoch = attachmentSession
        if(conversationId.isBlank())return
        if (goLiveMode) {
            val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch } ?: return
            val lane = nativeTypingLanes.computeIfAbsent(conversationId) { NativeTypingLane() }
            val ticket = lane.revision.incrementAndGet()
            lane.mutex.withLock {
                fun current() = goLiveMode && connectedFlow.value && foregroundProcess() &&
                    signedGatewayCurrent(binding) && lane.revision.get() == ticket
                if (!current()) return@withLock
                if (typing && conversationId.startsWith("g_") && pendingTypingPrivacy(owner, conversationId)) return@withLock
                if (current()) inSignedGateway(binding) { it.anuxeveTyping(owner, conversationId, typing) }
            }
            return
        }
        if (typing && conversationId.startsWith("g_")) {
            val pending = try { hasPendingMaskStart(owner, conversationId) }
                catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                catch (_: Exception) { true }
            if (pending || viewerId != owner || attachmentSession != epoch) return
        }
        if (conversationId.startsWith("g_") || !socket.isJoined) return
        val recipients = conversationDao.byId(conversationId)?.toDomain()?.memberIds
            .orEmpty()
            .filter { it.isNotBlank() && it != owner }
            .distinct()
        if (viewerId != owner || attachmentSession != epoch || recipients.isEmpty()) return
        socket.emitTyping(recipients = recipients, conversationId, owner, userName = userName, isTyping = typing)
    }

    private val reactionActions = java.util.concurrent.ConcurrentHashMap.newKeySet<String>()

    override suspend fun react(messageId: String, emoji: String, present: Boolean): Result<Unit> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        if (!reactionActions.add(messageId)) return Result.failure(IllegalStateException("A reaction is still updating."))
        try {
            kotlin.coroutines.coroutineContext.ensureActive()
            val current = messageDao.byId(messageId)?.toDomain()
                ?: return Result.failure(IllegalStateException("Refresh this message before reacting."))
            requireSignedRoomRead(binding)
            if (current.isDeleted || current.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) ||
                current.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true) {
                return Result.failure(IllegalStateException("This message is no longer available."))
            }
            val watermark = messageEventClock.get()
            return when (val result = inSignedGateway(binding) { it.react(messageId, binding.account.owner, emoji, present, current.conversationId) }) {
                is PulseResult.Success -> {
                    val message = result.value.toDomain()
                    require(message.id == messageId && message.conversationId == current.conversationId) { "Reaction returned an unrelated message" }
                    messageCacheMutex.withLock {
                        database.withTransaction {
                            requireSignedRoomRead(binding)
                            kotlin.coroutines.coroutineContext.ensureActive()
                            // A newer relayed mutation wins over this late full-row ACK.
                            if ((messageEventRevisions[messageId] ?: 0L) <= watermark) {
                                messageEventRevisions[messageId] = messageEventClock.incrementAndGet()
                                val retained = app.pulse.domain.sync.retainAcknowledgedReadState(messageDao.byId(messageId)?.toDomain(), message)
                                messageDao.upsertAll(listOf(MessageEntity.from(retained, reactionsJsonOf(retained))))
                            }
                            requireSignedRoomRead(binding)
                        }
                        messageCacheChanges.value = messageEventClock.get()
                    }
                    requireSignedRoomRead(binding)
                    Result.success(Unit)
                }
                is PulseResult.Failure -> { requireSignedRoomRead(binding); Result.failure(apiExceptionOf(result)) }
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            return Result.failure(error)
        } finally { reactionActions.remove(messageId) }
    }

    /**
     * Optimistic local mutation of one cached conversation row - the flag flips
     * instantly and the server call + refresh reconcile the truth afterwards.
     */
    private suspend fun mutateConversation(
        id: String, checkOwner: () -> Unit = {}, transform: (Conversation) -> Conversation,
    ) {
        database.withTransaction {
            checkOwner()
            val row = conversationDao.byId(id) ?: return@withTransaction
            checkOwner()
            inboxRefreshVersion.incrementAndGet()
            conversationDao.upsertAll(listOf(ConversationEntity.from(transform(row.toDomain()))))
            checkOwner()
        }
    }

    private val conversationActionLocks = java.util.concurrent.ConcurrentHashMap<String, Mutex>()

    private suspend fun confirmedPreferenceChange(
        id: String,
        request: suspend (PulseApi, String) -> PulseResult<PulseApi.ConversationPreferenceAcknowledgement>,
        apply: (Conversation, PulseApi.ConversationPreferenceAcknowledgement) -> Conversation,
    ): Result<Unit> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        return withRoomMutation(id) { owner, epoch ->
            if (binding.account.owner != owner || binding.account.epoch != epoch) {
                throw kotlinx.coroutines.CancellationException("Conversation preference session ended")
            }
            requireSignedRoomRead(binding)
            val baseline = inboxSnapshotMutex.withLock { inboxCommittedRequest to inboxRefreshVersion.get() }
            val receipt = inSignedGateway(binding) { request(it, owner) }
            requireSignedRoomRead(binding)
            when (receipt) {
                is PulseResult.Success -> {
                    inboxSnapshotMutex.withLock {
                        requireSignedRoomRead(binding)
                        if (baseline.first == inboxCommittedRequest && baseline.second == inboxRefreshVersion.get()) {
                            mutateConversation(id, checkOwner = { requireSignedRoomRead(binding) }) { apply(it, receipt.value) }
                        }
                        // A snapshot landed meanwhile. Its projection stays in
                        // place until the mutation wrapper's fresh reconciliation.
                    }
                    Result.success(Unit)
                }
                is PulseResult.Failure -> Result.failure(apiExceptionOf(receipt))
            }
        }
    }

    override suspend fun togglePin(conversationId: String, pinned: Boolean): Result<Unit> =
        confirmedPreferenceChange(conversationId, request = { bound, owner -> bound.setConversationPinned(conversationId, owner, pinned) },
            apply = { row, receipt -> row.copy(isPinned = receipt.timestamp != null) })

    override suspend fun setMuted(conversationId: String, muted: Boolean): Result<Unit> =
        setMutedUntil(conversationId, if (muted) "8h" else null)

    override suspend fun setMutedUntil(conversationId: String, until: String?): Result<Unit> =
        confirmedPreferenceChange(conversationId, request = { bound, owner -> bound.setConversationMuted(conversationId, owner, until) },
            apply = { row, receipt ->
                val deadline = receipt.epochMillis ?: 0L
                row.copy(mutedUntilEpoch = deadline, isMuted = deadline > System.currentTimeMillis())
            })

    override suspend fun archive(conversationId: String, archived: Boolean): Result<Unit> =
        confirmedPreferenceChange(conversationId, request = { bound, owner -> bound.setConversationArchived(conversationId, owner, archived) },
            apply = { row, receipt -> row.copy(isArchived = receipt.timestamp != null) })

    override suspend fun markUnread(conversationId: String, on: Boolean): Result<Unit> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        return withRoomMutation(conversationId) { owner, epoch ->
            check(binding.account.owner == owner && binding.account.epoch == epoch) { "Read session changed" }
            requireSignedRoomRead(binding)
            val receipt = inSignedGateway(binding) { it.markUnread(conversationId, owner, on) }
            requireSignedRoomRead(binding)
            when (receipt) {
                is PulseResult.Failure -> Result.failure(apiExceptionOf(receipt))
                is PulseResult.Success -> {
                    requireSignedRoomRead(binding)
                    // This ACK proves our command committed, not that another
                    // device hasn't already changed the marker again. Publish
                    // current server truth rather than repainting the requested flag.
                    try {
                        refreshConversations()
                    } catch (cancelled: kotlinx.coroutines.CancellationException) {
                        throw cancelled
                    } catch (_: Exception) {
                        // The mutation wrapper schedules reconciliation; don't invent a snapshot.
                        Unit
                    }
                    requireSignedRoomRead(binding)
                    Result.success(Unit)
                }
            }
        }
    }

    // Wave 6 route fixes (audit A): block carries the ACTOR in the body, and
    // unblock is DELETE /block?userId= - POST /unblock does NOT exist on the
    // wire (the same defect iOS shipped; both platforms converge now).
    // Capture before transport, reject retired responses even when the server
    // committed successfully. A late acknowledgement cannot update another UI owner.
    private suspend fun <T> ownedPeerRequest(request: suspend (String) -> PulseResult<T>): Result<T> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        requireConversationOwner(owner, epoch)
        val result = request(owner)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        requireConversationOwner(owner, epoch)
        return when (result) {
            is PulseResult.Success -> Result.success(result.value)
            is PulseResult.Failure -> Result.failure(apiExceptionOf(result))
        }
    }

    override suspend fun block(userId: String): Result<Unit> = section8Intent("block", userId) { bound, owner, receipt ->
        bound.blockUser(userId, owner, receipt.clientId, java.time.Instant.ofEpochMilli(receipt.intentAtMs).toString())
    }.mapCatching { check(it.blocked) { "The block changed on another device. Refresh to review it." } }

    override suspend fun unblockReviewed(userId: String, blockedAt: String): Result<Unit> =
        boundBlockedAccounts()?.unblockReviewed(userId, blockedAt)
            ?: Result.failure(IllegalStateException("Reopen blocked accounts before unblocking."))

    override suspend fun unblock(userId: String): Result<Unit> = section8Intent("unblock", userId) { bound, owner, receipt ->
        bound.unblockUser(userId, owner, receipt.clientId, java.time.Instant.ofEpochMilli(receipt.intentAtMs).toString())
    }.mapCatching { check(!it.blocked) { "The block changed on another device. Refresh to review it." } }

    override suspend fun report(userId: String, reason: String, details: String?): Result<Unit> = section8Intent("report", userId,
        payload = kotlinx.serialization.json.buildJsonObject {
            put("reason", reason)
            if (details != null) put("details", details)
        }) { bound, owner, receipt ->
        bound.reportUser(userId, owner, reason, details, receipt.clientId)
    }.map { Unit }

    /** Journal first, then send: an uncertain ACK replays with the SAME identity. */
    private suspend fun <T> section8Intent(
        kind: String,
        targetId: String,
        payload: kotlinx.serialization.json.JsonObject = kotlinx.serialization.json.buildJsonObject { },
        binding: SignedGatewayBinding? = captureSignedGateway(),
        send: suspend (bound: PulseApi, owner: String, receipt: app.pulse.data.repository.Section8Intent) -> PulseResult<T>,
    ): Result<T> {
        if(binding==null||!signedGatewayCurrent(binding))return Result.failure(IllegalStateException("No current signed-in session"))
        val viewer = binding.account.owner
        val boundPayload = JsonObject(payload + ("_gateway" to JsonPrimitive(binding.account.gateway)))
        val receipt = database.withTransaction {
            requireSignedRoomRead(binding)
            val pending = if (kind == "block" || kind == "unblock") section8Journal.pending(viewer)
                .lastOrNull { it.targetId == targetId && it.kind in setOf("block", "unblock") }
                ?.takeIf { it.kind == kind && it.payload == boundPayload.toString() } else if (kind == "report") {
                    section8Journal.pending(viewer).lastOrNull {
                        it.kind == kind && it.targetId == targetId && it.payload == boundPayload.toString()
                    }
                } else null
            (pending ?: section8Journal.enqueue(viewer, kind, targetId, boundPayload))
                .also { requireSignedRoomRead(binding) }
        }
        val result = inSignedGateway(binding) { send(it, viewer, receipt) }
        requireSignedRoomRead(binding)
        return when (result) {
            is PulseResult.Success -> {
                database.withTransaction {
                    requireSignedRoomRead(binding)
                    section8Journal.confirm(viewer, receipt.clientId)
                    requireSignedRoomRead(binding)
                }
                Result.success(result.value)
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(result))
        }
    }

    // N10 home-page era

    override suspend fun createSelfChat(): Result<Conversation> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to open Note to Self."))
        val owner = binding.account.owner
        val epoch = binding.account.epoch
        val reply = inSignedGateway(binding) { it.createSelfChat(owner) }
        return try {
            val received = signedGatewayResult(reply).getOrThrow()
            check(signedGatewayCurrent(binding)) { "The original notebook gateway changed." }
            val conversation = cacheConversation(received, owner, epoch)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            check(signedGatewayCurrent(binding) && conversation.isSelf && conversation.memberIds == listOf(owner)) {
                "This notebook is not confirmed for the signed-in account."
            }
            Result.success(conversation)
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: Exception) {
            Result.failure(failure)
        }
    }

    private fun isoToEpochMs(iso: String?): Long? = iso?.takeIf { it.isNotBlank() }?.let {
        runCatching { java.time.Instant.parse(it).toEpochMilli() }.getOrNull()
    }

    private val storySnapshots = StorySnapshotCache(
        read = { key -> storyDao.get(key)?.let { PulseJson.decodeFromString(StoriesPageDto.serializer(), it.groupsJson) } },
        write = { key, page -> storyDao.upsert(StoryCacheEntity(key, PulseJson.encodeToString(StoriesPageDto.serializer(), page), System.currentTimeMillis())) },
        erase = { key -> storyDao.delete(key) },
    )

    private fun storySnapshotKey(owner: String, gateway: String): String {
        val scope = "${owner.length}:$owner$gateway"
        val digest = java.security.MessageDigest.getInstance("SHA-256").digest(scope.encodeToByteArray())
            .joinToString("") { "%02x".format(it.toInt() and 0xff) }
        return "stories:v2:$digest"
    }

    override suspend fun stories(): Result<List<StoryGroup>> = readStoriesPage(allowRetainedRail=true)
    override suspend fun liveUpdatesStories(): Result<List<StoryGroup>> = readStoriesPage(allowRetainedRail=false)
    private suspend fun readStoriesPage(allowRetainedRail:Boolean): Result<List<StoryGroup>> {
        val binding = captureSignedGateway() ?: return storyScopeUnavailable()
        val owner = binding.account.owner
        val ticket = storySnapshots.begin(storySnapshotKey(owner, binding.account.gateway))
        fun current() = signedGatewayCurrent(binding)
        if (!current()) throw kotlinx.coroutines.CancellationException("Story account changed")
        val result: Result<StoriesPageDto> = run {
            var cursor: String? = null
            val groups = LinkedHashMap<String, app.pulse.protocol.StoryGroupDto>()
            val seen = HashSet<String>()
            val cursors = HashSet<String>()
            repeat(STORY_FEED_PAGE_WALK_MAX) {
                if (!current()) throw kotlinx.coroutines.CancellationException("Story account changed")
                val page = when (val response = inSignedGateway(binding) { it.storiesPage(owner, STORY_FEED_PAGE_LIMIT, cursor) }) {
                    is PulseResult.Success -> response.value
                    is PulseResult.Failure -> return@run Result.failure(apiExceptionOf(response))
                }
                if (page.groups.any { group -> group.stories.any { !seen.add(it.id) } })
                    return@run Result.failure(IllegalStateException("Story feed repeated a story."))
                for (group in page.groups) {
                    val author = requireNotNull(group.user).id
                    val prior = groups[author]
                    groups[author] = if (prior == null) group else prior.copy(
                        stories = prior.stories + group.stories, allSeen = prior.allSeen && group.allSeen,
                    )
                }
                if (!page.hasMore) {
                    val merged = groups.values.sortedBy { if (it.mine) 0 else 1 }.map { group ->
                        group.copy(stories = group.stories.sortedWith(compareBy<app.pulse.protocol.StoryItemDto>(
                            { item -> item.createdAt?.let { runCatching { java.time.Instant.parse(it) }.getOrNull() } ?: java.time.Instant.EPOCH },
                            { item -> item.id },
                        )))
                    }
                    return@run Result.success(StoriesPageDto(groups = merged))
                }
                val next = page.nextCursor
                if (next.isNullOrEmpty() || !cursors.add(next))
                    return@run Result.failure(IllegalStateException("Story feed did not advance."))
                cursor = next
            }
            Result.failure(IllegalStateException("Story feed exceeded the safe refresh limit."))
        }
        if (!current()) throw kotlinx.coroutines.CancellationException("Story account changed")
        return try {
            val failure = result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException
            val page = when {
                result.isSuccess -> storySnapshots.accept(ticket, result.getOrThrow())
                failure?.kind in setOf("AUTH", "FORBIDDEN", "NOT_FOUND") -> {
                    try { storySnapshots.deny(ticket) }
                    catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                    catch (_: Exception) { /* In-memory denial still prevents cache reuse. */ }
                    return Result.failure(failure!!)
                }
                else -> {
                    // A retained rail can help while offline, but an incomplete
                    // walk is not a fresh snapshot and must not overwrite it.
                    if(allowRetainedRail) storySnapshots.cached(ticket) else null
                }
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!current()) throw kotlinx.coroutines.CancellationException("Story account changed")
            page?.let { Result.success(it.toDomainGroups(System.currentTimeMillis())) }
                ?: Result.failure(result.exceptionOrNull() ?: IllegalStateException("A newer story snapshot replaced this response"))
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: Exception) {
            Result.failure(failure)
        }
    }

    override suspend fun createStory(caption: String, background: String?, imagePath: String?): Result<StoryItem> = createStoryWithMusic(caption, background, imagePath, "none")

    private class SignedGatewayBinding(val account: app.pulse.domain.push.PushRegistrationScope, val credential: String)

    private fun signedGatewayCurrent(scope: SignedGatewayBinding): Boolean =
        pushRegistrationScope() == scope.account && sessionTokenStore.cached == scope.credential

    private fun requireSignedRoomRead(binding: SignedGatewayBinding) {
        if (!signedGatewayCurrent(binding)) {
            throw kotlinx.coroutines.CancellationException("Room response belongs to a retired gateway session")
        }
    }

    private fun <T> storyScopeUnavailable(): Result<T> =
        Result.failure(IllegalStateException("Reopen the composer on the original signed-in story gateway."))

    private suspend fun <T> inSignedGateway(scope: SignedGatewayBinding, request: suspend (PulseApi) -> PulseResult<T>): PulseResult<T> {
        val unavailable = PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, "The original signed-in gateway changed.")
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!signedGatewayCurrent(scope)) return unavailable
        val response = api.withBoundGateway(scope.account.gateway, scope.credential, { signedGatewayCurrent(scope) }, request)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        return if (signedGatewayCurrent(scope)) response else unavailable
    }

    private fun captureSignedGateway(): SignedGatewayBinding? {
        val account = pushRegistrationScope() ?: return null
        val credential = sessionTokenStore.cached?.takeIf { it.isNotBlank() } ?: return null
        return SignedGatewayBinding(account, credential).takeIf(::signedGatewayCurrent)
    }

    private val profileAudienceEpoch = kotlinx.coroutines.flow.MutableStateFlow(java.util.UUID.randomUUID())
    override fun profileAudienceFence() = profileAudienceEpoch.asStateFlow()
    private fun retireProfileAudience() { profileAudienceEpoch.value = java.util.UUID.randomUUID() }

    override fun boundProfileTree(
        subject: String, surfaceRevision: () -> java.util.UUID?,
    ): app.pulse.domain.repository.ProfileTreeAccess? {
        val binding = captureSignedGateway() ?: return null
        val revision = surfaceRevision() ?: return null
        val application = context.applicationContext as? android.app.Application ?: return null
        fun current() = goLiveMode && signedGatewayCurrent(binding) && foregroundProcess() && surfaceRevision() == revision
        return app.pulse.data.remote.NativeProfileTreeAccess.open(
            application, binding.account.gateway, binding.account.owner, subject, binding.credential, ::current,
        )
    }

    override fun boundStoryComposer(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val account = binding.account
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? =
                account.epoch.takeIf { signedGatewayCurrent(binding) }

            override fun boundStoryComposer(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }

            override suspend fun supportsVideoStories(): Boolean =
                when (val response = inSignedGateway(binding) { PulseResult.Success(it.supportsVideoStories()) }) {
                    is PulseResult.Success -> response.value
                    is PulseResult.Failure -> false
                }

            override suspend fun storyPublicationAudience(): Result<app.pulse.protocol.StoryAudienceReview?> =
                anuxevePreview(inSignedGateway(binding) { it.storyPublicationAudience(account.owner) })

            override suspend fun uploadStoryPhoto(dataUrl: String, clientKey: String): Result<String> =
                uploadBoundStoryPhoto(binding, dataUrl, clientKey)

            override suspend fun uploadStoryVideo(bytes: ByteArray, clientId: String): Result<String> =
                when (val response = inSignedGateway(binding) { it.uploadStoryVideo(account.owner, bytes, clientId) }) {
                    is PulseResult.Success -> Result.success(response.value)
                    is PulseResult.Failure -> Result.failure(
                        if (response.provesStoryUploadExpiry(account.owner, clientId, "video/mp4", bytes)) StoryUploadExpired()
                        else apiExceptionOf(response)
                    )
                }

            override suspend fun storyPresentationLease(storyId: String, authorId: String):
                Result<PulseRepository.SignedStoryPresentation> =
                signedGatewayResult(inSignedGateway(binding) { it.storyPresentationLease(account.owner, storyId, authorId) })

            override suspend fun downloadStoryPhoto(storyId: String, imagePath: String): Result<ByteArray> =
                when (val response = inSignedGateway(binding) { it.downloadStoryPhoto(storyId, imagePath) }) {
                    is PulseResult.Success -> Result.success(response.value)
                    is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
                }

            override suspend fun downloadStoryVideo(storyId: String, videoPath: String): Result<String> =
                downloadBoundStoryVideo(binding, storyId, videoPath)

            override suspend fun starlinkGraph(storyId: String, candidateCursor: String?): Result<app.pulse.protocol.StarlinkGraph?> =
                anuxevePreview(inSignedGateway(binding) { it.starlinkGraph(account.owner, storyId, candidateCursor) })

            override suspend fun openLinkedStory(rootId: String, targetId: String, authorId: String): Result<StoryItem> =
                openBoundLinkedStory(binding, rootId, targetId, authorId)

            override suspend fun crossStarlinkPage(story: String, author: String, after: String?):
                Result<app.pulse.protocol.CrossStarlinkPage?> =
                anuxevePreview(inSignedGateway(binding) { it.crossStarlinkPage(account.owner, story, author, after) })

            override suspend fun crossStarlinkChange(choice: app.pulse.protocol.CrossStarlinkChoice, stillVisible: () -> Boolean):
                Result<app.pulse.protocol.CrossStarlinkReceipt> =
                signedGatewayResult(inSignedGateway(binding) {
                    if (signedGatewayCurrent(binding) && stillVisible()) it.crossStarlinkChange(account.owner, choice)
                    else PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Story review changed.")
                })

            override suspend fun openCrossStarlink(pair: app.pulse.protocol.CrossStarlinkPair):
                Result<PulseRepository.SignedCrossStarlinkStory> =
                when (val response = inSignedGateway(binding) { it.openCrossStarlink(account.owner, pair) }) {
                    is PulseResult.Success -> runCatching {
                        val value = response.value
                        val item = checkNotNull(value.story.toStoryItem())
                        check(item.expiresAtEpochMs > System.currentTimeMillis())
                        PulseRepository.SignedCrossStarlinkStory(pair, value.viewerId, value.targetAuthor.name,
                            value.targetAuthor.color, item, value.validForMs)
                    }
                    is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
                }

            override suspend fun starlinkChange(storyId:String,targetId:String,linked:Boolean,expected:Boolean,reviewed:String?,stillVisible:()->Boolean):
                Result<app.pulse.protocol.StarlinkGraph> =
                when (val response = inSignedGateway(binding) { it.starlinkChange(account.owner,storyId,targetId,linked,expected,reviewed){signedGatewayCurrent(binding)&&stillVisible()} }) {
                    is PulseResult.Success -> Result.success(response.value)
                    is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
                }

            override suspend fun signedStoryViewers(storyId: String, cursor: String?): Result<PulseRepository.SignedStoryViewers> =
                readSignedStoryViewers(binding, storyId, cursor)

            override suspend fun deleteStory(storyId: String): Result<Unit> =
                deleteBoundStory(binding, storyId)

            override suspend fun markDisplayedStoryViewed(storyId: String, expiresAtEpochMs: Long, receiptPolicy: String): Result<Int> =
                markBoundStoryViewed(binding, storyId, expiresAtEpochMs, receiptPolicy)

            override suspend fun createStory(caption: String, background: String?, imagePath: String?): Result<StoryItem> =
                createStoryWithMusic(caption, background, imagePath, "none")

            override suspend fun createStoryWithMusic(caption: String, background: String?, imagePath: String?, music: String): Result<StoryItem> =
                publishStoryMedia(binding, caption, background, imagePath, music, null)

            override suspend fun createVideoStory(caption: String, videoPath: String): Result<StoryItem> =
                createVideoStoryWithStyle(caption, videoPath, "none", "none", "original")

            override suspend fun createVideoStoryWithStyle(caption: String, videoPath: String, music: String, sticker: String, filter: String): Result<StoryItem> =
                publishStoryMedia(binding, caption, null, null, music, videoPath, sticker, filter)

            override suspend fun publishStoryWithAudience(caption: String, background: String?, imagePath: String?, music: String,
                videoPath: String?, videoSticker: String, videoFilter: String,
                audience: app.pulse.protocol.StoryAudienceReview): Result<StoryItem> =
                publishStoryMedia(binding, caption, background, imagePath, music, videoPath, videoSticker, videoFilter, audience)
        }
    }

    override suspend fun supportsVideoStories(): Boolean = boundStoryComposer()?.supportsVideoStories() == true

    override suspend fun uploadStoryVideo(bytes: ByteArray, clientId: String): Result<String> =
        boundStoryComposer()?.uploadStoryVideo(bytes, clientId) ?: storyScopeUnavailable()

    override suspend fun downloadStoryPhoto(storyId: String, imagePath: String): Result<ByteArray> =
        boundStoryComposer()?.downloadStoryPhoto(storyId, imagePath) ?: storyScopeUnavailable()

    override suspend fun downloadStoryVideo(storyId: String, videoPath: String): Result<String> =
        boundStoryComposer()?.downloadStoryVideo(storyId, videoPath) ?: storyScopeUnavailable()

    private suspend fun downloadBoundStoryVideo(scope: SignedGatewayBinding, storyId: String, videoPath: String): Result<String> {
        var target: File? = null
        return try {
            withContext(Dispatchers.IO) {
                val bytes = when (val response = inSignedGateway(scope) { it.downloadStoryVideo(scope.account.owner, storyId, videoPath) }) {
                    is PulseResult.Success -> response.value
                    is PulseResult.Failure -> throw apiExceptionOf(response)
                }
                if (!signedGatewayCurrent(scope)) throw kotlinx.coroutines.CancellationException("Story playback scope changed")
                val file = File.createTempFile("story-video-", ".mp4", context.cacheDir)
                target = file
                file.writeBytes(bytes)
                if (!signedGatewayCurrent(scope)) throw kotlinx.coroutines.CancellationException("Story playback scope changed")
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                Result.success(file.absolutePath)
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            target?.delete()
            throw cancelled
        } catch (error: Exception) {
            target?.delete()
            Result.failure(error)
        }
    }

    override suspend fun createStoryWithMusic(caption: String, background: String?, imagePath: String?, music: String): Result<StoryItem> =
        boundStoryComposer()?.createStoryWithMusic(caption, background, imagePath, music) ?: storyScopeUnavailable()

    override suspend fun createVideoStory(caption: String, videoPath: String): Result<StoryItem> =
        createVideoStoryWithStyle(caption, videoPath, "none", "none", "original")

    override suspend fun createVideoStoryWithStyle(caption: String, videoPath: String, music: String, sticker: String, filter: String): Result<StoryItem> =
        boundStoryComposer()?.createVideoStoryWithStyle(caption, videoPath, music, sticker, filter) ?: storyScopeUnavailable()

    override suspend fun storyPublicationAudience(): Result<app.pulse.protocol.StoryAudienceReview?> =
        boundStoryComposer()?.storyPublicationAudience() ?: storyScopeUnavailable()

    override suspend fun publishStoryWithAudience(caption: String, background: String?, imagePath: String?, music: String,
        videoPath: String?, videoSticker: String, videoFilter: String,
        audience: app.pulse.protocol.StoryAudienceReview): Result<StoryItem> =
        boundStoryComposer()?.publishStoryWithAudience(caption, background, imagePath, music, videoPath, videoSticker, videoFilter, audience)
            ?: storyScopeUnavailable()

    private suspend fun publishStoryMedia(scope: SignedGatewayBinding, caption: String, background: String?, imagePath: String?, music: String,
        videoPath: String?, videoSticker: String = "none", videoFilter: String = "original",
        audience: app.pulse.protocol.StoryAudienceReview? = null): Result<StoryItem> {
        val owner = scope.account.owner
        if (audience != null && !audience.confirmed(owner)) return Result.failure(IllegalStateException("Review the story audience again."))
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!signedGatewayCurrent(scope)) return storyScopeUnavailable()
        // Section 9 item 1: the publication identity is journaled BEFORE the
        // wire; every retry (lost ACK, process death between acceptance and
        // the cache refresh - item 4) replays the SAME clientId and converges
        // the SAME server row. Refuse to post without that recovery identity.
        val intent = try {
            section8Journal.enqueueOrReuseStory(owner, kotlinx.serialization.json.buildJsonObject {
                put("_gateway", kotlinx.serialization.json.JsonPrimitive(scope.account.gateway))
                put("caption", kotlinx.serialization.json.JsonPrimitive(caption.trim()))
                if (background != null) put("background", kotlinx.serialization.json.JsonPrimitive(background))
                if (imagePath != null) put("imagePath", kotlinx.serialization.json.JsonPrimitive(imagePath))
                if (videoPath != null) put("videoPath", kotlinx.serialization.json.JsonPrimitive(videoPath))
                if (videoSticker != "none") put("videoSticker", kotlinx.serialization.json.JsonPrimitive(videoSticker))
                if (videoFilter != "original") put("videoFilter", kotlinx.serialization.json.JsonPrimitive(videoFilter))
                if (music != "none") put("music", kotlinx.serialization.json.JsonPrimitive(music))
                if (audience != null) put("audience",
                    app.pulse.protocol.PulseJson.encodeToJsonElement(app.pulse.protocol.StoryAudienceReview.serializer(), audience.copy(musicCatalogVersion=null,videoStickerPlacementVersion=null)))
            })
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (pending: StoryAudiencePending) {
            return Result.failure(IllegalStateException("The previous publication is still being confirmed. Wait before posting this draft again."))
        } catch (failure: Exception) {
            return Result.failure(IllegalStateException("Could not save this publication. Nothing was posted.", failure))
        }
        val response = inSignedGateway(scope) { client ->
            client.postStory(owner, caption, background, imagePath, intent.clientId, music, videoPath,
                videoSticker, videoFilter, audience)
        }
        if (!signedGatewayCurrent(scope)) return storyScopeUnavailable()
        return when (val r = response) {
            is PulseResult.Success -> {
                val dto = r.value.story
                val item = dto?.let { it.toStoryItem() }
                if (item == null) {
                    Result.failure(IllegalStateException("VALIDATION: story missing in 201 body"))
                } else {
                    section8Journal.confirm(owner, intent.clientId)
                    Result.success(item)
                }
            }
            is PulseResult.Failure -> {
                if (r.code == "story_upload_expired") {
                    if (r.provesStoryPublicationUploadExpiry(owner, intent.clientId, videoPath ?: imagePath)) {
                        section8Journal.confirm(owner, intent.clientId)
                        return Result.failure(StoryUploadExpired())
                    }
                    return Result.failure(IllegalStateException("The previous publication is still being confirmed."))
                }
                // Preserve legacy handling without authorizing replacement of the upload.
                if (r.kind in PERMANENT_SECTION8_FAILURES || r.status in setOf(409, 410)) {
                    section8Journal.confirm(owner, intent.clientId)
                }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }

    override suspend fun markStoryViewed(storyId: String): Result<Int> =
        Result.failure(IllegalStateException("The displayed Story expiry was not confirmed."))

    override suspend fun markDisplayedStoryViewed(storyId: String, expiresAtEpochMs: Long, receiptPolicy: String): Result<Int> =
        boundStoryComposer()?.markDisplayedStoryViewed(storyId, expiresAtEpochMs, receiptPolicy) ?: storyScopeUnavailable()

    private suspend fun markBoundStoryViewed(scope: SignedGatewayBinding, storyId: String, expiresAtEpochMs: Long,
        receiptPolicy: String): Result<Int> {
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!signedGatewayCurrent(scope)) return storyScopeUnavailable()
        val now = System.currentTimeMillis()
        if (expiresAtEpochMs <= now || expiresAtEpochMs - now > STORY_TTL_MS + 300_000L)
            return Result.failure(IllegalStateException("The displayed Story is not current."))
        val owner = scope.account.owner
        // Section 9 item 9: the view mark is journaled BEFORE the wire and the
        // row leaves ONLY on a confirmed ack (or a permanent refusal - the
        // story expired/vanished), so dismissal and process death replay the
        // same idempotent mark later instead of losing the seen-state.
        val intent = try {
            section8Journal.enqueueOrReuseStoryView(owner, storyId, kotlinx.serialization.json.buildJsonObject {
                put("_gateway", scope.account.gateway)
                put("expiresAtEpochMs", expiresAtEpochMs)
                put("receiptPolicy", receiptPolicy)
            })
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (error: Exception) { return Result.failure(IllegalStateException("Could not save the Story view receipt.", error)) }
        val receipt = inSignedGateway(scope) {
            if (expiresAtEpochMs <= System.currentTimeMillis()) {
                PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Story expired.")
            } else it.markStoryViewed(storyId, owner, receiptPolicy)
        }
        if (!signedGatewayCurrent(scope)) return storyScopeUnavailable()
        val result = when (receipt) {
            is PulseResult.Success -> Result.success(receipt.value.viewCount)
            is PulseResult.Failure -> Result.failure(apiExceptionOf(receipt))
        }
        if (result.isSuccess || expiresAtEpochMs <= System.currentTimeMillis()) {
            section8Journal.confirm(owner, intent.clientId)
        } else {
            val kind = (result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException)?.kind
            if (kind in setOf("NOT_FOUND", "FORBIDDEN")) section8Journal.confirm(owner, intent.clientId)
        }
        if (!signedGatewayCurrent(scope)) return storyScopeUnavailable()
        result.getOrNull()?.let { count ->
            try { storySnapshots.viewed(storySnapshotKey(owner, scope.account.gateway), storyId, count) } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (_: Exception) {
                android.util.Log.w("PulseStories", "Confirmed view could not be persisted in the story cache")
            }
        }
        return result
    }

    private suspend fun readSignedStoryViewers(binding: SignedGatewayBinding, storyId: String, cursor: String?):
        Result<PulseRepository.SignedStoryViewers> =
        signedGatewayResult(inSignedGateway(binding) {
            it.storyViewersPage(storyId, binding.account.owner, STORY_VIEWERS_PAGE_LIMIT, cursor)
        }).mapCatching { dto ->
            PulseRepository.SignedStoryViewers(
                app.pulse.domain.model.FeedPage(dto.viewers.map { StoryViewer(it.userId, it.name, it.username, it.color, it.viewedAt) },
                    dto.nextCursor.takeIf { dto.hasMore }, dto.hasMore),
                requireNotNull(dto.scope?.validForMs),
            )
        }

    override suspend fun signedStoryViewers(storyId: String, cursor: String?): Result<PulseRepository.SignedStoryViewers> {
        val binding = captureSignedGateway() ?: return storyScopeUnavailable()
        return readSignedStoryViewers(binding, storyId, cursor)
    }

    override suspend fun storyViewerWindow(storyId: String, cursor: String?): Result<app.pulse.domain.model.FeedPage<StoryViewer>> =
        signedStoryViewers(storyId, cursor).map { it.page }

    override suspend fun storyViewers(storyId: String): Result<List<StoryViewer>> {
        val binding = captureSignedGateway() ?: return storyScopeUnavailable()
        var cursor: String? = null
        val viewers = mutableListOf<StoryViewer>()
        val seen = HashSet<String>()
        val cursors = HashSet<String>()
        var expires = Long.MAX_VALUE
        repeat(STORY_VIEWERS_WALK_MAX) {
            val started = android.os.SystemClock.elapsedRealtime()
            val result = readSignedStoryViewers(binding, storyId, cursor)
            val receipt = result.getOrNull() ?: return Result.failure(result.exceptionOrNull() ?: IllegalStateException("Viewers could not be confirmed."))
            expires = minOf(expires, started + receipt.validForMs)
            if (expires <= android.os.SystemClock.elapsedRealtime())
                return Result.failure(IllegalStateException("Viewer access expired during refresh."))
            val page = receipt.page
            if (page.items.any { !seen.add(it.userId) }) return Result.failure(IllegalStateException("Viewers page repeated a viewer."))
            viewers += page.items
            if (!page.hasMore) return Result.success(viewers)
            val next = page.nextCursor
            if (next.isNullOrBlank() || !cursors.add(next)) return Result.failure(IllegalStateException("Viewers page did not advance."))
            cursor = next
        }
        return Result.failure(IllegalStateException("Viewers exceeded the safe refresh limit."))
    }

    private suspend fun purgeStorySnapshot(owner: String, gateway: String, storyId: String): Boolean = try {
        storySnapshots.remove(storySnapshotKey(owner, gateway), storyId)
        true
    } catch (cancelled: kotlinx.coroutines.CancellationException) {
        throw cancelled
    } catch (_: Exception) {
        android.util.Log.w("PulseStories", "Confirmed deletion could not be persisted in the story cache")
        false
    }

    override suspend fun deleteStory(storyId: String): Result<Unit> =
        boundStoryComposer()?.deleteStory(storyId) ?: storyScopeUnavailable()

    private suspend fun deleteBoundStory(binding: SignedGatewayBinding, storyId: String): Result<Unit> {
        if (!signedGatewayCurrent(binding)) return storyScopeUnavailable()
        val scope = binding.account
        val owner = scope.owner
        val intent = try {
            section8Journal.enqueue(owner, "story-delete", storyId, kotlinx.serialization.json.buildJsonObject {
                put("_gateway", kotlinx.serialization.json.JsonPrimitive(scope.gateway))
            })
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: Exception) {
            return Result.failure(IllegalStateException("Could not save the deletion request. Nothing was sent.", failure))
        }
        val receipt = inSignedGateway(binding) { it.deleteStory(storyId, owner) }
        if (!signedGatewayCurrent(binding)) return storyScopeUnavailable()
        if (receipt is PulseResult.Success) {
            if (purgeStorySnapshot(owner, scope.gateway, storyId) && signedGatewayCurrent(binding)) {
                section8Journal.confirm(owner, intent.clientId)
            }
            return if (signedGatewayCurrent(binding)) Result.success(Unit) else storyScopeUnavailable()
        }
        val failure = receipt as PulseResult.Failure
        return Result.failure(apiExceptionOf(failure))
    }

    /** Wire DTO → domain story (NO expiry filtering here - filter lives in [toDomainGroups]/the machine). */
    private fun StoryItemDto.toStoryItem(): StoryItem? {
        if (id.isBlank()) return null
        val created = isoToEpochMs(createdAt) ?: 0L
        return StoryItem(
            id = id,
            kind = if (kind == "video" && videoPath == "/api/v2/stories/$id/media") "video" else if (imagePath != null) "image" else "text",
            imagePath = imagePath,
            caption = caption,
            background = if (imagePath != null) "emerald" else background.ifBlank { "emerald" },
            createdAtEpochMs = created,
            expiresAtEpochMs = isoToEpochMs(expiresAt) ?: (created + STORY_TTL_MS),
            viewCount = viewCount,
            viewedByMe = viewedByMe,
            createdAtIso = createdAt,
            expiresAtIso = expiresAt,
            music = app.pulse.protocol.StorySoundtrackCatalog.playable(music),
            videoPath = videoPath?.takeIf { it == "/api/v2/stories/$id/media" && kind == "video" },
            videoSticker = videoSticker?.takeIf { kind == "video" && it in setOf("star", "heart", "moon") }
                ?.let { app.pulse.protocol.StoryVideoSticker.style(it, videoStickerAnchor) },
            videoFilter = videoFilter?.takeIf { kind == "video" && it in setOf("warm", "cool", "mono") },
        )
    }

    /**
     * DTO page → domain groups. WEB DEFECT D2 (client-side expiry): stories
     * with expiresAt <= now are dropped HERE, offline, before any grouping -
     * no network probes. `allSeen` is recomputed over the survivors so a
     * group whose only unseen story expired reads as seen. Group order is
     * kept AS RETURNED BY THE SERVER (mine first, others by newest story).
     */
    private fun StoriesPageDto.toDomainGroups(nowMs: Long): List<StoryGroup> = groups.mapNotNull { g ->
        val user = g.user ?: return@mapNotNull null
        val stories = g.stories.mapNotNull { it.toStoryItem() }.filter { it.expiresAtEpochMs > nowMs }
        if (stories.isEmpty()) return@mapNotNull null
        StoryGroup(
            user = StoryUser(id = user.id, name = user.name, username = user.username, color = user.color),
            mine = g.mine,
            allSeen = stories.all { it.viewedByMe },
            stories = stories,
        )
    }

    override fun boundFolders(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }

            override suspend fun folders(): Result<List<FolderSummary>> =
                signedGatewayResult(inSignedGateway(binding) { it.folders(owner) }).map { page ->
                    page.folders.map { it.toFolderSummary(page.rev) }
                }

            override suspend fun createFolder(name: String, emoji: String): Result<FolderSummary> =
                createScopedFolder(binding, name, emoji)

            override suspend fun updateReviewedFolder(folder: FolderSummary, name: String?, emoji: String?, position: Int?): Result<Unit> =
                signedGatewayResult(inSignedGateway(binding) {
                    it.patchFolder(folder.id, name, emoji, position, owner, folder.revision, folder.listRevision)
                }).map { Unit }

            override suspend fun deleteReviewedFolder(folder: FolderSummary): Result<Unit> =
                signedGatewayResult(inSignedGateway(binding) {
                    it.deleteFolder(folder.id, owner, folder.revision)
                }).map { Unit }

            override suspend fun saveReviewedFolderMembership(folder: FolderSummary, conversationIds: List<String>): Result<Unit> =
                signedGatewayResult(inSignedGateway(binding) {
                    it.setFolderConversations(folder.id, conversationIds, owner, folder.revision, folder.conversationIds)
                }).map { Unit }
        }
    }

    override suspend fun folders(): Result<List<FolderSummary>> =
        boundFolders()?.folders() ?: Result.failure(IllegalStateException("Reopen folders."))

    override fun boundMentions(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            private val nativeFeed = java.util.concurrent.atomic.AtomicReference<Boolean?>(null)

            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundMentions(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }

            override suspend fun verifyMention(room: String, message: String): Result<Boolean> =
                when (nativeFeed.get()) {
                    true -> signedGatewayResult(inSignedGateway(binding) { it.verifyMention(owner, room, message) })
                    false -> signedGatewayResult(inSignedGateway(binding) {
                        it.messageWindow(room, message, null, null, null, expectedOwner = owner)
                    }).map { page -> page.messages.any { row ->
                        row.id == message && row.conversationId == room && row.deletedAt == null &&
                            row.viewOnce != true &&
                            (row.expiresAt == null || app.pulse.domain.sync.messageExpiryEpochMs(row.expiresAt)
                                ?.let { it > System.currentTimeMillis() } == true)
                    } }
                    null -> Result.failure(IllegalStateException("Review the current Mentions feed before opening a message."))
                }

            override suspend fun mentions(): Result<List<MentionItem>> = mentionsPage(null).map { it.items }

            override suspend fun mentionsPage(cursor: String?): Result<app.pulse.domain.model.FeedPage<MentionItem>> =
                signedGatewayResult(inSignedGateway(binding) { it.mentions(owner, cursor) }).mapCatching { page ->
                    val hasMore = validateFeedPage(page.feedPageVersion, page.hasMore, page.nextCursor, cursor)
                    require(page.items.size <= 50 && page.items.map { it.messageId }.toSet().size == page.items.size &&
                        page.items.all { it.messageId.isNotBlank() && it.conversationId.isNotBlank() }) {
                        "Invalid mention page size or duplicate identities."
                    }
                    nativeFeed.set(page.nativeMentions == true)
                    app.pulse.domain.model.FeedPage(page.items.map { m ->
                        MentionItem(m.messageId, m.conversationId, m.conversationName, m.author?.name.orEmpty(), m.snippet, m.createdAt, m.expiresAt)
                    }.filter { it.isVisible() }, page.nextCursor, hasMore)
                }
        }
    }

    override suspend fun mentions(): Result<List<MentionItem>> = mentionsPage(null).map { it.items }

    @OptIn(kotlinx.coroutines.ExperimentalCoroutinesApi::class)
    override fun observeMentionBadge(): Flow<Int?> = app.pulse.domain.sync.mentionBadgeFlow(
        changes = kotlinx.coroutines.flow.merge(
            events().filter { it is PulseEvent.MessageReceived || it is PulseEvent.MessageUpdated || it is PulseEvent.MessageDeleted || it is PulseEvent.PrivateFeedsChanged }.map { Unit },
            observeConversations().map { rows -> rows.map { it.id }.toSet() }.distinctUntilChanged().map { Unit },
            observeConnected().distinctUntilChanged().map { Unit },
        ), fetch = { cursor -> mentionsPage(cursor).getOrThrow() },
    )

    override suspend fun mentionsPage(cursor: String?): Result<app.pulse.domain.model.FeedPage<MentionItem>> =
        boundMentions()?.mentionsPage(cursor) ?: Result.failure(IllegalStateException("Reopen Mentions on the original signed-in gateway."))

    override suspend fun searchMessages(query: String): Result<List<MessageHit>> = searchMessagePage(query, null).map { it.items }

    private fun validateFeedPage(version: Int?, more: Boolean?, next: String?, cursor: String?): Boolean {
        check(version == 1 && more != null && more == (next != null) && (next == null || (next.isNotBlank() && next.length <= 2048 && next != cursor))) {
            "Feed pagination was not confirmed. Update the gateway or retry from the newest page."
        }
        return checkNotNull(more)
    }

    override suspend fun searchMessagePage(query: String, cursor: String?): Result<app.pulse.domain.model.FeedPage<MessageHit>> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to search messages"))
        return searchBoundMessages(query, cursor, binding)
    }

    private suspend fun searchBoundMessages(query: String, cursor: String?, binding: SignedGatewayBinding,
        room: String? = null, topic: String? = null): Result<app.pulse.domain.model.FeedPage<MessageHit>> {
        if (query.trim().length > 64) return Result.failure(IllegalArgumentException("Search text must be 64 UTF-16 units or fewer."))
        val response = inSignedGateway(binding) { it.search(binding.account.owner, query, cursor, room, topic) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(response).mapCatching { page ->
            val hasMore = validateFeedPage(page.feedPageVersion, page.hasMore, page.nextCursor, cursor)
            require(page.messages.size <= 30 && page.messages.map { it.id }.toSet().size == page.messages.size && page.messages.all { it.id.isNotBlank() && it.conversationId.isNotBlank() }) { "Invalid search page size or duplicate identities" }
            if (room != null) {
                require(page.messages.all { hit ->
                    hit.conversationId == room && (topic == null || hit.topicId == topic) &&
                        !hit.id.startsWith("local_") && !hit.viewOnce && hit.deletedAt == null &&
                        hit.imagePath == null && hit.audioPath == null && hit.filePath == null && hit.payload == null &&
                        runCatching { java.time.Instant.parse(hit.createdAt) }.isSuccess
                }) { "Search returned an unrelated or invalid room result." }
                val positions = page.messages.map { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) }
                require(positions.zipWithNext().all { (earlier, later) -> later.precedes(earlier) }) { "Invalid room search order." }
            }
            // Older gateways can still return covered results. Hiding just
            // the snippet would let a guessed query prove what the body says.
            val items = page.messages.filterNot { hit ->
                app.pulse.protocol.PulseWave7Logic.interactionPreview(hit.kind, hit.payload) != null
            }.map { hit ->
                MessageHit(
                    id = hit.id,
                    conversationId = hit.conversationId,
                    conversationName = hit.conversationName ?: "Chat",
                    isGroup = hit.isGroup,
                    senderName = if (hit.anon) hit.anonAlias ?: "Anonymous" else hit.sender?.name ?: "",
                    senderColor = if (hit.anon) null else hit.sender?.color,
                    content = hit.content,
                    createdAt = hit.createdAt,
                    deleted = hit.deletedAt != null,
                    imageOnly = hit.imagePath != null && hit.content.isBlank(),
                    isFile = hit.filePath != null,
                    fileName = hit.fileName,
                    expiresAtEpochMs = messageExpiryEpochMs(hit.expiresAt),
                    viewOnce = hit.viewOnce,
                    topicId = hit.topicId,
                    threadRootId = hit.parentId,
                )
            }
            app.pulse.domain.model.FeedPage(items, page.nextCursor, hasMore)
        }
    }

    private suspend fun acceptsSearchHit(hit: MessageHit, watermark: Long): Boolean {
        if ((messageEventRevisions[hit.id] ?: 0L) > watermark) return false
        val root = hit.threadRootId ?: return true
        if ((messageEventRevisions[root] ?: 0L) > watermark || threadIsDenied(root)) return false
        val known = messageDao.byId(root)?.toDomain() ?: return true
        return app.pulse.domain.sync.threadRootAvailable(known, hit.conversationId, root)
    }

    override fun observeMessageSearch(query: String): Flow<Result<List<MessageHit>>> = kotlinx.coroutines.flow.flow {
        val binding = captureSignedGateway()
        if (binding == null) { emit(Result.failure(IllegalStateException("Sign in to search messages"))); return@flow }
        val watermark = messageEventClock.get()
        val result = searchBoundMessages(query, null, binding).map { it.items }
        val hits = result.getOrElse { emit(Result.failure(it)); return@flow }
        emitAll(kotlinx.coroutines.flow.combine(messageCacheChanges, sessionTokenStore.invalidated, deniedThreads) { _, _, _ ->
            messageCacheMutex.withLock {
                // A selected result is a snapshot, not authorization to retain
                // a body after a known edit/delete. Re-query to discover new matches.
                if (!signedGatewayCurrent(binding)) emptyList() else hits.filter { acceptsSearchHit(it, watermark) }
            }
        }.withSearchHitExpiry().map { Result.success(it) })
    }

    override fun observeSearchPage(query: String, cursor: String?): Flow<Result<app.pulse.domain.model.FeedPage<MessageHit>>> = kotlinx.coroutines.flow.flow {
        val binding = captureSignedGateway()
        if (binding == null) { emit(Result.failure(IllegalStateException("Sign in to search messages"))); return@flow }
        emitAll(observeBoundSearchPage(query, cursor, binding))
    }

    private fun observeBoundSearchPage(query: String, cursor: String?, binding: SignedGatewayBinding,
        room: String? = null, topic: String? = null): Flow<Result<app.pulse.domain.model.FeedPage<MessageHit>>> = kotlinx.coroutines.flow.flow {
        if (!signedGatewayCurrent(binding) || (room != null && dmRetired(room))) {
            val error = if (room != null) PulseApiException("FORBIDDEN", "This room search no longer has access.", 403)
                else IllegalStateException("Reopen search from the original signed-in account.")
            emit(Result.failure(error))
            return@flow
        }
        val watermark = messageEventClock.get()
        val result = searchBoundMessages(query, cursor, binding, room, topic)
        val page = result.getOrElse { emit(Result.failure(it)); return@flow }
        val roomAccess = if (room == null) kotlinx.coroutines.flow.flowOf(true) else kotlinx.coroutines.flow.flow {
            // A notification can open a newly authorized room before the
            // first inbox projection. Absence only revokes a previously seen
            // room here; the initial search itself required server access.
            var wasPresent = false
            conversationDao.observeAll().collect { rows ->
                val present = rows.any { it.id == room }
                if (present) wasPresent = true
                emit(present || !wasPresent)
            }
        }.distinctUntilChanged()
        try {
            emitAll(kotlinx.coroutines.flow.combine(messageCacheChanges, sessionTokenStore.invalidated, roomAccess, deniedThreads) { _, _, roomVisible, _ ->
                messageCacheMutex.withLock {
                    if (room != null && (!roomVisible || !signedGatewayCurrent(binding) || dmRetired(room))) {
                        throw PulseApiException("FORBIDDEN", "This room search no longer has access.", 403)
                    }
                    // A result is not authorization to retain a known edited or deleted body.
                    if (!signedGatewayCurrent(binding)) emptyList()
                    else page.items.filter { acceptsSearchHit(it, watermark) }
                }
            }.withSearchHitExpiry().map {
                if (room != null && (!signedGatewayCurrent(binding) || dmRetired(room)))
                    Result.failure(IllegalStateException("This room search no longer has access."))
                else Result.success(if (signedGatewayCurrent(binding)) page.copy(items = it)
                    else page.copy(items = emptyList(), nextCursor = null, hasMore = false))
            })
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: PulseApiException) {
            if (room == null || failure.status != 403) throw failure
            emit(Result.failure(failure))
        }
    }

    private val historyActions = java.util.concurrent.ConcurrentHashMap.newKeySet<String>()

    override suspend fun fullHistory(conversationId: String): Result<List<Message>> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        return fullBoundHistory(conversationId, binding)
    }

    private suspend fun fullBoundHistory(conversationId: String, binding: SignedGatewayBinding): Result<List<Message>> =
        withContext(Dispatchers.IO) {
            try {
                val rows = app.pulse.data.remote.CompleteHistory.load(conversationId) { cursor ->
                    requireSignedRoomRead(binding)
                    val response = inSignedGateway(binding) { bound ->
                        bound.messages(conversationId, limit = 200,
                            syncFrom = if (cursor == null) app.pulse.data.remote.CompleteHistory.START else null,
                            syncCursor = cursor, expectedOwner = binding.account.owner)
                    }
                    requireSignedRoomRead(binding)
                    when (response) {
                        is PulseResult.Success -> response.value
                        is PulseResult.Failure -> throw apiExceptionOf(response)
                    }
                }
                requireSignedRoomRead(binding)
                Result.success(rows.map { it.toDomain() })
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }
        }

    override suspend fun deleteMessage(messageId: String): Result<Unit> =
        mutateOwnedMessage(messageId, app.pulse.domain.sync.MessageMutationKind.DELETE).map { Unit }

    override suspend fun deleteMessageForPresentation(messageId:String,roomId:String,topicId:String?):Result<Boolean> {
        var newlyConfirmed=false
        return mutateOwnedMessage(messageId,app.pulse.domain.sync.MessageMutationKind.DELETE,
            presentationScope=roomId to topicId,onFreshDeletion={newlyConfirmed=true}).map{newlyConfirmed}
    }

    override fun boundChatExports(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override val viewerId: String get() = binding.account.owner
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundChatExports(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun exportChat(conversationId: String): Result<String> = exportBoundChat(conversationId, binding)
        }
    }

    override suspend fun exportChat(conversationId: String): Result<String> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in export session"))
        return exportBoundChat(conversationId, binding)
    }

    private suspend fun exportBoundChat(conversationId: String, binding: SignedGatewayBinding): Result<String> = withContext(Dispatchers.IO) {
        requireSignedRoomRead(binding)
        if (!historyActions.add(conversationId)) return@withContext Result.failure(IllegalStateException("An export or clear is already running for this chat."))
        var output: File? = null
        try {
            kotlin.coroutines.coroutineContext.ensureActive()
            val dir = File(context.cacheDir, "exports").apply { mkdirs() }
            val fileName = "pulse-${java.util.UUID.randomUUID()}.txt"
            val file = File(dir, fileName)
            output = file
            file.bufferedWriter().use { writer ->
                writer.appendLine("Pulse - exported chat")
                writer.appendLine("Conversation: $conversationId")
                writer.appendLine("Exported: ${java.time.LocalDateTime.now()}")
                writer.appendLine("Attachments, view-once messages, and protected text are not included.")
                writer.appendLine()
                var exported = 0L
                app.pulse.data.remote.CompleteHistory.stream(conversationId, fetch = { cursor ->
                    requireSignedRoomRead(binding)
                    val response = inSignedGateway(binding) { it.exportPage(conversationId, cursor, binding.account.owner) }
                    requireSignedRoomRead(binding)
                    when (response) {
                        is PulseResult.Success -> response.value
                        is PulseResult.Failure -> throw apiExceptionOf(response)
                    }
                }) { rows ->
                    for (row in rows) {
                        kotlin.coroutines.coroutineContext.ensureActive()
                        requireSignedRoomRead(binding)
                        val m = row.toDomain()
                        if (m.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true) continue
                        val body = when { m.isDeleted -> "(message deleted)"; m.viewOnce -> "(view-once message)"; else -> m.body }
                        val name = if (m.anon) m.anonAlias ?: "Anonymous" else m.authorName
                        writer.appendLine("[${PulseTime.clock(m.createdAt)}] $name: $body")
                        exported++
                    }
                    writer.flush()
                }
                writer.appendLine()
                writer.appendLine("Messages exported: $exported")
            }
            requireSignedRoomRead(binding)
            kotlin.coroutines.coroutineContext.ensureActive()
            Result.success(fileName)
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            output?.delete(); throw cancelled
        } catch (error: Exception) { output?.delete(); Result.failure(error) } finally { historyActions.remove(conversationId) }
    }

    override suspend fun clearMyMessages(conversationId:String):Result<Int> =
        clearMyMessagesWithOutcome(conversationId).map{it.confirmed}

    override suspend fun clearMyMessagesWithOutcome(conversationId: String): Result<ClearOwnMessagesOutcome> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        val owner = binding.account.owner
        val go = goLiveMode
        if (!historyActions.add(conversationId)) return Result.failure(IllegalStateException("An export or clear is already running for this chat."))
        var counts=ClearOwnMessagesOutcome()
        suspend fun requireClearScope(){
            requireSignedRoomRead(binding)
            if (goLiveMode != go) throw kotlinx.coroutines.CancellationException("Message gateway changed")
        }
        try {
            kotlin.coroutines.coroutineContext.ensureActive()
            val history = fullBoundHistory(conversationId, binding).getOrThrow()
            requireClearScope()
            check(history.all{it.conversationId==conversationId && it.id.isNotBlank() &&
                !it.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)}){"Chat history didn’t match this conversation."}
            val mine = history.filter { it.authorId == owner && !it.isDeleted }
            for (message in mine) {
                kotlin.coroutines.coroutineContext.ensureActive()
                requireClearScope()
                val response = inSignedGateway(binding) { it.deleteMessageWithReceipt(message.id, owner, conversationId) }
                requireClearScope()
                when (response) {
                    is PulseResult.Success -> {
                        val tombstone = response.value.message.toDomain()
                        check(tombstone.id == message.id && tombstone.conversationId == conversationId &&
                            tombstone.authorId == owner && tombstone.isDeleted) { "Message deletion was not confirmed." }
                        val proof = response.value.receipt
                        if (go || proof != null) check(proof?.matches(owner, conversationId, message.id,
                            tombstone.topicId, tombstone.deletedAt) == true) { "Message deletion receipt did not match." }
                        messageCacheMutex.withLock {
                            database.withTransaction {
                                requireClearScope()
                                messageEventRevisions[message.id] = messageEventClock.incrementAndGet()
                                messageDao.upsertAll(listOf(MessageEntity.from(tombstone, reactionsJsonOf(tombstone))))
                                requireClearScope()
                            }
                            messageCacheChanges.value = messageEventClock.get()
                        }
                        counts=if(proof?.applied == false) counts.copy(alreadyDeleted=counts.alreadyDeleted+1)
                        else counts.copy(confirmed=counts.confirmed+1)
                    }
                    is PulseResult.Failure -> when(response.confirmedDeleteItemRefusal(owner,conversationId,message.id)){
                        "window_closed" -> counts=counts.copy(outsideWindow=counts.outsideWindow+1)
                        "expired" -> counts=counts.copy(expired=counts.expired+1)
                        else -> throw apiExceptionOf(response)
                    }
                }
            }
            requireClearScope()
            return Result.success(counts)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
            val partial=if(counts==ClearOwnMessagesOutcome())"" else counts.summary()+" "
            return Result.failure(IllegalStateException(partial+(error.message ?: "Remaining deletions were not confirmed."),error))
        } finally {
            historyActions.remove(conversationId)
            if (signedGatewayCurrent(binding)) scheduleConversationsRefresh()
        }
    }

    private fun <T> PulseResult<T>.toResult(): Result<T> = when (this) {
        is PulseResult.Success -> Result.success(value)
        is PulseResult.Failure -> Result.failure(IllegalStateException("${kind.name}: $message"))
    }

    private fun reactionsJsonOf(m: Message): String? = if (m.reactions.isEmpty()) null else PulseJson.encodeToString(
        kotlinx.serialization.builtins.ListSerializer(app.pulse.protocol.ReactionDto.serializer()),
        m.reactions.map { app.pulse.protocol.ReactionDto(emoji = it.emoji, userId = it.userId) },
    )

    /** One-row cache write shared by every Wave-2 read-modify-write path. */
    private suspend fun upsertMessage(m: Message) = messageCacheMutex.withLock {
        messageEventRevisions[m.id] = messageEventClock.incrementAndGet()
        val accepted = app.pulse.domain.sync.retainAcknowledgedReadState(messageDao.byId(m.id)?.toDomain(), m)
        messageDao.upsertAll(listOf(MessageEntity.from(accepted, reactionsJsonOf(accepted))))
        messageCacheChanges.value = messageEventClock.get()
        checkNotNull(messageDao.byId(m.id)).toDomain()
    }

    // Wave 2 messaging depth (spec §0/§1 - routes verified live)

    override suspend fun transcribeMessage(messageId: String): Result<TranscribeOutcome> =
        when (val r = api.transcribe(messageId, viewerId ?: "")) {
            is PulseResult.Success -> {
                val outcome = TranscribeOutcome(
                    transcript = r.value.transcript,
                    transcribedAt = PulseTime.epochMs(r.value.transcribedAt).takeIf { it > 0L },
                    cached = r.value.cached,
                )
                // Targeted patch - never rewrites the row's other columns;
                // Room's messages Flow re-emits the updated row.
                messageDao.updateTranscription(
                    id = messageId,
                    transcript = outcome.transcript,
                    transcribedAt = r.value.transcribedAt,
                )
                Result.success(outcome)
            }
            is PulseResult.Failure -> Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
        }

    // R1-W2F - F-MD-06 translation

    /**
     * POST /api/messages/{id}/translate - server-side LLM, persisted per
     * language; the fresh row's `translations[0].text` is what renders.
     * Failures carry the server's honest copy (403 non-participant, 400
     * deleted/empty, 502 service down) through [apiExceptionOf].
     */
    override suspend fun translateMessage(messageId: String): Result<String> =
        when (val r = api.translate(messageId, viewerId ?: "")) {
            is PulseResult.Success -> Result.success(r.value)
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }

    private val viewOnceActions = java.util.concurrent.ConcurrentHashMap.newKeySet<String>()

    override suspend fun markMessageViewed(messageId: String) {
        // Bookkeeping without a currently reviewed presentation must not spend a grant.
    }

    override suspend fun consumeViewOnce(messageId: String): Result<Message> =
        Result.failure(IllegalStateException("Reopen the original photo before continuing."))

    override suspend fun openReviewedViewOnce(message: Message, isPresented: () -> Boolean):
        Result<app.pulse.domain.repository.ViewedOncePhoto> {
        val scope = captureSignedGateway()
            ?: return Result.failure(IllegalStateException("Sign in to open this photo."))
        val owner = scope.account.owner
        val room = message.conversationId
        val id = message.id
        val marker = "/api/messages/$id/view-once"
        if (!isPresented() || message.imagePath != marker || !app.pulse.domain.sync.canRequestViewOnce(message, owner))
            return Result.failure(IllegalStateException("This photo is unavailable."))
        if (!viewOnceActions.add(id)) return Result.failure(IllegalStateException("This photo is already opening."))
        suspend fun rootLive(): Boolean {
            val parent = message.threadRootId ?: return true
            return !threadIsDenied(parent) && app.pulse.domain.sync.threadRootAvailable(
                messageDao.byId(parent)?.toDomain(), room, parent)
        }
        try {
            requireSignedRoomRead(scope)
            val current = messageDao.byId(id)?.toDomain()
            check(current != null && current.conversationId == room && current.authorId == message.authorId &&
                current.threadRootId == message.threadRootId && current.imagePath == marker &&
                app.pulse.domain.sync.canRequestViewOnce(current, owner) && rootLive()) { "This photo is unavailable." }
            val receipt = signedGatewayResult(inSignedGateway(scope) {
                if (!isPresented()) throw kotlinx.coroutines.CancellationException("Photo presentation ended")
                it.claimReviewedViewOnce(owner, room, id, message.threadRootId, message.authorId)
            }).getOrThrow()
            requireSignedRoomRead(scope)
            val returned = receipt.message.toDomain()
            val retained = messageCacheMutex.withLock {
                database.withTransaction {
                    requireSignedRoomRead(scope)
                    val existing = messageDao.byId(id)?.toDomain()
                    check(existing != null && !existing.isDeleted && existing.conversationId == room &&
                        existing.threadRootId == message.threadRootId) { "This photo is unavailable." }
                    check(existing.imagePath == marker && existing.viewOnce && existing.authorId == message.authorId) {
                        "This photo is unavailable."
                    }
                    // The grant acknowledges consumption, not other message fields.
                    val kept = existing.copy(viewedAt = existing.viewedAt ?: returned.viewedAt)
                    messageDao.upsertAll(listOf(MessageEntity.from(kept, reactionsJsonOf(kept))))
                    requireSignedRoomRead(scope)
                    kept
                }.also {
                    messageEventRevisions[id] = messageEventClock.incrementAndGet()
                    messageCacheChanges.value = messageEventClock.get()
                }
            }
            val grant = requireNotNull(receipt.grantToken) { "One-time access wasn't granted." }
            check(rootLive() && app.pulse.domain.sync.acceptsViewOnceGrant(receipt.consumed, message, retained, owner) &&
                (receipt.message.viewedBy as? kotlinx.serialization.json.JsonPrimitive)?.content == owner) { "One-time access wasn't granted." }
            val bytes = signedGatewayResult(inSignedGateway(scope) {
                if (!isPresented()) throw kotlinx.coroutines.CancellationException("Photo presentation ended")
                it.downloadReviewedViewOnce(room, id, message.threadRootId, grant)
            }).getOrThrow()
            requireSignedRoomRead(scope)
            val latest = messageDao.byId(id)?.toDomain()
            check(rootLive() && latest != null && !latest.isDeleted && latest.viewedAt != null &&
                latest.imagePath == marker && latest.conversationId == room) { "This photo is unavailable." }
            if (!isPresented()) throw kotlinx.coroutines.CancellationException("Photo presentation ended")
            return Result.success(app.pulse.domain.repository.ViewedOncePhoto(retained, bytes) {
                signedGatewayCurrent(scope) && isPresented()
            })
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (failure: Exception) { return Result.failure(failure) }
        finally { viewOnceActions.remove(id) }
    }

    override suspend fun createPoll(conversationId: String, question: String, options: List<String>): Result<Message> =
        queuePoll(conversationId, null, question, options)

    override suspend fun createThreadPoll(conversationId: String, rootId: String, question: String, options: List<String>): Result<Message> =
        boundPolls()?.createThreadPoll(conversationId, rootId, question, options)
            ?: Result.failure(IllegalStateException("Reopen the thread before posting a poll."))

    private suspend fun queuePoll(conversationId: String, rootId: String?, question: String, options: List<String>): Result<Message> {
        val q = question.trim()
        val choices = options.map { it.trim() }
        if (q.isEmpty() || q.length > 140 || choices.size !in 2..6 || choices.any { it.isEmpty() || it.length > 80 }) {
            return Result.failure(IllegalArgumentException("A poll needs a question of 1–140 characters and 2–6 options of 1–80 characters"))
        }
        val payload = kotlinx.serialization.json.buildJsonObject {
            put("question", kotlinx.serialization.json.JsonPrimitive(q))
            put("options", kotlinx.serialization.json.JsonArray(choices.map { kotlinx.serialization.json.JsonPrimitive(it) }))
        }.toString()
        return sendRichMessage(conversationId = conversationId, body = q, kind = "poll", payload = payload, parentId = rootId)
            .map { it.message }
    }

    private val pollActions = java.util.concurrent.ConcurrentHashMap.newKeySet<String>()

    override fun boundPolls(): PulseRepository? {
        val scope = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = scope.account.epoch.takeIf { signedGatewayCurrent(scope) }
            override fun boundPolls(): PulseRepository? = this.takeIf { signedGatewayCurrent(scope) }
            override suspend fun createThreadPoll(conversationId: String, rootId: String, question: String, options: List<String>): Result<Message> {
                requireSignedRoomRead(scope)
                val row = messageDao.byId(rootId)?.toDomain()
                val denied = threadIsDenied(rootId)
                requireSignedRoomRead(scope)
                if (denied || !app.pulse.domain.sync.threadRootAvailable(row, conversationId, rootId)) {
                    return Result.failure(IllegalStateException("The thread is no longer available. Your poll was not queued."))
                }
                return queuePoll(conversationId, rootId, question, options)
            }
            override suspend fun mutateReviewedPoll(reviewed: Message, optionId: String?): Result<Message> =
                applyReviewedPoll(scope, reviewed, optionId)
        }
    }

    override suspend fun votePoll(pollId: String, optionId: String): Result<Message> =
        cachedPollAction(pollId, optionId)

    override suspend fun closePoll(pollId: String): Result<Message> = cachedPollAction(pollId, null)

    private suspend fun cachedPollAction(pollId: String, option: String?): Result<Message> {
        val scope = boundPolls() ?: return Result.failure(IllegalStateException("Poll unavailable."))
        val cached = messageDao.byId(pollId)?.toDomain()
            ?: return Result.failure(IllegalStateException("Open the poll again before updating it."))
        return scope.mutateReviewedPoll(cached, option)
    }

    private suspend fun applyReviewedPoll(scope: SignedGatewayBinding, reviewed: Message, option: String?): Result<Message> {
        val owner = scope.account.owner
        val epoch = scope.account.epoch
        val poll = reviewed.poll ?: return Result.failure(IllegalStateException("Poll unavailable."))
        fun live(row: Message) = !row.isDeleted && !row.id.startsWith("local_") &&
            (row.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
        fun definition(value: app.pulse.domain.model.PollInfo?) =
            value?.options?.map { Triple(it.id, it.text, it.position) }
        fun sameReview(row: Message) = row.id == reviewed.id && row.conversationId == reviewed.conversationId &&
            row.authorId == reviewed.authorId && row.topicId == reviewed.topicId && row.threadRootId == reviewed.threadRootId &&
            row.poll?.id == poll.id && row.poll?.question == poll.question && definition(row.poll) == definition(poll)
        fun eligible(row: Message) = live(row) && sameReview(row) && row.poll?.closed == false &&
            (if (option == null) row.authorId == owner else row.poll?.pickFor(owner) == null && poll.options.any { it.id == option })
        if (!signedGatewayCurrent(scope) || !eligible(reviewed) || poll.id != reviewed.id ||
            poll.options.size !in 2..6 || poll.options.map { it.id }.toSet().size != poll.options.size) {
            return Result.failure(IllegalStateException("Refresh this poll before updating it."))
        }
        suspend fun liveThread(): Boolean {
            val root = reviewed.threadRootId ?: return true
            return !threadIsDenied(root) && app.pulse.domain.sync.threadRootAvailable(
                messageDao.byId(root)?.toDomain(), reviewed.conversationId, root)
        }
        if (!pollActions.add(poll.id)) return Result.failure(IllegalStateException("This poll is still updating."))
        try {
            check(liveThread()) { "This thread is no longer available." }
            kotlin.coroutines.coroutineContext.ensureActive()
            val cached = messageDao.byId(reviewed.id)?.toDomain()
            check(cached != null && eligible(cached)) { "This poll changed. Refresh before updating it." }
            val watermark = messageEventClock.get()
            val response = inSignedGateway(scope) {
                it.mutateReviewedPoll(reviewed.conversationId, reviewed.id, poll.id, owner, option,
                    reviewed.threadRootId, reviewed.topicId)
            }
            check(signedGatewayCurrent(scope)) { "The original signed-in gateway changed." }
            val incoming = when (response) {
                is PulseResult.Failure -> return Result.failure(apiExceptionOf(response))
                is PulseResult.Success -> response.value.toDomain()
            }
            check(live(incoming) && sameReview(incoming) &&
                (if (option == null) incoming.poll?.closed == true && incoming.authorId == owner
                 else incoming.poll?.pickFor(owner) == option)) { "The exact poll change was not confirmed." }
            val retained = messageCacheMutex.withLock {
                database.withTransaction {
                    requireConversationOwner(owner, epoch)
                    kotlin.coroutines.coroutineContext.ensureActive()
                    check(signedGatewayCurrent(scope)) { "The original signed-in gateway changed." }
                    val current = checkNotNull(messageDao.byId(reviewed.id)?.toDomain()) { "This poll is no longer available." }
                    check(liveThread() && live(current) && sameReview(current)) { "This poll is no longer available." }
                    val newer = (messageEventRevisions[reviewed.id] ?: 0L) > watermark
                    val accepted = when {
                        !newer && current.poll?.closed != true -> incoming
                        option == null && current.poll?.closed == false -> current.copy(poll = current.poll?.copy(closed = true))
                        else -> current
                    }
                    val kept = app.pulse.domain.sync.retainAcknowledgedReadState(current, accepted)
                    messageDao.upsertAll(listOf(MessageEntity.from(kept, reactionsJsonOf(kept))))
                    messageEventRevisions[reviewed.id] = messageEventClock.incrementAndGet()
                    check(signedGatewayCurrent(scope)) { "The original signed-in gateway changed." }
                    kept
                }.also { messageCacheChanges.value = messageEventClock.get() }
            }
            return Result.success(retained)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (error: Exception) { return Result.failure(error) }
        finally { pollActions.remove(poll.id) }
    }

    override suspend fun unfurlMessage(messageId: String) {
        // Fire-and-forget (spec §1 row 8): absent preview / failures are
        // silently ignored - the link:preview relay covers the rest.
        when (val r = api.unfurl(messageId, viewerId ?: "")) {
            is PulseResult.Success -> r.value?.let { upsertMessage(it.toDomain()) }
            is PulseResult.Failure -> Log.w(TAG, "unfurl failed: ${r.kind}: ${r.message}")
        }
    }

    override suspend fun refreshSavedLibrary(): Result<List<SavedItem>> = savedLibraryPage(null).map { it.items }

    override suspend fun savedLibraryPage(cursor: String?): Result<app.pulse.domain.model.FeedPage<SavedItem>> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        return try {
            savedTransport.withLock {
                requireConversationOwner(owner, epoch)
                kotlin.coroutines.coroutineContext.ensureActive()
                if (cursor?.startsWith("local-saved:") == true) {
                    val local = cachedSavedLibraryPage(owner, cursor)
                    requireConversationOwner(owner, epoch)
                    return@withLock Result.success(local)
                }
                val binding = captureSignedGateway()?.takeIf { it.account.owner == owner && it.account.epoch == epoch }
                    ?: return@withLock Result.failure(IllegalStateException("No signed-in saved session"))
                val watermark = messageFetchFence()
                val response = inSignedGateway(binding) { it.savedList(owner, cursor) }
                requireSignedRoomRead(binding)
                when (response) {
                    is PulseResult.Success -> messageCacheMutex.withLock {
                        database.withTransaction {
                            requireSignedRoomRead(binding)
                            kotlin.coroutines.coroutineContext.ensureActive()
                            val hasMore = validateFeedPage(response.value.feedPageVersion, response.value.hasMore, response.value.nextCursor, cursor)
                            val items = response.value.items
                            require(items.size <= 100 && items.map { it.message.id }.toSet().size == items.size && items.all {
                                it.message.id.isNotBlank() && it.message.conversationId.isNotBlank() && it.message.conversationId == it.conversation.id &&
                                    runCatching { java.time.Instant.parse(it.savedAt) }.isSuccess &&
                                    (it.revision?.let { version -> app.pulse.protocol.validSavedRevision(version) } != false)
                            }) { "Invalid saved page identities" }
                            // An in-flight library request may predate a confirmed room retirement.
                            val visibleItems = items.filterNot { dmRetired(it.message.conversationId) }
                            cacheFetchedMessagesLocked(visibleItems.map { it.message.toDomain() }, watermark, binding)
                            visibleItems.forEach { item ->
                                item.message.parentId?.let { root ->
                                    wave7Dao.upsert(Wave7CacheEntity("saved-root-policy:v1|${item.message.id}", root, System.currentTimeMillis()))
                                }
                                if (item.revision != null) acceptSavedState(owner, app.pulse.protocol.SavedStateReceiptDto(
                                    2, owner, item.message.id, true, item.savedAt, item.revision, visible = true))
                                else if (wave7Dao.lastSavedIntent(savedIntentPrefix(owner, item.message.id)) == null) savedDao.upsertAll(listOf(item.toSavedEntity()))
                            }
                            val index = app.pulse.protocol.SavedPageIndexDto(visibleItems.map { it.message.id }, cursor, response.value.nextCursor, hasMore)
                            wave7Dao.upsert(Wave7CacheEntity(savedPageKey(owner, cursor), app.pulse.protocol.PulseJson.encodeToString(app.pulse.protocol.SavedPageIndexDto.serializer(), index), System.currentTimeMillis()))
                            requireSignedRoomRead(binding)
                            Result.success(app.pulse.domain.model.FeedPage(
                                savedDao.page(visibleItems.map { it.message.id }, false).map { it.toDomain() }.filter { savedMessageVisible(it.message) },
                                response.value.nextCursor, hasMore))
                        }
                    }
                    is PulseResult.Failure -> {
                        if (response.kind == PulseResult.Failure.Kind.NETWORK) {
                            if (cursor == null) return@withLock Result.success(cachedSavedLibraryPage(owner, null))
                            val index = wave7Dao.get(savedPageKey(owner, cursor))?.let {
                                app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.SavedPageIndexDto.serializer(), it.json)
                            }
                            if (index != null && index.cursor == cursor && index.ids.size <= 100) {
                                validateFeedPage(1, index.hasMore, index.nextCursor, cursor)
                                return@withLock Result.success(app.pulse.domain.model.FeedPage(savedDao.page(index.ids, false).map { it.toDomain() }.filter { savedMessageVisible(it.message) }, index.nextCursor, index.hasMore, cached = true))
                            }
                        }
                        Result.failure(apiExceptionOf(response))
                    }
                }
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) { Result.failure(error) }
    }

    private suspend fun cachedSavedLibraryPage(owner: String, cursor: String?): app.pulse.domain.model.FeedPage<SavedItem> {
        val edge = cursor?.let { app.pulse.protocol.PulseJson.decodeFromString(app.pulse.protocol.SavedOfflineCursorDto.serializer(),
            String(android.util.Base64.decode(it.removePrefix("local-saved:"), android.util.Base64.URL_SAFE or android.util.Base64.NO_WRAP or android.util.Base64.NO_PADDING))) }
        require(edge == null || edge.owner == owner)
        val rows = savedDao.offlinePage(edge?.at, edge?.id)
        val page = rows.take(100)
        val next = if (rows.size <= 100) null else page.last().let {
            "local-saved:" + android.util.Base64.encodeToString(app.pulse.protocol.PulseJson.encodeToString(
                app.pulse.protocol.SavedOfflineCursorDto.serializer(), app.pulse.protocol.SavedOfflineCursorDto(owner, it.savedAt, it.messageId)).toByteArray(), android.util.Base64.URL_SAFE or android.util.Base64.NO_WRAP or android.util.Base64.NO_PADDING)
        }
        return app.pulse.domain.model.FeedPage(savedDao.page(page.map { it.messageId }, false).map { it.toDomain() }.filter { savedMessageVisible(it.message) }, next, next != null, cached = true)
    }

    private fun savedPageKey(owner: String, cursor: String?): String = "saved-page:v1|$owner|" +
        java.security.MessageDigest.getInstance("SHA-256").digest((cursor ?: "").toByteArray()).joinToString("") { "%02x".format(it) }

    private fun savedMessageVisible(message: Message): Boolean = message.canUseSavedLibrary &&
        message.threadRootId?.let { it in deniedThreads.value } != true

    override fun observeSavedPage(selectedIds: List<String>?): Flow<List<SavedItem>> = kotlinx.coroutines.flow.combine(
        savedDao.observePage(selectedIds.orEmpty(), selectedIds == null), deniedThreads,
    ) { rows, denied -> rows.map { it.toDomain() }.filter { it.message.canUseSavedLibrary && it.message.threadRootId?.let(denied::contains) != true } }
        .withSavedMessageExpiry().onStart {
            val owner = viewerId; val epoch = attachmentSession
            if (!selectedIds.isNullOrEmpty()) scope.launch {
                if (viewerId == owner && attachmentSession == epoch) refreshSavedStates(selectedIds)
            }
        }

    override fun observeSavedLibrary(): Flow<List<SavedItem>> = kotlinx.coroutines.flow.combine(
        savedDao.observeLibrary(), deniedThreads,
    ) { rows, denied -> rows.map { it.toDomain() }.filter { it.message.canUseSavedLibrary && it.message.threadRootId?.let(denied::contains) != true } }
        .withSavedMessageExpiry()

    override suspend fun unsaveMessage(messageId: String): Result<Boolean> = setMessageSaved(messageId, false)

    private val topicRefreshTickets = java.util.concurrent.ConcurrentHashMap<String, java.util.concurrent.atomic.AtomicLong>()
    private val topicMutationLocks = java.util.concurrent.ConcurrentHashMap<String, Mutex>()
    private val topicCacheMutex = Mutex()
    private class SupersededTopicSnapshot : IllegalStateException()

    private fun topicClock(room: String) =
        topicRefreshTickets.computeIfAbsent(room) { java.util.concurrent.atomic.AtomicLong() }

    override suspend fun refreshTopics(conversationId: String): Result<Unit> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        return refreshBoundTopics(conversationId, binding)
    }

    private suspend fun refreshBoundTopics(
        room: String, binding: SignedGatewayBinding, allowed: () -> Boolean = { true },
    ): Result<Unit> {
        val clock = topicClock(room)
        val ticket = clock.incrementAndGet()
        fun requireSnapshot() {
            requireSignedRoomRead(binding)
            if (!allowed()) throw kotlinx.coroutines.CancellationException("Topic recovery scope changed")
            if (clock.get() != ticket) throw SupersededTopicSnapshot()
        }
        return try {
            val response = inSignedGateway(binding) { it.topics(room, binding.account.owner) }
            requireSnapshot()
            when (response) {
                is PulseResult.Success -> topicCacheMutex.withLock {
                    val topics = response.value.topics
                    database.withTransaction {
                        requireSnapshot()
                        kotlin.coroutines.coroutineContext.ensureActive()
                        if (dmRetired(room)) return@withTransaction
                        topicDao.upsertAll(topics.map { TopicEntity.from(room, it.toDomain()) })
                        val keep = topics.map { it.id }.toSet()
                        topicDao.all(room).filter { it.id !in keep }.forEach { topicDao.deleteById(it.id) }
                        requireSnapshot()
                        kotlin.coroutines.coroutineContext.ensureActive()
                    }
                    Result.success(Unit)
                }
                is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
            }
        } catch (_: SupersededTopicSnapshot) {
            Result.success(Unit) // a newer read or mutation owns the rail
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            Result.failure(error)
        }
    }

    override fun observeTopics(conversationId: String): Flow<List<Topic>> =
        topicDao.observeFor(conversationId).map { rows -> rows.map { it.toDomain() } }.withTopicUnreadExpiry()

    private suspend fun <T> mutateTopic(room: String, action: suspend (SignedGatewayBinding) -> Result<T>): Result<T> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in room session"))
        return topicMutationLocks.computeIfAbsent(room) { Mutex() }.withLock {
            requireSignedRoomRead(binding)
            val clock = topicClock(room)
            clock.incrementAndGet()
            try {
                val result = action(binding)
                requireSignedRoomRead(binding)
                result
            } finally {
                clock.incrementAndGet()
                if (signedGatewayCurrent(binding)) {
                    // Even an interrupted acknowledgement can follow a commit.
                    // Reconcile once from the original gateway; never repeat the write.
                    scope.launch { refreshBoundTopics(room, binding) }
                }
            }
        }
    }

    override suspend fun createTopic(conversationId: String, name: String, emoji: String): Result<Topic> =
        mutateTopic(conversationId) { binding ->
            when (val reply = inSignedGateway(binding) { it.createTopic(conversationId, binding.account.owner, name, emoji) }) {
                is PulseResult.Success -> Result.success(reply.value.toDomain())
                is PulseResult.Failure -> Result.failure(apiExceptionOf(reply))
            }
        }

    override suspend fun deleteTopic(conversationId: String, topicId: String): Result<Unit> =
        mutateTopic(conversationId) { binding ->
            if (topicDao.all(conversationId).none { it.id == topicId }) {
                return@mutateTopic Result.failure(IllegalStateException("Refresh this chat before removing a topic."))
            }
            when (val reply = inSignedGateway(binding) { it.deleteTopic(topicId, binding.account.owner, conversationId) }) {
                is PulseResult.Success -> {
                    // Invalidate again before the confirmed local removal so a
                    // read that began mid-action cannot add the retired topic back.
                    topicClock(conversationId).incrementAndGet()
                    topicCacheMutex.withLock {
                        database.withTransaction {
                            requireSignedRoomRead(binding)
                            if (topicDao.all(conversationId).any { it.id == topicId }) topicDao.deleteById(topicId)
                            requireSignedRoomRead(binding)
                        }
                    }
                    Result.success(Unit)
                }
                is PulseResult.Failure -> Result.failure(apiExceptionOf(reply))
            }
        }

    // Wave 3: native 1:1 calls - history cache + single-writer queue

    override fun boundGroupCallHistory(): PulseRepository? {
        if (!goLiveMode) return null
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun groupCallHistory(before: String?): Result<app.pulse.domain.model.GroupCallHistoryPage> =
                signedGatewayResult(inSignedGateway(binding) { it.groupCallHistory(binding.account.owner, before) })
            override suspend fun confirmGroupCallHistoryRoom(room: String): Result<Unit> =
                signedGatewayResult(inSignedGateway(binding) { it.goGroupState(binding.account.owner, room) }).map { Unit }
        }
    }

    override fun observeCallLog(): Flow<List<CallLogEntry>> =
        callLogDao.observeAll().map { rows -> rows.map { it.toDomain() } }

    private val callHistoryRevision = java.util.concurrent.atomic.AtomicLong()
    private val callHistoryCacheMutex = Mutex()
    private class SupersededCallHistory : IllegalStateException()

    override suspend fun refreshCallLog(): Result<List<CallLogEntry>> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("No signed-in call session"))
        val revision = callHistoryRevision.incrementAndGet()
        fun requireSnapshot() {
            requireSignedRoomRead(binding)
            if (callHistoryRevision.get() != revision) throw SupersededCallHistory()
        }
        return try {
            val result = inSignedGateway(binding) { it.callLogs(binding.account.owner) }
            requireSnapshot()
            when (result) {
                is PulseResult.Success -> {
                    val items = result.value.items.map { it.toDomain() }
                    callHistoryCacheMutex.withLock {
                        database.withTransaction {
                            kotlin.coroutines.coroutineContext.ensureActive()
                            requireSnapshot()
                            callLogDao.upsertAll(items.map { CallLogCacheEntity.from(it) })
                            callLogDao.deleteNotIn(items.map { it.id })
                            requireSnapshot()
                            kotlin.coroutines.coroutineContext.ensureActive()
                        }
                    }
                    requireSignedRoomRead(binding)
                    Result.success(items)
                }
                is PulseResult.Failure -> Result.failure(apiExceptionOf(result))
            }
        } catch (_: SupersededCallHistory) {
            // A newer refresh or local call-log commit owns the cache.
            val retained = callLogDao.all().map { it.toDomain() }
            requireSignedRoomRead(binding)
            Result.success(retained)
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: Exception) {
            Result.failure(failure)
        }
    }

    override suspend fun writeCallLog(entry: CallLogEntry): Result<Unit> {
        if(goLiveMode){return refreshCallLog().map{Unit}}
        val payload = buildJsonObject {
            put("userId", entry.callerId)
            put("conversationId", entry.conversationId)
            put("peerId", entry.calleeId)
            put("kind", entry.kind.wire)
            put("status", entry.status.wire)
            if (entry.durationSec > 0) put("durationSec", entry.durationSec)
        }
        // Instant local visibility - the refresh reconciles the server id later.
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        callHistoryCacheMutex.withLock {
            requireConversationOwner(owner, epoch)
            callHistoryRevision.incrementAndGet()
            callLogDao.upsert(CallLogCacheEntity.from(entry))
        }
        return postCallLog(payload)
    }

    override suspend fun quickPhrases(): List<Pair<String, String>> =
        phrases().getOrNull()?.map { it.id to it.text }.orEmpty()

    override suspend fun flushCallLogQueue(): Result<Int> {
        // Preserve pre-migration legacy rows for explicit migration; never replay them into Go.
        if(goLiveMode || api.anuxeveGoBackend()!=false)return Result.success(0)
        val rows = callLogDao.queued(MAX_CALL_LOG_QUEUE)
        if (rows.isEmpty()) return Result.success(0)
        var flushed = 0
        for (row in rows) {
            // `continue` inside an inline lambda is experimental Kotlin -
            // the null-check form is semantically identical and stable.
            val payload = runCatching {
                PulseJson.parseToJsonElement(row.payloadJson).jsonObject
            }.getOrNull()
            if (payload == null) {
                Log.w(TAG, "call-log queue row ${row.id} unparseable - dropped")
                callLogDao.dequeueById(row.id)
                continue
            }
            when (val r = postCallLogRaw(payload)) {
                is PulseResult.Success -> {
                    callLogDao.dequeueById(row.id)
                    flushed += 1
                }
                is PulseResult.Failure ->
                    if (r.kind == PulseResult.Failure.Kind.NETWORK) {
                        // FIFO stop-at-first-network-failure (outbox parity);
                        // the row stays with a bumped attempt counter.
                        callLogDao.bumpAttempts(row.id)
                        return Result.success(flushed)
                    } else {
                        // Definitive 4xx verdict - the row is dead weight.
                        callLogDao.dequeueById(row.id)
                    }
            }
        }
        return Result.success(flushed)
    }

    override suspend fun emitCall(signal: CallSignalOut) {
        if(goLiveMode){
            val binding = captureSignedGateway() ?: error("No signed-in call session")
            val owner = binding.account.owner
            goCallSendMutex.withLock{
                requireSignedRoomRead(binding)
                check(signal.from == owner && goLiveMode && directCallReady.value &&
                    directCallBinding?.let(::signedGatewayCurrent) == true) {"Call signaling unavailable"}
                val ending = signal.event in setOf("call:reject", "call:cancel", "call:hangup")
                fun retryAllowed(): Boolean {
                    if (!signedGatewayCurrent(binding) || !goLiveMode) return false
                    if (ending) return true // reviewed exact call termination, no new media
                    val lease = localDirectCallLease
                    return foregroundProcess() && lease != null && lease.epoch == binding.account.epoch &&
                        lease.callId == signal.callId &&
                        android.os.SystemClock.elapsedRealtime() < lease.freshUntil
                }
                when(val result=inSignedGateway(binding) { it.anuxeveCallSend(owner, signal, ::retryAllowed) }){
                    is PulseResult.Success -> {
                        requireSignedRoomRead(binding)
                        if(signal.event in setOf("call:answer","call:reject","call:cancel","call:hangup"))
                            eventsBus.tryEmit(PulseEvent.NativeCallAlertsChanged)
                    }
                    is PulseResult.Failure -> {
                        requireSignedRoomRead(binding)
                        // The signed feed owns transport readiness. A refused
                        // command is a failure of this call, not of every call.
                        error(result.message?:"Call signal not acknowledged")
                    }
                }
            }
            return
        }
        check(viewerId != null && signal.from == viewerId && socket.isJoined) { "Realtime is not ready for this call." }
        when (signal.event) {
            app.pulse.protocol.SocketEvents.CALL_OFFER -> socket.emitCallOffer(
                CallOfferDto(
                    callId = signal.callId, conversationId = signal.conversationId,
                    from = signal.from, to = signal.to, kind = signal.kind.wire, sdp = signal.sdp ?: "",
                    callerName = signal.callerName, callerColor = signal.callerColor, callerAvatar = signal.callerAvatar,
                ),
            )
            app.pulse.protocol.SocketEvents.CALL_ANSWER -> socket.emitCallAnswer(
                CallAnswerDto(
                    callId = signal.callId, conversationId = signal.conversationId,
                    from = signal.from, to = signal.to, kind = signal.kind.wire, sdp = signal.sdp ?: "",
                ),
            )
            app.pulse.protocol.SocketEvents.CALL_ICE -> socket.emitCallIce(
                CallIceDto(
                    callId = signal.callId, conversationId = signal.conversationId,
                    from = signal.from, to = signal.to, kind = signal.kind.wire,
                    candidate = signal.candidate ?: "", sdpMid = signal.sdpMid, sdpMLineIndex = signal.sdpMLineIndex,
                ),
            )
            app.pulse.protocol.SocketEvents.CALL_REJECT -> socket.emitCallReject(
                CallRejectDto(
                    callId = signal.callId, conversationId = signal.conversationId,
                    from = signal.from, to = signal.to, kind = signal.kind.wire, reason = signal.reason,
                ),
            )
            app.pulse.protocol.SocketEvents.CALL_CANCEL -> socket.emitCallCancel(
                CallCancelDto(
                    callId = signal.callId, conversationId = signal.conversationId,
                    from = signal.from, to = signal.to, kind = signal.kind.wire, reason = signal.reason ?: "cancel",
                ),
            )
            app.pulse.protocol.SocketEvents.CALL_HANGUP -> socket.emitCallHangup(
                CallHangupDto(
                    callId = signal.callId, conversationId = signal.conversationId,
                    from = signal.from, to = signal.to, kind = signal.kind.wire, durationSec = signal.durationSec,
                ),
            )
        }
    }

    override suspend fun emitGroupCall(signal: app.pulse.domain.model.GroupCallSignalOut) {
        if (goLiveMode) {
            checkNotNull(goGroupCallTransport) { "Group call transport is not ready." }.send(signal)
            return
        }
        val sender = if (signal.event == app.pulse.protocol.GroupCallEvents.JOIN) signal.user?.id else signal.from
        check(viewerId != null && sender == viewerId && socket.isJoined) { "Realtime is not ready for this group call." }
        when (signal.event) {
            app.pulse.protocol.GroupCallEvents.JOIN -> socket.emitGroupCallJoin(
                signal.conversationId,
                signal.kind.wire,
                GroupCallMemberDto(
                    id = signal.user?.id ?: "",
                    name = signal.user?.name ?: "",
                    color = signal.user?.color ?: "emerald",
                    avatar = signal.user?.avatar,
                ),
                expectedCallId = signal.expectedCallId,
                joinAttemptId = signal.joinAttemptId,
            )
            app.pulse.protocol.GroupCallEvents.OFFER -> socket.emitGroupCallOffer(
                GroupCallOfferDto(
                    conversationId = signal.conversationId, callId = signal.callId,
                    from = signal.from, to = signal.to, kind = signal.kind.wire, sdp = signal.sdp ?: "",
                ),
            )
            app.pulse.protocol.GroupCallEvents.ANSWER -> socket.emitGroupCallAnswer(
                GroupCallAnswerDto(
                    conversationId = signal.conversationId, callId = signal.callId,
                    from = signal.from, to = signal.to, sdp = signal.sdp ?: "",
                ),
            )
            app.pulse.protocol.GroupCallEvents.ICE -> socket.emitGroupCallIce(
                GroupCallIceDto(
                    conversationId = signal.conversationId, callId = signal.callId,
                    from = signal.from, to = signal.to,
                    candidate = signal.candidate ?: "", sdpMid = signal.sdpMid, sdpMLineIndex = signal.sdpMLineIndex,
                ),
            )
            app.pulse.protocol.GroupCallEvents.LEAVE -> socket.emitGroupCallLeave(signal.conversationId, signal.from, signal.callId.takeIf { it.isNotBlank() }, signal.joinAttemptId)
        }
    }

    override suspend fun postGroupCallRing(conversationId: String, kind: CallKind, callId: String): Result<Unit> {
        if (goLiveMode) return runCatching {
            checkNotNull(goGroupCallTransport).ring(conversationId, callId)
        }.onFailure { if (it is kotlinx.coroutines.CancellationException) throw it }
        val id = viewerId ?: return Result.failure(IllegalStateException("No viewer identity"))
        return when (val r = api.postGroupCallRing(conversationId, id, kind.wire, callId)) {
            is PulseResult.Success -> Result.success(Unit)
            is PulseResult.Failure -> Result.failure(IllegalStateException(r.message ?: "Could not ring other members"))
        }
    }

    override suspend fun probeGroupCallState(conversationId: String): Result<GroupCallProbe?> {
        if (goLiveMode) return runCatching {
            checkNotNull(goGroupCallTransport).probe(conversationId)
        }.onFailure { if (it is kotlinx.coroutines.CancellationException) throw it }
        val owner = viewerId ?: return Result.failure(IllegalStateException("No viewer identity"))
        return when (val r = api.groupCallState(conversationId, owner)) {
            is PulseResult.Success -> Result.success(
                GroupCallProbe(
                    callId = r.value.callId.takeIf { it.isNotBlank() },
                    kind = CallKind.of(r.value.kind),
                    startedAt = r.value.startedAt,
                    members = r.value.members.map { GroupCallMember(it.id, it.name, it.color, it.avatar) },
                ),
            )
            is PulseResult.Failure -> Result.failure(IllegalStateException(r.message ?: "probe failed"))
        }
    }

    override suspend fun registerPushToken(userId:String,token:String):Result<Unit>{
        val scope=pushRegistrationScope()?.takeIf{it.owner==userId}
            ?: return Result.failure(IllegalStateException("Open the original signed-in device to register."))
        return registerDevicePush(scope,token,null).map { Unit }
    }

    override fun pushRegistrationScope(): app.pulse.domain.push.PushRegistrationScope? {
        val owner = viewerId ?: return null
        val origin = api.recoveryGateway().takeIf { it.isNotBlank() } ?: return null
        if (sessionTokenStore.invalidated.value) return null
        return app.pulse.domain.push.PushRegistrationScope(owner, attachmentSession, origin)
    }

    override suspend fun registerDevicePush(scope: app.pulse.domain.push.PushRegistrationScope, token: String,
        quietHours: app.pulse.domain.push.PushQuietHours?): Result<app.pulse.domain.push.PushQuietPolicyReceipt> {
        val unavailable = IllegalStateException("Device registration context changed")
        if (pushRegistrationScope() != scope) return Result.failure(unavailable)
        val credential = sessionTokenStore.load()?.takeIf { it.isNotBlank() } ?: return Result.failure(unavailable)
        fun current() = pushRegistrationScope() == scope && sessionTokenStore.cached == credential
        return when (val r = api.registerBoundPushToken(scope, token, quietHours, credential, ::current)) {
            is PulseResult.Success -> if (pushRegistrationScope() == scope && sessionTokenStore.cached == credential)
                Result.success(r.value) else Result.failure(unavailable)
            is PulseResult.Failure -> Result.failure(IllegalStateException("Gateway did not accept device registration (${r.kind})"))
        }
    }

    override suspend fun unregisterPushToken(token:String):Result<Unit>{
        val binding=captureSignedGateway()
            ?: return Result.failure(IllegalStateException("No original signed-in push registration."))
        return signedGatewayResult(inSignedGateway(binding){it.unregisterPushToken(token)})
    }

    // Wave 5 voice rooms / stage / space - best-effort socket emits
    // Same contract as emitCall: disconnected/offline = silent no-op (the
    // engines re-join on the next connect); these NEVER throw.

    private suspend fun dispatchGoRoom(room: String, event: String, fields: kotlinx.serialization.json.JsonObject =
        kotlinx.serialization.json.JsonObject(emptyMap())): Boolean {
        if (!goLiveMode) return false
        goRoomRelay?.submit(room, event, fields)
        return true // never fall back to an unrelated relay after selecting Go
    }

    override suspend fun emitVoiceJoin(conversationId: String, user: PulseVoiceUser) =
        emitScopedRoomVoiceJoin(conversationId, user, stage = false)

    override suspend fun emitScopedRoomVoiceJoin(conversationId: String, user: PulseVoiceUser, stage: Boolean) {
        if (user.id != viewerId) return
        if (!dispatchGoRoom(conversationId, "voice:join", buildJsonObject {
                put("plane", if (stage) "stage" else "voice")
            })) socket.emitVoiceJoin(conversationId, user)
    }

    override suspend fun emitVoiceLeave(conversationId: String) {
        if (!dispatchGoRoom(conversationId, "voice:leave")) socket.emitVoiceLeave(conversationId)
    }

    override suspend fun emitVoicePtt(conversationId: String, userId: String, on: Boolean) {
        if (userId != viewerId) return
        if (!dispatchGoRoom(conversationId, "voice:ptt", buildJsonObject { put("on", on) }))
            socket.emitVoicePtt(conversationId, userId, on)
    }

    override suspend fun emitVoiceChunk(conversationId: String, userId: String, seq: Long, data: String) {
        if (userId != viewerId || data.length !in 4..10668) return
        if (!dispatchGoRoom(conversationId, "voice:chunk", buildJsonObject { put("seq", seq); put("data", data) }))
            socket.emitVoiceChunk(conversationId, userId, seq, data)
    }

    override suspend fun emitVoiceTranscript(conversationId: String, userId: String, text: String) {
        if (userId != viewerId) return
        if (!dispatchGoRoom(conversationId, "voice:transcript", buildJsonObject { put("text", text) }))
            socket.emitVoiceTranscript(conversationId, userId, text)
    }

    override suspend fun emitStageJoin(conversationId: String, user: PulseVoiceUser, asHost: Boolean) {
        if (user.id != viewerId) return
        if (!dispatchGoRoom(conversationId, "stage:join")) socket.emitStageJoin(conversationId, user, asHost)
    }

    override suspend fun restoreStage(conversationId: String, user: PulseVoiceUser, wasHost: Boolean) {
        if (user.id != viewerId) return
        if (!dispatchGoRoom(conversationId, "stage:join", buildJsonObject { put("restore", true) })) {
            socket.emitStageJoin(conversationId, user, wasHost)
        }
    }

    override suspend fun claimReviewedStageHost(conversationId: String, user: PulseVoiceUser, review: String?) {
        if (user.id != viewerId) return
        if (!dispatchGoRoom(conversationId, "stage:claim", buildJsonObject {
                review?.takeIf { app.pulse.protocol.validStageModerationProof(it) }?.let { put("hostReview", it) }
            })) socket.emitStageJoin(conversationId, user, asHost = true)
    }

    override suspend fun emitStageHand(conversationId: String, userId: String, raised: Boolean) {
        if (userId != viewerId) return
        if (!dispatchGoRoom(conversationId, "stage:hand", buildJsonObject { put("on", raised) }))
            socket.emitStageHand(conversationId, userId, raised)
    }

    override suspend fun emitStageApprove(conversationId: String, byUserId: String, targetUserId: String) =
        emitReviewedStageModeration(conversationId, byUserId, app.pulse.protocol.StagePersonDto(id = targetUserId), true)

    override suspend fun emitStageMute(conversationId: String, byUserId: String, targetUserId: String) =
        emitReviewedStageModeration(conversationId, byUserId, app.pulse.protocol.StagePersonDto(id = targetUserId), false)

    override suspend fun emitReviewedStageModeration(conversationId: String, byUserId: String,
        target: app.pulse.protocol.StagePersonDto, approve: Boolean) {
        if (byUserId != viewerId) return
        if (goLiveMode) {
            dispatchGoRoom(conversationId, if (approve) "stage:approve" else "stage:mute", buildJsonObject {
                put("target", target.id)
                target.moderationProof?.takeIf { app.pulse.protocol.validStageModerationProof(it) }
                    ?.let { put("moderationProof", it) }
            })
            return
        }
        if (approve) socket.emitStageApprove(conversationId, byUserId, target.id)
        else socket.emitStageMute(conversationId, byUserId, target.id)
    }

    override suspend fun emitStageEnd(conversationId: String, byUserId: String) =
        emitReviewedStageEnd(conversationId, byUserId, null)

    override suspend fun emitReviewedStageEnd(conversationId: String, byUserId: String, proof: String?) {
        if (byUserId != viewerId) return
        if (!dispatchGoRoom(conversationId, "stage:end", buildJsonObject {
                proof?.takeIf { app.pulse.protocol.validStageModerationProof(it) }?.let { put("moderationProof", it) }
            })) socket.emitStageEnd(conversationId, byUserId)
    }

    override suspend fun emitStageLeave(conversationId: String) {
        if (!dispatchGoRoom(conversationId, "stage:leave")) socket.emitStageLeave(conversationId)
    }

    override suspend fun emitSpaceJoin(conversationId: String, user: PulseVoiceUser) {
        if (user.id != viewerId) return
        if (!dispatchGoRoom(conversationId, "space:join")) socket.emitSpaceJoin(conversationId, user)
    }

    override suspend fun emitSpaceMove(conversationId: String, x: Double, y: Double) {
        if (!x.isFinite() || !y.isFinite()) return
        if (!dispatchGoRoom(conversationId, "space:move", buildJsonObject { put("x", x); put("y", y) }))
            socket.emitSpaceMove(conversationId, x, y)
    }

    override suspend fun emitSpaceLeave(conversationId: String) {
        if (!dispatchGoRoom(conversationId, "space:leave")) socket.emitSpaceLeave(conversationId)
    }

    override suspend fun transcribeVoice(
        conversationId: String,
        requesterId: String,
        audioBase64: String,
    ): Result<VoiceTranscriptResultDto> {
        if (goLiveMode) return Result.failure(IllegalStateException("Live captions are unavailable on this gateway."))
        val binding = captureSignedGateway()?.takeIf { it.account.owner == requesterId }
            ?: return Result.failure(IllegalStateException("Sign in to the original voice room."))
        return signedGatewayResult(inSignedGateway(binding) { it.transcribeVoice(conversationId, requesterId, audioBase64) })
    }

    // Wave 7 - collaboration & hub

    override suspend fun createRedPacket(conversationId: String, total: Long, count: Int, note: String?): Result<RedPacketCreateResultDto> {
        // Section 10 item 13: the packet identity is journaled BEFORE the
        // wire; a lost ACK replays the SAME clientId (server answers with the
        // SAME packet) so the wallet can never be debited twice.
        val intent = runCatching {
            section8Journal.enqueue(viewerId ?: "", "redpacket-create", conversationId,
                kotlinx.serialization.json.buildJsonObject {
                    put("total", kotlinx.serialization.json.JsonPrimitive(total))
                    put("count", kotlinx.serialization.json.JsonPrimitive(count))
                    if (note != null) put("note", kotlinx.serialization.json.JsonPrimitive(note))
                })
        }.getOrNull()
        return when (val r = api.createRedPacket(viewerId ?: "", conversationId, total, count, note, intent?.clientId)) {
            is PulseResult.Success -> {
                intent?.let { section8Journal.confirm(viewerId ?: "", it.clientId) }
                r.value.message?.let { upsertMessage(it.toDomain()) }
                scheduleConversationsRefresh()
                Result.success(r.value)
            }
            is PulseResult.Failure -> {
                if (r.kind in PERMANENT_SECTION8_FAILURES) intent?.let { section8Journal.confirm(viewerId ?: "", it.clientId) }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }

    override suspend fun redPacket(packetId: String): Result<RedPacketDetailDto> =
        when (val r = api.redPacket(packetId, viewerId ?: "")) {
            is PulseResult.Success -> Result.success(r.value)
            is PulseResult.Failure -> Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
        }

    override suspend fun grabRedPacket(packetId: String): Result<RedPacketGrabResultDto> =
        when (val r = api.grabRedPacket(packetId, viewerId ?: "")) {
            is PulseResult.Success -> Result.success(r.value)
            is PulseResult.Failure -> Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
        }

    override suspend fun loadWhiteboardDraft(conversationId: String, ownerId: String): List<WhiteboardStrokePostDto> =
        prefsLocalStore.whiteboardDraft("account:$ownerId:room:$conversationId")

    override suspend fun updateWhiteboardDraft(conversationId: String, ownerId: String, transform: (List<WhiteboardStrokePostDto>) -> List<WhiteboardStrokePostDto>) =
        prefsLocalStore.updateWhiteboardDraft("account:$ownerId:room:$conversationId", transform)

    override fun boundWhiteboard(room: String): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        val draftScope = "gateway:${binding.account.gateway.length}:${binding.account.gateway}:account:$owner:room:$room"
        fun current(target: String) = room == target && signedGatewayCurrent(binding)
        suspend fun <T> request(target: String, call: suspend (PulseApi) -> PulseResult<T>): Result<T> =
            if (!current(target)) Result.failure(IllegalStateException("The original signed-in board changed."))
            else signedGatewayResult(inSignedGateway(binding, call))
        return object : PulseRepository by this@PulseRepositoryImpl {
            private var snapshot: WhiteboardPageDto? = null
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { current(room) }
            override suspend fun loadWhiteboardDraft(conversationId: String, ownerId: String): List<WhiteboardStrokePostDto> {
                check(current(conversationId) && ownerId == owner)
                return prefsLocalStore.whiteboardDraft(draftScope)
            }
            override suspend fun updateWhiteboardDraft(conversationId: String, ownerId: String,
                transform: (List<WhiteboardStrokePostDto>) -> List<WhiteboardStrokePostDto>): List<WhiteboardStrokePostDto> {
                check(current(conversationId) && ownerId == owner)
                return prefsLocalStore.updateWhiteboardDraft(draftScope, transform)
            }
            override suspend fun whiteboard(conversationId: String, since: Long?) =
                request(conversationId) { it.whiteboardSnapshot(room, owner, snapshot) }.onSuccess { snapshot = it }
            override suspend fun postWhiteboardStrokes(conversationId: String, strokes: List<WhiteboardStrokePostDto>) =
                request(conversationId) { it.postWhiteboardStrokes(room, owner, strokes) }
            override suspend fun undoWhiteboardStroke(conversationId: String) = request(conversationId) { it.undoWhiteboardStroke(room, owner) }
            override suspend fun clearWhiteboard(conversationId: String) = request(conversationId) { it.clearWhiteboard(room, owner) }
            override suspend fun undoReviewedWhiteboard(conversationId: String, strokeId: String, resetAt: Long) =
                request(conversationId) { it.undoReviewedWhiteboard(room, owner, strokeId, resetAt) }
            override suspend fun clearReviewedWhiteboard(conversationId: String, version: Long, resetAt: Long) =
                request(conversationId) { it.clearWhiteboard(room, owner, version, resetAt) }
        }
    }

    private suspend fun <T> signedBoardCall(call: suspend (PulseApi, String) -> PulseResult<T>): Result<T> {
        val scope = captureSignedGateway() ?: return Result.failure(IllegalStateException("Open the original signed-in board."))
        return signedGatewayResult(inSignedGateway(scope) { call(it, scope.account.owner) })
    }

    override suspend fun whiteboard(conversationId: String, since: Long?): Result<WhiteboardPageDto> =
        signedBoardCall { client, owner ->
            if (since == null) client.whiteboardSnapshot(conversationId, owner) else client.whiteboard(conversationId, owner, since)
        }

    override suspend fun postWhiteboardStrokes(conversationId: String, strokes: List<WhiteboardStrokePostDto>): Result<WhiteboardPostResultDto> =
        signedBoardCall { client, owner -> client.postWhiteboardStrokes(conversationId, owner, strokes) }

    override suspend fun undoWhiteboardStroke(conversationId: String): Result<WhiteboardUndoResultDto> =
        signedBoardCall { client, owner -> client.undoWhiteboardStroke(conversationId, owner) }

    override suspend fun clearWhiteboard(conversationId: String): Result<WhiteboardClearResultDto> =
        signedBoardCall { client, owner -> client.clearWhiteboard(conversationId, owner) }

    override suspend fun undoReviewedWhiteboard(conversationId: String, strokeId: String, resetAt: Long): Result<WhiteboardUndoResultDto> =
        signedBoardCall { client, owner -> client.undoReviewedWhiteboard(conversationId, owner, strokeId, resetAt) }

    override suspend fun clearReviewedWhiteboard(conversationId: String, version: Long, resetAt: Long): Result<WhiteboardClearResultDto> =
        signedBoardCall { client, owner -> client.clearWhiteboard(conversationId, owner, version, resetAt) }

    private suspend fun <T> ownedAccountRequest(denyGameRead: Boolean = false, denyScheduledRead: Boolean = false, typedFailure: Boolean = false,
        scopedFailure: ((String, PulseResult.Failure) -> Exception?)? = null,
        operation: suspend (String) -> PulseResult<T>): Result<T> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        val result = operation(owner)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (viewerId != owner || attachmentSession != epoch) throw kotlinx.coroutines.CancellationException("Account changed")
        return when (result) {
            is PulseResult.Success -> Result.success(result.value)
            is PulseResult.Failure -> Result.failure(
                scopedFailure?.invoke(owner, result) ?: if (denyGameRead && result.kind in setOf(PulseResult.Failure.Kind.AUTH, PulseResult.Failure.Kind.FORBIDDEN, PulseResult.Failure.Kind.NOT_FOUND))
                    app.pulse.domain.sync.PrivateGameUnavailableException(result.message ?: "Private game is no longer available.")
                else if (denyScheduledRead && result.kind in setOf(PulseResult.Failure.Kind.AUTH, PulseResult.Failure.Kind.FORBIDDEN, PulseResult.Failure.Kind.NOT_FOUND))
                    app.pulse.domain.sync.PrivateScheduleUnavailableException(result.message ?: "Scheduled messages are no longer available.")
                else if (typedFailure) app.pulse.domain.model.PulseApiException(result.kind.name, result.message, result.status, result.retryAfter)
                else IllegalStateException("${result.kind}: ${result.message}"))
        }
    }

    override fun boundKanban(room: String): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        suspend fun <T> request(target: String, block: suspend (PulseApi) -> PulseResult<T>): Result<T> =
            if (target != room) Result.failure(IllegalArgumentException("Task belongs to another room."))
            else signedGatewayResult(inSignedGateway(binding, block))
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun kanbanBoard(conversationId: String): Result<KanbanPageDto> =
                request(conversationId) { it.kanbanBoard(room, owner) }
            override suspend fun createKanbanCard(conversationId: String, title: String?, column: String?,
                assigneeId: String?, messageId: String?): Result<KanbanCardDto> =
                if (conversationId != room) Result.failure(IllegalArgumentException("Task belongs to another room."))
                else createScopedKanban(binding, room, title, column, assigneeId, messageId)
            override suspend fun editReviewedKanban(card: KanbanCardDto, title: String?, column: String?,
                assigneeId: String?, clearAssignee: Boolean, position: Long?): Result<KanbanCardDto> =
                request(card.conversationId) { it.updateKanbanCard(card.id, owner, title, column, assigneeId, clearAssignee, position, card) }
            override suspend fun deleteReviewedKanban(card: KanbanCardDto): Result<Unit> =
                request(card.conversationId) { it.deleteKanbanCard(card.id, owner, card) }.map { Unit }
        }
    }

    private suspend fun createScopedKanban(binding: SignedGatewayBinding, room: String, title: String?, column: String?,
        assigneeId: String?, messageId: String?): Result<KanbanCardDto> {
        val owner = binding.account.owner
        if (!signedGatewayCurrent(binding)) return Result.failure(IllegalStateException("Reopen the original signed-in task board."))
        val payload = buildJsonObject {
            put("_gateway", binding.account.gateway)
            title?.trim()?.takeIf { it.isNotEmpty() }?.let { put("title", it) }
            column?.trim()?.takeIf { it.isNotEmpty() }?.let { put("column", it) }
            assigneeId?.trim()?.takeIf { it.isNotEmpty() }?.let { put("assigneeId", it) }
            messageId?.trim()?.takeIf { it.isNotEmpty() }?.let { put("messageId", it) }
        }
        val intent = try { section8Journal.enqueueOrReuseKanban(owner, room, payload) }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (e: Exception) { return Result.failure(e) }
        val reply = inSignedGateway(binding) {
            it.createKanbanCard(room, owner, title, column, assigneeId, messageId, intent.clientId)
        }
        if (signedGatewayCurrent(binding) && (reply is PulseResult.Success ||
            reply is PulseResult.Failure && (reply.status in setOf(400,403,404) ||
                reply.status == 410 && reply.code == "kanban_creation_gone" && reply.receiptClientId == intent.clientId))) {
            section8Journal.confirm(owner, intent.clientId)
        }
        return signedGatewayResult(reply)
    }

    override suspend fun kanbanBoard(conversationId: String): Result<KanbanPageDto> =
        boundKanban(conversationId)?.kanbanBoard(conversationId)
            ?: Result.failure(IllegalStateException("Reopen the original signed-in task board."))

    override suspend fun createKanbanCard(conversationId: String, title: String?, column: String?, assigneeId: String?, messageId: String?): Result<KanbanCardDto> =
        boundKanban(conversationId)?.createKanbanCard(conversationId, title, column, assigneeId, messageId)
            ?: Result.failure(IllegalStateException("Reopen the original signed-in task board."))

    override suspend fun editReviewedKanban(card: KanbanCardDto, title: String?, column: String?,
        assigneeId: String?, clearAssignee: Boolean, position: Long?): Result<KanbanCardDto> =
        boundKanban(card.conversationId)?.editReviewedKanban(card, title, column, assigneeId, clearAssignee, position)
            ?: Result.failure(IllegalStateException("Reopen the original signed-in task board."))

    override suspend fun deleteReviewedKanban(card: KanbanCardDto): Result<Unit> =
        boundKanban(card.conversationId)?.deleteReviewedKanban(card)
            ?: Result.failure(IllegalStateException("Reopen the original signed-in task board."))

    override suspend fun updateKanbanCard(cardId: String, title: String?, column: String?, assigneeId: String?, clearAssignee: Boolean, position: Long?): Result<KanbanCardDto> =
        ownedAccountRequest { api.updateKanbanCard(cardId, it, title, column, assigneeId, clearAssignee, position) }

    override suspend fun deleteKanbanCard(cardId: String): Result<Unit> =
        ownedAccountRequest { api.deleteKanbanCard(cardId, it) }.map { Unit }

    private suspend fun <T> signedCalendarRequest(request: suspend (PulseApi, String) -> PulseResult<T>): Result<T> {
        val binding = captureSignedGateway()
            ?: return Result.failure(IllegalStateException("Return to the signed-in group calendar."))
        return signedGatewayResult(inSignedGateway(binding) { request(it, binding.account.owner) })
    }

    override suspend fun events(conversationId: String): Result<EventsPageDto> =
        signedCalendarRequest { client, owner -> client.events(conversationId, owner) }

    override suspend fun eventsPage(conversationId: String, cursor: String?): Result<EventsPageDto> =
        signedCalendarRequest { client, owner -> client.eventsPage(conversationId, owner, 20, cursor) }

    override suspend fun createEvent(conversationId: String, title: String, startsAtIso: String,
        description: String?, location: String?): Result<GroupEventDto> {
        val binding = captureSignedGateway()
            ?: return Result.failure(IllegalStateException("Return to the signed-in group calendar."))
        val owner = binding.account.owner
        val payload = buildJsonObject {
            put("_gateway", binding.account.gateway)
            put("title", title.trim())
            put("startsAtIso", startsAtIso)
            description?.trim()?.takeIf { it.isNotEmpty() }?.let { put("description", it) }
            location?.trim()?.takeIf { it.isNotEmpty() }?.let { put("location", it) }
        }
        val intent = try { section8Journal.enqueueOrReuseEvent(owner, conversationId, payload) }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (e: Exception) { return Result.failure(e) }
        val reply = inSignedGateway(binding) {
            it.createEvent(conversationId, owner, title.trim(), startsAtIso, description, location, intent.clientId)
        }
        if (signedGatewayCurrent(binding) && (reply is PulseResult.Success ||
            reply is PulseResult.Failure && (reply.status in setOf(400, 403, 404) ||
                reply.status == 410 && reply.code == "calendar_creation_gone" && reply.receiptClientId == intent.clientId))) {
            section8Journal.confirm(owner, intent.clientId)
        }
        return signedGatewayResult(reply)
    }

    override suspend fun deleteEvent(eventId: String): Result<Unit> =
        signedCalendarRequest { client, owner -> client.deleteEvent(eventId, owner) }.map { Unit }

    override suspend fun rsvpEvent(eventId: String, status: String): Result<RsvpResultDto> =
        signedCalendarRequest { client, owner -> client.rsvpEvent(eventId, owner, status) }

    override suspend fun checkinEvent(eventId: String): Result<CheckinResultDto> =
        signedCalendarRequest { client, owner -> client.checkinEvent(eventId, owner) }

    override suspend fun reminders(dueOnly: Boolean): Result<RemindersPageDto> {
        val binding = captureSignedGateway()
            ?: return Result.failure(IllegalStateException("Return to the signed-in reminders account."))
        val local = reminderOwner
        val result = signedGatewayResult(inSignedGateway(binding) { it.reminders(binding.account.owner, dueOnly) })
        if (signedGatewayCurrent(binding)) result.onSuccess { page ->
            if (!dueOnly) runCatching {
                cachePut("reminders:${binding.account.owner}", PulseJson.encodeToString(RemindersPageDto.serializer(), page))
            }
            if (local != null && reminderOwner == local) {
                for (item in page.items) {
                    if (!signedGatewayCurrent(binding)) break
                    reminderEffects.schedule(local, item)
                }
                if (!dueOnly && page.reminderVersion == 1 && signedGatewayCurrent(binding)) {
                    reminderEffects.reconcileNative(local, page.items)
                }
            }
        }
        return result
    }

    override suspend fun createReminder(conversationId: String, messageId: String?, note: String?,
        remindAtIso: String): Result<ReminderItemDto> {
        val binding = captureSignedGateway()
            ?: return Result.failure(IllegalStateException("Return to the signed-in reminders account."))
        val owner = binding.account.owner
        val local = reminderOwner
        val payload = buildJsonObject {
            put("_gateway", binding.account.gateway)
            messageId?.takeIf { it.isNotBlank() }?.let { put("messageId", it) }
            note?.trim()?.takeIf { it.isNotEmpty() }?.let { put("note", it) }
            put("remindAtIso", remindAtIso)
        }
        val intent = try { section8Journal.enqueueOrReuseReminder(owner, conversationId, payload) }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (e: Exception) { return Result.failure(e) }
        val reply = inSignedGateway(binding) {
            it.createReminder(owner, conversationId, messageId, note, remindAtIso, intent.clientId)
        }
        if (signedGatewayCurrent(binding)) {
            if (reply is PulseResult.Success || reply is PulseResult.Failure && (reply.status in setOf(400,403,404) ||
                reply.status == 410 && reply.code == "reminder_creation_gone" && reply.receiptClientId == intent.clientId)) {
                section8Journal.confirm(owner, intent.clientId)
            }
            if (reply is PulseResult.Success && local != null && reminderOwner == local && signedGatewayCurrent(binding)) {
                reminderEffects.schedule(local, reply.value)
            }
        }
        return signedGatewayResult(reply)
    }

    private suspend fun resolveSignedReminder(reminderId: String, finishAlert: Boolean): Result<ReminderResolveDto> {
        val binding = captureSignedGateway()
            ?: return Result.failure(IllegalStateException("Return to the signed-in reminders account."))
        val local = reminderOwner
        val reply = inSignedGateway(binding) { it.resolveReminder(reminderId, binding.account.owner) }
        return signedGatewayResult(reply).mapCatching { ack ->
            check(ack.ok) { "Invalid reminder acknowledgement" }
            if (finishAlert && signedGatewayCurrent(binding) && local != null && reminderOwner == local) {
                reminderEffects.finish(local, reminderId)
            }
            ack
        }
    }

    override suspend fun resolveReminder(reminderId: String): Result<ReminderResolveDto> =
        resolveSignedReminder(reminderId, true)

    override suspend fun deleteReminder(reminderId: String): Result<Unit> {
        val binding = captureSignedGateway()
            ?: return Result.failure(IllegalStateException("Return to the signed-in reminders account."))
        val local = reminderOwner
        return signedGatewayResult(inSignedGateway(binding) { it.deleteReminder(reminderId, binding.account.owner) }).mapCatching {
            check(it.ok) { "Invalid reminder cancellation" }
            if (signedGatewayCurrent(binding) && local != null && reminderOwner == local) reminderEffects.finish(local, reminderId)
        }
    }

    override suspend fun acknowledgeReminderDelivery(reminderId: String): Result<ReminderResolveDto> =
        resolveSignedReminder(reminderId, false)

    override fun reminderDeliveryOwner(): app.pulse.domain.notify.ReminderOwner? = reminderOwner

    // R1-W2A - quick phrases (F-MS-29)

    override fun boundQuickPhrases(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun phrases(): Result<List<QuickPhrase>> =
                signedGatewayResult(inSignedGateway(binding) { it.phrases(owner) }).map { page ->
                    page.phrases.map { QuickPhrase(it.id, it.text, it.position, it.phraseRevision) }.sortedBy { it.position }
                }
            override suspend fun addPhrase(text: String): Result<QuickPhrase> =
                phraseWrite(binding, "phrase-create", "", text, null) { transport, clientId ->
                    transport.createPhrase(owner, text, clientId)
                }.map { phraseModel(requireNotNull(it.phrase)) }
            override suspend fun editPhrase(phrase: QuickPhrase, text: String): Result<QuickPhrase> =
                phraseWrite(binding, "phrase-edit", phrase.id, text, phrase.revision) { transport, clientId ->
                    transport.editPhrase(owner, phrase.id, text, phrase.revision, clientId)
                }.map { phraseModel(requireNotNull(it.phrase)) }
            override suspend fun deleteReviewedPhrase(phrase: QuickPhrase): Result<Unit> =
                phraseWrite(binding, "phrase-delete", phrase.id, null, phrase.revision) { transport, clientId ->
                    transport.deletePhrase(owner, phrase.id, clientId, phrase.revision)
                }.map { Unit }
        }
    }

    private fun phraseModel(phrase: app.pulse.protocol.QuickPhraseDto) =
        QuickPhrase(phrase.id, phrase.text, phrase.position, phrase.phraseRevision)

    private suspend fun <T> phraseWrite(binding: SignedGatewayBinding, kind: String, phrase: String, text: String?,
        revision: Long?, run: suspend (PulseApi, String) -> PulseResult<T>): Result<T> {
        val owner = binding.account.owner
        if (!signedGatewayCurrent(binding)) return Result.failure(IllegalStateException("Open the original signed-in phrases."))
        val payload = buildJsonObject {
            put("_gateway", binding.account.gateway)
            text?.trim()?.let { put("text", it) }
            revision?.let { put("revision", it) }
        }
        val intent = try { section8Journal.enqueueOrReusePhrase(owner, kind, phrase, payload) }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (e: Exception) { return Result.failure(e) }
        val reply = inSignedGateway(binding) { run(it, intent.clientId) }
        if (signedGatewayCurrent(binding) && (reply is PulseResult.Success ||
            reply is PulseResult.Failure && (reply.status in setOf(400,403,404) ||
                reply.status == 410 && reply.code == "phrase_operation_gone" && reply.receiptClientId == intent.clientId))) {
            section8Journal.confirm(owner, intent.clientId)
        }
        return signedGatewayResult(reply)
    }

    override suspend fun phrases(): Result<List<QuickPhrase>> =
        boundQuickPhrases()?.phrases() ?: Result.failure(IllegalStateException("Open the original signed-in phrases."))
    override suspend fun addPhrase(text: String): Result<QuickPhrase> =
        boundQuickPhrases()?.addPhrase(text) ?: Result.failure(IllegalStateException("Open the original signed-in phrases."))
    override suspend fun editPhrase(phrase: QuickPhrase, text: String): Result<QuickPhrase> =
        boundQuickPhrases()?.editPhrase(phrase, text) ?: Result.failure(IllegalStateException("Open the original signed-in phrases."))
    override suspend fun deleteReviewedPhrase(phrase: QuickPhrase): Result<Unit> =
        boundQuickPhrases()?.deleteReviewedPhrase(phrase) ?: Result.failure(IllegalStateException("Open the original signed-in phrases."))
    override suspend fun deletePhrase(phraseId: String): Result<Unit> =
        deleteReviewedPhrase(QuickPhrase(phraseId, ""))

    override fun boundRoomGames(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundRoomGames(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun createGame(conversationId: String, opponentId: String?): Result<GameMatchCreateResultDto> =
                createScopedGame(binding, conversationId, opponentId)
            override suspend fun games(conversationId: String): Result<GamesPageDto> =
                privateGameRead(inSignedGateway(binding) { it.games(conversationId, owner) })
            override suspend fun game(matchId: String): Result<GameDetailDto> =
                privateGameRead(inSignedGateway(binding) { it.game(matchId, owner) })
            override suspend fun moveReviewedGame(matchId: String, cell: Int, expected: Long?): Result<GameDetailDto> =
                signedGatewayResult(inSignedGateway(binding) { it.gameMove(matchId, owner, cell, expected) })
            override suspend fun joinReviewedGame(matchId: String, expected: Long?): Result<GameDetailDto> =
                signedGatewayResult(inSignedGateway(binding) { it.joinGame(matchId, owner, expected) })
            override suspend fun createTournament(conversationId: String, name: String): Result<TournamentCreateResultDto> =
                createScopedTournament(binding, conversationId, name)
            override suspend fun tournaments(conversationId: String): Result<TournamentsPageDto> =
                privateGameRead(inSignedGateway(binding) { it.tournaments(conversationId, owner) })
            override suspend fun tournament(tournamentId: String): Result<TournamentSummaryDto> =
                privateGameRead(inSignedGateway(binding) { it.tournament(tournamentId, owner) })
            override suspend fun closeReviewedTournament(tournamentId: String, expected: Long?): Result<TournamentSummaryDto> =
                signedGatewayResult(inSignedGateway(binding) { it.finishTournament(tournamentId, owner, expected) })
            override suspend fun joinReviewedTournament(tournamentId: String, expected: Long?): Result<TournamentJoinResultDto> =
                signedGatewayResult(inSignedGateway(binding) { it.joinTournament(tournamentId, owner, expected) })
        }
    }

    private fun <T> privateGameRead(reply: PulseResult<T>): Result<T> =
        if (reply is PulseResult.Failure && reply.kind in setOf(PulseResult.Failure.Kind.AUTH,
            PulseResult.Failure.Kind.FORBIDDEN, PulseResult.Failure.Kind.NOT_FOUND)) {
            Result.failure(app.pulse.domain.sync.PrivateGameUnavailableException(reply.message ?: "Private game is no longer available."))
        } else signedGatewayResult(reply)

    private fun <T> gameScopeUnavailable(): Result<T> =
        Result.failure(IllegalStateException("Reopen this game on the original signed-in gateway."))

    override suspend fun createGame(conversationId: String, opponentId: String?): Result<GameMatchCreateResultDto> =
        boundRoomGames()?.createGame(conversationId, opponentId) ?: gameScopeUnavailable()

    private suspend fun createScopedGame(binding: SignedGatewayBinding, conversationId: String, opponentId: String?): Result<GameMatchCreateResultDto> {
        val owner = binding.account.owner
        val opponent = opponentId?.trim()?.takeIf { it.isNotEmpty() }
        val intent = kotlinx.serialization.json.JsonArray(listOf(owner, "game", conversationId, opponent.orEmpty()).map { JsonPrimitive(it) }).toString()
        if (!signedGatewayCurrent(binding)) return gameScopeUnavailable()
        return roomCreation(intent,
            send = { id -> inSignedGateway(binding) { it.createGame(owner, conversationId, opponent, id) } },
            carrier = {
                check(signedGatewayCurrent(binding)) { "The original game gateway changed." }
                it.message
            }, scopeCurrent = { signedGatewayCurrent(binding) })
    }

    /** Persist the retry identity before POST; cache its confirmed carrier before
     * retiring it. Cancellation/storage failure leaves the same operation retryable. */
    private suspend fun <T> roomCreation(intent: String, send: suspend (String) -> PulseResult<T>, carrier: (T) -> app.pulse.protocol.ChatMessageDto?, scopeCurrent: () -> Boolean = { true }): Result<T> {
        return try {
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            check(scopeCurrent()) { "The original room gateway changed." }
            val id = prefsLocalStore.beginRoomCreation(intent)
            when (val result = send(id)) {
                is PulseResult.Success -> {
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    check(scopeCurrent()) { "The original room gateway changed." }
                    val message = requireNotNull(carrier(result.value)) { "Creation message is missing" }
                    upsertMessage(message.toDomain())
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    check(scopeCurrent()) { "The original room gateway changed." }
                    prefsLocalStore.finishRoomCreation(intent, id)
                    scheduleConversationsRefresh()
                    Result.success(result.value)
                }
                is PulseResult.Failure -> {
                    if (result.status == 410 && result.code == "creation_gone") {
                        if (result.receiptClientId != id) return Result.failure(IllegalStateException("Unconfirmed removal receipt; the original creation is still pending."))
                        // Proven delivered but removed: allow a later deliberate new creation.
                        // Unknown 410s or mismatched receipts must keep the retry identity.
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        prefsLocalStore.finishRoomCreation(intent, id)
                    }
                    Result.failure(IllegalStateException("${result.kind}: ${result.message}"))
                }
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            Result.failure(error)
        }
    }

    override suspend fun games(conversationId: String): Result<GamesPageDto> =
        boundRoomGames()?.games(conversationId) ?: gameScopeUnavailable()

    override suspend fun game(matchId: String): Result<GameDetailDto> =
        boundRoomGames()?.game(matchId) ?: gameScopeUnavailable()

    override suspend fun gameMove(matchId: String, cell: Int): Result<GameDetailDto> = moveReviewedGame(matchId, cell, null)
    override suspend fun joinGame(matchId: String): Result<GameDetailDto> = joinReviewedGame(matchId, null)

    override suspend fun moveReviewedGame(matchId: String, cell: Int, expected: Long?): Result<GameDetailDto> =
        boundRoomGames()?.moveReviewedGame(matchId, cell, expected) ?: gameScopeUnavailable()

    override suspend fun joinReviewedGame(matchId: String, expected: Long?): Result<GameDetailDto> =
        boundRoomGames()?.joinReviewedGame(matchId, expected) ?: gameScopeUnavailable()

    override suspend fun createTournament(conversationId: String, name: String): Result<TournamentCreateResultDto> =
        boundRoomGames()?.createTournament(conversationId, name) ?: gameScopeUnavailable()

    private suspend fun createScopedTournament(binding: SignedGatewayBinding, conversationId: String, name: String): Result<TournamentCreateResultDto> {
        val owner = binding.account.owner
        val normalized = name.trim()
        val intent = kotlinx.serialization.json.JsonArray(listOf(owner, "tournament", conversationId, normalized).map { JsonPrimitive(it) }).toString()
        return roomCreation(intent, send = { id -> inSignedGateway(binding) { it.createTournament(owner, conversationId, normalized, id) } },
            carrier = { it.message }, scopeCurrent = { signedGatewayCurrent(binding) })
    }

    override suspend fun tournaments(conversationId: String): Result<TournamentsPageDto> =
        boundRoomGames()?.tournaments(conversationId) ?: gameScopeUnavailable()

    override suspend fun tournament(tournamentId: String): Result<TournamentSummaryDto> =
        boundRoomGames()?.tournament(tournamentId) ?: gameScopeUnavailable()

    override suspend fun finishTournament(tournamentId: String): Result<TournamentSummaryDto> = closeReviewedTournament(tournamentId, null)
    override suspend fun joinTournament(tournamentId: String): Result<TournamentJoinResultDto> = joinReviewedTournament(tournamentId, null)

    override suspend fun closeReviewedTournament(tournamentId: String, expected: Long?): Result<TournamentSummaryDto> =
        boundRoomGames()?.closeReviewedTournament(tournamentId, expected) ?: gameScopeUnavailable()

    override suspend fun joinReviewedTournament(tournamentId: String, expected: Long?): Result<TournamentJoinResultDto> =
        boundRoomGames()?.joinReviewedTournament(tournamentId, expected) ?: gameScopeUnavailable()

    override suspend fun leaderboard(conversationId: String?): Result<LeaderboardPageDto> {
        if (conversationId.isNullOrBlank()) return Result.failure(IllegalStateException("Rankings are private to each room."))
        val binding = captureSignedGateway() ?: return gameScopeUnavailable()
        return privateGameRead(inSignedGateway(binding) { it.leaderboard(conversationId, binding.account.owner) })
    }

    private val walletSnapshotRequests = kotlinx.coroutines.sync.Mutex()
    private val personalTaskRequests = kotlinx.coroutines.sync.Mutex()

    private suspend fun <T> ownedHubSnapshot(prefix: String, serializer: kotlinx.serialization.KSerializer<T>,
        fetch: suspend (String) -> PulseResult<T>): Result<T> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        val result = fetch(owner)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (viewerId != owner || attachmentSession != epoch) throw kotlinx.coroutines.CancellationException("Hub account changed")
        return when (result) {
            is PulseResult.Success -> {
                try {
                    database.withTransaction {
                        if (viewerId != owner || attachmentSession != epoch) throw kotlinx.coroutines.CancellationException("Hub account changed")
                        wave7Dao.upsert(Wave7CacheEntity("$prefix:$owner", PulseJson.encodeToString(serializer, result.value), System.currentTimeMillis()))
                    }
                } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
                } catch (_: Exception) { /* A verified read can still be shown without offline caching. */ }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (viewerId != owner || attachmentSession != epoch) throw kotlinx.coroutines.CancellationException("Hub account changed")
                Result.success(result.value)
            }
            is PulseResult.Failure -> Result.failure(IllegalStateException("${result.kind}: ${result.message}"))
        }
    }

    override suspend fun wallet(): Result<WalletPageDto> {
        val epoch = attachmentSession
        return walletSnapshotRequests.withLock {
            if (attachmentSession != epoch) throw kotlinx.coroutines.CancellationException("Wallet account changed")
            ownedHubSnapshot("hub:wallet", WalletPageDto.serializer()) { api.wallet(it) }
        }
    }

    override suspend fun checkinWallet(): Result<CheckinWalletResultDto> =
        when (val r = api.checkinWallet(viewerId ?: "")) {
            is PulseResult.Success -> Result.success(r.value)
            is PulseResult.Failure -> Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
        }

    override suspend fun transferCoins(toUsername: String, amount: Long, note: String?): Result<TransferResultDto> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No wallet owner"))
        val handle = toUsername.trim().removePrefix("@").lowercase(java.util.Locale.ROOT)
        val normalizedNote = note.orEmpty().trim().take(140)
        val intent = kotlinx.serialization.json.JsonArray(listOf(owner, "transfer", handle, amount.toString(), normalizedNote).map { kotlinx.serialization.json.JsonPrimitive(it) }).toString()
        return walletMutation(intent) { id -> api.transferCoins(owner, handle, amount, normalizedNote, id) }
    }

    private suspend fun <T> walletMutation(intent: String, send: suspend (String) -> PulseResult<T>): Result<T> {
        return try {
            val id = prefsLocalStore.beginWalletOperation(intent)
            when (val result = send(id)) {
                is PulseResult.Success -> {
                    prefsLocalStore.finishWalletOperation(intent, id)
                    Result.success(result.value)
                }
                is PulseResult.Failure -> Result.failure(IllegalStateException("${result.kind}: ${result.message}"))
            }
        } catch (error: Exception) {
            if (error is kotlinx.coroutines.CancellationException) throw error
            Result.failure(error)
        }
    }

    override suspend fun swapRates(): Result<SwapPageDto> =
        when (val r = api.swapRates()) {
            is PulseResult.Success -> Result.success(r.value)
            is PulseResult.Failure -> Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
        }

    override suspend fun swap(direction: String, amount: Long): Result<SwapResultDto> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No wallet owner"))
        val intent = "swap:$owner:$direction:$amount"
        return walletMutation(intent) { id -> api.swap(owner, direction, amount, id) }
    }

    override fun boundPersonalTasks(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundPersonalTasks(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun hubTasks(): Result<HubTasksPageDto> = readPersonalTaskBoard(binding)
            override suspend fun cachedHubTasks(): HubTasksPageDto? = readCachedPersonalTasks(binding)
            override suspend fun createHubTask(title: String, status: String?): Result<HubTaskDto> =
                createScopedPersonalTask(binding, title, status)
            override suspend fun updateReviewedHubTask(task: HubTaskDto, title: String?, status: String?): Result<HubTaskDto> =
                personalTaskMutation(binding) { it.updateHubTask(task.id, owner, title, status, task.revision) }
            override suspend fun deleteReviewedHubTask(task: HubTaskDto): Result<Unit> =
                personalTaskMutation(binding) { it.deleteHubTask(task.id, owner, task.revision) }.map { Unit }

            override suspend fun updateHubTask(taskId: String, title: String?, status: String?): Result<HubTaskDto> =
                personalTaskMutation(binding) { it.updateHubTask(taskId, owner, title, status) }
            override suspend fun deleteHubTask(taskId: String): Result<Unit> =
                personalTaskMutation(binding) { it.deleteHubTask(taskId, owner) }.map { Unit }
        }
    }

    private fun <T> personalTaskScopeUnavailable(): Result<T> =
        Result.failure(IllegalStateException("Reopen Tasks on the original signed-in gateway."))

    private fun personalTaskCacheKey(binding: SignedGatewayBinding): String {
        val digest = java.security.MessageDigest.getInstance("SHA-256").digest(binding.account.gateway.toByteArray(Charsets.UTF_8))
            .joinToString("") { value -> "%02x".format(value.toInt() and 255) }
        return "hub:tasks:v3:${binding.account.owner}:$digest"
    }

    private suspend fun readPersonalTaskBoard(binding: SignedGatewayBinding): Result<HubTasksPageDto> =
        personalTaskRequests.withLock {
            if (!signedGatewayCurrent(binding)) return@withLock personalTaskScopeUnavailable()
            val reply = inSignedGateway(binding) { it.hubTasks(binding.account.owner) }
            if (!signedGatewayCurrent(binding)) return@withLock personalTaskScopeUnavailable()
            if (reply is PulseResult.Success) {
                try {
                    database.withTransaction {
                        if (!signedGatewayCurrent(binding)) throw kotlinx.coroutines.CancellationException("Tasks gateway changed")
                        wave7Dao.upsert(Wave7CacheEntity(personalTaskCacheKey(binding),
                            PulseJson.encodeToString(HubTasksPageDto.serializer(), reply.value), System.currentTimeMillis()))
                    }
                } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                catch (_: Exception) { /* A confirmed board can still be shown without an offline snapshot. */ }
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (signedGatewayCurrent(binding)) signedGatewayResult(reply) else personalTaskScopeUnavailable()
        }

    private suspend fun readCachedPersonalTasks(binding: SignedGatewayBinding): HubTasksPageDto? =
        personalTaskRequests.withLock {
            if (!signedGatewayCurrent(binding)) return@withLock null
            val page = wave7Dao.get(personalTaskCacheKey(binding))?.json?.let { raw ->
                runCatching { PulseJson.decodeFromString(HubTasksPageDto.serializer(), raw) }.getOrNull()
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            page?.takeIf { signedGatewayCurrent(binding) && it.userId == binding.account.owner &&
                it.tasks.all { row -> row.ownerId == binding.account.owner } }
        }

    private suspend fun <T> personalTaskMutation(binding: SignedGatewayBinding, send: suspend (PulseApi) -> PulseResult<T>): Result<T> =
        personalTaskRequests.withLock {
            try {
                if (!signedGatewayCurrent(binding)) return@withLock personalTaskScopeUnavailable()
                wave7Dao.delete(personalTaskCacheKey(binding))
                signedGatewayResult(inSignedGateway(binding, send))
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (error: Exception) { Result.failure(error) }
        }

    private suspend fun createScopedPersonalTask(binding: SignedGatewayBinding, title: String, status: String?): Result<HubTaskDto> {
        if (!signedGatewayCurrent(binding)) return personalTaskScopeUnavailable()
        val owner = binding.account.owner
        val normalized = title.trim()
        val lane = status ?: "todo"
        val payload = buildJsonObject { put("_gateway", binding.account.gateway); put("title", normalized); put("status", lane) }
        val intent = try { section8Journal.enqueueOrReusePersonalTask(owner, payload) }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (error: Exception) { return Result.failure(error) }
        return personalTaskMutation(binding) { client ->
            val reply = client.createHubTask(owner, normalized, lane, intent.clientId)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (signedGatewayCurrent(binding) && (reply is PulseResult.Success ||
                reply is PulseResult.Failure && (reply.status in setOf(400,403,404) ||
                    reply.status == 410 && reply.code == "task_creation_gone" && reply.receiptClientId == intent.clientId))) {
                section8Journal.confirm(owner, intent.clientId)
            }
            reply
        }
    }

    override suspend fun hubTasks(): Result<HubTasksPageDto> =
        boundPersonalTasks()?.hubTasks() ?: personalTaskScopeUnavailable()

    override suspend fun createHubTask(title: String, status: String?): Result<HubTaskDto> =
        boundPersonalTasks()?.createHubTask(title, status) ?: personalTaskScopeUnavailable()

    override suspend fun updateReviewedHubTask(task: HubTaskDto, title: String?, status: String?): Result<HubTaskDto> =
        boundPersonalTasks()?.updateReviewedHubTask(task, title, status) ?: personalTaskScopeUnavailable()

    override suspend fun deleteReviewedHubTask(task: HubTaskDto): Result<Unit> =
        boundPersonalTasks()?.deleteReviewedHubTask(task) ?: personalTaskScopeUnavailable()

    override suspend fun updateHubTask(taskId: String, title: String?, status: String?): Result<HubTaskDto> =
        boundPersonalTasks()?.updateHubTask(taskId, title, status) ?: personalTaskScopeUnavailable()

    override suspend fun deleteHubTask(taskId: String): Result<Unit> =
        boundPersonalTasks()?.deleteHubTask(taskId) ?: personalTaskScopeUnavailable()

    override suspend fun market(limit: Int?, cursor: String?): Result<MarketPageDto> = ownedAccountRequest { api.market(it, limit, cursor) }

    override suspend fun createListing(title: String, description: String?, price: Long): Result<MarketListingDto> {
        // Section 11 item 4: the listing identity is journaled BEFORE the
        // wire; a lost ACK replays the SAME clientId (the server answers with
        // the SAME listing, replayed:true) so the board can never grow a
        // duplicate row.
        val intent = runCatching {
            section8Journal.enqueue(viewerId ?: "", "market-create", "",
                kotlinx.serialization.json.buildJsonObject {
                    put("title", kotlinx.serialization.json.JsonPrimitive(title))
                    if (description != null) put("description", kotlinx.serialization.json.JsonPrimitive(description))
                    put("price", kotlinx.serialization.json.JsonPrimitive(price))
                })
        }.getOrNull()
        return when (val r = api.createListing(viewerId ?: "", title, description, price, intent?.clientId)) {
            is PulseResult.Success -> {
                intent?.let { section8Journal.confirm(viewerId ?: "", it.clientId) }
                Result.success(r.value)
            }
            is PulseResult.Failure -> {
                if (r.kind in PERMANENT_SECTION8_FAILURES) intent?.let { section8Journal.confirm(viewerId ?: "", it.clientId) }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }

    override suspend fun buyListing(listingId: String): Result<MarketBuyResultDto> =
        ownedAccountRequest { api.buyListing(listingId, it) }

    override suspend fun hubLogs(limit: Int, kind: String?): Result<HubLogsPageDto> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val epoch = attachmentSession
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        val response = api.hubLogs(owner, limit, kind)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (viewerId != owner || attachmentSession != epoch) throw kotlinx.coroutines.CancellationException("Activity account changed")
        return when (response) {
            is PulseResult.Success -> Result.success(response.value)
            is PulseResult.Failure -> Result.failure(IllegalStateException("${response.kind}: ${response.message}"))
        }
    }

    override suspend fun appInstallState(appId: String): Result<AppInstallStateDto> = ownedAccountRequest { api.appInstallState(appId, it) }

    /** Section 11 item 6: ONE batch snapshot replaces the per-app fan-out. */
    override suspend fun appInstalls(): Result<AppInstallsBatchDto> = ownedAccountRequest { api.appInstallsBatch(it) }

    override suspend fun installApp(appId: String): Result<AppInstallResultDto> = appConnectionMutation(appId, disconnect = false)
    override suspend fun uninstallApp(appId: String): Result<AppInstallResultDto> = appConnectionMutation(appId, disconnect = true)

    /** Section 11 item 8: the connect/disconnect identity is journaled BEFORE
     *  the wire; a lost ACK replays the SAME clientId (the server answers with
     *  the same snapshot + replayed:true) so a late retry can never override
     *  another device's newer toggle. */
    private suspend fun appConnectionMutation(appId: String, disconnect: Boolean): Result<AppInstallResultDto> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("No active account"))
        val intent = runCatching {
            section8Journal.enqueue(owner, if (disconnect) "app-disconnect" else "app-connect", appId,
                kotlinx.serialization.json.buildJsonObject { })
        }.getOrNull()
        return when (val r = if (disconnect) api.uninstallApp(appId, owner, intent?.clientId)
                            else api.installApp(appId, owner, intent?.clientId)) {
            is PulseResult.Success -> {
                intent?.let { section8Journal.confirm(owner, it.clientId) }
                Result.success(r.value)
            }
            is PulseResult.Failure -> {
                if (r.kind in PERMANENT_SECTION8_FAILURES) intent?.let { section8Journal.confirm(owner, it.clientId) }
                Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
            }
        }
    }
    override suspend fun appCommunity(appId: String): Result<AppCommunityDto> = ownedAccountRequest { api.appCommunity(appId, it) }
    override suspend fun joinAppCommunity(appId: String): Result<AppCommunityDto> = ownedAccountRequest { api.joinAppCommunity(appId, it) }

    // Wave 7 read-through snapshot cache (story_cache precedent): network
    // success overwrites the blob, network failure serves the last good page.

    private suspend fun cachePut(key: String, json: String) {
        runCatching { wave7Dao.upsert(Wave7CacheEntity(key = key, json = json, updatedAt = System.currentTimeMillis())) }
    }

    private suspend fun cacheGet(key: String): String? =
        runCatching { wave7Dao.get(key)?.json }.getOrNull()

    /** Read the cached wallet page without hitting the network. */
    override suspend fun cachedWallet(): WalletPageDto? {
        val owner = viewerId ?: return null
        val epoch = attachmentSession
        val page = cacheGet("hub:wallet:$owner")?.let { runCatching { PulseJson.decodeFromString(WalletPageDto.serializer(), it) }.getOrNull() }
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        return page?.takeIf { viewerId == owner && attachmentSession == epoch && it.wallet.userId == owner }
    }

    override suspend fun cachedHubTasks(): HubTasksPageDto? =
        boundPersonalTasks()?.cachedHubTasks()

    /** Read cached reminders (due badge survives cold start). */
    override suspend fun cachedReminders(): RemindersPageDto? =
        cacheGet("reminders:${viewerId ?: "anon"}")?.let { blob ->
            runCatching { PulseJson.decodeFromString(RemindersPageDto.serializer(), blob) }.getOrNull()
        }

    // Wave 6 - social graph & discovery

    override suspend fun userProfile(userId: String): Result<UserProfile> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to view this profile."))
        val reply = inSignedGateway(binding) { it.fullUser(userId, binding.account.owner) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(reply).map { it.toUserProfile() }
    }

    override suspend fun uploadReviewedProfilePhoto(dataUrl: String): Result<String> {
        val binding = captureSignedGateway()
            ?: return Result.failure(IllegalStateException("Sign in to change your profile photo."))
        val prefix = "data:image/jpeg;base64,"
        if (!dataUrl.startsWith(prefix) || dataUrl.length > prefix.length + 4_500_000) {
            return Result.failure(IllegalArgumentException("Choose a smaller profile photo."))
        }
        val bytes = try {
            android.util.Base64.decode(dataUrl.substring(prefix.length), android.util.Base64.DEFAULT)
        } catch (invalid: IllegalArgumentException) {
            return Result.failure(invalid)
        }
        val key = java.util.UUID.randomUUID().toString()
        val response = inSignedGateway(binding) { it.uploadMedia(dataUrl, key) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(response).mapCatching { upload ->
            check(upload.receipt?.matches(binding.account.owner, key, "image/jpeg", bytes) == true) {
                "Photo upload could not be confirmed."
            }
            val path = requireNotNull(upload.filePath).removePrefix("/api/uploads/")
            check(path.matches(Regex("[0-9a-f]{32}[.]jpg"))) { "Photo path could not be confirmed." }
            "/api/uploads/" + path
        }
    }

    override suspend fun patchProfile(patch: ProfilePatch): Result<UserProfile> =
        Result.failure(IllegalStateException("Review this profile before editing."))

    override suspend fun patchReviewedProfile(patch: ProfilePatch, reviewed: ProfilePatch): Result<UserProfile> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to edit your profile."))
        val owner = binding.account.owner
        val (latest, confirmedRevision) = signedGatewayResult(inSignedGateway(binding) { it.profileWriteBasis(owner) })
            .getOrElse { return Result.failure(it) }
        requireSignedRoomRead(binding)
        val revision = confirmedRevision
            ?: return Result.failure(IllegalStateException("The current profile could not be reviewed."))
        val expected = patch.reviewedAgainst(latest.toUserProfile())
        if (patch == ProfilePatch() || reviewed != expected) {
            return Result.failure(app.pulse.domain.model.ProfileReviewConflict())
        }
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        val fields = buildJsonObject {
            patch.name?.let { put("name", it) }
            patch.about?.let { put("about", it) }
            patch.color?.let { put("color", it) }
            // The uploads route returns a bare filename; the users PATCH route
            // only accepts a server-managed "/api/uploads/<file>" path (the
            // web prefixes before PATCHing). "" = clear stays untouched.
            patch.avatar?.let { put("avatar", normalizeUploadPath(it)) }
            patch.coverImage?.let { put("coverImage", normalizeUploadPath(it)) }
            patch.statusEmoji?.let { put("statusEmoji", it) }
            patch.statusText?.let { put("statusText", it) }
            // username is "explicit key" on the wire: null = untouched, "" = clear.
            patch.username?.let { put("username", it) }
            put("_gateway", binding.account.gateway)
            put("_revision", revision)
        }
        // Section 13 item 9 - the intent is durable BEFORE the wire and the SAME
        // clientId rides every attempt: a lost ACK replays the identical
        // instructions after a process death (flushSection8Intents), the server
        // answers with its stored receipt or re-applies idempotently.
        val intent = database.withTransaction {
            requireSignedRoomRead(binding)
            val existing = section8Journal.pending(owner).lastOrNull {
                it.kind == "profile-patch" && it.targetId == owner && it.payload == fields.toString()
            }
            (existing ?: section8Journal.enqueue(owner, "profile-patch", owner, fields)).also { requireSignedRoomRead(binding) }
        }
        val body = section8Journal.toProfilePatchBody(intent)
        val response = inSignedGateway(binding) { it.patchUser(owner, body, revision) }
        requireSignedRoomRead(binding)
        suspend fun retire() = database.withTransaction {
            requireSignedRoomRead(binding)
            section8Journal.confirm(owner, intent.clientId)
            requireSignedRoomRead(binding)
        }
        return when (val r = response) {
            is PulseResult.Success -> if (r.value.user.id == owner) {
                retire()
                val current = r.value.currentRevision
                if (current != null && current != r.value.revision) {
                    eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
                    return Result.failure(app.pulse.domain.model.ProfileReviewConflict())
                }
                Log.i(TAG, "profile revision ${r.value.revision} (replayed=${r.value.replayed == true})")
                Result.success(r.value.user.toUserProfile()).also { eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged) }
            } else Result.failure(IllegalStateException("Profile response did not match this account"))
            is PulseResult.Failure -> {
                // A permanent refusal (durable-identity mismatch, taken handle,
                // malformed field) can never succeed on replay - drop the intent
                // honestly; the wire's verbatim copy reaches the caller.
                if (r.kind in PERMANENT_SECTION8_FAILURES || r.status in setOf(400, 409)) {
                    retire()
                }
                Result.failure(
                    if (r.code == "profile_review_changed") app.pulse.domain.model.ProfileReviewConflict()
                    else OnboardingError.of(r).takeIf { r.status == 400 || r.status == 409 }
                        ?: IllegalStateException("${r.kind}: ${r.message}"),
                )
            }
        }
    }

    private fun <T> anuxevePreview(result: PulseResult<T>): Result<T?> = when (result) {
        is PulseResult.Success -> Result.success(result.value)
        is PulseResult.Failure -> if (result.status == 404) Result.success(null)
            else Result.failure(PulseApiException(result.kind.name, result.message ?: "Social preview unavailable",
                result.status, result.retryAfter, result.code))
    }
    private suspend fun <T> signedConnectionPreview(request: suspend (PulseApi, String) -> PulseResult<T>): Result<T?> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in first"))
        val result = inSignedGateway(binding) { request(it, binding.account.owner) }
        requireSignedRoomRead(binding)
        return anuxevePreview(result)
    }

    override suspend fun anuxevePair(peerId: String): Result<app.pulse.protocol.AnuxevePairDto?> =
        signedConnectionPreview { bound, owner -> bound.anuxevePair(owner, peerId) }

    private fun connectionRecoveryDigest(value:String):String =
        java.security.MessageDigest.getInstance("SHA-256").digest(value.encodeToByteArray())
            .joinToString("") { "%02x".format(it.toInt() and 0xff) }

    private fun connectionRecoveryDirectory(binding:SignedGatewayBinding):java.io.File {
        val account=binding.account
        val scope="${account.owner.length}:${account.owner}${account.gateway}"
        return java.io.File(context.noBackupFilesDir,"connection-recovery/${connectionRecoveryDigest(scope)}")
    }

    private suspend fun <T> withConnectionRecovery(binding:SignedGatewayBinding,peer:String,run:(ConnectionRecoveryJournal)->T):T =
        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO){
            check(signedGatewayCurrent(binding))
            val file=java.io.File(connectionRecoveryDirectory(binding),connectionRecoveryDigest(peer)+".json")
            val result=run(ConnectionRecoveryJournal(file))
            check(signedGatewayCurrent(binding))
            result
        }

    override suspend fun pendingConnectionRecovery(peer:String?,afterPeer:String?):Result<app.pulse.protocol.ConnectionRecoveryIntent?> = try {
        val binding=checkNotNull(captureSignedGateway())
        val pending=if(peer!=null)withConnectionRecovery(binding,peer){it.pending()} else
            kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO){
                val dir=connectionRecoveryDirectory(binding)
                val after=afterPeer?.let(::connectionRecoveryDigest)
                val next=dir.listFiles().orEmpty().asSequence()
                    .filter{it.isFile&&it.name.matches(Regex("[a-f0-9]{64}[.]json"))&&it.nameWithoutExtension!=after}
                    .sortedWith(compareBy<java.io.File>{after!=null&&it.nameWithoutExtension<after}.thenBy{it.name})
                    .mapNotNull{file->
                        try{ConnectionRecoveryJournal(file).pending()?.takeIf{file.name==connectionRecoveryDigest(it.peer)+".json"}}
                        catch(_:java.io.IOException){null}
                        catch(_:IllegalStateException){null}
                        catch(_:kotlinx.serialization.SerializationException){null}
                    }.firstOrNull()
                check(signedGatewayCurrent(binding));next
            }
        Result.success(pending)
    }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
     catch(error:Exception){Result.failure(error)}

    override suspend fun resolveConnectionRecovery(intent:app.pulse.protocol.ConnectionRecoveryIntent,retry:Boolean,cancel:Boolean,
        owns:()->Boolean):Result<app.pulse.protocol.ConnectionRecoveryOutcome> = try {
        val binding=checkNotNull(captureSignedGateway())
        check(owns()&&withConnectionRecovery(binding,intent.peer){it.pending()}==intent)
        val choice=intent.copy(cancelRequested=intent.cancelRequested||cancel)
        if(cancel)withConnectionRecovery(binding,intent.peer){it.record(choice)}
        val owner=binding.account.owner
        val observed=signedGatewayResult(inSignedGateway(binding){it.anuxevePair(owner,intent.peer)}).getOrThrow()
        if(!owns())throw kotlinx.coroutines.CancellationException("Connection review retired")
        val current=if(!choice.matches(observed)&&!choice.superseded(observed)&&(retry||cancel)&&
            observed.recoveryFence==choice.reviewedFence) {
            signedGatewayResult(inSignedGateway(binding){it.anuxeveChange(owner,choice.peer,choice.action,choice.revision,
                choice.operationId,choice.reviewedFence,choice.cancelRequested){owns()&&signedGatewayCurrent(binding)}}).getOrThrow()
        }else observed
        val result=when {
            choice.matches(current)&&current.operation?.cancelled==true -> app.pulse.protocol.ConnectionRecoveryOutcome.CANCELLED
            choice.matches(current) -> app.pulse.protocol.ConnectionRecoveryOutcome.APPLIED
            choice.superseded(current) -> app.pulse.protocol.ConnectionRecoveryOutcome.SUPERSEDED
            else -> app.pulse.protocol.ConnectionRecoveryOutcome.PENDING
        }
        if(result!=app.pulse.protocol.ConnectionRecoveryOutcome.PENDING)withConnectionRecovery(binding,intent.peer){it.remove(choice)}
        Result.success(result)
    }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
     catch(error:Exception){Result.failure(error)}

    override suspend fun anuxeveChange(peerId:String,action:String,revision:Long,modern:Boolean,owns:()->Boolean) =
        changeReviewedPair(peerId,action,revision,modern,null,owns)
    override suspend fun anuxeveChangeWithTree(peerId:String,action:String,revision:Long,
        tree:app.pulse.domain.repository.ProfileTreeAccess,owns:()->Boolean) =
        changeReviewedPair(peerId,action,revision,true,tree as? app.pulse.data.remote.NativeProfileTreeAccess,owns)

    private suspend fun changeReviewedPair(peerId:String,action:String,revision:Long,modern:Boolean,
        tree:app.pulse.data.remote.NativeProfileTreeAccess?,owns:()->Boolean):
        Result<app.pulse.protocol.AnuxevePairDto> = try {
        val binding=checkNotNull(captureSignedGateway())
        val owner=binding.account.owner
        check(owns())
        val reviewed=if(modern) signedGatewayResult(inSignedGateway(binding){it.anuxevePair(owner,peerId)}).getOrThrow() else null
        check(owns()&&(reviewed==null||reviewed.revision==revision)){"The connection changed. Review the current request."}
        val id=if(modern)java.util.UUID.randomUUID().toString() else null
        val intent=if(id!=null)reviewed?.recoveryFence?.let{app.pulse.protocol.ConnectionRecoveryIntent(peerId,action,revision,it,id)} else null
        if(intent!=null)withConnectionRecovery(binding,peerId){it.record(intent)}
        if(!owns())throw kotlinx.coroutines.CancellationException("Connection review retired")
        val post=if(tree!=null && intent!=null && reviewed?.connectionOperationVersion==1)
            kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.Main.immediate) {
                if (owns() && signedGatewayCurrent(binding))
                    tree.beginResidentPost(binding.account.gateway,owner,binding.credential,action,reviewed.state) else null
            } else null
        if(post!=null && !owns())throw kotlinx.coroutines.CancellationException("Connection review retired")
        val outcome=inSignedGateway(binding){api->api.postReviewedConnection(owner,peerId,action,revision,id,
            intent?.reviewedFence,false,post){owns()&&signedGatewayCurrent(binding)}}
        requireSignedRoomRead(binding)
        val result=signedGatewayResult(outcome)
        if(intent!=null&&result.getOrNull()?.let(intent::matches)==true)withConnectionRecovery(binding,peerId){it.remove(intent)}
        result.mapCatching { receipt ->
            check(receipt.operation?.cancelled != true &&
                app.pulse.protocol.AnuxeveSocialWire.confirmsTransition(receipt, action, revision)) {
                "The connection change was not confirmed."
            }
            receipt
        }.onSuccess{
            if (post!=null) kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.Main.immediate) {
                if (owns() && signedGatewayCurrent(binding)) tree?.settleResidentPost(post)
            }
            retireProfileAudience();eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
        }
    } catch (cancelled: kotlinx.coroutines.CancellationException) {
        throw cancelled
    } catch (error: Exception) {
        Result.failure(error)
    }

    override suspend fun anuxeveAutoAcceptRules(after: String): Result<app.pulse.protocol.AnuxeveAutoAcceptPageDto?> =
        signedConnectionPreview { bound, owner -> bound.anuxeveAutoAcceptRules(owner, after) }

    override suspend fun setAnuxeveAutoAcceptRule(peerId:String,signal:String,revision:Long,modern:Boolean,owns:()->Boolean):
        Result<app.pulse.protocol.AnuxeveAutoAcceptRuleDto?> {
        val binding=captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in first"))
        if(!owns())return Result.failure(IllegalStateException("Auto-accept review changed"))
        return anuxevePreview(inSignedGateway(binding) { api ->
            api.setAnuxeveAutoAcceptRule(binding.account.owner,peerId,signal,revision,modern){owns()&&signedGatewayCurrent(binding)}
        }).onSuccess { if(it!=null)eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged) }
    }

    override suspend fun anuxeveConnections(after: String): Result<app.pulse.protocol.AnuxeveConnectionsDto?> =
        signedConnectionPreview { bound, owner -> bound.anuxeveConnections(owner, after) }

    override suspend fun anuxeveConnectionPreferences(): Result<app.pulse.protocol.AnuxeveConnectionPreferencesDto?> =
        signedConnectionPreview { bound, owner -> bound.anuxeveConnectionPreferences(owner) }

    override suspend fun setAnuxeveConnectionPreferences(revision:Long,preferred:String?,spark:Boolean?,flare:Boolean?,limit:Int?,
        modern:Boolean,owns:()->Boolean):Result<app.pulse.protocol.AnuxeveConnectionPreferencesDto?> {
        val binding=captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in first"))
        if(!owns())return Result.failure(IllegalStateException("Connection preference review changed"))
        return anuxevePreview(inSignedGateway(binding){api->
            api.setAnuxeveConnectionPreferences(binding.account.owner,revision,preferred,spark,flare,limit,modern){
                owns()&&signedGatewayCurrent(binding)
            }
        }).onSuccess{if(it!=null)eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)}
    }

    override suspend fun anuxeveIncomingSparkCount(): Result<Int?> =
        signedConnectionPreview { bound, owner -> bound.anuxeveIncomingSparkCount(owner) }

    override suspend fun anuxeveOutgoingSparks(after: String): Result<app.pulse.protocol.AnuxeveConnectionsDto?> =
        signedConnectionPreview { bound, owner -> bound.anuxeveOutgoingSparks(owner, after) }

    override suspend fun anuxeveIncomingSparks(after: String): Result<app.pulse.protocol.AnuxeveConnectionsDto?> =
        signedConnectionPreview { bound, owner -> bound.anuxeveIncomingSparks(owner, after) }

    override suspend fun anuxeveTree(): Result<app.pulse.protocol.AnuxeveTreeDto?> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("Sign in first"))
        return anuxevePreview(api.anuxeveTree(owner))
    }

    override suspend fun starlinkGraph(storyId: String, candidateCursor: String?): Result<app.pulse.protocol.StarlinkGraph?> =
        boundStoryComposer()?.starlinkGraph(storyId, candidateCursor) ?: storyScopeUnavailable()

    override suspend fun openLinkedStory(rootId: String, targetId: String, authorId: String): Result<StoryItem> =
        boundStoryComposer()?.openLinkedStory(rootId, targetId, authorId) ?: storyScopeUnavailable()

    private suspend fun openBoundLinkedStory(scope: SignedGatewayBinding, rootId: String, targetId: String,
        authorId: String): Result<StoryItem> {
        return when (val response = inSignedGateway(scope) { it.openLinkedStory(scope.account.owner, rootId, targetId, authorId) }) {
            is PulseResult.Success -> runCatching {
                val item = response.value
                val expiry = isoToEpochMs(item.expiresAt)
                check(expiry != null && expiry > System.currentTimeMillis()) { "Story unavailable." }
                checkNotNull(item.toStoryItem())
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
        }
    }

    override suspend fun starlinkChange(storyId:String,targetId:String,linked:Boolean,expected:Boolean,reviewed:String?,stillVisible:()->Boolean):
        Result<app.pulse.protocol.StarlinkGraph> =
        boundStoryComposer()?.starlinkChange(storyId,targetId,linked,expected,reviewed,stillVisible) ?: storyScopeUnavailable()

    // Live and periodic recovery share one sweep and checkpoint. A page may
    // replay after a crash, but cannot be skipped before every purge commits.
    private val retirementSweepMutex = Mutex()
    private suspend fun reconcileDmReceiptPage(
        owner: String, epoch: String, binding: SignedGatewayBinding? = captureSignedGateway(),
        allowed: () -> Boolean = { true },
    ): Boolean = retirementSweepMutex.withLock {
        if (binding == null || binding.account.owner != owner || binding.account.epoch != epoch) return@withLock false
        val gateway = binding.account.gateway
        val go = goLiveMode
        val key = "retirement-receipts:v1|" + recoveryKey(owner, gateway, go, "")
        fun currentGateway(): Boolean {
            requireSignedRoomRead(binding)
            if (!allowed()) throw kotlinx.coroutines.CancellationException("Retirement recovery scope changed")
            return goLiveMode == go
        }
        try {
            if (!currentGateway()) return@withLock false
            val after = wave7Dao.get(key)?.json.orEmpty()
            val response = inSignedGateway(binding) { it.anuxeveDmReceipts(owner, after) }
            if (!currentGateway()) return@withLock false
            when (response) {
                is PulseResult.Success -> {
                    for (receipt in response.value.receipts) {
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        if (!currentGateway()) return@withLock false
                        retireDm(receipt, owner, epoch, binding)
                    }
                    if (!currentGateway()) return@withLock false
                    val next = response.value.nextCursor
                    // Receipts are ordered by room ID, not commit sequence.
                    // Revisit the start after each full pass for late retirements.
                    database.withTransaction {
                        check(currentGateway())
                        if (next == null) wave7Dao.delete(key)
                        else wave7Dao.upsert(Wave7CacheEntity(key, next, System.currentTimeMillis()))
                        check(currentGateway())
                    }
                    if (!currentGateway()) return@withLock false
                    next != null
                }
                is PulseResult.Failure -> {
                    if (go && after.isNotEmpty() && response.status == 400 &&
                        response.message == "Invalid retirement cursor.") database.withTransaction {
                            check(currentGateway())
                            if (wave7Dao.get(key)?.json == after) wave7Dao.delete(key)
                            check(currentGateway())
                        }
                    false
                }
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            Log.w(TAG, "Retirement receipt reconciliation deferred", error)
            false
        }
    }
    override fun observeRetiredDm(room: String): Flow<Boolean> =
        wave7Dao.observe(retiredDmKey(room)).map { it != null }.distinctUntilChanged()

    private fun retiredDmKey(room:String)="anuxeve-retired-dm:v1|"+room
    private suspend fun dmRetired(room:String)=
        app.pulse.domain.model.PulseDemo.isDemoConversation(room) || wave7Dao.get(retiredDmKey(room))!=null
    private suspend fun purgeRetiredSavedIntents(owner: String, room: String) {
        val prefix = savedIntentPrefix(owner)
        var after = ""
        while (true) {
            val keys = wave7Dao.savedVersionKeys(prefix, after)
            for (key in keys) {
                val row = wave7Dao.get(key) ?: continue
                val intent = runCatching { decodeSavedIntent(row) }.getOrNull() ?: continue
                if (intent.owner != owner) continue
                val target = intent.conversationId.ifEmpty { messageDao.byId(intent.messageId)?.conversationId.orEmpty() }
                if (target == room) {
                    wave7Dao.delete(key)
                    wave7Dao.delete("saved-head:v1|$owner|${intent.messageId}")
                }
            }
            if (keys.size < 100) break
            after = keys.last()
        }
    }
    private suspend fun retireDm(
        receipt: app.pulse.protocol.AnuxeveDmDeletion, owner: String, epoch: String, binding: SignedGatewayBinding? = null,
    ) {
        fun requireScope() {
            requireConversationOwner(owner, epoch)
            if (binding != null) requireSignedRoomRead(binding)
        }
        requireScope()
        require(receipt.state=="deleted"&&receipt.viewerId==owner)
        val room=receipt.conversationId
        if(dmRetired(room))return
        conversationSnapshots.invalidate(room)
        inboxRefreshVersion.incrementAndGet()
        val purged=messageCacheMutex.withLock{
            val committed=database.withTransaction{
                requireScope()
                // A foreground confirmation and background sweep can deliver
                // the same receipt; only the first local purge publishes it.
                if(dmRetired(room))return@withTransaction false
                wave7Dao.upsert(app.pulse.data.local.Wave7CacheEntity(retiredDmKey(room),requireNotNull(receipt.deletedAt),System.currentTimeMillis()))
                // Remove cached rows and pending sends from the retired room.
                wave7Dao.delete(composerTreatmentKey(owner, api.recoveryGateway(), room))
                savedDao.deleteForRetiredDm(room)
                database.attachmentDraftDao().deleteForRetiredDm(room)
                attachmentConsumptionDao.deleteForRetiredDm(room)
                purgeRetiredLocalEdits(owner,room)
                purgeRetiredSavedIntents(owner,room)
                outboxDao.deleteForRetiredDm(room)
                messageDao.deleteForRetiredDm(room)
                topicDao.deleteByConversation(room)
                draftDao.deleteForRetiredDm(room,"thread-draft:v1|"+room.length+":"+room+"|")
                recordingJournalDao.cancelForRetiredDm(room,System.currentTimeMillis())
                composerJournal.purgeRetiredRoom(owner,room)
                scheduledJournal.purgeRetiredRoom(owner,room)
                conversationDao.delete(room)
                requireScope()
                true
            }
            if(committed)messageCacheChanges.value=messageEventClock.incrementAndGet()
            committed
        }
        if(!purged)return
        requireScope()
        eventsBus.tryEmit(PulseEvent.PrivateFeedsChanged)
        scheduleConversationsRefresh()
    }
    override fun boundDmDeletion():PulseRepository? {
        val binding=captureSignedGateway() ?: return null
        return object:PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey():String?=binding.account.epoch.takeIf{signedGatewayCurrent(binding)}
            override fun boundDmDeletion():PulseRepository?=this.takeIf{signedGatewayCurrent(binding)}
            override suspend fun anuxeveDmDeletion(room:String)=readScopedDmDeletion(binding,room)
            override suspend fun anuxeveDeleteDm(snapshot:app.pulse.protocol.AnuxeveDmDeletion,stillReviewed:()->Boolean)=
                retireReviewedDm(binding,snapshot,stillReviewed)
        }
    }

    override suspend fun anuxeveDmDeletion(room: String): Result<app.pulse.protocol.AnuxeveDmDeletion?> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in first"))
        return readScopedDmDeletion(binding, room)
    }

    private suspend fun readScopedDmDeletion(binding: SignedGatewayBinding, room: String):
        Result<app.pulse.protocol.AnuxeveDmDeletion?> {
        val owner = binding.account.owner
        val epoch = binding.account.epoch
        if (room.startsWith("g_") || app.pulse.domain.model.PulseDemo.isDemoConversation(room)) {
            return Result.success(null)
        }
        val result = anuxevePreview(inSignedGateway(binding) { it.anuxeveDmDeletion(owner, room) })
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        requireSignedRoomRead(binding)
        result.getOrNull()?.takeIf { it.state == "deleted" }?.let { retireDm(it, owner, epoch, binding) }
        return result
    }

    private suspend fun retireReviewedDm(binding:SignedGatewayBinding,snapshot:app.pulse.protocol.AnuxeveDmDeletion,
        stillReviewed:()->Boolean):Result<app.pulse.protocol.AnuxeveDmDeletion> {
        val owner = binding.account.owner
        val epoch = binding.account.epoch
        val room = snapshot.conversationId
        if (snapshot.viewerId != owner || snapshot.state != "active" || snapshot.eligible != true ||
            room.startsWith("g_") || app.pulse.domain.model.PulseDemo.isDemoConversation(room) ||
            !signedGatewayCurrent(binding)||!foregroundProcess()||!stillReviewed()) {
            return Result.failure(IllegalStateException("Review deletion in the original direct chat."))
        }
        val response = inSignedGateway(binding) {
            if (!foregroundProcess()||!stillReviewed()) PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,
                "Review deletion in the original direct chat.")
            else it.anuxeveDeleteDm(owner, snapshot)
        }
        requireSignedRoomRead(binding)
        return when (response) {
            is PulseResult.Success -> {
                retireDm(response.value, owner, epoch, binding)
                Result.success(response.value)
            }
            is PulseResult.Failure -> {
                // No destructive replay, and no fallback on a new account,
                // gateway or credential. An exact canonical receipt may prove
                // retirement even when the original reply was lost.
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                val retired = if (response.status in setOf(400, 401, 403, 404)) null
                    else readScopedDmDeletion(binding, room).getOrNull()?.takeIf { it.state == "deleted" }
                requireSignedRoomRead(binding)
                if (retired != null) Result.success(retired)
                else Result.failure(IllegalStateException(response.message ?: "Deletion not confirmed."))
            }
        }
    }
    override fun globalChatScope(): PulseRepository.GlobalChatScope? {
        val scope = pushRegistrationScope() ?: return null
        val credential = sessionTokenStore.cached?.takeIf { it.isNotBlank() } ?: return null
        val fingerprint = java.security.MessageDigest.getInstance("SHA-256").digest(credential.encodeToByteArray())
        return PulseRepository.GlobalChatScope(scope.owner, scope.epoch, scope.gateway,
            android.util.Base64.encodeToString(fingerprint, android.util.Base64.NO_WRAP))
    }

    private suspend fun <T> inGlobalChatScope(
        scope: PulseRepository.GlobalChatScope,
        mayDispatch: () -> Boolean,
        request: suspend (PulseApi) -> PulseResult<T>,
    ): PulseResult<T> = inBoundGateway(scope.gateway, { globalChatScope() == scope }) { signed ->
        // The gateway wrapper may suspend loading credentials. Check the
        // exact Contacts visit after that, immediately before the existing call.
        if (mayDispatch()) request(signed)
        else PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, "Reopen Global Chat to review this action.")
    }

    private suspend fun <T> inBoundGateway(
        gateway: String,
        ownsScope: () -> Boolean,
        request: suspend (PulseApi) -> PulseResult<T>,
    ): PulseResult<T> {
        val unavailable = PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, "Return to the original signed-in gateway.")
        if (!ownsScope()) return unavailable
        val credential = sessionTokenStore.load()?.takeIf { it.isNotBlank() } ?: return unavailable
        fun current() = ownsScope() && sessionTokenStore.cached == credential
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!current()) return unavailable
        val outcome = api.withBoundGateway(gateway, credential, ::current, request)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        return if (current()) outcome else unavailable
    }

    override suspend fun anuxeveGlobalPage(scope: PulseRepository.GlobalChatScope, before: String,
        known: app.pulse.protocol.AnuxeveGlobalPage?, mayDispatch: () -> Boolean): Result<app.pulse.protocol.AnuxeveGlobalPage?> =
        anuxevePreview(inGlobalChatScope(scope, mayDispatch) { it.anuxeveGlobalPage(scope.owner, before, known) })

    override suspend fun globalMembership(scope:PulseRepository.GlobalChatScope,mayDispatch:()->Boolean) =
        signedGatewayResult(inGlobalChatScope(scope, mayDispatch) { it.globalMembership(scope.owner) })

    override suspend fun changeGlobalMembership(scope:PulseRepository.GlobalChatScope,intent:app.pulse.protocol.GlobalMembershipIntent,cancel:Boolean,
        mayDispatch:()->Boolean) =
        signedGatewayResult(inGlobalChatScope(scope, mayDispatch) { it.changeGlobalMembership(scope.owner,intent,cancel) })

    private suspend fun <T> withGlobalMembershipJournal(scope:PulseRepository.GlobalChatScope, action:(GlobalMembershipJournal)->T):T =
        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            check(globalChatScope()==scope) { "Global Chat account changed." }
            val key = "${scope.owner.length}:${scope.owner}${scope.gateway}"
            val digest = java.security.MessageDigest.getInstance("SHA-256").digest(key.encodeToByteArray())
                .joinToString("") { "%02x".format(it.toInt() and 0xff) }
            val result = action(GlobalMembershipJournal(java.io.File(context.noBackupFilesDir, "global-membership/$digest.json")))
            check(globalChatScope()==scope) { "Global Chat account changed." }
            result
        }

    override suspend fun pendingGlobalMembership(scope:PulseRepository.GlobalChatScope) =
        withGlobalMembershipJournal(scope) { it.pending() }

    override suspend fun recordGlobalMembership(scope:PulseRepository.GlobalChatScope,intent:app.pulse.protocol.GlobalMembershipIntent) =
        withGlobalMembershipJournal(scope) { it.record(intent) }

    override suspend fun forgetGlobalMembership(scope:PulseRepository.GlobalChatScope,intent:app.pulse.protocol.GlobalMembershipIntent) =
        withGlobalMembershipJournal(scope) { it.remove(intent) }

    override suspend fun anuxeveGlobalAction(scope: PulseRepository.GlobalChatScope, action: app.pulse.protocol.AnuxeveGlobalAction,
        mayDispatch: () -> Boolean):
        Result<app.pulse.protocol.AnuxeveGlobalReceipt> =
        when (val result = inGlobalChatScope(scope, mayDispatch) { it.anuxeveGlobalAction(scope.owner, action) }) {
            is PulseResult.Success -> Result.success(result.value)
            is PulseResult.Failure -> Result.failure(IllegalStateException(result.message ?: "Action not confirmed"))
        }
    override suspend fun anuxeveGlobalModerationReceipt(scope: PulseRepository.GlobalChatScope,
        action: app.pulse.protocol.AnuxeveGlobalAction, mayDispatch: () -> Boolean): Result<Boolean> =
        signedGatewayResult(inGlobalChatScope(scope, mayDispatch) { it.anuxeveGlobalModerationReceipt(scope.owner, action) })

    override suspend fun anuxeveGlobalSendReceipt(scope: PulseRepository.GlobalChatScope, clientId: String,
        mayDispatch: () -> Boolean):
        Result<app.pulse.protocol.AnuxeveGlobalSendReceipt> =
        when (val result = inGlobalChatScope(scope, mayDispatch) { it.anuxeveGlobalSendReceipt(scope.owner, clientId) }) {
            is PulseResult.Success -> Result.success(result.value)
            is PulseResult.Failure -> Result.failure(IllegalStateException(result.message ?: "Global Chat receipt not confirmed"))
        }

    override suspend fun cancelAnuxeveGlobalSend(scope: PulseRepository.GlobalChatScope, clientId: String,
        mayDispatch: () -> Boolean):
        Result<app.pulse.protocol.AnuxeveGlobalSendReceipt> =
        signedGatewayResult(inGlobalChatScope(scope, mayDispatch) { it.cancelAnuxeveGlobalSend(scope.owner, clientId) })

    private suspend fun <T> withGlobalSendJournal(scope: PulseRepository.GlobalChatScope, action: (GlobalSendJournal) -> T): T =
        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            check(globalChatScope() == scope) { "Global Chat account changed." }
            val key = "${scope.owner.length}:${scope.owner}${scope.gateway}"
            val digest = java.security.MessageDigest.getInstance("SHA-256").digest(key.encodeToByteArray())
                .joinToString("") { "%02x".format(it.toInt() and 0xff) }
            val result = action(GlobalSendJournal(java.io.File(context.noBackupFilesDir, "global-sends/$digest.id")))
            check(globalChatScope() == scope) { "Global Chat account changed." }
            result
        }

    override suspend fun pendingGlobalSend(scope: PulseRepository.GlobalChatScope): String? =
        withGlobalSendJournal(scope) { it.pending() }

    override suspend fun recordGlobalSend(scope: PulseRepository.GlobalChatScope, clientId: String) =
        withGlobalSendJournal(scope) { it.record(clientId) }

    override suspend fun forgetGlobalSend(scope: PulseRepository.GlobalChatScope, clientId: String) =
        withGlobalSendJournal(scope) { it.remove(clientId) }

    override suspend fun trophyShelf(subject: String): Result<app.pulse.protocol.TrophyShelfState?> {
        val owner = viewerId ?: return Result.failure(IllegalStateException("Sign in first."))
        val epoch = attachmentSession
        val result = api.trophyShelf(owner, subject)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        requireConversationOwner(owner, epoch)
        return anuxevePreview(result)
    }

    override suspend fun makeTrophyShelfPrivate(subject:String,revision:Long) =
        ownedAccountRequest(typedFailure = true) { owner -> api.makeTrophyShelfPrivate(owner,subject,revision) }

    override suspend fun saveTrophyShelf(subject: String, revision: Long, visibility: String,
        featured: String): Result<app.pulse.protocol.TrophyShelfState> =
        ownedAccountRequest(typedFailure = true) { owner -> api.saveTrophyShelf(owner, subject, revision, visibility, featured) }

    override suspend fun profileVerification(subject: String): Result<app.pulse.domain.model.VerificationBadge?> =
        boundMembership()?.profileVerification(subject) ?: membershipUnavailable()

    override fun boundCircles():PulseRepository? {
        val binding=captureSignedGateway() ?: return null
        return object:PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey():String?=binding.account.epoch.takeIf{signedGatewayCurrent(binding)}
            override suspend fun anuxeveCircles(search:String,after:String) =
                anuxevePreview(inSignedGateway(binding){it.anuxeveCircles(binding.account.owner,search,after)})
            override suspend fun anuxeveCirclesSave(mode:String,revision:Long,peerIds:List<String>,modern:Boolean,owns:()->Boolean):
                Result<app.pulse.protocol.AnuxeveCircles> {
                if(!owns())return storyScopeUnavailable()
                return signedGatewayResult(inSignedGateway(binding){it.anuxeveCirclesSave(binding.account.owner,mode,revision,peerIds,modern){
                    owns()&&signedGatewayCurrent(binding)
                }})
            }
        }
    }
    override suspend fun anuxeveCircles(search:String,after:String):Result<app.pulse.protocol.AnuxeveCircles?> =
        boundCircles()?.anuxeveCircles(search,after) ?: storyScopeUnavailable()
    override suspend fun anuxeveCirclesSave(mode:String,revision:Long,peerIds:List<String>,modern:Boolean,owns:()->Boolean):
        Result<app.pulse.protocol.AnuxeveCircles> =
        boundCircles()?.anuxeveCirclesSave(mode,revision,peerIds,modern,owns) ?: storyScopeUnavailable()

    private suspend fun <T> withPriorityRecovery(binding:SignedGatewayBinding,run:(PriorityRecoveryJournal)->T):T =
        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            check(signedGatewayCurrent(binding)) {"Priority contact account changed."}
            val account=binding.account
            val scope="${account.owner.length}:${account.owner}${account.gateway}"
            val digest=java.security.MessageDigest.getInstance("SHA-256").digest(scope.encodeToByteArray())
                .joinToString("") { "%02x".format(it.toInt() and 0xff) }
            val result=run(PriorityRecoveryJournal(java.io.File(context.noBackupFilesDir,"priority-recovery/$digest.json")))
            check(signedGatewayCurrent(binding)) {"Priority contact account changed."}
            result
        }

    override fun boundPriorityContacts(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundPriorityContacts(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }

            override suspend fun nativePriorityContacts(after: String?, available: Boolean, search: String) =
                signedGatewayResult(inSignedGateway(binding) { it.nativePriorityContacts(owner, after, available, search) })

            override suspend fun nativePriorityContact(peer: String) =
                signedGatewayResult(inSignedGateway(binding) { it.nativePriorityContact(owner, peer) })

            override suspend fun pendingPriorityRecovery() = try {
                Result.success(withPriorityRecovery(binding) { it.pending() })
            }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
             catch(error:Exception){Result.failure(error)}

            override suspend fun resolvePriorityRecovery(intent:app.pulse.protocol.PriorityRecoveryIntent,retry:Boolean,cancel:Boolean,stillActive:()->Boolean):
                Result<app.pulse.protocol.PriorityRecoveryOutcome> = try {
                check(withPriorityRecovery(binding) { it.pending() }==intent) {"Priority recovery changed."}
                val choice=intent.copy(cancelRequested=intent.cancelRequested||cancel)
                if(cancel)withPriorityRecovery(binding){it.record(choice)}
                if(!stillActive())throw kotlinx.coroutines.CancellationException("Priority review retired")
                val observed=nativePriorityContact(choice.peer).getOrThrow()
                if(!stillActive())throw kotlinx.coroutines.CancellationException("Priority review retired")
                val current=if(!choice.matches(observed)&&!choice.superseded(observed)&&(retry||cancel)&&observed.priorityRecoveryVersion==1) {
                    signedGatewayResult(inSignedGateway(binding) {
                        it.setNativePriorityContact(owner,choice.peer,choice.enabled,choice.revision,choice.connectionRevision,
                            choice.operationId,choice.cancelRequested){signedGatewayCurrent(binding)&&stillActive()}
                    }).getOrThrow()
                }else observed
                val outcome=when{
                    choice.matches(current)&&current.operation?.cancelled==true -> app.pulse.protocol.PriorityRecoveryOutcome.CANCELLED
                    choice.matches(current) -> app.pulse.protocol.PriorityRecoveryOutcome.APPLIED
                    choice.superseded(current) -> app.pulse.protocol.PriorityRecoveryOutcome.SUPERSEDED
                    else -> app.pulse.protocol.PriorityRecoveryOutcome.PENDING
                }
                if(outcome!=app.pulse.protocol.PriorityRecoveryOutcome.PENDING)withPriorityRecovery(binding){it.remove(choice)}
                Result.success(outcome)
            }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
             catch(error:Exception){Result.failure(error)}

            override suspend fun setNativePriorityContact(peer:String,enabled:Boolean,revision:Long,connectionRevision:Long,
                reviewedOperation:Boolean,durable:Boolean,mayDispatch:()->Boolean):Result<app.pulse.protocol.NativePriorityContact> = try {
                val id=if(reviewedOperation)java.util.UUID.randomUUID().toString() else null
                val intent=if(durable&&id!=null)app.pulse.protocol.PriorityRecoveryIntent(peer,enabled,revision,connectionRevision,id) else null
                if(!mayDispatch())throw kotlinx.coroutines.CancellationException("Priority review retired")
                if(intent!=null)withPriorityRecovery(binding){it.record(intent)}
                if(!mayDispatch())throw kotlinx.coroutines.CancellationException("Priority review retired")
                val result=signedGatewayResult(inSignedGateway(binding) {
                    it.setNativePriorityContact(owner,peer,enabled,revision,connectionRevision,id,false){signedGatewayCurrent(binding)&&mayDispatch()}
                })
                if(intent!=null&&result.getOrNull()?.let(intent::matches)==true)withPriorityRecovery(binding){it.remove(intent)}
                result
            }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
             catch(error:Exception){Result.failure(error)}
        }
    }

    override suspend fun nativePriorityContacts(after: String?, available: Boolean, search: String): Result<app.pulse.protocol.NativePriorityList> =
        boundPriorityContacts()?.nativePriorityContacts(after, available, search) ?: priorityScopeUnavailable()

    override suspend fun nativePriorityContact(peer: String): Result<app.pulse.protocol.NativePriorityContact> =
        boundPriorityContacts()?.nativePriorityContact(peer) ?: priorityScopeUnavailable()

    override suspend fun setNativePriorityContact(peer:String,enabled:Boolean,revision:Long,connectionRevision:Long,
        reviewedOperation:Boolean,durable:Boolean,mayDispatch:()->Boolean):Result<app.pulse.protocol.NativePriorityContact> =
        boundPriorityContacts()?.setNativePriorityContact(peer,enabled,revision,connectionRevision,reviewedOperation,durable,mayDispatch) ?: priorityScopeUnavailable()

    private fun <T> priorityScopeUnavailable(): Result<T> =
        Result.failure(IllegalStateException("Reopen Priority Contacts on the original signed-in gateway."))

    private fun <T> profileAudioUnavailable(): Result<T> =
        Result.failure(IllegalStateException("Reopen the profile on the original signed-in gateway."))

    private fun <T> signedGatewayResult(response: PulseResult<T>): Result<T> = when (response) {
        is PulseResult.Success -> Result.success(response.value)
        is PulseResult.Failure -> Result.failure(apiExceptionOf(response))
    }

    private fun <T> profileAudioResult(response: PulseResult<T>): Result<T> {
        if (response is PulseResult.Failure && response.status == 410 && response.code == "profile_audio_expired") {
            response.profileAudioExpiry?.let { return Result.failure(app.pulse.core.result.UnusedProfileAudioExpired(it)) }
        }
        return signedGatewayResult(response)
    }

    private suspend fun <T> withProfileAudioPublication(scope:SignedGatewayBinding,lane:String,
        run:(ProfileAudioPublicationJournal)->T):Result<T> = try {
        val value=kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO){
            check(lane=="voice-bio"||lane=="profile-soundtrack")
            check(signedGatewayCurrent(scope))
            val account=scope.account
            val scopeKey="${account.owner.length}:${account.owner}${account.gateway}"
            val digest=java.security.MessageDigest.getInstance("SHA-256").digest(scopeKey.encodeToByteArray())
                .joinToString(""){"%02x".format(it.toInt() and 0xff)}
            val result=run(ProfileAudioPublicationJournal(java.io.File(context.noBackupFilesDir,"profile-audio-recovery/$digest/$lane.json")))
            check(signedGatewayCurrent(scope))
            result
        }
        Result.success(value)
    }catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
     catch(error:Exception){Result.failure(error)}

    override fun boundProfileAudio(): PulseRepository? {
        val scope = captureSignedGateway() ?: return null
        val owner = scope.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? =
                scope.account.epoch.takeIf { signedGatewayCurrent(scope) }

            override fun boundProfileAudio(): PulseRepository? = this.takeIf { signedGatewayCurrent(scope) }

            override suspend fun nativeVoiceBio(subject: String): Result<app.pulse.protocol.NativeVoiceBio?> =
                anuxevePreview(inSignedGateway(scope) { it.nativeVoiceBio(owner, subject) })

            override suspend fun profileTrack(subject: String): Result<app.pulse.protocol.ProfileTrackReceipt?> =
                anuxevePreview(inSignedGateway(scope) { it.profileTrack(owner, subject) })

            override suspend fun saveProfileTrack(url: String, shared: Boolean, revision: Long) =
                profileAudioResult(inSignedGateway(scope) { it.saveProfileTrack(owner, url, shared, revision) })

            override suspend fun profileSoundtrack(subject: String): Result<app.pulse.protocol.ProfileSoundtrack?> =
                anuxevePreview(inSignedGateway(scope) { it.profileSoundtrack(owner, subject) })

            override suspend fun stageNativeVoiceBio(dataUrl: String, clientKey: String): Result<String> {
                val prefix = "data:audio/wav;base64,"
                if (!dataUrl.startsWith(prefix) || dataUrl.length > prefix.length + 640_060 ||
                    !clientKey.matches(Regex("[a-zA-Z0-9_-]{16,128}"))) {
                    return Result.failure(IllegalArgumentException("Choose a valid, short profile recording."))
                }
                val bytes = try {
                    android.util.Base64.decode(dataUrl.substring(prefix.length), android.util.Base64.DEFAULT)
                } catch (invalid: IllegalArgumentException) {
                    return Result.failure(invalid)
                }
                if (bytes.size !in 16_044..480_044) {
                    return Result.failure(IllegalArgumentException("Choose a valid, short profile recording."))
                }
                return profileAudioResult(inSignedGateway(scope) { it.uploadMedia(dataUrl, clientKey) }).mapCatching { result ->
                    check(result.receipt?.matches(owner, clientKey, "audio/wav", bytes) == true) {
                        "The profile audio upload was not confirmed."
                    }
                    requireNotNull(result.filePath).also { path ->
                        require(path.removePrefix("/api/uploads/").matches(Regex("[0-9a-f]{32}\\.wav")))
                    }
                }
            }

            override suspend fun saveNativeVoiceBio(path:String?,keep:Boolean,visibility:String,revision:Long,reviewedAsset:String?,owns:()->Boolean) =
                profileAudioResult(inSignedGateway(scope) { it.saveNativeVoiceBio(owner,path,keep,visibility,revision,reviewedAsset){owns()&&signedGatewayCurrent(scope)} })

            override suspend fun nativeVoiceBioBytes(subject: String, clip: app.pulse.protocol.NativeVoiceBioClip) =
                signedGatewayResult(inSignedGateway(scope) { it.nativeVoiceBioBytes(scope.account.owner,subject,clip){signedGatewayCurrent(scope)} })

            override suspend fun updateProfileSoundtrackVisibility(visibility:String,revision:Long,reviewedAsset:String?,owns:()->Boolean) =
                signedGatewayResult(inSignedGateway(scope) { it.updateProfileSoundtrackVisibility(owner,visibility,revision,reviewedAsset){owns()&&signedGatewayCurrent(scope)} })

            override suspend fun saveProfileSoundtrack(path: String?, visibility: String, revision: Long) =
                profileAudioResult(inSignedGateway(scope) { it.saveProfileSoundtrack(owner, path, visibility, revision) })

            override suspend fun profileSoundtrackBytes(subject: String, clip: app.pulse.protocol.ProfileSoundtrackClip) =
                signedGatewayResult(inSignedGateway(scope) { it.profileSoundtrackBytes(scope.account.owner,subject,clip){signedGatewayCurrent(scope)} })
            override suspend fun observeProfileAudioExpiry(choice:app.pulse.protocol.ProfileAudioPublication):Result<Boolean> =
                signedGatewayResult(inSignedGateway(scope){it.observeProfileAudioExpiry(scope.account.owner,choice)})
            override suspend fun pendingProfileAudioPublication(lane:String) =
                withProfileAudioPublication(scope,lane){it.pending()}
            override suspend fun recordProfileAudioPublication(lane:String,choice:app.pulse.protocol.ProfileAudioPublication) =
                withProfileAudioPublication(scope,lane){it.record(choice)}
            override suspend fun clearProfileAudioPublication(lane:String,choice:app.pulse.protocol.ProfileAudioPublication) =
                withProfileAudioPublication(scope,lane){it.remove(choice)}

            override suspend fun renewProfileAudio(audio:app.pulse.protocol.AuthorizedProfileAudio):Result<Long> =
                signedGatewayResult(inSignedGateway(scope){it.renewProfileAudio(scope.account.owner,audio){signedGatewayCurrent(scope)}})
        }
    }

    override suspend fun nativeVoiceBio(subject: String): Result<app.pulse.protocol.NativeVoiceBio?> =
        boundProfileAudio()?.nativeVoiceBio(subject) ?: profileAudioUnavailable()

    override suspend fun stageNativeVoiceBio(dataUrl: String, clientKey: String): Result<String> =
        boundProfileAudio()?.stageNativeVoiceBio(dataUrl, clientKey) ?: profileAudioUnavailable()

    override suspend fun saveNativeVoiceBio(path:String?,keep:Boolean,visibility:String,revision:Long,reviewedAsset:String?,owns:()->Boolean) =
        boundProfileAudio()?.saveNativeVoiceBio(path,keep,visibility,revision,reviewedAsset,owns) ?: profileAudioUnavailable()

    override suspend fun nativeVoiceBioBytes(subject: String, clip: app.pulse.protocol.NativeVoiceBioClip) =
        boundProfileAudio()?.nativeVoiceBioBytes(subject, clip) ?: profileAudioUnavailable()

    override suspend fun profileTrack(subject: String): Result<app.pulse.protocol.ProfileTrackReceipt?> =
        boundProfileAudio()?.profileTrack(subject) ?: profileAudioUnavailable()

    override suspend fun saveProfileTrack(url: String, shared: Boolean, revision: Long) =
        boundProfileAudio()?.saveProfileTrack(url, shared, revision) ?: profileAudioUnavailable()

    override suspend fun profileSoundtrack(subject: String): Result<app.pulse.protocol.ProfileSoundtrack?> =
        boundProfileAudio()?.profileSoundtrack(subject) ?: profileAudioUnavailable()

    override suspend fun updateProfileSoundtrackVisibility(visibility:String,revision:Long,reviewedAsset:String?,owns:()->Boolean) =
        boundProfileAudio()?.updateProfileSoundtrackVisibility(visibility,revision,reviewedAsset,owns) ?: profileAudioUnavailable()

    override suspend fun saveProfileSoundtrack(path: String?, visibility: String, revision: Long) =
        boundProfileAudio()?.saveProfileSoundtrack(path, visibility, revision) ?: profileAudioUnavailable()

    override suspend fun profileSoundtrackBytes(subject: String, clip: app.pulse.protocol.ProfileSoundtrackClip) =
        boundProfileAudio()?.profileSoundtrackBytes(subject, clip) ?: profileAudioUnavailable()

    override suspend fun renewProfileAudio(audio:app.pulse.protocol.AuthorizedProfileAudio):Result<Long> =
        boundProfileAudio()?.renewProfileAudio(audio) ?: profileAudioUnavailable()

    override fun boundProfileWorld(): PulseRepository? {
        val scope = captureSignedGateway() ?: return null
        val owner = scope.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = scope.account.epoch.takeIf { signedGatewayCurrent(scope) }
            override fun boundProfileWorld(): PulseRepository? = this.takeIf { signedGatewayCurrent(scope) }
            override suspend fun privateScenePack(): Result<app.pulse.protocol.PrivateScenePackReceipt?> =
                anuxevePreview(inSignedGateway(scope) { it.privateScenePack(owner, owns = { signedGatewayCurrent(scope) }) })
            override suspend fun writePrivateScenePack(write: app.pulse.protocol.PrivateScenePackWrite, owns: () -> Boolean):
                Result<app.pulse.protocol.PrivateScenePackReceipt> = signedGatewayResult(inSignedGateway(scope) {
                    it.privateScenePack(owner, write) { owns() && signedGatewayCurrent(scope) }
                })
            override suspend fun anuxeveWorld(subject: String): Result<app.pulse.protocol.AnuxeveWorldReceipt?> =
                anuxevePreview(inSignedGateway(scope) { it.anuxeveWorld(owner, subject) })
            override suspend fun renewAmbientProfileMusic(subject:String,music:String,adaptive:Boolean,atmosphere:String,musicReview:String?):Result<Long> =
                signedGatewayResult(inSignedGateway(scope) { it.renewAmbientProfileMusic(owner,subject,music,adaptive,atmosphere,musicReview) })
            override suspend fun anuxeveWorldSave(settings: app.pulse.protocol.AnuxeveWorldSettings,reviewedOperation:Boolean,owns:()->Boolean) =
                signedGatewayResult(inSignedGateway(scope) {
                    it.anuxeveWorldSave(owner,settings,reviewedOperation){owns()&&signedGatewayCurrent(scope)}
                })
        }
    }

    override suspend fun anuxeveWorld(subject: String): Result<app.pulse.protocol.AnuxeveWorldReceipt?> =
        boundProfileWorld()?.anuxeveWorld(subject) ?: Result.failure(IllegalStateException("Reopen the profile on the original signed-in gateway."))

    override suspend fun anuxeveWorldSave(settings: app.pulse.protocol.AnuxeveWorldSettings,reviewedOperation:Boolean,owns:()->Boolean): Result<app.pulse.protocol.AnuxeveWorldReceipt> =
        boundProfileWorld()?.anuxeveWorldSave(settings,reviewedOperation,owns) ?: Result.failure(IllegalStateException("Reopen the profile on the original signed-in gateway."))

    override suspend fun anuxeveSupport(ticketId:String?,cursor:String?):Result<app.pulse.protocol.AnuxeveSupportReceipt>{
        val owner=viewerId ?: return Result.failure(IllegalStateException("Sign in first"))
        val epoch=attachmentSession
        val result=api.anuxeveSupport(owner,ticketId,cursor)
        kotlinx.coroutines.currentCoroutineContext().ensureActive();requireConversationOwner(owner,epoch)
        return when(result){is PulseResult.Success->Result.success(result.value);is PulseResult.Failure->Result.failure(IllegalStateException(result.message?:"Support unavailable"))}
    }
    override suspend fun anuxeveSupportWrite(input:app.pulse.protocol.AnuxeveSupportWrite):Result<app.pulse.protocol.AnuxeveSupportReceipt>{
        val owner=viewerId ?: return Result.failure(IllegalStateException("Sign in first"))
        val epoch=attachmentSession
        val result=api.anuxeveSupportWrite(owner,input)
        kotlinx.coroutines.currentCoroutineContext().ensureActive();requireConversationOwner(owner,epoch)
        return when(result){is PulseResult.Success->Result.success(result.value);is PulseResult.Failure->Result.failure(IllegalStateException(result.message?:"Support unavailable"))}
    }
    private fun supportOperationJournal(): SupportOperationJournal {
        val account = checkNotNull(reminderOwner)
        check(account.userId == viewerId)
        val file = java.io.File(checkNotNull(database.openHelper.databaseName)).name
        check(file.startsWith("pulse-account-"))
        return SupportOperationJournal(java.io.File(context.noBackupFilesDir, "support-operations/$file.json"))
    }

    override suspend fun anuxeveSupportPending(): app.pulse.protocol.AnuxeveSupportOperation? =
        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            val owner=checkNotNull(viewerId)
            val epoch=attachmentSession
            requireConversationOwner(owner,epoch)
            supportOperationJournal().read().also { requireConversationOwner(owner,epoch) }
        }

    override suspend fun recordAnuxeveSupportPending(input:app.pulse.protocol.AnuxeveSupportOperation) =
        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            val owner=checkNotNull(viewerId)
            val epoch=attachmentSession
            requireConversationOwner(owner,epoch)
            supportOperationJournal().record(input)
            requireConversationOwner(owner,epoch)
        }

    override suspend fun forgetAnuxeveSupportPending(input:app.pulse.protocol.AnuxeveSupportOperation) =
        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            val owner=checkNotNull(viewerId)
            val epoch=attachmentSession
            requireConversationOwner(owner,epoch)
            supportOperationJournal().remove(input)
            requireConversationOwner(owner,epoch)
        }

    override suspend fun anuxeveSupportOperation(input:app.pulse.protocol.AnuxeveSupportOperation):Result<app.pulse.protocol.AnuxeveSupportOperationReceipt>{
        val owner=viewerId ?: return Result.failure(IllegalStateException("Sign in first"))
        val epoch=attachmentSession
        requireConversationOwner(owner,epoch)
        val result=api.anuxeveSupportOperation(owner,input.validated())
        kotlinx.coroutines.currentCoroutineContext().ensureActive();requireConversationOwner(owner,epoch)
        return when(result){is PulseResult.Success->Result.success(result.value);is PulseResult.Failure->Result.failure(IllegalStateException("Support send not confirmed"))}
    }
    private fun <T> membershipUnavailable(): Result<T> =
        Result.failure(IllegalStateException("Reopen membership on the original signed-in gateway."))

    override fun boundUpdateReader(): PulseRepository? {
        val signed = captureSignedGateway() ?: return null
        val owner = signed.account.owner
        fun active() = foregroundProcess() && signedGatewayCurrent(signed)
        // Only a UUID is retained, in a dedicated, excluded-from-backup namespace, never a post or auth token.
        suspend fun <T> journal(action:(GlobalSendJournal)->T):Result<T> = try{
            val value=withContext(Dispatchers.IO){
                check(active())
                val key=owner.length.toString()+":"+owner+signed.account.gateway
                val digest=java.security.MessageDigest.getInstance("SHA-256").digest(key.encodeToByteArray()).joinToString(""){"%02x".format(it.toInt() and 255)}
                val result=action(GlobalSendJournal(java.io.File(context.noBackupFilesDir,"updates-publication-v1/$digest.id")))
                check(active());result
            };Result.success(value)
        }catch(e:kotlinx.coroutines.CancellationException){throw e}catch(e:Exception){Result.failure(e)}
        suspend fun <T> use(request: suspend (PulseApi) -> PulseResult<T>): Result<T> {
            if (!active()) return Result.failure(IllegalStateException("Updates session changed."))
            val reply = inSignedGateway(signed) { bound ->
                if (active()) request(bound) else PulseResult.Failure(PulseResult.Failure.Kind.FORBIDDEN, "Updates session changed.")
            }
            return if (active()) signedGatewayResult(reply) else Result.failure(IllegalStateException("Updates session changed."))
        }
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = signed.account.epoch.takeIf { active() }
            override suspend fun readUpdates(window: app.pulse.protocol.UpdateWindow): Result<app.pulse.protocol.UpdatePage> = use { it.readUpdates(owner, window) }
            override suspend fun readProfilePosts(window: app.pulse.protocol.ProfilePostWindow): Result<app.pulse.protocol.ProfilePostPage> =
                if (goLiveMode) use { it.readProfilePosts(window) }
                else Result.failure(IllegalStateException("Profile posts are unavailable on this gateway."))
            override suspend fun updatesWaiting(head:String) = use { it.updatesWaiting(owner,head) }
            override suspend fun markUpdate(post: String, signal: app.pulse.protocol.UpdateSignal, enabled: Boolean): Result<Unit> = use { it.markUpdate(owner, post, signal, enabled) }
            override suspend fun reviewRisingUpdates(request:app.pulse.protocol.UpdateTrendRequest)=use{it.reviewRisingUpdates(owner,request)}
            override suspend fun searchPublicUpdates(request:app.pulse.protocol.UpdateSearchRequest)=use{it.searchPublicUpdates(owner,request)}
            override suspend fun readUpdateManaged(kind:app.pulse.protocol.UpdateRelationKind,after:String?,revision:Long?)=use{it.readUpdateManaged(owner,kind,after,revision)}
            override suspend fun removeUpdateManaged(kind:app.pulse.protocol.UpdateRelationKind,page:app.pulse.protocol.UpdateManagedPage,entry:app.pulse.protocol.UpdateManagedAccount)=use{it.removeUpdateManaged(owner,kind,page,entry)}
            override suspend fun readUpdateFollow(target:app.pulse.protocol.UpdateFollowTarget)=use{it.readUpdateFollow(owner,target)}
            override suspend fun writeUpdateFollow(target:app.pulse.protocol.UpdateFollowTarget,expected:app.pulse.protocol.UpdateFollowReview,enabled:Boolean)=use{it.writeUpdateFollow(owner,target,expected,enabled)}
            override suspend fun muteUpdateAuthor(author:String,enabled:Boolean)=use{it.muteUpdateAuthor(owner,author,enabled)}
            override suspend fun blockUpdateAuthor(author:String):Result<Unit>{
                if(author==owner || !Regex("[A-Za-z0-9_-]{1,128}").matches(author))return Result.failure(IllegalArgumentException("Choose a different account."))
                return use{it.blockUser(author,owner)}.mapCatching{check(it.blocked)}
            }
            override suspend fun reviewUpdateMovie(id:String)=use{it.reviewUpdateMovie(owner,id)}
            override suspend fun updateMovie(id:String):Result<ByteArray> = use{it.updateMovie(owner,id)}
            override suspend fun updatePicture(id: String, mime: String, poster: Boolean): Result<ByteArray> = use { it.updatePicture(owner,id,mime,poster) }
            override suspend fun readQuotedUpdate(target:app.pulse.protocol.UpdateQuoteTarget)=use{it.readQuotedUpdate(owner,target)}
            override suspend fun readUpdatePostTopics()=use{it.readUpdatePostTopics(owner)}
            override suspend fun readUpdateInterests(): Result<app.pulse.protocol.UpdateInterests> = use { it.readUpdateInterests(owner) }
            override suspend fun writeUpdateInterests(expected:app.pulse.protocol.UpdateInterestReview,topics:Set<String>) = use { it.writeUpdateInterests(owner,expected,topics) }
            override suspend fun readUpdateActivity(unread:Boolean,before:String?)=use{it.readUpdateActivity(owner,unread,before)}
            override suspend fun readUpdateActivityDetail(event:app.pulse.protocol.UpdateActivityEvent)=use{it.readUpdateActivityDetail(owner,event)}
            override suspend fun markUpdateActivityRead(ids:Set<String>)=use{it.markUpdateActivityRead(owner,ids)}
            override suspend fun readFollowedReplyContext(target:app.pulse.protocol.UpdateFollowedReplyTarget)=use{it.readFollowedReplyContext(owner,target)}
            override suspend fun readSavedReplyContext(target:app.pulse.protocol.UpdateSavedReplyTarget)=use{it.readSavedReplyContext(owner,target)}
            override suspend fun setSavedDiscussionReply(target:app.pulse.protocol.UpdateSavedReplyTarget,enabled:Boolean)=use{it.setSavedDiscussionReply(owner,target,enabled)}
            override suspend fun readDiscussionPost(root:String)=use{it.readDiscussionPost(root)}
            override suspend fun readUpdateThread(request:app.pulse.protocol.UpdateThreadWindow)=use{it.readUpdateThread(owner,request)}
            override suspend fun updateDiscussion(root:String,before:String?) = use { it.updateDiscussion(owner,root,before) }
            override suspend fun readUpdateReportHistory(request:app.pulse.protocol.UpdateReportReviewPage)=use{it.readUpdateReportHistory(owner,request)}
            override suspend fun readUpdateCases(request:app.pulse.protocol.UpdateCaseRequest)=use{it.readUpdateCases(owner,request)}
            override suspend fun readUpdateCase(target:app.pulse.protocol.UpdateCaseTarget)=use{it.readUpdateCase(owner,target)}
            override suspend fun submitUpdateAppeal(target:app.pulse.protocol.UpdateCaseTarget,statement:String)=use{it.submitUpdateAppeal(owner,target,statement)}
            override suspend fun updateReport(post:String,reason:String,details:String,replyRoot:String?) = use{it.updateReport(owner,post,reason,details,replyRoot)}
            override suspend fun readProfileAvatar(subject:String?,path:String) = use{it.downloadReviewedProfileAvatar(owner,subject,path)}
            override suspend fun readOwnedUpdate(post:String)=use{it.readOwnedUpdate(owner,post)}
            override suspend fun writeOwnedUpdate(post:String,expected:Long,body:String,media:List<app.pulse.protocol.UpdateAttachmentInput>)=use{it.writeOwnedUpdate(owner,post,expected,body,media)}
            override suspend fun changeOwnedUpdate(post:String,action:app.pulse.protocol.UpdateOwnerAction)=use{it.changeOwnedUpdate(owner,post,action)}
            override suspend fun pendingUpdatePublication()=journal{it.pending()}
            override suspend fun checkUpdatePublication(key:String,cancel:Boolean)=use{it.readUpdatePublicationStatus(owner,key,cancel)}
            override suspend fun clearUpdatePublication(key:String)=journal{it.remove(key)}
            override suspend fun readUpdateRankControls()=use{it.readUpdateRankControls(owner)}
            override suspend fun writeUpdateRankControls(expected:app.pulse.protocol.UpdateRankControls,wanted:app.pulse.protocol.UpdateRankControls,reset:Boolean)=use{it.writeUpdateRankControls(owner,expected,wanted,reset)}
            override suspend fun readUpdateDraft()=use{it.readUpdateDraft(owner)}
            override suspend fun clearReviewedUpdateDraft(expected:Long)=use{it.clearReviewedUpdateDraft(owner,expected)}
            override suspend fun writeUpdateDraft(expected:Long,data:app.pulse.protocol.UpdateDraftData)=use{it.writeUpdateDraft(owner,expected,data)}
            override suspend fun uploadUpdateAttachment(bytes:ByteArray,mime:String,key:String)=use{it.uploadUpdateAttachment(owner,bytes,mime,key)}
            override suspend fun publishTextUpdate(clientId: String, body: String, audience: String,target:app.pulse.protocol.UpdateTarget,media:List<app.pulse.protocol.UpdateAttachmentInput>,draft:app.pulse.protocol.UpdateDraftSettings): Result<String> {
                val reserve=journal{it.record(clientId)}
                reserve.exceptionOrNull()?.let{return Result.failure(it)}
                val reply=use { it.publishTextUpdate(owner,clientId,body,audience,target,media,draft) }
                if(reply.isSuccess)journal{it.remove(clientId)}
                return reply
            }
        }
    }

    override fun boundNativeCommunities(): PulseRepository? {
        val signed = captureSignedGateway() ?: return null
        val owner = signed.account.owner
        fun active() = foregroundProcess() && signedGatewayCurrent(signed)
        suspend fun <T> use(request: suspend (PulseApi) -> PulseResult<T>): Result<T> {
            if (!active()) return Result.failure(IllegalStateException("Open the original signed-in community."))
            val reply = inSignedGateway(signed) { api ->
                if (active()) request(api) else PulseResult.Failure(PulseResult.Failure.Kind.FORBIDDEN, "Community scope changed.")
            }
            return if (active()) signedGatewayResult(reply)
                else Result.failure(IllegalStateException("Community scope changed."))
        }
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = signed.account.epoch.takeIf { active() }
            override suspend fun nativeCommunityIndex(after: String) = use { it.nativeCommunityIndex(owner, after) }
            override suspend fun nativeReviewCommunity(id: String) = use { it.nativeReviewCommunity(owner, id) }
            override suspend fun nativeCreateCommunity(name: String, premium: Boolean, operation: String) =
                use { it.nativeCreateCommunity(owner, name, premium, operation) }
            override suspend fun nativeCommunityAction(id: String, action: String, revision: Long, peer: String, operation: String) =
                use { it.nativeCommunityAction(owner, id, action, revision, peer, operation) }
            override suspend fun nativeCommunityRoster(id: String) = use { it.nativeCommunityRoster(owner, id) }
            override suspend fun nativeCommunityCandidates(id: String, query: String, after: String) =
                use { it.nativeCommunityCandidates(owner, id, query, after) }
            override suspend fun nativeCommunityMessages(id: String, before: String) =
                use { it.nativeCommunityMessages(owner, id, before) }
            override suspend fun joinNativeLegacyLounge(id: String, nonce: String) =
                use { it.joinNativeLegacyLounge(owner, id, nonce) }
            override suspend fun reportNativeCommunityMessage(id: String, message: String, reason: String) =
                use { it.reportNativeCommunityMessage(owner, id, message, reason) }
            override suspend fun nativeCommunityReviewQueue(id: String) =
                use { it.nativeCommunityReviewQueue(owner, id) }
            override suspend fun decideNativeCommunityReport(id: String, message: String, decision: String, revision: Long) =
                use { it.decideNativeCommunityReport(owner, id, message, decision, revision) }
            override suspend fun nativeCommunityMentions(id: String, before: String) =
                use { it.nativeCommunityMentions(owner, id, before) }
            override suspend fun nativeCommunitySend(id: String, body: String, operation: String) =
                use { it.nativeCommunitySend(owner, id, body, operation) }
        }
    }

    override fun boundMembership(): PulseRepository? {
        val scope = captureSignedGateway() ?: return null
        val owner = scope.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = scope.account.epoch.takeIf { signedGatewayCurrent(scope) }
            override fun boundMembership(): PulseRepository? = this.takeIf { signedGatewayCurrent(scope) }
            override fun boundMembershipGateway(): String? = scope.account.gateway.takeIf { signedGatewayCurrent(scope) }
            override suspend fun nativePlayStoreCatalog(application: String, forRestore: Boolean): Result<app.pulse.protocol.NativePlayStoreCatalog> =
                signedGatewayResult(inSignedGateway(scope) { it.nativePlayStoreCatalog(owner, application, forRestore) })
            override suspend fun claimNativePlaySubscription(reference: String, nonce: String):
                Result<app.pulse.protocol.NativePlayStoreClaim> =
                signedGatewayResult(inSignedGateway(scope) { it.claimNativePlaySubscription(owner, reference, nonce) })
            override suspend fun anuxeveMembership(subject: String): Result<app.pulse.protocol.AnuxeveMembership?> =
                anuxevePreview(inSignedGateway(scope) { it.anuxeveMembership(owner, subject) })
            override suspend fun nativeVoiceQualityLeaseMillis() =
                signedGatewayResult(inSignedGateway(scope) { it.nativeVideoQualityLeaseMillis(owner, voice = true) })
            override suspend fun nativeVideoQualityLeaseMillis() =
                signedGatewayResult(inSignedGateway(scope) { it.nativeVideoQualityLeaseMillis(owner) })
            override suspend fun nativeLegacyInvitation() =
                signedGatewayResult(inSignedGateway(scope) { it.nativeLegacyInvitation(owner) })
            override suspend fun decideNativeLegacyInvitation(state: app.pulse.protocol.NativeLegacyInvitation, action: String, nonce: String) =
                signedGatewayResult(inSignedGateway(scope) { it.decideNativeLegacyInvitation(owner, state, action, nonce) })
            override suspend fun nativeCommunityPreview() =
                signedGatewayResult(inSignedGateway(scope) { it.nativeCommunityPreview(owner) })
            override suspend fun saveNativeCommunityPreview(state: app.pulse.protocol.NativeFeaturePreview, enabled: Boolean) =
                signedGatewayResult(inSignedGateway(scope) { it.saveNativeCommunityPreview(owner, state, enabled) })
            override suspend fun nativePaidChatTheme() =
                signedGatewayResult(inSignedGateway(scope) { it.nativePaidChatTheme(owner) })
            override suspend fun saveNativePaidChatTheme(theme: String, revision: Long) =
                signedGatewayResult(inSignedGateway(scope) { it.saveNativePaidChatTheme(owner, theme, revision) })
            override suspend fun anuxeveAnalytics(days: Int) =
                signedGatewayResult(inSignedGateway(scope) { it.anuxeveAnalytics(owner, days) })
            override suspend fun anuxeveUploadQuota() =
                signedGatewayResult(inSignedGateway(scope) { it.anuxeveUploadQuota(owner) })
            override suspend fun profileVerification(subject: String): Result<app.pulse.domain.model.VerificationBadge?> =
                anuxevePreview(inSignedGateway(scope) { it.profileVerification(owner, subject) }).map { proof ->
                    proof?.assertion?.let {
                        app.pulse.domain.model.VerificationBadge(it.kind, java.time.Instant.parse(it.validUntil).toEpochMilli())
                    }
                }
        }
    }

    override suspend fun anuxeveAnalytics(days: Int): Result<app.pulse.protocol.AnuxeveAnalyticsReceipt> =
        boundMembership()?.anuxeveAnalytics(days) ?: membershipUnavailable()

    override suspend fun anuxeveUploadQuota(): Result<app.pulse.protocol.AnuxeveUploadQuota> =
        boundMembership()?.anuxeveUploadQuota() ?: membershipUnavailable()

    private val passwordObservationPrefix = "native-password-operation:v1|"
    private val passwordObservationLifetime = 48L * 60 * 60 * 1_000

    private fun passwordObservationKey(binding: SignedGatewayBinding): String {
        val values = listOf("native-password-observation-v1", binding.account.owner,
            binding.account.gateway, binding.credential)
        val material = values.joinToString("") { "${it.length}:$it" }
        return passwordObservationPrefix + java.security.MessageDigest.getInstance("SHA-256")
            .digest(material.toByteArray(Charsets.UTF_8)).joinToString("") { "%02x".format(it) }
    }

    private suspend fun forgetPasswordObservation(binding: SignedGatewayBinding, operation: String) {
        database.withTransaction {
            requireSignedRoomRead(binding)
            val key = passwordObservationKey(binding)
            if (wave7Dao.get(key)?.json == operation) wave7Dao.delete(key)
            requireSignedRoomRead(binding)
        }
    }

    private suspend fun acknowledgePasswordObservation(binding: SignedGatewayBinding, operation: String) {
        try {
            forgetPasswordObservation(binding, operation)
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            // The signed receipt still stands. A retained opaque row can be
            // settled again without repeating the password action.
        }
    }

    override fun boundAccountSecurity(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override val viewerId get() = owner
            override fun boundAccountSecurity(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun revokeCurrentSignIn(): Result<Unit> {
                if (!signedGatewayCurrent(binding)) return Result.failure(IllegalStateException("Original sign-in ended."))
                // The captured credential can legitimately retire during this
                // request. Return its exact receipt to the caller, which checks
                // the original viewer/gateway/token before touching the device.
                return signedGatewayResult(api.withBoundGateway(binding.account.gateway, binding.credential,
                    { signedGatewayCurrent(binding) }) { it.revokeCurrentSignIn(owner) })
            }
            override suspend fun anuxeveSignIns(cursor: String?) =
                signedGatewayResult(inSignedGateway(binding) { it.anuxeveSignIns(owner, cursor) })
            override suspend fun revokeReviewedSignIn(session: app.pulse.protocol.AnuxeveSignIn):
                Result<app.pulse.protocol.AnuxeveSignInDecision> {
                val attempt = inSignedGateway(binding) { it.anuxeveSignInDecision(owner, session, observe = false) }
                if (attempt is PulseResult.Success ||
                    (attempt is PulseResult.Failure && attempt.kind in setOf(PulseResult.Failure.Kind.AUTH, PulseResult.Failure.Kind.FORBIDDEN))) {
                    return signedGatewayResult(attempt)
                }
                requireSignedRoomRead(binding)
                val observed = inSignedGateway(binding) { it.anuxeveSignInDecision(owner, session, observe = true) }
                return if (observed is PulseResult.Success && observed.value.state in setOf("revoked", "expired"))
                    Result.success(observed.value) else signedGatewayResult(attempt)
            }
            override suspend fun anuxeveDeletionRequestState() =
                signedGatewayResult(inSignedGateway(binding) { it.anuxeveDeletionRequestState(owner) })

            override suspend fun anuxeveRequestDeletion(password: String, operation: String):
                Result<app.pulse.protocol.AnuxeveDeletionRequestReceipt> = signedGatewayResult(inSignedGateway(binding) {
                    if (!foregroundProcess()) PulseResult.Failure(PulseResult.Failure.Kind.FORBIDDEN,
                        "Reopen Account Security first.")
                    else it.anuxeveRequestDeletion(owner, password, operation)
                })

            override suspend fun pendingPasswordChangeOperation(): Result<String?> = runCatching {
                database.withTransaction {
                    requireSignedRoomRead(binding)
                    wave7Dao.pruneExpiredRetryHolds(passwordObservationPrefix,
                        System.currentTimeMillis() - passwordObservationLifetime)
                    val row = wave7Dao.get(passwordObservationKey(binding))
                    requireSignedRoomRead(binding)
                    row?.json?.also { require(it.matches(Regex("[A-Za-z0-9_-]{16,128}"))) }
                }
            }.onFailure { if (it is kotlinx.coroutines.CancellationException) throw it }

            override suspend fun forgetPasswordChangeObservation(operation: String): Result<Unit> = runCatching {
                forgetPasswordObservation(binding, operation)
            }.onFailure { if (it is kotlinx.coroutines.CancellationException) throw it }

            override suspend fun anuxevePasswordChangeState(operation: String?):
                Result<app.pulse.protocol.AnuxevePasswordChangeReceipt> {
                val observed = inSignedGateway(binding) { it.anuxevePasswordChangeState(owner, operation) }
                if (operation != null && observed is PulseResult.Success && observed.value.state == "changed") {
                    acknowledgePasswordObservation(binding, operation)
                }
                return signedGatewayResult(observed)
            }

            override suspend fun anuxeveChangePassword(current: String, next: String, operation: String):
                Result<app.pulse.protocol.AnuxevePasswordChangeReceipt> {
                if (!foregroundProcess() || !operation.matches(Regex("[A-Za-z0-9_-]{16,128}"))) {
                    return Result.failure(IllegalStateException("Reopen Account Security first."))
                }
                val staged = runCatching {
                    database.withTransaction {
                        requireSignedRoomRead(binding)
                        val key = passwordObservationKey(binding)
                        val now = System.currentTimeMillis()
                        val previous = wave7Dao.get(key)
                        check(previous == null || previous.updatedAt <= now - passwordObservationLifetime) {
                            "Check the previous password change first."
                        }
                        wave7Dao.upsert(Wave7CacheEntity(key, operation, now))
                        requireSignedRoomRead(binding)
                    }
                }
                staged.exceptionOrNull()?.let {
                    if (it is kotlinx.coroutines.CancellationException) throw it
                    return Result.failure(it)
                }
                val attempt = inSignedGateway(binding) {
                    if (!foregroundProcess()) PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,
                        "Reopen Account Security first.", status = 400)
                    else it.anuxeveChangePassword(owner, current, next, operation)
                }
                if (attempt is PulseResult.Success ||
                    (attempt is PulseResult.Failure && attempt.status in setOf(400, 401, 403, 404, 429))) {
                    acknowledgePasswordObservation(binding, operation)
                    return signedGatewayResult(attempt)
                }
                val observed = anuxevePasswordChangeState(operation)
                return if (observed.getOrNull()?.state == "changed") observed else signedGatewayResult(attempt)
            }
            override suspend fun anuxeveSecurity(revoke: Boolean, review: String?) =
                signedGatewayResult(inSignedGateway(binding) { it.anuxeveSecurity(owner, revoke, review) })
        }
    }

    override suspend fun anuxeveSecurity(revoke: Boolean, review: String?): Result<app.pulse.protocol.AnuxeveSecurityReceipt> =
        boundAccountSecurity()?.anuxeveSecurity(revoke, review)
            ?: Result.failure(IllegalStateException("Reopen Account Security on the original signed-in gateway."))

    override suspend fun anuxeveMembership(subject: String): Result<app.pulse.protocol.AnuxeveMembership?> =
        boundMembership()?.anuxeveMembership(subject) ?: membershipUnavailable()

    override fun boundProfileExpression(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun anuxeveExpression(subject: String): Result<app.pulse.protocol.AnuxeveExpressionReceipt?> =
                anuxevePreview(inSignedGateway(binding) { it.anuxeveExpression(owner, subject) })
            override suspend fun anuxeveExpressionSave(style: app.pulse.protocol.AnuxeveProfileExpression,reviewedOperation:Boolean,owns:()->Boolean):
                Result<app.pulse.protocol.AnuxeveExpressionReceipt> =
                signedGatewayResult(inSignedGateway(binding) {
                    it.anuxeveExpressionSave(owner,style,reviewedOperation){owns()&&signedGatewayCurrent(binding)}
                })
        }
    }

    override suspend fun anuxeveExpression(subject: String): Result<app.pulse.protocol.AnuxeveExpressionReceipt?> =
        boundProfileExpression()?.anuxeveExpression(subject)
            ?: Result.failure(IllegalStateException("Reopen the original signed-in profile."))

    override suspend fun anuxeveExpressionSave(style: app.pulse.protocol.AnuxeveProfileExpression,reviewedOperation:Boolean,owns:()->Boolean): Result<app.pulse.protocol.AnuxeveExpressionReceipt> =
        boundProfileExpression()?.anuxeveExpressionSave(style,reviewedOperation,owns)
            ?: Result.failure(IllegalStateException("Reopen the original signed-in profile."))

    private fun <T> exploreScopeUnavailable(): Result<T> =
        Result.failure(IllegalStateException("Reopen Explore from your signed-in account."))

    override fun boundExplore(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        // Nearby never uses a development/plaintext origin even if other Explore routes do.
        // Binding retains the same original credential and PulseApi disables redirects.
        val nearbyHttps = runCatching {
            java.net.URI(binding.account.gateway).let { origin ->
                origin.scheme.equals("https", ignoreCase = true) && !origin.host.isNullOrBlank() &&
                    origin.rawUserInfo == null && origin.rawQuery == null && origin.rawFragment == null
            }
        }.getOrDefault(false)
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? =
                binding.account.epoch.takeIf { signedGatewayCurrent(binding) }

            override fun boundExplore(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }

            override suspend fun anuxeveDiscoverySettings(): Result<app.pulse.protocol.AnuxeveDiscoverySettings?> =
                anuxevePreview(inSignedGateway(binding) { it.anuxeveDiscoverySettings(owner) })

            override suspend fun anuxeveDiscoverySave(pref: app.pulse.protocol.AnuxeveDiscoveryPreference,reviewedOperation:Boolean,owns:()->Boolean) =
                signedGatewayResult(inSignedGateway(binding) {
                    it.anuxeveDiscoverySave(owner,pref,reviewedOperation){owns()&&signedGatewayCurrent(binding)}
                })

            override suspend fun discoveryBoost(): Result<app.pulse.protocol.DiscoveryBoostReceipt?> =
                anuxevePreview(inSignedGateway(binding) { it.discoveryBoost(owner) })

            override suspend fun setDiscoveryBoost(active: Boolean, revision: Long, discoveryRevision: Long?, clientId: String,
                owns: () -> Boolean) =
                signedGatewayResult(inSignedGateway(binding) {
                    it.setDiscoveryBoost(owner, active, revision, discoveryRevision, clientId) {
                        owns() && signedGatewayCurrent(binding)
                    }
                })

            override suspend fun nearbyLiveCapability(revision: Long): Result<app.pulse.protocol.NearbyLiveCapability?> =
                if (!nearbyHttps) Result.success(null)
                else anuxevePreview(inSignedGateway(binding) { it.nearbyLiveCapability(owner, revision) })

            override suspend fun nearbyLiveStart(
                visit: app.pulse.protocol.NearbyLiveVisit, coarseCell: String, owns: () -> Boolean,
            ): Result<app.pulse.protocol.NearbyLiveStart> =
                if (!nearbyHttps) exploreScopeUnavailable()
                else signedGatewayResult(inSignedGateway(binding) {
                    it.nearbyLiveStart(owner, visit, coarseCell) { owns() && signedGatewayCurrent(binding) }
                })

            override suspend fun nearbyLivePeople(visit: app.pulse.protocol.NearbyLiveVisit): Result<app.pulse.protocol.NearbyLivePeople> =
                if (!nearbyHttps) exploreScopeUnavailable()
                else signedGatewayResult(inSignedGateway(binding) { it.nearbyLivePeople(owner, visit) })

            // This is intentionally available to a still-signed original scope after its screen closes,
            // not to a rebound/new account. The server expiry remains the fallback on scope loss.
            override suspend fun nearbyLiveStop(visit: app.pulse.protocol.NearbyLiveVisit): Result<Unit> =
                if (!nearbyHttps) exploreScopeUnavailable()
                else signedGatewayResult(inSignedGateway(binding) { it.nearbyLiveStop(owner, visit) })

            override suspend fun anuxeveDiscover(scope: String, query: String, after: String, inRegion: String?, proofRevision: Long?) =
                signedGatewayResult(inSignedGateway(binding) { it.anuxeveDiscover(owner, scope, query, after, inRegion, proofRevision) })
        }
    }

    override suspend fun anuxeveDiscoverySettings(): Result<app.pulse.protocol.AnuxeveDiscoverySettings?> =
        boundExplore()?.anuxeveDiscoverySettings() ?: exploreScopeUnavailable()

    override suspend fun anuxeveDiscoverySave(pref: app.pulse.protocol.AnuxeveDiscoveryPreference,reviewedOperation:Boolean,owns:()->Boolean) =
        boundExplore()?.anuxeveDiscoverySave(pref,reviewedOperation,owns) ?: exploreScopeUnavailable()

    override suspend fun nativeActivity(subject:String) =
        ownedAccountRequest(typedFailure=true){owner->api.nativeActivity(owner,subject)}
    override suspend fun setNativeActivitySharing(sharing:Boolean,revision:Long,id:String) =
        ownedAccountRequest(typedFailure=true){owner->api.setNativeActivitySharing(owner,sharing,revision,id)}
    override suspend fun setNativeManualActivity(kind:String,revision:Long,id:String) =
        ownedAccountRequest(typedFailure=true){owner->api.setNativeManualActivity(owner,kind,revision,id)}

    override suspend fun discoveryBoost(): Result<app.pulse.protocol.DiscoveryBoostReceipt?> =
        boundExplore()?.discoveryBoost() ?: exploreScopeUnavailable()

    override suspend fun setDiscoveryBoost(active: Boolean, revision: Long, discoveryRevision: Long?, clientId: String,
        owns: () -> Boolean) =
        boundExplore()?.setDiscoveryBoost(active, revision, discoveryRevision, clientId, owns) ?: exploreScopeUnavailable()

    override suspend fun anuxeveDiscover(scope: String, query: String, after: String, inRegion: String?, proofRevision: Long?) =
        boundExplore()?.anuxeveDiscover(scope, query, after, inRegion, proofRevision) ?: exploreScopeUnavailable()

    override suspend fun userStats(userId: String): Result<UserStats> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to see your activity."))
        if (binding.account.owner != userId) return Result.failure(IllegalStateException("Account activity is private."))
        val reply = inSignedGateway(binding) { it.userStats(userId) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(reply).map {
            UserStats(
                messages = it.messages, reactions = it.reactions, photos = it.photos,
                voiceNotes = it.voiceNotes, chats = it.chats, groups = it.groups, days = it.days,
                joinedAtIso = it.joinedAt, lastSeenIso = it.lastSeenAt,
            )
        }
    }

    override suspend fun safetyState(peerId: String): Result<SafetyState> =
        signedRoomAttention { bound, owner -> bound.safetyState(peerId, owner) }.map {
            SafetyState(it.peerId, it.safetyNumber, it.verified, it.verifiedAt)
        }

    private suspend fun changePeerVerification(peerId: String, desired: Boolean): Result<SafetyState> =
        signedRoomAttention { bound, owner ->
            when (val receipt = if (desired) bound.safetyVerify(peerId, owner) else bound.safetyUnverify(peerId, owner)) {
                is PulseResult.Failure -> receipt
                is PulseResult.Success -> bound.safetyState(peerId, owner)
            }
        }.mapCatching {
            check(it.verified == desired) { "Comparison state changed. Refresh before retrying." }
            SafetyState(it.peerId, it.safetyNumber, it.verified, it.verifiedAt)
        }

    override suspend fun verifyPeer(peerId: String): Result<SafetyState> = changePeerVerification(peerId, true)
    override suspend fun unverifyPeer(peerId: String): Result<SafetyState> = changePeerVerification(peerId, false)

    override suspend fun blockState(userId: String): Result<Boolean> =
        blockSnapshot(userId).map { it.first }

    override suspend fun blockSnapshot(userId: String): Result<Pair<Boolean, String?>> =
        signedRoomAttention { bound, owner -> bound.blockState(userId, owner) }.map { state ->
            state.blocked to state.blockedAt?.takeIf { timestamp ->
                state.blocked && runCatching { java.time.Instant.parse(timestamp) }.isSuccess
            }
        }

    override fun boundBlockedAccounts(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val owner = binding.account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundBlockedAccounts(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }
            override suspend fun unblockReviewed(userId: String, blockedAt: String): Result<Unit> =
                signedGatewayResult(inSignedGateway(binding) { it.unblockReviewed(userId, owner, blockedAt) }).map { Unit }
            override suspend fun blockedPage(cursor: String?): Result<app.pulse.domain.model.FeedPage<BlockedAccount>> =
                signedGatewayResult(inSignedGateway(binding) { it.blockedAccounts(owner, cursor) }).map { page ->
                    val accounts = page.blocks.map {
                        BlockedAccount(id = it.id, name = it.name, handle = it.username,
                            avatar = it.avatar, color = it.color, blockedAtIso = it.blockedAt)
                    }
                    app.pulse.domain.model.FeedPage(accounts, page.nextCursor, page.hasMore == true)
                }
        }
    }

    override suspend fun blockedAccounts(): Result<List<BlockedAccount>> =
        boundBlockedAccounts()?.blockedPage(null)?.map { it.items }
            ?: Result.failure(IllegalStateException("Blocked accounts unavailable."))

    override suspend fun myReportReasons(userId: String): Result<List<String>> {
        val binding = captureSignedGateway() ?: return Result.failure(IllegalStateException("Sign in to review your reports."))
        val reply = inSignedGateway(binding) { it.reportReasons(userId, binding.account.owner) }
        requireSignedRoomRead(binding)
        return signedGatewayResult(reply).map { page -> page.reasons.map { it.reason } }
    }

    override fun boundGroupInvites(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = binding.account.epoch.takeIf { signedGatewayCurrent(binding) }
            override suspend fun invitePreview(code: String): Result<InvitePreview> =
                readSignedGroupInvite(binding, code)
            override suspend fun joinReviewedGroupInvite(code: String, expectedRoom: String): Result<InviteJoinOutcome> =
                joinSignedGroupInvite(binding, code, expectedRoom)
            override suspend fun createReviewedGroupInvite(conversationId: String, regenerate: Boolean, reviewedCode: String?): Result<String> =
                createSignedGroupInvite(binding, conversationId, regenerate, reviewedCode)
            override suspend fun revokeReviewedGroupInvite(conversationId: String, reviewedCode: String): Result<Unit> =
                revokeSignedGroupInvite(binding, conversationId, reviewedCode)
        }
    }

    private suspend fun readSignedGroupInvite(binding: SignedGatewayBinding, code: String): Result<InvitePreview> {
        val canonical = app.pulse.core.link.PulseDeepLink.inviteCode(code)
            ?: return Result.failure(IllegalArgumentException("Invite code not valid."))
        return when (val r = inSignedGateway(binding) { it.invitePreview(canonical, binding.account.owner) }) {
            is PulseResult.Success -> Result.success(InvitePreview(r.value.code, r.value.conversationId, r.value.name,
                r.value.memberCount, r.value.alreadyMember))
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }
    }
    private suspend fun joinSignedGroupInvite(binding: SignedGatewayBinding, code: String, expectedRoom: String): Result<InviteJoinOutcome> {
        val canonical = app.pulse.core.link.PulseDeepLink.inviteCode(code)
            ?: return Result.failure(IllegalArgumentException("Invite code not valid."))
        if (expectedRoom.isBlank()) return Result.failure(IllegalArgumentException("Review the invite before joining."))
        return when (val r = inSignedGateway(binding) { it.inviteJoin(canonical, binding.account.owner, expectedRoom) }) {
            is PulseResult.Success -> {
                scheduleConversationsRefresh()
                Result.success(InviteJoinOutcome(r.value.conversationId, r.value.alreadyMember))
            }
            is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
        }
    }

    override suspend fun invitePreview(code: String): Result<InvitePreview> =
        boundGroupInvites()?.invitePreview(code) ?: Result.failure(IllegalStateException("Sign in before opening the group link."))

    override suspend fun joinInvite(code: String): Result<InviteJoinOutcome> =
        Result.failure(IllegalStateException("Review the group link before joining."))

    override fun boundChannels(): PulseRepository? {
        val binding = captureSignedGateway() ?: return null
        val account = binding.account
        val owner = account.owner
        return object : PulseRepository by this@PulseRepositoryImpl {
            override fun attachmentSessionKey(): String? = account.epoch.takeIf { signedGatewayCurrent(binding) }
            override fun boundChannels(): PulseRepository? = this.takeIf { signedGatewayCurrent(binding) }

            override suspend fun channelsPage(mineOnly: Boolean, cursor: String?): Result<app.pulse.domain.model.FeedPage<Channel>> =
                signedGatewayResult(inSignedGateway(binding) { it.channels(owner, mineOnly, cursor) })
                    .map { page -> app.pulse.domain.model.FeedPage(page.channels.map { it.toChannel() }, page.nextCursor, page.hasMore == true) }

            override suspend fun channels(mineOnly: Boolean): Result<List<Channel>> =
                channelsPage(mineOnly, null).map { it.items }

            override suspend fun createChannel(name: String, description: String?, photo: String?): Result<Channel> =
                createScopedChannel(binding, name, description, photo)

            override suspend fun subscribeReviewedChannel(channel: Channel): Result<Boolean> =
                signedGatewayResult(inSignedGateway(binding) { it.subscribeChannel(channel.id, owner, channel.revision) })
                    .map { outcome -> scheduleConversationsRefresh(); outcome.already }

            override suspend fun subscribeChannel(channelId: String): Result<Boolean> =
                signedGatewayResult(inSignedGateway(binding) { it.subscribeChannel(channelId, owner) })
                    .map { outcome -> scheduleConversationsRefresh(); outcome.already }

            override suspend fun unsubscribeReviewedChannel(channel: Channel): Result<Unit> =
                unsubscribeScopedChannel(binding, channel.id, channel.revision)

            override suspend fun unsubscribeChannel(channelId: String): Result<Unit> =
                unsubscribeScopedChannel(binding, channelId, null)
        }
    }

    private fun <T> channelScopeUnavailable(): Result<T> =
        Result.failure(IllegalStateException("Reopen Channels on the original signed-in gateway."))

    override suspend fun channels(mineOnly: Boolean): Result<List<Channel>> =
        boundChannels()?.channels(mineOnly) ?: channelScopeUnavailable()

    override suspend fun channelsPage(mineOnly: Boolean, cursor: String?): Result<app.pulse.domain.model.FeedPage<Channel>> =
        boundChannels()?.channelsPage(mineOnly, cursor) ?: channelScopeUnavailable()

    override suspend fun createChannel(name: String, description: String?, photo: String?): Result<Channel> =
        boundChannels()?.createChannel(name, description, photo) ?: channelScopeUnavailable()

    private suspend fun createScopedChannel(binding: SignedGatewayBinding, name: String, description: String?, photo: String?): Result<Channel> {
        val account = binding.account
        val owner = account.owner
        val epoch = account.epoch
        if (!signedGatewayCurrent(binding)) return channelScopeUnavailable()
        val normalizedName = name.trim(); val detail = description.orEmpty().trim(); val image = photo?.trim()?.ifBlank { null }
        val intent = kotlinx.serialization.json.JsonArray(listOf(owner, "conversation-channel", normalizedName, detail, image.orEmpty()).map { JsonPrimitive(it) }).toString()
        return persistentConversationCreation(intent, owner, epoch,
            send = { id -> inSignedGateway(binding) { it.createChannel(owner, normalizedName, detail, image, id) } },
            accept = {
                check(signedGatewayCurrent(binding)) { "The original channel gateway changed." }
                cacheConversation(requireNotNull(it.conversation), owner, epoch)
                check(signedGatewayCurrent(binding)) { "The original channel gateway changed." }
                requireNotNull(it.channel).toChannel()
            })
    }

    override suspend fun subscribeChannel(channelId: String): Result<Boolean> =
        boundChannels()?.subscribeChannel(channelId) ?: channelScopeUnavailable()

    override suspend fun subscribeReviewedChannel(channel: Channel): Result<Boolean> =
        boundChannels()?.subscribeReviewedChannel(channel) ?: channelScopeUnavailable()

    override suspend fun unsubscribeChannel(channelId: String): Result<Unit> =
        boundChannels()?.unsubscribeChannel(channelId) ?: channelScopeUnavailable()

    override suspend fun unsubscribeReviewedChannel(channel: Channel): Result<Unit> =
        boundChannels()?.unsubscribeReviewedChannel(channel) ?: channelScopeUnavailable()

    private suspend fun unsubscribeScopedChannel(binding: SignedGatewayBinding, channelId: String, revision: Long?): Result<Unit> =
        withRoomMutation(channelId) { owner, epoch ->
            if (owner != binding.account.owner || epoch != binding.account.epoch || !signedGatewayCurrent(binding)) {
                return@withRoomMutation channelScopeUnavailable()
            }
            when (val r = inSignedGateway(binding) { it.unsubscribeChannel(channelId, owner, revision) }) {
                is PulseResult.Success -> {
                    requireConversationOwner(owner, epoch)
                    database.withTransaction {
                        requireConversationOwner(owner, epoch)
                        check(signedGatewayCurrent(binding)) { "The original channel gateway changed." }
                        inboxRefreshVersion.incrementAndGet()
                        conversationDao.delete(channelId)
                        requireConversationOwner(owner, epoch)
                    }
                    Result.success(Unit)
                }
                is PulseResult.Failure -> Result.failure(apiExceptionOf(r))
            }
        }

    private suspend fun createScopedFolder(binding: SignedGatewayBinding, name: String, emoji: String): Result<FolderSummary> {
        val owner = binding.account.owner
        if (!signedGatewayCurrent(binding)) return Result.failure(IllegalStateException("Open the original signed-in folder list."))
        val payload = buildJsonObject {
            put("_gateway", binding.account.gateway)
            put("name", name.trim())
            put("emoji", folderIconId(emoji))
        }
        val intent = try { section8Journal.enqueueOrReuseFolder(owner, payload) }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (e: Exception) { return Result.failure(e) }
        val reply = inSignedGateway(binding) { it.createFolder(owner, name, emoji, intent.clientId) }
        if (signedGatewayCurrent(binding) && (reply is PulseResult.Success ||
            reply is PulseResult.Failure && (reply.status in setOf(400,403,404) ||
                reply.status == 410 && reply.code == "folder_creation_gone" && reply.receiptClientId == intent.clientId))) {
            section8Journal.confirm(owner, intent.clientId)
        }
        return signedGatewayResult(reply).map { it.toFolderSummary() }
    }

    override suspend fun createFolder(name: String, emoji: String): Result<FolderSummary> =
        boundFolders()?.createFolder(name, emoji) ?: Result.failure(IllegalStateException("Open the original signed-in folder list."))
    override suspend fun updateReviewedFolder(folder: FolderSummary, name: String?, emoji: String?, position: Int?): Result<Unit> =
        boundFolders()?.updateReviewedFolder(folder, name, emoji, position) ?: Result.failure(IllegalStateException("Reopen folders."))
    override suspend fun deleteReviewedFolder(folder: FolderSummary): Result<Unit> =
        boundFolders()?.deleteReviewedFolder(folder) ?: Result.failure(IllegalStateException("Reopen folders."))
    override suspend fun saveReviewedFolderMembership(folder: FolderSummary, conversationIds: List<String>): Result<Unit> =
        boundFolders()?.saveReviewedFolderMembership(folder, conversationIds) ?: Result.failure(IllegalStateException("Reopen folders."))

    override suspend fun updateFolder(folderId: String, name: String?, emoji: String?, position: Int?): Result<Unit> =
        ownedAccountRequest { api.patchFolder(folderId, name, emoji, position, it) }.map { Unit }

    override suspend fun deleteFolder(folderId: String): Result<Unit> =
        ownedAccountRequest { api.deleteFolder(folderId, it) }.map { Unit }

    override suspend fun setFolderConversations(folderId: String, conversationIds: List<String>): Result<Unit> =
        ownedAccountRequest { api.setFolderConversations(folderId, conversationIds, it) }.map { Unit }

    /** POST one terminal call-log row; network-class failures enqueue the EXACT payload. */
    private suspend fun postCallLog(payload: kotlinx.serialization.json.JsonObject): Result<Unit> =
        when (val r = postCallLogRaw(payload)) {
            is PulseResult.Success -> {
                // Reconcile the authoritative row (server id + resolved peer).
                r.value.item?.let {
                    callLogDao.upsert(CallLogCacheEntity.from(it.toDomain()))
                }
                Result.success(Unit)
            }
            is PulseResult.Failure ->
                if (r.kind == PulseResult.Failure.Kind.NETWORK) {
                    callLogDao.enqueue(
                        CallLogQueueEntity(payloadJson = payload.toString(), createdAt = java.time.Instant.now().toString()),
                    )
                    Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
                } else {
                    Result.failure(IllegalStateException("${r.kind}: ${r.message}"))
                }
        }

    private suspend fun postCallLogRaw(payload: kotlinx.serialization.json.JsonObject): PulseResult<CallLogCreatedDto> {
        val userId = payload["userId"]?.jsonPrimitive?.content ?: ""
        val conversationId = payload["conversationId"]?.jsonPrimitive?.content ?: ""
        val peerId = payload["peerId"]?.jsonPrimitive?.content ?: ""
        val kind = payload["kind"]?.jsonPrimitive?.content ?: "voice"
        val status = payload["status"]?.jsonPrimitive?.content ?: "missed"
        val durationSec = payload["durationSec"]?.jsonPrimitive?.longOrNull ?: 0L
        return api.createCallLog(userId, conversationId, peerId, kind, status, durationSec)
    }

    companion object {
        private val roomRecordingProcess = java.util.UUID.randomUUID().toString()
        private const val TAG = "PulseRepo"
        private const val OFFLINE_BACKOFF_MS = 60_000L

        /** Web MAX_QUEUE parity for the call-log single-writer queue. */
        const val MAX_CALL_LOG_QUEUE = 50

        /** Web MAX_QUEUE parity - the outbox never holds more rows. */
        const val MAX_OUTBOX = 50


        /** Self-heal beat while a flush is pending (plan §6). */
        const val SELF_HEAL_MS = 20_000L

        /** Handles nobody may claim - offline safety net mirroring registry/handles.json. */
        private val BUILT_IN_RESERVED = setOf(
            "admin", "administrator", "root", "system", "support", "help", "team",
            "official", "moderator", "mod", "pulse", "staff", "security", "noreply",
            "notifications", "bot", "api", "gs",
        )
    }
}

// wire → domain mappers (kept beside the cache they feed)

fun ConversationSummaryDto.toDomain(viewerId: String?, previous: Conversation? = null): Conversation {
    val others = members.filter { it.id != viewerId }
    val title = name
        ?: others.firstOrNull()?.name
        ?: members.firstOrNull()?.name
        ?: "Conversation"
    val kind = when {
        isSelf == true -> Conversation.Kind.DM
        broadcastMode == true -> Conversation.Kind.CHANNEL
        isGroup -> Conversation.Kind.GROUP
        else -> Conversation.Kind.DM
    }
    val last = lastMessage
    val collapsed = last?.content?.replace(Regex("\\s+"), " ")?.trim().orEmpty()
    val isImage = last?.imagePath != null && collapsed.isEmpty()
    val isAudio = !isImage && last?.audioPath != null && collapsed.isEmpty()
    val isFile = !isImage && !isAudio && last?.kind == "file" && last?.filePath != null
    val mutedEpoch = PulseTime.epochMs(mutedUntil)
    val mapped = Conversation(
        id = id,
        kind = kind,
        title = title,
        avatar = photo ?: others.firstOrNull()?.avatar?.takeUnless { isGroup && id.startsWith("g_") },
        lastMessagePreview = if (last == null) null else if (last.viewOnce == true) "View-once message"
            else app.pulse.protocol.PulseWave7Logic.interactionPreview(last.kind, last.payload.objectPayloadText()) ?: collapsed,
        lastMessageAuthorName = last?.toDomain()?.displayAuthorName,
        lastMessageKind = last?.kind,
        // Web row stamp prefers the last message's time, falling back to updatedAt.
        lastActivityAt = last?.createdAt ?: updatedAt,
        unreadCount = unreadCount ?: 0,
        firstUnreadMessageId = firstUnreadMessageId,
        lastMessageExpiresAtEpochMs = messageExpiryEpochMs(last?.expiresAt),
        unreadExpirations = unreadExpirations.mapNotNull {
            val deadline = messageExpiryEpochMs(it.expiresAt) ?: Long.MIN_VALUE
            if (it.count > 0) app.pulse.domain.model.UnreadExpiration(deadline, it.count) else null
        },
        isPinned = !pinnedAt.isNullOrBlank(),
        // Mute truth = the window is in the future, not merely non-null (spec §7.4).
        isMuted = mutedEpoch > System.currentTimeMillis(),
        isArchived = !archivedAt.isNullOrBlank(),
        memberIds = members.map { it.id },
        memberNames = members.map { it.name },
        accentColor = others.firstOrNull()?.color ?: members.firstOrNull()?.color,
        streakCount = streakCountOf(myStreak),
        myDraft = myDraft,
        isSelf = isSelf == true,
        myManualUnread = myManualUnread == true,
        streakAtRiskCount = streakCountOf(deadStreak),
        streakLost = streakCountOf(lostStreak) > 0,
        lastMessageMine = last?.toDomain()?.isOutgoingFor(viewerId) == true,
        lastMessageDeleted = last?.deletedAt != null,
        lastMessageIsReply = last?.replyTo != null || last?.parentId != null,
        lastMessageIsImage = isImage,
        lastMessageIsAudio = isAudio,
        lastMessageIsFile = isFile,
        lastMessageFileName = last?.fileName,
        mutedUntilEpoch = mutedEpoch,
        otherUserId = others.firstOrNull()?.id ?: members.firstOrNull()?.id,
        isChannel = broadcastMode == true,
        members = members.map { dto ->
            ConversationMember(
                id = dto.id,
                name = dto.name,
                color = dto.color,
                avatar = dto.avatar,
                lastReadAt = PulseTime.epochMs(dto.lastReadAt).takeIf { it > 0 },
                role = dto.role,
                readMembershipId = dto.readMembershipId,
                readIntent = dto.readIntent,
                verificationBadge = dto.verificationBadge?.let { badge ->
                    val until = PulseTime.epochMs(badge.validUntil)
                    if (badge.kind in setOf("premium", "community", "standard") && until > System.currentTimeMillis())
                        app.pulse.domain.model.VerificationBadge(badge.kind, until) else null
                },
            )
        },
    )
    // Detail endpoints omit lastMessage/unread and viewer pin/archive fields.
    // Opening room info must not wipe the inbox preview, badge or expiry schedule.
    if (unreadCount != null || previous == null) return mapped
    return mapped.copy(
        lastMessagePreview = previous.lastMessagePreview,
        lastMessageAuthorName = previous.lastMessageAuthorName,
        lastMessageKind = previous.lastMessageKind,
        lastActivityAt = previous.lastActivityAt,
        unreadCount = previous.unreadCount,
        firstUnreadMessageId = previous.firstUnreadMessageId,
        unreadExpirations = previous.unreadExpirations,
        lastMessageExpiresAtEpochMs = previous.lastMessageExpiresAtEpochMs,
        lastMessageMine = previous.lastMessageMine,
        lastMessageDeleted = previous.lastMessageDeleted,
        lastMessageIsReply = previous.lastMessageIsReply,
        lastMessageIsImage = previous.lastMessageIsImage,
        lastMessageIsAudio = previous.lastMessageIsAudio,
        lastMessageIsFile = previous.lastMessageIsFile,
        lastMessageFileName = previous.lastMessageFileName,
        isPinned = previous.isPinned, isArchived = previous.isArchived,
        isMuted = previous.isMuted, mutedUntilEpoch = previous.mutedUntilEpoch,
    )
}

/** myStreak/deadStreak/lostStreak are {"count": n} on the wire - tolerate ints too. */
private fun streakCountOf(el: kotlinx.serialization.json.JsonElement?): Int = runCatching {
    (el?.jsonObject?.get("count") as? JsonPrimitive)?.intOrNull
        ?: el?.jsonPrimitive?.intOrNull
        ?: 0
}.getOrDefault(0)

/** R70 - the streak "best" field the room-info streak row renders (0 = absent). */
private fun streakBestOf(el: kotlinx.serialization.json.JsonElement?): Int = runCatching {
    (el?.jsonObject?.get("best") as? JsonPrimitive)?.intOrNull ?: 0
}.getOrDefault(0)

fun UserDto.toDomain(): User = User(
    id = id,
    name = name,
    handle = username ?: "",
    avatar = avatar,
    coverImage = coverImage,
    bio = bio,
    lastSeen = lastSeen,
    verified = verified == true,
    color = color,
    statusEmoji = statusEmoji,
    statusText = statusText,
)

/** Full AppUser row (GET/PATCH /api/users/{id}) → the profile-page model. */
fun FullUserDto.toUserProfile(): UserProfile = UserProfile(
    id = id,
    name = name,
    handle = username,
    about = about,
    color = color,
    avatar = avatar,
    coverImage = coverImage,
    statusEmoji = statusEmoji,
    statusText = statusText,
    createdAtIso = createdAt,
    lastSeenIso = lastSeenAt,
    availability = availability?.takeIf{it in setOf("available","away","dnd","offline")},
)

/** One directory row (GET /api/channels) → the channels-page model. */
fun ChannelDto.toChannel(): Channel = Channel(
    id = id,
    name = name?.ifBlank { "Channel" } ?: "Channel",
    description = description,
    memberCount = memberCount,
    isSubscribed = isSubscribed,
    unread = unread,
    preview = preview,
    photo = photo,
    revision = revision,
)

/** Wire folder row → the rail model (POST/PATCH /api/folders bodies). */
fun FolderDto.toFolderSummary(listRev: Int? = null): FolderSummary = FolderSummary(
    id = id,
    name = name,
    // R18 icon-id contract - normalize on read (stale emoji to the default).
    emoji = folderIconId(emoji),
    conversationIds = conversationIds,
    revision = rev.takeIf { id.startsWith("fd_") },
    listRevision = listRev.takeIf { id.startsWith("fd_") },
    position = position,
)

private const val MaskedTextKind = "masked_text"

fun ChatMessageDto.toDomain(): Message = Message(
    readByMembershipIds = readByMembershipIds.distinct(),
    id = id,
    conversationId = conversationId,
    authorId = senderId,
    authorName = sender?.name ?: "Unknown",
    kind = kindOf(kind),
    body = content,
    createdAt = createdAt,
    editedAt = editedAt,
    deletedAt = deletedAt,
    // THREAD vs QUOTE (spec §1.1): parentId is the thread root, replyTo is
    // the inline quote - they are DIFFERENT axes and never merged.
    replyToId = replyTo?.id,
    threadRootId = parentId,
    pinnedAt = pinnedAt,
    viewedOnce = viewOnce == true,
    reactions = reactions.mapNotNull { r ->
        val e = r.emoji ?: return@mapNotNull null
        // Wire groups per emoji ({ emoji, userIds, count }); expand to per-user rows.
        val ids = r.userIds ?: listOfNotNull(r.userId)
        ids.map { Reaction(emoji = e, userId = it) }
    }.flatten(),
    replyToBody = replyTo?.content,
    replyToAuthor = replyTo?.senderName,
    quoteBounds = replyTo?.privacyBounds(),
    senderColor = sender?.color,
    viaAutomation = viaAutomation == true,
    durationMs = durationMs,
    imagePath = imagePath,
    audioPath = audioPath,
    filePath = filePath,
    fileName = fileName,
    fileSize = fileSize,
    viewOnce = viewOnce == true,
    // Wave 2 depth (tolerant: absent/garbled keys degrade to null)
    viewedAt = PulseTime.epochMs(viewedAt).takeIf { it > 0L },
    transcript = transcript,
    transcribedAt = PulseTime.epochMs(transcribedAt).takeIf { it > 0L },
    // Poll pick derives from options[].votedBy via PollInfo.pickFor - the
    // wire myOptionId is actor-relative on relays and NEVER trusted (spec §1 row 2).
    poll = poll.decodePollDto()?.toInfo(),
    linkPreview = linkPreview.decodeLinkPreviewDto()?.toInfo(),
    topicId = topicId,
    // Wave 7 rich objects ride payload as a RAW JSON STRING (red packet / game /
    // tournament carriers) - cards parse tolerantly via PulseWave7Logic.
    payload = payload.objectPayloadText(),
    // REM-A - incognito + disappearing (F-MS-17/19): wire carries the anon flag,
    // the deterministic alias, and the purge deadline (ISO → epoch ms).
    anon = anon == true,
    anonAlias = anonAlias,
    mask = mask?.let { app.pulse.domain.model.MessageMask(it.id, it.alias, it.avatar) }
        ?.takeIf { it.isValid() },
    expiresAtEpochMs = messageExpiryEpochMs(expiresAt),
    // Section-5 "Old Android expiry loss": keep the authoritative wire value
    // so a row whose deadline fails to parse can be rebuilt, not lost.
    expiresAtRaw = expiresAt,
)

// Wave 2 wire → domain mappers (saved library + topics)

fun SavedItemDto.toSavedItem(): SavedItem = SavedItem(
    savedAt = PulseTime.epochMs(savedAt),
    conversationId = conversation.id,
    conversationName = conversation.name,
    isGroup = conversation.isGroup,
    message = message.toDomain(),
)

fun SavedItemDto.toSavedEntity(): SavedMessageEntity = SavedMessageEntity(
    messageId = message.id,
    conversationId = conversation.id,
    savedAt = savedAt,
)

fun TopicDto.toDomain(): Topic = Topic(
    id = id,
    name = name,
    // R18 icon-id contract - normalize on read so stale emoji literals or
    // unknown values never reach the UI (they resolve to the default id).
    emoji = topicIconId(emoji),
    lastMessageAt = PulseTime.epochMs(lastMessageAt).takeIf { it > 0L },
    messageCount = messageCount,
    unreadCount = unreadCount,
    firstUnreadMessageId = firstUnreadMessageId,
    unreadExpirations = unreadExpirations.map { app.pulse.domain.model.UnreadExpiration(
        messageExpiryEpochMs(it.expiresAt) ?: Long.MIN_VALUE, it.count) },
)

/** Wire ScheduledItem row → the domain model (tolerant: blanks stay blank). */
fun ScheduledItemDto.toDomainScheduled(): ScheduledItem = ScheduledItem(
    id = id,
    conversationId = conversationId,
    content = content,
    scheduledAtIso = scheduledAt,
    cancelledAtIso = cancelledAt,
    cancelledReason = cancelledReason,
)

/**
 * Upload paths the wire accepts are "/api/uploads/<file>" (validated by the
 * users + conversations PATCH routes); the uploads route itself returns a
 * bare "<uuid>.<ext>" filename. Blank ("clear") passes through untouched.
 */
internal fun normalizeUploadPath(path: String): String {
    val trimmed = path.trim()
    if (trimmed.isEmpty()) return trimmed
    return if (trimmed.startsWith("/api/uploads/")) trimmed else "/api/uploads/$trimmed"
}

private fun kindOf(wire: String): Message.Kind = when (wire) {
    "text" -> Message.Kind.TEXT
    "image" -> Message.Kind.IMAGE
    "voice" -> Message.Kind.VOICE
    "video" -> Message.Kind.VIDEO
    "file" -> Message.Kind.FILE
    "poll" -> Message.Kind.POLL
    "red_packet" -> Message.Kind.RED_PACKET
    "game" -> Message.Kind.GAME
    "tournament" -> Message.Kind.TOURNAMENT
    // R1-W2A (F-MS-24): sticker rows carry payload {emoji,pack} and render
    // as large emoji - never the system-pill fallback.
    "sticker" -> Message.Kind.STICKER
    // R1-W2F (F-MD-07): pin rows carry payload {lat,lng,label}.
    "location" -> Message.Kind.LOCATION
    else -> Message.Kind.SYSTEM
}

/**
 * Identity-flow failure that keeps the wire's error/code/suggestion intact -
 * the onboarding screen branches on exactly these (web parity with the
 * createUserRequest 409 handling in onboarding-screen.tsx).
 */
class OnboardingError(
    val status: Int?,
    val code: String?,
    val suggestion: String?,
    message: String?,
    val retryAfter: Int? = null,
) : Exception(message ?: "Request failed") {
    val isUsernameTaken: Boolean get() = code == "username_taken"
    val isNameClash: Boolean get() = status == 409 && !isUsernameTaken

    companion object {
        fun of(f: PulseResult.Failure): OnboardingError {
            // Transport-level failures carry raw engine strings ("CLEARTEXT
            // communication … not permitted") - humans get real copy instead.
            val human = if (f.status == null) "Can't reach the Pulse server - check your connection." else f.message
            return OnboardingError(f.status, f.code, f.suggestion, human, f.retryAfter)
        }
    }
}

/** GET /api/calls row → domain entry (peer resolved server-side relative to the viewer). */
private fun CallLogItemDto.toDomain(): CallLogEntry = CallLogEntry(
    id = id,
    conversationId = conversationId,
    callerId = callerId,
    calleeId = calleeId,
    kind = CallKind.of(kind),
    status = CallStatus.of(status),
    durationSec = durationSec,
    startedAt = startedAt,
    outgoing = outgoing,
    peer = peer?.let { CallPeer(id = it.id, name = it.name, color = it.color, avatar = it.avatar) },
)

private val quoteSourceIdPattern = Regex("[A-Za-z0-9_-]{1,128}")

internal fun app.pulse.protocol.ReplySnippetDto.privacyBounds(): app.pulse.domain.model.QuoteBounds {
    val raw = expiresAt
    val expiry = (raw as? kotlinx.serialization.json.JsonPrimitive)?.takeIf { it.isString }?.content
        ?.let { runCatching { java.time.Instant.parse(it).toEpochMilli() }.getOrNull() }
    val complete = quoteVersion == 1 && deleted != null && viewOnce != null &&
        (raw == kotlinx.serialization.json.JsonNull || expiry != null)
    return app.pulse.domain.model.QuoteBounds(if (complete) 1 else 0, expiry, deleted == true, viewOnce == true,
        sourceEditedAtEpochMs = sourceEditedAt?.takeIf { complete && deleted != true }
            ?.let { runCatching { java.time.Instant.parse(it).toEpochMilli() }.getOrNull() },
        sourceRootId = sourceRootId?.takeIf { complete && deleted != true && quoteSourceIdPattern.matches(it) && it != id && !it.startsWith("local_") },
        maskSessionId = maskSessionId?.takeIf { complete && deleted != true && it.matches(Regex("[0-9a-f]{32}")) },
        magicCovered = complete && magicCovered)
}
