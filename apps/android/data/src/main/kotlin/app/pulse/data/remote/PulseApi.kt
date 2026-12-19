package app.pulse.data.remote

import app.pulse.protocol.checkedAsDetail
import app.pulse.protocol.validateSavedState

import app.pulse.protocol.objectPayloadText
import app.pulse.protocol.GamePayloadDto
import app.pulse.protocol.TournamentPayloadDto

import kotlinx.coroutines.ensureActive
import app.pulse.core.PulseEndpoints
import app.pulse.core.result.PulseResult
import app.pulse.protocol.BlockedPageDto
import app.pulse.protocol.BlockStateDto
import app.pulse.protocol.CallLogCreatedDto
import app.pulse.protocol.CallLogsPageDto
import app.pulse.protocol.CallLogItemDto
import app.pulse.protocol.ChannelCreatedDto
import app.pulse.protocol.ChannelsPageDto
import app.pulse.protocol.ChatMessageDto
import app.pulse.protocol.AppCommunityDto
import app.pulse.protocol.AppInstallResultDto
import app.pulse.protocol.AppInstallStateDto
import app.pulse.protocol.AppInstallsBatchDto
import app.pulse.protocol.AiRecapDto
import app.pulse.protocol.AutomationEnvelopeDto
import app.pulse.protocol.AutomationsPageDto
import app.pulse.protocol.CheckinResultDto
import app.pulse.protocol.CheckinWalletResultDto
import app.pulse.protocol.EventsPageDto
import app.pulse.protocol.GameDetailDto
import app.pulse.protocol.GameMatchCreateResultDto
import app.pulse.protocol.GamesPageDto
import app.pulse.protocol.GroupEventDto
import app.pulse.protocol.GroupCallStatePayload
import app.pulse.protocol.GroupMutationAckDto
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
import app.pulse.protocol.PhrasesPageDto
import app.pulse.protocol.PhraseEnvelopeDto
import app.pulse.protocol.RedPacketCreateResultDto
import app.pulse.protocol.RedPacketDetailDto
import app.pulse.protocol.RedPacketGrabResultDto
import app.pulse.protocol.RedPacketStubDto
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
import app.pulse.protocol.WhiteboardStrokeDto
import app.pulse.protocol.WhiteboardStrokePostDto
import app.pulse.protocol.decodePollDto
import app.pulse.protocol.WhiteboardUndoResultDto
import app.pulse.protocol.ConversationSummaryDto
import app.pulse.protocol.ConversationsPageDto
import app.pulse.protocol.FolderDto
import app.pulse.protocol.FoldersPageDto
import app.pulse.protocol.FullUserDto
import app.pulse.protocol.HandleRegistryDto
import app.pulse.protocol.InviteEnvelopeDto
import app.pulse.protocol.InviteCodeDto
import app.pulse.protocol.InviteJoinResultDto
import app.pulse.protocol.InvitePreviewDto
import app.pulse.protocol.MentionsPageDto
import app.pulse.protocol.MembersAddedDto
import app.pulse.protocol.MessagesPageDto
import app.pulse.protocol.OkDto
import app.pulse.protocol.PulseJson
import app.pulse.protocol.PinnedPageDto
import app.pulse.protocol.ReportAckDto
import app.pulse.protocol.ReportReasonsPageDto
import app.pulse.protocol.SavedPageDto
import app.pulse.protocol.SavedToggleDto
import app.pulse.protocol.SafetyStateDto
import app.pulse.protocol.ScheduledItemDto
import app.pulse.protocol.ScheduledItemEnvelopeDto
import app.pulse.protocol.ScheduledPageDto
import app.pulse.protocol.SearchPageDto
import app.pulse.protocol.SlowModeAckDto
import app.pulse.protocol.StatsEnvelopeDto
import app.pulse.protocol.StoriesPageDto
import app.pulse.protocol.StoryCreatedDto
import app.pulse.protocol.StoryViewAckDto
import app.pulse.protocol.StoryViewersDto
import app.pulse.protocol.ScreenPrivacyAckDto
import app.pulse.protocol.SubscribeAckDto
import app.pulse.protocol.ThreadPageDto
import app.pulse.protocol.WebhookDto
import app.pulse.protocol.WebhookMutationDto
import app.pulse.protocol.WebhooksPageDto
import app.pulse.protocol.TopicDto
import app.pulse.protocol.TopicsPageDto
import app.pulse.protocol.TranscribeResultDto
import app.pulse.protocol.UnsubscribeAckDto
import app.pulse.protocol.UploadResultDto
import app.pulse.protocol.UserDto
import app.pulse.protocol.UserAuthEnvelopeDto
import app.pulse.protocol.SettingsEnvelopeDto
import app.pulse.protocol.WirePulsePrefs
import app.pulse.protocol.toPatchJson
import app.pulse.protocol.decodeSettingsEnvelope
import app.pulse.protocol.settingsFields
import app.pulse.protocol.UserEnvelopeDto
import app.pulse.protocol.UsernameCheckDto
import app.pulse.protocol.UsersPageDto
import app.pulse.protocol.UserStatsDto
import app.pulse.protocol.VerifyAckDto
import app.pulse.protocol.VoiceTranscriptResultDto
import app.pulse.protocol.unwrapOrRoot
import io.ktor.client.HttpClient
import io.ktor.client.plugins.HttpTimeout
import io.ktor.client.plugins.timeout
import io.ktor.client.request.delete
import io.ktor.client.request.get
import io.ktor.client.request.prepareGet
import io.ktor.client.request.patch
import io.ktor.client.request.post
import io.ktor.client.request.put
import io.ktor.client.request.header
import io.ktor.client.request.head
import io.ktor.client.request.setBody
import io.ktor.client.statement.readBytes
import io.ktor.client.statement.bodyAsText
import io.ktor.client.statement.bodyAsChannel
import io.ktor.http.ContentType
import io.ktor.http.HttpHeaders
import io.ktor.http.contentType
import io.ktor.http.isSuccess
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.buildJsonArray
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put

/**
 * Ktor REST client - REAL wiring to the Next.js API (gateway :81 in dev).
 * The API identifies the caller with `userId` params (same as the web client);
 * every method maps failures onto PulseResult kinds identical to iOS.
 *
 * Wave 8 - session tokens: every request carries
 * `Authorization: Bearer <token>` when the [bearerToken] provider hands back
 * a credential (server-side optional-verify: no header = accepted for the
 * web-migration window, present-but-invalid = 401). A 401 response invokes
 * [onAuthInvalid] so the store layer clears the rotated credential and the
 * app surfaces the honest re-login path.
 */
private const val OFFLINE_COPY =
    "No gateway configured - set your server in Profile → Connection."

class PulseApi(
    private val http: HttpClient,
    /** Current session credential - null = ride header-less (web migration window). */
    private val bearerToken: () -> String? = { null },
    /** Invoked only by an exact signed credential-retirement confirmation. */
    private val onAuthInvalid: (String?) -> Unit = {},
    private val gateway: () -> String = { PulseEndpoints.gatewayHttpUrl },
    /** A generic 401 only schedules verification of the original signed scope. */
    private val onAuthHint: () -> Unit = {},
) {
    private fun url(path: String): String = gateway().trimEnd('/') + if (path.startsWith("/")) path else "/$path"

    internal fun recoveryGateway(): String = gateway().trimEnd('/')
    internal suspend fun attachOnboardingAvatar(origin:String,token:String,owner:String,dataUrl:String):Boolean {
        val scopedHttp=http.config{followRedirects=false}
        try {
            val scoped=PulseApi(scopedHttp,bearerToken={token},gateway={origin})
            val clientKey=java.util.UUID.randomUUID().toString()
            val media=when(val result=scoped.uploadMedia(dataUrl,clientKey)){
                is PulseResult.Success->result.value.filePath ?: return false
                is PulseResult.Failure->return false
            }
            if(!Regex("[a-f0-9]{32}\\.jpg").matches(media))return false
            val path="/api/uploads/"+media
            val result=scoped.patchUser(owner,jsonOf("avatar" to path,"clientId" to clientKey))
            val receipt=when(result){
                is PulseResult.Success->result.value
                is PulseResult.Failure->return false
            }
            return receipt.user.id==owner&&receipt.user.avatar==path
        } finally {scopedHttp.close()}
    }

    /**
     * Honest offline-first gate. With NO configured gateway, `PulseEndpoints.http`
     * returns a bare relative path - and Ktor's URLBuilder resolves that against
     * its implicit `http://localhost` default (ktor-http URLBuilder host default),
     * so OkHttp fires a cleartext request at the PHONE ITSELF and Android's
     * network security policy blocks it: the "CLEARTEXT communication to
     * localhost not permitted" field report on the Home inbox. The request is
     * never fired now - users get actionable copy instead of a policy dump.
     * The security policy is untouched (cleartext stays blocked); the accidental
     * request is what's removed.
     */
    private val offlineFailure: PulseResult.Failure =
        PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, OFFLINE_COPY)

    private suspend fun <T> get(path: String, parse: (String) -> T): PulseResult<T> = get(path, false, parse = parse)

    private suspend fun <T> get(path: String, fresh: Boolean, notifyAuthFailure: Boolean = true,
        parse: (String) -> T): PulseResult<T> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.get(url(path)) {
                authHeader()
                if (fresh) header(HttpHeaders.CacheControl, "no-cache, no-store")
            }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) PulseResult.Success(parse(text))
            else failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date], notifyAuthFailure)
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "bad payload: ${e.message}")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    private suspend fun <T> post(
        path: String,
        body: JsonObject?,
        /** Per-request requestTimeout override (Ktor 2 `timeout {}` extension) - null = plugin default. */
        timeoutMillis: Long? = null,
        boundOrigin: String? = null,
        boundCredential: String? = null,
        notifyAuthFailure: Boolean = true,
        signInPlatform: String? = null,
        noStore: Boolean = false,
        parse: ((String) -> T)? = null,
    ): PulseResult<T> {
        val target = if (boundOrigin == null) {
            if (gateway().isBlank()) return offlineFailure
            url(path)
        } else {
            if (boundOrigin.isBlank() || gateway().trimEnd('/') != boundOrigin ||
                boundCredential.isNullOrBlank() || bearerToken() != boundCredential
            ) return PulseResult.Failure(PulseResult.Failure.Kind.FORBIDDEN, "Return to the original signed-in gateway.")
            boundOrigin + path
        }
        return try {
            val res = http.post(target) {
                contentType(ContentType.Application.Json)
                if (body != null) setBody(body.toString())
                if (timeoutMillis != null) timeout { requestTimeoutMillis = timeoutMillis }
                if (signInPlatform != null) header("X-Anuxeve-Sign-In-Platform", signInPlatform)
                if (noStore) header(HttpHeaders.CacheControl, "no-cache, no-store")
                if (boundCredential == null) authHeader()
                else header(HttpHeaders.Authorization, "Bearer $boundCredential")
            }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                @Suppress("UNCHECKED_CAST")
                PulseResult.Success((parse?.invoke(text) ?: Unit) as T)
            } else {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date], notifyAuthFailure)
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "The gateway acknowledgement could not be decoded; the action may have completed")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    /**
     * PATCH verb - the conversation flag routes (pin/mute/archive/mark-unread) are
     * PATCH on the wire; POST was the N3-era wrong verb (spec §14 transport fixes).
     */
    private suspend fun <T> patch(path: String, body: JsonObject?, parse: ((String) -> T)? = null): PulseResult<T> =
        patchWhenAllowed(path, body, null, parse)

    private suspend fun <T> patchWhenAllowed(path: String, body: JsonObject?, mayDispatch: (() -> Boolean)?,
        parse: ((String) -> T)?): PulseResult<T> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.patch(url(path)) {
                contentType(ContentType.Application.Json)
                if (body != null) setBody(body.toString())
                authHeader()
                if (mayDispatch?.invoke() == false)
                    throw kotlinx.coroutines.CancellationException("The Worldwide boost visit ended before dispatch")
            }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                @Suppress("UNCHECKED_CAST")
                PulseResult.Success((parse?.invoke(text) ?: Unit) as T)
            } else {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "The gateway did not confirm the change; refresh before retrying")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    /**
     * Wave 8 - attach `Authorization: Bearer <token>` when a credential is
     * present. The server's optional-verify proxy accepts header-less calls
     * (web migration window) but rejects PRESENT-but-invalid tokens with 401,
     * so we attach only when the store actually holds a token.
     */
    private fun io.ktor.client.request.HttpRequestBuilder.authHeader() {
        bearerToken()?.let { header(HttpHeaders.Authorization, "Bearer $it") }
    }

    /**
     * HTTP failure → Failure with the body's error/code/suggestion intact -
     * the onboarding username_taken flow needs the server's suggestion to
     * survive the trip (web parity: createUserRequest in onboarding-screen.tsx).
     */
    private fun failureOf(status: Int, body: String, retryHeader: String? = null, serverDate: String? = null,
        notifyAuthFailure: Boolean = true): PulseResult.Failure {
        var message: String? = body.take(300)
        var code: String? = null
        var suggestion: String? = null
        var retryAfter: Int? = null
        var receiptClientId: String? = null
        var deletionRefusal:app.pulse.core.result.DeleteItemRefusal?=null
        var storyUploadExpiry: app.pulse.core.result.StoryUploadExpiry? = null
        var profileAudioExpiry: app.pulse.core.result.ProfileAudioExpiry? = null
        var readRetirement: app.pulse.core.result.ReadRetirement? = null
        var groupCallRetirement: app.pulse.core.result.GroupCallAdmissionRetirement? = null
        try {
            val json = PulseJson.parseToJsonElement(body)
            if (json is JsonObject) {
                val deleteProof=json["deletionRefusal"] as? JsonObject
                if(deleteProof!=null && deleteProof["version"]==JsonPrimitive(1)){
                    val fields=listOf("ownerId","roomId","messageId","reason").map{
                        (deleteProof[it] as? JsonPrimitive)?.takeIf{v->v.isString}?.content
                    }
                    if(fields.all{it!=null})deletionRefusal=app.pulse.core.result.DeleteItemRefusal(
                        requireNotNull(fields[0]),requireNotNull(fields[1]),requireNotNull(fields[2]),requireNotNull(fields[3]))
                }
                val expiry = json["storyUploadExpiry"] as? JsonObject
                if (expiry?.get("version") == JsonPrimitive(1)) {
                    fun field(key: String) = (expiry?.get(key) as? JsonPrimitive)?.takeIf { it.isString }?.content
                    val owner = field("ownerId")
                    val path = field("path")
                    val mime = field("mediaType")
                    if (owner != null && path != null && mime != null) {
                        storyUploadExpiry = app.pulse.core.result.StoryUploadExpiry(owner, path, mime,
                            field("uploadKey"), field("digest"), field("publicationId"))
                    }
                }
                val audioExpiry = json["profileAudioExpiry"] as? JsonObject
                if (audioExpiry != null && audioExpiry["version"] == JsonPrimitive(1)) {
                    val fields = listOf("ownerId", "path", "mediaType", "uploadKey", "digest").map {
                        (audioExpiry[it] as? JsonPrimitive)?.takeIf { value -> value.isString }?.content
                    }
                    if (fields.all { it != null }) profileAudioExpiry = app.pulse.core.result.ProfileAudioExpiry(
                        requireNotNull(fields[0]), requireNotNull(fields[1]), requireNotNull(fields[2]),
                        requireNotNull(fields[3]), requireNotNull(fields[4]))
                }
                val retirement = json["readRetirement"] as? JsonObject
                val keys = listOf("userId", "conversationId", "messageId", "readIntent")
                if (retirement != null && retirement["version"] == JsonPrimitive(1) && keys.all {
                    (retirement[it] as? JsonPrimitive)?.isString == true
                }) {
                    val values = keys.map { (retirement[it] as JsonPrimitive).content }
                    readRetirement = app.pulse.core.result.ReadRetirement(1, values[0], values[1], values[2], values[3])
                }
                (json["error"] as? kotlinx.serialization.json.JsonPrimitive)?.let {
                    if (it.isString) message = it.content
                }
                (json["code"] as? kotlinx.serialization.json.JsonPrimitive)?.let {
                    if (it.isString) code = it.content
                }
                if (status == 410 && code == "group_call_admission_retired") {
                    val proof = json["retirement"] as? JsonObject
                    val scope = listOf("ownerId", "conversationId", "callId", "joinAttemptId", "reason")
                    if (proof != null && proof["version"] == JsonPrimitive(1) && scope.all {
                        (proof[it] as? JsonPrimitive)?.isString == true
                    }) {
                        val after = (proof["requestedAfter"] as? JsonPrimitive)?.takeUnless { it.isString }?.content?.toLongOrNull()
                        if (after != null && after >= 0L) {
                            val fields = scope.map { (proof[it] as JsonPrimitive).content }
                            groupCallRetirement = app.pulse.core.result.GroupCallAdmissionRetirement(
                                fields[0], fields[1], fields[2], fields[3], after, fields[4],
                            )
                        }
                    }
                }
                (json["suggestion"] as? kotlinx.serialization.json.JsonPrimitive)?.let {
                    if (it.isString) suggestion = it.content
                }
                (json["clientId"] as? kotlinx.serialization.json.JsonPrimitive)?.let {
                    if (it.isString) receiptClientId = it.content
                }
                // R44 slow mode - the 429 body carries { error, retryAfter } and a
                // Retry-After header (same value). The body wins (web parity).
                (json["retryAfter"] as? kotlinx.serialization.json.JsonPrimitive)?.let {
                    retryAfter = runCatching { it.content.toInt() }.getOrNull()
                }
            }
        } catch (_: Exception) {
            // non-JSON body - keep the raw text as the message
        }
        // Resource/edge refusals are not authoritative session state.
        if (status == 401 && notifyAuthFailure) onAuthHint()
        retryAfter = listOfNotNull(retryAfter?.takeIf { it > 0 }, retryAfterSeconds(retryHeader, serverDate)).maxOrNull()
        val base = PulseResult.fromHttp(status, message)
        return base.copy(code = code, suggestion = suggestion, status = status, retryAfter = retryAfter, receiptClientId = receiptClientId, readRetirement = readRetirement, storyUploadExpiry = storyUploadExpiry, deletionRefusal=deletionRefusal, profileAudioExpiry=profileAudioExpiry, groupCallRetirement=groupCallRetirement)
    }

    // Only an explicit service marker selects the new transport. An
    // unreachable gateway is unknown, not proof that it is the old relay.
    suspend fun readUpdates(owner: String, window: app.pulse.protocol.UpdateWindow): PulseResult<app.pulse.protocol.UpdatePage> =
        get("/api/v2/updates/feed?" + window.query(), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.UpdatePage.serializer(), it).checked(owner, window)
        }

    internal suspend fun readProfilePosts(window: app.pulse.protocol.ProfilePostWindow): PulseResult<app.pulse.protocol.ProfilePostPage> =
        get(window.path(), fresh = true) { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.ProfilePostPage.serializer(), raw).checked(window)
        }

    suspend fun updatesWaiting(owner:String,head:String): PulseResult<app.pulse.protocol.UpdateFreshness> {
        require(head.isEmpty() || Regex("[A-Za-z0-9_-]{1,128}").matches(head))
        return get("/api/v2/updates/feed/freshness"+(if(head.isEmpty()) "" else "?head="+head),fresh=true) {
            PulseJson.decodeFromString(app.pulse.protocol.UpdateFreshness.serializer(),it).also { proof ->
                require(proof.viewerId==owner && proof.head==head && proof.count in 0..99 && (!proof.hasMore || proof.count==99))
            }
        }
    }
    suspend fun markUpdate(owner: String, postId: String, signal: app.pulse.protocol.UpdateSignal, enabled: Boolean): PulseResult<Unit> {
        require(Regex("[A-Za-z0-9_-]{1,128}").matches(postId))
        return put("/api/v2/updates/posts/$postId/signals/${signal.wire}?receipt=1", buildJsonObject { put("enabled", enabled) }) { raw ->
            val proof = PulseJson.decodeFromString(app.pulse.protocol.UpdateSignalReceipt.serializer(), raw)
            require(proof.viewerId == owner && proof.postId == postId && proof.signal == signal.wire && proof.enabled == enabled)
        }
    }

    suspend fun reviewRisingUpdates(owner:String,r:app.pulse.protocol.UpdateTrendRequest):PulseResult<app.pulse.protocol.UpdateTrendPage>{
        require(owner.isNotBlank() && r.valid())
        return post("/api/v2/updates/trends/review",buildJsonObject{put("requestId",r.requestId);put("language",r.language);put("topic",r.topic);put("cursor",r.cursor);put("openId",r.openId)},noStore=true){raw->
            PulseJson.decodeFromString(app.pulse.protocol.UpdateTrendPage.serializer(),raw).checked(owner,r)
        }
    }
    suspend fun searchPublicUpdates(owner:String,request:app.pulse.protocol.UpdateSearchRequest):PulseResult<app.pulse.protocol.UpdateSearchPage>{
        require(request.valid())
        return post("/api/v2/updates/search/review",buildJsonObject{
            put("query",request.query);put("requestId",request.requestId);put("cursor",request.cursor);put("openId",request.openId)
        },timeoutMillis=6000){raw->PulseJson.decodeFromString(app.pulse.protocol.UpdateSearchPage.serializer(),raw).checked(owner,request)}
    }
    suspend fun readUpdateManaged(owner:String,kind:app.pulse.protocol.UpdateRelationKind,after:String?,revision:Long?):PulseResult<app.pulse.protocol.UpdateManagedPage>{
        require((after==null)==(revision==null) && (after==null || Regex("[A-Za-z0-9_-]{1,128}").matches(after)) && (revision==null || revision>=0))
        val suffix=if(after==null)"" else "&after="+after+"&revision="+revision
        return get("/api/v2/updates/"+kind.path+"?receipt=1"+suffix,fresh=true){raw->
            PulseJson.decodeFromString(app.pulse.protocol.UpdateManagedPage.serializer(),raw).checked(owner,kind,after,revision)
        }
    }
    suspend fun removeUpdateManaged(owner:String,kind:app.pulse.protocol.UpdateRelationKind,page:app.pulse.protocol.UpdateManagedPage,entry:app.pulse.protocol.UpdateManagedAccount):PulseResult<Unit>{
        require(page.viewerId==owner && page.relationship==kind.wire && page.items.contains(entry) && entry.authorId!=owner && Regex("[A-Za-z0-9_-]{1,128}").matches(entry.authorId))
        return put("/api/v2/updates/"+kind.path+"/"+entry.authorId+"?manage=1",buildJsonObject{
            put("expected",buildJsonObject{put("viewerId",owner);put("authorId",entry.authorId);put("relationship",kind.wire);put("revision",page.revision)});put("enabled",false)
        }){raw->require(PulseJson.decodeFromString(app.pulse.protocol.UpdateManagedReceipt.serializer(),raw).verified(owner,kind,entry,page))}
    }
    suspend fun readUpdateFollow(owner:String,t:app.pulse.protocol.UpdateFollowTarget):PulseResult<app.pulse.protocol.UpdateFollowCard>{
        require(t.valid(owner))
        return get("/api/v2/updates/following/"+t.authorId+"?post="+t.postId+"&role="+t.role,fresh=true){raw->
            PulseJson.decodeFromString(app.pulse.protocol.UpdateFollowCard.serializer(),raw).checked(owner,t)
        }
    }
    suspend fun writeUpdateFollow(owner:String,t:app.pulse.protocol.UpdateFollowTarget,expected:app.pulse.protocol.UpdateFollowReview,enabled:Boolean):PulseResult<app.pulse.protocol.UpdateFollowReview>{
        expected.checked(owner,t)
        return put("/api/v2/updates/following/"+t.authorId+"?review=1&post="+t.postId+"&role="+t.role,buildJsonObject{
            put("enabled",enabled);put("expected",PulseJson.encodeToJsonElement(app.pulse.protocol.UpdateFollowReview.serializer(),expected))
        }){raw->PulseJson.decodeFromString(app.pulse.protocol.UpdateFollowReceipt.serializer(),raw).checked(owner,t,expected,enabled)}
    }
    suspend fun muteUpdateAuthor(owner:String,author:String,enabled:Boolean):PulseResult<Unit> {
        require(author!=owner && Regex("[A-Za-z0-9_-]{1,128}").matches(author))
        return put("/api/v2/updates/mutes/$author?receipt=1",buildJsonObject{put("enabled",enabled)}) {
            val proof=PulseJson.decodeFromString(app.pulse.protocol.UpdateRelationReceipt.serializer(),it)
            require(proof.viewerId==owner && proof.authorId==author && proof.relationship=="mute" && proof.enabled==enabled)
        }
    }
    suspend fun reviewUpdateMovie(owner:String,id:String):PulseResult<Unit>{
        require(Regex("[A-Za-z0-9_-]{1,128}").matches(id))
        if(gateway().isBlank())return offlineFailure
        return try{
            val r=http.head(url("/api/v2/updates/media/"+id)){
                authHeader();header(HttpHeaders.CacheControl,"no-cache, no-store");timeout{requestTimeoutMillis=4500}
            }
            if(r.status.value!=200) failureOf(r.status.value,"",r.headers[HttpHeaders.RetryAfter],r.headers[HttpHeaders.Date])
            else if(r.headers["X-Anuxeve-Update-Viewer"]!=owner || r.headers["X-Anuxeve-Update-Media"]!=id || r.headers["X-Anuxeve-Update-Variant"]!="original" ||
                r.headers[HttpHeaders.ContentType]?.substringBefore(';')!="video/mp4") PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Video unavailable.")
            else PulseResult.Success(Unit)
        }catch(e:kotlinx.coroutines.CancellationException){throw e}catch(_:Exception){offlineFailure}
    }
    suspend fun updateMovie(owner:String,id:String): PulseResult<ByteArray> {
        require(Regex("[A-Za-z0-9_-]{1,128}").matches(id))
        return downloadStoryBytes("/api/v2/updates/media/"+id,setOf("video/mp4"),
            confirmsBody={h,b-> h[HttpHeaders.ContentLength]?.toIntOrNull()==b.size}) { h->
            h["X-Anuxeve-Update-Media"]==id && h["X-Anuxeve-Update-Viewer"]==owner && h["X-Anuxeve-Update-Variant"]=="original" &&
                h[HttpHeaders.ContentLength]?.toIntOrNull()?.let{it in 1..(10*1024*1024)}==true
        }
    }
    suspend fun updatePicture(owner:String,id: String, mime: String, poster: Boolean): PulseResult<ByteArray> {
        require(Regex("[A-Za-z0-9_-]{1,128}").matches(id))
        val type = if (poster && mime == "video/mp4") "image/jpeg" else mime
        require(type == "image/jpeg" || type == "image/png")
        val path = "/api/v2/updates/media/$id" + (if (poster) "?variant=poster" else "")
        return downloadStoryBytes(path, setOf(type)) { headers ->
            headers["X-Anuxeve-Update-Media"]==id && headers["X-Anuxeve-Update-Viewer"]==owner &&
                headers["X-Anuxeve-Update-Variant"]==(if(poster)"poster" else "original")
        }
    }

    suspend fun readQuotedUpdate(owner:String,target:app.pulse.protocol.UpdateQuoteTarget):PulseResult<app.pulse.protocol.UpdateQuotedSource> =
        get(target.path(),fresh=true){raw->PulseJson.decodeFromString(app.pulse.protocol.UpdateQuoteRead.serializer(),raw).checked(owner,target)}

    suspend fun readUpdatePostTopics(owner:String):PulseResult<List<app.pulse.protocol.UpdateTopic>> =
        get("/api/v2/updates/topics?receipt=1",fresh=true){raw->
            PulseJson.decodeFromString(app.pulse.protocol.UpdatePostCatalog.serializer(),raw).checked(owner)
        }

    suspend fun readUpdateInterests(owner:String): PulseResult<app.pulse.protocol.UpdateInterests> =
        get("/api/v2/updates/interests?receipt=1",fresh=true){raw->
            PulseJson.decodeFromString(app.pulse.protocol.UpdateInterests.serializer(),raw).checked(owner)
        }

    suspend fun writeUpdateInterests(owner:String,expected:app.pulse.protocol.UpdateInterestReview,topics:Set<String>):PulseResult<app.pulse.protocol.UpdateInterestReview>{
        expected.checked(owner)
        val sorted=topics.sorted()
        expected.copy(topics=sorted).checked(owner)
        require(expected.revision<Long.MAX_VALUE)
        return put("/api/v2/updates/interests?receipt=1",buildJsonObject{
            put("expected",PulseJson.encodeToJsonElement(app.pulse.protocol.UpdateInterestReview.serializer(),expected))
            put("topics",JsonArray(sorted.map(::JsonPrimitive)))
        }){raw->PulseJson.decodeFromString(app.pulse.protocol.UpdateInterestReview.serializer(),raw).checked(owner).also{
            require(it.topics==sorted && it.revision==expected.revision+(if(sorted==expected.topics)0L else 1L))
        }}
    }

    suspend fun readUpdateActivity(owner:String,unread:Boolean,before:String?):PulseResult<app.pulse.protocol.UpdateActivityWindow>{
        require(before==null || before.toLongOrNull()?.let{it>0 && it.toString()==before}==true)
        return get("/api/v2/updates/activity?receipt=1&unread="+unread+(before?.let{"&before="+it}?:""),fresh=true){
            PulseJson.decodeFromString(app.pulse.protocol.UpdateActivityWindow.serializer(),it).checked(owner,unread,before)
        }
    }
    suspend fun readUpdateActivityDetail(owner:String,item:app.pulse.protocol.UpdateActivityEvent):PulseResult<app.pulse.protocol.UpdateActivityDetail>{
        require(item.valid(owner))
        return get("/api/v2/updates/activity/"+item.eventId,fresh=true){
            PulseJson.decodeFromString(app.pulse.protocol.UpdateActivityDetail.serializer(),it).checked(owner,item)
        }
    }
    suspend fun markUpdateActivityRead(owner:String,ids:Set<String>):PulseResult<List<String>>{
        val ordered=ids.sorted()
        require(ordered.size in 1..30 && ordered.all{Regex("[A-Za-z0-9_-]{1,128}").matches(it)})
        return put("/api/v2/updates/activity/read?receipt=1",buildJsonObject{put("eventIds",JsonArray(ordered.map(::JsonPrimitive)))}){
            PulseJson.decodeFromString(app.pulse.protocol.UpdateActivityReceipt.serializer(),it).checked(owner,ordered)
        }
    }
    suspend fun readFollowedReplyContext(owner:String,t:app.pulse.protocol.UpdateFollowedReplyTarget)=get(t.path(),fresh=true){raw->
        PulseJson.decodeFromString(app.pulse.protocol.UpdateFollowedReplyRead.serializer(),raw).checked(owner,t)
    }
    suspend fun readSavedReplyContext(owner:String,t:app.pulse.protocol.UpdateSavedReplyTarget)=get(t.path(),fresh=true){raw->
        PulseJson.decodeFromString(app.pulse.protocol.UpdateSavedReplyContext.serializer(),raw).checked(owner,t)
    }
    suspend fun setSavedDiscussionReply(owner:String,t:app.pulse.protocol.UpdateSavedReplyTarget,enabled:Boolean)=put(t.path(),buildJsonObject{put("enabled",enabled)}){raw->
        PulseJson.decodeFromString(app.pulse.protocol.UpdateReplySaveReceipt.serializer(),raw).check(owner,t,enabled)
    }
    suspend fun readDiscussionPost(root:String):PulseResult<app.pulse.protocol.UpdateNote> {
        require(root.matches(Regex("[A-Za-z0-9_-]{1,128}")))
        return get("/api/v2/updates/posts/"+root,fresh=true){raw->PulseJson.decodeFromString(app.pulse.protocol.UpdateNote.serializer(),raw).checkedAsDetail(root)}
    }
    suspend fun readUpdateThread(owner:String,request:app.pulse.protocol.UpdateThreadWindow)=get(request.path(),fresh=true){raw->
        PulseJson.decodeFromString(app.pulse.protocol.UpdateThreadPage.serializer(),raw).checked(owner,request)
    }
    suspend fun updateDiscussion(owner:String, root:String, before:String?):PulseResult<app.pulse.protocol.UpdateDiscussion> {
        require(Regex("[A-Za-z0-9_-]{1,128}").matches(root) && (before==null || before.toLongOrNull()?.let{it>0}==true))
        return get("/api/v2/updates/posts/$root/replies?order=latest" + (before?.let{"&before=$it"} ?: ""),fresh=true) {
            PulseJson.decodeFromString(app.pulse.protocol.UpdateDiscussion.serializer(),it).checked(owner,root,before)
        }
    }
    suspend fun readUpdateReportHistory(owner:String,r:app.pulse.protocol.UpdateReportReviewPage):PulseResult<app.pulse.protocol.UpdateReportHistory>{
        require(owner.isNotBlank() && r.valid())
        return post("/api/v2/updates/reports/history",buildJsonObject{put("cursor",r.cursor);put("afterPostId",r.after)},noStore=true){raw ->
            PulseJson.decodeFromString(app.pulse.protocol.UpdateReportHistory.serializer(),raw).checked(owner,r)
        }
    }
    suspend fun readUpdateCases(owner:String,r:app.pulse.protocol.UpdateCaseRequest)=get(r.path(),fresh=true){raw->
        PulseJson.decodeFromString(app.pulse.protocol.UpdateAuthorCases.serializer(),raw).checked(owner,r)
    }
    suspend fun readUpdateCase(owner:String,t:app.pulse.protocol.UpdateCaseTarget)=get(t.path(),fresh=true){raw->
        PulseJson.decodeFromString(app.pulse.protocol.UpdateAuthorCaseReceipt.serializer(),raw).checked(owner,t)
    }
    suspend fun submitUpdateAppeal(owner:String,t:app.pulse.protocol.UpdateCaseTarget,statement:String):PulseResult<app.pulse.protocol.UpdateAuthorCase>{
        val text=statement.trim()
        require(text.codePointCount(0,text.length) in 1..1000 && '\u0000' !in text)
        return put(t.path(),buildJsonObject{put("statement",text)}){raw->
            PulseJson.decodeFromString(app.pulse.protocol.UpdateAuthorCaseReceipt.serializer(),raw).checked(owner,t,submitted=true)
        }
    }
    suspend fun updateReport(owner:String,postId:String,reason:String,details:String,replyRoot:String?):PulseResult<Unit>{
        val id=Regex("[A-Za-z0-9_-]{1,128}")
        require(id.matches(postId) && (replyRoot==null || (id.matches(replyRoot) && replyRoot!=postId)) &&
            reason in setOf("spam","harassment","inappropriate","scam","other") && details.codePointCount(0,details.length)<=500 && '\u0000' !in details)
        val route=if(replyRoot==null) "/api/v2/updates/posts/$postId/report" else "/api/v2/updates/posts/$replyRoot/discussion/$postId/report"
        return post("$route?receipt=1",buildJsonObject{put("reason",reason);put("details",details)}){raw->
            val p=PulseJson.parseToJsonElement(raw).jsonObject
            require(p["received"]==JsonPrimitive(true) && p["viewerId"]==JsonPrimitive(owner) && p["postId"]==JsonPrimitive(postId) &&
                p["rootId"]==replyRoot?.let{JsonPrimitive(it)})
        }
    }

    suspend fun readOwnedUpdate(owner:String,post:String):PulseResult<app.pulse.protocol.UpdateOwnerEdit>{
        require(Regex("[A-Za-z0-9_-]{1,128}").matches(post))
        return get("/api/v2/updates/posts/$post/text?editor=1",fresh=true){PulseJson.decodeFromString(app.pulse.protocol.UpdateOwnerEdit.serializer(),it).checked(owner,post)}
    }
    suspend fun writeOwnedUpdate(owner:String,post:String,expected:Long,body:String,media:List<app.pulse.protocol.UpdateAttachmentInput>):PulseResult<app.pulse.protocol.UpdateOwnerEdit>{
        val text=body.trim()
        require(Regex("[A-Za-z0-9_-]{1,128}").matches(post) && expected in 0 until Long.MAX_VALUE && (text.isNotEmpty() || media.isNotEmpty()) &&
            app.pulse.protocol.UpdateDraftData(body=text,media=media).valid())
        return put("/api/v2/updates/posts/$post/text?editor=1",buildJsonObject {
            put("expectedRevision",expected);put("body",text);put("mediaDescriptions",buildJsonArray{media.forEach{add(buildJsonObject{put("id",it.id);put("description",it.description)})}})
        }){raw->PulseJson.decodeFromString(app.pulse.protocol.UpdateOwnerEdit.serializer(),raw).checked(owner,post).also{require(it.body==text && it.media==media && it.revision in expected..(expected+1))}}
    }
    suspend fun changeOwnedUpdate(owner:String,post:String,action:app.pulse.protocol.UpdateOwnerAction):PulseResult<Unit>{
        require(Regex("[A-Za-z0-9_-]{1,128}").matches(post))
        val readReceipt:(String)->Unit={raw->val obj=PulseJson.parseToJsonElement(raw).jsonObject
            require(obj["viewerId"]==JsonPrimitive(owner) && obj["postId"]==JsonPrimitive(post) && obj["action"]==JsonPrimitive(action.wire))}
        return when(action){
            app.pulse.protocol.UpdateOwnerAction.Restrict->put("/api/v2/updates/posts/$post/restrict?receipt=1",buildJsonObject{},readReceipt)
            app.pulse.protocol.UpdateOwnerAction.Delete->deleteAt("/api/v2/updates/posts/$post?receipt=1",readReceipt)
        }
    }
    suspend fun readUpdateRankControls(owner:String):PulseResult<app.pulse.protocol.UpdateRankControls> =
        get("/api/v2/updates/preferences?receipt=1",fresh=true){raw->PulseJson.decodeFromString(app.pulse.protocol.UpdateRankControls.serializer(),raw).checked(owner)}
    suspend fun writeUpdateRankControls(owner:String,expected:app.pulse.protocol.UpdateRankControls,wanted:app.pulse.protocol.UpdateRankControls,reset:Boolean):PulseResult<app.pulse.protocol.UpdateRankControls>{
        expected.checked(owner);wanted.checked(owner)
        require(expected.revision==wanted.revision && expected.canSharePublicFollows==wanted.canSharePublicFollows && (!reset || expected==wanted))
        return put("/api/v2/updates/preferences?receipt=1",buildJsonObject{
            put("expected",PulseJson.encodeToJsonElement(app.pulse.protocol.UpdateRankControls.serializer(),expected))
            put("languages",JsonArray(wanted.languages.map(::JsonPrimitive)));put("learnFromActivity",wanted.learnFromActivity)
            put("recordFeedImpressions",wanted.recordFeedImpressions);put("sharePublicFollowsForDiscovery",wanted.sharePublicFollowsForDiscovery);put("resetLearning",reset)
        }){raw->val proof=PulseJson.decodeFromString(app.pulse.protocol.UpdateRankControlsReceipt.serializer(),raw)
            val value=proof.preferences.checked(owner)
            require(proof.resetApplied==reset && value.revision>=expected.revision && ((expected==wanted && !reset) || value.revision>expected.revision) &&
                value.copy(revision=wanted.revision)==wanted);value}
    }
    private fun checkedUpdateDraft(owner:String,raw:String):app.pulse.protocol.UpdateDraftWindow{
        val objectValue=PulseJson.parseToJsonElement(raw).jsonObject
        require("draft" in objectValue && "unavailableMediaIds" in objectValue)
        return PulseJson.decodeFromJsonElement(app.pulse.protocol.UpdateDraftWindow.serializer(),objectValue).checked(owner)
    }
    suspend fun readUpdateDraft(owner:String):PulseResult<app.pulse.protocol.UpdateDraftWindow> =
        get("/api/v2/updates/draft",fresh=true){checkedUpdateDraft(owner,it)}
    suspend fun clearReviewedUpdateDraft(owner:String,expected:Long):PulseResult<Unit>{
        require(expected in 1 until Long.MAX_VALUE)
        return post("/api/v2/updates/draft/clear",buildJsonObject{put("expectedRevision",expected)}){raw->
            val p=PulseJson.parseToJsonElement(raw).jsonObject
            require(p["viewerId"]==JsonPrimitive(owner) && p["reviewedRevision"]==JsonPrimitive(expected) &&
                p["revision"]==JsonPrimitive(expected+1) && p["state"]==JsonPrimitive("absent"))
        }
    }
    suspend fun writeUpdateDraft(owner:String,expected:Long,data:app.pulse.protocol.UpdateDraftData):PulseResult<app.pulse.protocol.UpdateDraftWindow>{
        require(expected in 0 until Long.MAX_VALUE && data.valid())
        val encoded=PulseJson.encodeToJsonElement(app.pulse.protocol.UpdateDraftData.serializer(),data)
        return put("/api/v2/updates/draft",buildJsonObject{put("expectedRevision",expected);put("draft",encoded)}){raw->
            checkedUpdateDraft(owner,raw).also {proof->
                require(proof.revision==expected+1 && proof.draft?.let{it.body==data.body && it.audience==data.audience &&
                    it.language.orEmpty()==data.language.orEmpty() && it.media.orEmpty()==data.media.orEmpty() && it.topics.orEmpty()==data.topics.orEmpty()}==true)
            }
        }
    }
    suspend fun uploadUpdateAttachment(owner:String,bytes:ByteArray,mime:String,key:String):PulseResult<String>{
        require(bytes.size in 1..(10*1024*1024) && mime in setOf("image/jpeg","image/png","video/mp4") && Regex("[A-Za-z0-9_-]{16,96}").matches(key))
        val digest=java.security.MessageDigest.getInstance("SHA-256").digest(bytes).joinToString(""){"%02x".format(it.toInt() and 255)}
        return try{
            val r=http.post(url("/api/v2/updates/media?receipt=1")){
                authHeader();header("Idempotency-Key",key);header(HttpHeaders.ContentType,mime);header(HttpHeaders.CacheControl,"no-cache, no-store")
                timeout{requestTimeoutMillis=35_000};setBody(bytes)
            }
            if(r.status.value !in setOf(200,201)) failureOf(r.status.value,"",r.headers[HttpHeaders.RetryAfter],r.headers[HttpHeaders.Date])
            else{
                val p=PulseJson.decodeFromString(app.pulse.protocol.UpdateUploadProof.serializer(),r.bodyAsText())
                if(p.viewerId==owner && p.clientId==key && p.mime==mime && p.inputSha256==digest && Regex("[A-Za-z0-9_-]{1,128}").matches(p.id))
                    PulseResult.Success(p.id) else PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Upload was not confirmed.")
            }
        }catch(e:kotlinx.coroutines.CancellationException){throw e}catch(_:Exception){offlineFailure}
    }
    suspend fun readUpdatePublicationStatus(owner:String,key:String,cancel:Boolean=false):PulseResult<app.pulse.protocol.UpdateSendState>{
        require(Regex("[A-Za-z0-9_-]{16,128}").matches(key))
        val path="/api/v2/updates/publication-receipts/$key"
        val decode:(String)->app.pulse.protocol.UpdateSendState={raw->PulseJson.decodeFromString(app.pulse.protocol.UpdatePublicationStatus.serializer(),raw).checked(owner,key)
            .also{require(!cancel || it!=app.pulse.protocol.UpdateSendState.NotObserved)}}
        return if(cancel)put(path+"/cancel",buildJsonObject{},decode) else get(path,fresh=true,parse=decode)
    }
    suspend fun publishTextUpdate(owner:String,clientId: String, body: String, audience: String, target: app.pulse.protocol.UpdateTarget,media:List<app.pulse.protocol.UpdateAttachmentInput>,draft:app.pulse.protocol.UpdateDraftSettings): PulseResult<String> {
        require(audience in setOf("public","connections"))
        require(target.valid() && (target.kind!=app.pulse.protocol.UpdatePublicationKind.Repost || media.isEmpty()) &&
            media.size<=8 && media.distinctBy{it.id}.size==media.size && media.all{Regex("[A-Za-z0-9_-]{1,128}").matches(it.id) && it.description.codePointCount(0,it.description.length)<=1000 && '\u0000' !in it.description})
        val parent=target.id.takeIf{target.kind==app.pulse.protocol.UpdatePublicationKind.Reply}
        val path=if(parent==null)"/api/v2/updates/posts?receipt=1" else "/api/v2/updates/posts/$parent/discussion"
        return post(path, buildJsonObject {
            draft.revision?.let{require(target.kind==app.pulse.protocol.UpdatePublicationKind.Post && it>0);put("draftRevision",it)}
            draft.language?.takeIf{it.isNotEmpty()}?.let{put("language",it)}
            if(draft.topics.isNotEmpty())put("topics",kotlinx.serialization.json.JsonArray(draft.topics.map(::JsonPrimitive)))
            put("media",kotlinx.serialization.json.JsonArray(media.map{m->buildJsonObject{put("id",m.id);put("description",m.description)}}))
            put("clientId",clientId); put("body",body); put("kind",target.kind.wire); put("audience",audience)
            if (target.kind == app.pulse.protocol.UpdatePublicationKind.Reply) put("parentId",requireNotNull(target.id))
            else if(target.id != null) put("originalId",requireNotNull(target.id))
        }) { raw -> PulseJson.decodeFromString(app.pulse.protocol.UpdatePublication.serializer(),raw).also {
            require(it.viewerId==owner && it.clientId==clientId && it.parentId==parent && it.id!=parent && Regex("[A-Za-z0-9_-]{1,128}").matches(it.id))
        }.id }
    }

    suspend fun anuxeveGoBackend():Boolean? {
        if(gateway().isBlank())return null
        val probe = http.config { followRedirects = false }
        return try {
            val response = probe.get(url("/api/health")) {
                header(HttpHeaders.CacheControl, "no-cache, no-store")
                timeout { requestTimeoutMillis = 5_000 }
            }
            if (!response.status.isSuccess()) return null
            val root = PulseJson.parseToJsonElement(response.bodyAsText()) as? JsonObject ?: return null
            if (root["ok"] != JsonPrimitive(true) || root["database"] != JsonPrimitive("up")) return null
            when (root["service"]) {
                JsonPrimitive("anuxeve-go") -> true
                JsonPrimitive("pulse-gateway") -> false
                else -> null
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (_: Exception) {
            null
        } finally {
            probe.close()
        }
    }
    private suspend fun <T> signedCallAttempt(owner: String, request: suspend () -> PulseResult<T>): PulseResult<T> {
        val origin = recoveryGateway()
        val token = bearerToken()?.takeIf { it.isNotBlank() } ?: return offlineFailure
        val result = request()
        if (result is PulseResult.Failure && result.status == 401 && bearerToken() == token &&
            recoveryGateway() == origin) confirmAnuxeveSession(owner, origin, token)
        return result
    }

    suspend fun nativeVideoQualityLeaseMillis(owner: String, voice: Boolean = false): PulseResult<Long> =
        get(if (voice) "/api/anuxeve/call-voice-quality" else "/api/anuxeve/call-video-quality", fresh = true, notifyAuthFailure = false) { raw ->
            val r = PulseJson.parseToJsonElement(raw).jsonObject
            require(r["version"] == JsonPrimitive(1) && r["ownerId"] == JsonPrimitive(owner))
            val duration = (r["validForMillis"] as? JsonPrimitive)?.takeUnless { it.isString }
                ?.content?.toLongOrNull()
            require(duration != null && duration in 0L..25_000L)
            duration
        }

    suspend fun anuxeveCallConfig(owner:String):PulseResult<String?> = signedCallAttempt(owner) {
        get("/api/v2/calls/config", fresh = true, notifyAuthFailure = false){raw->
            val r=PulseJson.decodeFromString(app.pulse.protocol.AnuxeveNativeCallConfig.serializer(),raw)
            require(r.ownerId==owner)
            if(!r.available){require(r.iceServers.isEmpty());null}else{
                require(r.iceServers.isNotEmpty()&&r.iceServers.size<=4&&r.iceServers.all{it.valid()})
                require(java.time.Instant.parse(r.expiresAt?:error("Missing ICE expiry")).isAfter(java.time.Instant.now()))
                PulseJson.parseToJsonElement(raw).jsonObject["iceServers"].toString()
            }
        }
    }
    internal suspend fun nativeCallAlertState(alert:app.pulse.domain.model.NativeCallAlert):PulseResult<Long?> =
        get("/api/v2/native-call-alerts/${alert.callId}?kind=${alert.kind}&roomId=${alert.roomId}", fresh = true){raw->
            val parsed=(PulseJson.parseToJsonElement(raw) as? JsonObject)
                ?: throw kotlinx.serialization.SerializationException("Call alert state not confirmed.")
            fun field(key:String)=(parsed[key] as? JsonPrimitive)?.takeIf{it.isString}?.content
            fun verify(valid:Boolean,message:String="Call alert unavailable.") {
                if(!valid)throw kotlinx.serialization.SerializationException(message)
            }
            val expiry=field("expiresAt")
            val owner=field("ownerId");val room=field("conversationId");val call=field("callId");val kind=field("kind")
            verify(parsed["version"]==JsonPrimitive(1) && alert.matchesProof(owner,room,call,kind))
            when(parsed["ringing"]){
                JsonPrimitive(false)->{
                    verify(parsed["expiresAt"]==null,"Ambiguous call alert state.")
                    null
                }
                JsonPrimitive(true)->{
                    val now = System.currentTimeMillis()
                    verify(alert.validProof(owner,room,call,kind,expiry,now))
                    minOf(alert.expiresMs, requireNotNull(app.pulse.domain.sync.messageExpiryEpochMs(expiry)))
                        .takeIf { it > now }
                }
                else->throw kotlinx.serialization.SerializationException("Call alert state not confirmed.")
            }
        }

    suspend fun anuxeveCallFeed(owner: String, after: Long, retainedCallId: String? = null):
        PulseResult<app.pulse.protocol.AnuxeveNativeCallFeed> = signedCallAttempt(owner) {
            val path = "/api/v2/native-calls/feed?after=$after&mediaLeaseVersion=1" +
                (retainedCallId?.let { "&retainedCallId=" + anuxeveQuery(it) } ?: "")
            get(path, fresh = true, notifyAuthFailure = false) { raw ->
                val page = PulseJson.decodeFromString(app.pulse.protocol.AnuxeveNativeCallFeed.serializer(), raw)
                require(page.confirmsMediaLease(retainedCallId))
                page.confirmed(owner, after)
            }
        }
    suspend fun anuxeveCallSend(
        owner: String, signal: app.pulse.domain.model.CallSignalOut, retryAllowed: () -> Boolean,
    ): PulseResult<Unit> = signedCallAttempt(owner) {
        val nonce = java.util.UUID.randomUUID().toString()
        val path = "/api/v2/native-calls/signals?receiptNonce=" + anuxeveQuery(nonce)
        val body = buildJsonObject {
            put("event", signal.event)
            put("payload", buildJsonObject {
                put("callId", signal.callId); put("conversationId", signal.conversationId)
                put("from", signal.from); put("to", signal.to); put("kind", signal.kind.wire)
                signal.sdp?.let { put("sdp", it) }; signal.candidate?.let { put("candidate", it) }
                signal.sdpMid?.let { put("sdpMid", it) }; signal.sdpMLineIndex?.let { put("sdpMLineIndex", it) }
                signal.reason?.let { put("reason", it) }; signal.durationSec?.let { put("durationSec", it) }
            })
        }
        suspend fun submit(): PulseResult<Unit> = post(path, body, timeoutMillis = 3_000,
            notifyAuthFailure = false) { raw ->
            val ack = PulseJson.parseToJsonElement(raw).jsonObject
            val validBase = ack["ownerId"] == JsonPrimitive(owner) && ack["callId"] == JsonPrimitive(signal.callId) &&
                ack["event"] == JsonPrimitive(signal.event) && ack["accepted"] == JsonPrimitive(true)
            val markers = listOf("receiptVersion", "receiptNonce", "conversationId", "recipientId", "kind")
            val validScope = markers.none(ack::containsKey) || (ack["receiptVersion"] == JsonPrimitive(1) &&
                ack["receiptNonce"] == JsonPrimitive(nonce) && ack["conversationId"] == JsonPrimitive(signal.conversationId) &&
                ack["recipientId"] == JsonPrimitive(signal.to) && ack["kind"] == JsonPrimitive(signal.kind.wire))
            if (!validBase || !validScope) throw kotlinx.serialization.SerializationException("Call receipt did not match.")
        }
        val first = submit()
        val ambiguous = first is PulseResult.Failure && (first.kind == PulseResult.Failure.Kind.NETWORK ||
            first.status in setOf(408, 502, 504))
        if (!ambiguous || !retryAllowed()) return@signedCallAttempt first
        kotlinx.coroutines.delay(180L + kotlin.random.Random.nextLong(160L))
        if (!retryAllowed()) first else submit()
    }

    /**
     * Subscribe with an immutable credential and origin. Stream frames are only
     * invalidations; the caller always re-reads an authenticated snapshot.
     * The bounded decoder never allocates from a peer-supplied length.
     */
    internal suspend fun anuxeveRefreshStream(owner: String, onRefresh: () -> Unit): Boolean {
        val origin = recoveryGateway()
        val token = bearerToken()?.takeIf { it.isNotBlank() } ?: return false
        if (origin.isBlank()) return false
        var confirmed = false
        var verifyRetirement = false
        try {
            http.prepareGet("$origin/api/v2/events") {
                header(HttpHeaders.Authorization, "Bearer $token")
                header(HttpHeaders.Accept, "text/event-stream")
                timeout {
                    requestTimeoutMillis = 27_000
                    socketTimeoutMillis = 9_000
                }
            }.execute { response ->
                if (response.status.value == 401) {
                    verifyRetirement = true
                    return@execute
                }
                if (response.status.value != 200 ||
                    !response.headers[HttpHeaders.ContentType]?.substringBefore(';').orEmpty()
                        .trim().equals("text/event-stream", ignoreCase = true)
                ) return@execute
                val body = response.bodyAsChannel()
                val input = ByteArray(1024)
                val line = ByteArray(1024)
                var length = 0
                var bytes = 0
                var event: String? = null
                var data: String? = null
                while (bearerToken() == token && recoveryGateway() == origin) {
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    val n = body.readAvailable(input, 0, input.size)
                    if (n < 0) return@execute
                    bytes += n
                    if (bytes > 128 * 1024) return@execute
                    for (i in 0 until n) {
                        if (input[i] != 10.toByte()) {
                            if (length == line.size) return@execute
                            line[length++] = input[i]
                            continue
                        }
                        val field = line.decodeToString(0, length).removeSuffix("\r")
                        length = 0
                        when {
                            field.isEmpty() -> {
                                val kind = event
                                val raw = data
                                event = null
                                data = null
                                if (raw == null || (kind != "refresh" && kind != "closed")) continue
                                val payload = PulseJson.parseToJsonElement(raw) as? JsonObject ?: return@execute
                                if (payload["ownerId"] != JsonPrimitive(owner) ||
                                    payload["kind"] != JsonPrimitive(kind) ||
                                    bearerToken() != token || recoveryGateway() != origin
                                ) return@execute
                                if (kind == "closed") {
                                    verifyRetirement = true
                                    return@execute
                                }
                                // Skip the initial hint of each bounded connection:
                                // the repository already performs eager and periodic reads.
                                if (confirmed) onRefresh()
                                confirmed = true
                            }
                            field.startsWith("event:") -> {
                                if (event != null) return@execute
                                event = field.substringAfter(':').removePrefix(" ")
                            }
                            field.startsWith("data:") -> {
                                if (data != null) return@execute
                                data = field.substringAfter(':').removePrefix(" ")
                            }
                        }
                    }
                }
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (_: Exception) {
            // Polling remains intact for older gateways and network/proxy failures.
        }
        if (verifyRetirement && bearerToken() == token && recoveryGateway() == origin) {
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            // A closed stream is a hint. Recheck the identical credential on
            // the bound fresh session route; proxy 401s alone prove nothing.
            if (confirmAnuxeveSession(owner, origin, token)) onRefresh()
        }
        return confirmed
    }

    internal suspend fun recheckSignedCredential(owner: String) {
        val origin = recoveryGateway().takeIf { it.isNotBlank() } ?: return
        val token = bearerToken()?.takeIf { it.isNotBlank() } ?: return
        val transport = http.config { followRedirects = false }
        try {
            val bound = PulseApi(transport, bearerToken = { token }, onAuthInvalid = { message ->
                if (bearerToken() == token && recoveryGateway() == origin) onAuthInvalid(message)
            }, gateway = { origin })
            bound.confirmAnuxeveSession(owner, origin, token)
        } finally {
            transport.close()
        }
    }

    private suspend fun confirmAnuxeveSession(owner: String, origin: String, token: String): Boolean {
        return try {
            val reply = http.get("$origin/api/anuxeve/auth/session") {
                header(HttpHeaders.Authorization, "Bearer $token")
                header(HttpHeaders.CacheControl, "no-cache, no-store")
                timeout { requestTimeoutMillis = 4_000 }
            }
            if (reply.status.value !in setOf(200, 401)) return false
            val raw = PulseJson.parseToJsonElement(reply.bodyAsText()).jsonObject
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (bearerToken() != token || recoveryGateway() != origin || raw["sessionProofVersion"] != JsonPrimitive(1)) return false
            if (reply.status.value == 401) {
                if (raw["code"] == JsonPrimitive("credential_unavailable")) onAuthInvalid("Sign in again.")
                false
            } else {
                val viewer = raw["user"] as? JsonObject
                raw["ownerId"] == JsonPrimitive(owner) && viewer?.get("id") == JsonPrimitive(owner)
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            false
        }
    }

    suspend fun anuxeveRoomPresence(owner:String,room:String):PulseResult<app.pulse.protocol.AnuxeveRoomPresence> =
        get("/api/v2/rooms/"+anuxeveQuery(room)+"/presence", fresh = true){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveRoomPresence.serializer(),it).confirmed(owner,room)
        }
    suspend fun anuxeveLive(owner: String): PulseResult<app.pulse.protocol.AnuxeveLiveSnapshot> {
        val origin = recoveryGateway()
        val token = bearerToken()?.takeIf { it.isNotBlank() } ?: return offlineFailure
        val snapshot = get("/api/v2/native-live?userId=" + anuxeveQuery(owner),
            fresh = true, notifyAuthFailure = false) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveLiveSnapshot.serializer(), it).confirmed(owner)
        }
        if (snapshot is PulseResult.Failure && snapshot.status == 401) {
            confirmAnuxeveSession(owner, origin, token)
        }
        return snapshot
    }
    suspend fun anuxevePresence(owner:String,profileAudio:Boolean,activityRevision:Long):PulseResult<Long> =
        post("/api/v2/presence", buildJsonObject {
            put("profileAudio", profileAudio)
            if (activityRevision > 0L) put("activityRevision", activityRevision)
        }, timeoutMillis = 4_000, notifyAuthFailure = false) { raw ->
            val r = PulseJson.parseToJsonElement(raw).jsonObject
            require(r["ownerId"] == JsonPrimitive(owner) && r["ok"] == JsonPrimitive(true))
            val revision = r["activityRevision"] as? JsonPrimitive
            requireNotNull(revision?.takeUnless { it.isString }?.content?.toLongOrNull()?.takeIf { it >= 0L }) {
                "Presence acknowledgment is missing its activity revision."
            }
        }
    suspend fun anuxeveTyping(owner:String,room:String,active:Boolean):PulseResult<Unit> =
        post("/api/v2/rooms/"+anuxeveQuery(room)+"/typing",buildJsonObject{put("active",active)}){raw->val r=PulseJson.parseToJsonElement(raw).jsonObject;require(r["ownerId"]==JsonPrimitive(owner)&&r["roomId"]==JsonPrimitive(room))}
    // conversations
    suspend fun conversations(userId: String): PulseResult<ConversationsPageDto> =
        get("/api/conversations?userId=" + anuxeveQuery(userId), fresh = true) { raw ->
            val root = PulseJson.parseToJsonElement(raw).jsonObject
            require(root["conversations"] is JsonArray) { "No inbox snapshot was returned." }
            val page = PulseJson.decodeFromString(ConversationsPageDto.serializer(), raw)
            require(page.conversations.all { it.id.isNotBlank() } &&
                page.conversations.map { it.id }.distinct().size == page.conversations.size) {
                "The inbox contains invalid or duplicate rooms."
            }
            // Only a genuinely unmarked legacy reply may take the fallback.
            // A partial marker (including explicit null) is not a full snapshot.
            if ("inboxVersion" in root || "ownerId" in root || "complete" in root) {
                require(page.inboxVersion == 1 && page.ownerId == userId && page.complete == true &&
                    page.conversations.all { room ->
                        room.members.count { it.id == userId } == 1 &&
                            room.members.all { it.id.isNotBlank() } &&
                            room.members.map { it.id }.distinct().size == room.members.size &&
                            (room.isSelf != true || !room.isGroup && room.members.size == 1)
                    }) { "A complete inbox was not confirmed for this account." }
            }
            page
        }

    suspend fun exportPage(conversationId: String, cursor: String?, expectedOwner: String): PulseResult<MessagesPageDto> {
        val query = listOfNotNull("userId=" + anuxeveQuery(expectedOwner),
            cursor?.let { "cursor=" + anuxeveQuery(it) }).joinToString("&")
        return get("/api/conversations/${roomReadPath(conversationId)}/export-page?$query", fresh = true) {
            val raw = scopedRoomRead(it, conversationId, expectedOwner)
            if (raw["exportPrivacyVersion"] != JsonPrimitive(1) ||
                raw["historyScopeVersion"] != JsonPrimitive(1)) {
                throw kotlinx.serialization.SerializationException("The server did not confirm protected transcript export")
            }
            // A full page may expire after the server scans it. The export
            // walker still requires a signed, strictly advancing scan position.
            decodeScopedHistoryPage(raw, conversationId, topic = null, allowSparseScan = true)
        }
    }

    private fun scopedRoomRead(body: String, room: String, owner: String?): JsonObject {
        val raw = PulseJson.parseToJsonElement(body) as? JsonObject
            ?: throw kotlinx.serialization.SerializationException("Missing room response")
        val marked = raw.containsKey("historyScopeVersion") || raw.containsKey("ownerId")
        if (marked && (raw["historyScopeVersion"] != JsonPrimitive(1) ||
                owner.isNullOrBlank() || raw["ownerId"] != JsonPrimitive(owner) || raw["conversationId"] != JsonPrimitive(room))) {
            throw kotlinx.serialization.SerializationException("The room response belongs to a different account or conversation")
        }
        return raw
    }

    private fun scopedHistoryPage(body: String, room: String, owner: String?, topic: String? = null): MessagesPageDto =
        decodeScopedHistoryPage(scopedRoomRead(body, room, owner), room, topic)

    private fun decodeScopedHistoryPage(raw: JsonObject, room: String, topic: String?,
        allowSparseScan: Boolean = false): MessagesPageDto {
        if (raw["messages"] !is kotlinx.serialization.json.JsonArray) {
            throw kotlinx.serialization.SerializationException("Missing message page")
        }
        val page = PulseJson.decodeFromJsonElement(MessagesPageDto.serializer(), raw)
        if ((!allowSparseScan && page.hasMore && page.messages.isEmpty()) ||
            page.messages.any { it.id.isBlank() || it.id.startsWith("local_") || it.conversationId != room ||
                (topic != null && it.topicId != topic) } ||
            page.messages.map { it.id }.toSet().size != page.messages.size) {
            throw kotlinx.serialization.SerializationException("Message page has invalid or duplicate rows")
        }
        return page
    }

    suspend fun messageWindow(conversationId: String, anchorId: String?, threadId: String?,
        before: app.pulse.domain.sync.MessageHistoryCursor?, after: app.pulse.domain.sync.MessageHistoryCursor?,
        center: app.pulse.domain.sync.MessageHistoryCursor? = null, expectedOwner: String? = null,
    ): PulseResult<app.pulse.protocol.MessageWindowDto> {
        val query = listOf("messageId" to anchorId, "threadId" to threadId,
            "before" to before?.createdAt, "beforeId" to before?.id,
            "after" to after?.createdAt, "afterId" to after?.id, "center" to center?.createdAt, "centerId" to center?.id, "userId" to expectedOwner)
            .filter { it.second != null }.joinToString("&") { (key, value) ->
                "$key=" + java.net.URLEncoder.encode(value, "UTF-8")
            }
        val result = get("/api/conversations/${roomReadPath(conversationId)}/message-window?$query", fresh = true) {
            val raw = scopedRoomRead(it, conversationId, expectedOwner)
            PulseJson.decodeFromJsonElement(app.pulse.protocol.MessageWindowDto.serializer(), raw).also { page ->
                fun position(id: String, at: String): app.pulse.domain.sync.MessageHistoryCursor {
                    require(id.isNotBlank() && !id.startsWith("local_")) { "Invalid window identity" }
                    java.time.Instant.parse(at)
                    return app.pulse.domain.sync.MessageHistoryCursor(id, at)
                }
                val rows = page.messages.map { row -> position(row.id, row.createdAt) }
                val older = page.olderCursor?.let { cursor -> position(cursor.id, cursor.createdAt) }
                val newer = page.newerCursor?.let { cursor -> position(cursor.id, cursor.createdAt) }
                require(page.messageWindowVersion == 1 && page.conversationId == conversationId && page.anchorId == anchorId &&
                    (threadId == null || page.threadId == threadId) && rows.size <= 200 &&
                    rows.map { row -> row.id }.toSet().size == rows.size && rows.zipWithNext().all { (a, b) -> a.precedes(b) } &&
                    page.messages.all { row -> row.conversationId == conversationId && row.parentId == page.threadId } &&
                    (anchorId == null || rows.any { row -> row.id == anchorId }) &&
                    (!page.hasOlder || older != null) && (!page.hasNewer || newer != null) &&
                    (older == null || rows.none { row -> row.precedes(older) }) &&
                    (newer == null || rows.none { row -> newer.precedes(row) }) &&
                    (before == null || rows.all { row -> row.precedes(before) }) &&
                    (after == null || rows.all { row -> after.precedes(row) })) { "Unexpected message window" }
                val root = page.threadId
                val parent = page.parent
                if (root == null && parent != null || root != null &&
                    (parent == null || parent.id != root || parent.id in rows.map { row -> row.id } ||
                        parent.conversationId != conversationId || parent.parentId != null ||
                        parent.id.isBlank() || parent.id.startsWith("local_"))) {
                    throw kotlinx.serialization.SerializationException("Unexpected thread parent")
                }
            }
        }
        if (threadId != null && result is PulseResult.Failure && result.status in setOf(403, 404, 410)) {
            val expected = when (result.status) { 403 -> "thread_access"; 404 -> "thread_missing"; else -> "thread_gone" }
            if (result.code != expected) return result.copy(kind = PulseResult.Failure.Kind.VALIDATION,
                status = 409, message = "This reply or gateway could not be verified. Refresh the thread.")
        }
        return result
    }

    data class ThreadCounts(val counts: Map<String, Int>, val validForMs: Long)

    suspend fun threadCounts(owner: String, room: String, roots: List<String>): PulseResult<ThreadCounts> {
        require(roots.size in 1..48 && roots.toSet().size == roots.size)
        return post("/api/v2/rooms/${roomReadPath(room)}/thread-counts?retainedThread=1", buildJsonObject {
            put("rootIds", JsonArray(roots.map(::JsonPrimitive)))
        }) { raw ->
            val proof = PulseJson.parseToJsonElement(raw).jsonObject
            val rows = requireNotNull(proof["items"] as? JsonArray).map { it.jsonObject }
            val ttl = (proof["validForMs"] as? JsonPrimitive)?.content?.toLongOrNull()
            require(proof["threadCountVersion"] == JsonPrimitive(1) && proof["ownerId"] == JsonPrimitive(owner) &&
                proof["roomId"] == JsonPrimitive(room) && ttl != null && ttl in 0L..25_000L &&
                rows.map { (it["rootId"] as? JsonPrimitive)?.content } == roots)
            val counts = roots.zip(rows).associate { (root, row) ->
                val value = row["replyCount"] as? JsonPrimitive
                val count = value?.takeUnless { it.isString }?.content?.toIntOrNull()
                when (row["available"]) {
                    JsonPrimitive(true) -> { require(count != null && count >= 0); root to count }
                    JsonPrimitive(false) -> { require(value == kotlinx.serialization.json.JsonNull); root to 0 }
                    else -> throw kotlinx.serialization.SerializationException("Thread count state is incomplete.")
                }
            }
            ThreadCounts(counts, ttl)
        }
    }

    suspend fun messages(
        conversationId: String,
        limit: Int = 200,
        before: String? = null,
        topicId: String? = null,
        /**
         * R2-C item 2 (D47 delta sync) - ISO-date cursor; the server returns
         * only messages strictly NEWER than it, same { messages, hasMore,
         * total } shape and limits as the newest window (route contract:
         * when both after=/since= arrive the LATER one wins). Null = the
         * unchanged full-window fetch.
         */
        since: String? = null,
        syncFrom: String? = null,
        syncCursor: String? = null,
        beforeId: String? = null,
        expectedOwner: String? = null,
    ): PulseResult<MessagesPageDto> {
        val cursor = before?.let { "&before=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: ""
        val topic = topicId?.let { "&topicId=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: ""
        val delta = since?.let { "&since=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: ""
        val sync = listOf("syncFrom" to syncFrom, "syncCursor" to syncCursor, "beforeId" to beforeId, "userId" to expectedOwner)
            .filter { it.second != null }.joinToString("") { (key, value) ->
                "&$key=" + java.net.URLEncoder.encode(value, "UTF-8")
            }
        return get("/api/conversations/${roomReadPath(conversationId)}/messages?limit=$limit$cursor$topic$delta$sync", fresh = true) {
            scopedHistoryPage(it, conversationId, expectedOwner, topicId)
        }
    }

    /**
     * POST /api/conversations/{id}/messages - the full Wave-1 wire body
     * (spec §1.1): thread replies ride `parentId`, inline quotes `replyToId`,
     * media rides imagePath/audioPath/filePath - only non-null keys are sent.
     * `kind` whitelist: text|image|audio|sticker|location|file.
     *
     * R5-B - the response is the server envelope `{ message, streak?, xpAwarded }`
     * (messages/route.ts:704-708); [app.pulse.protocol.decodeMessageSend]
     * unwraps it (bare-row bodies from alternate gateways still decode).
     */
    suspend fun sendMessage(
        conversationId: String,
        senderId: String,
        content: String,
        clientId: String = java.util.UUID.randomUUID().toString(),
        replyToId: String? = null,
        parentId: String? = null,
        imagePath: String? = null,
        audioPath: String? = null,
        durationMs: Long? = null,
        filePath: String? = null,
        fileName: String? = null,
        fileSize: Long? = null,
        kind: String? = null,
        viewOnce: Boolean? = null,
        topicId: String? = null,
        /** R24-b incognito - group-only server-side; DMs silently ignore it. */
        anon: Boolean? = null,
        /** Rich payload blob - sticker {emoji,pack} · location {lat,lng,label} · effects {effect}. */
        payload: JsonObject? = null,
        forwardReview: JsonObject? = null,
    ): PulseResult<app.pulse.protocol.MessageSendEnvelopeDto> =
        post(
            "/api/conversations/${roomReadPath(conversationId)}/" + if (forwardReview != null) "reviewed-forward" else "messages",
            buildJsonObject {
                put("senderId", senderId)
                put("clientId", clientId)
                put("content", content)
                put("kind", kind ?: "text")
                if (replyToId != null) put("replyToId", replyToId)
                if (parentId != null) put("parentId", parentId)
                if (imagePath != null) put("imagePath", imagePath)
                if (audioPath != null) put("audioPath", audioPath)
                if (durationMs != null) put("durationMs", durationMs)
                if (filePath != null) put("filePath", filePath)
                if (fileName != null) put("fileName", fileName)
                if (fileSize != null) put("fileSize", fileSize)
                if (viewOnce == true) put("viewOnce", true)
                if (topicId != null) put("topicId", topicId)
                if (anon == true) put("anon", true)
                if (payload != null) put("payload", payload)
                if (forwardReview != null) put("forwardReview", forwardReview)
            },
        ) { raw ->
            app.pulse.protocol.decodeMessageSend(raw).also { receipt ->
                val message = requireNotNull(receipt.message)
                if (forwardReview != null) {
                    val proof = PulseJson.parseToJsonElement(raw).jsonObject["message"]?.jsonObject
                    val source = forwardReview["messageId"] as? JsonPrimitive
                    val route = "/api/v2/rooms/$conversationId/attachments/${message.id}"
                    val media = when (kind) {
                        "image" -> message.imagePath
                        "audio" -> message.audioPath
                        "file" -> message.filePath
                        else -> null
                    }
                    require(source != null && source.isString && proof?.get("forwardedSourceMessageId") == source &&
                        message.sendClientId == clientId && message.kind == kind && message.parentId == null &&
                        message.topicId == null && message.deletedAt == null && message.viewOnce != true && message.mask == null &&
                        message.content == content.trim() &&
                        (kind != "file" || (message.fileName == fileName && message.fileSize == fileSize)) &&
                        (kind != "audio" || message.durationMs?.toLong() == durationMs) &&
                        (kind !in setOf("image", "audio", "file") || media == route ||
                            (kind == "image" && media == "$route?media=gif"))) {
                        "Forward delivery was not confirmed; retry with the same identity"
                    }
                }
                val requestedEffect = app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(payload?.toString())
                val confirmedEffect = app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(message.payload.objectPayloadText())
                if (kind == "poll" || message.kind == "poll" || message.poll != null) {
                    val expected = app.pulse.protocol.PulseWave7Logic.receiptBoundPoll(payload?.toString())
                    val actual = message.poll.decodePollDto()
                    require(kind == "poll" && message.kind == "poll" && expected != null && actual != null &&
                        message.sendClientId == clientId && message.deletedAt == null && message.mask == null &&
                        message.viewOnce != true && message.content == expected.question && message.parentId == parentId &&
                        (parentId != null || message.topicId == topicId) &&
                        expected.matches(message.id, actual.id, actual.question, actual.options.map { Triple(it.id, it.text, it.position) })) {
                        "Poll delivery was not confirmed; retry with the same identity"
                    }
                }
                require(message.senderId == senderId && message.conversationId == conversationId &&
                    message.id.isNotBlank() && !message.id.startsWith("local_") &&
                    (message.sendClientId == clientId ||
                        message.sendClientId == null && requestedEffect == null && confirmedEffect == null)) {
                    "Send receipt was not confirmed; retry with the same identity"
                }
                require(requestedEffect == confirmedEffect &&
                    (requestedEffect == null || message.kind == "text" && message.deletedAt == null &&
                        message.mask == null && message.viewOnce != true) &&
                    (requestedEffect != "emoji_burst" || message.content == content.trim()) &&
                    ((requestedEffect != "magic" && requestedEffect != "whisperline" && requestedEffect != "soundword" && requestedEffect != "emoji_pop") ||
                        (message.content == content.trim() && message.parentId == parentId && message.topicId == topicId))) {
                    "Interactive message delivery was not confirmed; retry with the same identity"
                }
            }
        }

    suspend fun maskSessions(conversationId: String, owner: String, before: String?, pendingStart: String?): PulseResult<app.pulse.protocol.NativeMaskSessionsDto> {
        require(before == null || before.matches(Regex("[0-9a-f]{32}")))
        require(pendingStart == null || before == null && pendingStart.matches(Regex("[a-f0-9-]{36}")))
        val path = "/api/conversations/$conversationId/mask-sessions?maskVersion=2"
        val parse: (String) -> app.pulse.protocol.NativeMaskSessionsDto = { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.NativeMaskSessionsDto.serializer(), raw).also {
                val sessions = requireNotNull(it.sessions)
                require(it.ownerId == owner && it.roomId == conversationId && it.transportAvailable != null)
                require(it.maskVersion == "2" || (it.maskVersion == null && it.transportAvailable == false))
                if (it.transportAvailable == false) {
                    require(it.nextBefore == null && before == null && sessions.size <= 1 &&
                        sessions.all { row -> row.endedAt == null && row.revealedAt == null } &&
                        it.retiredStartClientId == pendingStart)
                } else require(it.retiredStartClientId == null)
            }
        }
        // Operation IDs stay in the body, out of URL logs.
        return if (pendingStart != null) {
            post(path, buildJsonObject { put("action", "inspect"); put("clientId", pendingStart) }, parse = parse)
        } else get(path + before?.let { "&before=$it" }.orEmpty(), parse)
    }

    suspend fun startMask(conversationId: String, owner: String, avatar: String, clientId: String): PulseResult<app.pulse.protocol.NativeMaskSessionDto> =
        post("/api/conversations/$conversationId/mask-sessions?maskVersion=2", buildJsonObject {
            put("action", "start")
            put("avatar", avatar)
            put("clientId", clientId)
        }) { raw ->
            val reply = PulseJson.decodeFromString(app.pulse.protocol.NativeMaskSessionsDto.serializer(), raw)
            val session = requireNotNull(reply.session)
            require(reply.maskVersion == "2" && reply.transportAvailable == true &&
                reply.ownerId == owner && reply.roomId == conversationId && session.avatar == avatar && reply.startClientId == clientId)
            session
        }

    suspend fun endMask(conversationId: String, owner: String, id: String, reveal: Boolean): PulseResult<app.pulse.protocol.NativeMaskSessionDto> =
        post("/api/conversations/$conversationId/mask-sessions?maskVersion=2", buildJsonObject {
            put("action", if (reveal) "reveal" else "end")
            put("id", id)
        }) { raw ->
            val reply = PulseJson.decodeFromString(app.pulse.protocol.NativeMaskSessionsDto.serializer(), raw)
            val session = requireNotNull(reply.session)
            require(reply.ownerId == owner && reply.roomId == conversationId && session.id == id)
            require(reply.transportAvailable != null &&
                (reply.maskVersion == "2" || (!reveal && reply.maskVersion == null && reply.transportAvailable == false)))
            require(session.endedAt != null &&
                if (reveal) reply.transportAvailable == true && session.revealedAt != null else session.revealedAt == null)
            session
        }

    internal suspend fun reportMaskedMessage(
        room: String, owner: String, id: String, mask: String, content: String, reason: String,
    ): PulseResult<Unit> {
        if (!room.matches(Regex("g_[A-Za-z0-9_-]{1,126}")) || !mask.matches(Regex("[0-9a-f]{32}")) ||
            !id.matches(Regex("[0-9a-f]{32}")) || content.isBlank() || reason !in setOf("spam", "harassment", "unsafe", "other")
        ) return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Choose a live masked message.")
        return post("/api/v2/rooms/$room/mask-reports", buildJsonObject {
            put("messageId", id); put("sessionId", mask); put("reason", reason); put("content", content)
        }) { raw ->
            val receipt = PulseJson.parseToJsonElement(raw).jsonObject
            val expected = mapOf("viewerId" to owner, "roomId" to room, "messageId" to id, "sessionId" to mask,
                "reason" to reason, "state" to "accepted")
            require(receipt.size == expected.size && expected.all { (key, value) -> receipt[key] == JsonPrimitive(value) })
        }
    }

    internal suspend fun maskRevealProofs(
        room: String,
        viewer: String,
        references: List<app.pulse.protocol.NativeMaskRevealReference>,
    ): PulseResult<List<app.pulse.protocol.NativeMaskRevealProof>> {
        val requested = references.associate { it.messageId to it.sessionId }
        if (!room.matches(Regex("g_[A-Za-z0-9_-]{1,126}")) || references.size !in 1..64 ||
            requested.size != references.size || requested.any { (id, session) ->
                id.length !in 1..256 || id != id.trim() || id.startsWith("local_") ||
                    id.any { it.code == 0 } || !session.matches(Regex("[0-9a-f]{32}"))
            }) return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Invalid cached masks.")
        return post("/api/v2/rooms/$room/mask-reveal-proofs", buildJsonObject {
            put("version", 2)
            put("references", kotlinx.serialization.json.JsonArray(references.map { ref ->
                buildJsonObject { put("messageId", ref.messageId); put("sessionId", ref.sessionId) }
            }))
        }) { raw ->
            val result = PulseJson.decodeFromString(app.pulse.protocol.NativeMaskRevealEnvelope.serializer(), raw)
            require(result.version == 2 && result.viewerId == viewer && result.roomId == room && result.proofs.size <= references.size)
            require(result.proofs.distinctBy { it.messageId }.size == result.proofs.size)
            require(result.proofs.all { proof ->
                requested[proof.messageId] == proof.sessionId && proof.authorId == null &&
                    proof.authorName.isNotBlank() && proof.authorName.toByteArray().size <= 256 &&
                    runCatching { java.time.Instant.parse(proof.revealedAt) }.isSuccess
            })
            result.proofs
        }
    }

    /** No fallback to ordinary send: an old server must fail instead of exposing the real author. */
    suspend fun sendMaskedText(
        conversationId: String, senderId: String, content: String, clientId: String, maskSessionId: String,
        origin: String, credential: String,
    ): PulseResult<app.pulse.protocol.MessageSendEnvelopeDto> =
        post(
            "/api/v2/rooms/$conversationId/masked-messages?maskVersion=2",
            buildJsonObject {
                put("senderId", senderId)
                put("clientId", clientId)
                put("content", content)
                put("kind", "text")
                put("maskSessionId", maskSessionId)
            },
            boundOrigin = origin, boundCredential = credential,
        ) { raw ->
            app.pulse.protocol.decodeMessageSend(raw).also { receipt ->
                val message = requireNotNull(receipt.message)
                val mask = requireNotNull(message.mask)
                require(message.sendClientId == clientId && message.sendMaskSessionId == maskSessionId &&
                    mask.id == maskSessionId && message.anon == true && message.anonAlias == mask.alias &&
                    message.senderId == senderId && message.conversationId == conversationId &&
                    message.id.isNotBlank() && !message.id.startsWith("local_")) { "Masked send receipt was not confirmed." }
            }
        }

    /** POST /api/conversations { creatorId, memberIds, isGroup } → tolerant conversation. */
    suspend fun createConversation(creatorId: String, memberIds: List<String>, isGroup: Boolean, name: String?, clientId: String? = null): PulseResult<ConversationSummaryDto> =
        post(
            if (clientId == null) "/api/conversations" else "/api/conversations/create-v2",
            buildJsonObject {
                put("creatorId", creatorId)
                if (clientId != null) put("clientId", clientId)
                put("memberIds", kotlinx.serialization.json.JsonArray(memberIds.map { kotlinx.serialization.json.JsonPrimitive(it) }))
                put("isGroup", isGroup)
                if (name != null) put("name", name)
            },
        ) { raw ->
            val root = PulseJson.parseToJsonElement(raw)
            val row = PulseJson.decodeFromString(ConversationSummaryDto.serializer(), root.unwrapOrRoot("conversation").toString())
            if (!isGroup) {
                val expected=(memberIds+creatorId).toSet()
                require(expected.size==2&&expected.none{it.isBlank()}&&row.id.isNotBlank()&&!row.isGroup&&
                    row.isSelf!=true&&row.broadcastMode!=true&&row.members.size==2&&row.members.map{it.id}.toSet()==expected){
                    "The returned direct chat did not match both participants"
                }
            }
            if (clientId != null) {
                val envelope = requireNotNull(root as? JsonObject)
                require(envelope["clientId"] == JsonPrimitive(clientId) && envelope["replayed"] in listOf(JsonPrimitive(true), JsonPrimitive(false))) { "Creation receipt was not confirmed; keep the same retry identity" }
                require(row.id.isNotBlank() && row.isGroup && row.isSelf != true && row.broadcastMode != true && row.members.any { it.id == creatorId }) { "Creation returned an unrelated room" }
                if (envelope["replayed"] != JsonPrimitive(true)) {
                    val expected = (memberIds + creatorId).toSet()
                    require(row.members.size == expected.size && row.members.map { it.id }.toSet() == expected) { "Creation members were not confirmed" }
                }
            }
            row
        }

    private inline fun requireReadContract(valid: Boolean, message: () -> String = { "Read state was not confirmed" }) {
        if (!valid) throw kotlinx.serialization.SerializationException(message())
    }

    suspend fun readStateSnapshot(conversationId: String, userId: String, threadId: String? = null, topicId: String? = null): PulseResult<Int> =
        when (val result = readScopeState(conversationId, userId, threadId, topicId)) {
            is PulseResult.Success -> PulseResult.Success(result.value.unreadCount)
            is PulseResult.Failure -> result
        }

    suspend fun readScopeState(conversationId: String, userId: String, threadId: String? = null, topicId: String? = null): PulseResult<app.pulse.protocol.ReadStateSnapshotDto> {
        fun q(value: String) = java.net.URLEncoder.encode(value, "UTF-8")
        val query = "userId=${q(userId)}" + (threadId?.let { "&threadId=${q(it)}" } ?: "") + (topicId?.let { "&topicId=${q(it)}" } ?: "")
        return get("/api/conversations/${q(conversationId)}/read-state?$query", fresh = true) { raw ->
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.ReadStateSnapshotDto.serializer(), raw)
            requireReadContract(receipt.readStateVersion == 1 && receipt.conversationId == conversationId && receipt.userId == userId &&
                receipt.threadId == threadId && receipt.topicId == topicId && receipt.unreadCount >= 0 &&
                receipt.unreadExpirations.all { it.count >= 0 && runCatching { java.time.Instant.parse(it.expiresAt) }.isSuccess } &&
                receipt.unreadExpirations.sumOf { it.count.toLong() } <= receipt.unreadCount.toLong())
            receipt
        }
    }

    data class MessageReadStateSnapshot(val available: Boolean, val memberships: List<String>)

    suspend fun messageReadState(conversationId: String, userId: String, messageId: String): PulseResult<MessageReadStateSnapshot> {
        fun q(value: String) = java.net.URLEncoder.encode(value, "UTF-8")
        return get("/api/messages/${q(messageId)}/read-state?userId=${q(userId)}&conversationId=${q(conversationId)}", fresh = true) { raw ->
            val fields = PulseJson.parseToJsonElement(raw) as? JsonObject
            requireReadContract(fields?.get("messageReadStateVersion") == JsonPrimitive(1) &&
                fields?.get("conversationId") == JsonPrimitive(conversationId) && fields?.get("userId") == JsonPrimitive(userId) &&
                fields?.get("messageId") == JsonPrimitive(messageId) &&
                fields?.get("messageAvailable") in listOf(JsonPrimitive(true), JsonPrimitive(false)))
            val ids = fields?.get("readByMembershipIds") as? kotlinx.serialization.json.JsonArray
            requireReadContract(ids != null && ids.all { it is JsonPrimitive && it.isString && it.content.isNotBlank() })
            val proof = checkNotNull(ids).map { (it as JsonPrimitive).content }
            val available = fields?.get("messageAvailable") == JsonPrimitive(true)
            requireReadContract(proof.distinct().size == proof.size && (available || proof.isEmpty()))
            MessageReadStateSnapshot(available, proof)
        }
    }

    /** Only a bound, explicit negative proof may retire a delivered notification. */
    suspend fun notificationMessageUnread(conversationId: String, userId: String, messageId: String): PulseResult<Boolean> {
        fun q(value: String) = java.net.URLEncoder.encode(value, "UTF-8")
        return get("/api/conversations/${q(conversationId)}/read-state?userId=${q(userId)}&messageId=${q(messageId)}", fresh = true) { raw ->
            val fields = PulseJson.parseToJsonElement(raw) as? JsonObject
            requireReadContract(fields?.get("notificationStateVersion") == JsonPrimitive(1) &&
                fields?.get("conversationId") == JsonPrimitive(conversationId) && fields?.get("userId") == JsonPrimitive(userId) &&
                fields?.get("messageId") == JsonPrimitive(messageId) &&
                fields?.get("messageUnread") in listOf(JsonPrimitive(true), JsonPrimitive(false)))
            fields?.get("messageUnread") == JsonPrimitive(true)
        }
    }

    suspend fun notificationMessagesUnread(
        userId: String, targets: List<app.pulse.domain.sync.MessageNotificationTarget>,
    ): PulseResult<List<Boolean>> {
        val inputs = kotlinx.serialization.json.JsonArray(targets.map {
            jsonOf("conversationId" to it.conversationId, "messageId" to it.messageId)
        })
        val body = JsonObject(mapOf("userId" to JsonPrimitive(userId), "targets" to inputs))
        return post("/api/v2/notifications/message-state", body, timeoutMillis = 6_000) { raw ->
            val root = PulseJson.parseToJsonElement(raw) as? JsonObject
            val proofs = root?.get("proofs") as? kotlinx.serialization.json.JsonArray
            requireReadContract(root?.get("notificationBatchVersion") == JsonPrimitive(1) &&
                root?.get("userId") == JsonPrimitive(userId) && proofs?.size == targets.size)
            checkNotNull(proofs).zip(targets).map { (proof, target) ->
                val fields = proof as? JsonObject
                val unread = fields?.get("messageUnread")
                requireReadContract(fields?.get("conversationId") == JsonPrimitive(target.conversationId) &&
                    fields?.get("messageId") == JsonPrimitive(target.messageId) &&
                    (unread == JsonPrimitive(true) || unread == JsonPrimitive(false)))
                unread == JsonPrimitive(true)
            }
        }
    }

    suspend fun captureReadIntent(conversationId: String, userId: String): PulseResult<String> =
        get("/api/conversations/${java.net.URLEncoder.encode(conversationId, "UTF-8")}/read-intent?userId=${java.net.URLEncoder.encode(userId, "UTF-8")}", fresh = true) { raw ->
            val strict = kotlinx.serialization.json.Json { ignoreUnknownKeys = true }
            val fields = strict.parseToJsonElement(raw) as? JsonObject
            requireReadContract(fields?.get("readIntentVersion") == JsonPrimitive(2) &&
                listOf("conversationId", "userId", "readIntent").all { (fields?.get(it) as? JsonPrimitive)?.isString == true }) { "Read intent identity or version is missing" }
            val receipt = strict.decodeFromString(app.pulse.protocol.ReadIntentDto.serializer(), raw)
            requireReadContract(receipt.readIntentVersion == 2 && receipt.conversationId == conversationId && receipt.userId == userId &&
                receipt.readIntent.isNotBlank() && receipt.readIntent.length <= 128) { "Read intent was not confirmed" }
            receipt.readIntent
        }

    /** Exact owner/room/desired-state receipt before changing a cached badge. */
    suspend fun markUnread(conversationId: String, userId: String, on: Boolean, readIntent: String? = null): PulseResult<Unit> {
        val intent = readIntent ?: when (val captured = captureReadIntent(conversationId, userId)) {
            is PulseResult.Success -> captured.value
            is PulseResult.Failure -> return captured
        }
        return patch("/api/conversations/$conversationId/mark-unread", jsonOf("userId" to userId, "on" to on, "readIntent" to intent)) { raw ->
            // Even the strict decoder accepts quoted booleans. Check JSON token
            // types before deserialization: a string is not a committed boolean.
            val json = kotlinx.serialization.json.Json { ignoreUnknownKeys = true }
            val fields = json.parseToJsonElement(raw) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Unread receipt must be an object")
            for (key in listOf("ok", "manualUnread")) {
                val value = fields[key] as? JsonPrimitive
                if (value == null || value.isString || value.content !in listOf("true", "false")) {
                    throw kotlinx.serialization.SerializationException("Unread receipt requires boolean $key")
                }
            }
            val version = fields["unreadReceiptVersion"] as? JsonPrimitive
            if (version == null || version.isString || version.content != "2" ||
                listOf("conversationId", "userId").any { (fields[it] as? JsonPrimitive)?.isString != true }) {
                throw kotlinx.serialization.SerializationException("Unread receipt identity or version is invalid")
            }
            val receipt = json.decodeFromString(app.pulse.protocol.ManualUnreadReceiptDto.serializer(), raw)
            if (!receipt.ok || receipt.unreadReceiptVersion != 2 || receipt.readIntent != intent || receipt.conversationId != conversationId ||
                receipt.userId != userId || receipt.manualUnread != on) {
                throw kotlinx.serialization.SerializationException("Unread state was not confirmed. Refresh before retrying.")
            }
            Unit
        }

    }

    /** Visible attention and manual mark-all are separate, versioned intents. */
    suspend fun markRead(conversationId: String, userId: String, messageId: String? = null,
        minimumReadAt: String? = null, readIntent: String? = null, privateRead: Boolean = false): PulseResult<Unit> {
        val intent = readIntent ?: when (val captured = captureReadIntent(conversationId, userId)) {
            is PulseResult.Success -> captured.value
            is PulseResult.Failure -> return captured
        }
        // A legacy gateway must never interpret a private replay as a public read.
        val path = "/api/conversations/${roomReadPath(conversationId)}/read-state" + if (privateRead) "/private" else ""
        return post(path, jsonOf("userId" to userId,
            "mode" to if (messageId == null) "all" else "visible", "messageId" to messageId, "readIntent" to intent)) { raw ->
            val strict = kotlinx.serialization.json.Json { ignoreUnknownKeys = true }
            val fields = strict.parseToJsonElement(raw) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Read receipt is not an object")
            requireReadContract(fields["readReceiptVersion"] == JsonPrimitive(3) && fields["ok"] == JsonPrimitive(true) &&
                fields["readIntent"] == JsonPrimitive(intent) &&
                (!privateRead || fields["privateReadVersion"] == JsonPrimitive(1))) { "Read receipt tokens are invalid" }
            val receipt = strict.decodeFromString(app.pulse.protocol.ReadReceiptDto.serializer(), raw)
            requireReadContract(receipt.ok && receipt.readReceiptVersion == 3 && receipt.readIntent == intent && receipt.conversationId == conversationId &&
                receipt.userId == userId && receipt.messageId == messageId &&
                receipt.mode == if (messageId == null) "all" else "visible") { "Read state was not confirmed." }
            val acknowledged = runCatching { java.time.Instant.parse(receipt.lastReadAt) }.getOrElse {
                throw kotlinx.serialization.SerializationException("Read receipt date is invalid", it)
            }
            requireReadContract(minimumReadAt == null || !acknowledged.isBefore(java.time.Instant.parse(minimumReadAt))) {
                "The displayed read boundary was not confirmed."
            }
            Unit
        }

    }

    private fun messageInteractionPath(id: String, action: String, room: String?): String {
        val scope = room?.let { "?conversationId=" + anuxeveQuery(it) }.orEmpty()
        return "/api/messages/${roomReadPath(id)}/$action$scope"
    }

    private fun validateInteractionScope(receipt: JsonObject, owner: String, room: String?) {
        if (receipt.containsKey("scopeVersion") || receipt.containsKey("ownerId") || receipt.containsKey("roomId")) {
            val actualRoom = receipt["roomId"] as? JsonPrimitive
            if (receipt["scopeVersion"] != JsonPrimitive(1) || receipt["ownerId"] != JsonPrimitive(owner) ||
                actualRoom?.takeIf { it.isString }?.content.isNullOrBlank() ||
                (room != null && actualRoom != JsonPrimitive(room))) {
                throw kotlinx.serialization.SerializationException("Message action did not match the signed room.")
            }
        }
    }

    // reactions
    /** Explicit state: no legacy toggle fallback after an uncertain reply. */
    suspend fun react(messageId: String, userId: String, emoji: String, present: Boolean, expectedRoom: String? = null): PulseResult<ChatMessageDto> =
        post(
            messageInteractionPath(messageId, "react-state", expectedRoom),
            buildJsonObject {
                put("userId", userId)
                put("emoji", emoji)
                put("present", present)
            },
        ) { raw ->
            val envelope = requireNotNull(PulseJson.parseToJsonElement(raw) as? JsonObject) { "Reaction response is missing" }
            val receipt = requireNotNull(envelope["reaction"] as? JsonObject) { "Reaction state was not confirmed" }
            validateInteractionScope(receipt, userId, expectedRoom)
            require(receipt["messageId"] == JsonPrimitive(messageId) && receipt["emoji"] == JsonPrimitive(emoji) &&
                receipt["present"] == JsonPrimitive(present)) { "Reaction state acknowledgement did not match" }
            messageOf(raw).also { row ->
                require(row.id == messageId && (expectedRoom == null || row.conversationId == expectedRoom)) { "Reaction returned another message" }
                val confirmed = row.reactions.any { it.emoji == emoji && (it.userId == userId || it.userIds?.contains(userId) == true) }
                require(confirmed == present) { "Returned message did not contain the confirmed reaction state" }
            }
        }

    // users / identity
    /** GET /api/users → { users: [...] } (identity picker + contacts). */
    suspend fun users(query: String = "", viewer: String? = null): PulseResult<UsersPageDto> =
        get(if (query.isBlank()) "/api/users" else "/api/users?q=" + java.net.URLEncoder.encode(query, "UTF-8"),
            fresh = viewer != null) { raw ->
            val root = PulseJson.parseToJsonElement(raw) as? JsonObject ?: error("Contact directory is missing.")
            require(root["users"] is JsonArray) { "Contact directory is missing." }
            validateDirectoryScope(root, viewer, query, "", 100)
            val page = PulseJson.decodeFromString(UsersPageDto.serializer(), raw)
            require(page.users.all { it.id.isNotBlank() } && page.users.map { it.id }.distinct().size == page.users.size)
            if (root.containsKey("directoryScope")) {
                require(page.users.size <= 100 && root["hasMore"]?.toString() in setOf("true", "false") &&
                    (page.nextCursor != null) == page.hasMore && page.nextCursor?.isNotBlank() != false)
            }
            page
        }

    private fun validateDirectoryScope(root: JsonObject, viewer: String?, query: String, after: String, limit: Int) {
        if (!root.containsKey("directoryScope")) return // Legacy response, checked by the original transport and shape.
        val scope = root["directoryScope"] as? JsonObject ?: error("Contact directory scope is missing.")
        require(!viewer.isNullOrBlank() && scope["version"] == JsonPrimitive(1) && scope["viewerId"] == JsonPrimitive(viewer) &&
            scope["query"] == JsonPrimitive(query) && scope["after"] == JsonPrimitive(after) &&
            scope["limit"] == JsonPrimitive(limit)) { "Contact directory scope did not match." }
    }

    /** GET /api/users/check-username?username=x → { available, suggestion } (400 on invalid). */
    suspend fun checkUsername(username: String): PulseResult<UsernameCheckDto> =
        get("/api/users/check-username?username=" + java.net.URLEncoder.encode(username, "UTF-8")) {
            PulseJson.decodeFromString(UsernameCheckDto.serializer(), it)
        }

    /** GET registry/handles.json - the static CDN availability registry (the
     *  offline-first fallback when no live gateway answers). */
    suspend fun fetchHandleRegistry(): PulseResult<HandleRegistryDto> =
        get("/registry/handles.json") {
            PulseJson.decodeFromString(HandleRegistryDto.serializer(), it)
        }

    /** GET /api/users?name=X → { user } - case-insensitive lookup (404 when free). */
    suspend fun lookupUserByName(name: String): PulseResult<UserDto> =
        get("/api/users?name=" + java.net.URLEncoder.encode(name, "UTF-8")) {
            PulseJson.decodeFromString(UserDto.serializer(), PulseJson.parseToJsonElement(it).unwrapOrRoot("user").toString())
        }

    /**
     * POST /api/users { name, color, username? } → 201 { user, token }
     * (Wave 8: the response now also carries the session token) |
     * 409 username_taken | 409 name clash.
     */
    suspend fun createUser(name: String, color: String?, username: String? = null): PulseResult<UserAuthEnvelopeDto> =
        post(
            "/api/users",
            buildJsonObject {
                put("name", name)
                if (color != null) put("color", color)
                if (!username.isNullOrBlank()) put("username", username)
            },
        ) { decodeUserAuth(it) }

    /**
     * POST /api/users/login { name } → 200 { user, token } (ROTATES the
     * stored hash - the old token goes invalid) | 400 "Name is required." |
     * 404 "No identity with that name on this Pulse." - the honest copy
     * surfaces verbatim through the Failure.
     */
    suspend fun login(name: String): PulseResult<UserAuthEnvelopeDto> =
        post("/api/users/login", jsonOf("name" to name)) { decodeUserAuth(it) }

    suspend fun anuxeveAuthMode(): PulseResult<app.pulse.protocol.AnuxeveAuthModeDto> =
        get("/api/anuxeve/auth/status") { PulseJson.decodeFromString(app.pulse.protocol.AnuxeveAuthModeDto.serializer(),it) }
    private fun authFields(fields:Map<String,String>)=buildJsonObject { fields.forEach { (key,value)->put(key,value) } }
    suspend fun anuxeveAuthStart(action:String,fields:Map<String,String>): PulseResult<app.pulse.protocol.AnuxeveChallengeDto> =
        post("/api/anuxeve/auth/"+action,authFields(fields),timeoutMillis=15_000) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveChallengeDto.serializer(),it).also { receipt ->
                if(!Regex("^[a-f0-9]{48}$").matches(receipt.challengeId)||receipt.expiresInSeconds!=600)
                    throw kotlinx.serialization.SerializationException("Verification request not confirmed")
            }
        }
    suspend fun anuxeveAuthEnter(action:String,fields:Map<String,String>): PulseResult<UserAuthEnvelopeDto> =
        post("/api/anuxeve/auth/"+action, authFields(fields), timeoutMillis=15_000,
            signInPlatform="android") { decodeUserAuth(it) }
    /** Protected account addresses, codes and passwords are never sent through redirects
     * or re-resolved against a mutable endpoint configuration. */
    internal suspend fun <T> onProtectedAccountOrigin(origin:String,block:suspend (PulseApi)->T):T{
        val fixed=java.net.URI(origin)
        require(fixed.scheme.equals("https",ignoreCase=true)&&!fixed.host.isNullOrBlank()&&
            fixed.userInfo==null&&fixed.rawQuery==null&&fixed.rawFragment==null)
        val transport=http.config{followRedirects=false}
        return try{block(PulseApi(transport,gateway={origin}))}finally{transport.close()}
    }
    suspend fun anuxeveAuthReset(fields:Map<String,String>): PulseResult<app.pulse.protocol.AnuxeveResetDto> =
        post("/api/anuxeve/auth/reset-verify",authFields(fields),timeoutMillis=15_000) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveResetDto.serializer(),it)
        }

    // settings (Wave 8 - src/app/api/settings contract)

    /** GET /api/settings?userId= → { preferences } (defaults merged server-side). */
    suspend fun settings(userId: String, fresh: Boolean = true): PulseResult<SettingsEnvelopeDto> =
        get("/api/settings?userId=" + java.net.URLEncoder.encode(userId, "UTF-8"), fresh = fresh) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Missing settings snapshot")
            if (raw["preferences"] !is JsonObject ||
                (raw.containsKey("ownerId") && raw["ownerId"] != JsonPrimitive(userId))) {
                throw kotlinx.serialization.SerializationException("Settings were not confirmed for this account")
            }
            val envelope = it.decodeSettingsEnvelope()
            val revision = envelope.revision
            val preferences = envelope.preferences
            if (preferences == null || preferences.settingsFields().isEmpty() ||
                (raw.containsKey("revision") && (revision == null || revision < 0)) ||
                (raw.containsKey("ownerId") && revision == null)) {
                throw kotlinx.serialization.SerializationException("Incomplete settings snapshot")
            }
            envelope
        }

    /**
     * GET /api/users/[id]/phrases -> { phrases: [{id,text,position}] }.
     * R59 mirror parity: the quick-phrase chip rail above the room composer
     * reads the same server-backed rows the web renders (F-MS-29).
     */
    suspend fun quickPhrases(userId: String): PulseResult<List<Pair<String, String>>> =
        when (val result = phrases(userId)) {
            is PulseResult.Success -> PulseResult.Success(result.value.phrases.map { it.id to it.text })
            is PulseResult.Failure -> result
        }

    /**
     * PATCH /api/settings { userId, preferences } → { preferences }
     * (shallow-merged + clamped server-side).
     *
     * Section 13 item 1 - with the durable-receipt identity the write is a
     * replayable transaction: [clientId] (16-128 url-safe chars), [intentAtMs]
     * (patch-level stage moment) and [fieldTimesMs] (per-field stage moments)
     * serialize into the body ONLY when present, so legacy callers keep the
     * exact pre-Section-13 body. The response envelope also carries revision,
     * applied, superseded and replayed when the server supports it.
     */
    suspend fun updateSettings(
        userId: String,
        patch: WirePulsePrefs,
        clientId: String? = null,
        intentAtMs: Long? = null,
        fieldTimesMs: Map<String, Long> = emptyMap(),
    ): PulseResult<SettingsEnvelopeDto> =
        patch("/api/settings", patch.toPatchJson(userId, clientId, intentAtMs, fieldTimesMs)) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Missing settings receipt")
            val receipt = it.decodeSettingsEnvelope()
            val revision = receipt.revision
            if (raw["preferences"] !is JsonObject || receipt.preferences?.settingsFields()?.isNotEmpty() != true ||
                (raw.containsKey("ownerId") && (raw["ownerId"] != JsonPrimitive(userId) || revision == null)) ||
                (raw.containsKey("revision") && (revision == null || raw["revision"] != JsonPrimitive(revision) || revision < 0))) {
                throw kotlinx.serialization.SerializationException("Settings were not confirmed for this account")
            }
            receipt
        }

    /**
     * Shared {user, token} decode. `user` unwraps from a nested envelope when
     * present, else the root (pre-Wave-8 servers returned `{user}` without
     * the token); `token` is the top-level 64-hex credential.
     */
    private fun decodeUserAuth(body: String): UserAuthEnvelopeDto {
        val root = PulseJson.parseToJsonElement(body)
        val user = PulseJson.decodeFromJsonElement(UserDto.serializer(), root.unwrapOrRoot("user"))
        val token = (root as? JsonObject)?.get("token") as? kotlinx.serialization.json.JsonPrimitive
        return UserAuthEnvelopeDto(user = user, token = token?.takeIf { it.isString }?.content)
    }

    /** Small action POSTs (read/react/block/report) share one runner. */
    suspend fun postAction(path: String, body: JsonObject? = null): PulseResult<Unit> =
        post(path, body)

    /** Small action PATCHes (pin/mute/archive/mark-unread/draft) share one runner. */
    suspend fun patchAction(path: String, body: JsonObject? = null): PulseResult<Unit> =
        patch(path, body)

    data class ConversationPreferenceAcknowledgement(val timestamp: String?, val epochMillis: Long?)

    private fun preferenceReceipt(text: String, room: String, owner: String, field: String,
        expected: kotlinx.serialization.json.JsonElement, timestampField: String, enabled: Boolean): ConversationPreferenceAcknowledgement {
        val body = PulseJson.parseToJsonElement(text) as? JsonObject
            ?: throw kotlinx.serialization.SerializationException("Conversation setting receipt is missing")
        if (body["ok"] != JsonPrimitive(true) || body["conversationPreferenceVersion"] != JsonPrimitive(1) ||
            body["conversationId"] != JsonPrimitive(room) || body["userId"] != JsonPrimitive(owner) || body[field] != expected)
            throw kotlinx.serialization.SerializationException("Conversation setting owner or value was not confirmed")
        val raw = body[timestampField]
        if (!enabled) {
            if (raw != JsonNull) throw kotlinx.serialization.SerializationException("Cleared setting was not confirmed")
            return ConversationPreferenceAcknowledgement(null, null)
        }
        val stamp = (raw as? JsonPrimitive)?.takeIf { it.isString }?.content
            ?: throw kotlinx.serialization.SerializationException("Setting timestamp was not confirmed")
        val millis = runCatching { java.time.Instant.parse(stamp).toEpochMilli() }.getOrNull()
            ?: throw kotlinx.serialization.SerializationException("Setting timestamp is invalid")
        return ConversationPreferenceAcknowledgement(stamp, millis)
    }
    private fun preferencePath(room: String, action: String) = "/api/conversations/" +
        java.net.URLEncoder.encode(room, "UTF-8").replace("+", "%20") + "/" + action

    suspend fun setConversationPinned(room: String, owner: String, pinned: Boolean): PulseResult<ConversationPreferenceAcknowledgement> =
        patch(preferencePath(room, "pin"), jsonOf("userId" to owner, "pinned" to pinned)) {
            preferenceReceipt(it, room, owner, "pinned", JsonPrimitive(pinned), "pinnedAt", pinned)
        }
    suspend fun setConversationArchived(room: String, owner: String, archived: Boolean): PulseResult<ConversationPreferenceAcknowledgement> =
        patch(preferencePath(room, "archive"), jsonOf("userId" to owner, "archived" to archived)) {
            preferenceReceipt(it, room, owner, "archived", JsonPrimitive(archived), "archivedAt", archived)
        }
    suspend fun setConversationMuted(room: String, owner: String, until: String?): PulseResult<ConversationPreferenceAcknowledgement> {
        if (until !in listOf(null, "8h", "1w", "always"))
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Unknown mute duration")
        val preset = until?.let { JsonPrimitive(it) } ?: JsonNull
        return patch(preferencePath(room, "mute"), buildJsonObject { put("userId", owner); put("until", preset) }) {
            preferenceReceipt(it, room, owner, "mutePreset", preset, "mutedUntil", until != null)
        }
    }

    // Wave 1 messaging surface (spec §1.1)

    /** `{message: ChatMessage}` unwrap shared by the edit/pin actions. */
    private fun messageOf(json: String): ChatMessageDto =
        PulseJson.decodeFromString(
            ChatMessageDto.serializer(),
            PulseJson.parseToJsonElement(json).unwrapOrRoot("message").toString(),
        )

    /** PATCH /api/messages/{id} { userId, content } → { message } (sender-only edit). */
    suspend fun editMessage(messageId: String, userId: String, content: String): PulseResult<ChatMessageDto> =
        patch("/api/messages/$messageId", jsonOf("userId" to userId, "content" to content)) { messageOf(it) }

    /** Explicit addition; no legacy toggle fallback on an uncertain response. */
    suspend fun pinMessage(messageId: String, userId: String, expectedRoom: String? = null): PulseResult<ChatMessageDto> =
        post(messageInteractionPath(messageId, "pin-state", expectedRoom), jsonOf("userId" to userId, "pinned" to true)) { raw ->
            val envelope = requireNotNull(PulseJson.parseToJsonElement(raw) as? JsonObject) { "Pin response is missing" }
            val receipt = requireNotNull(envelope["pin"] as? JsonObject) { "Pin state was not confirmed" }
            validateInteractionScope(receipt, userId, expectedRoom)
            require(receipt["messageId"] == JsonPrimitive(messageId) && receipt["pinned"] == JsonPrimitive(true)) {
                "Pin state acknowledgement did not match"
            }
            messageOf(raw).also { row ->
                require(row.id == messageId && (expectedRoom == null || row.conversationId == expectedRoom) && row.deletedAt == null && row.viewOnce != true && row.pinnedAt != null) { "The pin update was not confirmed" }
            }
        }

    suspend fun unpinMessage(messageId: String, userId: String, expectedRoom: String? = null): PulseResult<Unit> =
        deleteWithBody(messageInteractionPath(messageId, "pin", expectedRoom), userId) { raw ->
            val ack = PulseJson.decodeFromString(app.pulse.protocol.UnpinAckDto.serializer(), raw)
            if (!ack.unpinned) throw kotlinx.serialization.SerializationException("Unpin was not acknowledged")
            val envelope = PulseJson.parseToJsonElement(raw) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Pin response is missing")
            if (envelope.containsKey("pin")) {
                val receipt = envelope["pin"] as? JsonObject
                    ?: throw kotlinx.serialization.SerializationException("Unpin receipt is missing")
                validateInteractionScope(receipt, userId, expectedRoom)
                require(receipt["messageId"] == JsonPrimitive(messageId) && receipt["pinned"] == JsonPrimitive(false))
            }
            Unit
        }

    suspend fun unpinReviewedMessage(messageId: String, owner: String, room: String, expectedPinnedAt: String): PulseResult<Unit> =
        post(messageInteractionPath(messageId, "reviewed-unpin", room),
            jsonOf("userId" to owner, "expectedPinnedAt" to expectedPinnedAt)) { raw ->
            val envelope = requireNotNull(PulseJson.parseToJsonElement(raw) as? JsonObject)
            val proof = requireNotNull(envelope["pin"] as? JsonObject)
            validateInteractionScope(proof, owner, room)
            require(envelope["unpinned"] == JsonPrimitive(true) && proof["scopeVersion"] == JsonPrimitive(1) &&
                proof["ownerId"] == JsonPrimitive(owner) && proof["roomId"] == JsonPrimitive(room) &&
                proof["messageId"] == JsonPrimitive(messageId) && proof["pinned"] == JsonPrimitive(false) &&
                proof["unpinReviewVersion"] == JsonPrimitive(1) && proof["expectedPinnedAt"] == JsonPrimitive(expectedPinnedAt) &&
                (proof["removed"] == JsonPrimitive(true) || proof["removed"] == JsonPrimitive(false))) {
                "The reviewed pin removal was not confirmed."
            }
            val latest = messageOf(raw)
            require(latest.id == messageId && latest.conversationId == room && latest.pinnedAt == null &&
                latest.deletedAt == null && latest.viewOnce != true)
        }

    suspend fun savedStates(owner: String, ids: List<String>): PulseResult<app.pulse.protocol.SavedStatesDto> =
        post("/api/users/$owner/saved-state", buildJsonObject { put("ids", kotlinx.serialization.json.JsonArray(ids.map { kotlinx.serialization.json.JsonPrimitive(it) })) }) { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.SavedStatesDto.serializer(), raw).also { page ->
                require(page.savedStateVersion == 2 && page.userId == owner && page.states.size == ids.size && page.states.map { it.messageId }.toSet() == ids.toSet())
                page.states.forEach { it.validateSavedState(owner, it.messageId) }
            }
        }

    suspend fun applySavedIntent(intent: app.pulse.protocol.SavedIntentDto): PulseResult<app.pulse.protocol.SavedStateReceiptDto> =
        post("/api/messages/${intent.messageId}/save-state", buildJsonObject {
            put("userId", intent.owner); put("saved", intent.saved); put("clientId", intent.clientId)
            intent.expectedRevision?.let { put("expectedRevision", it) }
            intent.predecessorClientId?.let { put("predecessorClientId", it) }
        }) { raw -> PulseJson.decodeFromString(app.pulse.protocol.SavedStateReceiptDto.serializer(), raw).also { it.validateSavedState(intent.owner, intent.messageId, intent) } }

    /** Explicit state only; never fall back to a toggle after response loss. */
    suspend fun setMessageSaved(messageId: String, userId: String, saved: Boolean): PulseResult<app.pulse.protocol.SavedStateReceiptDto> =
        post("/api/messages/$messageId/save-state", jsonOf("userId" to userId, "saved" to saved)) { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.SavedStateReceiptDto.serializer(), raw).also { receipt ->
                require(receipt.savedReceiptVersion == 1 && receipt.userId == userId && receipt.messageId == messageId && receipt.saved == saved) {
                    "Saved state was not confirmed."
                }
                val stamp = receipt.savedAt
                if (saved) java.time.Instant.parse(requireNotNull(stamp) { "Saved timestamp was not confirmed." })
                else require(stamp == null) { "Removal returned a saved timestamp." }
            }
        }

    /** An empty pin list may clear cached flags only when its scope and shape are valid. */
    suspend fun pinnedMessages(conversationId: String, userId: String): PulseResult<PinnedPageDto> =
        get("/api/conversations/${roomReadPath(conversationId)}/pinned?userId=" + java.net.URLEncoder.encode(userId, "UTF-8"),
            fresh = true) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Missing pin snapshot")
            val nodes = raw["messages"] as? kotlinx.serialization.json.JsonArray
                ?: throw kotlinx.serialization.SerializationException("Missing pin list")
            val versioned = raw.containsKey("pinSnapshotVersion")
            val scoped = versioned || raw.containsKey("ownerId") || raw.containsKey("roomId")
            val complete = if (versioned)
                raw["pinSnapshotVersion"] == JsonPrimitive(1) && raw["complete"] == JsonPrimitive(true)
            else nodes.size < 100 // the older Go response was capped without a completion marker
            if (scoped && (raw["ownerId"] != JsonPrimitive(userId) ||
                    raw["roomId"] != JsonPrimitive(conversationId) || !complete)) {
                throw kotlinx.serialization.SerializationException("A complete pin snapshot was not confirmed for this chat")
            }
            val messages = nodes.map { row -> PulseJson.decodeFromJsonElement(ChatMessageDto.serializer(), row) }
            if (messages.any { row ->
                    row.id.isBlank() || row.id.startsWith("local_") || row.conversationId != conversationId ||
                        row.pinnedAt.isNullOrBlank() || row.deletedAt != null || row.viewOnce == true
                } || messages.map { row -> row.id }.toSet().size != messages.size) {
                throw kotlinx.serialization.SerializationException("Invalid or duplicate pinned messages")
            }
            PinnedPageDto(messages)
        }

    private class ThreadPageFailure(val failure: PulseResult.Failure) : Exception(failure.message)

    /** Complete native thread assembled from bounded, reauthorized server pages. */
    suspend fun thread(rootId: String, userId: String, retainedOnly: Boolean = false): PulseResult<ThreadPageDto> = try {
        PulseResult.Success(CompleteThread.load(rootId, retainedOnly = retainedOnly) { cursor ->
            val path = "/api/messages/$rootId/thread-page?limit=100&userId=" + java.net.URLEncoder.encode(userId, "UTF-8") +
                (if (retainedOnly) "&retainedThread=1" else "") +
                (cursor?.let { "&cursor=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: "")
            when (val result = get(path, fresh = retainedOnly) { PulseJson.decodeFromString(app.pulse.protocol.ThreadSliceDto.serializer(), it) }) {
                is PulseResult.Success -> result.value
                is PulseResult.Failure -> {
                    // A missing route or credential/proxy refusal is NOT proof
                    // of revoked thread access; do not poison the denial ledger.
                    val expected = when (result.status) { 403 -> "thread_access"; 404 -> "thread_missing"; 410 -> "thread_gone"; else -> null }
                    throw ThreadPageFailure(if (expected != null && result.code != expected)
                        result.copy(kind = PulseResult.Failure.Kind.VALIDATION, status = 409,
                            message = "The gateway could not verify this thread. Update it and try again.") else result)
                }
            }
        })
    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: ThreadPageFailure) {
        error.failure
    } catch (error: Exception) {
        PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, error.message ?: "Complete thread history was not confirmed.")
    }

    /** GET /api/conversations/{id}/messages?limit=100&q= - in-conversation search
     *  (case-insensitive substring on content + fileName, asc, hasMore:false). */
    private fun roomReadPath(room: String): String =
        java.net.URLEncoder.encode(room, "UTF-8").replace("+", "%20")

    suspend fun searchInConversation(conversationId: String, query: String, limit: Int = 100,
                                     expectedOwner: String? = null): PulseResult<MessagesPageDto> =
        get(
            "/api/conversations/${roomReadPath(conversationId)}/messages?limit=$limit&q=" +
                java.net.URLEncoder.encode(query, "UTF-8") +
                (expectedOwner?.let { "&userId=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: ""),
            fresh = true,
        ) {
            scopedHistoryPage(it, conversationId, expectedOwner)
        }

    /** POST /api/uploads { dataUrl, clientKey? } → 201 { filePath, imagePath } - base64
     * data URL, NOT multipart. clientKey is the R42 stable upload receipt: a
     * lost-ack retry with the same key replays the SAME stored file instead
     * of minting a second orphan copy server-side. */
    suspend fun supportsVideoStories(): Boolean = when (val response = get("/api/health") { raw ->
        val fields = PulseJson.parseToJsonElement(raw) as? JsonObject
        fields?.get("service") == JsonPrimitive("anuxeve-go") &&
            fields?.get("nativeVideoStoriesVersion") == JsonPrimitive(1)
    }) {
        is PulseResult.Success -> response.value
        is PulseResult.Failure -> false
    }

    suspend fun uploadStoryVideo(owner:String,bytes: ByteArray, clientKey: String): PulseResult<String> {
        if (bytes.isEmpty() || bytes.size > 10 * 1024 * 1024) {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Choose an MP4 no larger than 10 MiB.")
        }
        val dataUrl = "data:video/mp4;base64," + android.util.Base64.encodeToString(bytes, android.util.Base64.NO_WRAP)
        return post("/api/stories/video-upload", jsonOf("dataUrl" to dataUrl, "clientKey" to clientKey), timeoutMillis = 45_000) {
            val result=PulseJson.decodeFromString(UploadResultDto.serializer(),it)
            if(result.receipt?.matches(owner,clientKey,"video/mp4",bytes)==false)
                throw kotlinx.serialization.SerializationException("Story video upload did not match the request")
            val path=result.filePath
            requireNotNull(path?.takeIf { value -> Regex("^[a-f0-9]{32}\\.mp4$").matches(value) }) {
                "Video upload was not confirmed."
            }
        }
    }

    internal suspend fun downloadReviewedProfileAvatar(owner: String, subject: String?, path: String): PulseResult<ByteArray> {
        val file = path.removePrefix("/api/uploads/")
        val identity = Regex("[A-Za-z0-9_-]{1,128}")
        val forbidden = PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Profile avatar unavailable.")
        if (!gateway().startsWith("https://", ignoreCase = true) || !identity.matches(owner) ||
            (subject != null && !identity.matches(subject)) ||
            !file.matches(Regex("[a-f0-9]{32}[.](jpg|png|webp)"))) return forbidden
        val type = when (file.substringAfterLast('.')) {
            "jpg" -> "image/jpeg"
            "png" -> "image/png"
            else -> "image/webp"
        }
        val route = "/api/anuxeve/profile-avatar/$file" + (subject?.let { "?subject=$it" } ?: "")
        return downloadStoryBytes(route, setOf(type)) { headers ->
            val actual = headers["X-Anuxeve-Avatar-Subject"]
            headers["X-Anuxeve-Avatar-Viewer"] == owner && headers["X-Anuxeve-Avatar-File"] == file &&
                actual != null && identity.matches(actual) && (subject == null || subject == actual)
        }
    }

    internal suspend fun claimReviewedViewOnce(owner: String, room: String, id: String,
        parent: String?, sender: String): PulseResult<app.pulse.protocol.ViewOnceReceiptDto> {
        if (!gateway().startsWith("https://", ignoreCase = true) || bearerToken().isNullOrBlank())
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "This photo is unavailable.")
        return post("/api/messages/" + roomReadPath(id) + "/viewed", buildJsonObject {
            put("userId", owner)
            put("grantVersion", 2)
            put("review", buildJsonObject {
                put("roomId", room); put("messageId", id); put("parentId", parent?.let { JsonPrimitive(it) } ?: JsonNull)
            })
        }) { raw ->
            val envelope = PulseJson.parseToJsonElement(raw) as? JsonObject ?: error("Missing one-time photo receipt")
            val proof = envelope["openScope"] as? JsonObject
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.ViewOnceReceiptDto.serializer(), raw)
            val message = receipt.message
            require(proof != null && proof["version"] == JsonPrimitive(2) && proof["viewerId"] == JsonPrimitive(owner) &&
                proof["roomId"] == JsonPrimitive(room) && proof["messageId"] == JsonPrimitive(id) &&
                proof["parentId"] == (parent?.let { JsonPrimitive(it) } ?: JsonNull) &&
                (envelope["consumed"] == JsonPrimitive(true) || envelope["consumed"] == JsonPrimitive(false)) &&
                message.id == id && message.conversationId == room && message.parentId == parent &&
                message.senderId == sender && message.viewOnce == true && message.imagePath == "/api/messages/$id/view-once") {
                "The one-time photo did not match this thread"
            }
            require(receipt.openURL == null && envelope.containsKey("grantToken") &&
                if (receipt.consumed) receipt.grantToken?.matches(Regex("[a-f0-9]{48}")) == true &&
                    !message.viewedAt.isNullOrBlank() && message.viewedBy == JsonPrimitive(owner)
                else receipt.grantToken == null) { "The one-time grant was not confirmed." }
            receipt
        }
    }

    internal suspend fun downloadReviewedViewOnce(room: String, id: String, parent: String?, grant: String): PulseResult<ByteArray> {
        val pattern = Regex("[A-Za-z0-9_-]{1,128}")
        if (!pattern.matches(room) || !pattern.matches(id) || (parent != null && !pattern.matches(parent)) ||
            !grant.matches(Regex("[a-f0-9]{48}")) ||
            !gateway().startsWith("https://", ignoreCase = true)) {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Photo unavailable.")
        }
        val path = "/api/v2/one-time-photos/$id?reviewed=2&roomId=" + room + (parent?.let { "&parentId=$it" } ?: "")
        return when (val result = downloadStoryBytes(path, setOf("image/jpeg", "image/png", "image/webp"),
            oneTimeGrant = grant) { headers ->
                headers["X-Anuxeve-Once-Version"] == "2" && headers["X-Anuxeve-Once-Room"] == room &&
                    headers["X-Anuxeve-Once-Message"] == id && headers["X-Anuxeve-Once-Parent"] == parent
            }) {
            is PulseResult.Success -> result
            is PulseResult.Failure -> result.copy(message = "This one-time photo could not be displayed.")
        }
    }

    private fun retainedAttachmentPath(room: String, root: String, id: String, proof: Boolean): String? {
        val identity = Regex("[A-Za-z0-9_-]{1,128}")
        if (!gateway().startsWith("https://", ignoreCase = true) || !listOf(room, root, id).all(identity::matches) ||
            root == id || id.startsWith("local_")) return null
        return "/api/v2/rooms/$room/attachments/$id" + (if (proof) "/proof" else "") + "?retainedRoot=$root"
    }

    internal suspend fun retainedAttachment(room: String, root: String, id: String, kind: String):
        PulseResult<app.pulse.domain.repository.PulseRepository.RetainedAttachment> {
        val unavailable = PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Attachment unavailable.")
        val path = retainedAttachmentPath(room, root, id, false) ?: return unavailable
        val types = when (kind) {
            "file" -> setOf("text/plain", "text/csv", "application/pdf")
            "voice" -> setOf("audio/mp4","audio/x-m4a","audio/aac","audio/webm","audio/mpeg","audio/ogg","audio/wav","audio/x-wav")
            else -> return unavailable
        }
        var mime: String? = null
        return when (val response = downloadStoryBytes(path, types, confirmsBody = { headers, bytes ->
            headers[HttpHeaders.ContentLength]?.toIntOrNull() == bytes.size &&
                (kind != "file" || bytes.size <= (if (mime == "application/pdf") 4_194_304 else 524_288))
        }) { headers ->
            mime = headers[HttpHeaders.ContentType]?.substringBefore(';')
            headers["X-Anuxeve-Retained-Root"] == root && headers["X-Anuxeve-Attachment-Room"] == room &&
                headers["X-Anuxeve-Attachment-Message"] == id
        }) {
            is PulseResult.Failure -> response
            is PulseResult.Success -> {
                val type = mime ?: return unavailable
                val digest = java.security.MessageDigest.getInstance("SHA-256").digest(response.value).joinToString("") { "%02x".format(it) }
                PulseResult.Success(app.pulse.domain.repository.PulseRepository.RetainedAttachment(response.value, type, digest))
            }
        }
    }

    internal suspend fun retainedAttachmentProof(owner: String, room: String, root: String, id: String,
        attachment: app.pulse.domain.repository.PulseRepository.RetainedAttachment): PulseResult<Long?> {
        val path = retainedAttachmentPath(room, root, id, true)
            ?: return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Attachment unavailable.")
        return get(path, fresh = true) { raw ->
            val json = PulseJson.parseToJsonElement(raw).jsonObject
            val expiry = json["expiresAt"]
            val at = if (expiry == JsonNull) null else
                app.pulse.domain.sync.messageExpiryEpochMs((expiry as? JsonPrimitive)?.takeIf { it.isString }?.content)
            requireReadContract(json["attachmentProofVersion"] == JsonPrimitive(1) &&
                json["userId"] == JsonPrimitive(owner) && json["conversationId"] == JsonPrimitive(room) &&
                json["messageId"] == JsonPrimitive(id) && json["retainedRootId"] == JsonPrimitive(root) &&
                json["mediaType"] == JsonPrimitive(attachment.mime) && json["byteLength"] == JsonPrimitive(attachment.bytes.size) &&
                json["sha256"] == JsonPrimitive(attachment.digest) && (expiry == JsonNull || at != null) &&
                (at == null || at > System.currentTimeMillis()))
            at
        }
    }

    internal suspend fun confirmReviewedRoomPhoto(owner: String, room: String, id: String, parent: String?,
        reviewed: String, length: Int, digest: String, retained: Boolean = false): PulseResult<Long?> {
        val identifier = Regex("[A-Za-z0-9_-]{1,128}")
        val unavailable = PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Photo unavailable.")
        if (!identifier.matches(owner) || !identifier.matches(room) || !identifier.matches(id) ||
            (parent != null && !identifier.matches(parent)) || (retained && parent == null) || length !in 1..10_485_760 ||
            !Regex("[a-f0-9]{64}").matches(digest) || !gateway().startsWith("https://", ignoreCase = true)) return unavailable
        val route = "/api/v2/rooms/$room/attachments/$id"
        val asset = if (reviewed == route) null else {
            reviewed.removePrefix("/api/uploads/").takeIf { Regex("[a-f0-9]{32}[.](jpg|png|webp)").matches(it) }
                ?: return unavailable
        }
        val expectedType = when (asset?.substringAfterLast('.')) {
            "jpg" -> "image/jpeg"
            "png" -> "image/png"
            "webp" -> "image/webp"
            else -> null
        }
        val query = listOfNotNull(asset?.let { "asset=$it" }, parent?.takeIf { retained }?.let { "retainedRoot=$it" })
        return get(route + "/photo-proof" + query.takeIf { it.isNotEmpty() }?.joinToString("&", prefix = "?").orEmpty(), fresh = true) { text ->
            val proof = requireNotNull(PulseJson.parseToJsonElement(text) as? JsonObject)
            val actualAsset = (proof["asset"] as? JsonPrimitive)?.takeIf { it.isString }?.content
            val media = (proof["mediaType"] as? JsonPrimitive)?.takeIf { it.isString }?.content
            val expires = proof["expiresAt"]
            val expiry = if (expires == JsonNull) null else
                app.pulse.domain.sync.messageExpiryEpochMs((expires as? JsonPrimitive)?.takeIf { it.isString }?.content)
            requireReadContract(proof["photoProofVersion"] == JsonPrimitive(1) &&
                proof["viewerId"] == JsonPrimitive(owner) && proof["roomId"] == JsonPrimitive(room) &&
                proof["messageId"] == JsonPrimitive(id) && proof["threadRootId"] == JsonPrimitive(parent.orEmpty()) &&
                (!retained || proof["retainedRootId"] == JsonPrimitive(parent.orEmpty())) &&
                proof["byteLength"] == JsonPrimitive(length) && proof["sha256"] == JsonPrimitive(digest) &&
                actualAsset != null && (actualAsset.isEmpty() || Regex("[a-f0-9]{32}[.](jpg|png|webp)").matches(actualAsset)) &&
                (asset == null || actualAsset == asset) && media in setOf("image/jpeg", "image/png", "image/webp") &&
                (expectedType == null || media == expectedType) && (expires == JsonNull || expiry != null) &&
                (expiry == null || expiry > System.currentTimeMillis()))
            expiry
        }
    }

    internal suspend fun downloadReviewedRoomPhoto(context: android.content.Context, room: String, id: String, reviewed: String,
        unmetered: Boolean, current: () -> Boolean, retainedRoot: String? = null): PulseResult<ByteArray> {
        val idPattern = Regex("[A-Za-z0-9_-]{1,128}")
        val forbidden = PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Photo unavailable.")
        val route = "/api/v2/rooms/$room/attachments/$id"
        if (!current() || !idPattern.matches(room) || !idPattern.matches(id) ||
            (retainedRoot != null && !idPattern.matches(retainedRoot)) ||
            !gateway().startsWith("https://", ignoreCase = true)) return forbidden
        val asset = if (reviewed == route) null else {
            reviewed.removePrefix("/api/uploads/").takeIf { Regex("[a-f0-9]{32}[.](jpg|png|webp)").matches(it) }
                ?: return forbidden
        }
        val path = route + "?photo=1" + (asset?.let { "&asset=$it" } ?: "") +
            (retainedRoot?.let { "&retainedRoot=$it" } ?: "")
        val types = when (asset?.substringAfterLast('.')) {
            "jpg" -> setOf("image/jpeg")
            "png" -> setOf("image/png")
            "webp" -> setOf("image/webp")
            else -> setOf("image/jpeg", "image/png", "image/webp")
        }
        fun matches(header: (String) -> String?): Boolean =
            header("X-Anuxeve-Photo-Room") == room && header("X-Anuxeve-Photo-Message") == id &&
                (asset == null || header("X-Anuxeve-Photo-Asset") == asset) &&
                (retainedRoot == null || header("X-Anuxeve-Retained-Root") == retainedRoot)
        if (!unmetered) return downloadStoryBytes(path, types) { headers -> matches { headers[it] } }

        // An automatic Wi-Fi-only request never goes through the default
        // client. Dials (including DNS) are pinned to the reviewed Network.
        // On handoff cancel/stop and never retry onto the cellular network.
        if (android.os.Build.VERSION.SDK_INT < android.os.Build.VERSION_CODES.M) return offlineFailure
        return kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            val manager = context.getSystemService(android.content.Context.CONNECTIVITY_SERVICE)
                as? android.net.ConnectivityManager ?: return@withContext offlineFailure
            val network = manager.activeNetwork ?: return@withContext offlineFailure
            fun live(): Boolean = current() && manager.activeNetwork == network && !manager.isActiveNetworkMetered &&
                manager.getNetworkCapabilities(network)?.let { capabilities ->
                    capabilities.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET) &&
                        capabilities.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_NOT_METERED)
                } == true
            if (!live()) return@withContext offlineFailure
            val token = bearerToken()?.takeIf { it.isNotBlank() } ?: return@withContext forbidden
            val limit = 10 * 1024 * 1024
            val until = android.os.SystemClock.elapsedRealtime() + 30_000L
            var connection: javax.net.ssl.HttpsURLConnection? = null
            try {
                val conn = network.openConnection(java.net.URL(url(path))) as? javax.net.ssl.HttpsURLConnection
                    ?: return@withContext forbidden
                connection = conn
                conn.instanceFollowRedirects = false
                conn.useCaches = false
                conn.connectTimeout = 6_000
                conn.readTimeout = 6_000
                conn.setRequestProperty("Authorization", "Bearer $token")
                conn.setRequestProperty("Cache-Control", "no-cache, no-store")
                if (!live()) return@withContext offlineFailure
                val code = conn.responseCode
                if (!live()) return@withContext offlineFailure
                if (code != 200) return@withContext failureOf(code, "", null, null)
                if (conn.contentType?.substringBefore(';') !in types || conn.contentLength > limit ||
                    !matches { conn.getHeaderField(it) }) return@withContext forbidden
                val out = java.io.ByteArrayOutputStream()
                conn.inputStream.use { input ->
                    val buffer = ByteArray(32 * 1024)
                    while (true) {
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        if (!live() || android.os.SystemClock.elapsedRealtime() > until) return@withContext offlineFailure
                        val count = input.read(buffer)
                        if (count < 0) break
                        if (out.size() + count > limit) return@withContext forbidden
                        out.write(buffer, 0, count)
                    }
                }
                if (!live() || out.size() == 0) forbidden else PulseResult.Success(out.toByteArray())
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                forbidden
            } finally {
                connection?.disconnect()
            }
        }
    }

    private data class GroupPhotoAddress(val route: String, val file: String, val mime: String)

    private fun groupPhotoAddress(room: String, path: String): GroupPhotoAddress? {
        val file = path.removePrefix("/api/uploads/").takeIf { Regex("[a-f0-9]{32}[.](jpg|png|webp)").matches(it) }
        if (!Regex("g_[A-Za-z0-9_-]{1,126}").matches(room) || file == null ||
            !gateway().startsWith("https://", ignoreCase = true))
            return null
        val type = when (file.substringAfterLast('.')) {
            "jpg" -> "image/jpeg"
            "png" -> "image/png"
            else -> "image/webp"
        }
        return GroupPhotoAddress("/api/v2/rooms/$room/group-photo/$file", file, type)
    }

    internal suspend fun downloadGroupPhoto(owner: String, room: String, path: String): PulseResult<ByteArray> {
        val address = groupPhotoAddress(room, path)
            ?: return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Group photo unavailable.")
        return downloadStoryBytes(address.route, setOf(address.mime)) { headers ->
            matchesGroupPhoto(headers, owner, room, address.file)
        }
    }

    private fun matchesGroupPhoto(headers: io.ktor.http.Headers, owner: String, room: String, file: String): Boolean {
        val version = headers["X-Anuxeve-Group-Photo-Review"]
        val viewer = headers["X-Anuxeve-Group-Photo-Viewer"]
        return headers["X-Anuxeve-Group-Photo-Room"] == room && headers["X-Anuxeve-Group-Photo-File"] == file &&
            ((version == null && viewer == null) || (version == "1" && viewer == owner))
    }

    internal suspend fun confirmGroupPhoto(owner: String, room: String, path: String,
        requireOwnSelection: Boolean = false): PulseResult<Unit> {
        val unavailable = PulseResult.Failure(PulseResult.Failure.Kind.FORBIDDEN, "Group photo unavailable.")
        val address = groupPhotoAddress(room, path) ?: return unavailable
        if (owner.isBlank() || bearerToken()?.isNotBlank() != true) return unavailable
        return try {
            val response = http.head(url(address.route)) {
                authHeader()
                if (requireOwnSelection) header("X-Anuxeve-Group-Photo-Selection", "1")
                header(HttpHeaders.CacheControl, "no-cache, no-store")
                timeout { requestTimeoutMillis = 6_000 }
            }
            val headers = response.headers
            val length = headers[HttpHeaders.ContentLength]?.toLongOrNull()
            val matched = response.status.value == 200 && matchesGroupPhoto(headers, owner, room, address.file) &&
                headers[HttpHeaders.ContentType]?.substringBefore(';') == address.mime &&
                length != null && length in 1L..10_485_760L &&
                (!requireOwnSelection || (headers["X-Anuxeve-Group-Photo-Review"] == "1" &&
                    headers["X-Anuxeve-Group-Photo-Own-Selection"] == "1"))
            if (matched) PulseResult.Success(Unit) else unavailable
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            unavailable
        }
    }

    internal suspend fun downloadProfileCover(subject: String, path: String): PulseResult<ByteArray> {
        val pattern = Regex("(?:/api/uploads/)?([a-f0-9]{32}\\.(?:jpg|png|webp))")
        val file = pattern.matchEntire(path)?.groupValues?.get(1)
        if (!Regex("[A-Za-z0-9_-]{1,128}").matches(subject) || file == null ||
            !gateway().startsWith("https://", ignoreCase = true))
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Profile cover address could not be verified.")
        val type = when (file.substringAfterLast('.')) {
            "jpg" -> "image/jpeg"
            "png" -> "image/png"
            else -> "image/webp"
        }
        return downloadStoryBytes("/api/anuxeve/profile-cover/$subject/$file", setOf(type)) { headers ->
            headers["X-Anuxeve-Cover-Subject"] == subject && headers["X-Anuxeve-Cover-File"] == file
        }
    }

    internal suspend fun downloadStoryPhoto(storyId: String, path: String): PulseResult<ByteArray> {
        val native = Regex("/api/v2/stories/[A-Za-z0-9_-]{1,128}/media")
        val file = path.removePrefix("/api/uploads/").removePrefix("/")
        val relative = when {
            !Regex("[A-Za-z0-9_-]{1,128}").matches(storyId) -> null
            native.matches(path) -> path.takeIf { it == "/api/v2/stories/$storyId/media" }
            file.matches(Regex("[a-zA-Z0-9][a-zA-Z0-9._-]{0,180}")) -> "/api/uploads/$file"
            else -> null
        } ?: return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Photo address could not be verified.")
        return downloadStoryBytes(relative, setOf("image/jpeg", "image/png", "image/webp"))
    }

    internal suspend fun downloadStoryVideo(owner: String, storyId: String, path: String): PulseResult<ByteArray> {
        if (owner.isBlank() || !Regex("[A-Za-z0-9_-]{1,128}").matches(storyId) ||
            path != "/api/v2/stories/$storyId/media") {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Video address could not be verified.")
        }
        val digestPattern = Regex("[a-f0-9]{64}")
        return downloadStoryBytes(path, setOf("video/mp4"), storyVideoReceipt = true,
            confirmsBody = { headers, body ->
                val actual = java.security.MessageDigest.getInstance("SHA-256").digest(body)
                    .joinToString("") { "%02x".format(it.toInt() and 0xff) }
                headers["X-Anuxeve-Story-Video-Bytes"]?.toIntOrNull() == body.size &&
                    headers["X-Anuxeve-Story-Video-Sha256"] == actual
            }) { headers ->
            headers["X-Anuxeve-Story-Video-Version"] == "1" &&
                headers["X-Anuxeve-Story-Video-Viewer"] == owner &&
                headers["X-Anuxeve-Story-Video-Id"] == storyId &&
                headers["X-Anuxeve-Story-Video-Bytes"]?.toIntOrNull()?.let { it in 1..(10 * 1024 * 1024) } == true &&
                headers["X-Anuxeve-Story-Video-Sha256"]?.let(digestPattern::matches) == true
        }
    }

    private suspend fun downloadStoryBytes(path: String, expectedTypes: Set<String>, oneTimeGrant: String? = null,
        storyVideoReceipt: Boolean = false,
        confirmsBody: (io.ktor.http.Headers, ByteArray) -> Boolean = { _, _ -> true },
        confirms: (io.ktor.http.Headers) -> Boolean = { true }): PulseResult<ByteArray> {
        val limit = 10 * 1024 * 1024
        if (gateway().isBlank()) return offlineFailure
        return try {
            http.prepareGet(url(path)) {
                authHeader()
                if (oneTimeGrant != null) header("X-Anuxeve-Once-Grant", oneTimeGrant)
                if (storyVideoReceipt) header("X-Anuxeve-Story-Video-Receipt", "1")
                header(HttpHeaders.CacheControl, "no-cache, no-store")
                timeout { requestTimeoutMillis = 30_000 }
            }.execute { res ->
                if (!res.status.isSuccess()) {
                    return@execute failureOf(res.status.value, "", res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
                }
                if (res.status.value != 200 || !confirms(res.headers) || res.headers[HttpHeaders.ContentType]?.substringBefore(';') !in expectedTypes ||
                    (res.headers[HttpHeaders.ContentLength]?.toLongOrNull() ?: 0L) > limit) {
                    return@execute PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Invalid story media.")
                }
                val channel = res.bodyAsChannel()
                val output = java.io.ByteArrayOutputStream()
                val buffer = ByteArray(32 * 1024)
                while (true) {
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    val count = channel.readAvailable(buffer, 0, buffer.size)
                    if (count < 0) break
                    if (output.size() + count > limit) {
                        return@execute PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Story media exceeded the download limit.")
                    }
                    output.write(buffer, 0, count)
                }
                if (output.size() == 0) PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "The story media was empty.")
                else {
                    val body = output.toByteArray()
                    if (!confirmsBody(res.headers, body)) {
                        PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Story media could not be confirmed.")
                    } else PulseResult.Success(body)
                }
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, error.message)
        }
    }

    suspend fun uploadMedia(dataUrl: String, clientKey: String? = null): PulseResult<UploadResultDto> =
        post("/api/uploads", if (clientKey.isNullOrBlank()) jsonOf("dataUrl" to dataUrl)
            else jsonOf("dataUrl" to dataUrl, "clientKey" to clientKey)) {
            PulseJson.decodeFromString(UploadResultDto.serializer(), it).also { result ->
                if (dataUrl.startsWith("data:image/gif;base64,")) require(
                    result.filePath?.matches(Regex("[0-9a-f]{32}\\.gif")) == true
                ) { "GIF upload was not confirmed." }
            }
        }

    /**
     * GET /api/uploads/{file} → raw bytes - the media-download leg of Wave 1
     * (file bubbles save to cacheDir/downloads and open through FileProvider).
     */
    suspend fun downloadChatGif(path: String): PulseResult<ByteArray> {
        val limit = 8 * 1024 * 1024
        val bad = PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "GIF unavailable.")
        if (!Regex("/api/uploads/[a-f0-9]{32}\\.gif|/api/v2/rooms/[A-Za-z0-9_-]{1,128}/attachments/[a-f0-9]{32}\\?media=gif").matches(path)) return bad
        if (gateway().isBlank()) return offlineFailure
        val token=bearerToken()?.takeIf{it.isNotBlank()} ?: return bad
        return kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            var connection: java.net.HttpURLConnection? = null
            try {
                val link=java.net.URL(url(path))
                if (link.protocol != "https" || link.userInfo != null || link.ref != null) return@withContext bad
                val opened=(link.openConnection() as java.net.HttpURLConnection).also{connection=it}
                opened.instanceFollowRedirects=false
                opened.useCaches=false
                opened.connectTimeout=5_000
                opened.readTimeout=8_000
                opened.setRequestProperty("Authorization","Bearer $token")
                opened.setRequestProperty("Cache-Control","no-store")
                if (opened.responseCode!=200 || opened.contentType?.substringBefore(';')!="image/gif" ||
                    (opened.getHeaderField("Content-Length")?.toLongOrNull() ?: 0L)>limit) return@withContext bad
                val start=android.os.SystemClock.elapsedRealtime()
                opened.inputStream.use { input ->
                    val buffer=ByteArray(32*1024)
                    val output=java.io.ByteArrayOutputStream()
                    while (true) {
                        kotlinx.coroutines.currentCoroutineContext().ensureActive()
                        if(android.os.SystemClock.elapsedRealtime()-start>20_000)return@withContext bad
                        val n=input.read(buffer)
                        if(n<0) break
                        if(n==0||output.size()>limit-n)return@withContext bad
                        output.write(buffer,0,n)
                    }
                    if(output.size()==0)bad else PulseResult.Success(output.toByteArray())
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                PulseResult.Failure(PulseResult.Failure.Kind.NETWORK,"GIF download not confirmed.")
            } finally {
                connection?.disconnect()
            }
        }
    }

    internal suspend fun confirmDownloadedRoomAttachment(
        owner: String, room: String, message: String, mime: String, length: Long, digest: String,
    ): PulseResult<Long?> {
        val id = Regex("[A-Za-z0-9_-]{1,128}")
        if (!id.matches(owner) || !id.matches(room) || !id.matches(message) || length !in 1L..10_485_760L ||
            !Regex("[a-f0-9]{64}").matches(digest)) {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Attachment unavailable.")
        }
        return get("/api/v2/rooms/$room/attachments/$message/proof", fresh = true) { raw ->
            val json = PulseJson.parseToJsonElement(raw) as? JsonObject
            val expiry = json?.get("expiresAt")
            val end = (expiry as? JsonPrimitive)?.takeIf { it.isString }?.content
                ?.let { app.pulse.domain.sync.messageExpiryEpochMs(it) }
            requireReadContract((expiry == JsonNull || end?.let { it > System.currentTimeMillis() } == true) &&
                (json?.get("retainedRootId") ?: JsonPrimitive("")) == JsonPrimitive("") &&
                json?.get("attachmentProofVersion") == JsonPrimitive(1) &&
                json?.get("userId") == JsonPrimitive(owner) && json?.get("conversationId") == JsonPrimitive(room) &&
                json?.get("messageId") == JsonPrimitive(message) && json?.get("mediaType") == JsonPrimitive(mime) &&
                json?.get("byteLength") == JsonPrimitive(length) && json?.get("sha256") == JsonPrimitive(digest))
            end
        }
    }

    suspend fun downloadChatAttachment(path: String, directory: java.io.File, name: String, expected: Long?,
                                       audio: Boolean, owner: String): PulseResult<app.pulse.domain.repository.ChatDocumentCopy> =
        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
            val unavailable = PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,
                if (audio) "Voice note unavailable." else "Document unavailable.")
            val token = bearerToken()?.takeIf { it.isNotBlank() } ?: return@withContext unavailable
            val limit = 10L * 1024 * 1024
            if (expected != null && expected !in 1L..limit) return@withContext unavailable
            var connection: java.net.HttpURLConnection? = null
            try {
                val link = java.net.URL(url(path))
                if (link.protocol != "https" || link.userInfo != null || link.ref != null) return@withContext unavailable
                val http = (link.openConnection() as java.net.HttpURLConnection).also { connection = it }
                http.instanceFollowRedirects = false
                http.useCaches = false
                http.connectTimeout = 5_000
                http.readTimeout = 8_000
                http.setRequestProperty("Authorization", "Bearer $token")
                http.setRequestProperty("Cache-Control", "no-store")
                http.setRequestProperty("Accept-Encoding", "identity")
                if (http.responseCode != 200) return@withContext unavailable
                val length = http.getHeaderField("Content-Length")?.toLongOrNull()
                if (length != null && (length !in 1L..limit || expected != null && length != expected)) return@withContext unavailable
                val mime = http.contentType?.substringBefore(';')?.trim()?.lowercase() ?: return@withContext unavailable
                val extension = if (audio) when (mime) {
                    "audio/mp4", "audio/x-m4a" -> "m4a"
                    "audio/aac" -> "aac"
                    "audio/webm" -> "webm"
                    "audio/mpeg" -> "mp3"
                    "audio/ogg" -> "ogg"
                    "audio/wav", "audio/x-wav" -> "wav"
                    else -> return@withContext unavailable
                } else when (mime) {
                    "application/pdf" -> "pdf"
                    "application/zip" -> "zip"
                    "text/plain" -> "txt"
                    "text/csv" -> "csv"
                    "application/octet-stream" -> "bin"
                    else -> return@withContext unavailable
                }
                val safe = name.substringBeforeLast('.').take(90).map { c ->
                    if (c.isLetterOrDigit() || c == '-' || c == '_' || c == ' ') c else '_'
                }.joinToString("").trim().ifBlank { "document" }
                val target = java.io.File(directory, "$safe.$extension")
                val deadline = android.os.SystemClock.elapsedRealtime() + 20_000
                var total = 0L
                val digest = java.security.MessageDigest.getInstance("SHA-256")
                http.inputStream.use { input ->
                    target.outputStream().use { output ->
                        val buffer = ByteArray(32 * 1024)
                        while (true) {
                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                            if (android.os.SystemClock.elapsedRealtime() >= deadline) return@withContext unavailable
                            val read = input.read(buffer)
                            if (read < 0) break
                            if (read == 0 || total + read > limit || expected != null && total + read > expected) return@withContext unavailable
                            total += read
                            output.write(buffer, 0, read)
                            digest.update(buffer, 0, read)
                        }
                    }
                }
                if (total <= 0 || length != null && length != total || expected != null && expected != total) return@withContext unavailable
                val sum = digest.digest().joinToString("") { "%02x".format(it) }
                val room = path.substringBefore("/attachments/").substringAfterLast('/')
                val message = path.substringAfterLast('/')
                val reviewedAt = android.os.SystemClock.elapsedRealtime()
                val proof = confirmDownloadedRoomAttachment(owner, room, message, mime, total, sum)
                if (proof !is PulseResult.Success) return@withContext unavailable
                PulseResult.Success(app.pulse.domain.repository.ChatDocumentCopy(
                    target.absolutePath, mime, total, sum, reviewedAt, proof.value,
                ))
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                PulseResult.Failure(PulseResult.Failure.Kind.NETWORK,
                    if (audio) "Voice note download not confirmed." else "Document download not confirmed.")
            } finally { connection?.disconnect() }
        }

    suspend fun downloadMedia(filePath: String): PulseResult<ByteArray> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val path = if (filePath.startsWith("/api/uploads/") || filePath.startsWith("/api/v2/rooms/")) filePath else "/api/uploads/$filePath"
            val res = http.get(url(path)) { authHeader() }
            if (res.status.isSuccess()) {
                PulseResult.Success(res.readBytes())
            } else {
                failureOf(res.status.value, res.bodyAsText(), res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            }
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    suspend fun composerState(intent: app.pulse.protocol.ComposerIntentDto): PulseResult<app.pulse.protocol.ComposerReceiptDto> {
        fun encoded(value: String) = java.net.URLEncoder.encode(value, "UTF-8")
        return get("/api/composer-state?userId=${encoded(intent.owner)}&kind=${encoded(intent.kind)}&targetId=${encoded(intent.targetId)}" +
            (intent.rootId?.let { "&rootId=${encoded(it)}" } ?: ""), fresh = true) { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.ComposerReceiptDto.serializer(), raw)
        }
    }
    suspend fun writeComposer(intent: app.pulse.protocol.ComposerIntentDto, flight: app.pulse.protocol.ComposerFlight): PulseResult<app.pulse.protocol.ComposerReceiptDto> =
        patch("/api/composer-state", jsonOf("userId" to intent.owner, "kind" to intent.kind, "targetId" to intent.targetId,
            "rootId" to intent.rootId, "text" to flight.text, "clientId" to flight.clientId, "expectedRevision" to flight.expectedRevision)) { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.ComposerReceiptDto.serializer(), raw)
        }

    /** PATCH /api/conversations/{id}/draft { userId, draft } → { ok, draft } ('' clears). */
    suspend fun setDraft(conversationId: String, userId: String, draft: String): PulseResult<Unit> {
        if (conversationId.isBlank() || userId.isBlank() || draft.length > 2000) {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Draft cannot be mirrored; complete local text is kept.")
        }
        val room = java.net.URLEncoder.encode(conversationId, "UTF-8").replace("+", "%20")
        return patch("/api/conversations/$room/draft", jsonOf("userId" to userId, "draft" to draft)) { text ->
            val receipt = PulseJson.parseToJsonElement(text) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Draft receipt is missing")
            if (receipt["ok"] != JsonPrimitive(true) || receipt["draftReceiptVersion"] != JsonPrimitive(1) ||
                receipt["conversationId"] != JsonPrimitive(conversationId) || receipt["userId"] != JsonPrimitive(userId) ||
                receipt["draft"] != JsonPrimitive(draft)) {
                throw kotlinx.serialization.SerializationException("Draft mirror was not confirmed")
            }
            Unit
        }
    }

    /** GET /api/conversations/{id}?userId= → { conversation } (detail incl. members with lastReadAt). */
    suspend fun conversationDetail(conversationId: String, userId: String): PulseResult<ConversationSummaryDto> =
        get("/api/conversations/" + roomReadPath(conversationId) + "?userId=" + java.net.URLEncoder.encode(userId, "UTF-8"), fresh = true) {
            PulseJson.decodeFromJsonElement(
                ConversationSummaryDto.serializer(),
                scopedRoomRead(it, conversationId, userId).unwrapOrRoot("conversation"),
            ).also { detail ->
                if (detail.id != conversationId || userId.isBlank() || detail.members.none { member -> member.id == userId })
                    throw kotlinx.serialization.SerializationException("Room detail did not confirm your membership")
            }
        }

    /** POST /api/conversations/self {userId} - the viewer's Note to Self chat. */
    suspend fun createSelfChat(userId: String): PulseResult<ConversationSummaryDto> =
        post("/api/conversations/self", buildJsonObject { put("userId", userId) }) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Notebook receipt is missing")
            if (userId.isBlank() || raw["notebookReceiptVersion"] != JsonPrimitive(1) ||
                raw["userId"] != JsonPrimitive(userId) || raw["conversation"] !is JsonObject)
                throw kotlinx.serialization.SerializationException("Notebook owner was not confirmed")
            val row = PulseJson.decodeFromString(ConversationSummaryDto.serializer(), raw.getValue("conversation").toString())
            if (row.id.isBlank() || row.isGroup || row.isSelf != true || row.members.size != 1 || row.members.single().id != userId)
                throw kotlinx.serialization.SerializationException("The returned notebook is not private to this account")
            row
        }

    /** GET /api/search?userId=&q= - server message search (≥2 chars upstream). */
    private fun feedCursorQuery(cursor: String?): String = cursor?.let { "&cursor=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: ""

    suspend fun search(userId: String, query: String, cursor: String? = null, room: String? = null,
        topic: String? = null): PulseResult<SearchPageDto> {
        if (topic != null && room == null) return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Topic search needs its original room.")
        if (query.trim().length > 64) return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Search text must be 64 UTF-16 units or fewer.")
        return get(
            "/api/search?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") +
                "&q=" + java.net.URLEncoder.encode(query, "UTF-8") + feedCursorQuery(cursor) +
                (room?.let { "&roomId=" + anuxeveQuery(it) } ?: "") +
                (topic?.let { "&topicId=" + anuxeveQuery(it) } ?: ""),
            fresh = true,
        ) {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Search results are missing")
            if (root["messages"] !is kotlinx.serialization.json.JsonArray)
                throw kotlinx.serialization.SerializationException("Search results are missing")
            if ((room != null || root.containsKey("searchScopeVersion") || root.containsKey("ownerId")) &&
                (root["searchScopeVersion"] != JsonPrimitive(1) || root["ownerId"] != JsonPrimitive(userId) ||
                    root["searchQuery"] != JsonPrimitive(query) || root["requestCursor"] != JsonPrimitive(cursor.orEmpty()) ||
                    (room != null && (root["searchRoomId"] != JsonPrimitive(room) ||
                        root["searchTopicId"] != JsonPrimitive(topic.orEmpty()))))) {
                throw kotlinx.serialization.SerializationException("Search response did not confirm this request.")
            }
            if (room != null && (root["messages"] as JsonArray).any { value ->
                    val hit = value as? JsonObject
                    hit == null || hit["viewOnce"] != JsonPrimitive(false)
                }) {
                throw kotlinx.serialization.SerializationException("Room search did not confirm a visible result.")
            }
            PulseJson.decodeFromString(SearchPageDto.serializer(), it)
        }
    }

    /** GET /api/stories?requesterId= - 24h status rail (tolerant subset). */
    suspend fun stories(requesterId: String): PulseResult<StoriesPageDto> =
        get("/api/stories?requesterId=" + java.net.URLEncoder.encode(requesterId, "UTF-8") + "&includeVideo=1") {
            val root = PulseJson.parseToJsonElement(it).jsonObject
            if (root["groups"] !is kotlinx.serialization.json.JsonArray) throw kotlinx.serialization.SerializationException("Story feed missing")
            if ((root["groups"] as kotlinx.serialization.json.JsonArray).any { group -> group.jsonObject["stories"] !is kotlinx.serialization.json.JsonArray })
                throw kotlinx.serialization.SerializationException("Story rows missing")
            val page = PulseJson.decodeFromString(StoriesPageDto.serializer(), it)
            val rows = page.groups.flatMap { group -> group.stories }
            if (page.groups.any { group -> group.user?.id.isNullOrBlank() } ||
                page.groups.map { group -> group.user?.id }.distinct().size != page.groups.size ||
                rows.any { row -> row.id.isBlank() } || rows.map { row -> row.id }.distinct().size != rows.size)
                throw kotlinx.serialization.SerializationException("Invalid story identities")
            page
        }

    // Wave 4 stories - full native status surface (REST only, no sockets)

    /**
     * Section 9 item 2: bounded feed page - `limit` (1..60) story rows
     * newest-first with a (createdAt,id) keyset `cursor`. `null` cursor opens
     * the walk. The receipt shape mirrors GET /api/stories plus nextCursor /
     * hasMore (null/false on the final page).
     */
    suspend fun storiesPage(requesterId: String, limit: Int, cursor: String?): PulseResult<StoriesPageDto> {
        var path = "/api/stories?requesterId=" + anuxeveQuery(requesterId) +
            "&limit=" + limit + "&includeVideo=1&feedProtocol=1"
        if (cursor != null) path += "&cursor=" + anuxeveQuery(cursor)
        return get(path, fresh = true) {
            val root = PulseJson.parseToJsonElement(it).jsonObject
            val scope = root["scope"] as? JsonObject
            val groups = root["groups"] as? JsonArray
            val hasMore = root["hasMore"]
            require(scope != null && groups != null && scope["version"] == JsonPrimitive(1) &&
                scope["ownerId"] == JsonPrimitive(requesterId) && scope["requestCursor"] == JsonPrimitive(cursor.orEmpty()) &&
                scope["limit"] == JsonPrimitive(limit) && scope["includeVideo"] == JsonPrimitive(true) &&
                (hasMore == JsonPrimitive(true) || hasMore == JsonPrimitive(false)) &&
                groups.all { group -> (group as? JsonObject)?.get("stories") is JsonArray }) {
                "Story feed page did not match its signed request."
            }
            val page = PulseJson.decodeFromJsonElement(StoriesPageDto.serializer(), root)
            val rows = page.groups.flatMap { it.stories }
            require(rows.size <= limit && page.groups.all { !it.user?.id.isNullOrBlank() &&
                it.mine == (it.user?.id == requesterId) && it.stories.isNotEmpty() } &&
                page.groups.map { it.user?.id }.distinct().size == page.groups.size &&
                rows.all { it.id.isNotBlank() } && rows.map { it.id }.distinct().size == rows.size &&
                (if (page.hasMore) rows.size == limit && !page.nextCursor.isNullOrBlank() &&
                    page.nextCursor != cursor && (page.nextCursor?.length ?: 0) <= 2048 else page.nextCursor == null)) {
                "Story feed page did not confirm a bounded continuation."
            }
            page
        }
    }

    /** Section 9 item 2: bounded owner-viewer page (limit 1..100, oldest-first keyset). */
    suspend fun storyViewersPage(storyId: String, requesterId: String, limit: Int, cursor: String?): PulseResult<StoryViewersDto> {
        if (!Regex("[a-zA-Z0-9_-]{1,128}").matches(storyId) || requesterId.isBlank() || limit !in 1..100)
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Viewers could not be confirmed.")
        var path = "/api/stories/$storyId/view?requesterId=" + anuxeveQuery(requesterId) + "&limit=" + limit
        if (cursor != null) path += "&cursor=" + anuxeveQuery(cursor)
        return get(path, fresh = true) {
            val root = PulseJson.parseToJsonElement(it).jsonObject
            require(root["viewers"] is JsonArray &&
                (root["hasMore"] == JsonPrimitive(true) || root["hasMore"] == JsonPrimitive(false))) {
                "Viewers list did not match the signed request."
            }
            val page = PulseJson.decodeFromJsonElement(StoryViewersDto.serializer(), root)
            val scope = page.scope
            require(scope != null && scope.version == 1 && scope.ownerId == requesterId &&
                scope.storyId == storyId && scope.cursor == cursor.orEmpty() && scope.limit == limit &&
                (scope.validForMs ?: 0) in 1..6000 && page.viewers.size <= limit &&
                page.viewers.all { row -> row.userId.isNotBlank() && row.userId != requesterId } &&
                page.viewers.map { row -> row.userId }.distinct().size == page.viewers.size &&
                (if (page.hasMore) page.viewers.size == limit && !page.nextCursor.isNullOrBlank() &&
                    page.nextCursor != cursor else page.nextCursor == null)) {
                "Viewers page did not match the signed request."
            }
            page
        }
    }

    /**
     * POST /api/stories { requesterId, caption?, background?, imagePath? } → 201 { story }.
     * Text mode sends caption + background (palette key), photo mode sends
     * imagePath (+ optional caption) - background is NEVER sent for photos
     * (the server forces "emerald" there and 400s on the combo).
     */
    /**
     * Section 9 item 1: `clientId` is the durable publication identity the
     * caller journaled BEFORE calling - a lost-ACK retry reuses the SAME value
     * and the server answers with the SAME story (200 replayed=true) instead
     * of duplicating. Null keeps the legacy identity-less publication.
     */
    suspend fun storyPublicationAudience(owner: String): PulseResult<app.pulse.protocol.StoryAudienceReview> =
        get("/api/stories/publication-audience") {
            PulseJson.decodeFromString(app.pulse.protocol.StoryAudienceReview.serializer(), it).also { review ->
                require(review.confirmed(owner)) { "Story audience was not confirmed." }
            }
        }

    suspend fun postStory(
        requesterId: String,
        caption: String? = null,
        background: String? = null,
        imagePath: String? = null,
        clientId: String? = null,
        music: String = "none",
        videoPath: String? = null,
        videoSticker: String = "none",
        videoFilter: String = "original",
        audience: app.pulse.protocol.StoryAudienceReview? = null,
    ): PulseResult<StoryCreatedDto> =
        post(
            "/api/stories",
            buildJsonObject {
                put("requesterId", requesterId)
                if (!caption.isNullOrBlank()) put("caption", caption)
                if (background != null && imagePath == null && videoPath == null) put("background", background)
                if (imagePath != null) put("imagePath", imagePath)
                if (videoPath != null) put("videoPath", videoPath)
                if (videoSticker != "none") put("videoSticker", videoSticker)
                if (videoFilter != "original") put("videoFilter", videoFilter)
                if (clientId != null) put("clientId", clientId)
                if (music != "none") put("music", music)
                if (audience != null) put("audience", buildJsonObject {
                    put("mode", audience.mode)
                    put("revision", audience.revision)
                })
            },
        ) {
            PulseJson.decodeFromString(StoryCreatedDto.serializer(), it).also { receipt ->
                require(audience == null || (audience.confirmed(requesterId) && receipt.publication?.visibility == audience.mode)) {
                    "Story publication audience was not confirmed."
                }
                val story = requireNotNull(receipt.story) { "Story publication was not confirmed." }
                val uploadPath = (videoPath ?: imagePath).orEmpty().removePrefix("/api/uploads/")
                val mediaPath = "/api/v2/stories/${story.id}/media"
                val created = story.createdAt?.let { java.time.Instant.parse(it) }
                val expires = story.expiresAt?.let { java.time.Instant.parse(it) }
                require(story.id.matches(Regex("[A-Za-z0-9_-]{1,128}")) && created != null && expires != null &&
                    expires.isAfter(created) && !expires.isAfter(created.plusSeconds(86_460)) &&
                    story.caption.trim() == caption.orEmpty().trim() && (story.music ?: "none") == music) {
                    "Story publication content or lifetime was not confirmed."
                }
                receipt.publication?.let { proof ->
                    require(proof.version == 1 && proof.ownerId == requesterId && proof.storyId == story.id &&
                        (clientId == null || proof.clientId == clientId) && proof.uploadPath == uploadPath) {
                        "Story publication identity was not confirmed."
                    }
                }
                when {
                    videoPath != null -> require(story.kind == "video" && story.imagePath == null &&
                        story.videoPath == mediaPath &&
                        (story.videoSticker ?: "none") == videoSticker.substringBefore(':') &&
                        story.videoStickerAnchor == videoSticker.substringAfter(':', "").takeIf { it.isNotEmpty() } &&
                        (story.videoFilter ?: "original") == videoFilter) { "Video publication was not confirmed." }
                    imagePath != null -> require(story.kind == "image" && story.videoPath == null &&
                        (story.imagePath == mediaPath || story.imagePath?.removePrefix("/api/uploads/") == uploadPath)) {
                        "Photo publication was not confirmed."
                    }
                    else -> require(story.kind == "text" && story.imagePath == null && story.videoPath == null &&
                        story.background == (background ?: "emerald")) { "Text publication was not confirmed." }
                }
            }
        }

    /** POST only an actual displayed Story; the signed reply must name that exact operation. */
    suspend fun markStoryViewed(storyId: String, requesterId: String, receiptPolicy: String): PulseResult<StoryViewAckDto> {
        if (!Regex("[a-zA-Z0-9_-]{1,128}").matches(storyId) || requesterId.isBlank() ||
            !storyReceiptPolicyPattern.matches(receiptPolicy))
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Story view could not be confirmed.")
        return post("/api/stories/$storyId/view", jsonOf("requesterId" to requesterId, "receiptPolicy" to receiptPolicy)) {
            val body = PulseJson.parseToJsonElement(it).jsonObject
            val count = (body["viewCount"] as? JsonPrimitive)?.content?.toIntOrNull()
            val visible = body["receiptVisible"]
            val owner = body["owner"]
            require(count != null && count >= 0 && body["viewCount"] == JsonPrimitive(count) &&
                body["viewReceiptVersion"] == JsonPrimitive(1) && body["viewerId"] == JsonPrimitive(requesterId) &&
                body["storyId"] == JsonPrimitive(storyId) && (visible == JsonPrimitive(true) || visible == JsonPrimitive(false)) &&
                (owner == JsonPrimitive(true) || owner == JsonPrimitive(false)) &&
                (owner != JsonPrimitive(true) || visible == JsonPrimitive(false))) {
                "Story view did not match the signed request."
            }
            PulseJson.decodeFromJsonElement(StoryViewAckDto.serializer(), body)
        }
    }

    /** GET /api/stories/{id}/view?requesterId= - owner-only (403 otherwise), oldest first. */
    suspend fun storyViewers(storyId: String, requesterId: String): PulseResult<StoryViewersDto> =
        get(
            "/api/stories/$storyId/view?requesterId=" + java.net.URLEncoder.encode(requesterId, "UTF-8"),
        ) {
            val root = PulseJson.parseToJsonElement(it).jsonObject
            if (root["viewers"] !is kotlinx.serialization.json.JsonArray) throw kotlinx.serialization.SerializationException("Viewers list missing")
            val page = PulseJson.decodeFromString(StoryViewersDto.serializer(), it)
            if (page.viewers.any { row -> row.userId.isBlank() } || page.viewers.map { row -> row.userId }.distinct().size != page.viewers.size)
                throw kotlinx.serialization.SerializationException("Invalid viewers list")
            page
        }

    /** Recover an ambiguous delete by observing exact retirement, never by repeating the write. */
    suspend fun deleteStory(storyId: String, requesterId: String): PulseResult<OkDto> {
        if (!Regex("[a-zA-Z0-9_-]{1,128}").matches(storyId) || requesterId.isBlank())
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Story deletion could not be confirmed.")
        val query = "?requesterId=" + anuxeveQuery(requesterId)
        val result = deleteAt("/api/stories/$storyId$query") { text ->
            val receipt = PulseJson.parseToJsonElement(text).jsonObject
            require(receipt["ok"] == JsonPrimitive(true) && receipt["deleteReceiptVersion"] == JsonPrimitive(1) &&
                receipt["ownerId"] == JsonPrimitive(requesterId) && receipt["storyId"] == JsonPrimitive(storyId)) {
                "Story deletion did not match the request."
            }
            OkDto(ok = true)
        }
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (result !is PulseResult.Failure || result.kind in setOf(PulseResult.Failure.Kind.AUTH, PulseResult.Failure.Kind.FORBIDDEN)) return result
        val observed = get("/api/v2/stories/$storyId/retirement$query", fresh = true) {
            val receipt = PulseJson.parseToJsonElement(it).jsonObject
            require(receipt["retirementVersion"] == JsonPrimitive(1) && receipt["ownerId"] == JsonPrimitive(requesterId) &&
                receipt["storyId"] == JsonPrimitive(storyId) &&
                (receipt["retired"] == JsonPrimitive(true) || receipt["retired"] == JsonPrimitive(false))) {
                "Story retirement did not match the request."
            }
            receipt["retired"] == JsonPrimitive(true)
        }
        return if (observed is PulseResult.Success && observed.value) PulseResult.Success(OkDto(ok = true)) else result
    }

    /** GET /api/folders?userId= - Signal-style folder rail. */
    suspend fun folders(userId: String): PulseResult<FoldersPageDto> =
        get("/api/folders?userId=" + java.net.URLEncoder.encode(userId, "UTF-8"), fresh = true) {
            val root = requireFolderScope(it, userId)
            require(root["folders"] is kotlinx.serialization.json.JsonArray) { "Folder list was not confirmed." }
            (root["folders"] as kotlinx.serialization.json.JsonArray).forEach { row ->
                require(row is kotlinx.serialization.json.JsonObject && row["conversationIds"] is kotlinx.serialization.json.JsonArray) { "Folder membership is missing." }
            }
            val page = PulseJson.decodeFromString(FoldersPageDto.serializer(), it)
            if (root["nativeFolders"] == JsonPrimitive(true)) {
                require(page.rev >= 0 && page.folders.size <= 24 &&
                    page.folders.all { folder -> nativeFolderId.matches(folder.id) && folder.rev > 0 && folder.conversationIds.size <= 200 })
            }
            page.folders.forEach { folder -> requireFolderRow(folder) }
            require(page.folders.map { folder -> folder.id }.distinct().size == page.folders.size) { "Duplicate folders." }
            page
        }

    /** GET /api/mentions?userId=&limit=50 - @mention feed (count consumer). */
    suspend fun mentions(userId: String, cursor: String? = null): PulseResult<MentionsPageDto> =
        get(
            "/api/mentions?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") + "&limit=50" + feedCursorQuery(cursor), fresh = true,
        ) {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Mention feed is missing")
            if (root["items"] !is kotlinx.serialization.json.JsonArray)
                throw kotlinx.serialization.SerializationException("Mention feed is missing")
            if (root["nativeMentions"] == JsonPrimitive(true)) require(root["userId"] == JsonPrimitive(userId))
            else root["userId"]?.let { owner -> require(owner == JsonPrimitive(userId)) }
            PulseJson.decodeFromString(MentionsPageDto.serializer(), it)
        }

    suspend fun verifyMention(userId: String, room: String, message: String): PulseResult<Boolean> =
        get("/api/mentions/" + anuxeveQuery(message) + "?userId=" + anuxeveQuery(userId) +
            "&roomId=" + anuxeveQuery(room), fresh = true) {
            val root = PulseJson.parseToJsonElement(it).jsonObject
            require(root["feedPageVersion"] == JsonPrimitive(1) && root["nativeMentions"] == JsonPrimitive(true) &&
                root["userId"] == JsonPrimitive(userId) && root["conversationId"] == JsonPrimitive(room) &&
                root["messageId"] == JsonPrimitive(message))
            when (root["available"]) {
                JsonPrimitive(true) -> true
                JsonPrimitive(false) -> false
                else -> throw kotlinx.serialization.SerializationException("Mention availability was not confirmed.")
            }
        }

    /**
     * DELETE /api/messages/{id} {requesterId} - sender-gated soft delete
     * (clear chat). The route echoes the tombstoned row as { message } -
     * R2-C item 2 upserts it repo-side (the tombstone's ORIGINAL createdAt
     * can never re-arrive through a since= delta refetch).
     */
    @kotlinx.serialization.Serializable
    internal data class DeletionReceipt(
        val version:Int, val ownerId:String, val roomId:String, val messageId:String,
        val topicId:String?=null, val deletedAt:String, val applied:Boolean,
    ) {
        fun matches(owner:String,room:String,id:String,topic:String?,stamp:String?) =
            version==1 && ownerId==owner && roomId==room && messageId==id && topicId==topic && deletedAt==stamp
        fun proves(owner:String,room:String,id:String,topic:String?,stamp:String?) =
            applied && matches(owner,room,id,topic,stamp)
    }
    @kotlinx.serialization.Serializable
    private data class DeletionEnvelope(val deletionReceipt:DeletionReceipt?=null)
    internal data class DeleteResponse(val message:ChatMessageDto,val receipt:DeletionReceipt?)

    suspend fun deleteMessage(messageId: String, requesterId: String): PulseResult<ChatMessageDto> =
        when(val result=deleteMessageWithReceipt(messageId,requesterId)){
            is PulseResult.Success -> PulseResult.Success(result.value.message)
            is PulseResult.Failure -> result
        }

    internal suspend fun deleteMessageWithReceipt(messageId: String, requesterId: String, expectedRoom: String? = null): PulseResult<DeleteResponse> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val suffix = expectedRoom?.let { "?conversationId=" + anuxeveQuery(it) }.orEmpty()
            val res = http.delete(url("/api/messages/${roomReadPath(messageId)}$suffix")) {
                authHeader()
                contentType(ContentType.Application.Json)
                setBody(jsonOf("requesterId" to requesterId).toString())
            }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                val raw = PulseJson.parseToJsonElement(text) as? JsonObject
                    ?: throw kotlinx.serialization.SerializationException("Missing deletion acknowledgement")
                val proof = if (raw.containsKey("deletionReceipt"))
                    PulseJson.decodeFromJsonElement(DeletionEnvelope.serializer(), raw).deletionReceipt
                        ?: throw kotlinx.serialization.SerializationException("Missing deletion receipt")
                else null
                val message = messageOf(text)
                if (message.id != messageId || message.senderId != requesterId || message.deletedAt == null ||
                    (expectedRoom != null && message.conversationId != expectedRoom)) {
                    throw kotlinx.serialization.SerializationException("Deletion was not confirmed for this message and room")
                }
                PulseResult.Success(DeleteResponse(message, proof))
            } else failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, e.message)
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    // Wave 2 messaging depth (spec §0 - every route exists on the wire)

    /** POST /api/messages/{id}/transcribe {requesterId} → { transcript, transcribedAt, cached }. */
    suspend fun transcribe(messageId: String, requesterId: String): PulseResult<TranscribeResultDto> =
        post("/api/messages/$messageId/transcribe", jsonOf("requesterId" to requesterId)) {
            PulseJson.decodeFromString(TranscribeResultDto.serializer(), it)
        }

    /** POST /api/messages/{id}/viewed {userId} → { message } (idempotent burn stamp). */
    suspend fun markViewed(messageId: String, userId: String): PulseResult<app.pulse.protocol.ViewOnceReceiptDto> =
        post("/api/messages/$messageId/viewed", jsonOf("userId" to userId, "grantVersion" to 1)) {
            PulseJson.decodeFromString(app.pulse.protocol.ViewOnceReceiptDto.serializer(), it)
        }

    /**
     * R1-W2F - POST /api/messages/{id}/translate {userId, lang?} → { message }.
     * The LLM result persists per language server-side (translate/route.ts);
     * the mapped fresh row carries `translations: [{lang, text}]` - a field
     * ChatMessageDto (tolerantly) ignores, so the TEXT is lifted straight from
     * the wire JSON here, same manual extraction as [unfurl]. `lang` is
     * omitted - the server defaults to "en". LLM round-trips are slow: 30 s
     * cap (iOS parity, timeoutCap: 30).
     */
    suspend fun translate(messageId: String, userId: String): PulseResult<String> =
        post(
            "/api/messages/" + java.net.URLEncoder.encode(messageId, "UTF-8") + "/translate",
            jsonOf("userId" to userId),
            timeoutMillis = TRANSLATE_TIMEOUT_MS,
        ) { json ->
            val message = (PulseJson.parseToJsonElement(json) as? JsonObject)
                ?.get("message") as? JsonObject
            val first = (message?.get("translations") as? kotlinx.serialization.json.JsonArray)
                ?.firstOrNull() as? JsonObject
            (first?.get("text") as? kotlinx.serialization.json.JsonPrimitive)
                ?.takeIf { it.isString }?.content
                ?: throw kotlinx.serialization.SerializationException("translate: empty translation")
        }

    /** POST /api/conversations/{id}/poll {senderId, question, options[]} → 201 { message } (poll attached). */
    suspend fun createPoll(
        conversationId: String,
        senderId: String,
        question: String,
        options: List<String>,
    ): PulseResult<ChatMessageDto> =
        post(
            "/api/conversations/$conversationId/poll",
            buildJsonObject {
                put("senderId", senderId)
                put("question", question)
                put("options", kotlinx.serialization.json.JsonArray(options.map { kotlinx.serialization.json.JsonPrimitive(it) }))
            },
        ) { messageOf(it) }

    /** POST /api/polls/{id}/vote {userId, optionId} → { message } (fresh tally). */
    suspend fun votePoll(pollId: String, userId: String, optionId: String): PulseResult<ChatMessageDto> =
        post(
            "/api/polls/$pollId/vote",
            jsonOf("userId" to userId, "optionId" to optionId),
        ) { messageOf(it) }

    suspend fun mutateReviewedPoll(room: String, message: String, poll: String, user: String, option: String?,
        parent: String? = null, topic: String? = null): PulseResult<ChatMessageDto> {
        val action = if (option == null) "close" else "vote"
        return post("/api/polls/${anuxeveQuery(poll)}/$action", buildJsonObject {
            put("userId", user)
            put("review", buildJsonObject {
                put("version", 1); put("roomId", room); put("messageId", message)
                put("parentId", parent?.let { JsonPrimitive(it) } ?: JsonNull)
                put("topicId", topic?.let { JsonPrimitive(it) } ?: JsonNull)
            })
            option?.let { put("optionId", it) }
        }) { raw ->
            val root = PulseJson.parseToJsonElement(raw) as? JsonObject ?: error("Missing updated poll.")
            val proof = root["pollScope"] as? JsonObject
            require(proof != null && proof["version"] == JsonPrimitive(1) && proof["ownerId"] == JsonPrimitive(user) &&
                proof["roomId"] == JsonPrimitive(room) && proof["messageId"] == JsonPrimitive(message) &&
                proof["parentId"] == (parent?.let { JsonPrimitive(it) } ?: JsonNull) &&
                proof["topicId"] == (topic?.let { JsonPrimitive(it) } ?: JsonNull) &&
                proof["action"] == JsonPrimitive(action) && proof["optionId"] == (option?.let { JsonPrimitive(it) } ?: JsonNull) &&
                ((proof["messageRevision"] as? JsonPrimitive)?.takeUnless { it.isString }?.content?.toLongOrNull() ?: -1L) >= 0L) {
                "The updated poll did not match this thread or topic."
            }
            messageOf(raw)
        }
    }

    /** POST /api/polls/{id}/close {userId} → { message } (creator-only; freezes the tally). */
    suspend fun closePoll(pollId: String, userId: String): PulseResult<ChatMessageDto> =
        post("/api/polls/$pollId/close", jsonOf("userId" to userId)) { messageOf(it) }

    /**
     * POST /api/messages/{id}/unfurl {userId} → { message: ChatMessage | null }.
     * null is a VALID result (nothing unfurled) - decoded tolerantly. Own
     * runner (the shared `post` helper cannot carry a null parse result).
     */
    suspend fun unfurl(messageId: String, userId: String): PulseResult<ChatMessageDto?> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.post(url("/api/messages/$messageId/unfurl")) {
                contentType(ContentType.Application.Json)
                setBody(jsonOf("userId" to userId).toString())
            }
            val text = res.bodyAsText()
            if (!res.status.isSuccess()) {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            } else {
                val root = PulseJson.parseToJsonElement(text)
                val inner = (root as? JsonObject)?.get("message") as? JsonObject
                PulseResult.Success(inner?.let { PulseJson.decodeFromJsonElement(ChatMessageDto.serializer(), it) })
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "bad payload: ${e.message}")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    /** One newest-first saved window (up to 100 rows); follow its explicit continuation. */
    suspend fun savedList(userId: String, cursor: String? = null): PulseResult<SavedPageDto> =
        get("/api/users/${roomReadPath(userId)}/saved?limit=100" + feedCursorQuery(cursor), fresh = true) {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Saved page is missing")
            if (root["items"] !is kotlinx.serialization.json.JsonArray ||
                root["savedPageScopeVersion"] != JsonPrimitive(1) || root["savedContentPolicyVersion"] != JsonPrimitive(1) ||
                root["ownerId"] != JsonPrimitive(userId) || root["requestCursor"] != JsonPrimitive(cursor.orEmpty())) {
                throw kotlinx.serialization.SerializationException("Saved page did not match this request")
            }
            PulseJson.decodeFromJsonElement(SavedPageDto.serializer(), root).also { page ->
                require(page.items.all { item -> item.message.expiresAt == null && item.message.deletedAt == null &&
                    item.message.viewOnce != true && app.pulse.protocol.PulseWave7Logic.receiptBoundEffect(item.message.payload.objectPayloadText()) !in
                        setOf("magic", "explosive", "whisperline") }) { "Saved page included a protected message." }
            }
        }

    private fun validTopicId(id: String): Boolean =
        id.isNotBlank() && id.length <= 128 && !id.startsWith("local_")

    /** Only an explicit complete rail can replace previously cached topics. */
    suspend fun topics(conversationId: String, userId: String): PulseResult<TopicsPageDto> =
        get(
            "/api/conversations/${roomReadPath(conversationId)}/topics?userId=" +
                java.net.URLEncoder.encode(userId, "UTF-8"),
            fresh = true,
        ) {
            val raw = scopedRoomRead(it, conversationId, userId)
            val rows = raw["topics"] as? kotlinx.serialization.json.JsonArray
                ?: throw kotlinx.serialization.SerializationException("Missing topic list")
            if (raw.containsKey("historyScopeVersion") && raw["complete"] != JsonPrimitive(true)) {
                throw kotlinx.serialization.SerializationException("A complete topic list was not confirmed")
            }
            val topics = rows.map { row -> PulseJson.decodeFromJsonElement(TopicDto.serializer(), row) }
            if (topics.any { topic -> !validTopicId(topic.id) || topic.name.isBlank() } ||
                topics.map { topic -> topic.id }.toSet().size != topics.size) {
                throw kotlinx.serialization.SerializationException("Invalid or duplicate topics")
            }
            TopicsPageDto(topics)
        }

    /** 200 dedupe and 201 creation both return the committed topic. */
    suspend fun createTopic(conversationId: String, userId: String, name: String, emoji: String?): PulseResult<TopicDto> =
        post(
            "/api/conversations/${roomReadPath(conversationId)}/topics",
            buildJsonObject {
                put("userId", userId)
                put("name", name)
                if (!emoji.isNullOrBlank()) put("emoji", emoji)
            },
        ) {
            val raw = scopedRoomRead(it, conversationId, userId)
            PulseJson.decodeFromJsonElement(TopicDto.serializer(), raw.unwrapOrRoot("topic")).also { topic ->
                if (!validTopicId(topic.id) || topic.name.isBlank()) {
                    throw kotlinx.serialization.SerializationException("Topic creation was not confirmed")
                }
            }
        }

    /** Retirement is accepted only on explicit success, never from HTTP status alone. */
    suspend fun deleteTopic(topicId: String, userId: String, conversationId: String = ""): PulseResult<OkDto> {
        if (gateway().isBlank()) return offlineFailure
        if (conversationId.isBlank()) return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Reopen the original topic.")
        return try {
            val res = http.delete(url("/api/topics/${roomReadPath(topicId)}?userId=" +
                java.net.URLEncoder.encode(userId, "UTF-8") + "&conversationId=" +
                java.net.URLEncoder.encode(conversationId, "UTF-8"))) { authHeader() }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                val raw = scopedRoomRead(text, conversationId, userId)
                if (raw["ok"] != JsonPrimitive(true) ||
                    (raw.containsKey("historyScopeVersion") && raw["topicId"] != JsonPrimitive(topicId))) {
                    throw kotlinx.serialization.SerializationException("Topic retirement was not confirmed")
                }
                PulseResult.Success(OkDto(ok = true))
            } else {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, e.message)
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    // Wave 3 native calls - REST /api/calls (call-types.ts parity)

    @kotlinx.serialization.Serializable
    private data class GroupHistoryPageWire(
        val ownerId: String, val version: Int, val items: List<GroupHistoryEntryWire>, val nextCursor: String?,
    )

    @kotlinx.serialization.Serializable
    private data class GroupHistoryEntryWire(
        val id: String, val roomId: String, val name: String, val kind: String, val joinedAt: String,
    )

    internal suspend fun groupCallHistory(owner: String, before: String?): PulseResult<app.pulse.domain.model.GroupCallHistoryPage> =
        get("/api/v2/calls/groups?userId=" + anuxeveQuery(owner) +
            (before?.let { "&before=" + anuxeveQuery(it) } ?: ""), fresh = true) {
            val page = PulseJson.decodeFromString(GroupHistoryPageWire.serializer(), it)
            val callId = Regex("gcall_[0-9a-f]{32}")
            val roomId = Regex("g_[A-Za-z0-9_-]{1,126}")
            val cursor = Regex("[0-9]{1,19}\\.gcall_[0-9a-f]{32}")
            val entries = page.items.map { row ->
                val at = runCatching { java.time.Instant.parse(row.joinedAt) }.getOrNull()
                if (!callId.matches(row.id) || !roomId.matches(row.roomId) || row.name.isBlank() ||
                    row.kind !in setOf("voice", "video") || at == null)
                    throw kotlinx.serialization.SerializationException("Invalid group call history entry")
                val kind = if (row.kind == "video") app.pulse.domain.model.CallKind.VIDEO else app.pulse.domain.model.CallKind.VOICE
                app.pulse.domain.model.GroupCallHistoryEntry(row.id, row.roomId, row.name, kind, at)
            }
            val last = entries.lastOrNull()
            if (page.version != 1 || page.ownerId != owner || entries.size > 25 ||
                entries.distinctBy { row -> row.id }.size != entries.size ||
                entries.zipWithNext().any { (a, b) -> a.joinedAt < b.joinedAt || a.joinedAt == b.joinedAt && a.id <= b.id } ||
                (page.nextCursor != null && (entries.size != 25 || last == null || !cursor.matches(page.nextCursor) ||
                    page.nextCursor == before || !page.nextCursor.endsWith("." + last.id))))
                throw kotlinx.serialization.SerializationException("Group call history was not confirmed for this account")
            app.pulse.domain.model.GroupCallHistoryPage(entries, page.nextCursor)
        }

    /** Read an explicit, complete recent history window before pruning any local row. */
    suspend fun callLogs(userId: String): PulseResult<CallLogsPageDto> =
        get("/api/calls?userId=" + java.net.URLEncoder.encode(userId, "UTF-8"), fresh = true) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Missing call history")
            val rows = raw["items"] as? kotlinx.serialization.json.JsonArray
                ?: throw kotlinx.serialization.SerializationException("Missing call history rows")
            val scoped = raw.containsKey("callHistoryVersion") || raw.containsKey("ownerId")
            if (userId.isBlank() || rows.size > 50 || scoped &&
                (raw["callHistoryVersion"] != JsonPrimitive(1) || raw["ownerId"] != JsonPrimitive(userId) ||
                    raw["completeWindow"] != JsonPrimitive(true))) {
                throw kotlinx.serialization.SerializationException("Call history was not confirmed for this account")
            }
            val items = rows.map { row ->
                val item = PulseJson.decodeFromJsonElement(CallLogItemDto.serializer(), row)
                val outgoing = item.callerId == userId
                val peer = if (outgoing) item.calleeId else item.callerId
                if (item.id.isBlank() || item.conversationId.isBlank() || item.callerId == item.calleeId ||
                    !(outgoing || item.calleeId == userId) || peer.isBlank() || item.outgoing != outgoing ||
                    (item.peer != null || scoped) && item.peer?.id != peer ||
                    item.kind !in setOf("voice", "video") || item.status !in setOf("completed", "missed", "declined") ||
                    item.durationSec < 0 || runCatching { java.time.Instant.parse(item.startedAt) }.isFailure) {
                    throw kotlinx.serialization.SerializationException("Invalid call history row")
                }
                item
            }
            if (items.map { item -> item.id }.toSet().size != items.size) {
                throw kotlinx.serialization.SerializationException("Duplicate call history rows")
            }
            CallLogsPageDto(items)
        }

    /**
     * POST /api/calls { userId, conversationId, peerId, kind, status, durationSec? }
     * → 201 { item }. SINGLE-WRITER RULE: the viewer is always the CALLER
     * (callerId = userId, calleeId = peerId) - the callee never writes.
     */
    suspend fun createCallLog(
        userId: String,
        conversationId: String,
        peerId: String,
        kind: String,
        status: String,
        durationSec: Long,
    ): PulseResult<CallLogCreatedDto> =
        post(
            "/api/calls",
            buildJsonObject {
                put("userId", userId)
                put("conversationId", conversationId)
                put("peerId", peerId)
                put("kind", kind)
                put("status", status)
                put("durationSec", durationSec)
            },
        ) { PulseJson.decodeFromString(CallLogCreatedDto.serializer(), it) }

    // R8 Task 3-c - group calls + remote push (web R8 parity)

    /**
     * POST /api/conversations/{id}/calls/ring { userId, kind } - group-call
     * ring fanout: the starting member calls this AFTER gcall:join; online
     * members get the `gcall:ring` relay, offline ones the push. Fire-and-
     * forget for the caller UX - only validation errors matter here.
     */
    suspend fun postGroupCallRing(
        conversationId: String,
        userId: String,
        kind: String,
        callId: String,
    ): PulseResult<Unit> =
        post(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/calls/ring",
            buildJsonObject {
                put("userId", userId)
                put("kind", kind)
                put("callId", callId)
            },
        )

    /** A scoped operation must never use a subsequent account's credentials. */
    internal fun boundGroupCallClient(): PulseApi? = boundAuthenticatedClient()

    internal fun boundAuthenticatedClient(): PulseApi? {
        val origin = recoveryGateway().takeIf { it.isNotBlank() } ?: return null
        val token = bearerToken()?.takeIf { it.isNotBlank() } ?: return null
        fun current() = bearerToken() == token && recoveryGateway() == origin
        return PulseApi(http, { token }, { invalid ->
            if (current()) onAuthInvalid(invalid)
        }, { origin }, onAuthHint = { if (current()) onAuthHint() })
    }

    internal fun groupCallBindingMatches(bound: PulseApi): Boolean = authenticatedBindingMatches(bound)

    internal fun authenticatedBindingMatches(bound: PulseApi): Boolean =
        bearerToken() == bound.bearerToken() && recoveryGateway() == bound.recoveryGateway()

    internal suspend fun goRoomCommand(room: String, owner: String, attempt: String, instance: String?,
        event: String, order: Long, fields: JsonObject): PulseResult<GoRoomAck> =
        post("/api/v2/native-rooms/${roomReadPath(room)}/intent", buildJsonObject {
            for ((key, value) in fields) put(key, value)
            put("event", event); put("attempt", attempt); put("order", order)
            if (instance != null) put("instance", instance)
        }) {
            PulseJson.decodeFromString(GoRoomAck.serializer(), it).confirmed(owner, room, attempt, instance, event, order,
                restoringStage = fields["restore"] == JsonPrimitive(true))
        }

    internal suspend fun goRoomFeed(room: String, owner: String, attempt: String, instance: String, after: Long, revision: Long, skipBacklog: Boolean): PulseResult<GoRoomPage> =
        get("/api/v2/native-rooms/${roomReadPath(room)}/feed?attempt=$attempt&instance=$instance&after=$after&revision=$revision" +
            (if (skipBacklog) "&fresh=1" else ""), fresh = true) {
            PulseJson.decodeFromString(GoRoomPage.serializer(), it).confirmed(owner, room, attempt, instance, after, revision)
        }

    private fun goGroupPath(room: String, action: String) =
        "/api/v2/native-group-calls/${anuxeveQuery(room)}/$action"

    internal suspend fun goGroupState(owner: String, room: String): PulseResult<GoGroupState> = signedCallAttempt(owner) {
        get(goGroupPath(room, "state"), fresh = true, notifyAuthFailure = false) { raw ->
            val result = PulseJson.decodeFromString(GoGroupStateReceipt.serializer(), raw)
            if (result.ownerId != owner || result.version != 1) {
                throw kotlinx.serialization.SerializationException("Group call state owner was not confirmed")
            }
            result.state.verify(room)
        }
    }

    internal suspend fun goGroupRings(owner: String): PulseResult<GoGroupRings> = signedCallAttempt(owner) {
        get("/api/v2/native-group-calls/rings", fresh = true, notifyAuthFailure = false) {
            PulseJson.decodeFromString(GoGroupRings.serializer(), it).verify(owner)
        }
    }

    internal suspend fun goGroupFeed(owner: String, room: String, call: String, attempt: String, after: Long): PulseResult<GoGroupFeed> = signedCallAttempt(owner) {
        get(goGroupPath(room, "feed") + "?callId=${anuxeveQuery(call)}&joinAttemptId=${anuxeveQuery(attempt)}&after=$after", fresh = true, notifyAuthFailure = false) {
            PulseJson.decodeFromString(GoGroupFeed.serializer(), it).verify(owner, room, call, attempt, after)
        }
    }

    internal suspend fun goGroupSend(owner: String, room: String, call: String, attempt: String, event: String, body: JsonObject): PulseResult<GoGroupAck> = signedCallAttempt(owner) {
        post(goGroupPath(room, "signals"), body, notifyAuthFailure = false) {
            PulseJson.decodeFromString(GoGroupAck.serializer(), it).verify(owner, room, call, attempt, event)
        }
    }

    internal suspend fun goGroupRing(owner: String, room: String, call: String, attempt: String): PulseResult<GoGroupAck> = signedCallAttempt(owner) {
        post(goGroupPath(room, "ring"), buildJsonObject { put("callId", call); put("joinAttemptId", attempt) }, notifyAuthFailure = false) {
            PulseJson.decodeFromString(GoGroupAck.serializer(), it).verify(owner, room, call, attempt, null)
        }
    }

    /**
     * GET /api/group-call-state?conversationId= - probe for an ONGOING group
     * call (late room open). A versioned viewer/room receipt distinguishes
     * a verified empty roster from an unavailable or mismatched response.
     */
    suspend fun groupCallState(conversationId: String, userId: String): PulseResult<GroupCallStatePayload> =
        get("/api/group-call-state?conversationId=" + java.net.URLEncoder.encode(conversationId, "UTF-8") +
            "&userId=" + java.net.URLEncoder.encode(userId, "UTF-8")) { raw ->
            val json = kotlinx.serialization.json.Json { ignoreUnknownKeys = true }
            val fields = json.parseToJsonElement(raw) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Call state must be an object")
            val version = fields["callStateVersion"] as? JsonPrimitive
            if (version == null || version.isString || version.content != "1") {
                throw kotlinx.serialization.SerializationException("Call state version is not supported")
            }
            for ((key, expected) in listOf("conversationId" to conversationId, "userId" to userId)) {
                val value = fields[key] as? JsonPrimitive
                if (value == null || !value.isString || value.content != expected) {
                    throw kotlinx.serialization.SerializationException("Call state identity did not match")
                }
            }
            val receipt = json.decodeFromString(app.pulse.protocol.GroupCallProbeReceiptDto.serializer(), raw)
            if (receipt.conversationId != conversationId || receipt.userId != userId ||
                receipt.kind !in listOf("voice", "video") || receipt.members.size > 8 ||
                receipt.members.any { it.id.isBlank() } || receipt.members.map { it.id }.distinct().size != receipt.members.size ||
                (receipt.members.isEmpty() != receipt.callId.isEmpty()) ||
                (receipt.members.isNotEmpty() && (receipt.callId.isBlank() || (receipt.startedAt ?: -1L) < 0))) {
                throw kotlinx.serialization.SerializationException("Call state did not match this viewer and conversation")
            }
            GroupCallStatePayload(callId = receipt.callId, conversationId = conversationId, kind = receipt.kind,
                startedAt = receipt.startedAt, members = receipt.members)
        }

    /** POST /api/push/register { userId, platform: 'android', token } - upsert the FCM token. */
    private suspend fun registerPushToken(userId: String, token: String,
        quietHours: app.pulse.domain.push.PushQuietHours? = null, origin: String? = null,
        credential: String? = null): PulseResult<app.pulse.domain.push.PushQuietPolicyReceipt> {
        val nonce=java.util.UUID.randomUUID().toString()
        val expectedQuiet=quietHours?.let{window->buildJsonObject{
            put("startMinute",window.startMinute)
            put("endMinute",window.endMinute)
            put("timeZone",window.timeZone)
        }}
        return post(
            "/api/push/register?registrationNonce="+nonce,
            buildJsonObject {
                put("userId", userId)
                put("platform", "android")
                put("readStateHints", 1)
                put("token",token)
                // Omission clears the existing device window on the native gateway.
                expectedQuiet?.let{put("quietHours",it)}
            },
            boundOrigin=origin,
            boundCredential=credential,
        ){raw->
            val value=PulseJson.parseToJsonElement(raw).jsonObject
            require(value["ok"]==JsonPrimitive(true)){"Device registration was not confirmed."}
            if("registrationVersion" in value||"registrationNonce" in value){
                require(value["registrationVersion"]==JsonPrimitive(1)&&value["registrationNonce"]==JsonPrimitive(nonce)&&
                    value["ownerId"]==JsonPrimitive(userId)&&value["platform"]==JsonPrimitive("android")&&
                    value["apnsEnvironment"]==JsonPrimitive("")&&value["readStateHints"]==JsonPrimitive(1)&&
                    value["quietHours"]==(expectedQuiet ?: JsonNull)&&value["deviceMessageSound"]==JsonPrimitive(false)){
                    "The registration reply did not match this device policy."
                }
                app.pulse.domain.push.PushQuietPolicyReceipt.Confirmed(quietHours)
            } else {
                app.pulse.domain.push.PushQuietPolicyReceipt.Unconfirmed
            }
        }
    }

    // The device token and preferences must not follow a mutable gateway or
    // a redirect. Probe the same frozen origin without sending a credential.
    internal suspend fun registerBoundPushToken(scope: app.pulse.domain.push.PushRegistrationScope,
        token: String, quietHours: app.pulse.domain.push.PushQuietHours?, credential: String,
        current: () -> Boolean): PulseResult<app.pulse.domain.push.PushQuietPolicyReceipt> {
        val changed = PulseResult.Failure(PulseResult.Failure.Kind.FORBIDDEN, "Device registration context changed")
        if (!current()) return changed
        val transport = http.config { followRedirects = false }
        try {
            val fixed = PulseApi(transport, bearerToken = bearerToken, onAuthInvalid = onAuthInvalid,
                gateway = { scope.gateway }, onAuthHint = onAuthHint)
            val supported = if (quietHours != null) fixed.anuxeveGoBackend() else null
            if (!current()) return changed
            if (quietHours != null && supported == null) {
                return PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, "Gateway policy support is unknown")
            }
            val sent = quietHours.takeIf { supported == true }
            val reply = fixed.registerPushToken(scope.owner, token, sent, scope.gateway, credential)
            return if (sent != quietHours && reply is PulseResult.Success)
                PulseResult.Success(app.pulse.domain.push.PushQuietPolicyReceipt.Unconfirmed) else reply
        } finally {
            transport.close()
        }
    }

    /** DELETE /api/push/register { token } - unregister on rotation/sign-out. */
    suspend fun unregisterPushToken(token: String): PulseResult<Unit> =
        deleteWithJson(
            "/api/push/register",
            buildJsonObject { put("token", token) },
        )

    // Wave 5 voice rooms - live-caption transcription

    /**
     * POST /api/voice/transcribe {conversationId, requesterId, audioBase64} →
     * { transcript } (≤280 chars). Server: 400 missing fields, 403
     * non-participant, 413 >512K b64, 422 empty, 502 service failure.
     * ASR is slow by nature - this ONE route carries a 60s per-request
     * timeout (Ktor 2 `timeout {}` request extension); every other call keeps
     * the plugin defaults untouched.
     */
    suspend fun transcribeVoice(
        conversationId: String,
        requesterId: String,
        audioBase64: String,
    ): PulseResult<VoiceTranscriptResultDto> =
        post(
            "/api/voice/transcribe",
            buildJsonObject {
                put("conversationId", conversationId)
                put("requesterId", requesterId)
                put("audioBase64", audioBase64)
            },
            timeoutMillis = TRANSCRIBE_TIMEOUT_MS,
        ) { PulseJson.decodeFromString(VoiceTranscriptResultDto.serializer(), it) }

    // Wave 6 - social graph & discovery (users / safety / blocks / reports / invites / channels / folders)

    /** PUT helper - the folder membership full-replace is the one PUT on the wire. */
    private suspend fun <T> put(path: String, body: JsonObject, parse: ((String) -> T)? = null): PulseResult<T> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.put(url(path)) {
                contentType(ContentType.Application.Json)
                setBody(body.toString())
                authHeader()
            }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                @Suppress("UNCHECKED_CAST")
                PulseResult.Success((parse?.invoke(text) ?: Unit) as T)
            } else {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "bad payload: ${e.message}")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    /** DELETE helper with a `userId` query param (safety unverify / unblock). */
    private suspend fun <T> deleteWithQuery(path: String, userId: String, parse: ((String) -> T)? = null): PulseResult<T> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.delete(
                url(path + (if ('?' in path) "&" else "?") + "userId=" + java.net.URLEncoder.encode(userId, "UTF-8")),
            ) { authHeader() }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                @Suppress("UNCHECKED_CAST")
                PulseResult.Success((parse?.invoke(text) ?: Unit) as T)
            } else {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "bad payload: ${e.message}")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    /** DELETE helper with the FULL path (query already embedded - webhook delete's requesterId). */
    private suspend fun <T> deleteAt(path: String, parse: ((String) -> T)? = null): PulseResult<T> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.delete(url(path)) { authHeader() }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                @Suppress("UNCHECKED_CAST")
                PulseResult.Success((parse?.invoke(text) ?: Unit) as T)
            } else {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "bad payload: ${e.message}")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    /** DELETE helper with a JSON body { userId } (channel unsubscribe). */
    private suspend fun <T> deleteWithBody(path: String, userId: String, parse: ((String) -> T)? = null): PulseResult<T> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.delete(url(path)) {
                contentType(ContentType.Application.Json)
                setBody(jsonOf("userId" to userId).toString())
                authHeader()
            }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                @Suppress("UNCHECKED_CAST")
                PulseResult.Success((parse?.invoke(text) ?: Unit) as T)
            } else {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "The gateway did not confirm the change; refresh before retrying")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    /** DELETE helper with a caller-shaped JSON body (group kick/leave + scheduled cancel - { requesterId }). */
    private suspend fun <T> deleteWithJson(path: String, body: JsonObject, parse: ((String) -> T)? = null): PulseResult<T> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.delete(url(path)) {
                contentType(ContentType.Application.Json)
                setBody(body.toString())
                authHeader()
            }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                @Suppress("UNCHECKED_CAST")
                PulseResult.Success((parse?.invoke(text) ?: Unit) as T)
            } else {
                failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
            }
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "The gateway did not confirm the change; refresh before retrying")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    /** GET /api/users/{id} → { user: AppUser } (the full profile page payload). */
    suspend fun fullUser(userId: String, viewer: String? = null): PulseResult<FullUserDto> =
        get("/api/users/" + roomReadPath(userId), fresh = viewer != null) { parseScopedProfile(it, userId, viewer).first }

    suspend fun profileWriteBasis(userId: String): PulseResult<Pair<FullUserDto, Long?>> =
        get("/api/users/" + roomReadPath(userId), fresh = true) { parseScopedProfile(it, userId, userId) }

    private fun parseScopedProfile(raw: String, userId: String, viewer: String?): Pair<FullUserDto, Long?> {
            val root = PulseJson.parseToJsonElement(raw) as? JsonObject ?: error("Profile is missing.")
            val profile = requireNotNull(PulseJson.decodeFromString(UserEnvelopeDto.serializer(), raw).user)
            require(profile.id == userId && profile.name.isNotBlank()) { "Profile did not match the reviewed account." }
            val revision = (root["revision"] as? JsonPrimitive)?.content?.toLongOrNull()
            val scoped = root.containsKey("profileScope")
            if (scoped) {
                val proof = root["profileScope"] as? JsonObject ?: error("Profile scope is missing.")
                require(!viewer.isNullOrBlank() && revision != null && revision >= 0 && proof["version"] == JsonPrimitive(1) &&
                    proof["viewerId"] == JsonPrimitive(viewer) && proof["subjectId"] == JsonPrimitive(userId) &&
                    proof["revision"] == JsonPrimitive(revision)) { "Profile scope did not match." }
            }
            return profile to revision.takeIf { scoped }
        }

    /** Section 13 item 9 - PATCH /api/users/{id} receipt: the updated profile
     * plus the monotonic profileRev the SAME commit produced (and the durable
     * `replayed` verdict when the write was a lost-ACK replay). Both new fields
     * stay null when an old server omits them. */
    data class ProfilePatchReceipt(val user: FullUserDto, val revision: Long? = null, val replayed: Boolean? = null, val currentRevision: Long? = null)

    private fun decodeProfilePatchReceipt(text: String, owner: String, clientId: JsonElement?, expected: Long?): ProfilePatchReceipt {
        val root = PulseJson.parseToJsonElement(text) as? JsonObject ?: error("Missing profile receipt")
        val user = requireNotNull(PulseJson.decodeFromString(UserEnvelopeDto.serializer(), text).user)
        require(user.id == owner)
        val revision = (root["revision"] as? JsonPrimitive)?.content?.toLongOrNull()
        val replayed = (root["replayed"] as? JsonPrimitive)?.content?.toBooleanStrictOrNull()
        val scope = root["profileWriteScope"] as? JsonObject
        val current = (scope?.get("currentRevision") as? JsonPrimitive)?.content?.toLongOrNull()
        if (expected != null) {
            require(scope != null && current != null && revision != null && replayed != null &&
                scope["version"] == JsonPrimitive(1) && scope["viewerId"] == JsonPrimitive(owner) &&
                scope["clientId"] == clientId && scope["expectedRevision"] == JsonPrimitive(expected) &&
                revision == expected + 1 && current >= revision && (replayed || current == revision)) {
                "Profile operation could not be confirmed."
            }
        }
        return ProfilePatchReceipt(user, revision, replayed, current)
    }

    /** PATCH /api/users/{id} - only non-null fields ride the body ('' clears where the wire allows). */
    suspend fun patchUser(userId: String, body: JsonObject, expected: Long? = null): PulseResult<ProfilePatchReceipt> =
        patch("/api/users/" + roomReadPath(userId) + (expected?.let { "?profileRevision=$it" } ?: ""), body) {
            decodeProfilePatchReceipt(it, userId, body["clientId"], expected)
        }

    /** GET /api/users/{id}/stats → { stats } (messages/reactions/photos/voiceNotes/chats/groups). */
    suspend fun userStats(owner: String): PulseResult<UserStatsDto> =
        get("/api/users/" + roomReadPath(owner) + "/stats", fresh = true) { raw ->
            val root = PulseJson.parseToJsonElement(raw) as? JsonObject ?: error("Account activity is missing.")
            val proof = root["footprintScope"] as? JsonObject
            require(proof != null && proof["version"] == JsonPrimitive(1) &&
                proof["viewerId"] == JsonPrimitive(owner) && proof["subjectId"] == JsonPrimitive(owner)) {
                "Account activity scope did not match."
            }
            val stats = root["stats"] as? JsonObject ?: error("Account activity is missing.")
            val counters = listOf("messages", "reactions", "photos", "voiceNotes", "chats", "groups", "days")
            require(counters.all { key ->
                (stats[key] as? JsonPrimitive)?.let { !it.isString && (it.content.toLongOrNull() ?: -1L) >= 0L } == true
            }) { "Account activity counts could not be confirmed." }
            requireNotNull(PulseJson.decodeFromString(StatsEnvelopeDto.serializer(), raw).stats).also {
                require(!it.joinedAt.isNullOrBlank() && it.groups <= it.chats &&
                    it.photos <= it.messages && it.voiceNotes <= it.messages) { "Invalid account activity summary." }
            }
        }

    data class ConfirmedRoomTheme(val value: app.pulse.domain.model.ConvTheme?, val revision: Long,
                                  val settingsRevision: Long, val superseded: Boolean = false)

    private fun roomThemeJson(value: app.pulse.domain.model.ConvTheme?): JsonElement = value?.let {
        buildJsonObject {
            put("wallpaper", it.wallpaper)
            it.tint?.let { tint -> put("tint", tint) }
        }
    } ?: JsonNull

    private fun decodeRoomThemeValue(value: JsonElement): app.pulse.domain.model.ConvTheme? {
        if (value == JsonNull) return null
        val theme = value as? JsonObject ?: error("Invalid chat theme.")
        val wallpaper = (theme["wallpaper"] as? JsonPrimitive)?.takeIf { it.isString }?.content
        val tint = (theme["tint"] as? JsonPrimitive)?.takeIf { it.isString }?.content
        require(wallpaper != null && wallpaper in app.pulse.domain.model.ConvTheme.WALLPAPERS &&
            theme.keys.all { it == "wallpaper" || it == "tint" } &&
            (!theme.containsKey("tint") || (tint != null && tint in app.pulse.domain.model.ConvTheme.TINTS)))
        return app.pulse.domain.model.ConvTheme(wallpaper, tint)
    }

    private fun decodeConfirmedRoomTheme(raw: String, owner: String, room: String, operation: String? = null,
        expected: Long? = null, desired: app.pulse.domain.model.ConvTheme? = null): ConfirmedRoomTheme {
        val root = PulseJson.parseToJsonElement(raw) as? JsonObject ?: error("Chat theme missing.")
        require(root["version"] == JsonPrimitive(1) && root["ownerId"] == JsonPrimitive(owner) &&
            root["roomId"] == JsonPrimitive(room)) { "Chat theme did not match this room." }
        fun number(key: String): Long = (root[key] as? JsonPrimitive)?.takeUnless { it.isString }
            ?.content?.toLongOrNull() ?: error("Missing chat theme revision.")
        val revision = number("revision")
        val settingsRevision = number("settingsRevision")
        val value = decodeRoomThemeValue(requireNotNull(root["theme"]))
        require(revision >= 0 && settingsRevision >= revision)
        if (operation == null) return ConfirmedRoomTheme(value, revision, settingsRevision)
        val applied = number("appliedRevision")
        val replayState = root["replayed"]
        require(replayState == JsonPrimitive(true) || replayState == JsonPrimitive(false))
        val replayed = replayState == JsonPrimitive(true)
        require(root["clientId"] == JsonPrimitive(operation) && expected == number("expectedRevision") &&
            expected != null && applied > expected && revision >= applied &&
            decodeRoomThemeValue(requireNotNull(root["requestedTheme"])) == desired &&
            (if (revision == applied) value == desired else replayed)) { "Chat theme update was not confirmed." }
        return ConfirmedRoomTheme(value, revision, settingsRevision, revision != applied)
    }

    suspend fun confirmedRoomTheme(owner: String, room: String): PulseResult<ConfirmedRoomTheme> =
        get("/api/conversations/" + roomReadPath(room) + "/theme", fresh = true) {
            decodeConfirmedRoomTheme(it, owner, room)
        }

    suspend fun updateReviewedRoomTheme(owner: String, room: String, operation: String, expected: Long,
        reviewed: app.pulse.domain.model.ConvTheme?, desired: app.pulse.domain.model.ConvTheme?): PulseResult<ConfirmedRoomTheme> =
        patch("/api/conversations/" + roomReadPath(room) + "/theme", buildJsonObject {
            put("clientId", operation)
            put("expectedRevision", expected)
            put("reviewedTheme", roomThemeJson(reviewed))
            put("theme", roomThemeJson(desired))
        }) { decodeConfirmedRoomTheme(it, owner, room, operation, expected, desired) }

    private fun anuxeveQuery(value: String) = java.net.URLEncoder.encode(value, "UTF-8")
    private fun anuxevePairPath(owner: String, peer: String) =
        "/api/anuxeve/connections/" + anuxeveQuery(peer) + "?ownerId=" + anuxeveQuery(owner)

    suspend fun anuxevePair(owner: String, peer: String): PulseResult<app.pulse.protocol.AnuxevePairDto> =
        get(anuxevePairPath(owner,peer)+"&recovery=1", fresh = true) {
            app.pulse.protocol.AnuxeveSocialWire.pair(PulseJson.decodeFromString(app.pulse.protocol.AnuxevePairDto.serializer(),it),owner,peer)
        }
    suspend fun anuxeveChange(owner:String,peer:String,action:String,revision:Long,operation:String?,
        fence:String?,cancelPending:Boolean,mayReadReceipt:()->Boolean):PulseResult<app.pulse.protocol.AnuxevePairDto> =
        postReviewedConnection(owner,peer,action,revision,operation,fence,cancelPending,null,mayReadReceipt)

    internal suspend fun postReviewedConnection(owner:String,peer:String,action:String,revision:Long,operation:String?,
        fence:String?,cancelPending:Boolean,resident:NativeResidentPost?,mayReadReceipt:()->Boolean):PulseResult<app.pulse.protocol.AnuxevePairDto> {
        val first = resident?.takeIf { operation != null && fence != null && !cancelPending &&
            ((action=="accept" && it.kind=="accepted") || (action=="remove" && it.kind=="removed")) }
        fun matches(pair:app.pulse.protocol.AnuxevePairDto)=operation!=null&&pair.confirmsOperation(operation,action,revision)&&
            (fence==null||pair.operation?.reviewedFence==fence)
        val outcome=post(anuxevePairPath(owner,peer)+"&autoAcceptReceipt=1",buildJsonObject {
            put("action",action);put("revision",revision);operation?.let{put("operationId",it)}
            fence?.let{put("reviewedFence",it)}
            if(cancelPending)put("cancelPending",true)
            first?.let { put("treeResidentReview",it.body()) }
        },noStore=first!=null) {
            val pair=app.pulse.protocol.AnuxeveSocialWire.pair(PulseJson.decodeFromString(app.pulse.protocol.AnuxevePairDto.serializer(),it),owner,peer)
            require(if(operation!=null)matches(pair) else app.pulse.protocol.AnuxeveSocialWire.confirmsTransition(pair,action,revision))
            if (first != null && pair.operation?.cancelled == false &&
                app.pulse.protocol.AnuxeveSocialWire.confirmsTransition(pair,action,revision)) first.readDirect(it)
            pair
        }
        if(operation==null||outcome is PulseResult.Success)return outcome
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!mayReadReceipt())return outcome
        val observed=anuxevePair(owner,peer)
        return if(observed is PulseResult.Success&&matches(observed.value))observed else outcome
    }
    suspend fun anuxeveAutoAcceptRules(owner: String, after: String): PulseResult<app.pulse.protocol.AnuxeveAutoAcceptPageDto> =
        get("/api/anuxeve/connection-auto-accept?ownerId=" + anuxeveQuery(owner) + "&after=" + anuxeveQuery(after), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveAutoAcceptPageDto.serializer(), it).confirmed(owner, after)
        }

    suspend fun setAnuxeveAutoAcceptRule(owner:String,peer:String,signal:String,revision:Long,modern:Boolean,
        mayReadReceipt:()->Boolean):PulseResult<app.pulse.protocol.AnuxeveAutoAcceptRuleDto> {
        val operation=if(modern)java.util.UUID.randomUUID().toString() else null
        val response=post("/api/anuxeve/connections/" + anuxeveQuery(peer) + "/auto-accept?ownerId=" + anuxeveQuery(owner), buildJsonObject {
            put("signal",signal);put("revision",revision);operation?.let{put("operationId",it)}
        }) {
            val result=PulseJson.decodeFromString(app.pulse.protocol.AnuxeveAutoAcceptRuleReceiptDto.serializer(),it)
            require(owner!=peer&&result.ownerId==owner&&result.peerId==peer&&result.rule.valid()&&
                result.rule.signal==signal&&result.rule.revision>=revision&&
                (operation==null||result.rule.confirms(operation,revision,signal)))
            result.rule
        }
        if(operation==null||response is PulseResult.Success)return response
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!mayReadReceipt())return response
        val pair=anuxevePair(owner,peer)
        val rule=if(pair is PulseResult.Success)pair.value.autoAcceptRule else null
        if(rule!=null&&rule.confirms(operation,revision,signal))return PulseResult.Success(rule)
        return response
    }
    suspend fun anuxeveConnections(owner: String, after: String): PulseResult<app.pulse.protocol.AnuxeveConnectionsDto> =
        get("/api/anuxeve/connections?ownerId=" + anuxeveQuery(owner) + "&after=" + anuxeveQuery(after), fresh = true) {
            app.pulse.protocol.AnuxeveSocialWire.page(PulseJson.decodeFromString(app.pulse.protocol.AnuxeveConnectionsDto.serializer(),it),owner,after)
        }
    suspend fun anuxeveConnectionPreferences(owner: String): PulseResult<app.pulse.protocol.AnuxeveConnectionPreferencesDto> =
        get("/api/anuxeve/connection-preferences?ownerId=" + anuxeveQuery(owner), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveConnectionPreferencesDto.serializer(), it).confirmed(owner)
        }

    suspend fun setAnuxeveConnectionPreferences(owner:String,revision:Long,preferred:String?,spark:Boolean?,flare:Boolean?,limit:Int?,
        modern:Boolean,mayReadReceipt:()->Boolean):PulseResult<app.pulse.protocol.AnuxeveConnectionPreferencesDto> {
        val operation=if(modern)java.util.UUID.randomUUID().toString() else null
        val requested=app.pulse.protocol.ConnectionPreferencesReviewedRequest(revision,preferred,spark,flare,limit)
        val result=post("/api/anuxeve/connection-preferences?ownerId="+anuxeveQuery(owner),buildJsonObject {
            put("revision",revision);preferred?.let{put("preferredSignal",it)}
            spark?.let{put("acceptsSpark",it)};flare?.let{put("acceptsFlare",it)}
            limit?.let{put("connectionLimit",it)};operation?.let{put("operationId",it)}
        }){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveConnectionPreferencesDto.serializer(),it).confirmed(owner)
                .also{require(it.matches(preferred,spark,flare,limit)&&it.revision>=revision&&
                    (operation==null||it.confirms(operation,requested)))}
        }
        if(operation==null||result is PulseResult.Success)return result
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!mayReadReceipt())return result
        val current=anuxeveConnectionPreferences(owner)
        return if(current is PulseResult.Success&&current.value.confirms(operation,requested))current else result
    }
    suspend fun anuxeveIncomingSparkCount(owner: String): PulseResult<Int> =
        get("/api/anuxeve/connections/incoming-count?ownerId=" + anuxeveQuery(owner), fresh = true) {
            val badge = PulseJson.decodeFromString(app.pulse.protocol.AnuxeveIncomingCountDto.serializer(), it)
            require(owner.isNotBlank() && badge.ownerId == owner && badge.pendingCount >= 0)
            badge.pendingCount
        }
    suspend fun anuxeveIncomingSparks(owner: String, after: String): PulseResult<app.pulse.protocol.AnuxeveConnectionsDto> =
        anuxevePendingSparks(owner, after, "incoming")

    suspend fun anuxeveOutgoingSparks(owner: String, after: String): PulseResult<app.pulse.protocol.AnuxeveConnectionsDto> =
        anuxevePendingSparks(owner, after, "outgoing")

    private suspend fun anuxevePendingSparks(owner: String, after: String, direction: String): PulseResult<app.pulse.protocol.AnuxeveConnectionsDto> =
        get("/api/anuxeve/connections?filter=" + direction + "&ownerId=" + anuxeveQuery(owner) + "&after=" + anuxeveQuery(after), fresh = true) {
            app.pulse.protocol.AnuxeveSocialWire.page(
                PulseJson.decodeFromString(app.pulse.protocol.AnuxeveConnectionsDto.serializer(), it), owner, after, direction,
            ).also { page -> require(page.connections.all { entry -> entry.state == direction }) }
        }
    suspend fun anuxeveTree(owner: String): PulseResult<app.pulse.protocol.AnuxeveTreeDto> =
        get("/api/anuxeve/tree?ownerId=" + anuxeveQuery(owner)) {
            app.pulse.protocol.AnuxeveSocialWire.tree(PulseJson.decodeFromString(app.pulse.protocol.AnuxeveTreeDto.serializer(),it),owner)
        }

    private fun starlinkPath(owner:String,story:String)="/api/anuxeve/starlink/"+anuxeveQuery(story)+"?requesterId="+anuxeveQuery(owner)
    suspend fun starlinkGraph(owner:String,story:String,candidateCursor:String?):PulseResult<app.pulse.protocol.StarlinkGraph> =
        get(starlinkPath(owner,story)+(candidateCursor?.let{"&candidateCursor="+anuxeveQuery(it)}?:"")){
            PulseJson.decodeFromString(app.pulse.protocol.StarlinkGraph.serializer(),it).confirmed(owner,story)
                .also{graph->require(graph.candidateCursor==candidateCursor)}
        }
    private val storyReceiptPolicyPattern = Regex("[A-Za-z0-9_-]{1,1983}[.][a-f0-9]{64}")

    suspend fun storyPresentationLease(owner: String, story: String, author: String): PulseResult<app.pulse.domain.repository.PulseRepository.SignedStoryPresentation> {
        val id = Regex("[a-zA-Z0-9_-]{1,128}")
        if (!id.matches(story) || !id.matches(author) || owner.isBlank())
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Story access could not be confirmed.")
        return get("/api/v2/stories/$story/presentation?requesterId=" + anuxeveQuery(owner) +
            "&authorId=" + anuxeveQuery(author), fresh = true) {
            val body = PulseJson.parseToJsonElement(it).jsonObject
            val duration = (body["validForMs"] as? JsonPrimitive)?.content?.toIntOrNull()
            require(body["presentationVersion"] == JsonPrimitive(1) &&
                body["viewerId"] == JsonPrimitive(owner) && body["storyId"] == JsonPrimitive(story) &&
                body["authorId"] == JsonPrimitive(author) && duration != null && duration in 0..8000 &&
                body["validForMs"] == JsonPrimitive(duration) && body["allowed"] == JsonPrimitive(duration > 0)) {
                "Story access could not be confirmed."
            }
            val policy = (body["receiptPolicy"] as? JsonPrimitive)?.takeIf { it.isString }?.content
            require(if (policy != null) duration > 0 && storyReceiptPolicyPattern.matches(policy)
                else "receiptPolicy" !in body) { "Story receipt policy did not match its presentation." }
            app.pulse.domain.repository.PulseRepository.SignedStoryPresentation(duration, policy)
        }
    }

    suspend fun openLinkedStory(owner:String, root:String, target:String, author:String):PulseResult<app.pulse.protocol.StoryItemDto> {
        val storyID=Regex("[a-zA-Z0-9_-]{1,128}")
        if (root == target || !storyID.matches(root) || !storyID.matches(target) || author.isBlank())
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Story unavailable.")
        return get("/api/stories/$root/starlink/$target?requesterId="+anuxeveQuery(owner)) {
            val receipt=PulseJson.decodeFromString(app.pulse.protocol.StarlinkOpenReceipt.serializer(),it)
            val item=receipt.story
            val path="/api/v2/stories/$target/media"
            val mediaMatches=when(item.kind){
                "image" -> item.imagePath==path && item.videoPath==null
                "video" -> item.videoPath==path && item.imagePath==null
                "text" -> item.imagePath==null && item.videoPath==null
                else -> false
            }
            require(receipt.openVersion==1 && receipt.viewerId==owner && receipt.rootId==root &&
                receipt.authorId==author && item.id==target && mediaMatches) { "Story unavailable." }
            item
        }
    }

    private fun crossStarlinkPath(owner: String, story: String, target: String? = null) =
        "/api/v2/stories/" + anuxeveQuery(story) + "/starlink-cross" +
            (target?.let { "/" + anuxeveQuery(it) } ?: "") + "?requesterId=" + anuxeveQuery(owner)

    suspend fun crossStarlinkPage(owner: String, story: String, author: String, after: String?):
        PulseResult<app.pulse.protocol.CrossStarlinkPage> =
        get(crossStarlinkPath(owner, story) + "&authorId=" + anuxeveQuery(author) +
            (after?.let { "&after=" + anuxeveQuery(it) } ?: ""), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.CrossStarlinkPage.serializer(), it)
                .confirmed(owner, story, author, after)
        }

    suspend fun crossStarlinkChange(owner: String, choice: app.pulse.protocol.CrossStarlinkChoice):
        PulseResult<app.pulse.protocol.CrossStarlinkReceipt> {
        if (!choice.isValid(owner)) return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Review the exact Story pair.")
        val pair = choice.pair
        return post(crossStarlinkPath(owner, pair.storyId), buildJsonObject {
            put("authorId", pair.authorId); put("peerStoryId", pair.targetStoryId); put("peerAuthorId", pair.targetAuthorId)
            put("action", choice.action); put("operationId", choice.operationId); put("expectedRevision", pair.revision)
        }) {
            PulseJson.decodeFromString(app.pulse.protocol.CrossStarlinkReceipt.serializer(), it).confirmed(owner, choice)
        }
    }

    suspend fun openCrossStarlink(owner: String, pair: app.pulse.protocol.CrossStarlinkPair):
        PulseResult<app.pulse.protocol.CrossStarlinkOpenReceipt> {
        if (!pair.validIds() || pair.revision != 2L)
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Linked Story unavailable.")
        return get(crossStarlinkPath(owner, pair.storyId, pair.targetStoryId) +
            "&authorId=" + anuxeveQuery(pair.authorId) + "&targetAuthorId=" + anuxeveQuery(pair.targetAuthorId) +
            "&revision=" + pair.revision, fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.CrossStarlinkOpenReceipt.serializer(), it)
                .confirmed(owner, pair)
        }
    }

    suspend fun starlinkChange(owner:String,story:String,target:String,linked:Boolean,expected:Boolean,reviewed:String?,
        mayReadReceipt:()->Boolean):PulseResult<app.pulse.protocol.StarlinkGraph> {
        val operation=reviewed?.let{java.util.UUID.randomUUID().toString()}
        val result=post(starlinkPath(owner,story),buildJsonObject{
            put("targetId",target);put("linked",linked);put("expectedLinked",expected)
            if(operation!=null&&reviewed!=null){put("operationId",operation);put("reviewedRevision",reviewed)}
        }){
            PulseJson.decodeFromString(app.pulse.protocol.StarlinkGraph.serializer(),it).confirmed(owner,story).also{graph->
                require(graph.canEdit&&graph.nodes.any{n->n.id==target}&&graph.linked(story,target)==linked)
                if(operation!=null&&reviewed!=null)require(graph.confirmsEdit(operation,reviewed,target,expected,linked))
            }
        }
        if(operation==null||reviewed==null||result is PulseResult.Success)return result
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!mayReadReceipt())return result
        val fresh=starlinkGraph(owner,story,null)
        if(fresh is PulseResult.Success&&fresh.value.confirmsEdit(operation,reviewed,target,expected,linked))return fresh
        return result
    }

    suspend fun anuxeveDmReceipts(owner:String,after:String):PulseResult<app.pulse.protocol.AnuxeveDmReceiptPage> =
        get("/api/anuxeve/dm-deletion/receipts?after="+anuxeveQuery(after), fresh = true){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveDmReceiptPage.serializer(),it).confirmed(owner,after)
        }
    private fun dmDeletionPath(room:String)="/api/anuxeve/dm-deletion/"+anuxeveQuery(room)
    suspend fun anuxeveDmDeletion(owner:String,room:String):PulseResult<app.pulse.protocol.AnuxeveDmDeletion> =
        get(dmDeletionPath(room), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveDmDeletion.serializer(), it).confirmed(owner, room)
        }
    suspend fun anuxeveDeleteDm(owner:String,snapshot:app.pulse.protocol.AnuxeveDmDeletion):PulseResult<app.pulse.protocol.AnuxeveDmDeletion> =
        post(dmDeletionPath(snapshot.conversationId),buildJsonObject{
            put("confirm","delete-for-both");put("updatedAt",requireNotNull(snapshot.updatedAt));put("metadataRev",requireNotNull(snapshot.metadataRev))
        }){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveDmDeletion.serializer(),it).confirmed(owner,snapshot.conversationId).also{r->require(r.state=="deleted")}}
    /** Use the reviewed gateway and credential, never the mutable client defaults. */
    internal suspend fun <T> withBoundGateway(
        origin: String,
        credential: String,
        current: () -> Boolean,
        run: suspend (PulseApi) -> PulseResult<T>,
    ): PulseResult<T> {
        val retired = PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, "Return to the original signed-in gateway.")
        if (!current()) return retired
        val transport = http.config { followRedirects = false }
        return try {
            val scoped = PulseApi(transport, bearerToken = { credential },
                onAuthInvalid = { message -> if (current()) onAuthInvalid(message) }, gateway = { origin },
                onAuthHint = { if (current()) onAuthHint() })
            if (!current()) retired else run(scoped)
        } finally {
            transport.close()
        }
    }

    suspend fun anuxeveGlobalPage(owner:String,before:String,known:app.pulse.protocol.AnuxeveGlobalPage?):
        PulseResult<app.pulse.protocol.AnuxeveGlobalPage> {
        val proof = known?.tokenFor(owner, before)?.let { "&snapshot=" + anuxeveQuery(it) }.orEmpty()
        return get("/api/anuxeve/global-chat?before=" + anuxeveQuery(before) + proof, fresh = true) {
            val root = PulseJson.parseToJsonElement(it).jsonObject
            if (root.keys.any { key -> key in setOf("feedSnapshotVersion", "requestedBefore", "snapshotToken", "unchanged") }) {
                require(root["feedSnapshotVersion"] == JsonPrimitive(1)) { "Global Chat snapshot was not confirmed." }
            }
            PulseJson.decodeFromJsonElement(app.pulse.protocol.AnuxeveGlobalPage.serializer(), root).adopting(owner, before, known)
        }
    }
    suspend fun globalMembership(owner:String):PulseResult<app.pulse.protocol.GlobalMembershipReceipt> =
        get("/api/anuxeve/global-chat/membership", fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.GlobalMembershipReceipt.serializer(),it)
                .also { receipt -> require(receipt.valid(owner)) }
        }

    suspend fun changeGlobalMembership(owner:String,intent:app.pulse.protocol.GlobalMembershipIntent,cancel:Boolean):
        PulseResult<app.pulse.protocol.GlobalMembershipReceipt> =
        post("/api/anuxeve/global-chat/membership",buildJsonObject {
            put("userId",owner);put("join",intent.join);put("rulesVersion",intent.rulesVersion);put("cancel",cancel)
            put("reviewedRevision",intent.reviewedRevision);put("operationId",intent.operationId)
        }) { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.GlobalMembershipReceipt.serializer(),raw)
                .also { require(it.confirms(owner,intent)) }
        }

    suspend fun anuxeveGlobalAction(owner:String,action:app.pulse.protocol.AnuxeveGlobalAction):PulseResult<app.pulse.protocol.AnuxeveGlobalReceipt> =
        post("/api/anuxeve/global-chat",buildJsonObject{
            put("action",action.action);action.content?.let{put("content",it)};action.clientId?.let{put("clientId",it)};action.messageId?.let{put("messageId",it)};action.reason?.let{put("reason",it)};action.rulesVersion?.let{put("rulesVersion",it)}
        }){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveGlobalReceipt.serializer(),it).confirmed(owner,action)}
    suspend fun anuxeveGlobalModerationReceipt(owner: String, action: app.pulse.protocol.AnuxeveGlobalAction): PulseResult<Boolean> =
        post("/api/anuxeve/global-chat/action-receipt", buildJsonObject {
            put("action", action.action)
            action.messageId?.let { put("messageId", it) }
            action.reason?.let { put("reason", it) }
        }) { raw ->
            val root = PulseJson.parseToJsonElement(raw).jsonObject
            require(action.action in setOf("remove", "report") && !action.messageId.isNullOrBlank() &&
                root["version"] == JsonPrimitive(1) && root["viewerId"] == JsonPrimitive(owner) &&
                root["action"] == JsonPrimitive(action.action) && root["messageId"] == JsonPrimitive(action.messageId) &&
                root["reason"] == JsonPrimitive(action.reason.orEmpty())) { "The moderation receipt was not confirmed." }
            when (root["confirmed"]) {
                JsonPrimitive(true) -> true
                JsonPrimitive(false) -> false
                else -> throw kotlinx.serialization.SerializationException("The moderation receipt was incomplete.")
            }
        }

    suspend fun anuxeveGlobalSendReceipt(owner: String, clientId: String): PulseResult<app.pulse.protocol.AnuxeveGlobalSendReceipt> =
        post("/api/anuxeve/global-chat/receipt?resolution=2", buildJsonObject { put("clientId", clientId) }) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveGlobalSendReceipt.serializer(), it).confirmed(owner, clientId)
        }

    suspend fun cancelAnuxeveGlobalSend(owner: String, clientId: String): PulseResult<app.pulse.protocol.AnuxeveGlobalSendReceipt> =
        post("/api/anuxeve/global-chat/cancel-send", buildJsonObject { put("clientId", clientId) }) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveGlobalSendReceipt.serializer(), it).confirmed(owner, clientId)
                .also { receipt -> require(receipt.state != "notObserved") { "Public send cancellation was not confirmed." } }
        }

    suspend fun trophyShelf(owner: String, subject: String): PulseResult<app.pulse.protocol.TrophyShelfState> =
        get("/api/anuxeve/profile-trophies/" + anuxeveQuery(subject)) {
            PulseJson.decodeFromString(app.pulse.protocol.TrophyShelfState.serializer(), it).confirmed(owner, subject)
        }

    suspend fun makeTrophyShelfPrivate(owner:String,subject:String,revision:Long):PulseResult<app.pulse.protocol.TrophyShelfState> =
        patch("/api/anuxeve/profile-trophies/"+anuxeveQuery(subject)+"/privacy",jsonOf("expectedRevision" to revision)){
            PulseJson.decodeFromString(app.pulse.protocol.TrophyShelfState.serializer(),it).confirmed(owner,subject).also{state->
                require(owner==subject&&state.visibility=="private"&&state.revision in revision..(revision+1))
            }
        }

    suspend fun saveTrophyShelf(owner: String, subject: String, revision: Long, visibility: String,
        featured: String): PulseResult<app.pulse.protocol.TrophyShelfState> =
        post("/api/anuxeve/profile-trophies/" + anuxeveQuery(subject), buildJsonObject {
            put("revision", revision)
            put("visibility", visibility)
            put("featured", featured)
        }) {
            PulseJson.decodeFromString(app.pulse.protocol.TrophyShelfState.serializer(), it).confirmed(owner, subject).also { current ->
                require(current.canEdit && current.revision == revision + 1 &&
                    current.visibility == visibility && current.featured == featured)
            }
        }

    suspend fun profileVerification(owner: String, subject: String): PulseResult<app.pulse.protocol.ProfileVerificationDto> =
        get("/api/anuxeve/profile-verification/" + anuxeveQuery(subject)) {
            PulseJson.decodeFromString(app.pulse.protocol.ProfileVerificationDto.serializer(), it).confirmed(owner, subject)
        }
    suspend fun anuxeveCircles(owner:String,search:String,after:String):PulseResult<app.pulse.protocol.AnuxeveCircles> =
        get("/api/anuxeve/story-circles?search="+anuxeveQuery(search)+"&after="+anuxeveQuery(after),fresh=true){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveCircles.serializer(),it).confirmed(owner,search,after)
        }
    suspend fun anuxeveCirclesSave(owner:String,mode:String,revision:Long,peerIds:List<String>,modern:Boolean,
        mayReadReceipt:()->Boolean):PulseResult<app.pulse.protocol.AnuxeveCircles>{
        val operation=if(modern)java.util.UUID.randomUUID().toString() else null
        val response=post("/api/anuxeve/story-circles",buildJsonObject{
            put("mode",mode);put("revision",revision);put("peerIds",JsonArray(peerIds.map{JsonPrimitive(it)}))
            operation?.let{put("operationId",it)}
        }){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveCircles.serializer(),it).confirmed(owner).also{r->
                require(r.mode==mode&&r.revision==revision+1&&r.selected.map{it.id}.toSet()==peerIds.toSet()&&
                    (operation==null||r.confirms(operation,revision,mode,peerIds)))
            }
        }
        if(operation==null||response is PulseResult.Success)return response
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!mayReadReceipt())return response
        val current=anuxeveCircles(owner,"","")
        return if(current is PulseResult.Success&&current.value.confirms(operation,revision,mode,peerIds))current else response
    }
    suspend fun nativePriorityContacts(owner:String,after:String?,available:Boolean=false,search:String=""):PulseResult<app.pulse.protocol.NativePriorityList> =
        get("/api/anuxeve/priority-contacts?after="+anuxeveQuery(after.orEmpty())+
            (if (available) "&view=available" else "")+(if(search.isEmpty()) "" else "&q="+anuxeveQuery(search)), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativePriorityList.serializer(),it).confirmed(owner,after,available,search)
        }

    suspend fun nativePriorityContact(owner: String, peer: String): PulseResult<app.pulse.protocol.NativePriorityContact> =
        get("/api/anuxeve/priority-contacts/" + anuxeveQuery(peer), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativePriorityContact.serializer(), it).confirmed(owner, peer)
        }
    suspend fun setNativePriorityContact(owner: String, peer: String, enabled: Boolean, revision: Long,
        connectionRevision: Long, operation: String?, cancel: Boolean, mayReadReceipt: () -> Boolean): PulseResult<app.pulse.protocol.NativePriorityContact> {
        val result = patch("/api/anuxeve/priority-contacts/" + anuxeveQuery(peer), buildJsonObject {
            put("userId",owner);put("enabled",enabled);put("expectedRevision",revision)
            put("expectedConnectionRevision",connectionRevision)
            operation?.let { put("operationId",it) }
            if(cancel)put("cancel",true)
        }) {
            PulseJson.decodeFromString(app.pulse.protocol.NativePriorityContact.serializer(), it)
                .confirmed(owner, peer).also { state ->
                    require((state.enabled==enabled || state.operation?.cancelled==true) && state.eligible &&
                        state.connectionRevision==connectionRevision && state.revision>=revision && state.revision-revision<=1)
                    if (operation != null) require(state.confirmsOperation(operation,revision,connectionRevision,enabled))
                }
        }
        if (operation == null || result is PulseResult.Success) return result
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!mayReadReceipt()) return result
        val current = nativePriorityContact(owner,peer)
        if (current is PulseResult.Success && current.value.confirmsOperation(operation,revision,connectionRevision,enabled))
            return current
        return result
    }
    suspend fun nativeVoiceBio(owner: String, subject: String): PulseResult<app.pulse.protocol.NativeVoiceBio> =
        get("/api/anuxeve/voice-bio/" + anuxeveQuery(subject),fresh=true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeVoiceBio.serializer(), it).confirmed(owner, subject)
        }
    suspend fun saveNativeVoiceBio(owner: String, path: String?, keep: Boolean, visibility: String, revision:Long,reviewedAsset:String?,mayObserve:()->Boolean):PulseResult<app.pulse.protocol.NativeVoiceBio> {
        val operation=reviewedAsset?.let{java.util.UUID.randomUUID().toString()}
        val result=patch("/api/anuxeve/voice-bio/" + anuxeveQuery(owner), buildJsonObject {
            put("userId", owner); put("filePath", path?.let { JsonPrimitive(it) } ?: kotlinx.serialization.json.JsonNull)
            put("keepCurrent",keep);put("visibility",visibility);put("expectedRevision",revision)
            if(reviewedAsset!=null&&operation!=null){put("operationId",operation);put("expectedAssetId",reviewedAsset)}
        }) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeVoiceBio.serializer(), it).confirmed(owner, owner).also { receipt ->
                val settings = requireNotNull(receipt.settings)
                require(settings.visibility == visibility && settings.revision in revision..(revision + 1) &&
                    settings.hasRecording == (keep || path != null))
                if(operation!=null&&reviewedAsset!=null)require(
                    settings.sharingOperation?.confirms(operation,reviewedAsset,revision,visibility)==true)
                if (path != null) {
                    val asset = path.removePrefix("/api/uploads/").removeSuffix(".wav")
                    require(receipt.clip?.path == "/api/uploads/voice-bio/$owner/$asset")
                }
            }
        }
        if(operation==null||reviewedAsset==null||result is PulseResult.Success)return result
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!mayObserve())return result
        val current=nativeVoiceBio(owner,owner)
        return if(current is PulseResult.Success&&current.value.settings?.sharingOperation?.confirms(operation,reviewedAsset,revision,visibility)==true)
            current else result
    }
    suspend fun profileTrack(owner: String, subject: String): PulseResult<app.pulse.protocol.ProfileTrackReceipt> =
        get("/api/anuxeve/profile-track/" + anuxeveQuery(subject), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.ProfileTrackReceipt.serializer(), it).confirmed(owner, subject)
        }

    suspend fun saveProfileTrack(owner: String, trackUrl: String, shared: Boolean, revision: Long): PulseResult<app.pulse.protocol.ProfileTrackReceipt> {
        val operation = java.util.UUID.randomUUID().toString()
        val expected = if (trackUrl.isBlank()) null else (
            app.pulse.protocol.ProfileTrackLink.normalize(trackUrl)
                ?: return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Use a Spotify track or YouTube video HTTPS link.")
        )
        val visibility = if (shared && expected != null) "connections" else "private"
        return patch("/api/anuxeve/profile-track/" + anuxeveQuery(owner), buildJsonObject {
            put("userId", owner)
            put("url", expected?.url.orEmpty())
            put("visibility", visibility)
            put("expectedRevision", revision)
            put("operationId", operation)
        }) {
            PulseJson.decodeFromString(app.pulse.protocol.ProfileTrackReceipt.serializer(), it).confirmed(owner, owner).also { receipt ->
                val state = requireNotNull(receipt.settings)
                require(receipt.operationId == operation && state.revision in revision..(revision + 1))
                require(receipt.track == expected && state.visibility == visibility)
            }
        }
    }

    suspend fun profileSoundtrack(owner: String, subject: String): PulseResult<app.pulse.protocol.ProfileSoundtrack> =
        get("/api/anuxeve/profile-soundtrack/" + anuxeveQuery(subject),fresh=true) {
            PulseJson.decodeFromString(app.pulse.protocol.ProfileSoundtrack.serializer(), it).confirmed(owner, subject)
        }

    suspend fun updateProfileSoundtrackVisibility(owner:String,visibility:String,revision:Long,reviewedAsset:String?,
        mayObserve:()->Boolean):PulseResult<app.pulse.protocol.ProfileSoundtrack> {
        val operation=reviewedAsset?.let{java.util.UUID.randomUUID().toString()}
        val result=patch("/api/anuxeve/profile-soundtrack/"+anuxeveQuery(owner)+"/visibility",buildJsonObject{
            put("userId",owner);put("visibility",visibility);put("expectedRevision",revision)
            if(reviewedAsset!=null&&operation!=null){put("operationId",operation);put("expectedAssetId",reviewedAsset)}
        }){
            PulseJson.decodeFromString(app.pulse.protocol.ProfileSoundtrack.serializer(),it).confirmed(owner,owner).also{receipt->
                val settings=requireNotNull(receipt.settings)
                require(settings.hasRecording&&settings.visibility==visibility&&settings.revision in revision..(revision+1))
                if(reviewedAsset!=null&&operation!=null)require(
                    settings.sharingOperation?.confirms(operation,reviewedAsset,revision,visibility)==true)
            }
        }
        if(operation==null||reviewedAsset==null||result is PulseResult.Success)return result
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!mayObserve())return result
        val current=profileSoundtrack(owner,owner)
        return if(current is PulseResult.Success&&current.value.settings?.sharingOperation?.confirms(operation,reviewedAsset,revision,visibility)==true)
            current else result
    }

    suspend fun saveProfileSoundtrack(owner: String, path: String?, visibility: String, revision: Long): PulseResult<app.pulse.protocol.ProfileSoundtrack> =
        patch("/api/anuxeve/profile-soundtrack/" + anuxeveQuery(owner), buildJsonObject {
            put("userId", owner)
            put("filePath", path?.let { JsonPrimitive(it) } ?: kotlinx.serialization.json.JsonNull)
            put("visibility", visibility)
            put("expectedRevision", revision)
        }) {
            PulseJson.decodeFromString(app.pulse.protocol.ProfileSoundtrack.serializer(), it).confirmed(owner, owner).also { receipt ->
                val settings = requireNotNull(receipt.settings)
                require(settings.revision in revision..revision + 1 && settings.visibility == visibility)
                val expected = path?.removePrefix("/api/uploads/")?.removeSuffix(".wav")
                require(if (expected == null) !settings.hasRecording && receipt.clip == null
                    else receipt.clip?.path == "/api/uploads/profile-soundtrack/$owner/$expected")
            }
        }

    suspend fun profileSoundtrackBytes(viewer:String,subject:String,clip:app.pulse.protocol.ProfileSoundtrackClip,
        mayRead:()->Boolean):PulseResult<app.pulse.protocol.AuthorizedProfileAudio> =
        if(clip.validFor(subject))boundedProfileWav(viewer,subject,"profile-soundtrack",clip.path,mayRead,clip.visibilityReceipt)
        else PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Soundtrack address could not be verified.")

    suspend fun nativeVoiceBioBytes(viewer:String,subject:String,clip:app.pulse.protocol.NativeVoiceBioClip,
        mayRead:()->Boolean):PulseResult<app.pulse.protocol.AuthorizedProfileAudio> {
        if (!Regex("[A-Za-z0-9_-]{1,128}").matches(subject) || !clip.validFor(subject)) {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Voice bio address could not be verified.")
        }
        return boundedProfileWav(viewer,subject,"voice-bio",clip.path,mayRead,clip.visibilityReceipt)
    }

    private suspend fun boundedProfileWav(viewer:String,subject:String,kind:String,path:String,mayRead:()->Boolean, visibilityReceipt:String?=null):PulseResult<app.pulse.protocol.AuthorizedProfileAudio> {
        val limit = 480_044
        if (gateway().isBlank()) return offlineFailure
        val unavailable=PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Profile audio access couldn’t be confirmed.")
        if(!mayRead())return unavailable
        return try {
            val loaded:PulseResult<ByteArray> = http.prepareGet(url(path)) {
                authHeader()
                header(HttpHeaders.CacheControl,"no-cache, no-store")
                visibilityReceipt?.let { header("X-Anuxeve-Audio-Review",it) }
                timeout { requestTimeoutMillis = 15_000 }
            }.execute { res ->
                if (!res.status.isSuccess()) {
                    return@execute failureOf(res.status.value, res.bodyAsText(), res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
                }
                if (res.status.value != 200 || res.headers[HttpHeaders.ContentType]?.substringBefore(';') != "audio/wav" ||
                    (res.headers[HttpHeaders.ContentLength]?.toLongOrNull() ?: 0L) > limit) {
                    return@execute PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Invalid profile audio.")
                }
                val sink = java.io.ByteArrayOutputStream()
                val channel = res.bodyAsChannel()
                val scratch = ByteArray(8192)
                while (true) {
                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                    val n = channel.readAvailable(scratch, 0, scratch.size)
                    if (n < 0) break
                    if (sink.size() + n > limit) return@execute PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Profile audio is too large.")
                    sink.write(scratch, 0, n)
                }
                if (sink.size() < 16_044) PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Profile audio is incomplete.")
                else PulseResult.Success(sink.toByteArray())
            }
            val bytes=when(loaded){
                is PulseResult.Success->loaded.value
                is PulseResult.Failure->return loaded
            }
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if(!mayRead())return unavailable
            val digest=java.security.MessageDigest.getInstance("SHA-256").digest(bytes)
                .joinToString(""){"%02x".format(it.toInt() and 0xff)}
            val audio=app.pulse.protocol.AuthorizedProfileAudio(bytes,subject,kind,path,digest,0L,visibilityReceipt)
            when(val fresh=renewProfileAudio(viewer,audio,mayRead)){
                is PulseResult.Success -> PulseResult.Success(audio.copy(deadlineElapsedMs=fresh.value))
                is PulseResult.Failure -> fresh
            }
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, error.message)
        }
    }

    suspend fun observeProfileAudioExpiry(owner:String,choice:app.pulse.protocol.ProfileAudioPublication):PulseResult<Boolean> {
        val digest=choice.digest ?:return PulseResult.Success(false)
        return post("/api/anuxeve/profile-audio/observe-expiry",buildJsonObject{
            put("path",choice.path);put("uploadKey",choice.key);put("sha256",digest)
        }){
            PulseJson.decodeFromString(app.pulse.protocol.ProfileAudioExpiryObservation.serializer(),it).confirmed(owner,choice)
        }
    }

    suspend fun renewProfileAudio(viewer:String,audio:app.pulse.protocol.AuthorizedProfileAudio,
        mayRead:()->Boolean):PulseResult<Long> {
        val unavailable=PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Profile audio access couldn’t be confirmed.")
        if(!audio.validPath()||!mayRead())return unavailable
        val started=android.os.SystemClock.elapsedRealtime()
        val proof=get(audio.path+"?audioProof=1",fresh=true){
            PulseJson.decodeFromString(app.pulse.protocol.ProfileAudioUseProof.serializer(),it)
        }
        if(!mayRead()||proof !is PulseResult.Success)return unavailable
        val receipt=proof.value
        val cap=receipt.validForMs ?: return unavailable
        val deadline=started+cap
        return if(cap in 1L..6_000L&&deadline>android.os.SystemClock.elapsedRealtime()&&
            (audio.visibilityReceipt == null || audio.visibilityReceipt == receipt.visibilityReceipt) &&
            receipt.confirms(viewer,audio.subject,audio.path.substringAfterLast('/'),audio.kind,audio.bytes.size,audio.digest))
            PulseResult.Success(deadline) else unavailable
    }

    suspend fun privateScenePack(owner: String, write: app.pulse.protocol.PrivateScenePackWrite? = null,
        owns: () -> Boolean = { true }): PulseResult<app.pulse.protocol.PrivateScenePackReceipt> {
        val unconfirmed = PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Private scene couldn’t be confirmed.")
        if (!owns() || (write != null && !write.valid()) || gateway().isBlank()) return unconfirmed
        val path = url("/api/anuxeve/me/profile-scene-pack")
        val transport = http.config { followRedirects = false }
        return try {
            val result = if (write == null) transport.get(path) {
                authHeader()
                header(HttpHeaders.CacheControl, "no-cache, no-store")
            } else transport.patch(path) {
                authHeader()
                header(HttpHeaders.CacheControl, "no-cache, no-store")
                contentType(ContentType.Application.Json)
                setBody(buildJsonObject {
                    put("operationId", write.operationId)
                    put("expectedRevision", write.expectedRevision)
                    put("recipe", write.recipe?.let { kotlinx.serialization.json.JsonPrimitive(it) } ?: kotlinx.serialization.json.JsonNull)
                }.toString())
            }
            if (!owns()) return unconfirmed
            val raw = result.bodyAsText()
            if (raw.length > 8_192 || !owns()) return unconfirmed
            if (!result.status.isSuccess()) return failureOf(result.status.value, raw,
                result.headers[HttpHeaders.RetryAfter], result.headers[HttpHeaders.Date])
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.PrivateScenePackReceipt.serializer(), raw).confirmed(owner)
            if (write != null && !receipt.confirms(write)) unconfirmed else PulseResult.Success(receipt)
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (_: Exception) { unconfirmed }
        finally { transport.close() }
    }

    suspend fun anuxeveWorld(owner:String,subject:String):PulseResult<app.pulse.protocol.AnuxeveWorldReceipt> =
        get("/api/anuxeve/profile-world/"+anuxeveQuery(subject),fresh=true){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveWorldReceipt.serializer(),it).confirmed(owner,subject)}

    suspend fun renewAmbientProfileMusic(owner:String,subject:String,music:String,adaptive:Boolean,atmosphere:String,musicReview:String?):PulseResult<Long>{
        val started=android.os.SystemClock.elapsedRealtime()
        return get("/api/anuxeve/profile-world/"+anuxeveQuery(subject)+"?musicAccess=1",fresh=true){
            val proof=PulseJson.decodeFromString(app.pulse.protocol.AmbientProfileMusicProof.serializer(),it)
            require(proof.viewerId==owner&&proof.subjectId==subject&&proof.music==music&&proof.adaptiveMusic==adaptive&&
                proof.sceneAtmosphere==atmosphere&&proof.validForMs in 1L..6_000L&&
                (musicReview==null||musicReview==proof.musicReview))
            (started+proof.validForMs).also{require(it>android.os.SystemClock.elapsedRealtime())}
        }
    }
    suspend fun anuxeveWorldSave(owner:String,settings:app.pulse.protocol.AnuxeveWorldSettings,reviewedOperation:Boolean,
        owns:()->Boolean):PulseResult<app.pulse.protocol.AnuxeveWorldReceipt>{
        val notConfirmed=PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Profile world settings weren’t confirmed.")
        if(!owns())return notConfirmed
        val operation=if(reviewedOperation)java.util.UUID.randomUUID().toString() else null
        val written=post("/api/anuxeve/profile-world/"+anuxeveQuery(owner),buildJsonObject{
            operation?.let{put("operationId",it)}
            put("treeOverride",settings.treeOverride?.let{ kotlinx.serialization.json.JsonPrimitive(it) }?:kotlinx.serialization.json.JsonNull)
            put("music",settings.music);put("musicVisibility",settings.musicVisibility);put("revision",settings.revision)
            settings.adaptiveMusic?.let{put("adaptiveMusic",it)}
            settings.scene?.let{put("scene",buildJsonObject{
                put("theme",it.theme);put("visibility",it.visibility)
                it.atmosphere?.let { value -> put("atmosphere",value) }
            })}
        }){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveWorldReceipt.serializer(),it).confirmed(owner,owner).also{r->
            require(r.confirmsSave(settings,operation))
        }}
        if(!owns())return notConfirmed
        if(written is PulseResult.Success||operation==null)return written
        val observation=anuxeveWorld(owner,owner)
        if(!owns())return notConfirmed
        return if(observation is PulseResult.Success&&observation.value.confirmsSave(settings,operation))observation else written
    }
    suspend fun anuxeveSupport(owner:String,ticketId:String?,cursor:String?):PulseResult<app.pulse.protocol.AnuxeveSupportReceipt> =
        get("/api/anuxeve/support"+(ticketId?.let{"?ticketId="+anuxeveQuery(it)}?:cursor?.let{"?cursor="+anuxeveQuery(it)}?:""), fresh = true){
            val receipt=PulseJson.decodeFromString(app.pulse.protocol.AnuxeveSupportReceipt.serializer(),it).confirmed(owner,ticketId)
            require(receipt.pageCursor==cursor&&(ticketId!=null||receipt.ticket==null))
            receipt
        }
    suspend fun anuxeveSupportWrite(owner:String,input:app.pulse.protocol.AnuxeveSupportWrite):PulseResult<app.pulse.protocol.AnuxeveSupportReceipt> =
        post("/api/anuxeve/support",buildJsonObject{
            put("action",input.action);put("ticketId",input.ticketId);put("clientId",input.clientId);put("subject",input.subject);put("category",input.category);put("body",input.body)
            if(input.membershipLane)put("membershipLane",true)
            if(input.legacyTeamLane)put("legacyTeamLane",true)
            input.closeReview?.let { put("closeReview",it) }
            input.messageReceiptVersion?.let { put("messageReceiptVersion",it) }
        }){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveSupportReceipt.serializer(),it).confirmed(owner,input.ticketId.ifBlank{null}).also{r->
            val ticket=requireNotNull(r.ticket)
            if(input.action=="close")require(input.ticketId.isNotBlank()&&ticket.state=="closed"&&
                (input.closeReview==null||(r.closedFromReview==input.closeReview&&r.closeClientId==input.clientId)))
            if(input.action=="create")require(ticket.subject==input.subject&&ticket.category==input.category&&
                (ticket.membershipLane==true)==input.membershipLane&&(ticket.legacyTeamLane==true)==input.legacyTeamLane)
            if(input.action!="close"){
                val accepted=r.acceptedMessageId
                require(input.messageReceiptVersion==1&&r.messageReceiptVersion==1&&r.messageClientId==input.clientId&&
                    !accepted.isNullOrBlank()&&r.messages.any{m->m.id==accepted&&m.role=="user"&&m.body==input.body})
            }
        }}
    suspend fun anuxeveSupportOperation(owner:String,input:app.pulse.protocol.AnuxeveSupportOperation):PulseResult<app.pulse.protocol.AnuxeveSupportOperationReceipt> =
        post("/api/anuxeve/support/receipt",buildJsonObject{
            put("action",input.action);put("ticketId",input.ticketId);put("clientId",input.clientId)
        }){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveSupportOperationReceipt.serializer(),it).confirmed(owner,input)}
    suspend fun nativeLegacyInvitation(owner: String): PulseResult<app.pulse.protocol.NativeLegacyInvitationView> =
        get("/api/anuxeve/legacy-invitation", fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeLegacyInvitationView.serializer(), it).confirmed(owner)
        }

    suspend fun decideNativeLegacyInvitation(owner: String, state: app.pulse.protocol.NativeLegacyInvitation,
                                             action: String, nonce: String): PulseResult<Unit> =
        patch("/api/anuxeve/legacy-invitation", buildJsonObject {
            put("invitation", state.id); put("revision", state.revision); put("action", action); put("nonce", nonce)
        }) {
            val r = PulseJson.decodeFromString(app.pulse.protocol.NativeLegacyInvitationReceipt.serializer(), it)
            requireReadContract(r.version == 1 && r.ownerId == owner && r.invitationId == state.id &&
                r.action == action && r.nonce == nonce && r.revision == state.revision + 1)
        }

    suspend fun nativeCommunityPreview(owner: String): PulseResult<app.pulse.protocol.NativeFeaturePreview> =
        get("/api/anuxeve/feature-previews/community-mentions", fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeFeaturePreview.serializer(), it).confirmed(owner)
        }

    suspend fun saveNativeCommunityPreview(owner: String, state: app.pulse.protocol.NativeFeaturePreview, enabled: Boolean): PulseResult<app.pulse.protocol.NativeFeaturePreview> =
        patch("/api/anuxeve/feature-previews/community-mentions", buildJsonObject {
            put("feature", state.feature ?: ""); put("stage", state.stage ?: "")
            put("stageRevision", state.stageRevision); put("revision", state.revision); put("enabled", enabled)
        }) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeFeaturePreview.serializer(), it).confirmed(owner).also { returned ->
                require(returned.feature == state.feature && returned.stage == state.stage &&
                    returned.stageRevision == state.stageRevision && returned.enabled == enabled &&
                    returned.revision == state.revision + (if (state.enabled == enabled) 0L else 1L))
            }
        }

    suspend fun nativePaidChatTheme(owner: String): PulseResult<app.pulse.protocol.NativePaidChatTheme> =
        get("/api/anuxeve/chat-appearance", fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativePaidChatTheme.serializer(), it).confirmed(owner)
        }

    suspend fun saveNativePaidChatTheme(owner: String, theme: String, revision: Long): PulseResult<app.pulse.protocol.NativePaidChatTheme> =
        patch("/api/anuxeve/chat-appearance", buildJsonObject { put("theme", theme); put("revision", revision) }) {
            PulseJson.decodeFromString(app.pulse.protocol.NativePaidChatTheme.serializer(), it).confirmed(owner).also {
                require(it.theme == theme && (it.revision == revision || it.revision == revision + 1))
            }
        }

    suspend fun anuxeveAnalytics(owner:String,days:Int):PulseResult<app.pulse.protocol.AnuxeveAnalyticsReceipt> = get("/api/anuxeve/membership/analytics?days="+days){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveAnalyticsReceipt.serializer(),it).confirmed(owner,days)}
    suspend fun anuxeveUploadQuota(owner:String):PulseResult<app.pulse.protocol.AnuxeveUploadQuota> = get("/api/anuxeve/membership/upload-quota"){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveUploadQuota.serializer(),it).confirmed(owner)}
    suspend fun revokeCurrentSignIn(owner: String): PulseResult<Unit> =
        deleteAt("/api/anuxeve/auth/session") {
            val receipt = PulseJson.parseToJsonElement(it).jsonObject
            require(receipt["ok"] == JsonPrimitive(true) && receipt["logoutVersion"] == JsonPrimitive(1) &&
                ((receipt["state"] == JsonPrimitive("revoked") && receipt["ownerId"] == JsonPrimitive(owner)) ||
                    (receipt["state"] == JsonPrimitive("unavailable") && "ownerId" !in receipt))) {
                "Server sign-out did not match the original credential."
            }
        }

    suspend fun anuxeveSignIns(owner: String, cursor: String?): PulseResult<app.pulse.protocol.AnuxeveSignIns> =
        get("/api/anuxeve/auth/security/sessions" + (cursor?.let { "?cursor=" + anuxeveQuery(it) }.orEmpty()), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveSignIns.serializer(), it).confirmed(owner, cursor)
        }

    suspend fun anuxeveSignInDecision(owner: String, reviewed: app.pulse.protocol.AnuxeveSignIn, observe: Boolean):
        PulseResult<app.pulse.protocol.AnuxeveSignInDecision> {
        val review = reviewed.review
        if (reviewed.current || !reviewed.valid() || review == null)
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Review this sign-in again.")
        val action = if (observe) "observe" else "revoke"
        return post("/api/anuxeve/auth/security/sessions/$action", jsonOf("sessionId" to reviewed.id, "review" to review)) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveSignInDecision.serializer(), it).confirmed(owner, reviewed, action)
        }
    }

    private val deletionRequestPath get() = "/api/anuxeve/auth/account-deletion"

    internal suspend fun anuxeveDeletionRequestState(owner: String):
        PulseResult<app.pulse.protocol.AnuxeveDeletionRequestReceipt> = get(deletionRequestPath, fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveDeletionRequestReceipt.serializer(), it).confirmed(owner)
        }

    internal suspend fun anuxeveRequestDeletion(owner: String, password: String, operation: String):
        PulseResult<app.pulse.protocol.AnuxeveDeletionRequestReceipt> =
        post(deletionRequestPath, buildJsonObject {
            put("currentPassword", password)
            put("operationId", operation)
            put("confirmation", "request-account-deletion-v1")
        }, timeoutMillis = 15_000) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveDeletionRequestReceipt.serializer(), it).confirmed(owner, operation)
        }

    private val passwordChangePath get() = "/api/anuxeve/auth/security/password"

    internal suspend fun anuxevePasswordChangeState(owner: String, operation: String?):
        PulseResult<app.pulse.protocol.AnuxevePasswordChangeReceipt> =
        get(passwordChangePath + (operation?.let { "?operationId=" + anuxeveQuery(it) } ?: ""), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxevePasswordChangeReceipt.serializer(), it)
                .confirmed(owner, operation)
        }

    internal suspend fun anuxeveChangePassword(owner: String, current: String, next: String, operation: String):
        PulseResult<app.pulse.protocol.AnuxevePasswordChangeReceipt> =
        post(passwordChangePath, buildJsonObject {
            put("currentPassword", current); put("newPassword", next); put("operationId", operation)
        }, timeoutMillis = 15_000) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxevePasswordChangeReceipt.serializer(), it)
                .confirmed(owner, operation).also { receipt ->
                    require(receipt.state == "changed") { "Password change was not confirmed." }
                }
        }

    suspend fun anuxeveSecurity(owner:String,revoke:Boolean,review:String?=null):PulseResult<app.pulse.protocol.AnuxeveSecurityReceipt>{
        val approved=if(revoke)review?.takeIf{it.matches(Regex("^[0-9a-f]{64}$"))} else null
        if(revoke&&approved==null)return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Refresh the session review first.")
        val decode:(String)->app.pulse.protocol.AnuxeveSecurityReceipt={PulseJson.decodeFromString(app.pulse.protocol.AnuxeveSecurityReceipt.serializer(),it).confirmed(owner,approved)}
        return if(approved!=null)post("/api/anuxeve/auth/security",buildJsonObject{
            put("action","revoke-others")
            put("review",approved)
        }){decode(it)} else get("/api/anuxeve/auth/security"){decode(it)}
    }
    private fun communityPath(id: String): String {
        require(Regex("[a-f0-9]{32}").matches(id))
        return "/api/v2/communities/$id"
    }

    suspend fun nativeCommunityIndex(owner: String, after: String): PulseResult<app.pulse.protocol.NativeCommunityIndex> =
        get("/api/v2/communities?after=" + anuxeveQuery(after), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityIndex.serializer(), it).confirmed(owner, after)
        }

    suspend fun nativeReviewCommunity(owner: String, id: String): PulseResult<app.pulse.protocol.NativeCommunityReview> =
        get(communityPath(id) + "/review", fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityReview.serializer(), it).confirmed(owner, id)
        }

    suspend fun nativeCreateCommunity(owner: String, name: String, premium: Boolean, operation: String): PulseResult<app.pulse.protocol.NativeCommunity> =
        post("/api/v2/communities", buildJsonObject {
            put("name", name); put("premium", premium); put("clientId", operation)
        }) {
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityCreateReceipt.serializer(), it)
            requireReadContract(receipt.ownerId == owner && receipt.clientId == operation && receipt.community.confirmed(owner) &&
                receipt.community.role == "owner" && receipt.community.name == name && receipt.community.premium == premium)
            receipt.community
        }

    suspend fun nativeCommunityAction(owner: String, id: String, action: String, revision: Long, peer: String, operation: String): PulseResult<Unit> =
        post(communityPath(id) + "/membership", buildJsonObject {
            put("action", action); put("revision", revision); put("nonce", operation)
            if (peer.isNotEmpty()) put("peerId", peer)
        }) {
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityActionReceipt.serializer(), it)
            requireReadContract(receipt.actionVersion == 1 && receipt.ownerId == owner && receipt.communityId == id &&
                receipt.action == action && receipt.reviewedRevision == revision && receipt.peerId == peer && receipt.nonce == operation)
        }

    suspend fun nativeCommunityRoster(owner: String, id: String): PulseResult<app.pulse.protocol.NativeCommunityRoster> =
        get(communityPath(id) + "/members", fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityRoster.serializer(), it).confirmed(owner, id)
        }

    suspend fun nativeCommunityCandidates(owner: String, id: String, query: String, after: String): PulseResult<app.pulse.protocol.NativeCommunityInvitePage> =
        get(communityPath(id) + "/invite-candidates?q=" + anuxeveQuery(query) + "&after=" + anuxeveQuery(after), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityInvitePage.serializer(), it).confirmed(owner, id, query, after)
        }

    suspend fun nativeCommunityMessages(owner: String, id: String, before: String): PulseResult<app.pulse.protocol.NativeCommunityMessages> =
        get(communityPath(id) + "/messages?before=" + anuxeveQuery(before), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityMessages.serializer(), it).confirmed(owner, id)
        }

    suspend fun joinNativeLegacyLounge(owner: String, id: String, nonce: String): PulseResult<Unit> =
        post(communityPath(id).replace("/communities/", "/communities/legacy-lounge/") + "/join",
            buildJsonObject { put("nonce", nonce) }) { raw ->
            val r = PulseJson.decodeFromString(app.pulse.protocol.NativeLegacyLoungeJoin.serializer(), raw)
            requireReadContract(r.version == 1 && r.ownerId == owner && r.communityId == id && r.joined && r.nonce == nonce)
        }

    suspend fun reportNativeCommunityMessage(owner: String, id: String, message: String, reason: String): PulseResult<Unit> =
        post(communityPath(id) + "/reports", buildJsonObject { put("messageId", message); put("reason", reason) }) {
            val r = PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityReportReceipt.serializer(), it)
            requireReadContract(r.version == 1 && r.ownerId == owner && r.communityId == id &&
                r.messageId == message && r.reason == reason && r.accepted)
        }

    suspend fun nativeCommunityReviewQueue(owner: String, id: String): PulseResult<app.pulse.protocol.NativeCommunityReviewQueue> =
        get(communityPath(id) + "/reports/review", fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityReviewQueue.serializer(), it).confirmed(owner, id)
        }

    suspend fun decideNativeCommunityReport(owner: String, id: String, message: String, decision: String, revision: Long): PulseResult<Unit> =
        post(communityPath(id) + "/reports/review", buildJsonObject {
            put("messageId", message); put("action", decision); put("revision", revision)
        }) {
            val r = PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityDecisionReceipt.serializer(), it)
            requireReadContract(r.version == 1 && r.ownerId == owner && r.communityId == id &&
                r.messageId == message && r.action == decision && revision in 1L until Long.MAX_VALUE && r.revision == revision + 1)
        }

    suspend fun nativeCommunityMentions(owner: String, id: String, before: String): PulseResult<app.pulse.protocol.NativeCommunityMentions> =
        get(communityPath(id) + "/mentions?before=" + anuxeveQuery(before), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.NativeCommunityMentions.serializer(), it).confirmed(owner, id, before)
        }

    suspend fun nativeCommunitySend(owner: String, id: String, body: String, operation: String): PulseResult<app.pulse.protocol.NativeCommunityMessage> =
        post(communityPath(id) + "/messages", buildJsonObject {
            put("body", body); put("clientId", operation)
        }) {
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.NativeCommunitySendReceipt.serializer(), it)
            requireReadContract(receipt.ownerId == owner && receipt.communityId == id && receipt.message.confirmed() &&
                receipt.message.senderId == owner && receipt.message.clientId == operation && receipt.message.body == body)
            receipt.message
        }

    suspend fun nativePlayStoreCatalog(owner: String, application: String, forRestore: Boolean): PulseResult<app.pulse.protocol.NativePlayStoreCatalog> =
        get("/api/anuxeve/billing/catalog?provider=play" + (if (forRestore) "&purpose=restore" else ""), fresh = true) { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.NativePlayStoreCatalog.serializer(), raw).confirmed(owner, application)
        }

    suspend fun claimNativePlaySubscription(owner: String, reference: String, nonce: String):
        PulseResult<app.pulse.protocol.NativePlayStoreClaim> {
        if (!Regex("[A-Za-z0-9._~+=-]{16,2048}").matches(reference) ||
            !Regex("[0-9a-f-]{36}").matches(nonce)) {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "The store purchase reference is unavailable.")
        }
        val outcome = post("/api/anuxeve/billing/claim", buildJsonObject {
            put("provider", "play"); put("reference", reference); put("nonce", nonce)
        }, timeoutMillis = 36_000L) { raw ->
            PulseJson.decodeFromString(app.pulse.protocol.NativePlayStoreClaim.serializer(), raw).confirmed(owner, nonce)
        }
        return when (outcome) {
            is PulseResult.Success -> outcome
            is PulseResult.Failure -> PulseResult.Failure(outcome.kind, "Google Play has not confirmed this membership.")
        }
    }

    suspend fun anuxeveMembership(owner:String,subject:String):PulseResult<app.pulse.protocol.AnuxeveMembership> =
        get("/api/anuxeve/membership/"+anuxeveQuery(subject)){PulseJson.decodeFromString(app.pulse.protocol.AnuxeveMembership.serializer(),it).confirmed(owner,subject)}
    private fun expressionPath(owner:String,subject:String)="/api/anuxeve/profile-style/"+anuxeveQuery(subject)+"?ownerId="+anuxeveQuery(owner)
    suspend fun anuxeveExpression(owner:String,subject:String):PulseResult<app.pulse.protocol.AnuxeveExpressionReceipt> =
        get(expressionPath(owner,subject), fresh = true){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveExpressionReceipt.serializer(),it).confirmed(owner,subject)
        }
    suspend fun anuxeveExpressionSave(owner:String,style:app.pulse.protocol.AnuxeveProfileExpression,
        reviewedOperation:Boolean,owns:()->Boolean):PulseResult<app.pulse.protocol.AnuxeveExpressionReceipt>{
        val unavailable=PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Profile expression wasn’t confirmed.")
        if(!owns())return unavailable
        val operation=if(reviewedOperation)java.util.UUID.randomUUID().toString() else null
        val written=post(expressionPath(owner,owner),buildJsonObject{
            operation?.let{put("operationId",it)}
            put("mood",style.mood);put("aura",style.aura);put("bioStyle",style.bioStyle);put("visibility",style.visibility);put("revision",style.revision)
            style.layout?.let { put("layout",it) }
            style.nameMotion?.let { put("nameMotion",it) }
            style.statusMotion?.let { put("statusMotion",it) }
            style.avatarExpression?.let { put("avatarExpression",it) }
            style.bioFont?.let { put("bioFont",it) }
            style.bioGradient?.let { put("bioGradient",it) }
            style.bioAnimated?.let { put("bioAnimated",it) }
        }){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveExpressionReceipt.serializer(),it).confirmed(owner,owner).also{r->
                require(r.confirmsSave(style,operation))
            }
        }
        if(!owns())return unavailable
        if(written is PulseResult.Success||operation==null)return written
        val observed=anuxeveExpression(owner,owner)
        if(!owns())return unavailable
        return if(observed is PulseResult.Success&&observed.value.confirmsSave(style,operation))observed else written
    }

    private val nearbyLivePath = "/api/anuxeve/discovery/nearby-live"
    private val nearbyLiveKeys = setOf("version", "ownerId", "revision", "generation")

    /** Allow only the advertised v1 fields, including the existing location-free discovery card. */
    private fun nearbyLiveObject(raw: String, fields: Set<String>): JsonObject {
        val value = PulseJson.parseToJsonElement(raw) as? JsonObject
        if (value == null || value.keys != nearbyLiveKeys + fields)
            throw kotlinx.serialization.SerializationException("Invalid approximate Nearby receipt.")
        return value
    }

    private fun nearbyLiveBadRequest() =
        PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Invalid approximate Nearby request.")

    suspend fun nearbyLiveCapability(owner: String, revision: Long): PulseResult<app.pulse.protocol.NearbyLiveCapability> {
        if (revision < 0) return nearbyLiveBadRequest()
        return get("$nearbyLivePath?revision=$revision", fresh = true) { raw ->
            nearbyLiveObject(raw, setOf("leaseSeconds"))
            PulseJson.decodeFromString(app.pulse.protocol.NearbyLiveCapability.serializer(), raw).also {
                if (!it.confirms(owner, revision))
                    throw kotlinx.serialization.SerializationException("Approximate Nearby capability could not be verified.")
            }
        }
    }

    suspend fun nearbyLiveStart(owner: String, visit: app.pulse.protocol.NearbyLiveVisit, cell: String,
        owns: () -> Boolean): PulseResult<app.pulse.protocol.NearbyLiveStart> {
        if (!owns() || !visit.isValid() || !app.pulse.protocol.isApproximateNearbyCell(cell)) return nearbyLiveBadRequest()
        return post(nearbyLivePath, buildJsonObject {
            put("action", "start")
            put("revision", visit.revision)
            put("generation", visit.generation)
            put("leaseId", visit.leaseId)
            put("cell", cell)
        }, timeoutMillis = 7_000L, noStore = true) { raw ->
            nearbyLiveObject(raw, setOf("leaseId", "validForMs"))
            PulseJson.decodeFromString(app.pulse.protocol.NearbyLiveStart.serializer(), raw).also {
                if (!it.confirms(owner, visit))
                    throw kotlinx.serialization.SerializationException("Approximate Nearby start could not be verified.")
            }
        }
    }

    suspend fun nearbyLivePeople(owner: String, visit: app.pulse.protocol.NearbyLiveVisit): PulseResult<app.pulse.protocol.NearbyLivePeople> {
        if (!visit.isValid()) return nearbyLiveBadRequest()
        return get("$nearbyLivePath?revision=${visit.revision}&generation=${visit.generation + 1L}&leaseId=${visit.leaseId}", fresh = true) { raw ->
            val body = nearbyLiveObject(raw, setOf("leaseId", "displayForMs", "people"))
            val people = body["people"] as? kotlinx.serialization.json.JsonArray
            val cardKeys = setOf("id", "name", "username", "color", "avatar", "about")
            if (people == null || (people.isNotEmpty() && people.size !in 3..12) ||
                people.any { (it as? JsonObject)?.keys != cardKeys })
                throw kotlinx.serialization.SerializationException("Invalid approximate Nearby card.")
            PulseJson.decodeFromString(app.pulse.protocol.NearbyLivePeople.serializer(), raw).also {
                if (!it.confirms(owner, visit))
                    throw kotlinx.serialization.SerializationException("Approximate Nearby people could not be verified.")
            }
        }
    }

    suspend fun nearbyLiveStop(owner: String, visit: app.pulse.protocol.NearbyLiveVisit): PulseResult<Unit> {
        if (!visit.isValid()) return nearbyLiveBadRequest()
        return post(nearbyLivePath, buildJsonObject {
            put("action", "stop")
            put("revision", visit.revision)
            put("generation", visit.generation)
            put("leaseId", visit.leaseId)
        }, timeoutMillis = 5_000L, notifyAuthFailure = false, noStore = true) { raw ->
            nearbyLiveObject(raw, setOf("leaseId", "stopped"))
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.NearbyLiveStop.serializer(), raw)
            if (!receipt.confirms(owner, visit))
                throw kotlinx.serialization.SerializationException("Approximate Nearby stop could not be verified.")
            Unit
        }
    }

    suspend fun anuxeveDiscoverySettings(owner:String):PulseResult<app.pulse.protocol.AnuxeveDiscoverySettings> =
        get("/api/anuxeve/discovery",fresh=true){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveDiscoverySettings.serializer(),it).confirmed(owner)
        }
    suspend fun anuxeveDiscoverySave(owner:String,pref:app.pulse.protocol.AnuxeveDiscoveryPreference,reviewedOperation:Boolean,
        owns:()->Boolean):PulseResult<app.pulse.protocol.AnuxeveDiscoverySettings>{
        val unavailable=PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION,"Discovery privacy wasn’t confirmed.")
        if(!owns())return unavailable
        val operation=if(reviewedOperation)java.util.UUID.randomUUID().toString() else null
        val written=post("/api/anuxeve/discovery",buildJsonObject{
            operation?.let{put("operationId",it)}
            put("visibility",pref.visibility);put("region",pref.region ?: "");put("revision",pref.revision)
            pref.worldwideRegion?.let { put("worldwideRegion",it) }
        }){
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveDiscoverySettings.serializer(),it).confirmed(owner)
                .also{require(it.confirmsSave(pref,operation,isReadback=false))}
        }
        if(!owns())return unavailable
        if(written is PulseResult.Success||operation==null)return written
        val observed=anuxeveDiscoverySettings(owner)
        if(!owns())return unavailable
        return if(observed is PulseResult.Success&&observed.value.confirmsSave(pref,operation,isReadback=true))observed else written
    }
    suspend fun nativeActivity(owner:String,subject:String):PulseResult<app.pulse.protocol.AnuxeveActivityPresence> =
        get("/api/anuxeve/activity/"+anuxeveQuery(subject)){raw->
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveActivityPresence.serializer(),raw).confirmed(owner,subject)
        }
    suspend fun setNativeActivitySharing(owner:String,sharing:Boolean,revision:Long,id:String):PulseResult<app.pulse.protocol.AnuxeveActivityPresence> =
        patch("/api/anuxeve/activity/"+anuxeveQuery(owner),jsonOf("sharing" to sharing,"revision" to revision,"operationId" to id)){raw->
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveActivityPresence.serializer(),raw).confirmed(owner,owner).also {
                require(it.operationId==id&&it.sharing==sharing&&it.revision==revision+1)
            }
        }

    suspend fun setNativeManualActivity(owner:String,kind:String,revision:Long,id:String):PulseResult<app.pulse.protocol.AnuxeveActivityPresence> =
        patch("/api/anuxeve/activity/"+anuxeveQuery(owner),jsonOf("manualActivity" to kind,"revision" to revision,"operationId" to id)){raw->
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveActivityPresence.serializer(),raw).confirmed(owner,owner).also {
                require(it.operationId==id&&it.sharing==true&&it.eligible==true&&it.revision==revision+1&&
                    it.manualActivityVersion==1&&it.manualActivity==kind.takeUnless{value->value=="none"})
            }
        }

    suspend fun discoveryBoost(owner:String):PulseResult<app.pulse.protocol.DiscoveryBoostReceipt> =
        get("/api/anuxeve/discovery/boost",fresh=true){
            PulseJson.decodeFromString(app.pulse.protocol.DiscoveryBoostReceipt.serializer(),it).confirmed(owner)
        }
    suspend fun setDiscoveryBoost(owner: String, active: Boolean, revision: Long, discoveryRevision: Long?, clientId: String,
        owns: () -> Boolean): PulseResult<app.pulse.protocol.DiscoveryBoostReceipt> =
        patchWhenAllowed("/api/anuxeve/discovery/boost",buildJsonObject {
            put("userId",owner);put("active",active);put("expectedRevision",revision);put("clientId",clientId)
            discoveryRevision?.let { put("expectedDiscoveryRevision",it) }
        }, mayDispatch = owns){
            PulseJson.decodeFromString(app.pulse.protocol.DiscoveryBoostReceipt.serializer(),it).confirmed(owner,clientId)
                .also{r->require(r.revision > revision && (active || !r.active) &&
                    (discoveryRevision == null || r.discoveryRevision == discoveryRevision))}
        }
    suspend fun anuxeveDiscover(owner:String,scope:String,query:String,after:String,inRegion:String?,proofRevision:Long?):PulseResult<app.pulse.protocol.AnuxeveDiscoveryPage> {
        val started = android.os.SystemClock.elapsedRealtime()
        val needle = query.trim()
        val exact = needle.startsWith("@")
        val ranked = proofRevision != null && scope == "global" && needle.isNotEmpty() && !exact
        return get("/api/anuxeve/discovery?scope="+anuxeveQuery(scope)+"&q="+anuxeveQuery(query)+"&after="+anuxeveQuery(after)+
            (inRegion?.let { "&inRegion="+anuxeveQuery(it) } ?: "")+
            (proofRevision?.let { "&expectedDiscoveryRevision=$it&cursorVersion=2" } ?: "") +
            (if (ranked) "&rankPaid=1" else "") +
            (if (exact) "&handleMatch=exact-v1" else ""), fresh = true) {
            PulseJson.decodeFromString(app.pulse.protocol.AnuxeveDiscoveryPage.serializer(),it).let { r->
                val proof=r.proof
                require(proofRevision==null||proof!=null)
                if(proof!=null)require(proof.version==1&&proof.query==query&&proof.after==after&&
                    proof.revision>=0&&(proofRevision==null||proof.revision==proofRevision))
                if (exact) {
                    val requestedHandle = needle.drop(1).lowercase(java.util.Locale.ROOT)
                    require(proof?.handleMatch == "exact-v1" && after.isEmpty() &&
                        r.nextCursor == null && r.people.size <= 1 && r.spotlights.isEmpty() &&
                        r.people.all { it.username == requestedHandle })
                }
                val ids=r.people.map{p->p.id}
                val cursorVersion = proof?.cursorVersion ?: 1
                val opaque = Regex("d2[.][A-Za-z0-9_-]{8,390}[.][a-f0-9]{64}")
                val next = r.nextCursor
                val validContinuation = when (cursorVersion) {
                    1 -> !after.startsWith("d2.") && ids.all { it > after } &&
                        (next == null || (ids.size == 30 && next == ids.last()))
                    2 -> (after.isEmpty() || opaque.matches(after)) &&
                        (next == null || (ids.size == 30 && next != after && opaque.matches(next)))
                    else -> false
                }
                val featured=r.spotlights.map{p->p.id}
                require(featured.size<=6 && featured.distinct().size==featured.size &&
                    featured.all{p->p.isNotBlank() && p!=owner} &&
                    (featured.isEmpty() || (scope=="global" && after.isEmpty() && query.isBlank() && inRegion==null)))
                val ranks = proof?.relevanceRanks
                val validOrder = if (ranks == null) ids == ids.sorted() else {
                    ranked && cursorVersion == 2 && ranks.size == ids.size && ranks.all { it in 0..3 } &&
                        (1 until ids.size).all { i ->
                            ranks[i - 1] < ranks[i] || (ranks[i - 1] == ranks[i] && ids[i - 1] < ids[i])
                        }
                }
                require(r.ownerId==owner && r.scope==scope && r.regionQuery==inRegion && ids.size<=30 && ids.distinct().size==ids.size &&
                    ids.all{ id->id.isNotBlank() && id!=owner} && validOrder && validContinuation)
                val durations = r.spotlightDisplayForMs
                if (durations != null) {
                    require(durations.keys == featured.toSet() && durations.values.all { n -> n in 1L..20_000L })
                }
                val pageMs = proof?.displayForMs ?: 20_000L
                require(pageMs in 1L..20_000L)
                r.copy(spotlightDeadlinesElapsedMs = durations.orEmpty().mapValues { (_, ms) -> started + minOf(ms, pageMs) },
                    pageDeadlineElapsedMs = started + pageMs)
            }
        }
    }

    private fun safetyReceipt(text: String, owner: String, peer: String, desired: Boolean? = null): SafetyStateDto {
        val raw = PulseJson.parseToJsonElement(text) as? JsonObject
            ?: throw kotlinx.serialization.SerializationException("Comparison receipt is missing")
        val state = PulseJson.decodeFromString(SafetyStateDto.serializer(), text)
        if (raw["ok"] != JsonPrimitive(true) || raw["safetyReceiptVersion"] != JsonPrimitive(1) ||
            raw["ownerId"] != JsonPrimitive(owner) || raw["peerId"] != JsonPrimitive(peer) ||
            raw["verified"] != JsonPrimitive(state.verified) || (desired != null && state.verified != desired) ||
            !Regex("[0-9]{5}( [0-9]{5}){11}").matches(state.safetyNumber) ||
            (if (state.verified) runCatching { java.time.Instant.parse(state.verifiedAt) }.isFailure else raw["verifiedAt"] != JsonNull))
            throw kotlinx.serialization.SerializationException("Account comparison state was not confirmed")
        return state
    }

    /** GET /api/users/{id}/safety?userId= → 12×5 digits + this viewer's verify stamp. */
    suspend fun safetyState(peerId: String, viewerId: String): PulseResult<SafetyStateDto> =
        get(
            "/api/users/" + java.net.URLEncoder.encode(peerId, "UTF-8") + "/safety?userId=" +
                java.net.URLEncoder.encode(viewerId, "UTF-8"),
        ) {
            safetyReceipt(it, viewerId, peerId)
        }

    /** POST /api/users/{id}/safety { userId } → upsert verification. */
    suspend fun safetyVerify(peerId: String, viewerId: String): PulseResult<VerifyAckDto> =
        post(
            "/api/users/" + java.net.URLEncoder.encode(peerId, "UTF-8") + "/safety",
            jsonOf("userId" to viewerId),
        ) { safetyReceipt(it, viewerId, peerId, true); PulseJson.decodeFromString(VerifyAckDto.serializer(), it) }

    /** DELETE /api/users/{id}/safety?userId= → reset verification (idempotent). */
    suspend fun safetyUnverify(peerId: String, viewerId: String): PulseResult<VerifyAckDto> =
        deleteWithQuery(
            "/api/users/" + java.net.URLEncoder.encode(peerId, "UTF-8") + "/safety",
            viewerId,
        ) { safetyReceipt(it, viewerId, peerId, false); PulseJson.decodeFromString(VerifyAckDto.serializer(), it) }

    /** GET /api/users/{id}/block?userId= → pair state (drives Block/Unblock label). */
    private fun blockReceipt(text: String, actor: String, target: String, desired: Boolean? = null, clientId: String? = null, intentAt: String? = null): BlockStateDto {
        val raw = PulseJson.parseToJsonElement(text) as? JsonObject
            ?: throw kotlinx.serialization.SerializationException("Block receipt is missing")
        val state = PulseJson.decodeFromString(BlockStateDto.serializer(), text)
        if (raw["ok"] != JsonPrimitive(true) || raw["blockReceiptVersion"] != JsonPrimitive(1) ||
            raw["actorId"] != JsonPrimitive(actor) || raw["targetId"] != JsonPrimitive(target) ||
            raw["blocked"] != JsonPrimitive(state.blocked) || (desired != null && state.blocked != desired && !(state.stale == true && clientId != null)))
            throw kotlinx.serialization.SerializationException("The requested block state was not confirmed")
        if (state.intentAt != null && runCatching { java.time.Instant.parse(state.intentAt) }.isFailure)
            throw kotlinx.serialization.SerializationException("The block intent watermark was not a timestamp")
        if (clientId != null && (runCatching { java.time.Instant.parse(state.intentAt ?: "") ==
                java.time.Instant.parse(intentAt ?: "") }.getOrDefault(false) == false ||
                (raw.containsKey("clientId") && raw["clientId"] != JsonPrimitive(clientId)))) {
            throw kotlinx.serialization.SerializationException("The block response did not confirm this intent.")
        }
        return state
    }
    suspend fun blockState(targetId: String, actorId: String): PulseResult<BlockStateDto> =
        get(
            "/api/users/" + java.net.URLEncoder.encode(targetId, "UTF-8") + "/block?userId=" +
                java.net.URLEncoder.encode(actorId, "UTF-8"),
            fresh = true,
        ) {
            blockReceipt(it, actorId, targetId)
        }

    /** POST /api/users/{id}/block { userId, clientId?, intentAt? } - idempotent
     * (actor in the BODY). Section 8 item 6: a durable offline intent carries
     * its retry identity + original client clock; the server orders opposite
     * writes by intentAt and answers with stale/replayed. */
    suspend fun blockUser(targetId: String, actorId: String, clientId: String? = null, intentAt: String? = null): PulseResult<BlockStateDto> =
        post(
            "/api/users/" + java.net.URLEncoder.encode(targetId, "UTF-8") + "/block",
            buildJsonObject {
                put("userId", actorId)
                if (clientId != null) put("clientId", clientId)
                if (intentAt != null) put("intentAt", intentAt)
            },
        ) { blockReceipt(it, actorId, targetId, true, clientId, intentAt) }

    /** DELETE /api/users/{id}/block?userId= - idempotent unblock (POST /unblock does NOT exist).
     * Section 8 item 6: a durable offline intent carries clientId + intentAt in the BODY. */
    suspend fun unblockUser(targetId: String, actorId: String, clientId: String? = null, intentAt: String? = null): PulseResult<BlockStateDto> =
        deleteWithJson(
            "/api/users/" + java.net.URLEncoder.encode(targetId, "UTF-8") + "/block?userId=" +
                java.net.URLEncoder.encode(actorId, "UTF-8"),
            buildJsonObject {
                if (clientId != null) put("clientId", clientId)
                if (intentAt != null) put("intentAt", intentAt)
            },
        ) { blockReceipt(it, actorId, targetId, false, clientId, intentAt) }

    suspend fun unblockReviewed(targetId: String, actorId: String, blockedAt: String): PulseResult<BlockStateDto> =
        post("/api/users/" + anuxeveQuery(targetId) + "/block-review", buildJsonObject {
            put("userId", actorId)
            put("blockedAt", blockedAt)
        }) {
            val confirmation = PulseJson.parseToJsonElement(it) as? JsonObject
            require(confirmation?.get("reviewedBlockedAt") == JsonPrimitive(blockedAt)) { "The reviewed block was not confirmed." }
            blockReceipt(it, actorId, targetId, false)
        }

    /** GET /api/users/{id}/blocks?userId= - self-service list (403 otherwise). */
    suspend fun blockedAccounts(ownerId: String, cursor: String? = null): PulseResult<BlockedPageDto> =
        get(
            "/api/users/" + anuxeveQuery(ownerId) + "/blocks?userId=" + anuxeveQuery(ownerId) +
                "&limit=50" + (cursor?.let { "&cursor=" + anuxeveQuery(it) } ?: ""),
        ) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Blocked accounts envelope is missing")
            val page = PulseJson.decodeFromString(BlockedPageDto.serializer(), it)
            if (raw["blockListVersion"] != JsonPrimitive(1) || raw["userId"] != JsonPrimitive(ownerId) ||
                raw["blocks"] !is JsonArray || page.blocks.any { row -> row.id.isBlank() || row.id == ownerId ||
                    runCatching { java.time.Instant.parse(row.blockedAt) }.isFailure } ||
                page.blocks.map { row -> row.id }.distinct().size != page.blocks.size || page.blocks.size > 50)
                throw kotlinx.serialization.SerializationException("Blocked accounts were not confirmed for this owner")
            val tail = page.blocks.lastOrNull()?.let { "${it.blockedAt}|${it.id}" }
            val firstLegacy = cursor == null && raw["pageCursor"] == null
            require(firstLegacy || raw["pageCursor"] == JsonPrimitive(cursor.orEmpty())) { "This block page was not confirmed." }
            require(page.hasMore == (page.nextCursor != null) && (page.nextCursor == null ||
                page.nextCursor == tail && page.blocks.size == 50 && page.nextCursor != cursor)) { "Invalid block continuation." }
            page
        }

    /** GET /api/users?limit=&after= - Section 8 item 5: the contact directory
     * pages by keyset cursor (name,id); hasMore + nextCursor drive the loop. */
    suspend fun directoryPage(limit: Int = 200, after: String? = null, viewer: String? = null): PulseResult<UsersPageDto> =
        get("/api/users?limit=" + limit.coerceIn(1, 500) + (after?.let { "&after=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: ""),
            fresh = viewer != null) {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject ?: error("Contact directory page is missing.")
            require(root["users"] is JsonArray) { "Contact directory page is missing." }
            validateDirectoryScope(root, viewer, "", after.orEmpty(), limit.coerceIn(1, 500))
            require(root["hasMore"]?.toString() in listOf("true", "false")) { "Contact directory paging was not confirmed." }
            PulseJson.decodeFromString(UsersPageDto.serializer(), it).also { page ->
                require(page.users.all { row -> row.id.isNotBlank() }) { "Invalid directory page." }
                require((page.nextCursor != null) == page.hasMore) { "Directory cursor must match hasMore." }
            }
        }

    /** POST /api/users/{id}/report { userId, reason, details?, clientId? } → 201/200.
     * Section 8 item 7: an offline report journals its clientId; a lost-ACK
     * replay with the SAME identity returns the SAME stored receipt. */
    suspend fun reportUser(targetId: String, reporterId: String, reason: String, details: String?, clientId: String? = null): PulseResult<ReportAckDto> =
        post(
            "/api/users/" + java.net.URLEncoder.encode(targetId, "UTF-8") + "/report",
            buildJsonObject {
                put("userId", reporterId)
                put("reason", reason)
                if (details != null) put("details", details)
                if (clientId != null) put("clientId", clientId)
            },
        ) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Report receipt is missing")
            val receipt = PulseJson.decodeFromString(ReportAckDto.serializer(), it)
            if (raw["ok"] != JsonPrimitive(true) || raw["reported"] != JsonPrimitive(true) ||
                raw["reportReceiptVersion"] != JsonPrimitive(1) || raw["reporterId"] != JsonPrimitive(reporterId) ||
                raw["reportedId"] != JsonPrimitive(targetId) || raw["reason"] != JsonPrimitive(reason) ||
                raw["details"] != JsonPrimitive(details.orEmpty()) || raw["updated"] != JsonPrimitive(receipt.updated) ||
                (raw.containsKey("clientId") && (clientId == null || raw["clientId"] != JsonPrimitive(clientId))) ||
                (clientId != null && (receipt.replayed == null || receipt.reportId.isNullOrBlank() || (receipt.evidenceRev ?: -1) < 0)) ||
                runCatching { java.time.Instant.parse(raw["reportedAt"]?.jsonPrimitive?.content) }.isFailure)
                throw kotlinx.serialization.SerializationException("The report was not confirmed for this account and content")
            receipt
        }

    /** GET /api/users/{id}/report?userId= - the reporter's OWN prior reasons (hint). */
    suspend fun reportReasons(targetId: String, reporterId: String): PulseResult<ReportReasonsPageDto> =
        get(
            "/api/users/" + java.net.URLEncoder.encode(targetId, "UTF-8") + "/report?userId=" +
                java.net.URLEncoder.encode(reporterId, "UTF-8"),
            fresh = true,
        ) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Report history is missing")
            val page = PulseJson.decodeFromString(ReportReasonsPageDto.serializer(), it)
            if (raw["reportHistoryVersion"] != JsonPrimitive(1) || raw["reporterId"] != JsonPrimitive(reporterId) ||
                raw["reportedId"] != JsonPrimitive(targetId) || raw["reasons"] !is JsonArray ||
                page.reasons.map { row -> row.reason }.distinct().size != page.reasons.size ||
                page.reasons.any { row -> row.reason !in setOf("spam", "harassment", "impersonation", "inappropriate", "scam", "other") ||
                    runCatching { java.time.Instant.parse(row.at) }.isFailure })
                throw kotlinx.serialization.SerializationException("Report history was not confirmed for this account")
            page
        }

    /** GET /api/invite/[code]?userId= → public preview (404 unknown code). */
    suspend fun invitePreview(code: String, userId: String?): PulseResult<InvitePreviewDto> =
        get(
            "/api/invite/" + java.net.URLEncoder.encode(code, "UTF-8") +
                (userId?.let { "?userId=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: ""),
            fresh = true,
        ) {
            val preview = PulseJson.decodeFromString(InviteEnvelopeDto.serializer(), it).invite
                ?: throw kotlinx.serialization.SerializationException("The invite could not be confirmed.")
            if (preview.conversationId.startsWith("g_")) {
                check(preview.inviteVersion == 1 && preview.ownerId == userId && preview.code == code &&
                    preview.isGroup && preview.memberCount in 1..250 &&
                    preview.expiresAt?.let { date -> runCatching { java.time.Instant.parse(date) }.isSuccess } == true) {
                    "The reviewed invite did not match this account."
                }
            }
            preview
        }

    /** POST /api/invite/[code]/join, with the exact group reviewed on this screen. */
    suspend fun inviteJoin(code: String, userId: String, expectedRoom: String? = null): PulseResult<InviteJoinResultDto> =
        post(
            "/api/invite/" + java.net.URLEncoder.encode(code, "UTF-8") + "/join",
            buildJsonObject {
                put("userId", userId)
                if (expectedRoom?.startsWith("g_") == true) put("expectedRoomId", expectedRoom)
            },
        ) {
            val outcome = PulseJson.decodeFromString(InviteJoinResultDto.serializer(), it)
            if (expectedRoom != null) check(outcome.conversationId == expectedRoom) { "The joined chat did not match the preview." }
            if (outcome.conversationId.startsWith("g_"))
                check(outcome.inviteVersion == 1 && outcome.ownerId == userId && outcome.code == code) {
                    "The membership receipt did not match this invite and account."
                }
            outcome
        }

    /** GET /api/channels?userId=[&mine=1] - directory with viewer-aware flags. */
    suspend fun channels(userId: String, mineOnly: Boolean, cursor: String? = null): PulseResult<ChannelsPageDto> =
        get("/api/channels?userId=" + anuxeveQuery(userId) +
            (if (mineOnly) "&mine=1" else "") + feedCursorQuery(cursor), fresh = true) { raw ->
            val page = PulseJson.decodeFromString(ChannelsPageDto.serializer(), raw)
            if (page.channelVersion != null) {
                val next = page.nextCursor
                require(page.channelVersion == 1 && page.userId == userId && page.mineOnly == mineOnly &&
                    page.hasMore != null && page.hasMore == (next != null) &&
                    (next == null || next.isNotBlank() && next.length <= 2048 && next != cursor) &&
                    page.channels.size <= 40 && page.channels.all { row ->
                        row.id.startsWith("g_") && (row.revision ?: -1L) >= 0 && row.memberCount > 0 &&
                            (!mineOnly || row.isSubscribed) && (row.isSubscribed || !row.unread && row.photo == null && row.preview == null)
                    }) { "Channel page was not confirmed." }
            } else require(cursor == null) { "Channel continuation was not confirmed." }
            require(page.channels.all { it.id.isNotBlank() } && page.channels.distinctBy { it.id }.size == page.channels.size)
            page
        }

    /** POST /api/channels { userId, name, description?, photo? } → 201 { channel }. */
    suspend fun createChannel(userId: String, name: String, description: String?, photo: String?, clientId: String? = null): PulseResult<ChannelCreatedDto> =
        post(
            if (clientId == null) "/api/channels" else "/api/channels/create-v2",
            buildJsonObject {
                put("userId", userId)
                if (clientId != null) put("clientId", clientId)
                put("name", name)
                if (!description.isNullOrBlank()) put("description", description)
                if (!photo.isNullOrBlank()) put("photo", photo)
            },
        ) { raw ->
            val result = PulseJson.decodeFromString(ChannelCreatedDto.serializer(), raw)
            if (clientId != null) {
                val root = requireNotNull(PulseJson.parseToJsonElement(raw) as? JsonObject)
                val native = root["channelVersion"] != null
                if (native) require(root["channelVersion"] == JsonPrimitive(1) && root["userId"] == JsonPrimitive(userId))
                require(root["clientId"] == JsonPrimitive(clientId) && root["replayed"] in listOf(JsonPrimitive(true), JsonPrimitive(false))) { "Channel creation receipt was not confirmed" }
                val room = result.conversation
                val channel = result.channel
                require(room != null && channel != null && room.id.isNotBlank() && channel.id == room.id &&
                    (root["channel"] as? JsonObject)?.get("conversationId") == JsonPrimitive(room.id) &&
                    room.isGroup && room.isSelf != true && room.broadcastMode == true && room.members.any { it.id == userId } &&
                    channel.isSubscribed && channel.memberCount > 0) { "Channel creation returned an unrelated room" }
                if (native) {
                    require((channel.revision ?: -1L) >= 0)
                    if (root["replayed"] == JsonPrimitive(false)) {
                        require(channel.name == name.trim() && channel.description.orEmpty() == description.orEmpty().trim() &&
                            channel.photo.orEmpty() == photo.orEmpty().trim()) { "Channel creation did not confirm the submitted details." }
                    }
                }
            }
            result
        }

    /** POST /api/channels/[id]/subscribe { userId } → { already, memberCount }. */
    suspend fun subscribeChannel(channelId: String, userId: String, expected: Long? = null): PulseResult<SubscribeAckDto> =
        post(
            "/api/channels/" + java.net.URLEncoder.encode(channelId, "UTF-8") + "/subscribe",
            buildJsonObject { put("userId", userId); expected?.let { put("expectedRevision", it) } },
        ) {
            val body = PulseJson.parseToJsonElement(it) as? JsonObject
            if (body != null) requireChannelMembership(body, userId, channelId, true, expected)
            val result = PulseJson.decodeFromString(SubscribeAckDto.serializer(), it)
            if (body == null || body["already"] != JsonPrimitive(result.already) ||
                body["memberCount"] != JsonPrimitive(result.memberCount) || result.memberCount < 1) {
                throw kotlinx.serialization.SerializationException("Channel membership was not confirmed")
            }
            result
        }

    /** DELETE /api/channels/[id]/subscribe { userId } → last-admin leave is a 403. */
    suspend fun unsubscribeChannel(channelId: String, userId: String, expected: Long? = null): PulseResult<UnsubscribeAckDto> =
        deleteWithJson(
            "/api/channels/" + java.net.URLEncoder.encode(channelId, "UTF-8") + "/subscribe",
            buildJsonObject { put("userId", userId); expected?.let { put("expectedRevision", it) } },
        ) {
            val body = PulseJson.parseToJsonElement(it) as? JsonObject
            if (body != null) requireChannelMembership(body, userId, channelId, false, expected)
            val result = PulseJson.decodeFromString(UnsubscribeAckDto.serializer(), it)
            if (body == null || body["ok"] != JsonPrimitive(true) ||
                body["memberCount"] != JsonPrimitive(result.memberCount) || result.memberCount < 0) {
                throw kotlinx.serialization.SerializationException("Leaving the channel was not confirmed")
            }
            result
        }

    private fun requireChannelMembership(root: JsonObject, owner: String, id: String, active: Boolean, expected: Long?) {
        if (root["channelVersion"] == null && expected == null) return // original directory contract
        val previous = (root["previousRevision"] as? JsonPrimitive)?.content?.toLongOrNull()
        val revision = (root["revision"] as? JsonPrimitive)?.content?.toLongOrNull()
        require(root["channelVersion"] == JsonPrimitive(1) && root["userId"] == JsonPrimitive(owner) &&
            root["channelId"] == JsonPrimitive(id) && root["isSubscribed"] == JsonPrimitive(active) &&
            previous != null && revision != null && previous >= 0 && revision >= previous && revision - previous <= 1 &&
            (expected == null || previous == expected || previous > expected && previous - expected == 1L && previous == revision)) {
            "Channel membership was not confirmed for the reviewed account and room."
        }
    }

    private val nativeFolderId = Regex("fd_[0-9a-f]{32}")

    /** POST /api/folders { userId, name, emoji?, clientId? } → 201 { folder }.
     * Section 8 item 8: with a durable clientId a lost-ACK retry replays the
     * SAME folder (replayed=true, 200) instead of duplicating the rail. */
    suspend fun createFolder(userId: String, name: String, emoji: String, clientId: String? = null): PulseResult<FolderDto> =
        post(
            "/api/folders",
            buildJsonObject {
                put("userId", userId)
                put("name", name)
                if (emoji.isNotBlank()) put("emoji", emoji)
                if (clientId != null) put("clientId", clientId)
            },
        ) {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject
            val folder = folderOf(it, userId).also { row ->
                val native = nativeFolderId.matches(row.id)
                if (native) require(clientId != null && root?.get("clientId") == JsonPrimitive(clientId))
                if (!native || root?.get("replayed") != JsonPrimitive(true)) {
                    require(row.name == name.trim() && row.emoji == app.pulse.protocol.folderIconId(emoji)) { "Folder creation was not confirmed." }
                }
            }
            if (clientId != null) {
                require(root?.get("replayed") in listOf(JsonPrimitive(true), JsonPrimitive(false))) { "Folder creation receipt was not confirmed; keep the same retry identity." }
                val folderRev = (root?.get("rev") as? JsonPrimitive)?.content?.toIntOrNull() ?: folder.rev
                require(folderRev >= 0) { "Folder revision was not confirmed." }
            }
            folder
        }

    /** PATCH /api/folders/[id] { name?, emoji?, position? } → { folder }. */
    suspend fun patchFolder(folderId: String, name: String?, emoji: String?, position: Int?, userId: String,
        expected: Int? = null, listRevision: Int? = null): PulseResult<FolderDto> =
        patch(
            "/api/folders/" + java.net.URLEncoder.encode(folderId, "UTF-8"),
            buildJsonObject {
                expected?.let { put("expectedRevision", it); put("userId", userId) }
                if (position != null && listRevision != null) put("expectedListRevision", listRevision)
                if (name != null) put("name", name)
                if (emoji != null) put("emoji", emoji)
                if (position != null) put("position", position)
            },
        ) {
            folderOf(it, userId, folderId).also { folder ->
                if (nativeFolderId.matches(folderId)) {
                    val proof = requireFolderScope(it, userId)
                    require(expected != null && proof["previousRevision"] == JsonPrimitive(expected) &&
                        folder.rev in expected..(expected + 1) &&
                        (position == null || listRevision != null && proof["previousListRevision"] == JsonPrimitive(listRevision)))
                }
                require((name == null || folder.name == name.trim()) &&
                    (emoji == null || folder.emoji == app.pulse.protocol.folderIconId(emoji)) &&
                    (position == null || folder.position == position)) { "Folder changes were not confirmed." }
            }
        }

    /** DELETE /api/folders/[id] → { ok } - membership rows cascade, chats stay. */
    suspend fun deleteFolder(folderId: String, userId: String, expected: Int? = null): PulseResult<OkDto> =
        deleteWithQuery("/api/folders/" + anuxeveQuery(folderId) +
            (expected?.let { "?expectedRevision=$it" } ?: ""), userId) {
            val root = requireFolderScope(it, userId)
            require((root["folderId"] as? kotlinx.serialization.json.JsonPrimitive)?.content == folderId &&
                root["deleted"]?.toString() == "true" && root["ok"]?.toString() == "true" &&
                (!nativeFolderId.matches(folderId) || expected != null && root["previousRevision"] == JsonPrimitive(expected))) {
                "Folder deletion was not confirmed."
            }
            OkDto(ok = true)
        }

    /** PUT /api/folders/[id]/conversations { conversationIds[] } - FULL ordered replace. */
    suspend fun setFolderConversations(folderId: String, conversationIds: List<String>, userId: String,
        expected: Int? = null, previous: List<String>? = null): PulseResult<OkDto> =
        put(
            "/api/folders/" + java.net.URLEncoder.encode(folderId, "UTF-8") + "/conversations",
            buildJsonObject {
                if (expected != null && previous != null) {
                    put("expectedRevision", expected)
                    put("expectedConversationIds", JsonArray(previous.map { JsonPrimitive(it) }))
                    put("userId", userId)
                }
                put(
                    "conversationIds",
                    kotlinx.serialization.json.JsonArray(conversationIds.map { kotlinx.serialization.json.JsonPrimitive(it) }),
                )
            },
        ) {
            val folder = folderOf(it, userId, folderId)
            if (nativeFolderId.matches(folderId)) {
                require(expected != null && requireFolderScope(it, userId)["previousRevision"] == JsonPrimitive(expected) &&
                    folder.rev in expected..(expected + 1))
            }
            require(conversationIds.all { id -> id.isNotBlank() } &&
                folder.conversationIds == conversationIds.map { id -> id.trim() }.distinct()) { "Folder chats were not confirmed." }
            OkDto(ok = true)
        }

    private fun requireFolderScope(text: String, userId: String): kotlinx.serialization.json.JsonObject {
        val root = PulseJson.parseToJsonElement(text) as? kotlinx.serialization.json.JsonObject
            ?: error("Folder response is missing.")
        val owner = root["userId"] as? kotlinx.serialization.json.JsonPrimitive
        require(userId.isNotBlank() && root["folderVersion"]?.toString() == "1" && owner?.isString == true && owner.content == userId) {
            "Folder ownership was not confirmed."
        }
        return root
    }

    private fun requireFolderRow(folder: FolderDto) {
        require(folder.id.isNotBlank() && folder.name.isNotBlank() && folder.emoji.isNotBlank() &&
            (folder.position ?: -1) >= 0 && folder.conversationIds.all { it.isNotBlank() } &&
            folder.conversationIds.distinct().size == folder.conversationIds.size) { "Invalid folder snapshot." }
    }

    private fun folderOf(text: String, userId: String, folderId: String? = null): FolderDto {
        val root = requireFolderScope(text, userId)
        val row = root["folder"] as? kotlinx.serialization.json.JsonObject ?: error("Folder was not confirmed.")
        require(row["conversationIds"] is kotlinx.serialization.json.JsonArray) { "Folder membership was not confirmed." }
        return PulseJson.decodeFromString(FolderDto.serializer(), row.toString()).also { folder ->
            requireFolderRow(folder)
            require(folderId == null || folder.id == folderId) { "Wrong folder returned." }
        }
    }

    // Wave 7 - collaboration & hub (red packets / whiteboard / kanban / events / reminders / games / tournaments / leaderboard / hub economy)

    private fun redPacketStubOf(json: String): RedPacketStubDto =
        PulseJson.decodeFromString(
            RedPacketStubDto.serializer(),
            PulseJson.parseToJsonElement(json).unwrapOrRoot("packet").toString(),
        )

    private fun cardOf(json: String, userId: String, room: String? = null): KanbanCardDto {
        val receipt = PulseJson.decodeFromString(app.pulse.protocol.KanbanCardReceiptDto.serializer(), json)
        require(receipt.boardReceiptVersion == 1 && receipt.userId == userId && receipt.conversationId.isNotBlank() &&
            (room == null || receipt.conversationId == room)) { "Board action owner was not confirmed." }
        return receipt.card.also { requireBoardCard(it, receipt.conversationId) }
    }

    private fun requireBoardCard(card: KanbanCardDto, room: String) {
        require(card.id.isNotBlank() && card.conversationId == room && card.title.isNotBlank() && card.title.codePointCount(0, card.title.length) <= 120 &&
            card.column in listOf("todo", "doing", "done") && card.position in 0..2_147_483_647L &&
            (!nativeKanbanCardId.matches(card.id) || card.cardRevision?.let { it > 0 } == true)) { "Board card was not confirmed." }
        java.time.Instant.parse(requireNotNull(card.createdAt))
        java.time.Instant.parse(requireNotNull(card.updatedAt))
    }

    private fun eventOf(json: String): GroupEventDto =
        PulseJson.decodeFromString(
            GroupEventDto.serializer(),
            PulseJson.parseToJsonElement(json).unwrapOrRoot("event").toString(),
        )

    private fun taskOf(json: String, userId: String): HubTaskDto =
        PulseJson.decodeFromString(HubTaskDto.serializer(), PulseJson.parseToJsonElement(json).unwrapOrRoot("task").toString())
            .also { requireHubTask(it, userId) }

    private fun requireHubTask(task: HubTaskDto, userId: String) {
        require(task.ownerId == userId && task.id.isNotBlank() && task.title.isNotBlank() && task.title.length <= 120 &&
            task.status in listOf("todo", "doing", "done") &&
            (!task.id.startsWith("ptk_") || (task.revision ?: 0L) > 0)) { "Personal task was not confirmed." }
        java.time.Instant.parse(requireNotNull(task.createdAt)); java.time.Instant.parse(requireNotNull(task.updatedAt))
    }

    private fun requireMarketListing(listing: MarketListingDto, owner: String) {
        require(listing.id.isNotBlank() && listing.title.isNotBlank() && listing.title.length <= 80 &&
            listing.price in 1..100_000 && listing.asset == "PC" && listing.seller.id.isNotBlank() &&
            listing.mine == (listing.seller.id == owner)) { "Market listing could not be verified." }
        java.time.Instant.parse(listing.createdAt)
        val buyer = listing.buyer // local capture permits safe cross-module null checking
        require(if (listing.status == "open") buyer == null else listing.status == "sold" &&
            listing.mine && (buyer == null || (buyer.id.isNotBlank() && buyer.id != listing.seller.id))) {
            "Market listing state could not be verified."
        }
    }

    private fun requireGameRead(json: String, owner: String, expectedRoom: String? = null): String {
        val fields = PulseJson.parseToJsonElement(json) as? JsonObject
        val roomField = fields?.get("conversationId") as? JsonPrimitive
        val ownerField = fields?.get("userId") as? JsonPrimitive
        val room = roomField?.content
        require(fields?.get("gameReadVersion")?.toString() == "1" && ownerField?.isString == true &&
            ownerField.content == owner && roomField?.isString == true && !room.isNullOrBlank() &&
            (expectedRoom == null || room == expectedRoom)) { "Private game state could not be verified. Update the gateway before retrying." }
        return requireNotNull(room)
    }

    private fun matchOf(json: String, id: String): GameDetailDto {
        val fields = (PulseJson.parseToJsonElement(json) as? JsonObject)?.get("match") as? JsonObject
        val result = PulseJson.decodeFromString(GameDetailDto.serializer(), json)
        val match = result.match
        if (fields == null || !fields.keys.containsAll(listOf("board", "turn", "status", "moveCount", "playerXId")) ||
            match.id != id || (id.startsWith("gm_") && (match.revision ?: 0L) <= 0) ||
            match.playerXId.isBlank() || match.board.length != 9 || match.board.any { it !in "XO " } ||
            match.moveCount != match.board.count { it != ' ' } || match.turn !in listOf("X", "O") ||
            match.status !in listOf("active", "x_won", "o_won", "draw", "abandoned")) {
            throw kotlinx.serialization.SerializationException("Invalid game state; refresh before playing")
        }
        return result
    }

    private fun tournamentOf(json: String): TournamentSummaryDto =
        PulseJson.decodeFromString(
            TournamentSummaryDto.serializer(),
            PulseJson.parseToJsonElement(json).unwrapOrRoot("tournament").toString(),
        )

    /** POST /api/redpackets { userId, conversationId, total, count, note? } → { message, packet }. */
    suspend fun createRedPacket(
        userId: String,
        conversationId: String,
        total: Long,
        count: Int,
        note: String?,
        clientId: String? = null,
    ): PulseResult<RedPacketCreateResultDto> =
        post(
            "/api/redpackets",
            buildJsonObject {
                put("userId", userId)
                put("conversationId", conversationId)
                put("total", total)
                put("count", count)
                if (!note.isNullOrBlank()) put("note", note)
                // Section 10 item 13: journaled packet identity - a retry can
                // never double-debit the wallet.
                if (clientId != null) put("clientId", clientId)
            },
        ) { PulseJson.decodeFromString(RedPacketCreateResultDto.serializer(), it) }

    /** GET /api/redpackets/{id}?userId= - lazy refund settles on first read after expiry. */
    suspend fun redPacket(packetId: String, userId: String): PulseResult<RedPacketDetailDto> =
        get("/api/redpackets/" + java.net.URLEncoder.encode(packetId, "UTF-8") + "?userId=" + java.net.URLEncoder.encode(userId, "UTF-8")) {
            PulseJson.decodeFromString(RedPacketDetailDto.serializer(), it)
        }

    /** POST /api/redpackets/{id}/grab { userId } - atomic; 409 copy verbatim from the server. */
    suspend fun grabRedPacket(packetId: String, userId: String): PulseResult<RedPacketGrabResultDto> =
        post("/api/redpackets/" + java.net.URLEncoder.encode(packetId, "UTF-8") + "/grab", jsonOf("userId" to userId)) {
            val result = PulseJson.decodeFromString(RedPacketGrabResultDto.serializer(), it)
            if (result.amount !in 1L..2_147_483_647L || result.count <= 0 || result.grabbed !in 1..result.count) {
                throw kotlinx.serialization.SerializationException("Red packet payout was not confirmed. Refresh before retrying")
            }
            result
        }

    private val nativeStrokeID = Regex("ws_[0-9a-f]{32}")
    private val boardInk = Regex("#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?")
    private fun requireBoardProof(raw: String, room: String, owner: String): JsonObject {
        val envelope = PulseJson.parseToJsonElement(raw).jsonObject
        check(envelope["boardReceiptVersion"] == JsonPrimitive(1) && envelope["ownerId"] == JsonPrimitive(owner) &&
            envelope["conversationId"] == JsonPrimitive(room)) { "The signed board receipt did not match." }
        return envelope
    }

    suspend fun whiteboardSnapshot(conversationId: String, owner: String, previous: WhiteboardPageDto? = null): PulseResult<WhiteboardPageDto> {
        var cursor: String? = null
        var first: WhiteboardPageDto? = null
        val seen = mutableSetOf<String>()
        val rows = mutableListOf<WhiteboardStrokeDto>()
        val ids = mutableSetOf<String>()
        repeat(82) {
            val result = whiteboardPage(conversationId, owner, 50, cursor, if (cursor == null) previous?.boardVersion else null)
            if (result !is PulseResult.Success) return result
            val page = result.value
            if (page.unchanged) {
                if (cursor != null || previous?.boardVersion == null || page.boardVersion != previous.boardVersion ||
                    page.resetAt != previous.resetAt || page.strokes.isNotEmpty() || page.hasMore) {
                    return PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "Invalid unchanged board receipt.")
                }
                return PulseResult.Success(previous.copy(canDraw = page.canDraw, canClear = page.canClear))
            }
            if (first == null) first = page
            val initial = requireNotNull(first)
            if (page.operationsVersion != 1 || !page.complete || page.resetAt != initial.resetAt ||
                page.boardVersion != initial.boardVersion || page.canDraw != initial.canDraw || page.canClear != initial.canClear ||
                page.strokes.size > 50 || page.strokes.any { !ids.add(it.id) } || rows.size + page.strokes.size > 4100) {
                return PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "The whiteboard changed before all of it could be confirmed.")
            }
            rows.addAll(page.strokes)
            if (!page.hasMore) return PulseResult.Success(initial.copy(strokes = rows, hasMore = false, nextCursor = null))
            val edge = page.nextCursor
            if (edge.isNullOrBlank() || !seen.add(edge)) {
                return PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "Invalid whiteboard continuation.")
            }
            cursor = edge
        }
        return PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "The whiteboard exceeds the supported snapshot size.")
    }

    /** GET /api/conversations/{id}/whiteboard?requesterId=&since= (since = epoch ms | null = full). */
    suspend fun whiteboard(conversationId: String, requesterId: String, since: Long?): PulseResult<WhiteboardPageDto> {
        val sinceQ = since?.let { "&since=$it" } ?: ""
        return get("/api/conversations/$conversationId/whiteboard?requesterId=" + java.net.URLEncoder.encode(requesterId, "UTF-8") + sinceQ) {
            PulseJson.decodeFromString(WhiteboardPageDto.serializer(), it)
        }
    }

    /** Section 10 item 10: bounded stroke page (limit 1..500) - boards past
     * the 4000-stroke snapshot drain incrementally. */
    suspend fun whiteboardPage(conversationId: String, requesterId: String, limit: Int, cursor: String?, knownVersion: Long? = null): PulseResult<WhiteboardPageDto> {
        var url = "/api/conversations/$conversationId/whiteboard?requesterId=" +
            java.net.URLEncoder.encode(requesterId, "UTF-8") + "&limit=" + limit
        if (cursor != null) url += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        if (knownVersion != null) url += "&knownVersion=$knownVersion"
        return get(url, fresh = true) {
            val page = PulseJson.decodeFromString(WhiteboardPageDto.serializer(), it)
            val root = PulseJson.parseToJsonElement(it).jsonObject
            val boardVersion = page.boardVersion
            val boardReset = page.resetAt
            if (boardVersion != null || page.strokes.any { row -> nativeStrokeID.matches(row.id) }) {
                check(root["ownerId"] == JsonPrimitive(requesterId) && root["conversationId"] == JsonPrimitive(conversationId) &&
                    root["strokes"] is JsonArray && boardVersion != null && boardVersion >= 0 &&
                    boardReset != null && boardReset >= 0 && page.canClear != null && page.canDraw != null &&
                    page.strokes.all { row ->
                        nativeStrokeID.matches(row.id) && row.userId.isNotBlank() && boardInk.matches(row.color) &&
                            row.width in 0.5..40.0 && row.points.size in 2..500 &&
                            row.points.all { point -> point.size == 2 && point.all { value -> value in 0.0..1.0 } } &&
                            (row.clientId == null || row.userId == requesterId)
                    }) { "Invalid signed whiteboard page." }
            }
            if (page.hasMore && page.nextCursor.isNullOrBlank())
                throw kotlinx.serialization.SerializationException("Whiteboard page missing its cursor")
            page
        }
    }

    /** POST /api/conversations/{id}/whiteboard - strokes: 1..40 per call, 2..500 points each, 0..1 coords. */
    suspend fun postWhiteboardStrokes(
        conversationId: String,
        requesterId: String,
        strokes: List<WhiteboardStrokePostDto>,
    ): PulseResult<WhiteboardPostResultDto> =
        post(
            "/api/conversations/$conversationId/whiteboard",
            buildJsonObject {
                put("requesterId", requesterId)
                put("strokes", kotlinx.serialization.json.JsonArray(strokes.map { s ->
                    buildJsonObject {
                        s.clientId?.let { put("clientId", it) }
                        s.baseResetAt?.let { put("baseResetAt", it) }
                        put("color", s.color)
                        put("width", s.width)
                        put("points", kotlinx.serialization.json.JsonArray(s.points.map { pt ->
                            kotlinx.serialization.json.JsonArray(pt.map { kotlinx.serialization.json.JsonPrimitive(it) })
                        }))
                    }
                }))
            },
        ) {
            PulseJson.decodeFromString(WhiteboardPostResultDto.serializer(), it).also { ack ->
                if (ack.clientIds != null || ack.ids.any(nativeStrokeID::matches)) {
                    val proof = requireBoardProof(it, conversationId, requesterId)
                    check(ack.clientIds == strokes.map { s -> s.clientId } && ack.ids.size == strokes.size &&
                        ack.ids.all(nativeStrokeID::matches) && ack.ids.distinct().size == ack.ids.size &&
                        ack.created in 0..strokes.size && ack.retiredClientIds.distinct() == ack.retiredClientIds &&
                        ack.retiredClientIds.all { id -> id in strokes.map { s -> s.clientId } } && proof["resetAt"] == JsonPrimitive(strokes.first().baseResetAt)) {
                        "The confirmed strokes did not match the sent batch."
                    }
                }
            }
        }

    /** POST /api/conversations/{id}/whiteboard {action:'undo'} - deletes only the caller's latest stroke. */
    suspend fun undoWhiteboardStroke(conversationId: String, requesterId: String): PulseResult<WhiteboardUndoResultDto> =
        post("/api/conversations/$conversationId/whiteboard", jsonOf("action" to "undo", "requesterId" to requesterId)) {
            PulseJson.decodeFromString(WhiteboardUndoResultDto.serializer(), it)
        }

    suspend fun undoReviewedWhiteboard(conversationId: String, owner: String, stroke: String, resetAt: Long): PulseResult<WhiteboardUndoResultDto> =
        post("/api/conversations/${anuxeveQuery(conversationId)}/whiteboard", buildJsonObject {
            put("requesterId", owner); put("action", "undo"); put("expectedStrokeId", stroke); put("expectedResetAt", resetAt)
        }) {
            val proof = requireBoardProof(it, conversationId, owner)
            val ack = PulseJson.decodeFromString(WhiteboardUndoResultDto.serializer(), it)
            check(ack.success && ack.removedId == stroke && proof["resetAt"] == JsonPrimitive(resetAt))
            ack
        }

    /** DELETE /api/conversations/{id}/whiteboard?requesterId= - clear all + resetAt watermark. */
    suspend fun clearWhiteboard(conversationId: String, requesterId: String, version: Long? = null, resetAt: Long? = null): PulseResult<WhiteboardClearResultDto> {
        if (gateway().isBlank()) return offlineFailure
        return try {
            val res = http.delete(
                url("/api/conversations/${anuxeveQuery(conversationId)}/whiteboard?requesterId=" + anuxeveQuery(requesterId) +
                    if (version != null && resetAt != null) "&expectedVersion=$version&expectedResetAt=$resetAt" else ""),
            ) { authHeader() }
            val text = res.bodyAsText()
            if (res.status.isSuccess()) {
                val ack = PulseJson.decodeFromString(WhiteboardClearResultDto.serializer(), text)
                if (version != null && resetAt != null) {
                    val proof = requireBoardProof(text, conversationId, requesterId)
                    val confirmedAt = ack.at
                    check(proof["previousVersion"] == JsonPrimitive(version) && proof["previousResetAt"] == JsonPrimitive(resetAt) &&
                        ack.success && ack.reset && confirmedAt != null && confirmedAt > resetAt) { "The cleared board did not match the reviewed version." }
                }
                PulseResult.Success(ack)
            }
            else failureOf(res.status.value, text, res.headers[HttpHeaders.RetryAfter], res.headers[HttpHeaders.Date])
        } catch (e: kotlinx.serialization.SerializationException) {
            PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "bad payload: ${e.message}")
        } catch (e: Exception) {
            if (e is kotlinx.coroutines.CancellationException) throw e
            PulseResult.Failure(PulseResult.Failure.Kind.NETWORK, e.message)
        }
    }

    private val nativeKanbanCardId = Regex("kc_[a-f0-9]{32}")

    private fun verifyKanbanRoster(page: KanbanPageDto) {
        if (page.canEdit != null || page.cards.any { nativeKanbanCardId.matches(it.id) }) {
            check(page.canEdit != null && page.canModerate != null && page.boardRev >= 0 &&
                page.assignees.size <= 250 && page.assignees.distinctBy { it.id }.size == page.assignees.size &&
                page.assignees.all { it.id.isNotBlank() && it.name.isNotBlank() }) { "Invalid task board roster." }
        }
    }

    /** GET /api/conversations/{id}/kanban?userId= → { cards } ordered column → position → createdAt. */
    suspend fun kanbanBoard(conversationId: String, userId: String): PulseResult<KanbanPageDto> =
        get("/api/conversations/${anuxeveQuery(conversationId)}/kanban?userId=" + anuxeveQuery(userId), fresh = true) {
            PulseJson.decodeFromString(KanbanPageDto.serializer(), it).also { page ->
                require(page.boardReceiptVersion == 1 && page.userId == userId && page.conversationId == conversationId &&
                    page.cards.size <= 500 && page.cards.map { card -> card.id }.distinct().size == page.cards.size) { "Complete board was not confirmed." }
                page.cards.forEach { card -> requireBoardCard(card, conversationId) }
                verifyKanbanRoster(page)
            }
        }

    /** Section 10 item 8: bounded board page (limit 1..200) - large boards
     * load incrementally instead of failing at the 500-card snapshot. */
    suspend fun kanbanBoardPage(conversationId: String, userId: String, limit: Int, cursor: String?): PulseResult<KanbanPageDto> {
        var url = "/api/conversations/${anuxeveQuery(conversationId)}/kanban?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") +
            "&limit=" + limit
        if (cursor != null) url += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        return get(url, fresh = true) {
            val page = PulseJson.decodeFromString(KanbanPageDto.serializer(), it)
            require(page.boardReceiptVersion == 1 && page.userId == userId && page.conversationId == conversationId &&
                page.cards.size <= limit && page.cards.map { card -> card.id }.distinct().size == page.cards.size) {
                "Board page was not confirmed."
            }
            page.cards.forEach { requireBoardCard(it, conversationId) }
            verifyKanbanRoster(page)
            if (page.hasMore && (page.nextCursor.isNullOrBlank() || page.nextCursor == cursor))
                throw kotlinx.serialization.SerializationException("Board page missing its cursor")
            page
        }
    }

    /** POST /api/conversations/{id}/kanban { userId, title?, column?, assigneeId?, messageId? }. */
    suspend fun createKanbanCard(
        conversationId: String,
        userId: String,
        title: String?,
        column: String?,
        assigneeId: String?,
        messageId: String?,
        clientId: String? = null,
    ): PulseResult<KanbanCardDto> =
        post(
            "/api/conversations/${anuxeveQuery(conversationId)}/kanban",
            buildJsonObject {
                put("userId", userId)
                if (!title.isNullOrBlank()) put("title", title)
                if (!column.isNullOrBlank()) put("column", column)
                if (!assigneeId.isNullOrBlank()) put("assigneeId", assigneeId)
                if (!messageId.isNullOrBlank()) put("messageId", messageId)
                // Section 10 item 6: journaled card-creation identity.
                if (clientId != null) put("clientId", clientId)
            },
        ) { raw ->
            cardOf(raw, userId, conversationId).also { card ->
                val root = PulseJson.parseToJsonElement(raw).jsonObject
                val native = nativeKanbanCardId.matches(card.id)
                if (native) {
                    require(clientId != null && root["clientId"] == JsonPrimitive(clientId) &&
                        root["reviewedSourceMessageId"] == JsonPrimitive(messageId.orEmpty())) {
                        "The task operation was not confirmed."
                    }
                }
                if (!native || root["replayed"] != JsonPrimitive(true)) {
                    require(card.createdById == userId && card.column == column?.takeIf { it.isNotBlank() }.orEmpty().ifEmpty { "todo" } &&
                        card.assigneeId == assigneeId?.takeIf { it.isNotBlank() } &&
                        (card.sourceMessageId == messageId?.takeIf { it.isNotBlank() } || native && card.sourceRevoked && card.sourceMessageId == null) &&
                        ((title.isNullOrBlank() && !messageId.isNullOrBlank()) || card.title == title?.trim())) {
                        "Task creation was not confirmed."
                    }
                }
            }
        }

    /** PATCH /api/kanban/{cardId} { userId, title?, column?, assigneeId?, position? }. */
    suspend fun updateKanbanCard(
        cardId: String,
        userId: String,
        title: String? = null,
        column: String? = null,
        assigneeId: String? = null,
        clearAssignee: Boolean = false,
        position: Long? = null,
        review: KanbanCardDto? = null,
    ): PulseResult<KanbanCardDto> {
        val revision = review?.cardRevision
        if (nativeKanbanCardId.matches(cardId) && (review == null || review.id != cardId || revision == null || review.conversationId.isBlank())) {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Review the current task before editing.")
        }
        return patch(
            "/api/kanban/" + java.net.URLEncoder.encode(cardId, "UTF-8"),
            buildJsonObject {
                put("userId", userId)
                if (review != null && revision != null) {
                    put("conversationId", review.conversationId)
                    put("expectedRevision", revision)
                }
                if (title != null) put("title", title)
                if (column != null) put("column", column)
                if (clearAssignee) put("assigneeId", null as String?)
                else if (!assigneeId.isNullOrBlank()) put("assigneeId", assigneeId)
                if (position != null) put("position", position)
            },
        ) { raw ->
            cardOf(raw, userId, review?.conversationId).also { card ->
                if (revision != null) {
                    val proof = PulseJson.parseToJsonElement(raw).jsonObject
                    require(proof["previousRevision"] == JsonPrimitive(revision) &&
                        card.cardRevision in listOf(revision, revision + 1)) { "The task revision was not confirmed." }
                }
                require(card.id == cardId && (title == null || card.title == title.trim()) &&
                    (column == null || card.column == column) && (position == null || card.position == position) &&
                    (if (clearAssignee) card.assigneeId == null else assigneeId.isNullOrBlank() || card.assigneeId == assigneeId)) {
                    "Task update was not confirmed."
                }
            }
        }
    }

    /** DELETE /api/kanban/{cardId}?userId= - creator OR group admin (403 copy verbatim). */
    suspend fun deleteKanbanCard(cardId: String, userId: String, review: KanbanCardDto? = null): PulseResult<OkDto> {
        val revision = review?.cardRevision
        if (nativeKanbanCardId.matches(cardId) && (review == null || review.id != cardId || revision == null || review.conversationId.isBlank())) {
            return PulseResult.Failure(PulseResult.Failure.Kind.VALIDATION, "Review the current task before deleting.")
        }
        val path = "/api/kanban/" + anuxeveQuery(cardId) +
            (if (review != null && revision != null) "?conversationId=${anuxeveQuery(review.conversationId)}&expectedRevision=$revision" else "")
        return deleteWithQuery(path, userId) { raw ->
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.KanbanDeleteReceiptDto.serializer(), raw)
            require(receipt.boardReceiptVersion == 1 && receipt.userId == userId && receipt.cardId == cardId &&
                receipt.conversationId.isNotBlank() && receipt.ok) { "Task deletion was not confirmed." }
            if (review != null && revision != null) {
                require(receipt.conversationId == review.conversationId &&
                    PulseJson.parseToJsonElement(raw).jsonObject["previousRevision"] == JsonPrimitive(revision))
            }
            OkDto(ok = true)
        }
    }

    /** GET /api/conversations/{id}/events?userId= - upcoming asc then past desc, merged ≤50. */
    suspend fun events(conversationId: String, userId: String): PulseResult<EventsPageDto> =
        get("/api/conversations/${anuxeveQuery(conversationId)}/events?userId=${anuxeveQuery(userId)}", fresh = true) {
            decodeCalendarPage(it, conversationId, userId, 50, null)
        }

    /** Section 10 item 2: bounded event-history page (limit 1..60, newest
     * created first). Continuation contract: hasMore implies a nextCursor. */
    suspend fun eventsPage(conversationId: String, userId: String, limit: Int, cursor: String?): PulseResult<EventsPageDto> {
        var url = "/api/conversations/${anuxeveQuery(conversationId)}/events?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") +
            "&limit=" + limit
        if (cursor != null) url += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        return get(url, fresh = true) { decodeCalendarPage(it, conversationId, userId, limit, cursor) }
    }

    private val nativeCalendarID = Regex("ge_[0-9a-f]{32}")
    private val nativeCalendarRoom = Regex("g_[A-Za-z0-9_-]{1,126}")

    private fun calendarProof(raw: String, room: String, owner: String): JsonObject {
        val envelope = PulseJson.parseToJsonElement(raw).jsonObject
        check(envelope["calendarVersion"] == JsonPrimitive(1) && envelope["ownerId"] == JsonPrimitive(owner) &&
            envelope["conversationId"] == JsonPrimitive(room)) { "Calendar did not confirm the signed account and group." }
        return envelope
    }

    private fun decodeCalendarPage(raw: String, room: String, owner: String, limit: Int, before: String?): EventsPageDto {
        val page = PulseJson.decodeFromString(EventsPageDto.serializer(), raw)
        if (page.hasMore && (page.nextCursor.isNullOrBlank() || page.nextCursor == before)) {
            throw kotlinx.serialization.SerializationException("Invalid calendar continuation")
        }
        if (nativeCalendarRoom.matches(room)) {
            val proof = calendarProof(raw, room, owner)
            val rows = proof["events"] as? JsonArray
            check(rows != null && rows.size == page.events.size && page.events.size <= limit &&
                page.events.distinctBy { it.id }.size == page.events.size && page.eventsRev >= 0 &&
                page.events.all { nativeCalendarID.matches(it.id) && it.title.isNotBlank() &&
                    runCatching { java.time.Instant.parse(it.startsAt) }.isSuccess } &&
                rows.all { it.jsonObject["conversationId"] == JsonPrimitive(room) }) { "Invalid group calendar page." }
        }
        return page
    }

    /** POST /api/conversations/{id}/events { userId, title, startsAt, description?, location? }. */
    suspend fun createEvent(
        conversationId: String,
        userId: String,
        title: String,
        startsAtIso: String,
        description: String?,
        location: String?,
        clientId: String? = null,
    ): PulseResult<GroupEventDto> =
        post(
            "/api/conversations/${anuxeveQuery(conversationId)}/events",
            buildJsonObject {
                put("userId", userId)
                put("title", title)
                put("startsAt", startsAtIso)
                if (!description.isNullOrBlank()) put("description", description)
                if (!location.isNullOrBlank()) put("location", location)
                // Section 10 item 1: the journaled publication identity - a
                // lost-ACK retry replays the SAME event instead of duplicating.
                if (clientId != null) put("clientId", clientId)
            },
        ) { raw ->
            if (nativeCalendarRoom.matches(conversationId)) {
                val proof = calendarProof(raw, conversationId, userId)
                check(clientId != null && proof["clientId"] == JsonPrimitive(clientId) &&
                    proof["event"]?.jsonObject?.get("conversationId") == JsonPrimitive(conversationId)) {
                    "Event operation was not confirmed."
                }
            }
            eventOf(raw).also { event ->
                require((!nativeCalendarRoom.matches(conversationId) || nativeCalendarID.matches(event.id)) && event.id.isNotBlank() && event.title == title.trim() && event.createdById == userId &&
                    java.time.Instant.parse(event.startsAt) == java.time.Instant.parse(startsAtIso)) {
                    "Event creation was not confirmed."
                }
            }
        }

    /** DELETE /api/events/{id}?userId= - creator OR group admin. */
    suspend fun deleteEvent(eventId: String, userId: String): PulseResult<OkDto> =
        deleteWithQuery("/api/events/" + java.net.URLEncoder.encode(eventId, "UTF-8"), userId) {
            confirmCalendarActionRoom(eventId, it)
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.EventDeleteReceiptDto.serializer(), it)
            require(receipt.eventReceiptVersion == 1 && receipt.eventId == eventId && receipt.userId == userId && receipt.ok) {
                "Event deletion was not confirmed."
            }
            OkDto(ok = true)
        }

    /** POST /api/events/{id}/rsvp { userId, status: going|maybe|no } → { rsvp, counts }. */
    suspend fun rsvpEvent(eventId: String, userId: String, status: String): PulseResult<RsvpResultDto> =
        post("/api/events/" + java.net.URLEncoder.encode(eventId, "UTF-8") + "/rsvp", jsonOf("userId" to userId, "status" to status)) {
            confirmCalendarActionRoom(eventId, it)
            PulseJson.decodeFromString(RsvpResultDto.serializer(), it).also { receipt ->
                val rsvp = receipt.rsvp
                require(receipt.eventReceiptVersion == 1 && receipt.eventId == eventId && receipt.userId == userId &&
                    rsvp != null && !rsvp.id.isNullOrBlank() && rsvp.eventId == eventId && rsvp.userId == userId && rsvp.status == status && status in listOf("going", "maybe", "no") &&
                    receipt.counts.going >= 0 && receipt.counts.maybe >= 0 && receipt.counts.no >= 0 &&
                    (when (status) { "going" -> receipt.counts.going; "maybe" -> receipt.counts.maybe; else -> receipt.counts.no }) > 0) {
                    "Your RSVP was not confirmed."
                }
            }
        }

    private fun confirmCalendarActionRoom(event: String, raw: String) {
        if (nativeCalendarID.matches(event)) {
            val room = PulseJson.parseToJsonElement(raw).jsonObject["conversationId"] as? JsonPrimitive
            check(room != null && nativeCalendarRoom.matches(room.content)) { "Event group was not confirmed." }
        }
    }

    /** POST /api/events/{id}/checkin { userId } - window +15 XP; 409 outside window is a real failure. */
    suspend fun checkinEvent(eventId: String, userId: String): PulseResult<CheckinResultDto> =
        post("/api/events/" + java.net.URLEncoder.encode(eventId, "UTF-8") + "/checkin", jsonOf("userId" to userId)) {
            PulseJson.decodeFromString(CheckinResultDto.serializer(), it).also { receipt ->
                val stamp = receipt.checkIn
                val validReward = when (receipt.eventReceiptVersion) {
                    1 -> !nativeCalendarID.matches(eventId) && receipt.xpAwarded != receipt.alreadyCheckedIn
                    2 -> !receipt.xpAwarded && Regex("ge_[0-9a-f]{32}").matches(eventId) &&
                        receipt.conversationId?.let { Regex("g_[A-Za-z0-9_-]{1,126}").matches(it) } == true
                    else -> false
                }
                require(validReward && receipt.eventId == eventId && receipt.userId == userId &&
                    stamp != null && stamp.id.isNotBlank() && stamp.eventId == eventId && stamp.userId == userId &&
                    stamp.status in listOf("going", "maybe", "no") && receipt.checkedInCount > 0) { "Your attendance was not confirmed." }
                java.time.Instant.parse(requireNotNull(stamp?.checkedInAt))
            }
        }

    private val nativePersonalReminder = Regex("rem_[0-9a-f]{32}")
    private fun reminderProof(raw: String, owner: String): JsonObject {
        val root = PulseJson.parseToJsonElement(raw).jsonObject
        check(root["reminderVersion"] == JsonPrimitive(1) && root["ownerId"] == JsonPrimitive(owner)) {
            "Reminder was not confirmed for this signed-in account."
        }
        return root
    }

    /** GET /api/reminders?userId=[&due=1] - due = remindAt ≤ now && firedAt null. */
    suspend fun reminders(userId: String, dueOnly: Boolean): PulseResult<RemindersPageDto> {
        val base = "/api/reminders?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") + if (dueOnly) "&due=1" else ""
        var cursor: String? = null
        val seen = mutableSetOf<String>()
        val items = linkedMapOf<String, ReminderItemDto>()
        var nativeSnapshot: Boolean? = null
        do {
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            val suffix = cursor?.let { "&cursor=" + java.net.URLEncoder.encode(it, "UTF-8") }.orEmpty()
            when (val page = get(base + suffix, fresh = true) { raw ->
                val decoded = PulseJson.decodeFromString(RemindersPageDto.serializer(), raw)
                val root = PulseJson.parseToJsonElement(raw).jsonObject
                if (root.containsKey("reminderVersion") || decoded.items.any { nativePersonalReminder.matches(it.id) }) {
                    check(reminderProof(raw, userId)["dueOnly"] == JsonPrimitive(dueOnly) &&
                        root["items"] is JsonArray && decoded.items.size <= 40 &&
                        decoded.items.distinctBy { it.id }.size == decoded.items.size &&
                        decoded.items.all {
                            nativePersonalReminder.matches(it.id) && it.conversation.id == it.conversationId &&
                                it.snippet == null && runCatching { java.time.Instant.parse(it.remindAt) }.isSuccess &&
                                (!dueOnly || it.firedAt == null)
                        }) { "Invalid signed reminder page." }
                }
                decoded
            }) {
                is PulseResult.Failure -> return page // never adopt a partial list as complete
                is PulseResult.Success -> {
                    val isNative = page.value.reminderVersion == 1
                    if (nativeSnapshot != null && nativeSnapshot != isNative) {
                        return PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "Reminder scope changed while paging")
                    }
                    nativeSnapshot = isNative
                    page.value.items.forEach { items[it.id] = it }
                    cursor = page.value.nextCursor
                    if (cursor != null && (!seen.add(cursor!!) || seen.size > 1000)) {
                        return PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "Invalid reminder pagination")
                    }
                }
            }
        } while (cursor != null)
        return PulseResult.Success(RemindersPageDto(items.values.toList(), reminderVersion = 1.takeIf { nativeSnapshot == true }))
    }

    /** POST /api/reminders { userId, conversationId, messageId?, note?, remindAt } → { item }. */
    suspend fun createReminder(
        userId: String,
        conversationId: String,
        messageId: String?,
        note: String?,
        remindAtIso: String,
        clientId: String? = null,
    ): PulseResult<ReminderItemDto> =
        post(
            "/api/reminders",
            buildJsonObject {
                put("userId", userId)
                put("conversationId", conversationId)
                if (!messageId.isNullOrBlank()) put("messageId", messageId)
                if (!note.isNullOrBlank()) put("note", note)
                put("remindAt", remindAtIso)
                // Section 10 item 11: journaled reminder identity.
                if (clientId != null) put("clientId", clientId)
            },
        ) {
            val item = PulseJson.decodeFromString(
                ReminderItemDto.serializer(),
                PulseJson.parseToJsonElement(it).unwrapOrRoot("item").toString(),
            )
            if (nativePersonalReminder.matches(item.id)) {
                val proof = reminderProof(it, userId)
                check(clientId != null && proof["clientId"] == JsonPrimitive(clientId) &&
                    proof["conversationId"] == JsonPrimitive(conversationId) && item.conversationId == conversationId &&
                    proof["reviewedMessageId"] == JsonPrimitive(messageId.orEmpty()) &&
                    (item.messageId == null || item.messageId == messageId) &&
                    item.note == note.orEmpty().trim() && item.snippet == null &&
                    java.time.Instant.parse(item.remindAt) == java.time.Instant.parse(remindAtIso)) {
                    "Reminder creation did not confirm the reviewed request."
                }
            }
            item
        }

    /** PATCH /api/reminders/{id} { userId } - owner-only resolve; the due loop calls this after the nudge. */
    suspend fun resolveReminder(reminderId: String, userId: String): PulseResult<ReminderResolveDto> =
        patch("/api/reminders/" + java.net.URLEncoder.encode(reminderId, "UTF-8"), jsonOf("userId" to userId)) {
            if (nativePersonalReminder.matches(reminderId)) {
                val proof = reminderProof(it, userId)
                check(proof["reminderId"] == JsonPrimitive(reminderId) && proof["state"] == JsonPrimitive("resolved"))
            }
            PulseJson.decodeFromString(ReminderResolveDto.serializer(), it).also { ack ->
                if (nativePersonalReminder.matches(reminderId)) {
                    check(ack.ok && runCatching { java.time.Instant.parse(ack.firedAt) }.isSuccess)
                }
            }
        }

    /** DELETE /api/reminders/{id} { userId } - owner-only cancel. */
    suspend fun deleteReminder(reminderId: String, userId: String): PulseResult<OkDto> =
        deleteWithBody("/api/reminders/" + java.net.URLEncoder.encode(reminderId, "UTF-8"), userId) {
            if (nativePersonalReminder.matches(reminderId)) {
                val proof = reminderProof(it, userId)
                check(proof["reminderId"] == JsonPrimitive(reminderId) && proof["state"] == JsonPrimitive("cancelled") &&
                    proof["ok"] == JsonPrimitive(true))
            }
            PulseJson.decodeFromString(OkDto.serializer(), it)
        }

    // quick phrases (F-MS-29)

    private val nativePhraseId = Regex("qp_[0-9a-f]{32}")
    private fun checkPhraseOwner(root: JsonObject, owner: String, operation: String? = null) {
        require(root["phrasesVersion"] == JsonPrimitive(1) && root["userId"] == JsonPrimitive(owner) &&
            (operation == null || root["clientId"] == JsonPrimitive(operation))) { "The signed phrase receipt did not match." }
    }

    /** GET /api/users/{id}/phrases → { phrases: [{id,text,position}] } (position asc). */
    suspend fun phrases(userId: String): PulseResult<PhrasesPageDto> =
        get("/api/users/" + java.net.URLEncoder.encode(userId, "UTF-8") + "/phrases", fresh = true) {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject ?: error("Quick phrase response is missing.")
            require(root["phrases"] is JsonArray) { "Quick phrases were not confirmed." }
            require(((root["listRev"] as? JsonPrimitive)?.content?.toIntOrNull() ?: -1) >= 0) { "Quick-phrase revision was not confirmed." }
            PulseJson.decodeFromString(PhrasesPageDto.serializer(), it).also { page ->
                if (root.containsKey("phrasesVersion") || page.phrases.any { nativePhraseId.matches(it.id) }) {
                    checkPhraseOwner(root, userId)
                    require(page.phrases.size <= 12 && page.phrases.all { row -> nativePhraseId.matches(row.id) &&
                        row.phraseRevision?.let { it > 0 } == true })
                }
                require(page.phrases.all { row -> row.id.isNotBlank() && row.text.isNotBlank() && row.position >= 0 } &&
                    page.phrases.map { row -> row.id }.distinct().size == page.phrases.size) { "Invalid quick-phrase list." }
            }
        }

    suspend fun createPhrase(userId: String, text: String, clientId: String? = null): PulseResult<PhraseEnvelopeDto> =
        post("/api/users/" + java.net.URLEncoder.encode(userId, "UTF-8") + "/phrases", buildJsonObject {
            put("text", text)
            if (clientId != null) put("clientId", clientId)
        }) {
            // Decode the envelope once. Unwrapping first silently decoded a null
            // phrase, which the repository used to turn into a blank-ID success.
            PulseJson.decodeFromString(PhraseEnvelopeDto.serializer(), it).also { receipt ->
                val phrase = requireNotNull(receipt.phrase) { "Phrase creation was not confirmed." }
                val native = nativePhraseId.matches(phrase.id)
                if (native) {
                    val proof = PulseJson.parseToJsonElement(it).jsonObject
                    checkPhraseOwner(proof, userId, requireNotNull(clientId))
                    require(proof["phraseId"] == JsonPrimitive(phrase.id) && phrase.phraseRevision?.let { rev -> rev > 0 } == true)
                }
                require(phrase.id.isNotBlank() && (native && receipt.replayed || phrase.text == text.trim()) &&
                    phrase.text.isNotBlank() && phrase.position >= 0) {
                    "Phrase creation was not confirmed."
                }
                if (clientId != null) {
                    val root = PulseJson.parseToJsonElement(it) as? JsonObject
                    require(root?.get("replayed") in listOf(JsonPrimitive(true), JsonPrimitive(false))) { "Phrase replay receipt was not confirmed." }
                    require(((root?.get("listRev") as? JsonPrimitive)?.content?.toIntOrNull() ?: -1) >= 0) { "Phrase revision was not confirmed." }
                }
            }
        }

    suspend fun editPhrase(owner: String, phraseId: String, text: String, expected: Long?, clientId: String): PulseResult<PhraseEnvelopeDto> =
        patch("/api/users/${anuxeveQuery(owner)}/phrases", buildJsonObject {
            put("phraseId", phraseId); put("text", text); put("clientId", clientId)
            expected?.let { put("expectedRevision", it) }
        }) { raw ->
            val result = PulseJson.decodeFromString(PhraseEnvelopeDto.serializer(), raw)
            val phrase = requireNotNull(result.phrase)
            val native = nativePhraseId.matches(phraseId)
            if (native) {
                val proof = PulseJson.parseToJsonElement(raw).jsonObject
                checkPhraseOwner(proof, owner, clientId)
                require(expected != null && proof["previousRevision"] == JsonPrimitive(expected) &&
                    (result.replayed || phrase.phraseRevision in listOf(expected, expected + 1)))
            }
            require(phrase.id == phraseId && (native && result.replayed || phrase.text == text.trim()) &&
                phrase.text.isNotBlank() && phrase.position >= 0 && result.listRev >= 0)
            result
        }

    suspend fun deletePhrase(userId: String, phraseId: String, clientId: String? = null, expected: Long? = null): PulseResult<OkDto> =
        deleteWithJson(
            "/api/users/" + java.net.URLEncoder.encode(userId, "UTF-8") + "/phrases?phraseId=" +
                java.net.URLEncoder.encode(phraseId, "UTF-8") +
                (clientId?.let { "&clientId=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: "") +
                (expected?.let { "&expectedRevision=$it" } ?: ""),
            buildJsonObject { },
        ) {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject ?: error("Phrase receipt is missing.")
            require(root["ok"]?.toString() == "true" && root["deleted"]?.toString() == "true" &&
                (root["userId"] as? JsonPrimitive)?.content == userId &&
                (root["phraseId"] as? JsonPrimitive)?.content == phraseId) { "Phrase deletion was not confirmed." }
            if (nativePhraseId.matches(phraseId)) {
                checkPhraseOwner(root, userId, requireNotNull(clientId))
                require(expected != null && root["previousRevision"] == JsonPrimitive(expected))
            }
            if (clientId != null) {
                require(((root["listRev"] as? JsonPrimitive)?.content?.toIntOrNull() ?: -1) >= 0) { "Phrase revision was not confirmed." }
            }
            OkDto(ok = true)
        }

    /** POST /api/games { userId, conversationId, game?='tictactoe', opponentId? } → { match, message }. */
    suspend fun createGame(userId: String, conversationId: String, opponentId: String?, clientId: String? = null): PulseResult<GameMatchCreateResultDto> =
        post(
            if (clientId == null) "/api/games" else "/api/games/create",
            buildJsonObject {
                if (clientId != null) put("clientId", clientId)
                put("userId", userId)
                put("conversationId", conversationId)
                put("game", "tictactoe")
                if (!opponentId.isNullOrBlank()) put("opponentId", opponentId)
            },
        ) {
            val result = PulseJson.decodeFromString(GameMatchCreateResultDto.serializer(), it)
            val match = result.match ?: throw kotlinx.serialization.SerializationException("Challenge was not confirmed")
            matchOf(it, match.id)
            if (match.id.startsWith("gm_")) {
                require((match.revision ?: 0L) > 0 && requireGameRead(it, userId, conversationId) == conversationId)
            }
            if (match.id.isBlank() || match.conversationId != conversationId || match.playerXId != userId || (match.playerOId != opponentId && !(clientId != null && result.replayed && opponentId == null)) ||
                result.message?.id.isNullOrBlank() || result.message?.conversationId != conversationId || result.message?.senderId != userId || result.message?.kind != "game") {
                throw kotlinx.serialization.SerializationException("Challenge was not confirmed; check the chat before retrying")
            }
            if (clientId != null && result.clientId != clientId) throw kotlinx.serialization.SerializationException("Creation receipt was not confirmed; retry the same instructions")
            if (clientId != null && PulseJson.decodeFromString(GamePayloadDto.serializer(), result.message?.payload.objectPayloadText().orEmpty()).matchId != match.id) {
                throw kotlinx.serialization.SerializationException("Challenge carrier does not match its board")
            }
            result
        }

    /** GET /api/games?conversationId= → { matches } newest 25 (list page for the room games view).
     *  Section 11 item 7: limit/cursor switch to the bounded keyset page
     *  ({hasMore, nextCursor}); without them the legacy shape is kept. */
    suspend fun games(conversationId: String, userId: String, limit: Int? = null, cursor: String? = null): PulseResult<GamesPageDto> {
        var path = "/api/games?conversationId=" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "&userId=" + java.net.URLEncoder.encode(userId, "UTF-8")
        if (limit != null) path += "&limit=" + limit
        if (cursor != null) path += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        return get(path, fresh = true) {
            requireGameRead(it, userId, conversationId)
            require(PulseJson.parseToJsonElement(it).jsonObject["matches"] is JsonArray)
            PulseJson.decodeFromString(GamesPageDto.serializer(), it).also { page ->
                require(page.matches.map { row -> row.id }.distinct().size == page.matches.size)
                page.matches.forEach { row -> require(row.id.isNotBlank() && row.conversationId == conversationId) }
                if (page.hasMore == true && page.nextCursor.isNullOrBlank())
                    throw kotlinx.serialization.SerializationException("Games page missing its cursor")
            }
        }
    }

    /** GET /api/games/{id} → { match, playerX, playerO }. */
    suspend fun game(matchId: String, userId: String): PulseResult<GameDetailDto> =
        get("/api/games/" + java.net.URLEncoder.encode(matchId, "UTF-8") + "?userId=" + java.net.URLEncoder.encode(userId, "UTF-8"), fresh = true) {
            val room = requireGameRead(it, userId)
            matchOf(it, matchId).also { row -> require(row.match.conversationId == room) }
        }

    /** POST /api/games/{id}/move { userId, cell 0..8 } - 409s for turn/occupied/race surface verbatim. */
    suspend fun gameMove(matchId: String, userId: String, cell: Int, expected: Long? = null): PulseResult<GameDetailDto> =
        post("/api/games/" + java.net.URLEncoder.encode(matchId, "UTF-8") + "/move", buildJsonObject {
            put("userId", userId); put("cell", cell); expected?.let { put("expectedRevision", it) }
        }) {
            val result = matchOf(it, matchId)
            if (matchId.startsWith("gm_")) requireNativeGameAction(it, userId, result.match, expected)
            val side = if (result.match.playerXId == userId) 'X' else if (result.match.playerOId == userId) 'O' else null
            if (cell !in 0..8 || side == null || result.match.board[cell] != side) throw kotlinx.serialization.SerializationException("Move was not confirmed; refresh the board")
            result
        }

    /** POST /api/games/{id}/join { userId } - first-come O seat; 409 when taken. */
    suspend fun joinGame(matchId: String, userId: String, expected: Long? = null): PulseResult<GameDetailDto> =
        post("/api/games/" + java.net.URLEncoder.encode(matchId, "UTF-8") + "/join", buildJsonObject {
            put("userId", userId); expected?.let { put("expectedRevision", it) }
        }) {
            val result = matchOf(it, matchId)
            if (matchId.startsWith("gm_")) requireNativeGameAction(it, userId, result.match, expected)
            if (result.match.playerOId != userId) throw kotlinx.serialization.SerializationException("Seat was not confirmed; refresh the board")
            result
        }

    private fun requireNativeGameAction(raw: String, owner: String, match: app.pulse.protocol.GameMatchDto, expected: Long?) {
        val root = PulseJson.parseToJsonElement(raw).jsonObject
        val accepted = match.revision
        require(expected != null && expected > 0 && accepted != null && accepted >= expected && accepted - expected <= 1 &&
            root["previousRevision"] == JsonPrimitive(expected) && requireGameRead(raw, owner, match.conversationId) == match.conversationId) {
            "The reviewed game move or seat was not confirmed."
        }
    }

    /** POST /api/tournaments { userId, conversationId, name ≤40 } → { tournament, message }. */
    suspend fun createTournament(userId: String, conversationId: String, name: String, clientId: String? = null): PulseResult<TournamentCreateResultDto> =
        post(if (clientId == null) "/api/tournaments" else "/api/tournaments/create", jsonOf("clientId" to clientId, "userId" to userId, "conversationId" to conversationId, "name" to name, "game" to "tictactoe")) {
            val result = PulseJson.decodeFromString(TournamentCreateResultDto.serializer(), it)
            if (result.tournament?.id?.startsWith("trn_") == true) {
                require((result.tournament?.revision ?: 0L) > 0 && requireGameRead(it, userId, conversationId) == conversationId)
            }
            if (result.tournament?.id.isNullOrBlank() || result.tournament?.name != name.trim() || result.message?.id.isNullOrBlank() ||
                result.message?.kind != "tournament" || result.message?.conversationId != conversationId || result.message?.senderId != userId) {
                throw kotlinx.serialization.SerializationException("Season was not confirmed; check the chat before retrying")
            }
            if (clientId != null && result.clientId != clientId) throw kotlinx.serialization.SerializationException("Creation receipt was not confirmed; retry the same instructions")
            if (clientId != null && PulseJson.decodeFromString(TournamentPayloadDto.serializer(), result.message?.payload.objectPayloadText().orEmpty()).tournamentId != result.tournament?.id) {
                throw kotlinx.serialization.SerializationException("Season carrier does not match its tournament")
            }
            result
        }

    /** GET /api/tournaments?conversationId= → { tournaments } newest 5 with playerCount.
     *  Section 11 item 7: limit/cursor switch to the bounded keyset page
     *  ({hasMore, nextCursor}); without them the legacy shape is kept. */
    suspend fun tournaments(conversationId: String, userId: String, limit: Int? = null, cursor: String? = null): PulseResult<TournamentsPageDto> {
        var path = "/api/tournaments?conversationId=" + java.net.URLEncoder.encode(conversationId, "UTF-8") +
            "&userId=" + java.net.URLEncoder.encode(userId, "UTF-8")
        if (limit != null) path += "&limit=" + limit
        if (cursor != null) path += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        return get(path, fresh = true) {
            requireGameRead(it, userId, conversationId)
            if ((PulseJson.parseToJsonElement(it) as? JsonObject)?.get("tournaments") !is kotlinx.serialization.json.JsonArray) {
                throw kotlinx.serialization.SerializationException("Tournament list was not returned")
            }
            val result = PulseJson.decodeFromString(TournamentsPageDto.serializer(), it)
            if (result.tournaments.map { row -> row.id }.distinct().size != result.tournaments.size || result.tournaments.any { season -> season.id.isBlank() || season.conversationId != conversationId || season.joined == null || season.status !in listOf("running", "finished") }) {
                throw kotlinx.serialization.SerializationException("Invalid tournament list")
            }
            if (result.hasMore == true && result.nextCursor.isNullOrBlank()) {
                throw kotlinx.serialization.SerializationException("Tournament page missing its cursor")
            }
            result
        }
    }

    /** GET /api/tournaments/{id} → { tournament } standings (points → wins → joinedAt). */
    suspend fun tournament(tournamentId: String, userId: String): PulseResult<TournamentSummaryDto> =
        get("/api/tournaments/" + java.net.URLEncoder.encode(tournamentId, "UTF-8") + "?userId=" + java.net.URLEncoder.encode(userId, "UTF-8"), fresh = true) {
            val room = requireGameRead(it, userId)
            val season = PulseJson.parseToJsonElement(it).jsonObject["tournament"] as? JsonObject
            require(season?.get("entries") is JsonArray)
            tournamentOf(it).also { row ->
                require(row.id == tournamentId && row.conversationId == room && row.status in listOf("running", "finished") &&
                    (!tournamentId.startsWith("trn_") || (row.revision ?: 0L) > 0))
            }
        }

    /** PATCH /api/tournaments/{id} { userId, status:'finished' } - creator/admin, idempotent. */
    suspend fun finishTournament(tournamentId: String, userId: String, expected: Long? = null): PulseResult<TournamentSummaryDto> =
        patch("/api/tournaments/" + java.net.URLEncoder.encode(tournamentId, "UTF-8"), buildJsonObject {
            put("userId", userId); put("status", "finished"); expected?.let { put("expectedRevision", it) }
        }) {
            val result = tournamentOf(it)
            if (tournamentId.startsWith("trn_")) requireTournamentAction(it, userId, tournamentId, expected, result.conversationId)
            if (result.id != tournamentId || result.status != "finished") throw kotlinx.serialization.SerializationException("Season closure was not confirmed")
            result
        }

    /** POST /api/tournaments/{id}/join { userId } - idempotent upsert. */
    suspend fun joinTournament(tournamentId: String, userId: String, expected: Long? = null): PulseResult<TournamentJoinResultDto> =
        post("/api/tournaments/" + java.net.URLEncoder.encode(tournamentId, "UTF-8") + "/join", buildJsonObject {
            put("userId", userId); expected?.let { put("expectedRevision", it) }
        }) {
            val result = PulseJson.decodeFromString(TournamentJoinResultDto.serializer(), it)
            if (tournamentId.startsWith("trn_")) requireTournamentAction(it, userId, tournamentId, expected, null)
            if (result.entry?.id.isNullOrBlank() || result.entry?.tournamentId != tournamentId || result.entry?.userId != userId) {
                throw kotlinx.serialization.SerializationException("Season membership was not confirmed")
            }
            result
        }

    private fun requireTournamentAction(raw: String, owner: String, id: String, expected: Long?, room: String?) {
        val root = PulseJson.parseToJsonElement(raw).jsonObject
        val revision = (root["revision"] as? JsonPrimitive)?.content?.toLongOrNull()
        require(expected != null && expected > 0 && revision != null && revision >= expected && revision - expected <= 1 &&
            root["previousRevision"] == JsonPrimitive(expected) && root["tournamentId"] == JsonPrimitive(id))
        requireGameRead(raw, owner, room)
    }

    /** GET /api/leaderboard?conversationId=&userId= (room) or bare (global top 50). */
    suspend fun leaderboard(conversationId: String?, userId: String?): PulseResult<LeaderboardPageDto> {
        if (conversationId.isNullOrBlank() || userId.isNullOrBlank()) {
            return PulseResult.Failure(PulseResult.Failure.Kind.FORBIDDEN, "Rankings are private to each room.")
        }
        return get("/api/leaderboard?conversationId=" + anuxeveQuery(conversationId) + "&userId=" + anuxeveQuery(userId), fresh = true) { raw ->
            val root = PulseJson.parseToJsonElement(raw).jsonObject
            require(root["rows"] is JsonArray)
            val page = PulseJson.decodeFromString(LeaderboardPageDto.serializer(), raw)
            if (page.leaderboardVersion != null) require(page.leaderboardVersion == 1 && page.scope == "room" &&
                page.userId == userId && page.conversationId == conversationId && page.rows.size <= 250)
            require(page.rows.all { row -> row.userId.isNotBlank() && row.messageCount >= 0 && row.gameWins >= 0 && row.tournamentPoints >= 0 } &&
                page.rows.map { it.userId }.distinct().size == page.rows.size)
            page
        }
    }

    /** GET /api/hub/wallet?userId=[&ledger=30] - upserts a zero wallet; ledger desc. */
    suspend fun wallet(userId: String, ledger: Int = 30): PulseResult<WalletPageDto> =
        get("/api/hub/wallet?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") + "&ledger=$ledger") {
            requireWalletAck(it, userId)
            require((PulseJson.parseToJsonElement(it) as? JsonObject)?.get("ledger") is kotlinx.serialization.json.JsonArray) { "Wallet history was not confirmed." }
            PulseJson.decodeFromString(WalletPageDto.serializer(), it)
        }

    /** POST /api/hub/wallet/checkin { userId } - 409 body carries { error, wallet }. */
    suspend fun checkinWallet(userId: String): PulseResult<CheckinWalletResultDto> =
        post("/api/hub/wallet/checkin", jsonOf("userId" to userId)) {
            requireWalletAck(it, userId)
            val result = PulseJson.decodeFromString(CheckinWalletResultDto.serializer(), it)
            if (result.streak <= 0 || result.wallet.streak != result.streak || result.wallet.lastCheckIn.isNullOrBlank() ||
                result.reward != 25L + minOf(result.streak - 1, 10) * 2L) {
                throw kotlinx.serialization.SerializationException("Daily reward was not confirmed; refresh the wallet before retrying")
            }
            result
        }

    /** POST /api/hub/wallet/transfer { userId, toUsername, amount, note? } - handle lowercased/@-stripped client-side too. */
    suspend fun transferCoins(userId: String, toUsername: String, amount: Long, note: String?, clientId: String? = null): PulseResult<TransferResultDto> =
        post(
            if (clientId == null) "/api/hub/wallet/transfer" else "/api/hub/wallet/operations/transfer",
            buildJsonObject {
                if (clientId != null) put("clientId", clientId)
                put("userId", userId)
                put("toUsername", toUsername.trim().removePrefix("@").lowercase(java.util.Locale.ROOT))
                put("amount", amount)
                if (!note.isNullOrBlank()) put("note", note)
            },
        ) {
            requireWalletAck(it, userId)
            val result = PulseJson.decodeFromString(TransferResultDto.serializer(), it)
            if (clientId != null && result.clientId != clientId) throw kotlinx.serialization.SerializationException("Unconfirmed wallet operation; retry the same instructions")
            if (result.to.id.isBlank() || result.to.id == userId) throw kotlinx.serialization.SerializationException("Unconfirmed transfer recipient; refresh the ledger before retrying")
            result
        }

    /** GET /api/hub/swap → { rates, stats }. */
    suspend fun swapRates(): PulseResult<SwapPageDto> =
        get("/api/hub/swap") { PulseJson.decodeFromString(SwapPageDto.serializer(), it) }

    /** POST /api/hub/swap { userId, direction: pc2gem|gem2pc, amount }. */
    suspend fun swap(userId: String, direction: String, amount: Long, clientId: String? = null): PulseResult<SwapResultDto> =
        post(if (clientId == null) "/api/hub/swap" else "/api/hub/wallet/operations/swap", jsonOf("userId" to userId, "direction" to direction, "amount" to amount, "clientId" to clientId)) {
            requireWalletAck(it, userId)
            val result = PulseJson.decodeFromString(SwapResultDto.serializer(), it)
            if (clientId != null && result.clientId != clientId) throw kotlinx.serialization.SerializationException("Unconfirmed wallet operation; retry the same instructions")
            result
        }

    private fun requireWalletAck(raw: String, userId: String) {
        val root = PulseJson.parseToJsonElement(raw) as? JsonObject
        val wallet = root?.get("wallet") as? JsonObject
        if (wallet == null || !wallet.keys.containsAll(listOf("userId", "coins", "gems"))) {
            throw kotlinx.serialization.SerializationException("Unconfirmed wallet outcome; refresh the ledger before retrying")
        }
        val parsed = PulseJson.decodeFromString(app.pulse.protocol.WalletDto.serializer(), wallet.toString())
        if (parsed.userId != userId || parsed.coins !in 0L..2_147_483_647L || parsed.gems !in 0L..2_147_483_647L) {
            throw kotlinx.serialization.SerializationException("Invalid wallet acknowledgement; refresh the ledger before retrying")
        }
    }

    /** GET /api/hub/tasks?userId= → { tasks } ordered doing → todo → done. */
    suspend fun hubTasks(userId: String): PulseResult<HubTasksPageDto> =
        get("/api/hub/tasks?userId=" + anuxeveQuery(userId), fresh = true) {
            PulseJson.decodeFromString(HubTasksPageDto.serializer(), it).also { page ->
                require(page.userId == userId && page.tasks.map { task -> task.id }.distinct().size == page.tasks.size) { "Task history owner was not confirmed." }
                page.tasks.forEach { task -> requireHubTask(task, userId) }
                if (page.taskVersion != null) require(page.taskVersion == 1 && page.tasks.size <= 250 && !page.hasMore && page.nextCursor == null)
            }
        }

    /** POST /api/hub/tasks { userId, title 1..120, status? } → { task }. */
    suspend fun createHubTask(userId: String, title: String, status: String? = null, clientId: String? = null): PulseResult<HubTaskDto> =
        post("/api/hub/tasks", buildJsonObject {
            put("userId", userId)
            put("title", title)
            put("status", status ?: "todo")
            // Section 10 item 4: durable creation identity (lost-ACK replay).
            if (clientId != null) put("clientId", clientId)
        }) {
            taskOf(it, userId).also { task ->
                val root = PulseJson.parseToJsonElement(it).jsonObject
                val native = task.id.startsWith("ptk_")
                if (native) {
                    require(clientId != null && root["taskVersion"] == JsonPrimitive(1) &&
                        root["userId"] == JsonPrimitive(userId) && root["clientId"] == JsonPrimitive(clientId) &&
                        root["replayed"] in listOf(JsonPrimitive(true), JsonPrimitive(false)) &&
                        (task.revision ?: 0L) > 0)
                }
                if (!native || root["replayed"] != JsonPrimitive(true)) {
                    require(task.title == title.trim() && task.status == (status ?: "todo")) { "Task creation was not confirmed." }
                }
            }
        }

    /** Section 10 item 5: bounded personal-task history page (limit 1..100). */
    suspend fun hubTasksPage(userId: String, limit: Int, cursor: String?): PulseResult<HubTasksPageDto> {
        var url = "/api/hub/tasks?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") + "&limit=" + limit
        if (cursor != null) url += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        return get(url, fresh = true) {
            val page = PulseJson.decodeFromString(HubTasksPageDto.serializer(), it).also { p ->
                require(p.userId == userId && p.tasks.map { task -> task.id }.distinct().size == p.tasks.size) { "Task history owner was not confirmed." }
                p.tasks.forEach { task -> requireHubTask(task, userId) }
            }
            if (page.taskVersion != null) {
                val next = page.nextCursor
                require(page.taskVersion == 1 && page.tasks.size <= limit && page.hasMore == (next != null) &&
                    (next == null || next.length in 1..2048 && next != cursor))
            }
            if (page.hasMore && page.nextCursor.isNullOrBlank())
                throw kotlinx.serialization.SerializationException("Task history page missing its cursor")
            page
        }
    }

    /** PATCH /api/hub/tasks/{id} { userId, title?, status? } - owner-only. */
    suspend fun updateHubTask(taskId: String, userId: String, title: String?, status: String?, expected: Long? = null): PulseResult<HubTaskDto> =
        patch(
            "/api/hub/tasks/" + java.net.URLEncoder.encode(taskId, "UTF-8"),
            buildJsonObject {
                put("userId", userId)
                expected?.let { put("expectedRevision", it) }
                if (title != null) put("title", title)
                if (status != null) put("status", status)
            },
        ) { raw ->
            taskOf(raw, userId).also { task ->
                require(task.id == taskId && (title == null || task.title == title.trim()) && (status == null || task.status == status)) {
                    "Task update was not confirmed."
                }
                if (taskId.startsWith("ptk_")) {
                    val root = PulseJson.parseToJsonElement(raw).jsonObject
                    requirePersonalTaskReview(root, userId, taskId, expected)
                    val received = task.revision
                    require(expected != null && received != null && received >= expected && received - expected <= 1)
                }
            }
        }

    /** DELETE /api/hub/tasks/{id}?userId= - owner-only. */
    suspend fun deleteHubTask(taskId: String, userId: String, expected: Long? = null): PulseResult<OkDto> =
        deleteWithQuery("/api/hub/tasks/" + anuxeveQuery(taskId) + (expected?.let { "?expectedRevision=$it" } ?: ""), userId) {
            val row = PulseJson.parseToJsonElement(it).jsonObject
            require(row["ok"] == JsonPrimitive(true) && row["taskId"] == JsonPrimitive(taskId) && row["userId"] == JsonPrimitive(userId)) { "Task deletion was not confirmed." }
            if (taskId.startsWith("ptk_")) requirePersonalTaskReview(row, userId, taskId, expected)
            OkDto(ok = true)
        }

    private fun requirePersonalTaskReview(root: JsonObject, owner: String, id: String, expected: Long?) {
        require(expected != null && expected > 0 && root["taskVersion"] == JsonPrimitive(1) &&
            root["userId"] == JsonPrimitive(owner) && root["taskId"] == JsonPrimitive(id) &&
            root["previousRevision"] == JsonPrimitive(expected)) { "The reviewed personal task was not confirmed." }
    }

    /** GET /api/hub/market?userId= - open listings + viewer's own (any status), ≤60.
     *  Section 11 item 3: limit/cursor switch to the bounded board page
     *  ({hasMore, nextCursor}); without them the legacy shape is kept. */
    suspend fun market(userId: String, limit: Int? = null, cursor: String? = null): PulseResult<MarketPageDto> {
        var path = "/api/hub/market?userId=" + java.net.URLEncoder.encode(userId, "UTF-8")
        if (limit != null) path += "&limit=" + limit
        if (cursor != null) path += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        return get(path) {
            PulseJson.decodeFromString(MarketPageDto.serializer(), it).also { page ->
                require(page.marketVersion == 1 && page.userId == userId && page.listings.map { row -> row.id }.distinct().size == page.listings.size) {
                    "Market ownership could not be verified. Update the gateway before retrying."
                }
                page.listings.forEach { row -> requireMarketListing(row, userId) }
                if (page.hasMore == true && page.nextCursor.isNullOrBlank())
                    throw kotlinx.serialization.SerializationException("Market board page missing its cursor")
            }
        }
    }

    /** POST /api/hub/market { userId, title 1..80, description?, price 1..100000, clientId? }
     *  → 201 { listing } | 200 { listing, replayed:true } (Section 11 item 4:
     *  a replayed receipt is the SAME confirmed listing, never a duplicate). */
    suspend fun createListing(userId: String, title: String, description: String?, price: Long, clientId: String? = null): PulseResult<MarketListingDto> =
        post(
            "/api/hub/market",
            buildJsonObject {
                put("userId", userId)
                put("title", title)
                if (!description.isNullOrBlank()) put("description", description)
                put("price", price)
                // Section 11 item 4: durable creation identity (lost-ACK replay).
                if (clientId != null) put("clientId", clientId)
            },
        ) {
            val receipt = PulseJson.decodeFromString(app.pulse.protocol.MarketListingEnvelopeDto.serializer(), it)
            require(receipt.marketVersion == 1 && receipt.userId == userId) { "Listing ownership was not confirmed." }
            if (clientId != null && receipt.clientId != clientId) throw kotlinx.serialization.SerializationException("Creation receipt was not confirmed; retry the same instructions")
            receipt.listing.also { row ->
                requireMarketListing(row, userId)
                require(row.mine && row.status == "open" && row.title == title.trim() && row.price == price) { "Listing details were not confirmed." }
            }
        }

    /** POST /api/hub/market/{id}/buy { userId } → { ok, wallet } (atomic escrow-less debit/credit). */
    suspend fun buyListing(listingId: String, userId: String): PulseResult<MarketBuyResultDto> =
        post("/api/hub/market/" + java.net.URLEncoder.encode(listingId, "UTF-8") + "/buy", jsonOf("userId" to userId)) {
            requireWalletAck(it, userId)
            val result = PulseJson.decodeFromString(MarketBuyResultDto.serializer(), it)
            if (result.marketVersion != 1 || result.userId != userId || result.listingId != listingId || !result.ok) throw kotlinx.serialization.SerializationException("Purchase was not confirmed; refresh the market before retrying")
            result
        }

    /** GET /api/hub/logs?limit=&kind= → { logs } desc; `meta` stays a raw JSON string. */
    suspend fun hubLogs(userId: String, limit: Int = 60, kind: String? = null): PulseResult<HubLogsPageDto> {
        val q = StringBuilder("?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") + "&limit=$limit")
        if (!kind.isNullOrBlank()) q.append("&kind=").append(java.net.URLEncoder.encode(kind, "UTF-8"))
        return get("/api/hub/logs$q") {
            PulseJson.decodeFromString(HubLogsPageDto.serializer(), it).also { page ->
                require(page.activityVersion == 1 && page.userId == userId && page.logs.all { row -> row.user?.id == userId }) {
                    "Private activity could not be verified. Update the gateway before retrying."
                }
            }
        }
    }

    private fun requireAppIdentity(version: Int, app: String, owner: String, expectedApp: String, expectedOwner: String) {
        require(version == 1 && app == expectedApp && owner == expectedOwner) { "App response was not confirmed for this account. Update the gateway before retrying." }
    }
    private fun requireInstallState(installed: Boolean, status: String?, count: Int) {
        require(count >= 0 && if (installed) status == "connected" && count > 0 else status == null) { "Connection state was not confirmed." }
    }
    private fun requireAppCommunity(row: AppCommunityDto, appId: String, userId: String) {
        requireAppIdentity(row.appVersion, row.appId, row.userId, appId, userId)
        val room = row.conversation
        require(row.memberCount >= 0)
        if (room == null) { require(!row.joined && row.memberCount == 0L); return }
        require(room.id.isNotBlank() && room.isGroup && room.myDraft == null && room.inviteCode == null)
        require(room.members.all { it.id.isNotBlank() } && room.members.map { it.id }.distinct().size == room.members.size)
        require(if (row.joined) room.members.size.toLong() == row.memberCount && room.members.any { it.id == userId } else room.members.isEmpty()) {
            "Community membership was not confirmed."
        }
    }

    /** GET /api/hub/apps/{appId}/install?userId= - appId is the numeric matrix id as a string. */
    suspend fun appInstallState(appId: String, userId: String): PulseResult<AppInstallStateDto> =
        get("/api/hub/apps/" + java.net.URLEncoder.encode(appId, "UTF-8") + "/install?userId=" + java.net.URLEncoder.encode(userId, "UTF-8")) {
            PulseJson.decodeFromString(AppInstallStateDto.serializer(), it).also { row ->
                requireAppIdentity(row.appVersion, row.appId, row.userId, appId, userId)
                requireInstallState(row.installed, row.status, row.installs)
                if (row.installed) java.time.Instant.parse(requireNotNull(row.installedAt))
                require(row.installers.size <= 6 && row.installers.size <= row.installs && row.installers.all { person -> person.id.isNotBlank() } && row.installers.map { person -> person.id }.distinct().size == row.installers.size)
            }
        }

    /** Section 11 item 6 - ONE request for the whole catalog:
     *  GET /api/hub/apps/installs?userId= → { appVersion:2, userId, installsRev, apps }. */
    suspend fun appInstallsBatch(userId: String): PulseResult<AppInstallsBatchDto> =
        get("/api/hub/apps/installs?userId=" + java.net.URLEncoder.encode(userId, "UTF-8")) {
            PulseJson.decodeFromString(AppInstallsBatchDto.serializer(), it).also { page ->
                require(page.appVersion == 2 && page.userId == userId && page.apps.map { row -> row.appId }.distinct().size == page.apps.size) {
                    "Catalog connections could not be verified. Update the gateway before retrying."
                }
                page.apps.forEach { row ->
                    require(row.appId.isNotBlank() && (row.installed || row.installedAt == null)) {
                        "Catalog connections could not be verified. Update the gateway before retrying."
                    }
                    if (row.installedAt != null) java.time.Instant.parse(row.installedAt)
                }
            }
        }

    /** POST /api/hub/apps/{appId}/install { userId, clientId? } - idempotent connect.
     *  Section 11 item 8: the per-app snapshot may carry installsRev/replayed;
     *  a replayed receipt is an ACKNOWLEDGEMENT of the same identity and
     *  decodes like a fresh one (never a validation failure). */
    suspend fun installApp(appId: String, userId: String, clientId: String? = null): PulseResult<AppInstallResultDto> =
        post("/api/hub/apps/" + java.net.URLEncoder.encode(appId, "UTF-8") + "/install", jsonOf("userId" to userId, "clientId" to clientId)) {
            PulseJson.decodeFromString(AppInstallResultDto.serializer(), it).also { row ->
                requireAppIdentity(row.appVersion, row.appId, row.userId, appId, userId)
                requireInstallState(row.installed, row.status, row.installs)
                require(row.installed == true) { "Connection change was not confirmed." }
            }
        }

    /** DELETE /api/hub/apps/{appId}/install { userId, clientId? } - hard remove.
     *  Same replay tolerance as the connect route (Section 11 item 8). */
    suspend fun uninstallApp(appId: String, userId: String, clientId: String? = null): PulseResult<AppInstallResultDto> =
        deleteWithJson("/api/hub/apps/" + java.net.URLEncoder.encode(appId, "UTF-8") + "/install", jsonOf("userId" to userId, "clientId" to clientId)) {
            PulseJson.decodeFromString(AppInstallResultDto.serializer(), it).also { row ->
                requireAppIdentity(row.appVersion, row.appId, row.userId, appId, userId)
                requireInstallState(row.installed, row.status, row.installs)
                require(row.installed == false) { "Connection change was not confirmed." }
            }
        }

    /** GET /api/hub/apps/{appId}/community?userId= → { conversation|null, memberCount, joined }. */
    suspend fun appCommunity(appId: String, userId: String): PulseResult<AppCommunityDto> =
        get("/api/hub/apps/" + java.net.URLEncoder.encode(appId, "UTF-8") + "/community?userId=" + java.net.URLEncoder.encode(userId, "UTF-8")) {
            PulseJson.decodeFromString(AppCommunityDto.serializer(), it).also { row -> requireAppCommunity(row, appId, userId) }
        }

    /** POST /api/hub/apps/{appId}/community { userId } - auto-provisions the group; founder = admin. */
    suspend fun joinAppCommunity(appId: String, userId: String): PulseResult<AppCommunityDto> =
        post("/api/hub/apps/" + java.net.URLEncoder.encode(appId, "UTF-8") + "/community", jsonOf("userId" to userId)) {
            PulseJson.decodeFromString(AppCommunityDto.serializer(), it).also { row ->
                requireAppCommunity(row, appId, userId)
                require(row.joined && row.conversation != null) { "Community membership was not confirmed." }
            }
        }

    // REM-A group governance (web group-info-sheet parity)

    /**
     * PATCH /api/conversations/{id} { requesterId, name?/broadcast?/photo?/screenPrivacy? }
     * Group meta changes - name/broadcast/photo are ADMIN-only server-side,
     * screenPrivacy is any-participant. → { conversation: ConversationDetail }.
     */
    suspend fun patchReviewedGroupMetadata(room: String, owner: String, field: String, previous: JsonPrimitive,
        current: JsonPrimitive): PulseResult<ConversationSummaryDto> =
        patch("/api/conversations/$room", buildJsonObject {
            put("requesterId", owner)
            put(if (field == "name") "expectedName" else "expectedBroadcast", previous)
            put(field, current)
        }) { raw ->
            val root = requireNotNull(PulseJson.parseToJsonElement(raw) as? JsonObject)
            val confirmation = requireNotNull(root["groupMetadataReceipt"] as? JsonObject)
            val body = requireNotNull(root["conversation"] as? JsonObject)
            val summary = PulseJson.decodeFromJsonElement(ConversationSummaryDto.serializer(), body)
            check(confirmation["version"] == JsonPrimitive(1) && confirmation["ownerId"] == JsonPrimitive(owner) &&
                confirmation["roomId"] == JsonPrimitive(room) && confirmation["field"] == JsonPrimitive(field) &&
                confirmation["previous"] == previous && confirmation["current"] == current && summary.id == room &&
                summary.isGroup && summary.members.any { it.id == owner && it.role == "admin" } &&
                body[if (field == "name") "name" else "broadcastMode"] == current) {
                "The confirmed setting did not match this account and group."
            }
            summary
        }

    suspend fun patchReviewedGroupPhoto(room: String, owner: String, expected: String, selected: String): PulseResult<ConversationSummaryDto> =
        patch("/api/conversations/$room", buildJsonObject {
            put("requesterId", owner); put("expectedPhoto", expected); put("photo", selected)
        }) { raw ->
            val root = PulseJson.parseToJsonElement(raw) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Group photo was not confirmed.")
            val scope = root["groupPhotoReceipt"] as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Group photo receipt is missing.")
            val row = root["conversation"] as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Group photo detail is missing.")
            val summary = PulseJson.decodeFromJsonElement(ConversationSummaryDto.serializer(), row)
            check(scope["version"] == JsonPrimitive(1) && scope["ownerId"] == JsonPrimitive(owner) &&
                scope["roomId"] == JsonPrimitive(room) && scope["previous"] == JsonPrimitive(expected) &&
                scope["current"] == JsonPrimitive(selected) && summary.id == room && summary.isGroup &&
                summary.photo == selected && summary.members.any { it.id == owner }) { "Group photo did not match this request." }
            summary
        }

    suspend fun patchConversation(
        conversationId: String,
        requesterId: String,
        name: String? = null,
        broadcast: Boolean? = null,
        photo: String? = null,
        screenPrivacy: Boolean? = null,
    ): PulseResult<ConversationSummaryDto> =
        patch(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8"),
            buildJsonObject {
                put("requesterId", requesterId)
                if (name != null) put("name", name)
                if (broadcast != null) put("broadcast", broadcast)
                if (photo != null) put("photo", photo)
                if (screenPrivacy != null) put("screenPrivacy", screenPrivacy)
            },
        ) {
            val fields = PulseJson.parseToJsonElement(it).unwrapOrRoot("conversation") as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Room settings detail is missing")
            PulseJson.decodeFromString(
                ConversationSummaryDto.serializer(),
                fields.toString(),
            ).also { result ->
                if (result.id != conversationId || result.members.none { member -> member.id == requesterId } ||
                    ((name != null || photo != null || broadcast != null) && !result.isGroup) ||
                    (name != null && ((fields["name"] as? JsonPrimitive)?.isString != true || result.name.isNullOrBlank())) ||
                    (photo != null && (!fields.containsKey("photo") ||
                        (fields["photo"] != JsonNull && (fields["photo"] as? JsonPrimitive)?.isString != true))) ||
                    (broadcast != null && result.broadcastMode == null) ||
                    (screenPrivacy != null && result.screenPrivacy == null)) {
                    throw kotlinx.serialization.SerializationException("Room settings were not confirmed")
                }
            }
        }

    /** POST /api/conversations/{id}/members { requesterId, userIds[] } - admin-only add. */
    suspend fun addMembers(conversationId: String, requesterId: String, userIds: List<String>): PulseResult<MembersAddedDto> =
        post(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/members",
            buildJsonObject {
                put("requesterId", requesterId)
                if (conversationId.startsWith("g_")) put("reviewVersion", 1)
                put("userIds", kotlinx.serialization.json.JsonArray(userIds.map { kotlinx.serialization.json.JsonPrimitive(it) }))
            },
        ) {
            val body = PulseJson.parseToJsonElement(it) as? JsonObject
            val result = PulseJson.decodeFromString(MembersAddedDto.serializer(), it)
            if (body?.get("added") !is JsonArray || result.added.distinct().size != result.added.size ||
                result.added.any { id -> id !in userIds }) {
                throw kotlinx.serialization.SerializationException("Member additions were not confirmed")
            }
            if (conversationId.startsWith("g_")) {
                val root = requireNotNull(body)
                val proof = requireNotNull(root["groupTransition"] as? JsonObject)
                val summary = root["conversation"] as? JsonObject
                val planned = proof["requested"] as? JsonArray
                val observed = (summary?.get("members") as? JsonArray).orEmpty()
                    .mapNotNull { ((it as? JsonObject)?.get("id") as? JsonPrimitive)?.content }.toSet()
                check(root["ok"] == JsonPrimitive(true) && proof["version"] == JsonPrimitive(1) &&
                    proof["operation"] == JsonPrimitive("add") && proof["ownerId"] == JsonPrimitive(requesterId) &&
                    proof["roomId"] == JsonPrimitive(conversationId) && proof["added"] == root["added"] &&
                    planned == JsonArray(userIds.map { JsonPrimitive(it) }) && summary?.get("id") == JsonPrimitive(conversationId) &&
                    requesterId in observed && userIds.all { it in observed }) { "Member additions did not match this group and selection." }
            }
            result
        }

    /** PATCH /api/conversations/{id}/members { requesterId, userId, role } - promote/demote (admin-only). */
    suspend fun setMemberRole(conversationId: String, requesterId: String, userId: String, role: String): PulseResult<Unit> =
        patch(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/members",
            jsonOf("requesterId" to requesterId, "userId" to userId, "role" to role),
        )

    /**
     * PATCH /api/conversations/{id}/members/{userId} { requesterId, action } -
     * the same promote/demote contract on the member-scoped path (the web
     * group-info sheet uses THIS route; both exist server-side).
     */
    suspend fun promoteDemote(conversationId: String, requesterId: String, userId: String, promote: Boolean): PulseResult<ConversationSummaryDto> =
        patch(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/members/" +
                java.net.URLEncoder.encode(userId, "UTF-8"),
            jsonOf("requesterId" to requesterId, "action" to if (promote) "promote" else "demote"),
        ) {
            PulseJson.decodeFromString(
                ConversationSummaryDto.serializer(),
                PulseJson.parseToJsonElement(it).unwrapOrRoot("conversation").toString(),
            ).also { result ->
                if (result.id != conversationId) throw kotlinx.serialization.SerializationException("Role response belongs to another room")
            }
        }

    suspend fun reviewedGroupMemberChange(room: String, owner: String, member: String, previous: String, next: String?): PulseResult<Unit> {
        val base = "/api/conversations/" + java.net.URLEncoder.encode(room, "UTF-8") + "/members/" +
            java.net.URLEncoder.encode(member, "UTF-8")
        val body = buildJsonObject {
            put("requesterId", owner)
            put("expectedRole", previous)
            if (next != null) put("role", next)
        }
        val verify: (String) -> Unit = { raw ->
            val root = PulseJson.parseToJsonElement(raw) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("The membership change could not be confirmed.")
            val receipt = root["memberChange"] as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("The membership receipt is missing.")
            check(root["ok"] == JsonPrimitive(true) && receipt["version"] == JsonPrimitive(1) &&
                receipt["ownerId"] == JsonPrimitive(owner) && receipt["roomId"] == JsonPrimitive(room) &&
                receipt["memberId"] == JsonPrimitive(member) && receipt["previousRole"] == JsonPrimitive(previous) &&
                receipt["active"] == JsonPrimitive(next != null) && receipt["role"] == JsonPrimitive(next.orEmpty())) {
                "The response did not match the reviewed member change."
            }
        }
        return if (next == null) deleteWithJson(base, body, verify) else patch(base, body, verify)
    }

    /** DELETE /api/conversations/{id}/members/{userId} { requesterId } - kick a NON-admin member. */
    suspend fun kickMember(conversationId: String, requesterId: String, userId: String): PulseResult<GroupMutationAckDto> =
        deleteWithJson(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/members/" +
                java.net.URLEncoder.encode(userId, "UTF-8"),
            jsonOf("requesterId" to requesterId),
        ) {
            PulseJson.decodeFromString(GroupMutationAckDto.serializer(), it).also { result ->
                if (!result.ok) throw kotlinx.serialization.SerializationException("Membership change was not confirmed")
            }
        }

    /**
     * DELETE /api/conversations/{id}/members { requesterId } - LEAVE group.
     * Self-removal path with last-admin succession; kicking yourself on the
     * member-scoped route is a 400 with a "Leave group" pointer (web parity).
     */
    suspend fun leaveGroup(conversationId: String, requesterId: String): PulseResult<GroupMutationAckDto> =
        deleteWithJson(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/members",
            buildJsonObject {
                put("requesterId", requesterId)
                if (conversationId.startsWith("g_")) put("reviewVersion", 1)
            },
        ) { raw ->
            val result = PulseJson.decodeFromString(GroupMutationAckDto.serializer(), raw)
            check(result.ok) { "Leaving the group could not be confirmed." }
            if (conversationId.startsWith("g_")) {
                val body = requireNotNull(PulseJson.parseToJsonElement(raw) as? JsonObject)
                val proof = requireNotNull(body["groupTransition"] as? JsonObject)
                check(proof["version"] == JsonPrimitive(1) && proof["operation"] == JsonPrimitive("leave") &&
                    proof["ownerId"] == JsonPrimitive(requesterId) && proof["roomId"] == JsonPrimitive(conversationId) &&
                    proof["memberId"] == JsonPrimitive(requesterId) && proof["active"] == JsonPrimitive(false) &&
                    result.remainingMembers in 0..249 && body["remainingMembers"] == JsonPrimitive(result.remainingMembers) &&
                    (result.promotedUserId == null || result.promotedUserId != requesterId)) {
                    "The departure did not match the reviewed account and group."
                }
            }
            result
        }

    /** POST /api/conversations/{id}/invite { requesterId, regenerate? } - admin-only lazy create/regenerate. */
    suspend fun createInvite(conversationId: String, requesterId: String, regenerate: Boolean, reviewedCode: String? = null): PulseResult<InviteCodeDto> =
        post(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/invite",
            buildJsonObject {
                put("requesterId", requesterId); put("regenerate", regenerate)
                if (conversationId.startsWith("g_") && reviewedCode != null) put("expectedCode", reviewedCode)
            },
        ) {
            val result = PulseJson.decodeFromString(InviteCodeDto.serializer(), it)
            val code = app.pulse.core.link.PulseDeepLink.inviteCode(result.inviteCode)
                ?.takeIf { normalized -> result.inviteCode.trim().equals(normalized, ignoreCase = true) }
                ?: throw kotlinx.serialization.SerializationException("Invite link was not confirmed")
            if (conversationId.startsWith("g_")) {
                check(result.inviteVersion == 1 && result.ownerId == requesterId && result.conversationId == conversationId &&
                    result.inviteExpiresAt?.let { date -> runCatching { java.time.Instant.parse(date) }.isSuccess } == true) {
                    "The group invite receipt did not match this account and group."
                }
            }
            result.copy(inviteCode = code)
        }

    suspend fun revokeReviewedGroupInvite(room: String, owner: String, code: String): PulseResult<Unit> =
        deleteWithJson("/api/conversations/$room/invite", jsonOf("requesterId" to owner, "expectedCode" to code)) { raw ->
            val receipt = PulseJson.parseToJsonElement(raw) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Invite revocation could not be confirmed.")
            check(receipt["inviteVersion"] == JsonPrimitive(1) && receipt["ownerId"] == JsonPrimitive(owner) &&
                receipt["conversationId"] == JsonPrimitive(room) && receipt["ok"] == JsonPrimitive(true) &&
                receipt["revoked"] == JsonPrimitive(true)) { "Invite revocation did not match this group." }
        }

    /** PATCH /api/conversations/{id}/disappearing { userId, ttlSeconds } - any participant; presets 0/1d/7d/30d. */
    suspend fun setDisappearingTtl(conversationId: String, userId: String, ttlSeconds: Int,
        reviewed: app.pulse.domain.model.RoomTimerReview): PulseResult<ConversationSummaryDto> =
        patch(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/disappearing",
            buildJsonObject {
                put("userId", userId); put("ttlSeconds", ttlSeconds)
                reviewed.revision?.let {
                    put("expectedTtlSeconds", reviewed.seconds)
                    put("expectedTtlRevision", it)
                }
            },
        ) {
            val raw = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Missing room timer response")
            val result = PulseJson.decodeFromString(
                ConversationSummaryDto.serializer(), raw.unwrapOrRoot("conversation").toString(),
            )
            val revision = reviewed.revision
            val accepted = raw["timerReceipt"] as? JsonObject
            val next = revision?.takeIf { it >= 0 && it < Long.MAX_VALUE }?.let { it + if (ttlSeconds == reviewed.seconds) 0 else 1 }
            if (result.id != conversationId || result.members.none { member -> member.id == userId } ||
                result.ttlSeconds != ttlSeconds ||
                (revision != null && (next == null || result.ttlRevision != next ||
                    accepted == null || accepted["version"] != JsonPrimitive(1) ||
                    accepted["conversationId"] != JsonPrimitive(conversationId) || accepted["userId"] != JsonPrimitive(userId) ||
                    accepted["previousTtlSeconds"] != JsonPrimitive(reviewed.seconds) ||
                    accepted["previousTtlRevision"] != JsonPrimitive(revision) ||
                    accepted["ttlSeconds"] != JsonPrimitive(ttlSeconds) || accepted["ttlRevision"] != JsonPrimitive(next)))) {
                throw kotlinx.serialization.SerializationException("Disappearing-message setting was not confirmed. Refresh room info.")
            }
            result
        }

    /** PATCH /api/conversations/{id}/slow-mode { userId, seconds } - admin-only; presets 0/5/10/30/60/300. */
    suspend fun setSlowMode(conversationId: String, userId: String, seconds: Int, expectedSeconds: Int? = null): PulseResult<SlowModeAckDto> =
        patch(
            "/api/conversations/" + roomReadPath(conversationId) + "/slow-mode",
            buildJsonObject {
                put("userId", userId)
                put("seconds", seconds)
                if (expectedSeconds != null) put("expectedSeconds", expectedSeconds)
            },
        ) {
            val body = PulseJson.parseToJsonElement(it) as? JsonObject
                ?: throw kotlinx.serialization.SerializationException("Missing slow-mode response")
            val result = PulseJson.decodeFromString(SlowModeAckDto.serializer(), it)
            if (!result.ok || body["slowModeSeconds"] != JsonPrimitive(seconds) ||
                (expectedSeconds != null && (body["slowModeReceiptVersion"] != JsonPrimitive(1) ||
                    body["conversationId"] != JsonPrimitive(conversationId) || body["userId"] != JsonPrimitive(userId) ||
                    body["previousSeconds"] != JsonPrimitive(expectedSeconds)))) {
                throw kotlinx.serialization.SerializationException("Slow-mode setting was not confirmed")
            }
            result
        }

    // REM-A scheduled sends (F-MS-18)

    private fun scheduledScope(text: String, owner: String, room: String? = null): JsonObject {
        val root = PulseJson.parseToJsonElement(text) as? JsonObject ?: error("Scheduled response is missing.")
        val user = root["userId"] as? JsonPrimitive
        val conversation = root["conversationId"] as? JsonPrimitive
        require(root["scheduleVersion"]?.toString() == "1" && owner.isNotBlank() && user?.isString == true && user.content == owner &&
            conversation?.isString == true && conversation.content.isNotBlank() && (room == null || conversation.content == room)) {
            "Scheduled-message ownership was not confirmed."
        }
        return root
    }
    private fun validateScheduled(row: ScheduledItemDto, room: String) {
        require(row.id.isNotBlank() && row.conversationId == room && row.content.isNotBlank() && row.sentAt == null &&
            runCatching { java.time.Instant.parse(row.scheduledAt) }.isSuccess &&
            (row.cancelledAt == null || runCatching { java.time.Instant.parse(row.cancelledAt) }.isSuccess)) { "Invalid scheduled message." }
    }
    /** Complete-or-error scan; never publish the old endpoint's silently truncated first 50 rows. */
    suspend fun scheduledMessages(conversationId: String, userId: String, current: () -> Boolean = { true }): PulseResult<ScheduledPageDto> {
        val rows = mutableListOf<ScheduledItemDto>()
        val ids = mutableSetOf<String>(); val cursors = mutableSetOf<String>()
        var cursor: String? = null
        var characters = 0
        repeat(100) {
            if (!current()) throw kotlinx.coroutines.CancellationException("Schedule session changed")
            val path = "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") +
                "/scheduled?userId=" + java.net.URLEncoder.encode(userId, "UTF-8") +
                (cursor?.let { "&cursor=" + java.net.URLEncoder.encode(it, "UTF-8") } ?: "")
            when (val result = get(path, fresh = true) { text ->
                characters += text.length
                require(characters <= 4 * 1024 * 1024) { "Scheduled list is too large to confirm safely." }
                val root = scheduledScope(text, userId, conversationId)
                require(root["items"] is JsonArray && root["hasMore"]?.toString() in setOf("true", "false")) { "Scheduled list is incomplete." }
                val page = PulseJson.decodeFromString(ScheduledPageDto.serializer(), text)
                require(page.items.size <= 50) { "Scheduled page exceeded its limit." }
                page.items.forEach { validateScheduled(it, conversationId) }
                val more = root["hasMore"]?.toString() == "true"
                val next = root["nextCursor"] as? JsonPrimitive
                require(if (more) next?.isString == true && next.content.isNotBlank() && page.items.isNotEmpty() else root["nextCursor"] == kotlinx.serialization.json.JsonNull) {
                    "Scheduled list cursor was not confirmed."
                }
                page.items to if (more) next?.content else null
            }) {
                is PulseResult.Failure -> return result
                is PulseResult.Success -> {
                    if (!current()) throw kotlinx.coroutines.CancellationException("Schedule session changed")
                    val (page, next) = result.value
                    if (page.any { !ids.add(it.id) } || (next != null && !cursors.add(next))) {
                        return PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "Scheduled list changed while loading. Retry.")
                    }
                    rows.addAll(page)
                    if (next == null) return PulseResult.Success(ScheduledPageDto(items = rows))
                    cursor = next
                }
            }
        }
        return PulseResult.Failure(PulseResult.Failure.Kind.SERVER, "Scheduled list exceeded the safe page limit. No partial list was applied.")
    }

    suspend fun scheduleMessage(conversationId: String, senderId: String, content: String, scheduledAtIso: String, clientId: String): PulseResult<ScheduledItemDto> =
        post("/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/scheduled/create-v2",
            jsonOf("senderId" to senderId, "content" to content, "scheduledAt" to scheduledAtIso, "clientId" to clientId)) {
            val root = scheduledScope(it, senderId, conversationId)
            val echoed = root["clientId"] as? JsonPrimitive
            require(echoed?.isString == true && echoed.content == clientId && root["replayed"]?.toString() in setOf("true", "false")) {
                "Scheduled request identity was not confirmed. Retry the same details."
            }
            val item = root["item"] as? JsonObject ?: error("Scheduled message was not confirmed.")
            PulseJson.decodeFromString(ScheduledItemDto.serializer(), item.toString()).also { row ->
                validateScheduled(row, conversationId)
                require(row.content == content.trim() && row.cancelledAt == null && row.cancelledReason == null &&
                    java.time.Instant.parse(row.scheduledAt).toEpochMilli() == java.time.Instant.parse(scheduledAtIso).toEpochMilli()) {
                    "The requested scheduled message was not confirmed."
                }
            }
        }

    suspend fun cancelScheduled(scheduledId: String, requesterId: String): PulseResult<OkDto> =
        deleteWithJson("/api/scheduled/" + java.net.URLEncoder.encode(scheduledId, "UTF-8"), jsonOf("requesterId" to requesterId)) {
            val root = scheduledScope(it, requesterId)
            require(root["ok"]?.toString() == "true" && root["cancelled"]?.toString() == "true" &&
                (root["scheduledId"] as? JsonPrimitive)?.content == scheduledId) { "Scheduled cancellation was not confirmed." }
            OkDto(ok = true)
        }

    // R2-A round-2 parity (automations · webhooks · AI recap · per-viewer privacy)
    // Section 12 widened the two lists onto the paged envelope (limit/cursor,
    // revision, page) and put every mutation on the durable clientId identity
    // (create/delete/rotate), including the webhook capability rotation.

    /** GET /api/conversations/{id}/automations?userId=&limit=&cursor= -
     * participant-only rows, createdAt DESC, id DESC; `limit` is 1..200 and
     * `cursor` ("epochMs.id") is the opaque continuation. Both are omitted
     * for the legacy first-page call. */
    suspend fun automations(conversationId: String, userId: String, cursor: String? = null, limit: Int? = null): PulseResult<AutomationsPageDto> {
        var query = "?userId=" + java.net.URLEncoder.encode(userId, "UTF-8")
        if (limit != null) query += "&limit=" + limit.coerceIn(1, 200)
        if (!cursor.isNullOrBlank()) query += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        return get(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/automations$query",
        ) {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject ?: error("Automation list is missing.")
            require(root["automations"] is JsonArray) { "Automation list was not confirmed." }
            (root["automations"] as JsonArray).forEach { row ->
                require((row as? JsonObject)?.get("enabled")?.toString() in setOf("true", "false")) { "Automation state was not confirmed." }
            }
            PulseJson.decodeFromString(AutomationsPageDto.serializer(), it).also { page ->
                require(page.automations.map { it.id }.distinct().size == page.automations.size)
                page.automations.forEach { row -> requireAutomation(row); require(row.conversationId == conversationId) }
                // hasMore implies a continuation (scheduled-list walk contract).
                page.page?.let { pageMeta ->
                    require((pageMeta.nextCursor != null) == pageMeta.hasMore) { "Automation cursor must match hasMore." }
                }
            }
        }
    }

    /** POST /api/conversations/{id}/automations { userId, trigger, reply, clientId? }
     * - admin-only → 201 { automation, revision, replayed? }; with the Section 12
     * journaled clientId a lost-ACK retry replays the SAME rule. */
    suspend fun createAutomation(conversationId: String, userId: String, trigger: String, reply: String, clientId: String? = null): PulseResult<AutomationEnvelopeDto> =
        post(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/automations",
            jsonOf("userId" to userId, "trigger" to trigger, "reply" to reply, "clientId" to clientId),
        ) {
            confirmedAutomation(it).also { receipt ->
                val row = receipt.automation
                require(row.conversationId == conversationId && row.trigger == trigger.trim() && row.reply == reply.trim() && row.enabled) { "Automation creation was not confirmed." }
                confirmedReplayReceipt(it, clientId)
            }
        }

    /** PATCH /api/automations/{id} { userId, enabled?/trigger?/reply? } - admin-only → { automation, revision }. */
    suspend fun patchAutomation(automationId: String, userId: String, enabled: Boolean?, trigger: String?, reply: String? = null): PulseResult<AutomationEnvelopeDto> =
        patch(
            "/api/automations/" + java.net.URLEncoder.encode(automationId, "UTF-8"),
            buildJsonObject {
                put("userId", userId)
                if (enabled != null) put("enabled", enabled)
                if (trigger != null) put("trigger", trigger)
                if (reply != null) put("reply", reply)
            },
        ) {
            confirmedAutomation(it).also { receipt ->
                val row = receipt.automation
                require(row.id == automationId && (enabled == null || row.enabled == enabled) && (trigger == null || row.trigger == trigger.trim()) &&
                    (reply == null || row.reply == reply.trim())) { "Automation changes were not confirmed." }
            }
        }

    /** DELETE /api/automations/{id} { userId, clientId? } - admin-only →
     * { ok, deleted, automationId, userId, revision, replayed? }; the lost-ACK
     * retry with the same clientId replays the SAME verdict even though the
     * row is gone. */
    suspend fun deleteAutomation(automationId: String, userId: String, clientId: String? = null): PulseResult<OkDto> =
        deleteWithJson(
            "/api/automations/" + java.net.URLEncoder.encode(automationId, "UTF-8"),
            jsonOf("userId" to userId, "clientId" to clientId),
        ) { text ->
            confirmedControlDeletion(text, userId, "automationId", automationId).also { confirmedReplayReceipt(text, clientId) }
        }

    /** GET /api/webhooks?conversationId=&requesterId=&limit=&cursor= - admins
     * only; contains posting credentials. Order: createdAt ASC; paging follows
     * the shared keyed envelope (legacy call = first page). */
    suspend fun webhooks(conversationId: String, requesterId: String, cursor: String? = null, limit: Int? = null): PulseResult<WebhooksPageDto> {
        var query = "?conversationId=" + java.net.URLEncoder.encode(conversationId, "UTF-8") +
            "&requesterId=" + java.net.URLEncoder.encode(requesterId, "UTF-8")
        if (limit != null) query += "&limit=" + limit.coerceIn(1, 200)
        if (!cursor.isNullOrBlank()) query += "&cursor=" + java.net.URLEncoder.encode(cursor, "UTF-8")
        return get("/api/webhooks$query") {
            val root = PulseJson.parseToJsonElement(it) as? JsonObject
            require(root?.get("webhooks") is JsonArray) { "Webhook list was not confirmed." }
            PulseJson.decodeFromString(WebhooksPageDto.serializer(), it).also { page ->
                page.webhooks.forEach { row -> requireWebhook(row) }
                require(page.webhooks.map { it.id }.distinct().size == page.webhooks.size)
                page.page?.let { pageMeta ->
                    require((pageMeta.nextCursor != null) == pageMeta.hasMore) { "Webhook cursor must match hasMore." }
                }
            }
        }
    }

    /** POST /api/webhooks { conversationId, name, requesterId, clientId? } -
     * admin-only → 201 WebhookDTO + replayed? (bare DTO, no envelope). */
    suspend fun createWebhook(conversationId: String, name: String, requesterId: String, clientId: String? = null): PulseResult<WebhookMutationDto> =
        post(
            "/api/webhooks",
            jsonOf("conversationId" to conversationId, "name" to name, "requesterId" to requesterId, "clientId" to clientId),
        ) {
            PulseJson.decodeFromString(WebhookMutationDto.serializer(), it).also { row ->
                requireWebhookMutation(row)
                require(row.name == name.trim() && row.createdBy == requesterId) { "Webhook creation was not confirmed." }
                confirmedReplayReceipt(it, clientId)
            }
        }

    /** Section 12 item 7 - PATCH /api/webhooks/{token} { requesterId, clientId? }
     * - CAPABILITY ROTATION: the server mints a fresh token and the old ingest
     * URL dies immediately (404). A lost-ACK retry carries the OLD token and
     * replays the SAME fresh token (replayed=true). */
    suspend fun rotateWebhook(token: String, requesterId: String, clientId: String? = null): PulseResult<WebhookMutationDto> =
        patch(
            "/api/webhooks/" + java.net.URLEncoder.encode(token, "UTF-8"),
            jsonOf("requesterId" to requesterId, "clientId" to clientId),
        ) {
            PulseJson.decodeFromString(WebhookMutationDto.serializer(), it).also { row ->
                requireWebhookMutation(row)
                require(row.token != token) { "Webhook rotation was not confirmed." }
                confirmedReplayReceipt(it, clientId)
            }
        }

    /** DELETE /api/webhooks/{token} { requesterId, clientId? } - admin-only →
     * { ok, deleted, token, userId, revision, replayed? }; the lost-ACK retry
     * replays the SAME verdict even though the row is gone. */
    suspend fun deleteWebhook(token: String, requesterId: String, clientId: String? = null): PulseResult<OkDto> =
        deleteWithJson(
            "/api/webhooks/" + java.net.URLEncoder.encode(token, "UTF-8"),
            jsonOf("requesterId" to requesterId, "clientId" to clientId),
        ) { text ->
            confirmedControlDeletion(text, requesterId, "token", token).also { confirmedReplayReceipt(text, clientId) }
        }

    private fun requireAutomation(row: app.pulse.protocol.AutomationDto) {
        require(row.id.isNotBlank() && row.conversationId.isNotBlank() && row.trigger.length in 2..40 && row.reply.length in 1..500 && row.hits >= 0) {
            "Invalid automation response."
        }
    }
    private fun confirmedAutomation(text: String): AutomationEnvelopeDto {
        val row = (PulseJson.parseToJsonElement(text) as? JsonObject)?.get("automation") as? JsonObject
        require(row != null && row["enabled"]?.toString() in setOf("true", "false")) { "Automation state was not confirmed." }
        return PulseJson.decodeFromString(AutomationEnvelopeDto.serializer(), text).also { requireAutomation(it.automation) }
    }
    private fun requireWebhook(row: WebhookDto) {
        require(row.id.isNotBlank() && row.name.isNotBlank() && row.token.isNotBlank() && row.createdBy.isNotBlank() && row.url == "/api/webhooks/${row.token}") {
            "Invalid webhook response."
        }
    }

    /** Section 12 - create/rotate receipts carry the whole webhook row (bare
     * DTO); the ingest URL always pairs with the (possibly fresh) token. */
    private fun requireWebhookMutation(row: WebhookMutationDto) {
        require(row.id.isNotBlank() && row.name.isNotBlank() && row.token.isNotBlank() && row.createdBy.isNotBlank() && row.url == "/api/webhooks/${row.token}") {
            "Invalid webhook response."
        }
    }

    /** Section 12 - a journaled clientId obliges the receipt to carry the
     * replay flag (false on first delivery, true on a lost-ACK retry); a
     * missing flag means the server did not honour the identity. */
    private fun confirmedReplayReceipt(text: String, clientId: String?) {
        if (clientId == null) return
        val root = PulseJson.parseToJsonElement(text) as? JsonObject
        require(root?.get("replayed") in listOf(JsonPrimitive(true), JsonPrimitive(false))) {
            "The mutation receipt was not confirmed; keep the same retry identity."
        }
    }

    private fun confirmedControlDeletion(text: String, owner: String, field: String, target: String): OkDto {
        val root = PulseJson.parseToJsonElement(text) as? JsonObject ?: error("Deletion receipt is missing.")
        require(root["ok"]?.toString() == "true" && root["deleted"]?.toString() == "true" &&
            root["userId"] == JsonPrimitive(owner) && root[field] == JsonPrimitive(target)) { "Deletion was not confirmed." }
        return OkDto(ok = true)
    }

    /** POST /api/ai/recap { userId, conversationId } - LLM summary of the last ~30 messages. */
    suspend fun aiRecap(userId: String, conversationId: String): PulseResult<AiRecapDto> =
        post(
            "/api/ai/recap",
            jsonOf("userId" to userId, "conversationId" to conversationId),
            timeoutMillis = RECAP_TIMEOUT_MS,
        ) { PulseJson.decodeFromString(AiRecapDto.serializer(), it) }

    /**
     * PATCH /api/conversations/{id}/screen-privacy { userId, on } - R42 the
     * per-VIEWER veil flag → { ok, screenPrivacy }.
     */
    suspend fun setReviewedRoomScreenPrivacy(room: String, owner: String, expected: Boolean, on: Boolean): PulseResult<ConversationSummaryDto> =
        patch("/api/conversations/${roomReadPath(room)}/screen-privacy/room",
            jsonOf("userId" to owner, "expected" to expected, "on" to on)) { raw ->
            val root = PulseJson.parseToJsonElement(raw) as? JsonObject ?: error("Room privacy response is missing")
            val proof = root["roomPrivacyReceipt"] as? JsonObject ?: error("Room privacy receipt is missing")
            require(proof["version"] == JsonPrimitive(1) && proof["userId"] == JsonPrimitive(owner) &&
                proof["conversationId"] == JsonPrimitive(room) && proof["previous"] == JsonPrimitive(expected) &&
                proof["current"] == JsonPrimitive(on)) { "Room screen security receipt did not match" }
            val fields = root["conversation"] as? JsonObject ?: error("Room detail is missing")
            require(fields["screenPrivacy"] == JsonPrimitive(on))
            PulseJson.decodeFromString(ConversationSummaryDto.serializer(), fields.toString()).also {
                require(it.id == room && it.members.any { member -> member.id == owner })
            }
        }

    suspend fun setMyScreenPrivacy(conversationId: String, userId: String, on: Boolean): PulseResult<ScreenPrivacyAckDto> =
        patch(
            "/api/conversations/" + java.net.URLEncoder.encode(conversationId, "UTF-8") + "/screen-privacy",
            jsonOf("userId" to userId, "on" to on),
        ) {
            val body = PulseJson.parseToJsonElement(it) as? JsonObject ?: error("Personal screen privacy response is missing")
            val result = PulseJson.decodeFromString(ScreenPrivacyAckDto.serializer(), it)
            if (!result.ok || body["screenPrivacy"] != JsonPrimitive(on) ||
                (body.containsKey("privacyReceiptVersion") && (body["privacyReceiptVersion"] != JsonPrimitive(1) ||
                    body["conversationId"] != JsonPrimitive(conversationId) || body["userId"] != JsonPrimitive(userId)))) {
                throw kotlinx.serialization.SerializationException("Personal screen privacy was not confirmed")
            }
            result
        }

    internal data class ReviewedPersonalPrivacy(
        val on: Boolean, val revision: String, val operation: String?, val previous: String?,
    )

    private fun decodeReviewedPersonalPrivacy(raw: String, room: String, owner: String): ReviewedPersonalPrivacy {
        val json = PulseJson.parseToJsonElement(raw) as? JsonObject
            ?: throw kotlinx.serialization.SerializationException("Screen-security state is missing.")
        val on = json["screenPrivacy"]
        fun string(key: String) = (json[key] as? JsonPrimitive)?.takeIf { it.isString }?.content
        val revision = string("revision")
        val operation = string("operationId")
        val previous = string("previousRevision")
        val token = Regex("0|[a-f0-9]{32}")
        requireReadContract(json["privacyVersion"] == JsonPrimitive(2) &&
            string("userId") == owner && string("conversationId") == room &&
            (on == JsonPrimitive(true) || on == JsonPrimitive(false)) &&
            revision?.matches(token) == true &&
            (if (operation == null) !json.containsKey("operationId") && !json.containsKey("previousRevision")
             else operation.matches(Regex("[A-Za-z0-9_-]{16,128}")) && previous?.matches(token) == true &&
                 previous != revision))
        return ReviewedPersonalPrivacy(on == JsonPrimitive(true), checkNotNull(revision), operation, previous)
    }

    private fun reviewedPersonalPrivacyPath(room: String) = "/api/conversations/${roomReadPath(room)}/screen-privacy/reviewed"

    internal suspend fun reviewedPersonalPrivacy(room: String, owner: String): PulseResult<ReviewedPersonalPrivacy> =
        get(reviewedPersonalPrivacyPath(room), fresh = true) { decodeReviewedPersonalPrivacy(it, room, owner) }

    internal suspend fun setReviewedPersonalPrivacy(room: String, owner: String, on: Boolean, expected: String,
                                                  operation: String): PulseResult<ReviewedPersonalPrivacy> =
        patch(reviewedPersonalPrivacyPath(room),
            jsonOf("userId" to owner, "on" to on, "reviewedRevision" to expected, "operationId" to operation)) { raw ->
            decodeReviewedPersonalPrivacy(raw, room, owner).also {
                requireReadContract(it.on == on && it.operation == operation && it.previous == expected)
            }
        }

    companion object {
        /** Per-request cap for the slow voice-caption ASR round-trip. */
        private const val TRANSCRIBE_TIMEOUT_MS = 60_000L

        /** R1-W2F - LLM translate round-trip cap (iOS parity, timeoutCap: 30). */
        private const val TRANSLATE_TIMEOUT_MS = 30_000L

        /** R2-A - the recap LLM round-trip can crawl; same cap class as translate. */
        private const val RECAP_TIMEOUT_MS = 30_000L

        fun jsonOf(vararg pairs: Pair<String, Any?>): JsonObject = buildJsonObject {
            pairs.forEach { (k, v) ->
                when (v) {
                    null -> Unit
                    is String -> put(k, v)
                    is Boolean -> put(k, v)
                    is Number -> put(k, v)
                    else -> put(k, v.toString())
                }
            }
        }
    }
}
