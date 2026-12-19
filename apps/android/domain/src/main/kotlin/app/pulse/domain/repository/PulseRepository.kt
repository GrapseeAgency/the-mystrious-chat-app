package app.pulse.domain.repository

import app.pulse.domain.model.Conversation
import app.pulse.domain.model.Automation
import app.pulse.domain.model.BlockedAccount
import app.pulse.domain.model.CallLogEntry
// R1-W2F - per-conversation themes (F-FX-05).
import app.pulse.domain.model.ConvTheme
import app.pulse.domain.model.CallSignalData
import app.pulse.domain.model.CallSignalOut
import app.pulse.domain.model.CallKind
import app.pulse.domain.model.GroupCallProbe
import app.pulse.domain.model.GroupCallSignalData
import app.pulse.domain.model.GroupCallSignalOut
import app.pulse.domain.model.Channel
import app.pulse.domain.model.FlushReport
import app.pulse.domain.model.FolderSummary
import app.pulse.domain.model.GroupLeave
import app.pulse.domain.model.GroupMeta
import app.pulse.domain.model.HandleCheck
import app.pulse.domain.model.InviteJoinOutcome
import app.pulse.domain.model.InvitePreview
import app.pulse.domain.model.Message
import app.pulse.domain.model.MessageHit
import app.pulse.domain.model.MentionItem
import app.pulse.domain.model.OutboxEntry
import app.pulse.domain.model.ProfilePatch
import app.pulse.domain.model.QuickPhrase
import app.pulse.domain.model.SavedItem
import app.pulse.domain.model.SafetyState
import app.pulse.domain.model.ScheduledItem
import app.pulse.domain.model.SendReceipt
import app.pulse.domain.model.StoryGroup
import app.pulse.domain.model.StoryItem
import app.pulse.domain.model.StoryViewer
import app.pulse.domain.model.Topic
import app.pulse.domain.model.TranscribeOutcome
import app.pulse.domain.model.User
import app.pulse.domain.model.UserProfile
import app.pulse.domain.model.UserStats
import app.pulse.domain.model.Webhook
import app.pulse.domain.model.IntegrationPage
import app.pulse.protocol.AiRecapDto
import app.pulse.protocol.PulseVoiceUser
import app.pulse.protocol.AppCommunityDto
import app.pulse.protocol.AppInstallResultDto
import app.pulse.protocol.AppInstallStateDto
import app.pulse.protocol.AppInstallsBatchDto
import app.pulse.protocol.CheckinResultDto
import app.pulse.protocol.CheckinWalletResultDto
import app.pulse.protocol.EventsPageDto
import app.pulse.protocol.GameDetailDto
import app.pulse.protocol.GameMatchCreateResultDto
import app.pulse.protocol.GamesPageDto
import app.pulse.protocol.GroupEventDto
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
import app.pulse.protocol.SpaceStatePayload
import app.pulse.protocol.SwapPageDto
import app.pulse.protocol.SwapResultDto
import app.pulse.protocol.StageEndedPayload
import app.pulse.protocol.StageStatePayload
import app.pulse.protocol.TournamentCreateResultDto
import app.pulse.protocol.TournamentJoinResultDto
import app.pulse.protocol.TournamentSummaryDto
import app.pulse.protocol.TournamentsPageDto
import app.pulse.protocol.TransferResultDto
import app.pulse.protocol.VoiceChunkPayload
import app.pulse.protocol.VoicePttPayload
import app.pulse.protocol.VoiceRosterPayload
import app.pulse.protocol.VoiceTranscriptPayload
import app.pulse.protocol.VoiceTranscriptResultDto
import app.pulse.protocol.WalletPageDto
import app.pulse.protocol.WhiteboardClearResultDto
import app.pulse.protocol.WhiteboardPageDto
import app.pulse.protocol.WhiteboardPostResultDto
import app.pulse.protocol.WhiteboardStrokePostDto
import app.pulse.protocol.WhiteboardUndoResultDto
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.Flow

/** The durable native intent, separate from a signed server observation. */
data class PrivateAccountIntent(
    val available: Boolean = false,
    val token: String? = null,
    val desired: Boolean? = null,
    val superseded: Boolean = false,
    val observedRevision: Long? = null,
)

/** Live events pushed by the relay - the UDF event side of the repository. */
sealed interface PulseEvent {
    data object PrivateFeedsChanged : PulseEvent
    data object NativeCallAlertsChanged : PulseEvent
    /**
     * Section 13 item 7 - the viewer's settings blob changed on the server
     * (this device's patch echoed back, or another device's write). The prefs
     * flow re-hydrates from the snapshot; surfaces just re-read it.
     */
    data class SettingsChanged(val revision: Long?) : PulseEvent
    data class SavedSyncNotice(val message: String) : PulseEvent
    data class SavedChanged(val messageId: String) : PulseEvent
    data class MessageReceived(val conversationId: String, val message: Message) : PulseEvent
    /** Existing row changed; never an arrival, sound, effect or unread increment. */
    data class MessageUpdated(val conversationId: String, val message: Message) : PulseEvent
    data class MessageDeleted(val conversationId: String, val messageId: String) : PulseEvent
    data class MessageRead(val conversationId: String, val userId: String, val at: String?) : PulseEvent
    data class Typing(
        val conversationId: String,
        val userId: String,
        val userName: String,
        val isTyping: Boolean,
        /** Monotonic deadline anchored to the signed snapshot request, not its arrival. */
        val untilElapsed: Long? = null,
    ) : PulseEvent

    data class ComposerSaveFailed(val conversationId: String, val messageId: String, val reason: String) : PulseEvent

    // offline outbox (Wave 0)
    /** A send failed network-class and now waits in the outbox (`local_<clientId>` bubble). */
    data class OutboxQueued(val clientId: String, val conversationId: String) : PulseEvent
    /** A queued send hit a definitive 4xx verdict - the entry and its temp bubble are gone. */
    data class OutboxDropped(val clientId: String, val reason: String, val conversationId: String? = null, val threadRootId: String? = null) : PulseEvent
    /** A queued send delivered - the temp row was swapped for the real message. */
    data class OutboxFlushed(val clientId: String, val message: Message) : PulseEvent

    // native 1:1 calls (Wave 3)
    /** A call:* relay signal reached this device (offer/answer/ice/reject/cancel/hangup). */
    data class CallSignal(val signal: CallSignalData) : PulseEvent

    // R8 Task 3-c - group calls (mesh WebRTC)
    /** A gcall:* relay signal reached this device (state/offer/answer/ice/ring/ended/full). */
    data class GroupCallSignal(val signal: app.pulse.domain.model.GroupCallSignalData) : PulseEvent

    // voice rooms / stage / space (Wave 5)
    /** S→C voice:roster - wholesale roster replace (joiners + leavers). */
    data class VoiceRoster(val payload: VoiceRosterPayload) : PulseEvent
    /** S→C voice:ptt - push-to-talk latch (echoed to the sender too). */
    data class VoicePtt(val payload: VoicePttPayload) : PulseEvent
    /** A signed room transport did not accept this device's PTT admission. */
    data class VoiceTransmitDenied(val conversationId: String) : PulseEvent
    data class LiveRoomUnavailable(val conversationId: String) : PulseEvent
    data class StageAttendanceUnavailable(val conversationId: String) : PulseEvent
    data class StageModerationUnconfirmed(val conversationId: String, val ending: Boolean = false, val claiming: Boolean = false) : PulseEvent
    /** S→C voice:chunk - one 250ms PCM frame from a peer (never from self). */
    data class VoiceChunk(val payload: VoiceChunkPayload) : PulseEvent
    /** S→C voice:transcript - an ephemeral live caption. */
    data class VoiceTranscript(val payload: VoiceTranscriptPayload) : PulseEvent
    /** S→C stage:state - full stage roster (room object rides as JsonElement). */
    data class StageState(val payload: StageStatePayload) : PulseEvent
    /** S→C stage:ended - the host closed the stage. */
    data class StageEnded(val payload: StageEndedPayload) : PulseEvent
    /** S→C space:state - full spatial board (room object rides as JsonElement). */
    data class SpaceState(val payload: SpaceStatePayload) : PulseEvent
}

/** Device-side preferences (DataStore on Android, UserDefaults on iOS). */
interface PulsePrefsStore {
    val viewerId: Flow<String?>
    val viewerName: Flow<String?>
    /** The avatar palette key chosen at onboarding ("emerald"…"cyan") - header avatar. */
    val viewerColor: Flow<String?>
    val fxMode: Flow<String>
    val darkOverride: Flow<String>
    val reducedMotion: Flow<Boolean>
    val raisedContrast:Flow<Boolean> get()=kotlinx.coroutines.flow.flowOf(false)
    suspend fun setRaisedContrast(value:Boolean){throw UnsupportedOperationException("Contrast is unavailable")}
    val textSizeFloor:Flow<String> get()=kotlinx.coroutines.flow.flowOf("system")
    suspend fun setTextSizeFloor(value:String){throw UnsupportedOperationException("Text size is unavailable")}
    suspend fun readDevicePreferenceBackup(): app.pulse.domain.settings.DevicePreferenceBackup =
        throw UnsupportedOperationException("Device settings backup unavailable")
    suspend fun restoreDevicePreferenceBackup(owner: String, expected: app.pulse.domain.settings.DevicePreferenceBackup, value: app.pulse.domain.settings.DevicePreferenceBackup): Boolean {
        throw UnsupportedOperationException("Device settings restore unavailable")
    }
    val messageAlertStyle: Flow<app.pulse.domain.notify.MessageAlertStyle>
        get() = kotlinx.coroutines.flow.flowOf(app.pulse.domain.notify.MessageAlertStyle())
    suspend fun setMessageSoundPack(value: app.pulse.domain.notify.MessageSoundPack) {
        throw UnsupportedOperationException("Sound pack preference unavailable")
    }
    suspend fun setMessageVibration(value: app.pulse.domain.notify.MessageVibration) {
        throw UnsupportedOperationException("Vibration pattern preference unavailable")
    }
    val chatPhotoQuality:Flow<String> get()=kotlinx.coroutines.flow.flowOf("balanced")
    suspend fun setChatPhotoQuality(value:String){throw UnsupportedOperationException("Photo quality is unavailable")}
    val chatPhotoDownload:Flow<String> get()=kotlinx.coroutines.flow.flowOf("any")
    suspend fun setChatPhotoDownload(value:String){throw UnsupportedOperationException("Photo downloads are unavailable")}
    val animationIntensity:Flow<String> get()=kotlinx.coroutines.flow.flowOf("standard")
    suspend fun setAnimationIntensity(value:String) { throw UnsupportedOperationException("Animation intensity is unavailable") }
    /** Persisted chats-list filter - "all" | "unread" | "groups" (web ChatsListFilter). */
    val chatsListFilter: Flow<String>
    /** Optional user-set gateway origin ("https://host") - null/empty = offline-first. */
    val serverBase: Flow<String?>
    /** Voice playback speed (1x/1.5x/2x) - Wave 2 spec §1 row 12, applied live + on (re)start. */
    val voiceRate: Flow<Float>
    /** Live-caption toggle for voice rooms (web parity key pulse-voice-captions). */
    val voiceCaptions: Flow<Boolean>

    // Wave 8 - LOCAL settings (web pulse.settings.v1 parity)
    // These never ride the server prefs blob - the web keeps them in a
    // localStorage zustand store; native keeps them in DataStore.

    /** Haptic feedback master toggle (web hapticsOn, default true). */
    val hapticsOn: Flow<Boolean>
    /**
     * R14 - device-local master ding gate (web pulse.settings.v1 soundOn,
     * default true): SEPARATE from the server notifSound blob, exactly like
     * the web splits playIncomingPing's gate from the "Message pop" pref.
     */
    val soundOn: Flow<Boolean>
    /** Quiet hours - silence incoming pings/haptics inside the window. */
    val quietHoursOn: Flow<Boolean>
    /** Quiet window start 'HH:mm' 24h LOCAL time (default 22:00). */
    val quietStart: Flow<String>
    /** Quiet window end 'HH:mm' 24h LOCAL time - may be < start → overnight (default 07:00). */
    val quietEnd: Flow<String>
    val quietWindow: Flow<Triple<Boolean, String, String>>
        get() = kotlinx.coroutines.flow.combine(quietHoursOn, quietStart, quietEnd) { on, start, end -> Triple(on, start, end) }

    /**
     * R10-a - biometric App lock (device-local, never rides the server blob):
     * ON → the app presents a BiometricPrompt gate (BIOMETRIC_WEAK |
     * DEVICE_CREDENTIAL) before any Pulse surface is reachable.
     */
    val appLockEnabled: Flow<Boolean>

    suspend fun setHapticsOn(value: Boolean)
    suspend fun setSoundOn(value: Boolean)
    suspend fun setQuietHoursOn(value: Boolean)
    suspend fun setQuietStart(value: String)
    suspend fun setQuietEnd(value: String)
    suspend fun setAppLockEnabled(value: Boolean)

    // R2-C - design language + spotlight + whiteboard draft

    /**
     * R2-C item 3 - design-language selection. EXACTLY the web value strings
     * (src/lib/ui-theme.ts): "glass" | "kinetic" | "minimal" | "dynamic" |
     * "aero", persisted under the web key `pulse.uiTheme.v2`.
     */
    val uiTheme: Flow<String>
    suspend fun setUiTheme(id: String)

    /**
     * R2-C item 7 - spotlight recent searches (web spotlight.tsx:50-73
     * parity): last 5 queries, deduped case-insensitively, newest first,
     * stored under the web key `pulse.spotlight.recents.v1`.
     */
    val spotlightRecents: Flow<List<String>>
    suspend fun pushSpotlightRecent(query: String)
    suspend fun clearSpotlightRecents()

    /**
     * R4-B item 3 / R14 - navigation architecture (web nav-registry.ts
     * parity): one of the 13 PulseNavStyle ids, persisted under the web's
     * EXACT key `pulse.navStyle.v2`; unreadable values (junk, wrong case)
     * resolve to the capsule default on read.
     */
    val navStyle: Flow<app.pulse.protocol.PulseNavStyle>
    suspend fun setNavStyle(style: app.pulse.protocol.PulseNavStyle)

    /**
     * R2-C item 4 - the whiteboard PENDING-stroke draft (iOS
     * PulseWhiteboardDraft parity): per-conversation durable queue of
     * unsynced strokes - write-through on draw, restore on sheet open,
     * purge on the server verdict / board-reset path.
     */
    suspend fun whiteboardDraft(conversationId: String): List<app.pulse.protocol.WhiteboardStrokePostDto>
    suspend fun appendWhiteboardDraft(conversationId: String, stroke: app.pulse.protocol.WhiteboardStrokePostDto)
    suspend fun dropFirstWhiteboardDraft(conversationId: String, count: Int)
    suspend fun dropLastWhiteboardDraft(conversationId: String)
    suspend fun replaceAllWhiteboardDraft(conversationId: String, strokes: List<app.pulse.protocol.WhiteboardStrokePostDto>)
    suspend fun clearWhiteboardDraft(conversationId: String)

    suspend fun setViewer(id: String?, name: String?, color: String? = null)
    /** Metadata-only acknowledgement: implementations must check owner and session
     * inside the storage transaction. Null fields are untouched; never changes identity,
     * credentials or transport. The non-suspending guard must read the live session. */
    suspend fun updateViewerMetadata(ownerId: String, name: String?, color: String?, isCurrent: () -> Boolean): Boolean = false
    suspend fun setFxMode(mode: String)
    suspend fun setDarkOverride(value: String)
    suspend fun setReducedMotion(value: Boolean)
    suspend fun setChatsListFilter(value: String)
    suspend fun setServerBase(value: String?)
    suspend fun setVoiceRate(value: Float)
    suspend fun setVoiceCaptions(value: Boolean)
}

/** Local staging failed; a network Retry cannot claim this value was retained. */
class SettingsPersistenceFailure(cause: Throwable) : Exception(
    "Settings could not be saved on this device. Choose the setting again.", cause,
)

data class ClearOwnMessagesOutcome(val confirmed:Int=0,val alreadyDeleted:Int=0,val outsideWindow:Int=0,val expired:Int=0) {
    fun summary():String {
        val parts=buildList {
            if(confirmed>0)add("Confirmed $confirmed deletions.")
            if(alreadyDeleted>0)add("$alreadyDeleted already deleted.")
            if(outsideWindow>0)add("$outsideWindow older messages were left in the chat.")
            if(expired>0)add("$expired messages had expired.")
        }
        return parts.joinToString(" ").ifBlank{"No messages to clear."}
    }
}

/** Contract every Pulse data source (remote-first, Room cache) must honor. */
interface PulseRepository {
    /** Bind the client to a viewer identity (REST userId + socket join). Idempotent per id. */
    fun start(userId: String)
    /** Background wake-ups must not replace a foreground account selection. */
    fun startBackgroundIfIdle(userId: String): Boolean = viewerId == userId


    /** End the current account transport and cancel account-owned work. */
    fun stop() {}

    /** Capture the account receiver before launching feature-owned asynchronous work. */
    fun boundToCurrentAccount(): PulseRepository = this

    /** The caller supplies a thread-safe revision for this foreground appearance and its access scope.
     * Retire it on navigation, block, hide or sharing change, even if the same profile is revisited. */
    fun boundProfileTree(subject: String, surfaceRevision: () -> java.util.UUID?): ProfileTreeAccess? = null
    /** Reason-free, process-local revocation fence. A change is not evidence of a particular social event. */
    fun profileAudienceFence(): kotlinx.coroutines.flow.StateFlow<java.util.UUID>? = null

    /** Freeze a Story draft's account, gateway and credential for all composer operations. */
    fun boundStoryComposer(): PulseRepository? = null

    /** Bind private audio review, capture/import, upload and playback to one signed-in gateway. */
    fun boundProfileAudio(): PulseRepository? = null

    /** Use one account, gateway and credential for profile world review and changes. */
    fun boundProfileWorld(): PulseRepository? = null

    /** Bind reviewed account-security operations to the session whose credentials were reviewed. */
    fun boundAccountSecurity(): PulseRepository? = null
    suspend fun revokeCurrentSignIn(): Result<Unit> =
        Result.failure(UnsupportedOperationException("Remote sign-out unavailable"))


    /** One authenticated account/gateway capability for the entire Updates reader. */
    fun boundUpdateReader(): PulseRepository? = null
    /** Author timeline reads are available only on the signed, foreground bound reader. */
    suspend fun readProfilePosts(window: app.pulse.protocol.ProfilePostWindow): Result<app.pulse.protocol.ProfilePostPage> =
        Result.failure(IllegalStateException("Profile posts are unavailable."))
    suspend fun readUpdates(window: app.pulse.protocol.UpdateWindow): Result<app.pulse.protocol.UpdatePage> =
        Result.failure(IllegalStateException("Updates is unavailable."))
    suspend fun updatesWaiting(head:String): Result<app.pulse.protocol.UpdateFreshness> =
        Result.failure(IllegalStateException("Freshness unavailable."))
    suspend fun markUpdate(post: String, signal: app.pulse.protocol.UpdateSignal, enabled: Boolean): Result<Unit> =
        Result.failure(IllegalStateException("Updates is unavailable."))
    suspend fun reviewRisingUpdates(request:app.pulse.protocol.UpdateTrendRequest):Result<app.pulse.protocol.UpdateTrendPage> = Result.failure(IllegalStateException("Public topics unavailable."))
    suspend fun searchPublicUpdates(request:app.pulse.protocol.UpdateSearchRequest):Result<app.pulse.protocol.UpdateSearchPage> = Result.failure(IllegalStateException("Updates search unavailable."))
    suspend fun readUpdateManaged(kind:app.pulse.protocol.UpdateRelationKind,after:String?,revision:Long?):Result<app.pulse.protocol.UpdateManagedPage> = Result.failure(IllegalStateException("Updates relationships unavailable."))
    suspend fun removeUpdateManaged(kind:app.pulse.protocol.UpdateRelationKind,page:app.pulse.protocol.UpdateManagedPage,entry:app.pulse.protocol.UpdateManagedAccount):Result<Unit> = Result.failure(IllegalStateException("Updates relationship unavailable."))
    suspend fun readUpdateFollow(target:app.pulse.protocol.UpdateFollowTarget):Result<app.pulse.protocol.UpdateFollowCard> = Result.failure(IllegalStateException("Updates follow unavailable."))
    suspend fun writeUpdateFollow(target:app.pulse.protocol.UpdateFollowTarget,expected:app.pulse.protocol.UpdateFollowReview,enabled:Boolean):Result<app.pulse.protocol.UpdateFollowReview> = Result.failure(IllegalStateException("Updates follow unavailable."))
    suspend fun muteUpdateAuthor(author:String,enabled:Boolean):Result<Unit> = Result.failure(IllegalStateException("Updates mute unavailable."))
    suspend fun blockUpdateAuthor(author:String):Result<Unit> = Result.failure(IllegalStateException("Block unavailable."))
    suspend fun reviewUpdateMovie(id:String):Result<Unit> = Result.failure(IllegalStateException("Updates video unavailable."))
    suspend fun updateMovie(id:String):Result<ByteArray> = Result.failure(IllegalStateException("Updates video unavailable."))
    suspend fun updatePicture(id: String, mime: String, poster: Boolean): Result<ByteArray> =
        Result.failure(IllegalStateException("Updates is unavailable."))
    suspend fun readQuotedUpdate(target:app.pulse.protocol.UpdateQuoteTarget):Result<app.pulse.protocol.UpdateQuotedSource> = Result.failure(IllegalStateException("Quoted update unavailable."))
    suspend fun readUpdatePostTopics():Result<List<app.pulse.protocol.UpdateTopic>> = Result.failure(IllegalStateException("Post topics are unavailable."))
    suspend fun readUpdateInterests(): Result<app.pulse.protocol.UpdateInterests> =
        Result.failure(IllegalStateException("Updates is unavailable."))
    suspend fun writeUpdateInterests(expected:app.pulse.protocol.UpdateInterestReview,topics:Set<String>):Result<app.pulse.protocol.UpdateInterestReview> =
        Result.failure(IllegalStateException("Updates is unavailable."))
    suspend fun readUpdateActivity(unread:Boolean,before:String?):Result<app.pulse.protocol.UpdateActivityWindow> = Result.failure(IllegalStateException("Updates activity unavailable."))
    suspend fun readUpdateActivityDetail(event:app.pulse.protocol.UpdateActivityEvent):Result<app.pulse.protocol.UpdateActivityDetail> = Result.failure(IllegalStateException("Updates activity unavailable."))
    suspend fun markUpdateActivityRead(ids:Set<String>):Result<List<String>> = Result.failure(IllegalStateException("Updates activity unavailable."))
    suspend fun readFollowedReplyContext(target:app.pulse.protocol.UpdateFollowedReplyTarget):Result<app.pulse.protocol.UpdateFollowedReplyRead> = Result.failure(IllegalStateException("Followed reply unavailable."))
    suspend fun readSavedReplyContext(target:app.pulse.protocol.UpdateSavedReplyTarget):Result<app.pulse.protocol.UpdateSavedReplyContext> = Result.failure(IllegalStateException("Saved discussion unavailable."))
    suspend fun setSavedDiscussionReply(target:app.pulse.protocol.UpdateSavedReplyTarget,enabled:Boolean):Result<Unit> = Result.failure(IllegalStateException("Reply save unavailable."))
    suspend fun readDiscussionPost(root:String):Result<app.pulse.protocol.UpdateNote> = Result.failure(IllegalStateException("Post detail unavailable."))
    suspend fun readUpdateThread(request:app.pulse.protocol.UpdateThreadWindow):Result<app.pulse.protocol.UpdateThreadPage> = Result.failure(IllegalStateException("Updates discussion unavailable."))
    suspend fun updateDiscussion(root:String,before:String?):Result<app.pulse.protocol.UpdateDiscussion> =
        Result.failure(IllegalStateException("Replies unavailable."))
    suspend fun readUpdateReportHistory(request:app.pulse.protocol.UpdateReportReviewPage):Result<app.pulse.protocol.UpdateReportHistory> = Result.failure(IllegalStateException("Report history unavailable."))
    suspend fun readUpdateCases(request:app.pulse.protocol.UpdateCaseRequest):Result<app.pulse.protocol.UpdateAuthorCases> = Result.failure(IllegalStateException("Cases unavailable."))
    suspend fun readUpdateCase(target:app.pulse.protocol.UpdateCaseTarget):Result<app.pulse.protocol.UpdateAuthorCase> = Result.failure(IllegalStateException("Case unavailable."))
    suspend fun submitUpdateAppeal(target:app.pulse.protocol.UpdateCaseTarget,statement:String):Result<app.pulse.protocol.UpdateAuthorCase> = Result.failure(IllegalStateException("Appeal unavailable."))
    suspend fun updateReport(post:String,reason:String,details:String="",replyRoot:String?=null):Result<Unit> = Result.failure(IllegalStateException("Report unavailable."))
    suspend fun readOwnedUpdate(post:String):Result<app.pulse.protocol.UpdateOwnerEdit> = Result.failure(IllegalStateException("Update editor unavailable."))
    suspend fun writeOwnedUpdate(post:String,expected:Long,body:String,media:List<app.pulse.protocol.UpdateAttachmentInput>):Result<app.pulse.protocol.UpdateOwnerEdit> = Result.failure(IllegalStateException("Update editor unavailable."))
    suspend fun changeOwnedUpdate(post:String,action:app.pulse.protocol.UpdateOwnerAction):Result<Unit> = Result.failure(IllegalStateException("Update action unavailable."))
    suspend fun pendingUpdatePublication():Result<String?> = Result.failure(IllegalStateException("Publication journal unavailable."))
    suspend fun checkUpdatePublication(key:String,cancel:Boolean=false):Result<app.pulse.protocol.UpdateSendState> = Result.failure(IllegalStateException("Publication receipt unavailable."))
    suspend fun clearUpdatePublication(key:String):Result<Unit> = Result.failure(IllegalStateException("Publication journal unavailable."))
    suspend fun readUpdateRankControls():Result<app.pulse.protocol.UpdateRankControls> = Result.failure(IllegalStateException("Feed controls unavailable."))
    suspend fun writeUpdateRankControls(expected:app.pulse.protocol.UpdateRankControls,wanted:app.pulse.protocol.UpdateRankControls,reset:Boolean):Result<app.pulse.protocol.UpdateRankControls> = Result.failure(IllegalStateException("Feed controls unavailable."))
    suspend fun readUpdateDraft():Result<app.pulse.protocol.UpdateDraftWindow> = Result.failure(IllegalStateException("Draft unavailable."))
    suspend fun clearReviewedUpdateDraft(expected:Long):Result<Unit> = Result.failure(IllegalStateException("Draft clearance unavailable."))
    suspend fun writeUpdateDraft(expected:Long,data:app.pulse.protocol.UpdateDraftData):Result<app.pulse.protocol.UpdateDraftWindow> = Result.failure(IllegalStateException("Draft unavailable."))
    suspend fun uploadUpdateAttachment(bytes:ByteArray,mime:String,key:String):Result<String> = Result.failure(IllegalStateException("Upload unavailable."))
    suspend fun publishTextUpdate(clientId: String, body: String, audience: String, target: app.pulse.protocol.UpdateTarget = app.pulse.protocol.UpdateTarget(),
        media:List<app.pulse.protocol.UpdateAttachmentInput> = emptyList(), draft:app.pulse.protocol.UpdateDraftSettings=app.pulse.protocol.UpdateDraftSettings()): Result<String> =
        Result.failure(IllegalStateException("Updates is unavailable."))

    fun boundNativeCommunities(): PulseRepository? = null
    suspend fun nativeCommunityIndex(after: String): Result<app.pulse.protocol.NativeCommunityIndex> =
        Result.failure(IllegalStateException("Communities unavailable."))
    suspend fun nativeReviewCommunity(id: String): Result<app.pulse.protocol.NativeCommunityReview> =
        Result.failure(IllegalStateException("Community unavailable."))
    suspend fun nativeCreateCommunity(name: String, premium: Boolean, operation: String): Result<app.pulse.protocol.NativeCommunity> =
        Result.failure(IllegalStateException("Community creation unavailable."))
    suspend fun nativeCommunityAction(id: String, action: String, revision: Long, peer: String, operation: String): Result<Unit> =
        Result.failure(IllegalStateException("Community action unavailable."))
    suspend fun nativeCommunityRoster(id: String): Result<app.pulse.protocol.NativeCommunityRoster> =
        Result.failure(IllegalStateException("Community roster unavailable."))
    suspend fun nativeCommunityCandidates(id: String, query: String, after: String): Result<app.pulse.protocol.NativeCommunityInvitePage> =
        Result.failure(IllegalStateException("Community invitations unavailable."))
    suspend fun nativeCommunityMessages(id: String, before: String): Result<app.pulse.protocol.NativeCommunityMessages> =
        Result.failure(IllegalStateException("Community messages unavailable."))
    suspend fun joinNativeLegacyLounge(id: String, nonce: String): Result<Unit> =
        Result.failure(IllegalStateException("Legacy Lounge unavailable."))
    suspend fun reportNativeCommunityMessage(id: String, message: String, reason: String): Result<Unit> =
        Result.failure(IllegalStateException("Community reporting unavailable."))
    suspend fun nativeCommunityReviewQueue(id: String): Result<app.pulse.protocol.NativeCommunityReviewQueue> =
        Result.failure(IllegalStateException("Community reviews unavailable."))
    suspend fun decideNativeCommunityReport(id: String, message: String, decision: String, revision: Long): Result<Unit> =
        Result.failure(IllegalStateException("Community reviews unavailable."))
    suspend fun nativeCommunityMentions(id: String, before: String): Result<app.pulse.protocol.NativeCommunityMentions> =
        Result.failure(IllegalStateException("Community mentions unavailable."))
    suspend fun nativeCommunitySend(id: String, body: String, operation: String): Result<app.pulse.protocol.NativeCommunityMessage> =
        Result.failure(IllegalStateException("Community message unavailable."))

    /** Pin owner membership, quota, analytics and profile verification to the same signed-in server. */
    fun boundMembership(): PulseRepository? = null
    fun boundMembershipGateway(): String? = null
    suspend fun nativePlayStoreCatalog(application: String, forRestore: Boolean = false): Result<app.pulse.protocol.NativePlayStoreCatalog> =
        Result.failure(IllegalStateException("Google Play membership unavailable."))
    suspend fun claimNativePlaySubscription(reference: String, nonce: String): Result<app.pulse.protocol.NativePlayStoreClaim> =
        Result.failure(IllegalStateException("Google Play membership unavailable."))

    /** Pin discovery settings, browse results and boost consent to one signed-in server. */
    fun boundExplore(): PulseRepository? = null

    /** Observed rows must retain the account that produced them, including across router switches. */
    fun observeAccountRepository(): Flow<PulseRepository> = kotlinx.coroutines.flow.flowOf(boundToCurrentAccount())

    val viewerId: String?

    fun observeConversations(query: String = ""): Flow<List<Conversation>>
    fun observeMessages(conversationId: String): Flow<List<Message>>
    suspend fun anuxeveRoomPresence(room:String):Result<app.pulse.protocol.AnuxeveRoomPresence> =
        Result.failure(IllegalStateException("Presence unavailable"))
    fun observePresence(): Flow<Set<String>>
    fun events(): Flow<PulseEvent>
    fun roomMotionReceipts():Flow<app.pulse.domain.model.RoomMotionReceipt> = kotlinx.coroutines.flow.emptyFlow()

    /** Live relay connection truth - false = the offline banner tells the truth. */
    fun observeConnected(): Flow<Boolean>
    fun observeRoomRelayConnected(): Flow<Boolean> = observeConnected()
    fun canGenerateLiveRoomCaptions(): Boolean = true

    /** Call readiness includes authenticated signaling and usable relay credentials. */
    fun observeCallConnected(): Flow<Boolean> = observeConnected()
    fun observeGroupCallConnected(): Flow<Boolean> = observeConnected()
    /** Ephemeral account-owned ICE configuration; null preserves legacy manifest behavior. */
    fun callIceServersJson(): String? = null
    fun requiresGroupCallRelay(): Boolean = false

    // Wave 8 - session tokens + user preferences

    /**
     * Live user preferences (server blob merged over the canonical defaults,
     * kept in the local DataStore store; server value wins on fetch, toggles
     * apply locally FIRST). Tolerant decode - unknown/missing fields never
     * break the flow.
     */
    val pulsePrefs: Flow<app.pulse.protocol.WirePulsePrefs>

    /**
     * Optimistic prefs update: the local store applies the patch FIRST
     * (instant UI), then PATCH /api/settings runs. A failed PATCH keeps the
     * local change (honest offline parity with the web store) and returns a
     * failure so the surface can hint at it.
     */
    suspend fun updatePulsePrefs(patch: app.pulse.protocol.WirePulsePrefs): Result<Unit>
    fun observePendingSettings(): Flow<Boolean> = kotlinx.coroutines.flow.flowOf(false)
    fun boundGroupPhoto(): PulseRepository? = null
    suspend fun saveReviewedGroupPhoto(room: String, expected: String?, jpeg: String): Result<Unit> =
        Result.failure(IllegalStateException("Group photo editing unavailable"))
    suspend fun readGroupPhoto(room: String, path: String): Result<ByteArray> =
        Result.failure(IllegalStateException("Group photo unavailable"))
    suspend fun confirmGroupPhoto(room: String, path: String): Result<Unit> =
        Result.failure(IllegalStateException("Group photo unavailable"))
    fun boundProfileCover(): PulseRepository? = null

    fun boundProfileAvatar(): PulseRepository? = null

    suspend fun readProfileAvatar(subject: String?, path: String): Result<ByteArray> =
        Result.failure(IllegalStateException("Profile avatar unavailable."))
    suspend fun readProfileCover(subject: String, path: String): Result<ByteArray> =
        Result.failure(IllegalStateException("Profile cover unavailable"))
    fun boundPrivateAccount(): PulseRepository? = null
    fun observePrivateAccountIntent(): Flow<PrivateAccountIntent> = kotlinx.coroutines.flow.flowOf(PrivateAccountIntent())
    suspend fun readPrivateAccount(atLeastRevision: Long? = null): Result<Boolean> = Result.failure(IllegalStateException("Private account status unavailable"))
    fun observePendingWhisperlineSetting(): Flow<Boolean> = kotlinx.coroutines.flow.flowOf(false)
    suspend fun retryPendingSettings(): Result<Unit> = Result.failure(IllegalStateException("Settings retry is unavailable"))

    /**
     * POST /api/users/login { name } - reclaim an existing identity and
     * ROTATE the session token (the old credential goes invalid). The
     * returned user mirrors the lookup path; the token persists in the
     * secure store before Result.success surfaces.
     */
    suspend fun login(name: String): Result<User>
    suspend fun anuxeveAuthMode(): Result<Boolean> = Result.failure(UnsupportedOperationException("Account service unavailable"))
    suspend fun anuxeveAuthStart(action:String,fields:Map<String,String>,expectedOrigin:String?=null): Result<app.pulse.protocol.AnuxeveChallengeDto> = Result.failure(UnsupportedOperationException("Account service unavailable"))
    data class ProtectedSignupResult(val user:User,val avatarSaved:Boolean)
    suspend fun anuxeveSignupWithAvatar(fields:Map<String,String>,avatarDataUrl:String?,expectedOrigin:String,expectedColor:String):Result<ProtectedSignupResult> =
        Result.failure(UnsupportedOperationException("Signup photo is unavailable"))
    suspend fun anuxeveAuthEnter(action:String,fields:Map<String,String>): Result<User> = Result.failure(UnsupportedOperationException("Account service unavailable"))
    suspend fun anuxeveResetStart(email:String,expectedOrigin:String):Result<app.pulse.protocol.AnuxeveChallengeDto> =
        Result.failure(UnsupportedOperationException("Password recovery unavailable"))
    suspend fun anuxeveAuthReset(fields:Map<String,String>,expectedOrigin:String): Result<Unit> = Result.failure(UnsupportedOperationException("Account service unavailable"))

    /**
     * Identity forget/switch - the stored session credential must not
     * outlive the identity it belongs to. Clears the encrypted token store;
     * requests after this ride header-less (optional-verify window).
     */
    suspend fun clearSessionToken()

    /** Data & Storage manager - drop ONE held outbox row (+ its temp bubble). */
    suspend fun discardOutboxEntry(clientId: String)

    /** Compare the manager's displayed operation state; never discard a newly retried send. */
    suspend fun discardOutboxEntryIfUnchanged(entry: OutboxEntry): Boolean = false

    /** Explicit retry of this owner's rejected intent; preserves its original ID/envelope. */
    suspend fun retryOutboxEntry(clientId: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Outbox retry is unavailable"))

    /** Retry only the exact failed envelope the manager displayed. */
    suspend fun retryOutboxEntryIfUnchanged(entry: OutboxEntry): Result<Unit> =
        Result.failure(UnsupportedOperationException("Reviewed outbox retry is unavailable"))

    /** Data & Storage manager - drop this owner's held outbox rows. */
    suspend fun clearOutbox()

    /** Data & Storage manager - drop every composer draft at once. */
    suspend fun clearAllDrafts()

    /** Thread replies for one root (replies asc) - the ThreadScreen rehydration flow. */
    fun observeThreadMessages(rootId: String): Flow<List<Message>>

    /** Live per-conversation drafts (chats-list "Draft:" preview merge - local wins). */
    // Includes empty tombstones: inbox merges must override stale server text;
    // draft-manager lists/counts must filter blank values.
    fun observeDrafts(): Flow<Map<String, String>>

    /** Pull the latest lists from the gateway into the local cache. */
    suspend fun refreshConversations(): Result<Unit>
    suspend fun refreshMessages(conversationId: String, limit: Int = 200): Result<Unit>

    /**
     * Topic-filtered refresh (Wave 2): fetches only the messages filed under
     * `topicId` (wire `&topicId=`) and upserts them. The unfiltered overload
     * above stays the General/whole-room path.
     */
    suspend fun refreshMessages(conversationId: String, topicId: String?): Result<Unit>

    suspend fun users(query: String = ""): Result<List<User>>
    suspend fun createIdentity(name: String, color: String?, username: String? = null): Result<User>
    /** Live @handle availability for the onboarding picker (web check-username). */
    suspend fun checkHandle(handle: String): Result<HandleCheck>
    /** Case-insensitive name lookup (onboarding "that's me - log in"); null when free. */
    suspend fun lookupUserByName(name: String): Result<User?>
    fun boundProfilePresentation(): PulseRepository? = null
    suspend fun profileRooms(peer:String):Result<List<Conversation>> =
        Result.failure(UnsupportedOperationException("Shared rooms unavailable"))
    suspend fun confirmProfileRoom(peer:String,room:String,group:Boolean):Result<Conversation> =
        Result.failure(UnsupportedOperationException("Shared room unavailable"))
    suspend fun openProfileDm(peer:String,owns:()->Boolean):Result<Conversation> =
        Result.failure(UnsupportedOperationException("Direct chat unavailable"))
    suspend fun createDm(otherUserId: String): Result<Conversation>
    suspend fun createGroup(name: String, memberIds: List<String>): Result<Conversation>

    suspend fun me(): User?
    suspend fun sendMessage(
        conversationId: String,
        body: String,
        replyToId: String? = null,
        /** Thread reply: the THREAD ROOT id - never conflated with replyToId (spec §1.1). */
        parentId: String? = null,
        /** Wave 2 topic filing - dropped on thread replies (spec §1 row 10). */
        topicId: String? = null,
        draftToken: app.pulse.domain.model.ComposerDraftToken? = null,
    ): Result<SendReceipt>
    /** No fallback to an unbound send when a repository cannot validate the owner. */
    suspend fun sendNotificationReply(conversationId: String, body: String,
        owner: app.pulse.domain.sync.NotificationReplyOwner): Result<SendReceipt> =
        Result.failure(IllegalStateException("Open the original account to reply"))
    /** Retain a scoped reply for explicit review, never as a pending send. */
    suspend fun holdNotificationReply(conversationId: String, body: String,
        owner: app.pulse.domain.sync.NotificationReplyOwner, reason: String): Result<Unit> =
        Result.failure(IllegalStateException("Open the original account to reply"))
    suspend fun markRead(conversationId: String): Result<Unit>
    /** Bind a notification proof to the account that may open or retract the alert. */
    fun boundMessageNotificationProofs(): PulseRepository? = this

    suspend fun notificationMessagesUnread(targets: List<app.pulse.domain.sync.MessageNotificationTarget>): Result<List<Boolean>> {
        val proofs = ArrayList<Boolean>(targets.size)
        for (target in targets) {
            val proof = notificationMessageUnread(target.conversationId, target.messageId)
            proofs.add(proof.getOrElse { return Result.failure(it) })
        }
        return Result.success(proofs)
    }

    /** Displayed server message boundary; never acknowledge unseen arrivals. */
    suspend fun notificationMessageUnread(conversationId: String, messageId: String): Result<Boolean> =
        Result.failure(UnsupportedOperationException("Notification state is unavailable"))

    suspend fun readScopeState(conversationId: String, threadId: String? = null, topicId: String? = null): Result<app.pulse.domain.model.ReadScopeState> =
        Result.failure(UnsupportedOperationException("Read scope is unavailable"))
    suspend fun readStateSnapshot(conversationId: String, threadId: String? = null, topicId: String? = null): Result<Int> =
        Result.failure(UnsupportedOperationException("Read state is unavailable"))
    /** LOCAL-only snapshot. VisibleReadIntent shields capture + persistence from UI cancellation. */
    fun observePendingReads(): Flow<Boolean> = kotlinx.coroutines.flow.flowOf(false)
    /** Canonical single-row Seen repair; false means definitive loss of access, never unread. */
    suspend fun refreshMessageReadState(conversationId: String, messageId: String): Result<Boolean> =
        Result.failure(UnsupportedOperationException("Message read state is unavailable"))
    suspend fun refreshMessageReceiptSnapshot(conversationId: String, messageId: String): Result<app.pulse.domain.sync.MessageReceiptSnapshot> =
        Result.failure(UnsupportedOperationException("Message read proof is unavailable"))
    /** Replayed per-room invalidation after HTTP settlement, independent of socket delivery. */
    fun observeReadStateRevision(conversationId: String): Flow<Long> = kotlinx.coroutines.flow.flowOf(0L)
    /** Push hints request canonical scoped reads; they never carry accepted counts. */
    fun invalidateReadProjections(conversationId: String) {}
    suspend fun flushReadReceipts(): Result<Int> = Result.success(0)
    /** Queue metadata repair without waiting or supplying authority to an older observation. */
    fun requestReadMembershipRefresh(conversationId: String) {}
    suspend fun captureReadIntent(conversationId: String): Result<String> = Result.failure(UnsupportedOperationException("Read intent is unavailable"))
    /** Persist locally and schedule independent replay; success does not imply server delivery. */
    suspend fun markReadThrough(conversationId: String, messageId: String, readIntent: String? = null): Result<Unit> =
        Result.failure(UnsupportedOperationException("Visible read is unavailable"))
    suspend fun setTyping(conversationId: String, userName: String, typing: Boolean)
    suspend fun react(messageId: String, emoji: String, present: Boolean): Result<Unit>
    suspend fun togglePin(conversationId: String, pinned: Boolean): Result<Unit>
    suspend fun setMuted(conversationId: String, muted: Boolean): Result<Unit>
    suspend fun archive(conversationId: String, archived: Boolean): Result<Unit>
    suspend fun block(userId: String): Result<Unit>
    suspend fun unblock(userId: String): Result<Unit>
    suspend fun unblockReviewed(userId: String, blockedAt: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Reviewed unblock unavailable."))
    suspend fun report(userId: String, reason: String, details: String?): Result<Unit>

    // N10 home-page era (HOMEPAGE-SPEC §8/§14)

    /** PATCH /mark-unread {userId, on} - Telegram mark-as-unread dot. */
    suspend fun markUnread(conversationId: String, on: Boolean): Result<Unit>

    /** PATCH /mute {userId, until} - until: "8h" | "1w" | "always" | null. */
    suspend fun setMutedUntil(conversationId: String, until: String?): Result<Unit>

    /** POST /api/conversations/self {userId} - the viewer's Note to Self chat. */
    suspend fun createSelfChat(): Result<Conversation>

    /** GET /api/stories?requesterId= - full story groups (D2 expiry-filtered client-side; v8 cache offline). */
    /** Updates explicitly requests a live feed; an offline rail snapshot is not a successful refresh. */
    suspend fun liveUpdatesStories(): Result<List<StoryGroup>> = Result.failure(IllegalStateException("Live stories unavailable."))
    suspend fun stories(): Result<List<StoryGroup>>

    /** POST /api/stories {requesterId, caption?, background?, imagePath?} → 201 fresh story (viewCount 0). */
    suspend fun createStory(caption: String, background: String?, imagePath: String?): Result<StoryItem>
    suspend fun supportsVideoStories(): Boolean = false
    suspend fun uploadStoryVideo(bytes: ByteArray, clientId: String): Result<String> =
        Result.failure(UnsupportedOperationException("Video stories are unavailable."))
    suspend fun createVideoStory(caption: String, videoPath: String): Result<StoryItem> =
        Result.failure(UnsupportedOperationException("Video stories are unavailable."))
    /** A verified zero means the signed viewer currently cannot present that exact story. */
    data class SignedStoryPresentation(val validForMs: Int, val receiptPolicy: String?)
    suspend fun storyPresentationLease(storyId: String, authorId: String): Result<SignedStoryPresentation> =
        Result.failure(UnsupportedOperationException("Story access could not be confirmed"))

    suspend fun downloadStoryPhoto(storyId: String, imagePath: String): Result<ByteArray> =
        Result.failure(UnsupportedOperationException("Story photo unavailable"))

    suspend fun downloadStoryVideo(storyId: String, videoPath: String): Result<String> =
        Result.failure(UnsupportedOperationException("Video stories are unavailable."))
    suspend fun createStoryWithMusic(caption: String, background: String?, imagePath: String?, music: String): Result<StoryItem> =
        if (music == "none") createStory(caption, background, imagePath) else Result.failure(UnsupportedOperationException("Soundtrack publication unavailable"))
    suspend fun createVideoStoryWithStyle(caption: String, videoPath: String, music: String, sticker: String, filter: String = "original"): Result<StoryItem> =
        if (music == "none" && sticker == "none" && filter == "original") createVideoStory(caption, videoPath)
        else Result.failure(IllegalStateException("Video story customization is unavailable."))

    /** POST /api/stories/{id}/view {requesterId} → fresh viewCount (idempotent; owner short-circuits). */
    suspend fun markStoryViewed(storyId: String): Result<Int>
    /** The durable mark must carry the expiry of the exact displayed Story. */
    suspend fun markDisplayedStoryViewed(storyId: String, expiresAtEpochMs: Long, receiptPolicy: String): Result<Int> =
        Result.failure(UnsupportedOperationException("The displayed Story was not confirmed."))

    /** GET /api/stories/{id}/view?requesterId= - owner-only viewers list, oldest first (403 otherwise). */
    suspend fun storyViewers(storyId: String): Result<List<StoryViewer>>
    data class SignedStoryViewers(val page: app.pulse.domain.model.FeedPage<StoryViewer>, val validForMs: Int)
    suspend fun signedStoryViewers(storyId: String, cursor: String? = null): Result<SignedStoryViewers> =
        Result.failure(UnsupportedOperationException("Viewers could not be confirmed."))
    suspend fun storyViewerWindow(storyId: String, cursor: String? = null): Result<app.pulse.domain.model.FeedPage<StoryViewer>> =
        if (cursor == null) storyViewers(storyId).map { app.pulse.domain.model.FeedPage(it.take(100), null, false) }
        else Result.failure(UnsupportedOperationException("Viewer pagination unavailable."))

    suspend fun storyPublicationAudience(): Result<app.pulse.protocol.StoryAudienceReview?> = Result.success(null)
    suspend fun publishStoryWithAudience(caption: String, background: String?, imagePath: String?, music: String,
        videoPath: String?, videoSticker: String, videoFilter: String,
        audience: app.pulse.protocol.StoryAudienceReview): Result<StoryItem> =
        Result.failure(UnsupportedOperationException("Reviewed story publication is unavailable."))

    /** DELETE /api/stories/{id}?requesterId= - owner-only removal ({ok:true} / 403 / 404). */
    suspend fun deleteStory(storyId: String): Result<Unit>

    /** GET /api/folders?userId= - failure degrades to All-only rail. */
    fun boundFolders(): PulseRepository? = null
    suspend fun updateReviewedFolder(folder: FolderSummary, name: String?, emoji: String?, position: Int?): Result<Unit> =
        Result.failure(UnsupportedOperationException("Reviewed folder editing is unavailable."))
    suspend fun deleteReviewedFolder(folder: FolderSummary): Result<Unit> =
        Result.failure(UnsupportedOperationException("Reviewed folder deletion is unavailable."))
    suspend fun saveReviewedFolderMembership(folder: FolderSummary, conversationIds: List<String>): Result<Unit> =
        Result.failure(UnsupportedOperationException("Reviewed folder membership is unavailable."))
    suspend fun folders(): Result<List<FolderSummary>>

    /** GET /api/mentions?userId= - failure yields an honest 0 count. */
    suspend fun mentions(): Result<List<MentionItem>>

    /** GET /api/search?userId=&q= - server message search (≥2 chars, caller debounces). */
    suspend fun searchMessages(query: String): Result<List<MessageHit>>
    fun observeMessageSearch(query: String): Flow<Result<List<MessageHit>>> = kotlinx.coroutines.flow.flow {
        emit(searchMessages(query))
    }

    suspend fun searchMessagePage(query: String, cursor: String?): Result<app.pulse.domain.model.FeedPage<MessageHit>> =
        searchMessages(query).map { app.pulse.domain.model.FeedPage(it, null, false) }
    fun observeSearchPage(query: String, cursor: String?): Flow<Result<app.pulse.domain.model.FeedPage<MessageHit>>> =
        kotlinx.coroutines.flow.flow { emit(searchMessagePage(query, cursor)) }
    fun observeMentionBadge(): Flow<Int?> = kotlinx.coroutines.flow.flow { emit(mentions().getOrNull()?.size) }
    fun boundMentions(): PulseRepository? = null
    suspend fun verifyMention(room: String, message: String): Result<Boolean> =
        Result.failure(UnsupportedOperationException("Could not confirm this mention."))
    suspend fun mentionsPage(cursor: String?): Result<app.pulse.domain.model.FeedPage<MentionItem>> =
        mentions().map { app.pulse.domain.model.FeedPage(it, null, false) }

    /** Full paginated-ish history for export/clear (single bounded fetch). */
    suspend fun fullHistory(conversationId: String): Result<List<Message>>

    /** DELETE /api/messages/{id} {requesterId} - sender-gated soft delete. */
    suspend fun deleteMessage(messageId: String): Result<Unit>

    /** An older service can confirm the deletion without authorizing a fresh animation. */
    suspend fun deleteMessageForPresentation(messageId:String,roomId:String,topicId:String?):Result<Boolean> =
        deleteMessage(messageId).map { false }

    /** Export the room transcript to a .txt file in app cache - returns the file name. */
    fun boundChatExports(): PulseRepository? = this
    suspend fun exportChat(conversationId: String): Result<String>

    /** Soft-delete MY OWN non-deleted messages sequentially - returns the cleared count. */
    suspend fun clearMyMessages(conversationId: String): Result<Int>
    suspend fun clearMyMessagesWithOutcome(conversationId:String):Result<ClearOwnMessagesOutcome> =
        clearMyMessages(conversationId).map{ClearOwnMessagesOutcome(confirmed=it)}

    /** Original named room, gateway and credential for picker, journal and Send. */
    fun boundRoomAttachments(conversationId: String): PulseRepository? = null

    /** Focused quote reads retain the original room, account and credential. */
    fun boundRoomQuotes(conversationId: String): PulseRepository? = null
    suspend fun focusedRoomQuote(conversationId: String, messageId: String): app.pulse.domain.sync.MessageWindow =
        throw UnsupportedOperationException("Quote navigation is unavailable.")
    fun observeRoomSearchPage(conversationId: String, topicId: String?, query: String, cursor: String?):
        Flow<Result<app.pulse.domain.model.FeedPage<MessageHit>>> =
        kotlinx.coroutines.flow.flowOf(Result.failure(UnsupportedOperationException("Room search is unavailable.")))

    /** Pin confirmation binds the original signed room and explicit device consent. */
    fun boundRoomPin(conversationId: String): PulseRepository? = null
    suspend fun queueReviewedRoomPin(conversationId: String, operationId: String, latitude: Double, longitude: Double,
        label: String, topicId: String?, replyToId: String?, isPresented: () -> Boolean): Result<Message> =
        Result.failure(UnsupportedOperationException("Location sharing is unavailable."))
    fun observeRoomAttachmentSelection(conversationId: String): Flow<String?> = kotlinx.coroutines.flow.flowOf(null)

    /** Ephemeral session fence, not a credential; preparation must capture it before suspending. */
    fun attachmentSessionKey(): String? = null
    suspend fun saveAttachmentDraft(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Attachment storage unavailable"))
    suspend fun loadAttachmentDraft(conversationId: String, sessionKey: String): Result<app.pulse.domain.model.AttachmentDraft?> = Result.success(null)
    suspend fun editAttachmentDraft(conversationId: String, selectionId: String, caption: String, viewOnce: Boolean, revision: Long, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Attachment storage unavailable"))
    suspend fun discardAttachmentDraft(conversationId: String, selectionId: String, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Attachment storage unavailable"))
    suspend fun queueAttachmentDraft(conversationId: String, selectionId: String, caption: String, viewOnce: Boolean, topicId: String?, sessionKey: String, reviewedRevision: Long? = null): Result<Message> =
        Result.failure(UnsupportedOperationException("Attachment storage unavailable"))

    /** Freeze the signed account, origin and credential before launching a thread attachment picker. */
    fun boundThreadAttachments(): PulseRepository? = null

    suspend fun stageReviewedThreadAttachment(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Thread attachment storage unavailable"))

    suspend fun loadReviewedThreadAttachment(roomId: String, rootId: String, sessionKey: String): Result<app.pulse.domain.model.AttachmentDraft?> =
        Result.failure(UnsupportedOperationException("Thread attachment storage unavailable"))

    suspend fun editReviewedThreadAttachment(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Thread attachment storage unavailable"))

    suspend fun discardReviewedThreadAttachment(roomId: String, rootId: String, selectionId: String, revision: Long, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Thread attachment storage unavailable"))

    /** Queue a frozen prepared attachment without replacing a separate room composer draft. */
    suspend fun queuePreparedAttachment(draft: app.pulse.domain.model.AttachmentDraft, sessionKey: String): Result<Message> =
        Result.failure(UnsupportedOperationException("Prepared attachment storage unavailable"))

    /** External share: journal raw image bytes without overwriting a room's unsent attachment draft. */
    suspend fun queueSharedImage(conversationId: String, clientId: String, dataUrl: String, sessionKey: String): Result<Message> =
        Result.failure(UnsupportedOperationException("Shared image storage unavailable"))

    /** External share: journal a prepared document (pdf/txt/csv/zip) through the same durable outbox. */
    suspend fun queueSharedDocument(conversationId: String, clientId: String, dataUrl: String, fileName: String, fileSize: Long, sessionKey: String): Result<Message> =
        Result.failure(UnsupportedOperationException("Shared document storage unavailable"))

    // R42 - durable recording journal (interrupted-recording reconstruction)

    /** Journal a take BEFORE the recorder starts; survives abrupt process death. */
    suspend fun recordingJournalStart(id: String, conversationId: String, file: java.io.File, sessionKey: String,
        route: app.pulse.domain.model.RoomRecordingRoute? = null): Result<Unit> =
        Result.failure(UnsupportedOperationException("Recording journal unavailable"))
    /** Mark a gracefully stopped take (recoverable in full). */
    suspend fun recordingJournalStopped(id: String, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Recording journal unavailable"))
    /** The user's discard receipt: a later sweep completes it, never resurrects the take. */
    suspend fun recordingJournalCancelled(id: String, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Recording journal unavailable"))
    /** The take was durably staged elsewhere; retire its journal row. */
    suspend fun recordingJournalConsumed(id: String, sessionKey: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Recording journal unavailable"))

    // offline outbox + drafts (Wave 0 - web pulse-outbox/pulse-drafts parity)

    /** Persist an outgoing message for later delivery (FIFO, capped at 50). */
    suspend fun enqueueOutbox(entry: OutboxEntry): Result<Unit>

    /** Live outbox rows (oldest first) - pending-bubble state + worker triggering. */
    fun observeOutbox(): Flow<List<OutboxEntry>>

    /** Reserve no work: snapshot the current composer revision before launching Send. */
    fun captureDraftToken(conversationId: String): app.pulse.domain.model.ComposerDraftToken? = null

    /** Scope for this room's locally persisted interactive draft. Connected
     * implementations keep the existing signed owner/epoch/gateway requirement.
     * A network-disabled test account may bind only its own draft store here;
     * this capability never grants push enrollment or messaging authority. */
    fun composerTreatmentScope(room: String): app.pulse.domain.push.PushRegistrationScope? = pushRegistrationScope()

    suspend fun savedComposerTreatment(scope: app.pulse.domain.push.PushRegistrationScope,
        room: String): Result<app.pulse.domain.model.ComposerTreatment?> =
        Result.failure(UnsupportedOperationException("Composer treatment recovery unavailable"))

    /** Compare against the exact review; a different window may have changed the choice. */
    suspend fun changeComposerTreatment(scope: app.pulse.domain.push.PushRegistrationScope, room: String,
        expected: app.pulse.domain.model.ComposerTreatment?,
        replacement: app.pulse.domain.model.ComposerTreatment?,
    ): Result<Unit> = Result.failure(UnsupportedOperationException("Composer treatment recovery unavailable"))

    /** FIFO snapshot (≤50 oldest) the drain policy walks. */
    suspend fun outboxPending(): List<OutboxEntry>

    /** Exclude held rooms BEFORE applying the batch limit; otherwise a long queue starves peers. */
    suspend fun outboxReady(excludingRooms: Set<String>): List<OutboxEntry> =
        outboxPending().filter { it.conversationId !in excludingRooms }

    /** Includes held rooms, excludes rejected/foreign intents. */
    suspend fun pendingOutboxCount(): Int = outboxPending().size

    /** ONE delivery attempt for an outbox entry - never mutates outbox state itself. */
    suspend fun attemptOutboxSend(entry: OutboxEntry): Result<Message>

    /** Delivery success: swap the temp `local_<clientId>` row for the real message + drop the outbox row. */
    suspend fun resolveOutboxDelivery(entry: OutboxEntry, real: Message)

    /** Definitive rejection: retain failed intent, hide pending echo, emit scoped notice. */
    suspend fun dropOutboxEntry(clientId: String, reason: String)

    /** Retryable failure: attempts++ on the held entry. */
    suspend fun bumpOutboxAttempts(clientId: String)

    /** Full drain with the standard policy - every flush trigger funnels here. */
    suspend fun flushOutbox(): FlushReport

    /** Device-local thread composer; never overwrites or mirrors the main-room draft. */
    fun stageThreadDraft(conversationId: String, rootId: String, text: String): app.pulse.domain.model.ComposerDraftToken? = null
    suspend fun loadThreadDraft(conversationId: String, rootId: String): String? = null
    fun observeThreadDraft(conversationId: String, rootId: String): Flow<app.pulse.domain.model.ThreadDraftSnapshot> =
        kotlinx.coroutines.flow.flowOf(app.pulse.domain.model.ThreadDraftSnapshot(null, -1))
    fun captureThreadDraftToken(conversationId: String, rootId: String): app.pulse.domain.model.ComposerDraftToken? = null

    /** Journal locally without waiting for a server debounce or a composable lifetime. */
    fun stageDraft(conversationId: String, text: String) {}
    /** Persist the composer draft (≤2000 chars; blank clears) and mirror remotely. */
    suspend fun saveDraft(conversationId: String, text: String)
    /** Debounced mirror of an already-staged revision; must not reserve a new edit. */
    suspend fun saveStagedDraft(conversationId: String, text: String, token: app.pulse.domain.model.ComposerDraftToken) {}

    /** Open a manager review only for the exact text the owner just selected. */
    suspend fun captureDraftReview(storageKey: String, displayedText: String): app.pulse.domain.model.ComposerDraftToken? = null

    /** Manager deletion may consume only the displayed text and captured revision. */
    suspend fun clearDraftIfUnchanged(token: app.pulse.domain.model.ComposerDraftToken, text: String): Boolean = false

    /** Drop the local composer draft (send delivered / composer cleared). */
    suspend fun clearDraft(conversationId: String)

    /** Live draft text for the composer restore (null when none). */
    fun observeDraft(conversationId: String): Flow<String?>

    /** Text plus its read revision; a late restoration must not consume a newer writer. */
    fun observeDraftSnapshot(conversationId: String): Flow<app.pulse.domain.model.ThreadDraftSnapshot> =
        kotlinx.coroutines.flow.flowOf(app.pulse.domain.model.ThreadDraftSnapshot(null, -1))

    // Wave 1 messaging surface (spec WAVE1 §1.1 - all routes exist on the wire)

    /** PATCH /api/messages/{id} {userId, content} - sender-only edit → fresh row (editedAt set). */
    /** Unsubmitted edits stay local; Save separately makes an immutable command dispatchable. */
    fun stageEditDraft(message: Message, text: String) {}
    suspend fun recoveredEditDraft(messageId: String): String? = null
    suspend fun flushComposerIntents(): Result<Int> = Result.success(0)
    suspend fun refreshComposerDraft(conversationId: String, rootId: String? = null): Result<String?> = Result.success(null)
    fun observePendingComposer(): Flow<Boolean> = kotlinx.coroutines.flow.flowOf(false)
    suspend fun composerRecoveryPage(after: String? = null): Result<app.pulse.domain.model.ComposerRecoveryPage> = Result.success(app.pulse.domain.model.ComposerRecoveryPage(emptyList()))
    suspend fun recoverComposer(entry: app.pulse.domain.model.ComposerRecoveryEntry, action: String): Result<Unit> = Result.failure(UnsupportedOperationException("Recovery is unavailable"))

    suspend fun editMessage(messageId: String, content: String): Result<Message>

    /** POST /api/messages/{id}/pin-state {userId, pinned:true} - replay-safe addition, never a toggle. */
    suspend fun pinMessage(messageId: String): Result<Message>

    /** Durable pending/conflict status; a local bookmark is not a cloud receipt. */
    fun observeSavedSyncStatus(): Flow<String?> = kotlinx.coroutines.flow.flowOf(null)
    fun observePendingSaved(): Flow<Boolean> = kotlinx.coroutines.flow.flowOf(false)
    suspend fun flushSavedIntents(): Result<Int> = Result.success(0)
    suspend fun refreshSavedStates(ids: List<String>): Result<Unit> = Result.success(Unit)
    /** Journal explicit desire and local marker atomically; ordered replay owns cloud confirmation. */
    suspend fun setMessageSaved(messageId: String, saved: Boolean): Result<Boolean>

    /** GET /api/conversations/{id}/pinned?userId= - pinned rows, pinnedAt asc (also upserts Room). */
    suspend fun pinnedMessages(conversationId: String): List<Message>
    suspend fun unpinMessage(messageId: String): Result<Unit> = Result.failure(UnsupportedOperationException("Explicit unpin unavailable"))
    suspend fun unpinReviewedMessage(message: Message): Result<Unit> =
        Result.failure(UnsupportedOperationException("Reviewed unpin unavailable"))

    /** Own rejected intents remain recoverable even when this thread is unavailable. */
    fun observeFailedThreadReplies(conversationId: String, rootId: String): Flow<List<OutboxEntry>> = kotlinx.coroutines.flow.flowOf(emptyList())
    suspend fun retryThreadReply(conversationId: String, rootId: String, clientId: String): Result<Unit> = Result.failure(UnsupportedOperationException("Thread recovery unavailable"))
    suspend fun discardFailedThreadReply(conversationId: String, rootId: String, clientId: String): Result<Unit> = Result.failure(UnsupportedOperationException("Thread recovery unavailable"))

    /** GET /api/messages/{id}/thread?userId= → (parent, replies asc) - also upserts Room. */
    data class RetainedReply(val id: String, val text: String, val expiresAtMs: Long?, val photo: String? = null,
        val attachmentKind: String? = null)
    data class RetainedAttachment(val bytes: ByteArray, val mime: String, val digest: String)
    suspend fun loadRetainedAttachment(roomId: String, rootId: String, reply: RetainedReply): RetainedAttachment =
        throw UnsupportedOperationException("Attachment unavailable.")
    suspend fun renewRetainedAttachment(roomId: String, rootId: String, reply: RetainedReply, attachment: RetainedAttachment): Long? =
        throw UnsupportedOperationException("Attachment unavailable.")
    data class RetainedPhoto(val bytes: ByteArray, val digest: String, val expiresAtMs: Long?)
    suspend fun readRetainedPhoto(roomId: String, rootId: String, reply: RetainedReply): RetainedPhoto =
        throw UnsupportedOperationException("Photo unavailable.")
    suspend fun confirmRetainedPhoto(roomId: String, rootId: String, reply: RetainedReply, photo: RetainedPhoto): Long? =
        throw UnsupportedOperationException("Photo unavailable.")
    suspend fun readRetainedReplies(roomId: String, rootId: String): List<RetainedReply> =
        throw UnsupportedOperationException("Read-only replies are not available.")
    suspend fun loadThread(rootId: String): Pair<Message, List<Message>>

    /** A bounded thread window; absence outside this window is NOT deletion. */
    suspend fun threadWindow(conversationId: String, rootId: String, anchorId: String? = null,
        before: app.pulse.domain.sync.MessageHistoryCursor? = null,
        after: app.pulse.domain.sync.MessageHistoryCursor? = null,
        center: app.pulse.domain.sync.MessageHistoryCursor? = null): app.pulse.domain.sync.MessageWindow =
        throw UnsupportedOperationException("Thread windows are unavailable")

    fun observeRiverMessages(conversationId: String, selectedIds: List<String> = emptyList()): Flow<List<Message>> = observeMessages(conversationId)
    fun observeThreadReplyCounts(conversationId: String): Flow<Map<String, Int>> =
        observeMessages(conversationId).map { app.pulse.domain.sync.cachedThreadReplyCounts(it) }

    fun observeSignedThreadCounts(conversationId: String, roots: List<String>): Flow<Map<String, Int>> =
        kotlinx.coroutines.flow.flowOf(emptyMap())

    fun observeMessage(conversationId: String, messageId: String): Flow<Message?> = kotlinx.coroutines.flow.flowOf(null)
    fun observeThreadWindow(rootId: String, selectedIds: List<String>?): Flow<List<Message>> = kotlinx.coroutines.flow.flowOf(emptyList())

    /** Exact offline navigation target, never permission revalidation or a complete thread snapshot. */
    suspend fun cachedThreadTarget(roomId: String, rootId: String, targetId: String): Pair<Message, Message>? = null

    /** Explicit refusal survives reopening; transport failures never clear it. */
    fun observeThreadAccessDenied(rootId: String): Flow<Boolean> = kotlinx.coroutines.flow.flowOf(false)

    /**
     * GET /api/conversations/{id}/messages?limit=&before= → (rows asc, hasMore).
     * Older page of the timeline; rows are upserted into Room (pagination merge).
     */
    suspend fun messagesPage(conversationId: String, before: String?, limit: Int = 40): Pair<List<Message>, Boolean>

    /** Stable composite cursor: still works if the cached anchor expires or is purged. */
    suspend fun messagesBefore(conversationId: String, beforeId: String, beforeCreatedAt: String, limit: Int = 40): Pair<List<Message>, Boolean> =
        messagesPage(conversationId, beforeId, limit)


    /** Cursor comes from the raw response, independently of rows retained after live-event reconciliation. */
    /** True only when this room's entire history is known to be locally present.
     * Unknown/connected sources keep their real paging cursor and load action. */
    fun completeLocalRoomHistory(conversationId: String): Boolean = false

    suspend fun historyPage(conversationId: String, before: app.pulse.domain.sync.MessageHistoryCursor?, limit: Int = 40): app.pulse.domain.sync.MessageHistoryPage {
        val (rows, more) = if (before == null) messagesPage(conversationId, null, limit)
            else messagesBefore(conversationId, before.id, before.createdAt, limit)
        return app.pulse.domain.sync.MessageHistoryPage.fromResponse(rows, rows, more)
    }

    /** Topic paging is an independent signed history scope, never a room-wide fallback. */
    fun boundRoomHistory(conversationId: String): PulseRepository? = null
    suspend fun roomTopicHistoryPage(conversationId: String, topicId: String?, before: app.pulse.domain.sync.MessageHistoryCursor?,
        limit: Int): app.pulse.domain.sync.MessageHistoryPage =
        if (topicId == null) historyPage(conversationId, before, limit)
        else throw UnsupportedOperationException("Topic history is unavailable.")

    suspend fun messageWindow(conversationId: String, anchorId: String? = null, threadId: String? = null,
        before: app.pulse.domain.sync.MessageHistoryCursor? = null,
        after: app.pulse.domain.sync.MessageHistoryCursor? = null): app.pulse.domain.sync.MessageWindow =
        throw UnsupportedOperationException("Message-window navigation is unavailable")

    /** GET /api/conversations/{id}/messages?limit=100&q= - in-conversation search (hits upserted). */
    suspend fun searchInConversation(conversationId: String, query: String): List<Message>

    /** POST /api/uploads {dataUrl} → the stored filePath (media send URLs ride it). */
    suspend fun uploadMedia(dataUrl: String): Result<String>
    suspend fun uploadStoryPhoto(dataUrl:String,clientKey:String):Result<String> =
        Result.failure(UnsupportedOperationException("Story photo upload unavailable"))

    /** Forward = re-POST the source's content + media fields into the target conversation. */
    fun boundMessageForward(source: Message): PulseRepository? = null
    suspend fun forwardMessage(targetConversationId: String, source: Message): Result<Message>

    /** PATCH /api/conversations/{id}/draft {userId, draft} - server mirror, fire-and-forget silent fail. */
    suspend fun setServerDraft(conversationId: String, draft: String)

    /** GET /api/conversations/{id}?userId= - detail incl. members (read watermarks); upserts Room. */
    suspend fun conversationDetail(conversationId: String): Result<Conversation>

    /** Keep the proof and all consumer-side navigation/retraction in the same signed session. */
    fun boundNativeCallAlerts(): PulseRepository? = null

    /** Read-only authorization of an exact ringing notification; never joins. */
    suspend fun confirmNativeCallAlert(alert:app.pulse.domain.model.NativeCallAlert):Result<Long> =
        nativeCallAlertState(alert).mapCatching{checkNotNull(it){"Call alert unavailable."}}

    /** Success(null) alone is a scoped authoritative "not ringing" verdict. */
    suspend fun nativeCallAlertState(alert:app.pulse.domain.model.NativeCallAlert):Result<Long?> =
        Result.failure(IllegalStateException("Call alert unavailable."))

    /**
     * Send a MEDIA message (image/file) - online-only, NEVER queued (spec §1.2:
     * media sends that fail surface an error, never an outbox row).
     * `kind` rides the wire whitelist ("file" for documents; null → server
     * default for images where `imagePath` presence is the signal).
     */
    suspend fun sendMediaMessage(
        conversationId: String,
        body: String,
        imagePath: String? = null,
        audioPath: String? = null,
        durationMs: Long? = null,
        filePath: String? = null,
        fileName: String? = null,
        fileSize: Long? = null,
        kind: String? = null,
        viewOnce: Boolean? = null,
        topicId: String? = null,
        clientId: String? = null,
    ): Result<Message>

    /** Private GIF playback uses the original room's account, credential and gateway. */
    fun boundChatPhoto(): PulseRepository? = null
    /** Returns the optional earliest message or parent expiry from the exact photo proof. */
    suspend fun confirmChatPhoto(message: app.pulse.domain.model.Message, length: Int, digest: String): Result<Long?> =
        Result.failure(IllegalStateException("Photo unavailable"))
    suspend fun downloadChatPhoto(message: app.pulse.domain.model.Message, requireUnmetered: Boolean): Result<ByteArray> =
        Result.failure(IllegalStateException("Photo unavailable"))
    fun boundChatGif(): PulseRepository? = null
    suspend fun downloadReviewedChatGif(message: app.pulse.domain.model.Message): Result<ByteArray> =
        Result.failure(IllegalStateException("GIF unavailable"))
    suspend fun confirmReviewedChatGif(message: app.pulse.domain.model.Message, length: Int, digest: String): Result<Long> =
        Result.failure(IllegalStateException("GIF unavailable"))
    /** Scope a private document hand-off to the original signed-in room. */
    fun boundChatDocuments(): PulseRepository? = null
    suspend fun openChatDocument(message: app.pulse.domain.model.Message): Result<ChatDocumentCopy> =
        Result.failure(IllegalStateException("Document unavailable."))
    suspend fun confirmChatDocumentHandoff(message: app.pulse.domain.model.Message, copy: ChatDocumentCopy): Result<Unit> =
        Result.failure(IllegalStateException("Document unavailable."))

    /** Private playback copies never receive a FileProvider hand-off. */
    fun boundChatAudio(): PulseRepository? = null
    suspend fun openChatAudio(message: app.pulse.domain.model.Message): Result<ChatDocumentCopy> =
        Result.failure(IllegalStateException("Voice note unavailable."))
    suspend fun renewChatAudio(message: app.pulse.domain.model.Message, copy: ChatDocumentCopy): Result<Long?> =
        Result.failure(IllegalStateException("Voice note unavailable."))

    /** GET /api/uploads/{file} → bytes saved under cacheDir/downloads. */
    suspend fun downloadMedia(filePath: String): Result<String>

    /** Reply counts for river parent bubbles ("N replies ↳") - one batched Room query. */
    suspend fun threadReplyCounts(rootIds: List<String>): Map<String, Int>

    // REM-A - group governance + scheduling + rich sends

    /**
     * GET /api/conversations/{id}?userId= → the group meta subset (roles, TTL,
     * broadcast, slow mode, screen privacy, invite code) as live server truth.
     * Also upserts the Room conversation cache like [conversationDetail].
     */
    suspend fun groupMeta(conversationId: String): Result<GroupMeta>

    /** PATCH /api/conversations/{id} { name } - group rename (admin-only server-side). */
    suspend fun renameGroup(conversationId: String, name: String): Result<Unit>

    /** PATCH /api/conversations/{id} { broadcast } - toggle announcement mode (admin-only). */
    suspend fun setGroupBroadcast(conversationId: String, broadcast: Boolean): Result<Unit>

    /** PATCH /api/conversations/{id} { screenPrivacy } - any participant may toggle. */
    suspend fun setScreenPrivacy(conversationId: String, on: Boolean): Result<Unit>
    suspend fun setScreenPrivacy(conversationId: String, on: Boolean, reviewed: Boolean): Result<Unit> =
        Result.failure(IllegalStateException("Review the current room screen-security setting."))

    // R2-A - round-2 parity (automations · webhooks · recap · privacy · photo)

    /** PATCH /api/conversations/{id}/screen-privacy { userId, on } - R42 the per-VIEWER veil flag. */
    suspend fun setMyScreenPrivacy(conversationId: String, on: Boolean): Result<Unit>
    fun observePersonalScreenPrivacy(conversationId: String): Flow<app.pulse.domain.model.PersonalScreenPrivacy> =
        kotlinx.coroutines.flow.flowOf(app.pulse.domain.model.PersonalScreenPrivacy())
    suspend fun retryPersonalScreenPrivacy(conversationId: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Screen-security retry is unavailable"))

    /** PATCH /api/conversations/{id} { photo } - admin-only; photo is an uploaded "/api/uploads/<file>" path. */
    suspend fun setGroupPhoto(conversationId: String, photoPath: String): Result<Unit>

    /** GET /api/conversations/{id}/automations?userId= - the room's keyword auto-reply rules,
     * walked to completion over the Section 12 keyed pages (bounded). */
    suspend fun automations(conversationId: String): Result<List<Automation>>

    /** Section 12 item 1 - one keyed page of automations (createdAt DESC, id DESC);
     * `cursor` null = first page, `limit` 1..200. */
    suspend fun automationsPage(conversationId: String, cursor: String? = null, limit: Int? = null): Result<IntegrationPage<Automation>>

    /** POST /api/conversations/{id}/automations { trigger, reply } - admin-only,
     * journaled under a durable clientId (Section 12 item 2). */
    suspend fun createAutomation(conversationId: String, trigger: String, reply: String): Result<Automation>

    /** PATCH /api/automations/{id} { enabled } - admin-only optimistic toggle. */
    suspend fun setAutomationEnabled(automationId: String, enabled: Boolean): Result<Automation>

    /** PATCH /api/automations/{id} { trigger } - R41 rename-in-place (admin-only). */
    suspend fun setAutomationTrigger(automationId: String, trigger: String): Result<Automation>

    /** DELETE /api/automations/{id} { userId } - admin-only remove, journaled identity (Section 12 item 4). */
    suspend fun deleteAutomation(automationId: String): Result<Unit>

    /** GET /api/webhooks?conversationId=&requesterId= - Discord-style incoming hooks,
     * walked to completion over the Section 12 keyed pages (bounded). */
    suspend fun webhooks(conversationId: String): Result<List<Webhook>>

    /** Section 12 item 5 - one keyed page of webhooks (createdAt ASC);
     * `cursor` null = first page, `limit` 1..200. */
    suspend fun webhooksPage(conversationId: String, cursor: String? = null, limit: Int? = null): Result<IntegrationPage<Webhook>>

    /** POST /api/webhooks { conversationId, name, requesterId } - admin-only, journaled identity (Section 12 item 6). */
    suspend fun createWebhook(conversationId: String, name: String): Result<Webhook>

    /** Section 12 item 7 - PATCH /api/webhooks/{token} - CAPABILITY ROTATION:
     * mints a fresh token (the old ingest URL dies immediately) and stamps
     * rotatedAt; journaled so a lost-ACK retry replays the SAME fresh token. */
    suspend fun rotateWebhook(token: String): Result<Webhook>

    /** DELETE /api/webhooks/{token}?requesterId= - admin-only, journaled identity (Section 12 item 8). */
    suspend fun deleteWebhook(token: String): Result<Unit>

    /**
     * POST /api/ai/recap { userId, conversationId } - LLM summary of the last
     * ~30 rows → { recap, basedOn, cached } (server caches the latest recap).
     */
    suspend fun aiRecap(conversationId: String): Result<AiRecapDto>

    /** POST /api/conversations/{id}/members { userIds[] } - admin-only add → the ids actually added. */
    suspend fun addGroupMembers(conversationId: String, userIds: List<String>): Result<List<String>>

    /** PATCH /api/conversations/{id}/members/{userId} { action } - promote/demote (admin-only). */
    suspend fun setMemberRole(conversationId: String, userId: String, promote: Boolean): Result<Unit>

    /** DELETE /api/conversations/{id}/members/{userId} - kick a non-admin member (admin-only). */
    suspend fun kickMember(conversationId: String, userId: String): Result<Unit>

    /** DELETE /api/conversations/{id}/members - LEAVE group (last-admin succession server-side). */
    suspend fun leaveGroup(conversationId: String): Result<GroupLeave>

    /** POST /api/conversations/{id}/invite - admin-only lazy create / regenerate → the code. */
    fun boundReviewedGroupMembers(): PulseRepository? = null
    suspend fun reviewedGroupRename(room: String, previous: String, name: String): Result<Unit> =
        Result.failure(IllegalStateException("Review the current group name."))
    suspend fun reviewedGroupAnnouncement(room: String, previous: Boolean, broadcast: Boolean): Result<Unit> =
        Result.failure(IllegalStateException("Review the current announcement setting."))
    suspend fun reviewedGroupMemberChange(room: String, memberId: String, priorRole: String, role: String?): Result<Unit> =
        Result.failure(IllegalStateException("Review the current group roster before continuing."))
    suspend fun createGroupInvite(conversationId: String, regenerate: Boolean): Result<String>
    suspend fun createReviewedGroupInvite(conversationId: String, regenerate: Boolean, reviewedCode: String?): Result<String> =
        createGroupInvite(conversationId, regenerate)
    suspend fun revokeReviewedGroupInvite(conversationId: String, reviewedCode: String): Result<Unit> =
        Result.failure(IllegalStateException("Invite revocation is unavailable."))

    /** Open Settings' timer picker on one original, signed foreground account. */
    fun boundRoomTimerSettings(): PulseRepository? = null
    suspend fun roomTimerChoices(): Result<List<Conversation>> =
        Result.failure(IllegalStateException("Open the timer settings from your signed-in account."))
    suspend fun roomTimerReview(conversationId: String): Result<app.pulse.domain.model.RoomTimerReview> =
        Result.failure(IllegalStateException("Open the timer settings from your signed-in account."))

    /** PATCH /api/conversations/{id}/disappearing { ttlSeconds } - presets 0/86400/604800/2592000. */
    suspend fun setDisappearingTtl(conversationId: String, ttlSeconds: Int): Result<Int>
    suspend fun setDisappearingTtl(conversationId: String, ttlSeconds: Int,
        reviewed: app.pulse.domain.model.RoomTimerReview): Result<app.pulse.domain.model.RoomTimerReview> =
        Result.failure(UnsupportedOperationException("Review the current disappearing-message timer."))

    /** PATCH /api/conversations/{id}/slow-mode { seconds } - admin-only; presets 0/5/10/30/60/300. */
    suspend fun setSlowMode(conversationId: String, seconds: Int): Result<Int>
    suspend fun setSlowMode(conversationId: String, seconds: Int, reviewedSeconds: Int): Result<Int> =
        Result.failure(IllegalStateException("Review the current slow-mode setting."))

    /** GET /api/conversations/{id}/scheduled?userId= - THIS viewer's pending delayed sends. */
    suspend fun scheduledMessages(conversationId: String): Result<List<ScheduledItem>>

    /** Versioned scheduled create with durable retry identity; caller acknowledges after accepting the item. */
    suspend fun scheduleMessage(conversationId: String, content: String, scheduledAtIso: String): Result<ScheduledItem>
    suspend fun acknowledgeScheduledCreation(item: ScheduledItem): Result<Unit> = Result.success(Unit)

    /** DELETE /api/scheduled/{id} { requesterId } - owner-only cancel. */
    suspend fun cancelScheduled(scheduledId: String): Result<Unit>

    /**
     * Rich TEXT-kind send - carries the incognito flag (group-only server-side)
     * and the sticker/effects payload blob (sticker {emoji,pack} · {effect}).
     * Optimistic echo + outbox semantics match [sendMessage].
     *
     * R3-B item 4 - [anonAliasPreview] stamps the OPTIMISTIC echo with the
     * deterministic "Adjective the Animal" alias (web anonAliasPreview parity,
     * chat-room.tsx:1685-1715) so the queued/displayed row already wears the
     * exact mask the server will store.
     *
     * R5 - returns the same [SendReceipt] (message + optional streak bump)
     * as the plain send.
     */
    suspend fun sendRichMessage(
        conversationId: String,
        body: String,
        kind: String = "text",
        payload: String? = null,
        anon: Boolean = false,
        anonAliasPreview: String? = null,
        replyToId: String? = null,
        parentId: String? = null,
        topicId: String? = null,
        draftToken: app.pulse.domain.model.ComposerDraftToken? = null,
    ): Result<SendReceipt>

    /** Only the authenticated owner may list the room’s current and past masks. */
    suspend fun ownedMaskSessions(roomId: String, before: String? = null, pendingStart: String? = null): Result<app.pulse.domain.model.OwnedMaskPage> =
        Result.failure(UnsupportedOperationException("Mask Mode is unavailable."))

    /** Last signed active hold only; no alias or ability to send as that mask offline. */
    suspend fun knownActiveOwnedMask(roomId: String): Result<Boolean> =
        Result.failure(UnsupportedOperationException("Mask status is unavailable."))

    /** Durable owner-and-room start, never automatically resubmitted after a restart. */
    suspend fun pendingOwnedMaskStart(roomId: String): Result<Pair<String, String>?> =
        Result.failure(UnsupportedOperationException("Mask journal is unavailable."))

    suspend fun finishOwnedMaskStart(roomId: String, avatar: String, clientId: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Mask journal is unavailable."))

    suspend fun startOwnedMask(roomId: String, avatar: String, clientId: String): Result<app.pulse.domain.model.OwnedMaskSession> =
        Result.failure(UnsupportedOperationException("Mask Mode is unavailable."))

    suspend fun endOwnedMask(selection: app.pulse.domain.model.OwnedMaskSelection, reveal: Boolean): Result<Unit> =
        Result.failure(UnsupportedOperationException("Mask Mode is unavailable."))

    suspend fun reportMaskedMessage(roomId: String, messageId: String, maskId: String, content: String, reason: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Mask reports unavailable."))

    suspend fun readMaskRevealProofs(roomId: String, references: List<app.pulse.protocol.NativeMaskRevealReference>): Result<List<app.pulse.protocol.NativeMaskRevealProof>> =
        Result.failure(UnsupportedOperationException("Mask Mode is unavailable."))

    /** Queues plain group text under an explicit owned mask; never substitutes a named send. */
    suspend fun enqueueMaskedText(
        selection: app.pulse.domain.model.OwnedMaskSelection,
        body: String,
        draftToken: app.pulse.domain.model.ComposerDraftToken?,
    ): Result<SendReceipt> = Result.failure(UnsupportedOperationException("Mask Mode is unavailable."))

    // Wave 2 messaging depth (spec WAVE2 §0 - all routes exist on the wire)

    /**
     * POST /api/messages/{id}/transcribe {requesterId} - voice notes only.
     * On success the cached Room row is patched (transcript + transcribedAt)
     * so every surface observing it updates. cached=true = server ASR cache hit.
     */
    suspend fun transcribeMessage(messageId: String): Result<TranscribeOutcome>

    /**
     * POST /api/messages/{id}/viewed {userId} - consume a view-once photo.
     * The returned authoritative row is upserted (viewedAt stamp); other
     * members learn it via the message:viewed relay. Legacy bookkeeping only;
     * reveal callers must use consumeViewOnce and require its successful grant.
     */
    suspend fun markMessageViewed(messageId: String)

    /** Only a newly granted server consumption permits rendering the returned photo. */
    suspend fun consumeViewOnce(messageId: String): Result<Message> =
        Result.failure(IllegalStateException("One-time access is not supported by this gateway."))

    /** Memory-only bytes for the reviewed original photo. Never a transport URL. */
    suspend fun openReviewedViewOnce(message: Message, isPresented: () -> Boolean): Result<ViewedOncePhoto> =
        Result.failure(IllegalStateException("This one-time photo is unavailable."))

    /** POST /api/conversations/{id}/poll {senderId, question, options[]} → fresh poll row (upserted). */
    suspend fun createPoll(conversationId: String, question: String, options: List<String>): Result<Message>

    suspend fun createThreadPoll(conversationId: String, rootId: String, question: String, options: List<String>): Result<Message> =
        Result.failure(IllegalStateException("Reopen the thread before posting a poll."))

    /** POST /api/polls/{id}/vote {userId, optionId} → fresh tally row (upserted). */
    fun boundPolls(): PulseRepository? = null
    suspend fun mutateReviewedPoll(reviewed: Message, optionId: String?): Result<Message> =
        Result.failure(IllegalStateException("Poll unavailable."))

    suspend fun votePoll(pollId: String, optionId: String): Result<Message>

    /** POST /api/polls/{id}/close {userId} - creator-only; freezes the tally (upserted). */
    suspend fun closePoll(pollId: String): Result<Message>

    /**
     * POST /api/messages/{id}/unfurl {userId} - fire-and-forget Open-Graph
     * fetch after OWN sends. A non-null returned row is upserted (linkPreview
     * attached); null (= nothing unfurled) and failures are ignored/logged.
     */
    suspend fun unfurlMessage(messageId: String)

    /** Legacy first-page adapter. Paged UI must use savedLibraryPage; partial
     * pages never authorize clearing unrelated local markers. */
    suspend fun refreshSavedLibrary(): Result<List<SavedItem>>

    /** Live saved library from the Room cache (skips messages missing from cache gracefully). */
    suspend fun savedLibraryPage(cursor: String?): Result<app.pulse.domain.model.FeedPage<SavedItem>> =
        refreshSavedLibrary().map { app.pulse.domain.model.FeedPage(it, null, false) }
    fun observeSavedPage(selectedIds: List<String>?): Flow<List<SavedItem>> = observeSavedLibrary()

    fun observeSavedLibrary(): Flow<List<SavedItem>>

    /** Queue explicit unsave with a stable causal identity; never toggle on replay. */
    suspend fun unsaveMessage(messageId: String): Result<Boolean>

    /** GET /api/conversations/{id}/topics?userId= - refresh the topic rail (prune not-in-response rows). */
    suspend fun refreshTopics(conversationId: String): Result<Unit>

    /** Live topic chips for one conversation (General is NOT a row - UI prepends it). */
    fun observeTopics(conversationId: String): Flow<List<Topic>>

    /** POST /api/conversations/{id}/topics {userId, name, emoji?} → 200 existing / 201 new; rail refreshes. */
    suspend fun createTopic(
        conversationId: String,
        name: String,
        emoji: String = app.pulse.protocol.TOPIC_ICON_DEFAULT,
    ): Result<Topic>

    /**
     * DELETE /api/topics/{id}?userId= - creator/admin-only. Returns success
     * with the deletion applied; the caller resets an active topic that got
     * deleted (messages fall back to General server-side).
     */
    suspend fun deleteTopic(conversationId: String, topicId: String): Result<Unit>

    // native 1:1 calls (Wave 3)

    /** Live call history from the Room cache (offline-first mirror of GET /api/calls). */
    fun observeCallLog(): Flow<List<CallLogEntry>>

    /** GET /api/calls?userId= - refetch history (newest first, server cap 50); prunes rows the server no longer lists. */
    fun boundGroupCallHistory(): PulseRepository? = null
    suspend fun groupCallHistory(before: String?): Result<app.pulse.domain.model.GroupCallHistoryPage> =
        Result.failure(UnsupportedOperationException("Group call history is unavailable."))
    suspend fun confirmGroupCallHistoryRoom(room: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Group is unavailable."))

    suspend fun refreshCallLog(): Result<List<CallLogEntry>>

    /**
     * R59 native mirror parity - GET /api/users/[viewer]/phrases (F-MS-29).
     * Ordered (id, text) rows for the quick-phrase chip rail above the room
     * composer; empty on any failure (the rail simply hides, web behavior).
     */
    suspend fun quickPhrases(): List<Pair<String, String>>

    /**
     * POST /api/calls - SINGLE-WRITER: the caller writes the terminal row.
     * A network-class failure enqueues the exact payload locally (UNIQUE
     * dedupe) for the next flush; the row also lands in the local cache so
     * the list is instant.
     */
    suspend fun writeCallLog(entry: CallLogEntry): Result<Unit>

    /** FIFO drain of the queued single-writer rows; stops at the first network-class failure (outbox parity). */
    suspend fun flushCallLogQueue(): Result<Int>

    /** Emit one call:* signaling payload (offer/answer/ice/reject/cancel/hangup). */
    suspend fun emitCall(signal: CallSignalOut)

    /** Short ownership proof from the local call engine; only media states renew presence. */
    fun updateLocalDirectCallLease(owner: String, callId: String?, ownsMedia: Boolean) {}

    // R8 Task 3-c - group calls (mesh WebRTC)

    /** Emit one gcall:* signaling payload (join/offer/answer/ice/leave). */
    suspend fun emitGroupCall(signal: app.pulse.domain.model.GroupCallSignalOut)

    /**
     * POST /api/conversations/{id}/calls/ring { userId, kind } - the starting
     * member calls this AFTER gcall:join; rings online members + pushes the
     * offline ones (fire-and-forget on the web).
     */
    suspend fun postGroupCallRing(conversationId: String, kind: CallKind, callId: String): Result<Unit>

    /**
     * GET /api/group-call-state?conversationId= - probe for an ONGOING call
     * (late open/reload). Success with an EMPTY members list = no live call.
     */
    suspend fun probeGroupCallState(conversationId: String): Result<app.pulse.domain.model.GroupCallProbe?>

    // R8 Task 3-c - remote push registration (FCM, credential-gated)

    /** POST /api/push/register { userId, platform: 'android', token } - upsert the FCM token. */
    suspend fun registerPushToken(userId: String, token: String): Result<Unit>

    /** Frozen account/transport context for device policy registration. */
    fun pushRegistrationScope(): app.pulse.domain.push.PushRegistrationScope? = null
    suspend fun registerDevicePush(scope: app.pulse.domain.push.PushRegistrationScope, token: String,
        quietHours: app.pulse.domain.push.PushQuietHours?): Result<app.pulse.domain.push.PushQuietPolicyReceipt> =
        Result.failure(IllegalStateException("Device policy registration unavailable"))

    /** DELETE /api/push/register { token } - unregister (token rotation/sign-out). */
    suspend fun unregisterPushToken(token: String): Result<Unit>

    // Wave 5 voice rooms / stage / space (all best-effort emits)
    /** voice:join - registers this device's voice seat; re-emitted on reconnect. */
    suspend fun emitVoiceJoin(conversationId: String, user: PulseVoiceUser)
    suspend fun emitScopedRoomVoiceJoin(conversationId: String, user: PulseVoiceUser, stage: Boolean) =
        emitVoiceJoin(conversationId, user)
    suspend fun emitVoiceLeave(conversationId: String)
    suspend fun emitVoicePtt(conversationId: String, userId: String, on: Boolean)
    /** voice:chunk - 16kHz Int16LE base64, 4000-sample 250ms blocks, seq starts at 1. */
    suspend fun emitVoiceChunk(conversationId: String, userId: String, seq: Long, data: String)
    suspend fun emitVoiceTranscript(conversationId: String, userId: String, text: String)
    /** stage:join - asHost:true ONLY for the claim-host path (first joiner is server-assigned). */
    suspend fun emitStageJoin(conversationId: String, user: PulseVoiceUser, asHost: Boolean)
    suspend fun restoreStage(conversationId: String, user: PulseVoiceUser, wasHost: Boolean) =
        emitStageJoin(conversationId, user, asHost = wasHost)
    suspend fun claimReviewedStageHost(conversationId: String, user: PulseVoiceUser, review: String?) =
        emitStageJoin(conversationId, user, asHost = true)
    suspend fun emitStageHand(conversationId: String, userId: String, raised: Boolean)
    suspend fun emitStageApprove(conversationId: String, byUserId: String, targetUserId: String)
    suspend fun emitStageMute(conversationId: String, byUserId: String, targetUserId: String)
    suspend fun emitReviewedStageModeration(conversationId: String, byUserId: String,
        target: app.pulse.protocol.StagePersonDto, approve: Boolean) {
        if (approve) emitStageApprove(conversationId, byUserId, target.id)
        else emitStageMute(conversationId, byUserId, target.id)
    }
    suspend fun emitStageEnd(conversationId: String, byUserId: String)
    suspend fun emitReviewedStageEnd(conversationId: String, byUserId: String, proof: String?) =
        emitStageEnd(conversationId, byUserId)
    suspend fun emitStageLeave(conversationId: String)
    suspend fun emitSpaceJoin(conversationId: String, user: PulseVoiceUser)
    suspend fun emitSpaceMove(conversationId: String, x: Double, y: Double)
    suspend fun emitSpaceLeave(conversationId: String)

    // Wave 6 - social graph & discovery (users / safety / blocks / invites / channels / folders)

    /** GET /api/users/{id} - the full profile row (scrubbed lastSeen honoured). */
    suspend fun userProfile(userId: String): Result<UserProfile>

    /** PATCH /api/users/{id} - only touched fields ride the body ('' clears where the wire allows). */
    suspend fun patchProfile(patch: ProfilePatch): Result<UserProfile>

    suspend fun uploadReviewedProfilePhoto(dataUrl: String): Result<String> =
        Result.failure(IllegalStateException("Sign in again before changing your profile photo."))

    /** Compare only the fields the person is replacing with their reviewed values. */
    suspend fun patchReviewedProfile(patch: ProfilePatch, reviewed: ProfilePatch): Result<UserProfile> =
        Result.failure(IllegalStateException("Review this profile before editing."))

    /** GET /api/users/{id}/stats - messages/reactions/photos/voiceNotes/chats/groups. */
    suspend fun userStats(userId: String): Result<UserStats>

    // Anuxeve preview is absent (null) on servers with the flag disabled.
    suspend fun anuxevePair(peerId: String): Result<app.pulse.protocol.AnuxevePairDto?> = Result.success(null)
    suspend fun pendingConnectionRecovery(peer:String?=null,afterPeer:String?=null):Result<app.pulse.protocol.ConnectionRecoveryIntent?> =
        Result.failure(UnsupportedOperationException("Connection recovery unavailable"))
    suspend fun resolveConnectionRecovery(intent:app.pulse.protocol.ConnectionRecoveryIntent,retry:Boolean,cancel:Boolean,owns:()->Boolean):
        Result<app.pulse.protocol.ConnectionRecoveryOutcome> =
        Result.failure(UnsupportedOperationException("Connection recovery unavailable"))
    suspend fun anuxeveChange(peerId: String, action: String, revision: Long, modern:Boolean=false,owns:()->Boolean={true}): Result<app.pulse.protocol.AnuxevePairDto> = Result.failure(UnsupportedOperationException("Connections unavailable"))
    // Optional owner-only handoff; ordinary callers and recovery deliberately carry no Tree state.
    suspend fun anuxeveChangeWithTree(peerId: String, action: String, revision: Long, tree: ProfileTreeAccess,
        owns: () -> Boolean): Result<app.pulse.protocol.AnuxevePairDto> = anuxeveChange(peerId,action,revision,true,owns)
    suspend fun anuxeveAutoAcceptRules(after: String): Result<app.pulse.protocol.AnuxeveAutoAcceptPageDto?> = Result.success(null)
    suspend fun setAnuxeveAutoAcceptRule(peerId:String,signal:String,revision:Long,modern:Boolean=false,owns:()->Boolean={true}): Result<app.pulse.protocol.AnuxeveAutoAcceptRuleDto?> =
        Result.success(null)
    suspend fun anuxeveConnections(after: String): Result<app.pulse.protocol.AnuxeveConnectionsDto?> = Result.success(null)
    suspend fun anuxeveConnectionPreferences(): Result<app.pulse.protocol.AnuxeveConnectionPreferencesDto?> = Result.success(null)
    suspend fun setAnuxeveConnectionPreferences(revision: Long, preferred: String? = null, spark: Boolean? = null, flare: Boolean? = null, limit:Int?=null,modern:Boolean=false,owns:()->Boolean={true}): Result<app.pulse.protocol.AnuxeveConnectionPreferencesDto?> = Result.success(null)
    suspend fun anuxeveIncomingSparkCount(): Result<Int?> = Result.success(null)
    suspend fun anuxeveOutgoingSparks(after: String): Result<app.pulse.protocol.AnuxeveConnectionsDto?> = Result.success(null)
    suspend fun anuxeveIncomingSparks(after:String):Result<app.pulse.protocol.AnuxeveConnectionsDto?> = Result.success(null)
    suspend fun anuxeveTree(): Result<app.pulse.protocol.AnuxeveTreeDto?> = Result.success(null)
    suspend fun anuxeveDmDeletion(room:String):Result<app.pulse.protocol.AnuxeveDmDeletion?> = Result.success(null)
    /** A durable tombstone, not an inference from a missing inbox row or a network failure. */
    fun observeRetiredDm(room: String): Flow<Boolean> = kotlinx.coroutines.flow.flowOf(false)
    fun boundDmDeletion():PulseRepository? = null
    suspend fun anuxeveDeleteDm(snapshot:app.pulse.protocol.AnuxeveDmDeletion,stillReviewed:()->Boolean={false}):Result<app.pulse.protocol.AnuxeveDmDeletion> =
        Result.failure(UnsupportedOperationException("Open the original signed-in chat to review deletion."))
    data class GlobalChatScope(val owner: String, val session: String, val gateway: String, val credentialFingerprint: String)
    fun globalChatScope(): GlobalChatScope? = null
    suspend fun anuxeveGlobalPage(scope: GlobalChatScope, before: String,
        known: app.pulse.protocol.AnuxeveGlobalPage? = null, mayDispatch: () -> Boolean): Result<app.pulse.protocol.AnuxeveGlobalPage?> = Result.success(null)
    suspend fun globalMembership(scope:GlobalChatScope,mayDispatch:()->Boolean):Result<app.pulse.protocol.GlobalMembershipReceipt> =
        Result.failure(UnsupportedOperationException("Global Chat membership unavailable"))
    suspend fun changeGlobalMembership(scope:GlobalChatScope,intent:app.pulse.protocol.GlobalMembershipIntent,cancel:Boolean,
        mayDispatch:()->Boolean):
        Result<app.pulse.protocol.GlobalMembershipReceipt> =
        Result.failure(UnsupportedOperationException("Global Chat membership unavailable"))
    suspend fun pendingGlobalMembership(scope:GlobalChatScope):app.pulse.protocol.GlobalMembershipIntent? = null
    suspend fun recordGlobalMembership(scope:GlobalChatScope,intent:app.pulse.protocol.GlobalMembershipIntent):Unit =
        throw UnsupportedOperationException("Global Chat membership recovery unavailable")
    suspend fun forgetGlobalMembership(scope:GlobalChatScope,intent:app.pulse.protocol.GlobalMembershipIntent):Unit =
        throw UnsupportedOperationException("Global Chat membership recovery unavailable")
    suspend fun anuxeveGlobalAction(scope: GlobalChatScope, action: app.pulse.protocol.AnuxeveGlobalAction,
        mayDispatch: () -> Boolean): Result<app.pulse.protocol.AnuxeveGlobalReceipt> = Result.failure(UnsupportedOperationException("Global Chat unavailable"))
    suspend fun anuxeveGlobalModerationReceipt(scope: GlobalChatScope, action: app.pulse.protocol.AnuxeveGlobalAction,
        mayDispatch: () -> Boolean): Result<Boolean> =
        Result.failure(UnsupportedOperationException("The moderation receipt is unavailable."))
    suspend fun anuxeveGlobalSendReceipt(scope: GlobalChatScope, clientId: String,
        mayDispatch: () -> Boolean): Result<app.pulse.protocol.AnuxeveGlobalSendReceipt> =
        Result.failure(UnsupportedOperationException("Global Chat recovery unavailable"))
    suspend fun cancelAnuxeveGlobalSend(scope: GlobalChatScope, clientId: String,
        mayDispatch: () -> Boolean): Result<app.pulse.protocol.AnuxeveGlobalSendReceipt> =
        Result.failure(UnsupportedOperationException("Global Chat cancellation unavailable"))
    suspend fun pendingGlobalSend(scope: GlobalChatScope): String? = null
    suspend fun recordGlobalSend(scope: GlobalChatScope, clientId: String) {
        throw UnsupportedOperationException("Global Chat recovery unavailable")
    }
    suspend fun forgetGlobalSend(scope: GlobalChatScope, clientId: String) {
        throw UnsupportedOperationException("Global Chat recovery unavailable")
    }
    suspend fun trophyShelf(subject: String): Result<app.pulse.protocol.TrophyShelfState?> = Result.success(null)
    suspend fun makeTrophyShelfPrivate(subject:String,revision:Long):Result<app.pulse.protocol.TrophyShelfState> =
        Result.failure(UnsupportedOperationException("Trophy shelf privacy unavailable"))

    suspend fun saveTrophyShelf(subject: String, revision: Long, visibility: String, featured: String): Result<app.pulse.protocol.TrophyShelfState> =
        Result.failure(UnsupportedOperationException("Trophy shelf unavailable."))

    suspend fun profileVerification(subject: String): Result<app.pulse.domain.model.VerificationBadge?> =
        Result.success(null)
    suspend fun anuxeveCircles(search:String,after:String):Result<app.pulse.protocol.AnuxeveCircles?> = Result.success(null)
    fun boundCircles():PulseRepository? = null
    suspend fun anuxeveCirclesSave(mode:String,revision:Long,peerIds:List<String>,modern:Boolean=false,owns:()->Boolean={true}):Result<app.pulse.protocol.AnuxeveCircles> = Result.failure(UnsupportedOperationException("Story circles unavailable"))
    fun boundPriorityContacts(): PulseRepository? = null
    suspend fun pendingPriorityRecovery():Result<app.pulse.protocol.PriorityRecoveryIntent?> =
        Result.failure(UnsupportedOperationException("Priority recovery unavailable"))
    suspend fun resolvePriorityRecovery(intent:app.pulse.protocol.PriorityRecoveryIntent,retry:Boolean,cancel:Boolean,stillActive:()->Boolean):
        Result<app.pulse.protocol.PriorityRecoveryOutcome> =
        Result.failure(UnsupportedOperationException("Priority recovery unavailable"))
    suspend fun nativePriorityContacts(after:String?=null,available:Boolean=false,search:String=""):Result<app.pulse.protocol.NativePriorityList> =
        Result.failure(UnsupportedOperationException("Priority contacts unavailable"))

    suspend fun nativePriorityContact(peer: String): Result<app.pulse.protocol.NativePriorityContact> =
        Result.failure(UnsupportedOperationException("Priority contacts unavailable"))
    suspend fun setNativePriorityContact(peer: String, enabled: Boolean, revision: Long, connectionRevision: Long, reviewedOperation: Boolean = false, durable:Boolean=false,mayDispatch:()->Boolean={true}): Result<app.pulse.protocol.NativePriorityContact> =
        Result.failure(UnsupportedOperationException("Priority contacts unavailable"))
    suspend fun nativeVoiceBio(subject: String): Result<app.pulse.protocol.NativeVoiceBio?> =
        Result.failure(UnsupportedOperationException("Voice bio unavailable"))
    suspend fun stageNativeVoiceBio(dataUrl: String, clientKey: String): Result<String> =
        Result.failure(UnsupportedOperationException("Voice bio unavailable"))
    suspend fun saveNativeVoiceBio(path:String?,keep:Boolean,visibility:String,revision:Long,reviewedAsset:String?=null,owns:()->Boolean={true}): Result<app.pulse.protocol.NativeVoiceBio> =
        Result.failure(UnsupportedOperationException("Voice bio unavailable"))
    suspend fun nativeVoiceBioBytes(subject:String,clip:app.pulse.protocol.NativeVoiceBioClip):Result<app.pulse.protocol.AuthorizedProfileAudio> =
        Result.failure(UnsupportedOperationException("Voice bio unavailable"))
    suspend fun profileTrack(subject: String): Result<app.pulse.protocol.ProfileTrackReceipt?> =
        Result.failure(UnsupportedOperationException("Profile tracks unavailable"))
    suspend fun saveProfileTrack(url: String, shared: Boolean, revision: Long): Result<app.pulse.protocol.ProfileTrackReceipt> =
        Result.failure(UnsupportedOperationException("Profile tracks unavailable"))

    suspend fun profileSoundtrack(subject: String): Result<app.pulse.protocol.ProfileSoundtrack?> =
        Result.success(null)
    suspend fun updateProfileSoundtrackVisibility(visibility:String,revision:Long,reviewedAsset:String?=null,owns:()->Boolean={true}):Result<app.pulse.protocol.ProfileSoundtrack> =
        Result.failure(UnsupportedOperationException("Soundtrack sharing unavailable"))

    suspend fun saveProfileSoundtrack(path: String?, visibility: String, revision: Long): Result<app.pulse.protocol.ProfileSoundtrack> =
        Result.failure(UnsupportedOperationException("Custom soundtrack unavailable"))
    suspend fun profileSoundtrackBytes(subject:String,clip:app.pulse.protocol.ProfileSoundtrackClip):Result<app.pulse.protocol.AuthorizedProfileAudio> =
        Result.failure(UnsupportedOperationException("Custom soundtrack unavailable"))
    suspend fun observeProfileAudioExpiry(choice:app.pulse.protocol.ProfileAudioPublication):Result<Boolean> =
        Result.failure(UnsupportedOperationException("Profile audio recovery unavailable"))
    suspend fun pendingProfileAudioPublication(lane:String):Result<app.pulse.protocol.ProfileAudioPublication?> =
        Result.failure(UnsupportedOperationException("Profile audio recovery unavailable"))
    suspend fun recordProfileAudioPublication(lane:String,choice:app.pulse.protocol.ProfileAudioPublication):Result<Unit> =
        Result.failure(UnsupportedOperationException("Profile audio recovery unavailable"))
    suspend fun clearProfileAudioPublication(lane:String,choice:app.pulse.protocol.ProfileAudioPublication):Result<Unit> =
        Result.failure(UnsupportedOperationException("Profile audio recovery unavailable"))
    suspend fun renewProfileAudio(audio:app.pulse.protocol.AuthorizedProfileAudio):Result<Long> =
        Result.failure(UnsupportedOperationException("Profile audio unavailable"))
    suspend fun privateScenePack(): Result<app.pulse.protocol.PrivateScenePackReceipt?> = Result.success(null)
    suspend fun writePrivateScenePack(write: app.pulse.protocol.PrivateScenePackWrite, owns: () -> Boolean):
        Result<app.pulse.protocol.PrivateScenePackReceipt> =
        Result.failure(UnsupportedOperationException("Private scene storage unavailable"))
    suspend fun anuxeveWorld(subject:String):Result<app.pulse.protocol.AnuxeveWorldReceipt?> = Result.success(null)
    suspend fun renewAmbientProfileMusic(subject:String,music:String,adaptive:Boolean,atmosphere:String,musicReview:String?=null):Result<Long> =
        Result.failure(IllegalStateException("Profile music access couldn’t be confirmed."))
    suspend fun anuxeveWorldSave(settings:app.pulse.protocol.AnuxeveWorldSettings,reviewedOperation:Boolean=false,owns:()->Boolean={true}):Result<app.pulse.protocol.AnuxeveWorldReceipt> = Result.failure(UnsupportedOperationException("Profile world unavailable"))
    suspend fun anuxeveSupport(ticketId:String?=null,cursor:String?=null):Result<app.pulse.protocol.AnuxeveSupportReceipt> = Result.failure(UnsupportedOperationException("Support unavailable"))
    suspend fun anuxeveSupportWrite(input:app.pulse.protocol.AnuxeveSupportWrite):Result<app.pulse.protocol.AnuxeveSupportReceipt> = Result.failure(UnsupportedOperationException("Support unavailable"))
    suspend fun anuxeveSupportPending(): app.pulse.protocol.AnuxeveSupportOperation? = throw UnsupportedOperationException("Support recovery unavailable")
    suspend fun recordAnuxeveSupportPending(input: app.pulse.protocol.AnuxeveSupportOperation): Unit = throw UnsupportedOperationException("Support recovery unavailable")
    suspend fun forgetAnuxeveSupportPending(input: app.pulse.protocol.AnuxeveSupportOperation): Unit = throw UnsupportedOperationException("Support recovery unavailable")
    suspend fun anuxeveSupportOperation(input: app.pulse.protocol.AnuxeveSupportOperation): Result<app.pulse.protocol.AnuxeveSupportOperationReceipt> =
        Result.failure(UnsupportedOperationException("Support recovery unavailable"))
    suspend fun anuxeveAnalytics(days:Int):Result<app.pulse.protocol.AnuxeveAnalyticsReceipt> = Result.failure(UnsupportedOperationException("Analytics unavailable"))
    suspend fun anuxeveUploadQuota():Result<app.pulse.protocol.AnuxeveUploadQuota> = Result.failure(UnsupportedOperationException("Upload allowance unavailable"))
    suspend fun anuxeveSignIns(cursor: String?): Result<app.pulse.protocol.AnuxeveSignIns> =
        Result.failure(UnsupportedOperationException("Sign-in review unavailable"))
    suspend fun revokeReviewedSignIn(session: app.pulse.protocol.AnuxeveSignIn): Result<app.pulse.protocol.AnuxeveSignInDecision> =
        Result.failure(UnsupportedOperationException("Sign-in revocation unavailable"))
    suspend fun anuxeveSecurity(revoke:Boolean,review:String?=null):Result<app.pulse.protocol.AnuxeveSecurityReceipt> = Result.failure(UnsupportedOperationException("Account security unavailable"))
    suspend fun anuxeveDeletionRequestState(): Result<app.pulse.protocol.AnuxeveDeletionRequestReceipt> =
        Result.failure(UnsupportedOperationException("Deletion requests unavailable"))
    suspend fun anuxeveRequestDeletion(password: String, operation: String): Result<app.pulse.protocol.AnuxeveDeletionRequestReceipt> =
        Result.failure(UnsupportedOperationException("Deletion requests unavailable"))
    suspend fun pendingPasswordChangeOperation(): Result<String?> =
        Result.failure(UnsupportedOperationException("Account security unavailable"))
    suspend fun forgetPasswordChangeObservation(operation: String): Result<Unit> =
        Result.failure(UnsupportedOperationException("Account security unavailable"))
    suspend fun anuxevePasswordChangeState(operation: String? = null): Result<app.pulse.protocol.AnuxevePasswordChangeReceipt> =
        Result.failure(UnsupportedOperationException("Account security unavailable"))
    suspend fun anuxeveChangePassword(current: String, next: String, operation: String): Result<app.pulse.protocol.AnuxevePasswordChangeReceipt> =
        Result.failure(UnsupportedOperationException("Account security unavailable"))
    suspend fun nativeVoiceQualityLeaseMillis(): Result<Long> =
        Result.failure(IllegalStateException("Call voice quality unavailable."))
    suspend fun nativeVideoQualityLeaseMillis(): Result<Long> =
        Result.failure(IllegalStateException("Call video quality unavailable."))
    suspend fun nativeLegacyInvitation(): Result<app.pulse.protocol.NativeLegacyInvitationView> =
        Result.failure(IllegalStateException("Legacy invitation unavailable."))
    suspend fun decideNativeLegacyInvitation(state: app.pulse.protocol.NativeLegacyInvitation, action: String, nonce: String): Result<Unit> =
        Result.failure(IllegalStateException("Legacy invitation unavailable."))
    suspend fun nativeCommunityPreview(): Result<app.pulse.protocol.NativeFeaturePreview> =
        Result.failure(IllegalStateException("Feature previews unavailable."))
    suspend fun saveNativeCommunityPreview(state: app.pulse.protocol.NativeFeaturePreview, enabled: Boolean): Result<app.pulse.protocol.NativeFeaturePreview> =
        Result.failure(IllegalStateException("Feature previews unavailable."))
    suspend fun nativePaidChatTheme(): Result<app.pulse.protocol.NativePaidChatTheme> =
        Result.failure(IllegalStateException("Chat appearance unavailable."))
    suspend fun saveNativePaidChatTheme(theme: String, revision: Long): Result<app.pulse.protocol.NativePaidChatTheme> =
        Result.failure(IllegalStateException("Chat appearance unavailable."))
    suspend fun anuxeveMembership(subject:String):Result<app.pulse.protocol.AnuxeveMembership?> = Result.success(null)
    fun boundProfileExpression(): PulseRepository? = null
    suspend fun anuxeveExpression(subject:String):Result<app.pulse.protocol.AnuxeveExpressionReceipt?> = Result.success(null)
    suspend fun anuxeveExpressionSave(style:app.pulse.protocol.AnuxeveProfileExpression,reviewedOperation:Boolean=false,owns:()->Boolean={true}):Result<app.pulse.protocol.AnuxeveExpressionReceipt> = Result.failure(UnsupportedOperationException("Profile expression unavailable"))
    suspend fun starlinkGraph(storyId:String,candidateCursor:String?=null):Result<app.pulse.protocol.StarlinkGraph?> = Result.success(null)
    suspend fun openLinkedStory(rootId:String,targetId:String,authorId:String):Result<StoryItem> =
        Result.failure(UnsupportedOperationException("Story unavailable."))
    data class SignedCrossStarlinkStory(
        val pair: app.pulse.protocol.CrossStarlinkPair,
        val viewerId: String,
        val name: String,
        val color: String?,
        val story: StoryItem,
        val validForMs: Int,
    )
    suspend fun crossStarlinkPage(story: String, author: String, after: String? = null):
        Result<app.pulse.protocol.CrossStarlinkPage?> = Result.success(null)
    suspend fun crossStarlinkChange(choice: app.pulse.protocol.CrossStarlinkChoice, stillVisible: () -> Boolean):
        Result<app.pulse.protocol.CrossStarlinkReceipt> = Result.failure(UnsupportedOperationException("Shared constellation unavailable."))
    suspend fun openCrossStarlink(pair: app.pulse.protocol.CrossStarlinkPair): Result<SignedCrossStarlinkStory> =
        Result.failure(UnsupportedOperationException("Linked Story unavailable."))

    suspend fun starlinkChange(storyId:String,targetId:String,linked:Boolean,expected:Boolean,reviewed:String?=null,stillVisible:()->Boolean={true}):Result<app.pulse.protocol.StarlinkGraph> = Result.failure(UnsupportedOperationException("Starlink unavailable"))
    suspend fun anuxeveDiscoverySettings():Result<app.pulse.protocol.AnuxeveDiscoverySettings?> = Result.success(null)
    suspend fun anuxeveDiscoverySave(pref:app.pulse.protocol.AnuxeveDiscoveryPreference,reviewedOperation:Boolean=false,owns:()->Boolean={true}):Result<app.pulse.protocol.AnuxeveDiscoverySettings> = Result.failure(UnsupportedOperationException("Discovery unavailable"))
    suspend fun nearbyLiveCapability(revision: Long): Result<app.pulse.protocol.NearbyLiveCapability?> =
        Result.success(null)
    suspend fun nearbyLiveStart(visit: app.pulse.protocol.NearbyLiveVisit, coarseCell: String, owns: () -> Boolean):
        Result<app.pulse.protocol.NearbyLiveStart> = Result.failure(UnsupportedOperationException("Approximate Nearby unavailable."))
    suspend fun nearbyLivePeople(visit: app.pulse.protocol.NearbyLiveVisit): Result<app.pulse.protocol.NearbyLivePeople> =
        Result.failure(UnsupportedOperationException("Approximate Nearby unavailable."))
    suspend fun nearbyLiveStop(visit: app.pulse.protocol.NearbyLiveVisit): Result<Unit> =
        Result.failure(UnsupportedOperationException("Approximate Nearby unavailable."))

    suspend fun nativeActivity(subject:String):Result<app.pulse.protocol.AnuxeveActivityPresence> =
        Result.failure(IllegalStateException("Activity unavailable"))
    suspend fun setNativeActivitySharing(sharing:Boolean,revision:Long,id:String):Result<app.pulse.protocol.AnuxeveActivityPresence> =
        Result.failure(IllegalStateException("Activity unavailable"))

    suspend fun setNativeManualActivity(kind:String,revision:Long,id:String):Result<app.pulse.protocol.AnuxeveActivityPresence> =
        Result.failure(IllegalStateException("Activity unavailable"))

    suspend fun discoveryBoost():Result<app.pulse.protocol.DiscoveryBoostReceipt?> = Result.success(null)
    suspend fun setDiscoveryBoost(active: Boolean, revision: Long, discoveryRevision: Long?, clientId: String,
        owns: () -> Boolean): Result<app.pulse.protocol.DiscoveryBoostReceipt> =
        Result.failure(UnsupportedOperationException("Worldwide boost unavailable"))
    suspend fun anuxeveDiscover(scope:String,query:String,after:String,inRegion:String?=null,proofRevision:Long?=null):Result<app.pulse.protocol.AnuxeveDiscoveryPage> = Result.failure(UnsupportedOperationException("Discovery unavailable"))

    /** GET /api/users/{id}/safety?userId= - 12×5 digits + this viewer's verify stamp. */
    suspend fun safetyState(peerId: String): Result<SafetyState>

    /** POST /api/users/{id}/safety { userId } - settle-confirmed (NO optimistic lies). */
    suspend fun verifyPeer(peerId: String): Result<SafetyState>

    /** DELETE /api/users/{id}/safety?userId= - settle-confirmed reset. */
    suspend fun unverifyPeer(peerId: String): Result<SafetyState>

    /** GET /api/users/{id}/block?userId= - pair state (Block/Unblock label truth). */
    suspend fun blockState(userId: String): Result<Boolean>
    suspend fun blockSnapshot(userId: String): Result<Pair<Boolean, String?>> = blockState(userId).map { it to null }

    /** GET /api/users/{id}/blocks?userId= - the viewer's own list (newest first). */
    fun boundBlockedAccounts(): PulseRepository? = null
    suspend fun blockedPage(cursor: String?): Result<app.pulse.domain.model.FeedPage<BlockedAccount>> =
        Result.failure(IllegalStateException("Blocked accounts unavailable."))

    suspend fun blockedAccounts(): Result<List<BlockedAccount>>

    /** GET /api/users/{id}/report?userId= - THIS viewer's prior reason keys (hint). */
    suspend fun myReportReasons(userId: String): Result<List<String>>

    /** GET /api/invite/{code}?userId= - public preview (name + member count only). */
    fun boundGroupInvites(): PulseRepository? = null
    suspend fun invitePreview(code: String): Result<InvitePreview>
    suspend fun joinReviewedGroupInvite(code: String, expectedRoom: String): Result<InviteJoinOutcome> =
        Result.failure(IllegalStateException("Reopen the group link to review it."))

    /** POST /api/invite/{code}/join { userId } - idempotent join. */
    suspend fun joinInvite(code: String): Result<InviteJoinOutcome>

    /** GET /api/channels?userId=[&mine=1] - broadcast channel directory. */
    fun boundChannels(): PulseRepository? = null
    suspend fun channelsPage(mineOnly: Boolean, cursor: String?): Result<app.pulse.domain.model.FeedPage<Channel>> =
        channels(mineOnly).map { app.pulse.domain.model.FeedPage(it, null, false) }
    suspend fun subscribeReviewedChannel(channel: Channel): Result<Boolean> = subscribeChannel(channel.id)
    suspend fun unsubscribeReviewedChannel(channel: Channel): Result<Unit> = unsubscribeChannel(channel.id)
    suspend fun channels(mineOnly: Boolean): Result<List<Channel>>

    /** POST /api/channels { userId, name, description?, photo? } - creator becomes admin. */
    suspend fun createChannel(name: String, description: String?, photo: String?): Result<Channel>

    /** POST /api/channels/{id}/subscribe { userId } - returns already=true on a no-op. */
    suspend fun subscribeChannel(channelId: String): Result<Boolean>

    /** DELETE /api/channels/{id}/subscribe { userId } - last-admin leave is a 403. */
    suspend fun unsubscribeChannel(channelId: String): Result<Unit>

    /** POST /api/folders { userId, name, emoji? } → the fresh folder (position max+1). */
    suspend fun createFolder(name: String, emoji: String): Result<FolderSummary>

    /** PATCH /api/folders/{id} { name?, emoji?, position? } - only provided fields change. */
    suspend fun updateFolder(folderId: String, name: String?, emoji: String?, position: Int?): Result<Unit>

    /** DELETE /api/folders/{id} - membership rows cascade, chats stay in the list. */
    suspend fun deleteFolder(folderId: String): Result<Unit>

    /** GET /api/conversations/{id} - THIS viewer's participant role ('admin'/'member'/null). */
    suspend fun myRole(conversationId: String): Result<String?>

    /** PUT /api/folders/{id}/conversations { conversationIds[] } - FULL ordered replace. */
    suspend fun setFolderConversations(folderId: String, conversationIds: List<String>): Result<Unit>

    /**
     * POST /api/voice/transcribe {conversationId, requesterId, audioBase64} →
     * { transcript } - 4s WAV windows of the LOCAL transmit stream; 60s
     * per-request timeout; failures are honest silence (no retry).
     */
    suspend fun transcribeVoice(conversationId: String, requesterId: String, audioBase64: String): Result<VoiceTranscriptResultDto>

    // Wave 7 - collaboration & hub

    /** POST /api/redpackets - atomic debit; the carrier message is upserted locally. */
    suspend fun createRedPacket(conversationId: String, total: Long, count: Int, note: String?): Result<RedPacketCreateResultDto>

    /** GET /api/redpackets/{id}?userId= - lazy refund on first read after expiry. */
    suspend fun redPacket(packetId: String): Result<RedPacketDetailDto>

    /** POST /api/redpackets/{id}/grab - atomic; grab requires network (honest fail offline). */
    suspend fun grabRedPacket(packetId: String): Result<RedPacketGrabResultDto>

    /** GET /api/conversations/{id}/whiteboard?since= - since=null → full snapshot. */
    /** Account-bound durable queue for the active board surface. */
    suspend fun loadWhiteboardDraft(conversationId: String, ownerId: String): List<WhiteboardStrokePostDto> = error("Draft store unavailable")
    suspend fun updateWhiteboardDraft(conversationId: String, ownerId: String, transform: (List<WhiteboardStrokePostDto>) -> List<WhiteboardStrokePostDto>): List<WhiteboardStrokePostDto> = error("Draft store unavailable")
    suspend fun whiteboard(conversationId: String, since: Long?): Result<WhiteboardPageDto>

    /** POST strokes (≤40/call, 2..500 pts, 0..1 coords). */
    suspend fun postWhiteboardStrokes(conversationId: String, strokes: List<WhiteboardStrokePostDto>): Result<WhiteboardPostResultDto>

    /** Undo the caller's latest stroke. */
    suspend fun undoWhiteboardStroke(conversationId: String): Result<WhiteboardUndoResultDto>

    /** Clear the board (resetAt watermark). */
    suspend fun clearWhiteboard(conversationId: String): Result<WhiteboardClearResultDto>

    fun boundWhiteboard(room: String): PulseRepository? = null
    suspend fun undoReviewedWhiteboard(conversationId: String, strokeId: String, resetAt: Long): Result<WhiteboardUndoResultDto> =
        Result.failure(UnsupportedOperationException("Reviewed whiteboard undo is unavailable."))
    suspend fun clearReviewedWhiteboard(conversationId: String, version: Long, resetAt: Long): Result<WhiteboardClearResultDto> =
        Result.failure(UnsupportedOperationException("Reviewed whiteboard clear is unavailable."))

    fun boundKanban(room: String): PulseRepository? = null
    suspend fun editReviewedKanban(card: KanbanCardDto, title: String? = null, column: String? = null,
        assigneeId: String? = null, clearAssignee: Boolean = false, position: Long? = null): Result<KanbanCardDto> =
        Result.failure(UnsupportedOperationException("Reviewed task editing is unavailable."))
    suspend fun deleteReviewedKanban(card: KanbanCardDto): Result<Unit> =
        Result.failure(UnsupportedOperationException("Reviewed task deletion is unavailable."))

    /** GET board - cards ordered column → position → createdAt. */
    suspend fun kanbanBoard(conversationId: String): Result<KanbanPageDto>

    /** POST card (or message→card when messageId is set). */
    suspend fun createKanbanCard(conversationId: String, title: String?, column: String?, assigneeId: String?, messageId: String?): Result<KanbanCardDto>

    /** PATCH card - move/rename/reassign (position null on column change = move-to-end). */
    suspend fun updateKanbanCard(cardId: String, title: String?, column: String?, assigneeId: String?, clearAssignee: Boolean, position: Long?): Result<KanbanCardDto>

    /** DELETE card - creator OR group admin. */
    suspend fun deleteKanbanCard(cardId: String): Result<Unit>

    /** GET events - upcoming asc then past desc, ≤50. */
    suspend fun events(conversationId: String): Result<EventsPageDto>
    suspend fun eventsPage(conversationId: String, cursor: String?): Result<EventsPageDto> =
        Result.failure(UnsupportedOperationException("Event history is unavailable."))

    /** POST event (creator does NOT auto-RSVP). */
    suspend fun createEvent(conversationId: String, title: String, startsAtIso: String, description: String?, location: String?): Result<GroupEventDto>

    /** DELETE event - creator OR group admin. */
    suspend fun deleteEvent(eventId: String): Result<Unit>

    /** RSVP going|maybe|no - upsert-move, no socket. */
    suspend fun rsvpEvent(eventId: String, status: String): Result<RsvpResultDto>

    /** Check-in - window startsAt−15 min…+2 h, +15 XP, idempotent. */
    suspend fun checkinEvent(eventId: String): Result<CheckinResultDto>

    /** GET /api/reminders[?due=1]. */
    suspend fun reminders(dueOnly: Boolean): Result<RemindersPageDto>

    /** POST reminder - remindAt ISO future ≤90 d; schedules the local notification. */
    suspend fun createReminder(conversationId: String, messageId: String?, note: String?, remindAtIso: String): Result<ReminderItemDto>

    /** PATCH reminder - owner-only resolve (due loop calls after the nudge). */
    fun reminderDeliveryOwner(): app.pulse.domain.notify.ReminderOwner? = null
    /** Background delivery acknowledgement must not remove the just-posted alert. */
    suspend fun acknowledgeReminderDelivery(reminderId: String): Result<ReminderResolveDto> = resolveReminder(reminderId)
    suspend fun resolveReminder(reminderId: String): Result<ReminderResolveDto>

    /** DELETE reminder - owner-only cancel (also unschedules the local notification). */
    suspend fun deleteReminder(reminderId: String): Result<Unit>

    // R1-W2A - quick phrases (F-MS-29)

    /** GET /api/users/{viewerId}/phrases - the composer quick-phrase rail (position asc). */
    fun boundQuickPhrases(): PulseRepository? = null
    suspend fun editPhrase(phrase: QuickPhrase, text: String): Result<QuickPhrase> =
        Result.failure(UnsupportedOperationException("Quick phrase editing is unavailable."))
    suspend fun deleteReviewedPhrase(phrase: QuickPhrase): Result<Unit> =
        Result.failure(UnsupportedOperationException("Reviewed phrase deletion is unavailable."))

    suspend fun phrases(): Result<List<QuickPhrase>>

    /** POST /api/users/{viewerId}/phrases { text } - server caps 12 rows × 120 chars. */
    suspend fun addPhrase(text: String): Result<QuickPhrase>

    /** DELETE /api/users/{viewerId}/phrases?phraseId= - owner-guarded. */
    suspend fun deletePhrase(phraseId: String): Result<Unit>

    // R1-W2F - F-MD-06 translation

    /**
     * POST /api/messages/{id}/translate { userId, lang? } - the server's LLM
     * result is persisted per language (translate/route.ts) and the mapped
     * fresh row carries it; the translated TEXT for the default language
     * ("en") is returned. Re-translating the same message is a cheap server
     * cache hit; 4xx/502 copy is honest ("Deleted messages cannot be…").
     */
    suspend fun translateMessage(messageId: String): Result<String>

    // R1-W2F - F-FX-05 per-conversation themes (`chat.convThemes`)

    /**
     * Live per-conversation theme overrides, keyed by conversationId - the
     * device-side mirror of the web `chat.convThemes` prefs blob, LRU-capped
     * at [ConvTheme.MAX_MAP_ENTRIES]. Missing id = follows the global default.
     */
    val convThemes: Flow<Map<String, ConvTheme>>

    /**
     * Upsert ONE conversation's theme override (null = clear it - the room
     * falls back to the global Appearance default). Persists LOCALLY through
     * the same DataStore prefs mechanism as the Wave-8 rendering prefs.
     */
    suspend fun setConvTheme(conversationId: String, theme: ConvTheme?)

    suspend fun refreshConvTheme(conversationId: String): Result<app.pulse.domain.model.ConvThemeReview> =
        Result.failure(IllegalStateException("Chat theme could not be confirmed."))

    suspend fun setReviewedConvTheme(conversationId: String, value: ConvTheme?,
        reviewed: app.pulse.domain.model.ConvThemeReview): Result<app.pulse.domain.model.ConvThemeReview> =
        Result.failure(IllegalStateException("Review the current chat theme first."))

    suspend fun retryReviewedConvTheme(reviewed: app.pulse.domain.model.ConvThemeReview): Result<app.pulse.domain.model.ConvThemeReview> =
        Result.failure(IllegalStateException("No unconfirmed change for this chat."))

    /** POST /api/games - carrier message `kind=game` is upserted locally. */
    suspend fun createGame(conversationId: String, opponentId: String?): Result<GameMatchCreateResultDto>

    /** GET /api/games?conversationId= - newest 25. */
    suspend fun games(conversationId: String): Result<GamesPageDto>

    /** GET /api/games/{id}. */
    suspend fun game(matchId: String): Result<GameDetailDto>

    /** POST move {cell 0..8} - 409s surface verbatim. */
    fun boundRoomGames(): PulseRepository? = null
    suspend fun moveReviewedGame(matchId: String, cell: Int, expected: Long?): Result<GameDetailDto> = gameMove(matchId, cell)
    suspend fun joinReviewedGame(matchId: String, expected: Long?): Result<GameDetailDto> = joinGame(matchId)
    suspend fun gameMove(matchId: String, cell: Int): Result<GameDetailDto>

    /** POST join - first-come O seat. */
    suspend fun joinGame(matchId: String): Result<GameDetailDto>

    /** POST /api/tournaments - carrier message `kind=tournament` is upserted locally. */
    suspend fun createTournament(conversationId: String, name: String): Result<TournamentCreateResultDto>

    /** GET /api/tournaments?conversationId= - newest 5. */
    suspend fun tournaments(conversationId: String): Result<TournamentsPageDto>

    /** GET /api/tournaments/{id} - standings. */
    suspend fun tournament(tournamentId: String): Result<TournamentSummaryDto>

    /** PATCH finish - creator/admin, idempotent. */
    suspend fun closeReviewedTournament(tournamentId: String, expected: Long?): Result<TournamentSummaryDto> =
        finishTournament(tournamentId)
    suspend fun joinReviewedTournament(tournamentId: String, expected: Long?): Result<TournamentJoinResultDto> =
        joinTournament(tournamentId)
    suspend fun finishTournament(tournamentId: String): Result<TournamentSummaryDto>

    /** POST join - idempotent upsert. */
    suspend fun joinTournament(tournamentId: String): Result<TournamentJoinResultDto>

    /** GET /api/leaderboard - room-scoped when conversationId set, else global top 50. */
    suspend fun leaderboard(conversationId: String?): Result<LeaderboardPageDto>

    /** GET /api/hub/wallet - wallet + ledger (≤30). */
    suspend fun wallet(): Result<WalletPageDto>

    /** POST check-in - 409 'Already checked in today.' surfaces verbatim. */
    suspend fun checkinWallet(): Result<CheckinWalletResultDto>

    /** POST transfer - @handle, integer PC. */
    suspend fun transferCoins(toUsername: String, amount: Long, note: String?): Result<TransferResultDto>

    /** GET swap rates + real stats. */
    suspend fun swapRates(): Result<SwapPageDto>

    /** POST swap pc2gem|gem2pc. */
    suspend fun swap(direction: String, amount: Long): Result<SwapResultDto>

    /** GET personal tasks (doing → todo → done). */
    fun boundPersonalTasks(): PulseRepository? = null
    suspend fun updateReviewedHubTask(task: HubTaskDto, title: String?, status: String?): Result<HubTaskDto> =
        updateHubTask(task.id, title, status)
    suspend fun deleteReviewedHubTask(task: HubTaskDto): Result<Unit> = deleteHubTask(task.id)
    suspend fun hubTasks(): Result<HubTasksPageDto>

    /** POST task. */
    suspend fun createHubTask(title: String, status: String?): Result<HubTaskDto>

    /** PATCH task (owner-only). */
    suspend fun updateHubTask(taskId: String, title: String?, status: String?): Result<HubTaskDto>

    /** DELETE task (owner-only). */
    suspend fun deleteHubTask(taskId: String): Result<Unit>

    /** GET market board (open + own listings ≤60). Section 11 item 3: a
     *  non-null limit or cursor switches to the bounded board page and the
     *  receipt carries {hasMore, nextCursor}; legacy reads keep the bare shape. */
    suspend fun market(limit: Int? = null, cursor: String? = null): Result<MarketPageDto>

    /** POST listing - Section 11 item 4: the identity is journaled BEFORE the
     *  POST and replays with the SAME clientId; a 200 replayed:true receipt is
     *  the SAME confirmed listing, never a duplicate. */
    suspend fun createListing(title: String, description: String?, price: Long): Result<MarketListingDto>

    /** POST buy - atomic debit/credit; returns the fresh wallet. */
    suspend fun buyListing(listingId: String): Result<MarketBuyResultDto>

    /** GET /api/hub/logs - ≤80, optional kind filter. */
    suspend fun hubLogs(limit: Int, kind: String?): Result<HubLogsPageDto>

    /** GET install state for one app (fan-out drives My apps). */
    suspend fun appInstallState(appId: String): Result<AppInstallStateDto>

    /** Section 11 item 6 - ONE batch snapshot for the whole catalog:
     *  GET /api/hub/apps/installs → { appVersion:2, userId, installsRev, apps }.
     *  Installation scans stop paying one request per app. */
    suspend fun appInstalls(): Result<AppInstallsBatchDto>

    /** POST install/connect - idempotent. Section 11 item 8: the connect
     *  identity is journaled BEFORE the wire and replays with the SAME
     *  clientId; a replayed receipt is an acknowledgement, not a duplicate. */
    suspend fun installApp(appId: String): Result<AppInstallResultDto>

    /** DELETE install - hard remove. Journaled + replayed like the connect
     *  route (Section 11 item 8, kind "app-disconnect"). */
    suspend fun uninstallApp(appId: String): Result<AppInstallResultDto>

    /** GET app community - null conversation when none exists yet. */
    suspend fun appCommunity(appId: String): Result<AppCommunityDto>

    /** POST join community - auto-provisions the group; founder = admin. */
    suspend fun joinAppCommunity(appId: String): Result<AppCommunityDto>

    // Wave 7 offline caches (story_cache precedent)

    /** Last good wallet page from the local snapshot cache, or null. */
    suspend fun cachedWallet(): WalletPageDto?

    /** Last good hub tasks page from the local snapshot cache, or null. */
    suspend fun cachedHubTasks(): HubTasksPageDto?

    /** Last good reminders page from the local snapshot cache, or null. */
    suspend fun cachedReminders(): RemindersPageDto?
}

/** An app-owned temporary copy, granted to another app only at the explicit hand-off. */
data class ChatDocumentCopy(
    val path: String, val mime: String, val byteLength: Long, val digest: String,
    val reviewedAtElapsedMs: Long, val expiresAtEpochMs: Long?,
) {
    fun discard() {
        val file = java.io.File(path)
        val parent = file.parentFile ?: return
        if (parent.name.startsWith("chatdoc-") || parent.name.startsWith("chataudio-")) { file.delete(); parent.delete() }
    }
}


/** A photo can be shown only by the exact signed presentation that fetched it. */
class ViewedOncePhoto(
    val message: Message,
    val bytes: ByteArray,
    private val stillOwned: () -> Boolean,
) {
    fun isCurrent(): Boolean = stillOwned() && !message.isDeleted &&
        (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
}
