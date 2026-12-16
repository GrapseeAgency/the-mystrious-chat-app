package app.pulse.protocol

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.booleanOrNull

/**
 * Wave 8 - user preferences wire shape. The single source of truth is the
 * web app's src/lib/prefs-defaults.ts (PulsePrefs + DEFAULT_PREFERENCES +
 * mergePrefs); this DTO and [PulseWave8Logic.mergePrefs] are a 1:1 port so
 * the server blob decodes identically on both platforms.
 *
 * Tolerance rules (house standard):
 *  - unknown keys are dropped (PulseJson ignoreUnknownKeys);
 *  - every field is nullable/optional - a missing field falls back to the
 *    DEFAULT (never a half-zeroed object);
 *  - enum fields that arrive as unknown strings are DISCARDED (default wins),
 *    exactly like the web mergePrefs whitelist - never surface junk.
 */
@OptIn(kotlinx.serialization.ExperimentalSerializationApi::class)
@Serializable
data class WirePulsePrefs(
    /** Chat bubble corner style - 'md' | 'lg' | 'pill'. */
    val bubbleRadius: String? = null,
    /** Message list density - 'cozy' | 'compact'. */
    val density: String? = null,
    /** Chat wallpaper token - 'none' | 'aurora' | 'dusk' | 'forest' | 'mono'. */
    val wallpaper: String? = null,
    /** Show message text in notification-style toasts. */
    val notifPreviews: Boolean? = null,
    /** Play a soft pop on incoming messages. */
    val notifSound: Boolean? = null,
    /** Vibrate on incoming messages (where supported). */
    val notifVibrate: Boolean? = null,
    /** Broadcast last-seen to other users (privacy - server-enforced). */
    val lastSeenVisible: Boolean? = null,
    /** Send read receipts (privacy - server-enforced). */
    val readReceipts: Boolean? = null,
    /** Section 9 item 3: disclose STORY view receipts to story authors
     * (privacy - server-enforced; off = view without ever appearing in the
     * author's viewer list or counts). */
    val storyViewReceipts: Boolean? = null,
    /** Broadcast typing indicators (privacy - server-enforced). */
    val typingVisible: Boolean? = null,
    /** Reduce non-essential motion (effects/parallax) app-wide. */
    val reducedMotion: Boolean? = null,
    val allowWhisperline: Boolean? = null,
    /** WebGL ambient field mode - 'off'|'aurora'|'caustics'|'mesh'|'stars'|'liquid'. */
    @kotlinx.serialization.SerialName("fx.webglMode")
    @kotlinx.serialization.json.JsonNames("fxWebglMode")
    val fxWebglMode: String? = null,
    /**
     * Section 13 item 4 - per-conversation themes under the web's EXACT prefs
     * blob key (src/lib/conv-theme.ts CONV_THEMES_KEY, a map of conversation
     * id → { wallpaper, tint? }). Raw JSON on the wire: the protocol layer
     * stays domain-free; PulsePrefsLocalStore sanitizes it like the web's
     * sanitizeConvThemeMap. Absent (null) = untouched, exactly like the other
     * carried fields.
     */
    @kotlinx.serialization.SerialName("chat.convThemes")
    val convThemes: JsonObject? = null,
    val presenceMode: String? = null,
    val privateAccount:Boolean?=null,
)

/**
 * GET /api/settings → { preferences: PulsePrefs, revision, fieldStamps } and
 * PATCH /api/settings → { preferences, revision, applied, superseded,
 * replayed? } (Section 13). Every receipt field is additive + tolerant: an
 * old server sends none of them and the decode still succeeds.
 */
@Serializable
data class SettingsEnvelopeDto(
    val preferences: WirePulsePrefs? = null,
    /** Section 13 - the per-user monotonic settings revision (server counter). */
    val revision: Long? = null,
    /** Fields the server DID apply from this patch (LWW winners). */
    val applied: List<String> = emptyList(),
    /** Fields that LOST the last-write-wins comparison - the response
     * preferences carry the WINNING value for these; adopt it. */
    val superseded: List<String> = emptyList(),
    /** Durable receipt replay - the server answered from its stored result. */
    val replayed: Boolean? = null,
    val ownerId: String? = null,
    val privateAccountWriter: String? = null,
)

/**
 * POST /api/users → 201 { user, token } and POST /api/users/login →
 * 200 { user, token }. The token rides TOP-LEVEL next to `user` (verified
 * against the live routes); `user` itself may sit at the root on pre-Wave-8
 * servers, so decode goes through unwrapOrRoot("user") at the call site.
 */
@Serializable
data class UserAuthEnvelopeDto(
    val user: UserDto? = null,
    /** 64 hex chars, shown once, stored hashed server-side - persist in Keystore. */
    val token: String? = null,
)

/**
 * PATCH /api/settings body builder - serializes ONLY the fields the patch
 * actually carries (null = "leave untouched" on the server's shallow merge).
 *
 * Section 13 item 1 - the durable-receipt identity rides ONLY when the caller
 * has one: [clientId] (16-128 url-safe chars), [intentAtMs] (the patch-level
 * stage moment) and [fieldTimesMs] (per-field stage moments). Legacy callers
 * that omit them keep the exact pre-Section-13 body.
 */
fun WirePulsePrefs.toPatchJson(
    userId: String,
    clientId: String? = null,
    intentAtMs: Long? = null,
    fieldTimesMs: Map<String, Long> = emptyMap(),
): JsonObject {
    val prefs = this
    val body = linkedMapOf<String, kotlinx.serialization.json.JsonElement>()
    body["userId"] = JsonPrimitive(userId)
    val patch = linkedMapOf<String, kotlinx.serialization.json.JsonElement>()
    prefs.bubbleRadius?.let { patch["bubbleRadius"] = JsonPrimitive(it) }
    prefs.density?.let { patch["density"] = JsonPrimitive(it) }
    prefs.wallpaper?.let { patch["wallpaper"] = JsonPrimitive(it) }
    prefs.notifPreviews?.let { patch["notifPreviews"] = JsonPrimitive(it) }
    prefs.notifSound?.let { patch["notifSound"] = JsonPrimitive(it) }
    prefs.notifVibrate?.let { patch["notifVibrate"] = JsonPrimitive(it) }
    prefs.lastSeenVisible?.let { patch["lastSeenVisible"] = JsonPrimitive(it) }
    prefs.presenceMode?.let { patch["presenceMode"] = JsonPrimitive(it) }
    prefs.privateAccount?.let {patch["privateAccount"]=JsonPrimitive(it)}
    prefs.readReceipts?.let { patch["readReceipts"] = JsonPrimitive(it) }
    prefs.storyViewReceipts?.let { patch["storyViewReceipts"] = JsonPrimitive(it) }
    prefs.typingVisible?.let { patch["typingVisible"] = JsonPrimitive(it) }
    prefs.reducedMotion?.let { patch["reducedMotion"] = JsonPrimitive(it) }
    prefs.allowWhisperline?.let { patch["allowWhisperline"] = JsonPrimitive(it) }
    prefs.fxWebglMode?.let { patch["fx.webglMode"] = JsonPrimitive(it) }
    // Section 13 item 4 - the conv-theme map rides the SAME staged patch.
    prefs.convThemes?.let { patch["chat.convThemes"] = it }
    body["preferences"] = JsonObject(patch)
    if (clientId != null) body["clientId"] = JsonPrimitive(clientId)
    if (intentAtMs != null) body["intentAt"] = JsonPrimitive(isoInstant(intentAtMs))
    if (fieldTimesMs.isNotEmpty()) {
        body["fieldTimes"] = JsonObject(fieldTimesMs.mapValues { (_, ms) -> JsonPrimitive(isoInstant(ms)) })
    }
    return JsonObject(body)
}

/** ISO-8601 instant of an epoch-ms stage moment (java.time.ISO_INSTANT). */
private fun isoInstant(epochMs: Long): String =
    java.time.format.DateTimeFormatter.ISO_INSTANT.format(java.time.Instant.ofEpochMilli(epochMs))

/** A raw wire JSON object → [WirePulsePrefs] with only the fields present (no clamping - see mergePrefs). */
fun JsonObject.toWirePrefsOrNull(): WirePulsePrefs? = runCatching {
    // kotlinx.serialization accepts quoted booleans. They are not boolean
    // acknowledgements under this API's contract; reject rather than opt in.
    for (key in listOf("notifPreviews", "notifSound", "notifVibrate", "lastSeenVisible", "readReceipts", "storyViewReceipts", "typingVisible", "reducedMotion","privateAccount","allowWhisperline")) {
        val value = this[key]
        if (value != null && value != kotlinx.serialization.json.JsonNull) {
            require(value is JsonPrimitive && !value.isString && value.booleanOrNull != null) { "Invalid settings boolean" }
        }
    }
    val mode=this["presenceMode"]
    if(mode!=null && mode!=kotlinx.serialization.json.JsonNull)require(mode is JsonPrimitive && mode.isString && mode.content in setOf("available","away","dnd","invisible")){"Invalid availability mode"}
    PulseJson.decodeFromJsonElement(WirePulsePrefs.serializer(), this)
}.getOrNull()

/** Preserve field presence. A missing acknowledgement is not a default-valued
 * confirmation (especially for privacy flags). Resolve only when projecting UI.
 * Section 13 receipt fields (revision/applied/superseded/replayed) parse
 * tolerantly field-by-field: a server that omits any of them (or sends junk)
 * keeps the preferences decode intact. */
fun String.decodeSettingsEnvelope(): SettingsEnvelopeDto = runCatching {
    val root = PulseJson.parseToJsonElement(this) as? JsonObject ?: return@runCatching SettingsEnvelopeDto()
    val fields = if (root.containsKey("preferences")) root["preferences"] as? JsonObject else root
    SettingsEnvelopeDto(
        preferences = fields?.toWirePrefsOrNull(),
        revision = (root["revision"] as? JsonPrimitive)?.content?.toLongOrNull(),
        applied = root.stringListOrEmpty("applied"),
        superseded = root.stringListOrEmpty("superseded"),
        replayed = (root["replayed"] as? JsonPrimitive)?.content?.toBooleanStrictOrNull(),
        ownerId = (root["ownerId"] as? JsonPrimitive)?.takeIf { it.isString }?.content,
        privateAccountWriter = (((root["fieldStamps"] as? JsonObject)?.get("privateAccount") as? JsonObject)
            ?.get("writer") as? JsonPrimitive)?.takeIf { it.isString }?.content,
    )
}.getOrDefault(SettingsEnvelopeDto())

private fun JsonObject.stringListOrEmpty(key: String): List<String> =
    (this[key] as? JsonArray)?.mapNotNull { (it as? JsonPrimitive)?.takeIf { v -> v.isString }?.content } ?: emptyList()

/** UI modules can inspect field identity without depending on serialization types. */
fun WirePulsePrefs.settingsFieldNames(): Set<String> = settingsFields().keys

fun WirePulsePrefs.settingsFields(): JsonObject = toPatchJson("")["preferences"]!!.jsonObject

/** Only fields in this request may be acknowledged, never the entire reply. */
fun WirePulsePrefs.selectSettingsFields(keys: Set<String>): WirePulsePrefs =
    JsonObject(settingsFields().filterKeys { it in keys }).toWirePrefsOrNull()
        ?: error("Invalid settings fields")


/** Anuxeve preview receipts are strict, never default missing server fields. */
@Serializable
data class AnuxevePairDto(
    val ownerId: String, val peerId: String, val state: String, val revision: Long,
    val signalKind: String? = null, val supportsFlare: Boolean = false, val preferredSignal: String? = null,
    val autoAcceptRule: AnuxeveAutoAcceptRuleDto? = null,
    val connectionOperationVersion:Int?=null,val operation:AnuxevePairOperation?=null,val recoveryFence:String?=null,
) {
    fun confirmsOperation(id:String,action:String,reviewed:Long):Boolean =
        operation?.let{connectionOperationVersion==1&&it.operationId==id&&it.action==action&&
            it.reviewedRevision==reviewed&&it.autoAcceptSupported}==true
}
@Serializable
data class AnuxevePairOperation(val operationId:String,val action:String,val reviewedRevision:Long,val revision:Long,
    val autoAcceptSupported:Boolean,val state:String,val signalKind:String?=null,val fence:String?=null,
    val reviewedFence:String?=null,val cancelled:Boolean=false)
private val connectionFence=Regex("0|[a-f0-9]{32}")
@Serializable
data class ConnectionRecoveryIntent(val peer:String,val action:String,val revision:Long,val reviewedFence:String,
    val operationId:String,val cancelRequested:Boolean=false) {
    fun valid()=peer.matches(Regex("[A-Za-z0-9_-]{1,128}"))&&action in setOf("spark","flare","accept","decline","cancel","remove")&&
        revision>=0&&connectionFence.matches(reviewedFence)&&isGlobalSendId(operationId)
    fun matches(pair:AnuxevePairDto)=pair.peerId==peer&&pair.confirmsOperation(operationId,action,revision)&&
        pair.operation?.reviewedFence==reviewedFence
    fun superseded(pair:AnuxevePairDto)=pair.peerId==peer&&
        (pair.revision>revision||(pair.recoveryFence!=null&&pair.recoveryFence!=reviewedFence))
}
enum class ConnectionRecoveryOutcome { APPLIED,CANCELLED,SUPERSEDED,PENDING }

@Serializable
data class AnuxeveAutoAcceptRuleOperation(val operationId:String,val reviewedRevision:Long,val revision:Long,val signal:String)
@Serializable
data class AnuxeveAutoAcceptRuleDto(val signal:String,val revision:Long,val operationVersion:Int?=null,
    val operation:AnuxeveAutoAcceptRuleOperation?=null) {
    fun valid()=revision>=0&&signal in setOf("off","spark","flare")&&(signal=="off"||revision>0)&&
        (operationVersion==null||operationVersion==1)&&
        (operation?.let{operationVersion==1&&isGlobalSendId(it.operationId)&&it.reviewedRevision>=0&&it.revision>=it.reviewedRevision&&
            it.revision-it.reviewedRevision<=1&&it.revision==revision&&it.signal==signal}!=false)
    fun confirms(id:String,prior:Long,desired:String)=operationVersion==1&&
        operation?.let{it.operationId==id&&it.reviewedRevision==prior&&it.signal==desired}==true
}
@Serializable
data class AnuxeveAutoAcceptRuleReceiptDto(val ownerId: String, val peerId: String, val rule: AnuxeveAutoAcceptRuleDto)
@Serializable
data class AnuxeveAutoAcceptEntryDto(val peerId: String, val name: String, val username: String, val signal: String, val revision: Long)
@Serializable
data class AnuxeveAutoAcceptPageDto(val ownerId:String,val rules:List<AnuxeveAutoAcceptEntryDto>,val nextCursor:String?,
    val operationVersion:Int?=null) {
    fun confirmed(owner: String, after: String): AnuxeveAutoAcceptPageDto {
        val peers = rules.map { it.peerId }
        require(owner.isNotBlank() && ownerId == owner && rules.size <= 50 && (operationVersion==null||operationVersion==1) &&
            peers.all { it.isNotBlank() && it != owner && it > after } &&
            peers.zipWithNext().all { (first, second) -> first < second } &&
            rules.all { it.signal in setOf("spark", "flare") && it.revision > 0 } &&
            (nextCursor == null || (rules.size == 50 && nextCursor == peers.last())))
        return this
    }
}
@Serializable
data class AnuxeveConnectionDto(
    val peerId: String, val name: String, val username: String?, val state: String, val revision: Long,
    val signalKind: String? = null,
)
@Serializable
data class ConnectionPreferencesReviewedRequest(val revision:Long,val preferredSignal:String?=null,
    val acceptsSpark:Boolean?=null,val acceptsFlare:Boolean?=null,val connectionLimit:Int?=null)
@Serializable
data class ConnectionPreferencesOperation(val operationId:String,val requested:ConnectionPreferencesReviewedRequest,val revision:Long)

@Serializable
data class AnuxeveConnectionPreferencesDto(
    val ownerId: String, val preferredSignal: String, val revision: Long,
    val acceptsSpark: Boolean? = null, val acceptsFlare: Boolean? = null,
    val connectionLimit: Int? = null,
    val activeConnections:Long?=null,val operationVersion:Int?=null,val operation:ConnectionPreferencesOperation?=null,
) {
    fun confirms(id:String,request:ConnectionPreferencesReviewedRequest)=operationVersion==1&&
        operation?.let{it.operationId==id&&it.requested==request}==true
    fun matches(preferred: String?, spark: Boolean?, flare: Boolean?, limit: Int?): Boolean =
        (preferred == null || preferredSignal == preferred) &&
            (spark == null || acceptsSpark == spark) && (flare == null || acceptsFlare == flare) && (limit == null || connectionLimit == limit)
    fun confirmed(owner: String): AnuxeveConnectionPreferencesDto {
        require(owner.isNotBlank() && ownerId == owner && revision >= 0 && preferredSignal in setOf("spark", "flare") &&
            (connectionLimit ?: 0) >= 0 && (activeConnections ?: 0L) >= 0L && (operationVersion==null||operationVersion==1))
        require(operation?.let{
            val r=it.requested
            operationVersion==1&&isGlobalSendId(it.operationId)&&r.revision>=0&&it.revision>=r.revision&&
                it.revision-r.revision<=1&&it.revision==revision&&
                matches(r.preferredSignal,r.acceptsSpark,r.acceptsFlare,r.connectionLimit)
        }!=false)
        return this
    }
}
@Serializable
data class AnuxeveIncomingCountDto(val ownerId: String, val pendingCount: Int)
@Serializable
data class AnuxeveConnectionsDto(
    val ownerId:String,val connections:List<AnuxeveConnectionDto>,val nextCursor:String?,
    val pageProof:AnuxeveConnectionPageProof?=null,
    val connectionOperationVersion:Int?=null,
)
@Serializable
data class AnuxeveConnectionPageProof(val version:Int,val filter:String,val after:String)
@Serializable
data class AnuxeveTreeDto(val ownerId: String, val stage: Int, val blossoms: Int, val birds: Int, val friends: Int, val stories: Int, val recentMessages: Int, val treeStyle:String = "oak", val foliage:Int? = null)

object AnuxeveSocialWire {
    private val states = setOf("none", "incoming", "outgoing", "connected")
    private val actions = mapOf("spark" to "outgoing", "flare" to "outgoing", "accept" to "connected", "decline" to "none", "cancel" to "none", "remove" to "none")
    fun pair(value: AnuxevePairDto, owner: String, peer: String, action: String? = null, revision: Long? = null): AnuxevePairDto {
        if (owner.isBlank() || peer.isBlank() || owner == peer || value.ownerId != owner || value.peerId != peer ||
            value.state !in states || value.revision < 0 || !validKind(value.signalKind) || !validKind(value.preferredSignal) || value.autoAcceptRule?.valid() == false ||
            (value.state == "none" && value.signalKind != null) || (value.state != "none" && value.supportsFlare && value.signalKind == null) || (action != null && (revision == null || !confirmsTransition(value, action, revision))))
            throw kotlinx.serialization.SerializationException("Connection receipt was not confirmed")
        require(value.connectionOperationVersion==null||value.connectionOperationVersion==1)
        require(value.recoveryFence?.let(connectionFence::matches)!=false)
        require(value.operation?.let{
            val fenceValid=if(it.fence==null)it.reviewedFence==null&&!it.cancelled else
                connectionFence.matches(it.fence)&&it.fence!="0"&&it.fence==value.recoveryFence&&
                    it.reviewedFence?.let(connectionFence::matches)==true&&it.fence!=it.reviewedFence
            value.connectionOperationVersion==1&&isGlobalSendId(it.operationId)&&fenceValid&&
                it.revision==value.revision&&it.state==value.state&&it.signalKind==value.signalKind&&
                (if(it.cancelled)it.reviewedRevision==it.revision&&it.action in actions else confirmsTransition(value,it.action,it.reviewedRevision))
        }!=false)
        return value
    }
    /** Legacy state validation is separate from exact operation recovery. */
    fun confirmsTransition(value: AnuxevePairDto, action: String, prior: Long): Boolean =
        prior >= 0 && prior < Long.MAX_VALUE && value.revision == prior + 1 && (actions[action] == value.state ||
            (action in setOf("spark", "flare") && value.state == "connected" && value.autoAcceptRule != null && value.signalKind == action)) &&
            when (action) {
                "flare" -> value.signalKind == "flare"
                "spark" -> value.signalKind == null || value.signalKind == "spark"
                else -> true
            }

    private fun validKind(kind: String?): Boolean = kind == null || kind == "spark" || kind == "flare"

    fun page(value: AnuxeveConnectionsDto, owner: String, after: String, filter:String="all"): AnuxeveConnectionsDto {
        value.pageProof?.let {
            if(it.version!=1||it.filter!=filter||it.after!=after)throw kotlinx.serialization.SerializationException("Connection page not confirmed")
        }
        require(value.connectionOperationVersion==null||value.connectionOperationVersion==1)
        val ids = value.connections.map { it.peerId }
        if (value.ownerId != owner || ids.size > 50 || ids.toSet().size != ids.size || ids.any { it.isBlank() || it == owner || it <= after } ||
            ids.zipWithNext().any { (a,b) -> a >= b } || value.connections.any { it.state !in states || it.state == "none" || it.revision < 1 || !validKind(it.signalKind) } ||
            (value.nextCursor != null && (ids.size != 50 || value.nextCursor != ids.lastOrNull())))
            throw kotlinx.serialization.SerializationException("Connection page was not confirmed")
        return value
    }
    fun tree(value: AnuxeveTreeDto, owner: String): AnuxeveTreeDto {
        if (value.ownerId != owner || value.treeStyle !in setOf("oak","willow","pine") || value.stage !in 0..5 || value.blossoms !in 0..8 || value.birds !in 0..6 ||
            minOf(value.friends, value.stories, value.recentMessages) < 0 ||
            value.blossoms != minOf(8,value.stories) || value.birds != minOf(6,value.friends) ||
            (value.foliage ?: 100) !in 0..100)
            throw kotlinx.serialization.SerializationException("Living tree was not confirmed")
        return value
    }
}


@Serializable
data class AnuxeveAuthModeDto(val enabled:Boolean,val available:Boolean?=null)
@Serializable
data class AnuxeveChallengeDto(val challengeId:String,val expiresInSeconds:Int)
@Serializable
data class AnuxeveResetDto(val ok:Boolean)


@Serializable
data class AnuxeveDiscoveryPreference(val visibility:String,val region:String?,val revision:Long,val worldwideRegion:String?=null) {
    fun confirmed():AnuxeveDiscoveryPreference {
        require(visibility in setOf("off","region","global") && revision>=0 && revision<Long.MAX_VALUE)
        require(if(visibility=="region") !region.isNullOrBlank() && region.length<=64 else region==null)
        require(worldwideRegion == null || (visibility == "global" && worldwideRegion.isNotBlank() && worldwideRegion.length <= 128))
        return this
    }
}
@Serializable
data class AnuxeveDeletionRequestReceipt(
    val deletionRequestVersion: Int,
    val ownerId: String,
    val state: String,
    val operationId: String? = null,
    val requestedAt: String? = null,
) {
    fun confirmed(owner: String, submitted: String? = null): AnuxeveDeletionRequestReceipt {
        require(deletionRequestVersion == 1 && ownerId == owner)
        if (submitted != null) require(state == "pending" && submitted == operationId)
        when (state) {
            "available", "unavailable" -> require(operationId == null && requestedAt == null)
            "pending" -> require(operationId?.matches(Regex("[A-Za-z0-9_-]{16,128}")) == true &&
                requestedAt != null && runCatching { java.time.Instant.parse(requestedAt) }.isSuccess)
            else -> error("Deletion request status was not confirmed.")
        }
        return this
    }
}

@Serializable
data class AnuxevePasswordChangeReceipt(
    val passwordChangeVersion: Int,
    val ownerId: String,
    val operationId: String? = null,
    val state: String,
    val changedAt: String? = null,
    val revokedOtherSessions: Long? = null,
) {
    fun confirmed(owner: String, operation: String?): AnuxevePasswordChangeReceipt {
        require(passwordChangeVersion == 1 && ownerId == owner && operationId == operation)
        when (state) {
            "available" -> require(operation == null && changedAt == null && revokedOtherSessions == null)
            "unavailable" -> require(changedAt == null && revokedOtherSessions == null)
            "unconfirmed" -> require(operation != null && changedAt == null && revokedOtherSessions == null)
            "changed" -> require(operation != null && changedAt != null &&
                (revokedOtherSessions ?: -1) >= 0 && runCatching { java.time.Instant.parse(changedAt) }.isSuccess)
            else -> error("Password change status was not confirmed.")
        }
        return this
    }
}

@Serializable
data class AnuxeveDiscoverySettings(val ownerId:String,val preference:AnuxeveDiscoveryPreference,
    val canShareWorldwideRegion:Boolean=false,val worldwideRegionInput:String?=null,val resultProofVersion:Int?=null,
    val saveOperationVersion:Int?=null,val saveOperation:AnuxeveProfileSaveOperation?=null){
    fun confirmed(owner:String):AnuxeveDiscoverySettings{
        require(owner==ownerId&&(saveOperationVersion==null||saveOperationVersion==1))
        preference.confirmed()
        require(saveOperation==null||saveOperationVersion==1&&saveOperation.confirmsRevision(preference.revision))
        return this
    }
    fun confirmsSave(prior:AnuxeveDiscoveryPreference,operation:String?,isReadback:Boolean)=
        prior.revision in 0L until Long.MAX_VALUE&&preference.revision==prior.revision+1&&preference.visibility==prior.visibility&&
        (prior.worldwideRegion==null||(prior.worldwideRegion.isBlank())==(preference.worldwideRegion==null))&&
        (isReadback||prior.worldwideRegion==null||worldwideRegionInput==prior.worldwideRegion)&&
        (operation==null&& !isReadback || operation!=null&&saveOperationVersion==1&&
          saveOperation==AnuxeveProfileSaveOperation(operation,prior.revision,preference.revision))
}
@Serializable
data class AnuxeveDiscoveryPerson(val id:String,val name:String,val username:String?,val color:String,val avatar:String?,val about:String)
@Serializable
data class AnuxeveDiscoveryPage(val ownerId:String,val scope:String,val people:List<AnuxeveDiscoveryPerson>,val nextCursor:String?,
    val regionQuery:String?=null,val spotlights:List<AnuxeveDiscoveryPerson> = emptyList(),val proof:AnuxeveDiscoveryPageProof?=null,
    val spotlightDisplayForMs:Map<String,Long>?=null,
    @kotlinx.serialization.Transient val spotlightDeadlinesElapsedMs:Map<String,Long> = emptyMap(),
    @kotlinx.serialization.Transient val pageDeadlineElapsedMs:Long = 0L) {
    fun isDisplayable(elapsedMs:Long):Boolean = pageDeadlineElapsedMs > elapsedMs
    fun currentSpotlights(elapsedMs: Long): List<AnuxeveDiscoveryPerson> =
        spotlights.filter { (spotlightDeadlinesElapsedMs[it.id] ?: 0L) > elapsedMs }
}
@Serializable
data class AnuxeveDiscoveryPageProof(val version:Int,val query:String,val after:String,val revision:Long,
    val cursorVersion:Int?=null,val displayForMs:Long?=null, val relevanceRanks:List<Int>?=null, val handleMatch:String?=null)


@Serializable
data class StarlinkNode(val id:String,val label:String,val createdAt:String)
@Serializable
data class StarlinkEdge(val lowId:String,val highId:String)
private val starlinkReviewRevision=Regex("0|[a-f0-9]{32}")
@Serializable
data class StarlinkEditReceipt(val revision:String,val operationId:String,val reviewedRevision:String,val rootId:String,
    val targetId:String,val expectedLinked:Boolean,val linked:Boolean) {
    fun valid()=starlinkReviewRevision.matches(revision)&&revision!="0"&&starlinkReviewRevision.matches(reviewedRevision)&&
        reviewedRevision!=revision&&isGlobalSendId(operationId)&&rootId.isNotBlank()&&targetId.isNotBlank()&&rootId!=targetId
}
@Serializable
data class StarlinkGraph(val viewerId:String,val authorId:String,val storyId:String,val canEdit:Boolean,val nodes:List<StarlinkNode>,val edges:List<StarlinkEdge>,val hasMore:Boolean,
    val candidateCursor:String?=null,val nextCandidatesCursor:String?=null,val displayForMs:Long?=null,val editRevision:String?=null,
    val editReceipt:StarlinkEditReceipt?=null) {
    fun confirmsEdit(id:String,reviewed:String,target:String,expected:Boolean,linked:Boolean):Boolean =
        editReceipt?.let{it.operationId==id&&it.reviewedRevision==reviewed&&it.targetId==target&&
            it.expectedLinked==expected&&it.linked==linked}==true && nodes.any{it.id==target} && this.linked(storyId,target)==linked
    fun visitorView():StarlinkGraph {
        if(canEdit)return this
        val allowed=nodes.filter{it.id==storyId||linked(storyId,it.id)}.map{it.id}.toSet()
        return copy(nodes=nodes.filter{it.id in allowed},edges=edges.filter{it.lowId in allowed&&it.highId in allowed},
            hasMore=false,candidateCursor=null,nextCandidatesCursor=null)
    }
    fun linked(a:String,b:String):Boolean=edges.any{(it.lowId==a&&it.highId==b)||(it.lowId==b&&it.highId==a)}
    fun confirmed(viewer:String,anchor:String):StarlinkGraph{
        val ids=nodes.map{it.id}
        require(viewerId==viewer && storyId==anchor && authorId.isNotBlank() && canEdit==(viewerId==authorId))
        require(ids.size in 1..24 && ids.toSet().size==ids.size && anchor in ids && nodes.all{it.id.isNotBlank()&&it.label.length<=80})
        require(edges.size<=36 && edges.toSet().size==edges.size && edges.all{it.lowId<it.highId&&it.lowId in ids&&it.highId in ids})
        require(ids.all{id->edges.count{it.lowId==id||it.highId==id}<=3})
        require(displayForMs==null||displayForMs in 0L..22_000L)
        require(editRevision==null || canEdit&&starlinkReviewRevision.matches(editRevision))
        require(editReceipt?.let{canEdit&&it.valid()&&it.rootId==anchor&&it.revision==editRevision}!=false)
        require(candidateCursor==null||(canEdit&&candidateCursor.length in 3..150))
        require(nextCandidatesCursor==null||(canEdit&&hasMore&&nodes.size==24&&
            nextCandidatesCursor.length in 3..150&&nextCandidatesCursor!=candidateCursor))
        return this
    }
}


val anuxeveBioFonts = listOf("modern","minimal","pixel","calligraphy","legacy")

private val anuxeveStatusMotions = listOf("still","glimmer","bloom")

@Serializable
data class AnuxeveProfileExpression(val mood:String,val aura:String,val bioStyle:String,val visibility:String,val revision:Long,val layout:String?=null,val nameMotion:Boolean?=null,
    val avatarExpression:Boolean?=null,val avatarMotion:Boolean?=null,val bioFont:String?=null,
    val bioGradient:Boolean?=null,val bioAnimated:Boolean?=null,val statusMotion:String?=null){
    fun valid()=mood in setOf("none","calm","joyful","reflective","focused","dreamy","vibrant","dark","dreamcore") && aura in setOf("none","amber","jade","moon","rose","pulse","diamond") &&
        bioStyle in setOf("plain","serif","mono","gradient") && visibility in setOf("private","connections") && revision>=0 && revision<Long.MAX_VALUE &&
        (layout == null || layout in setOf("classic","dynamic","immersive")) &&
        (bioFont == null || bioFont in anuxeveBioFonts) &&
        (statusMotion == null || statusMotion in anuxeveStatusMotions) &&
        ((bioGradient == null) == (bioAnimated == null)) &&
        (avatarMotion != true || avatarExpression == true && mood != "none")
}
@Serializable
data class AnuxeveExpressionReceipt(val viewerId:String,val subjectId:String,val style:AnuxeveProfileExpression,val bio:String,val options:AnuxeveExpressionOptions?=null,
    val saveOperationVersion:Int?=null,val saveOperation:AnuxeveProfileSaveOperation?=null){
    fun confirmsSave(prior:AnuxeveProfileExpression,id:String?):Boolean=
        prior.revision in 0L until Long.MAX_VALUE&&
        style==prior.copy(revision=prior.revision+1,layout=prior.layout?:style.layout,
          nameMotion=prior.nameMotion?:style.nameMotion,avatarExpression=prior.avatarExpression?:style.avatarExpression,
          avatarMotion=style.avatarMotion,bioFont=prior.bioFont?:style.bioFont,
          bioGradient=prior.bioGradient?:style.bioGradient,bioAnimated=prior.bioAnimated?:style.bioAnimated,
          statusMotion=prior.statusMotion?:style.statusMotion)&&
        (id==null||saveOperationVersion==1&&saveOperation==AnuxeveProfileSaveOperation(id,prior.revision,style.revision))
    fun allowedDraft(draft:AnuxeveProfileExpression):AnuxeveProfileExpression{
        val allowed=options
        val avatar=if(allowed?.avatarExpression==true)draft.avatarExpression else style.avatarExpression
        return draft.copy(
            aura=draft.aura.takeIf{it in (allowed?.auras?:listOf("none","amber","jade","moon","rose"))}?:style.aura,
            bioStyle=draft.bioStyle.takeIf{it in (allowed?.bios?:listOf("plain","serif","mono"))}?:style.bioStyle,
            bioFont=draft.bioFont?.takeIf{it in (allowed?.confirmedBioFonts ?: emptyList())}?:style.bioFont,
            bioGradient=if(allowed?.bioTreatment==true)draft.bioGradient else style.bioGradient,
            bioAnimated=if(allowed?.bioAnimation==true)draft.bioAnimated else style.bioAnimated,
            layout=draft.layout?.takeIf{it in (allowed?.layouts?:listOf("classic"))}?:style.layout,
            nameMotion=if(allowed?.nameMotion==true)draft.nameMotion else style.nameMotion,
            statusMotion=draft.statusMotion?.takeIf{it in allowed?.confirmedStatusMotions.orEmpty()}?:style.statusMotion,
            avatarExpression=avatar,
            avatarMotion=style.avatarMotion.takeIf{draft.mood!="none"&&avatar==true},
        )
    }
    fun confirmed(viewer:String,subject:String):AnuxeveExpressionReceipt{
        require(viewerId==viewer && subjectId==subject && style.valid() && (viewer==subject || style.visibility=="connections"))
        require(options?.statusMotions == null || viewer == subject && style.statusMotion != null &&
            options?.confirmedStatusMotions?.isNotEmpty() == true)
        require(saveOperationVersion==null||(viewer==subject&&saveOperationVersion==1))
        require(saveOperation==null||saveOperationVersion==1&&saveOperation.confirmsRevision(style.revision))
        return this
    }
}


@Serializable
data class AnuxeveDmDeletion(val viewerId:String,val conversationId:String,val state:String,
    val updatedAt:String?=null,val metadataRev:Int?=null,val eligible:Boolean?=null,val reason:String?=null,val deletedAt:String?=null){
    fun confirmed(owner:String,room:String):AnuxeveDmDeletion{
        require(viewerId==owner&&conversationId==room)
        if(state=="active")require(updatedAt!=null&&metadataRev!=null&&metadataRev>=0&&eligible!=null)
        else require(state=="deleted"&&!deletedAt.isNullOrBlank())
        return this
    }
}


@Serializable
data class AnuxeveDmReceiptPage(val viewerId:String,val receipts:List<AnuxeveDmDeletion>,val nextCursor:String?=null){
    fun confirmed(owner:String,after:String):AnuxeveDmReceiptPage{
        require(viewerId==owner&&receipts.size<=100)
        val ids=receipts.map{it.conversationId}
        require(ids==ids.distinct().sorted()&&ids.all{it>after&&it.matches(Regex("[A-Za-z0-9_-]{1,128}"))})
        require(nextCursor==null||(ids.size==100&&nextCursor==ids.last()))
        receipts.forEach{require(it.confirmed(owner,it.conversationId).state=="deleted")}
        return this
    }
}


@Serializable
data class AnuxeveVerification(val premium:Boolean,val community:Boolean,val standard:Boolean){
 fun badge()=if(premium)"premium" else if(community)"community" else if(standard)"standard" else "none"
}
@Serializable
data class AnuxeveCollectible(val kind:String,val earnedAt:String)
@Serializable
data class AnuxeveMembershipProgress(val connections:Int,val loyaltyTarget:String,val communityAccountAge30Days:Boolean)
@Serializable
data class TrophyShelfState(val version: Int, val viewerId: String, val subjectId: String, val canEdit: Boolean,
    val revision: Long, val visibility: String, val featured: String, val earned: List<String>,val dormant:Boolean=false) {
    fun confirmed(viewer: String, subject: String): TrophyShelfState {
        require(version == 1 && viewerId == viewer && subjectId == subject && canEdit == (viewer == subject && !dormant))
        require(!dormant||(viewer==subject&&featured.isEmpty()&&earned.isEmpty()))
        require(revision in 0L until (1L shl 62) && visibility in setOf("private", "connections") &&
            (canEdit || dormant || visibility == "connections"))
        require(earned.size <= 2 && earned.toSet().size == earned.size &&
            earned.all { it == "connections-100" || it == "loyalty-6-months" } &&
            (featured.isEmpty() || featured in earned))
        return this
    }
}

@Serializable
data class AnuxeveCommunityParticipation(val total:Long,val today:Long,val multiplier:Int,val dailyAwardLimit:Int) {
 fun valid(tier:String):Boolean = total>=0 && today in 0L..minOf(total,16L) && dailyAwardLimit==8 &&
    multiplier==(if(tier in setOf("elite","legacy")) 2 else 1)
}

@Serializable
data class AnuxevePremiumCommunityAllowance(val owned: Int, val limit: Int, val canCreate: Boolean) {
 fun valid(tier:String):Boolean = owned>=0 && limit in 1..1000 && canCreate==(tier!="basic" && owned<limit)
}

@Serializable
data class AnuxeveMembershipBenefits(val version:Int,val paidSince:String?=null,val editDeleteSeconds:Int,
 val pinnedChats:Int,val pinnedMessages:Int,val communityParticipation:AnuxeveCommunityParticipation?=null,
 val premiumCommunityAllowance:AnuxevePremiumCommunityAllowance?=null){
 fun valid(tier:String):Boolean{
  val elevated=tier in setOf("elite","legacy")
  return version==1 && editDeleteSeconds==(if(tier=="basic")900 else 86400) &&
   pinnedChats==(if(elevated)30 else 5) && pinnedMessages==(if(elevated)20 else 3) &&
   (communityParticipation?.valid(tier) ?: true) &&
   (premiumCommunityAllowance?.valid(tier) ?: true) &&
   (paidSince==null || (tier in setOf("pro","elite") && runCatching{java.time.Instant.parse(paidSince)}.isSuccess))
 }
}

@Serializable
data class AnuxeveMembership(val viewerId:String,val subjectId:String,val tier:String,val verification:AnuxeveVerification,val badge:String,
 val collectibles:List<AnuxeveCollectible>,val ownProgress:AnuxeveMembershipProgress?=null,
 val ownBenefits:AnuxeveMembershipBenefits?=null){
 fun confirmed(viewer:String,subject:String):AnuxeveMembership{
  require(viewerId==viewer&&subjectId==subject&&tier in setOf("basic","pro","elite","legacy"))
  require(verification.premium==(tier!="basic")&&badge==verification.badge())
  require(collectibles.size<=2&&collectibles.map{it.kind}.distinct().size==collectibles.size&&collectibles.all{it.kind in setOf("connections-100","loyalty-6-months")})
  require(if(viewer==subject)ownProgress!=null&&ownProgress.connections in 0..100 &&
   (ownBenefits==null || ownBenefits.valid(tier)) else ownProgress==null&&ownBenefits==null&&collectibles.isEmpty())
  return this
 }
}


/** Global Chat wire limits count Unicode code points, matching Go and PostgreSQL. */
object AnuxeveGlobalText {
    const val MAX_LENGTH = 1000
    fun count(value: String): Int = Character.codePointCount(value, 0, value.length)
    fun clip(value: String): String =
        if (count(value) <= MAX_LENGTH) value else value.substring(0, Character.offsetByCodePoints(value, 0, MAX_LENGTH))

    private fun whiteSpace(c: Char): Boolean =
        c in '\u0009'..'\u000D' || c == ' ' || c == '\u0085' || c == '\u00A0' ||
            c == '\u1680' || c in '\u2000'..'\u200A' || c == '\u2028' || c == '\u2029' ||
            c == '\u202F' || c == '\u205F' || c == '\u3000'

    fun trimmed(value: String): String = value.trim(::whiteSpace)
}

@Serializable
data class AnuxeveGlobalMessage(val id:String,val authorId:String,val name:String,val username:String?=null,val content:String,val createdAt:String){
 fun valid()=id.matches(Regex("[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}"))&&authorId.isNotBlank()&&AnuxeveGlobalText.count(content) in 1..AnuxeveGlobalText.MAX_LENGTH
}
@Serializable
data class AnuxeveGlobalPage(val viewerId:String,val joined:Boolean,val suspended:Boolean,val rulesVersion:String,val messages:List<AnuxeveGlobalMessage>,val nextCursor:String?=null,val canRemoveOwnMessages:Boolean=false,
 val feedSnapshotVersion:Int?=null,val requestedBefore:String?=null,val snapshotToken:String?=null,val unchanged:Boolean?=null,
 val membership:GlobalMembershipReceipt?=null){
 fun tokenFor(owner:String,before:String):String? = snapshotToken?.takeIf{
  feedSnapshotVersion==1&&viewerId==owner&&requestedBefore==before&&unchanged==false&&
   it.length==64&&it.all{c->c in '0'..'9'||c in 'a'..'f'}
 }
 fun adopting(owner:String,before:String,known:AnuxeveGlobalPage?):AnuxeveGlobalPage {
  if(feedSnapshotVersion==null&&requestedBefore==null&&snapshotToken==null&&unchanged==null)return confirmed(owner,before)
  val token=snapshotToken
  val same=unchanged
  require(feedSnapshotVersion==1&&viewerId==owner&&requestedBefore==before&&token!=null&&token.length==64&&
   token.all{it in '0'..'9'||it in 'a'..'f'}&&same!=null){"Global Chat snapshot was not confirmed."}
  if(!same)return confirmed(owner,before)
  require(known!=null&&known.tokenFor(owner,before)==token&&messages.isEmpty()&&
   joined==known.joined&&suspended==known.suspended&&rulesVersion==known.rulesVersion&&
   nextCursor==known.nextCursor&&canRemoveOwnMessages==known.canRemoveOwnMessages&&membership==known.membership){"Global Chat snapshot was not confirmed."}
  return known
 }
 fun removingMessage(id:String):AnuxeveGlobalPage=copy(messages=messages.filterNot{it.id==id},
  feedSnapshotVersion=null,requestedBefore=null,snapshotToken=null,unchanged=null)
 fun confirmed(owner:String,before:String=""):AnuxeveGlobalPage{
  require(viewerId==owner&&rulesVersion=="global-v1"&&messages.size<=40&&messages.all{it.valid()}&&messages.map{it.id}.distinct().size==messages.size)
  require(nextCursor==null||(messages.size==40&&nextCursor!=before&&
      nextCursor.matches(Regex("u?[0-9]{1,19}\\.[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}"))&&
      nextCursor.endsWith("."+messages.last().id)))
  require((joined&&!suspended)||(messages.isEmpty()&&nextCursor==null))
  require(membership?.let { it.valid(owner) && it.joined==joined && it.suspended==suspended && it.rulesVersion==rulesVersion } != false)
  return this
 }
}
private val membershipRevision = Regex("[a-f0-9]{64}")

@Serializable
data class GlobalMembershipIntent(val join:Boolean,val rulesVersion:String,val reviewedRevision:String,val operationId:String,
 val cancelRequested:Boolean=false) {
 fun valid() = rulesVersion == "global-v1" && membershipRevision.matches(reviewedRevision) && isGlobalSendId(operationId)
}

@Serializable
data class GlobalMembershipReceipt(val version:Int,val viewerId:String,val revision:String,val joined:Boolean,
 val suspended:Boolean,val rulesVersion:String,val operationId:String?=null,val reviewedRevision:String?=null,
 val requestedJoin:Boolean?=null,val cancelled:Boolean=false) {
 fun valid(owner:String):Boolean = version==1 && owner.isNotBlank() && viewerId==owner &&
  rulesVersion=="global-v1" && membershipRevision.matches(revision) &&
  (if(operationId==null)reviewedRevision==null && requestedJoin==null && !cancelled else isGlobalSendId(operationId) &&
      reviewedRevision?.let(membershipRevision::matches)==true && reviewedRevision!=revision &&
      requestedJoin!=null && (cancelled||requestedJoin==joined))
 fun confirms(owner:String, intent:GlobalMembershipIntent):Boolean =
  valid(owner) && intent.valid() && requestedJoin==intent.join && rulesVersion==intent.rulesVersion &&
      operationId==intent.operationId && reviewedRevision==intent.reviewedRevision
}
@Serializable
data class AnuxeveGlobalAction(val action:String,val content:String?=null,val clientId:String?=null,val messageId:String?=null,val reason:String?=null,val rulesVersion:String?=null)
private val globalSendId = Regex("[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}")

fun isGlobalSendId(value: String): Boolean = globalSendId.matches(value)

@Serializable
data class AnuxeveGlobalSendReceipt(
    val version: Int, val viewerId: String, val clientId: String, val state: String, val messageId: String? = null,
) {
    fun confirmed(owner: String, requested: String): AnuxeveGlobalSendReceipt {
        require(version == 1 && owner.isNotBlank() && viewerId == owner && clientId == requested && isGlobalSendId(clientId))
        require(when (state) {
            "published", "removed" -> messageId?.let(::isGlobalSendId) == true
            "notObserved", "cancelled" -> messageId == null
            else -> false
        })
        return this
    }
}

@Serializable
data class AnuxeveGlobalReceipt(val viewerId:String,val joined:Boolean?=null,val suspended:Boolean?=null,val rulesVersion:String?=null,val message:AnuxeveGlobalMessage?=null,val clientId:String?=null,val reportedId:String?=null,val removedId:String?=null,val reportReason:String?=null){
 fun confirmed(owner:String,request:AnuxeveGlobalAction):AnuxeveGlobalReceipt{
  require(viewerId==owner)
  when(request.action){
   "join","leave"->require(joined==(request.action=="join")&&rulesVersion=="global-v1"&&suspended!=null)
   "send"->require(clientId==request.clientId&&message?.valid()==true&&message.authorId==owner&&message.content==request.content?.let(AnuxeveGlobalText::trimmed))
   "report"->require(reportedId!=null&&reportedId==request.messageId&&
       reportReason!=null&&reportReason==request.reason&&reportReason in setOf("spam","harassment","unsafe","other"))
   "remove"->require(removedId!=null&&removedId==request.messageId)
   else->error("Unknown action")
  }
  return this
 }
}


@Serializable
data class AnuxeveSceneSettings(val theme:String,val visibility:String,val atmosphere:String?=null){
 fun valid()=theme in setOf("classic","forest","ocean","city")&&visibility in setOf("private","connections")&&
  (atmosphere==null||atmosphere in setOf("natural","mist","honey","moonlit"))
}
@Serializable
data class AnuxeveWorldSettings(val treeOverride:String?=null,val music:String,val musicVisibility:String,val revision:Long,val canCustomizeTree:Boolean,val signupTree:String,val scene:AnuxeveSceneSettings?=null,val hasInactiveAtmosphere:Boolean=false,val adaptiveMusic:Boolean?=null){
 fun forSaveAgainst(latest:AnuxeveWorldSettings):AnuxeveWorldSettings?{
  if(revision!=latest.revision)return null
  val sceneToSave=latest.scene?.let{saved->
   val chosen=scene?:saved
   chosen.copy(theme=if(latest.canCustomizeTree)chosen.theme else saved.theme,
    atmosphere=if(saved.atmosphere!=null)chosen.atmosphere?:saved.atmosphere else null)
  }
  return latest.copy(music=music,musicVisibility=musicVisibility,scene=sceneToSave,
   adaptiveMusic=latest.adaptiveMusic?.let{adaptiveMusic?:it},
   treeOverride=if(latest.canCustomizeTree)treeOverride else latest.treeOverride)
 }
 fun valid()=(treeOverride==null||treeOverride in setOf("oak","willow","pine"))&&signupTree in setOf("oak","willow","pine")&&music in setOf("none","dawn","tide","starlight")&&musicVisibility in setOf("private","connections")&&revision>=0&&(scene==null||scene.valid())
}
@Serializable
data class AnuxeveSharedGrowth(val treeStyle:String,val stage:Int,val blossoms:Int,val birds:Int,val foliage:Int?=null){
 fun valid()=treeStyle in setOf("oak","willow","pine")&&stage in 0..5&&blossoms in 0..8&&birds in 0..1&&(foliage?:100) in 0..100
}
@Serializable
data class AmbientProfileMusicProof(val viewerId:String,val subjectId:String,val music:String,val adaptiveMusic:Boolean,
 val sceneAtmosphere:String,val validForMs:Long,val musicReview:String?=null)

@Serializable
data class AnuxeveProfileSaveOperation(val operationId:String,val reviewedRevision:Long,val revision:Long){
 fun confirmsRevision(current:Long)=isGlobalSendId(operationId)&&reviewedRevision in 0L until Long.MAX_VALUE&&
  revision==reviewedRevision+1&&revision==current
}

@Serializable
data class AnuxeveWorldReceipt(val viewerId:String,val subjectId:String,val music:String,val settings:AnuxeveWorldSettings?=null,val scene:String="classic",val growth:AnuxeveSharedGrowth?=null,
 val sceneAtmosphere:String?=null,val adaptiveMusic:Boolean=false,
 val saveOperationVersion:Int?=null,val saveOperation:AnuxeveProfileSaveOperation?=null,val musicReview:String?=null){
 fun confirmsSave(prior:AnuxeveWorldSettings,id:String?):Boolean{
  val next=settings ?: return false
  return prior.revision in 0L until Long.MAX_VALUE&&next.revision==prior.revision+1&&next.music==prior.music&&
   next.musicVisibility==prior.musicVisibility&&next.treeOverride==prior.treeOverride&&
   (prior.scene==null||next.scene==prior.scene)&&(prior.adaptiveMusic==null||next.adaptiveMusic==prior.adaptiveMusic)&&
   (id==null||saveOperationVersion==1&&saveOperation==AnuxeveProfileSaveOperation(id,prior.revision,next.revision))
 }
 fun confirmed(viewer:String,subject:String):AnuxeveWorldReceipt{
  require(saveOperationVersion==null||(viewer==subject&&saveOperationVersion==1))
  saveOperation?.let{
   require(saveOperationVersion==1&&settings!=null&&it.confirmsRevision(settings.revision))
  }
  require(viewerId==viewer&&subjectId==subject&&music in setOf("none","dawn","tide","starlight"))
  require(scene in setOf("classic","forest","ocean","city"))
  require(!adaptiveMusic||music!="none")
  require(musicReview==null||(music!="none"&&musicReview.matches(Regex("[a-f0-9]{64}"))))
  require(sceneAtmosphere==null||sceneAtmosphere in setOf("natural","mist","honey","moonlit"))
  require(if(viewer==subject)growth==null&&settings?.valid()==true&&settings.music==music&&settings.scene?.atmosphere==sceneAtmosphere&&
     adaptiveMusic==(settings.adaptiveMusic==true&&music!="none")
    else settings==null&&(growth?.valid()?:true)&&(music!="none"||scene!="classic"||growth!=null))
  return this
 }
}

@Serializable
data class AnuxeveCirclePeer(val id:String,val name:String,val username:String?=null)
@Serializable
data class CircleEditOperation(val operationId:String,val reviewedRevision:Long,val revision:Long,val mode:String,val peerIds:List<String>)
@Serializable
data class AnuxeveCircles(val viewerId:String,val mode:String,val revision:Long,val selected:List<AnuxeveCirclePeer>,
 val candidates:List<AnuxeveCirclePeer>,val nextCursor:String?=null,val maxFriends:Int,
 val candidateSearch:String?=null,val candidateAfter:String?=null,val operationVersion:Int?=null,val operation:CircleEditOperation?=null){
 fun confirms(id:String,prior:Long,wantedMode:String,peers:List<String>)=operationVersion==1&&operation?.let{
  it.operationId==id&&it.reviewedRevision==prior&&it.mode==wantedMode&&it.peerIds.toSet()==peers.toSet()
 }==true
 fun confirmed(owner:String,search:String="",after:String=""):AnuxeveCircles{
  val id=Regex("[A-Za-z0-9_-]{1,128}")
  require(viewerId==owner&&mode in setOf("peers","close","private")&&revision in 0L until Long.MAX_VALUE&&maxFriends==100)
  require(selected.size<=maxFriends&&candidates.size<=50)
  require(selected.map{it.id}.distinct().size==selected.size)
  require(operationVersion==null||operationVersion==1)
  require(operation?.let{operationVersion==1&&isGlobalSendId(it.operationId)&&it.reviewedRevision in 0L until Long.MAX_VALUE&&
      it.revision==it.reviewedRevision+1&&it.revision==revision&&it.mode==mode&&it.peerIds.size==selected.size&&
      it.peerIds.toSet()==selected.map{entry->entry.id}.toSet()}!=false)
  require((selected+candidates).all{id.matches(it.id)&&it.id!=owner})
  require(candidates.all{it.id>after}&&candidates.zipWithNext().all{(a,b)->a.id<b.id})
  require(nextCursor==null||(candidates.size==50&&nextCursor==candidates.last().id))
  if(candidateSearch!=null||candidateAfter!=null){
   require(candidateSearch==search&&candidateAfter==after)
   return this
  }
  // Legacy exact requests lack an echo; never show unrelated entries.
  return if(search.isEmpty())this else copy(candidates=candidates.filter{
   it.name.contains(search,ignoreCase=true)||it.username?.contains(search,ignoreCase=true)==true
  })
 }
}

private val nativeSessionID = Regex("[0-9a-f]{64}")
private val nativeSessionSeal = Regex("[A-Za-z0-9_-]{1,2048}")

@Serializable
data class AnuxeveSignIn(val id: String, val openedAt: String, val expiresAt: String, val platform: String? = null,
    val current: Boolean, val review: String? = null) {
    fun valid(): Boolean = nativeSessionID.matches(id) && (platform == null || platform in setOf("ios", "android")) &&
        runCatching { java.time.Instant.parse(expiresAt).isAfter(java.time.Instant.parse(openedAt)) }.getOrDefault(false) &&
        (if (current) review == null else review?.let(nativeSessionSeal::matches) == true)
}

@Serializable
data class AnuxeveSignIns(val sessionPageVersion: Int, val ownerId: String, val requestCursor: String,
    val sessions: List<AnuxeveSignIn>, val nextCursor: String?, val hasMore: Boolean) {
    fun confirmed(owner: String, cursor: String?): AnuxeveSignIns {
        require(sessionPageVersion == 1 && ownerId == owner && requestCursor == cursor.orEmpty() &&
            sessions.size <= (if (cursor == null) 25 else 24) && sessions.all { it.valid() } &&
            sessions.map { it.id }.distinct().size == sessions.size &&
            (if (cursor == null) sessions.firstOrNull()?.current == true && sessions.count { it.current } == 1
                else sessions.none { it.current }) &&
            (if (hasMore) nextCursor != cursor && nextCursor?.let(nativeSessionSeal::matches) == true &&
                sessions.count { !it.current } == 24 else nextCursor == null)) { "Sign-ins did not match the signed request." }
        return this
    }
}

@Serializable
data class AnuxeveSignInDecision(val sessionDecisionVersion: Int, val ownerId: String, val sessionId: String,
    val review: String, val action: String, val state: String) {
    fun confirmed(owner: String, reviewed: AnuxeveSignIn, requestedAction: String): AnuxeveSignInDecision {
        require(sessionDecisionVersion == 1 && ownerId == owner && sessionId == reviewed.id &&
            !reviewed.current && reviewed.valid() && review == reviewed.review && action == requestedAction &&
            state in (if (action == "observe") setOf("active", "expired", "revoked", "notObserved")
                else setOf("expired", "revoked", "notObserved"))) { "The selected sign-in decision was not confirmed." }
        return this
    }
}

@Serializable
data class AnuxeveSecurityReceipt(val ownerId:String,val currentSession:Boolean,val otherSessions:Int,val revoked:Int,
 val review:String?=null,val reviewVersion:Int?=null,val revokedFromReview:String?=null){
 fun confirmed(owner:String,approvedReview:String?):AnuxeveSecurityReceipt{
  require(ownerId==owner&&currentSession&&otherSessions>=0&&revoked>=0
   && (review==null || review.matches(Regex("^[0-9a-f]{64}$"))))
  if(approvedReview==null)require(revoked==0&&revokedFromReview==null)
  else require(reviewVersion==1&&otherSessions==0&&revokedFromReview==approvedReview)
  return this
 }
}

@Serializable
data class AnuxeveUploadQuota(val ownerId:String,val tier:String,val utcDay:String,val usedBytes:Long,val limitBytes:Long?=null,val remainingBytes:Long?=null,val resetsAt:String){
 fun confirmed(owner:String):AnuxeveUploadQuota{
  require(ownerId==owner&&usedBytes>=0&&tier in setOf("basic","pro","elite","legacy")&&runCatching{java.time.Instant.parse(resetsAt)}.isSuccess)
  require(if(tier=="basic")limitBytes==100000000L&&remainingBytes==maxOf(0L,100000000L-usedBytes) else limitBytes==null&&remainingBytes==null)
  return this
 }
}

@kotlinx.serialization.Serializable
data class AnuxeveAnalyticsMetrics(val sent:Long,val received:Long,val confirmedReads:Long,val activeStories:Long,val visibleStoryReceipts:Long,val connections:Long){
 fun valid()=listOf(sent,received,confirmedReads,activeStories,visibleStoryReceipts,connections).all{it>=0}&&confirmedReads<=sent
}
@kotlinx.serialization.Serializable
data class AnuxeveAnalyticsReceipt(val ownerId:String,val days:Int,val tier:String,val metrics:AnuxeveAnalyticsMetrics,val asOf:String){
 fun confirmed(owner:String,period:Int):AnuxeveAnalyticsReceipt{
  require(ownerId==owner&&days==period&&days in listOf(7,30)&&tier in listOf("elite","legacy")&&metrics.valid())
  java.time.Instant.parse(asOf)
  return this
 }
}

@kotlinx.serialization.Serializable
data class AnuxeveSupportTicket(val id:String,val ownerId:String,val subject:String,val category:String,val state:String,val priority:Int,val updatedAt:String,val closeReview:String?=null,val membershipLane:Boolean?=null,val legacyTeamLane:Boolean?=null)
@kotlinx.serialization.Serializable
data class AnuxeveSupportMessage(val id:String,val role:String,val body:String,val createdAt:String)
@kotlinx.serialization.Serializable
data class AnuxeveSupportReceipt(val ownerId:String,val canStaff:Boolean,val staff:Boolean,val tickets:List<AnuxeveSupportTicket>,val ticket:AnuxeveSupportTicket?,val messages:List<AnuxeveSupportMessage>,val pageCursor:String?=null,val nextCursor:String?=null,val closedFromReview:String?=null,val closeClientId:String?=null,val messageReceiptVersion:Int?=null,val acceptedMessageId:String?=null,val messageClientId:String?=null,val recoveryVersion:Int?=null,val membershipSupport:Boolean?=null,val legacyTeamSupport:Boolean?=null,val legacyTeamCanReply:Boolean?=null,val threadMessageLimit:Int?=null){
 val remainingThreadMessages:Int?
  get()=threadMessageLimit?.let{it-messages.size}
 fun confirmed(owner:String,expectedTicket:String?=null):AnuxeveSupportReceipt{
  require(ownerId==owner&&!staff&&tickets.size<=30&&messages.size<=100)
  require((tickets+listOfNotNull(ticket)).all{it.ownerId==owner&&it.id.isNotBlank()&&it.state in listOf("open","closed")&&it.priority in 0..2&&
      (it.membershipLane!=true||it.priority in 1..2) &&
      (it.legacyTeamLane!=true||it.priority==2&&it.membershipLane!=true)})
  require(legacyTeamCanReply==null||ticket?.legacyTeamLane==true)
  require(threadMessageLimit==null||(ticket!=null&&threadMessageLimit in 1..100&&messages.size<=threadMessageLimit&&
      messages.distinctBy{it.id}.size==messages.size))
  require(expectedTicket==null||ticket?.id==expectedTicket)
  require(pageCursor==null||pageCursor.length in 3..150)
  require(nextCursor==null||(nextCursor.length in 3..150&&nextCursor!=pageCursor&&tickets.isNotEmpty()))
  require((pageCursor==null&&nextCursor==null)||ticket==null)
  require(messages.all{it.id.isNotBlank()&&it.role in listOf("staff","user")&&it.body.isNotBlank()})
  return this
 }
}
@kotlinx.serialization.Serializable
data class AnuxeveSupportWrite(val action:String,val ticketId:String="",val clientId:String="",val subject:String="",val category:String="help",val body:String="",val staff:Boolean=false,val closeReview:String?=null,val messageReceiptVersion:Int?=null,val membershipLane:Boolean=false,val legacyTeamLane:Boolean=false)

@kotlinx.serialization.Serializable
data class AnuxeveSupportOperation(val action:String,val clientId:String,val ticketId:String){
 fun validated():AnuxeveSupportOperation{
  require(clientId.matches(Regex("[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")))
  require(action=="create"&&ticketId.isEmpty()||action=="reply"&&ticketId.matches(Regex("[0-9a-f]{32}")))
  return this
 }
}
@kotlinx.serialization.Serializable
data class AnuxeveSupportOperationReceipt(
 val version:Int,val ownerId:String,val action:String,val clientId:String,val requestTicketId:String,
 val state:String,val ticketId:String?=null,val messageId:String?=null,
){
 fun confirmed(owner:String,operation:AnuxeveSupportOperation):AnuxeveSupportOperationReceipt{
  val nativeId=Regex("[0-9a-f]{32}")
  require(version==1&&ownerId==owner&&action==operation.action&&clientId==operation.clientId&&requestTicketId==operation.ticketId)
  require(when(state){
   "accepted" -> ticketId?.matches(nativeId)==true&&messageId?.matches(nativeId)==true&&(action=="create"||ticketId==requestTicketId)
   "notObserved" -> ticketId==null&&messageId==null
   else -> false
  })
  return this
 }
}

@Serializable
data class AnuxeveExpressionOptions(val moods:List<String>,val auras:List<String>,val bios:List<String>,
    val layouts:List<String>?=null,val nameMotion:Boolean?=null,val avatarExpression:Boolean?=null,
    val bioFonts:List<String>?=null,val bioTreatment:Boolean?=null,val bioAnimation:Boolean?=null,val statusMotions:List<String>?=null){
    val confirmedStatusMotions:List<String> get()=anuxeveStatusMotions.takeIf{it==statusMotions}.orEmpty()
    val confirmedBioFonts:List<String> get() = anuxeveBioFonts.filter{bioFonts?.contains(it)==true}
}

@kotlinx.serialization.Serializable
data class AnuxeveActivityPresence(
 val ownerId:String,val subjectId:String,val activity:String?=null,val sharing:Boolean?=null,
 val eligible:Boolean?=null,val revision:Long?=null,val operationId:String?=null,
 val displayForSeconds:Int?=null,val manualActivityVersion:Int?=null,val manualActivity:String?=null,
 val manualDisplayForSeconds:Int?=null,
){
 fun confirmed(owner:String,subject:String):AnuxeveActivityPresence {
  require(ownerId==owner&&subjectId==subject)
  if(owner==subject)require(sharing!=null&&eligible!=null&&revision!=null&&revision>=0&&activity==null&&displayForSeconds==null&&
   (manualActivityVersion==null||manualActivityVersion==1)&&
   (manualActivity==null||(manualActivityVersion==1&&sharing==true&&eligible==true&&manualActivity in setOf("declared-game","declared-music")))&&
   (manualDisplayForSeconds==null||manualActivity!=null&&manualDisplayForSeconds in 0..600))
  else require(sharing==null&&eligible==null&&revision==null&&operationId==null&&manualActivityVersion==null&&manualActivity==null&&manualDisplayForSeconds==null&&
   activity in listOf(null,"anuxeve","profile-audio","declared-game","declared-music")
   && (displayForSeconds==null || activity!=null&&displayForSeconds in 1..12))
  return this
 }
}

@kotlinx.serialization.Serializable
data class AnuxeveRoomPresence(
 val ownerId:String,val roomId:String,val peerId:String?=null,val availability:String?=null,val lastSeenAt:String?=null,
){
 fun confirmed(owner:String,room:String):AnuxeveRoomPresence {
  require(ownerId==owner&&roomId==room)
  if(peerId==null)require(availability==null&&lastSeenAt==null)
  else require(peerId.isNotBlank()&&peerId!=owner&&availability in listOf("available","away","dnd","offline")&&
   (lastSeenAt==null||runCatching{java.time.Instant.parse(lastSeenAt)}.isSuccess))
  return this
 }
 fun label():String?=when(availability){
  "available"->"Online"
  "away"->"Away"
  "dnd"->"Do not disturb"
  "offline"->lastSeenAt?.let { raw ->
   val stamp=runCatching{java.time.Instant.parse(raw)}.getOrNull()
   stamp?.let {
    val minutes=java.time.Duration.between(it,java.time.Instant.now()).toMinutes().coerceAtLeast(0)
    when{
     minutes<1->"Last seen just now"
     minutes<60->"Last seen ${minutes}m ago"
     minutes<1440->"Last seen ${minutes/60}h ago"
     else->"Last seen ${minutes/1440}d ago"
    }
   }
  } ?: "Offline"
  else->null
 }
}

@kotlinx.serialization.Serializable
data class AnuxeveLiveTyper(val roomId:String,val userId:String,val name:String,val visibleForMillis:Int?=null)
@kotlinx.serialization.Serializable
data class AnuxeveLiveSnapshot(val ownerId:String,val version:Int,val fingerprint:String,val onlineIds:List<String>,val typers:List<AnuxeveLiveTyper>){
 fun confirmed(owner:String):AnuxeveLiveSnapshot{
  require(ownerId==owner&&version==1&&fingerprint.matches(Regex("[a-f0-9]{64}")))
  require(onlineIds.size<=500&&onlineIds.distinct().size==onlineIds.size&&onlineIds.all{it.isNotBlank()&&it!=owner})
  require(typers.size<=200&&typers.distinctBy{it.roomId to it.userId}.size==typers.size&&typers.all{
    it.roomId.isNotBlank()&&it.userId.isNotBlank()&&it.userId!=owner&&
      (it.visibleForMillis==null||it.visibleForMillis in 0..4_000)
  })
  return this
 }
}

@kotlinx.serialization.Serializable
data class AnuxeveNativeIceServer(val urls:List<String>,val username:String,val credential:String){
    fun valid()=urls.isNotEmpty()&&urls.size<=4&&urls.all{it.startsWith("turn:")||it.startsWith("turns:")}&&username.isNotBlank()&&credential.isNotBlank()
}
@kotlinx.serialization.Serializable
data class AnuxeveNativeCallConfig(val ownerId:String,val available:Boolean,val iceServers:List<AnuxeveNativeIceServer>,val expiresAt:String?=null)
@kotlinx.serialization.Serializable
data class AnuxeveNativeCallPayload(
    val callId:String,val conversationId:String,val from:String,val to:String,val kind:String,
    val sdp:String?=null,val candidate:String?=null,val sdpMid:String?=null,val sdpMLineIndex:Int?=null,
    val reason:String?=null,val durationSec:Long?=null,val callerName:String?=null,val callerColor:String?=null,val callerAvatar:String?=null
){
    fun valid(owner:String)=to==owner&&from.isNotBlank()&&from!=owner&&callId.matches(Regex("[A-Za-z0-9_-]{16,64}"))&&conversationId.isNotBlank()&&kind in setOf("voice","video")
}
@kotlinx.serialization.Serializable
data class AnuxeveNativeCallSignal(val seq:Long,val event:String,val payload:AnuxeveNativeCallPayload)
@kotlinx.serialization.Serializable
data class AnuxeveNativeCallFeed(
    val ownerId:String,val version:Int,val nextCursor:Long,val signals:List<AnuxeveNativeCallSignal>,
    val active:List<AnuxeveNativeCallPayload>,val activeComplete:Boolean?=null,
    val requestedAfter:Long?=null,
    val mediaLeaseVersion: Int? = null, val retainedCallId: String? = null, val mediaLeaseRenewed: Boolean? = null,
){
    fun confirmsMediaLease(requestedCall: String?): Boolean =
        if (mediaLeaseVersion == null) retainedCallId == null && mediaLeaseRenewed == null
        else mediaLeaseVersion == 1 && retainedCallId == requestedCall.orEmpty() &&
            mediaLeaseRenewed != null && (requestedCall != null || mediaLeaseRenewed == false)

    fun confirmed(owner:String,after:Long):AnuxeveNativeCallFeed{
        require(ownerId==owner&&version==1&&(requestedAfter==null||requestedAfter==after)&&signals.size<=100&&active.size<=10&&active.map{it.callId}.distinct().size==active.size&&active.all{it.valid(owner)})
        val identities = active.associateBy { it.callId }.toMutableMap()
        var last=after
        for(s in signals){
            require(s.seq>last&&s.payload.valid(owner)&&s.event in setOf("call:offer","call:answer","call:ice","call:reject","call:cancel","call:hangup"))
            val seen = identities[s.payload.callId]
            require(seen == null || (seen.conversationId == s.payload.conversationId &&
                seen.from == s.payload.from && seen.to == s.payload.to && seen.kind == s.payload.kind))
            if (seen == null) identities[s.payload.callId] = s.payload
            if(s.event=="call:offer"||s.event=="call:answer")require(s.payload.sdp?.startsWith("v=0")==true)
            if(s.event=="call:ice")require(s.payload.candidate?.isNotBlank()==true)
            last=s.seq
        }
        require(nextCursor==last)
        return this
    }
}


@Serializable
data class NativeVoiceBioClip(val path: String, val durationMs: Int, val visibilityReceipt: String? = null) {
    fun validFor(subject: String): Boolean {
        val prefix = "/api/uploads/voice-bio/$subject/"
        return path.startsWith(prefix) && path.removePrefix(prefix).matches(Regex("[0-9a-f]{32}")) &&
            durationMs in 500..15000 &&
            (visibilityReceipt == null || visibilityReceipt.matches(Regex("[a-f0-9]{64}")))
    }
}
@Serializable
data class ProfileAudioShareOperation(val operationId:String,val assetId:String,val reviewedRevision:Long,val revision:Long,val visibility:String) {
    fun confirms(id:String,asset:String,prior:Long,desired:String)=
        operationId==id&&assetId==asset&&reviewedRevision==prior&&visibility==desired
}
private fun validAudioSharing(version:Int?,asset:String?,op:ProfileAudioShareOperation?,revision:Long,visibility:String,hasRecording:Boolean):Boolean {
    if(version==null)return asset==null&&op==null
    if(version!=1||(asset!=null)!=hasRecording||(asset!=null&&!asset.matches(Regex("[a-f0-9]{32}"))))return false
    return op?.let{isGlobalSendId(it.operationId)&&it.assetId==asset&&it.reviewedRevision>=0&&it.revision>=it.reviewedRevision&&
        it.revision-it.reviewedRevision<=1&&it.revision==revision&&it.visibility==visibility}!=false
}
@Serializable
data class NativeVoiceBioSettings(val revision:Long,val visibility:String,val canRecord:Boolean,val hasRecording:Boolean,
    val sharingVersion:Int?=null,val assetId:String?=null,val sharingOperation:ProfileAudioShareOperation?=null)
@Serializable
data class NativeVoiceBio(
    val voiceBioVersion: Int, val viewerId: String, val subjectId: String,
    val clip: NativeVoiceBioClip? = null, val settings: NativeVoiceBioSettings? = null,
) {
    fun confirmed(owner: String, subject: String): NativeVoiceBio {
        require(voiceBioVersion == 1 && viewerId == owner && subjectId == subject && (clip?.validFor(subject) ?: true))
        require(if (owner == subject) settings != null && settings.revision in 0L until Long.MAX_VALUE &&
            settings.visibility in setOf("private", "connections") &&
            ((clip != null) == (settings.canRecord && settings.hasRecording)) &&
            validAudioSharing(settings.sharingVersion,settings.assetId,settings.sharingOperation,settings.revision,settings.visibility,settings.hasRecording) else settings == null && clip != null)
        return this
    }
}


@Serializable
data class NativePriorityListEntry(val peerId:String,val name:String,val username:String,val revision:Long,val connectionRevision:Long?=null)

@Serializable
data class NativePriorityList(
    val priorityVersion:Int,val userId:String,val after:String,
    val entries:List<NativePriorityListEntry>,val next:String?=null,val available:Boolean=false,
    val priorityOperationVersion:Int?=null,val priorityRecoveryVersion:Int?=null,val search:String?=null,
) {
    fun confirmed(owner:String, cursor:String?, expectedAvailable:Boolean=false,expectedSearch:String=""):NativePriorityList {
        val id=Regex("[A-Za-z0-9_-]{1,128}")
        require(priorityVersion==1&&userId==owner&&after==cursor.orEmpty()&&entries.size<=30&&available==expectedAvailable&&search.orEmpty()==expectedSearch)
        require(priorityOperationVersion==null||priorityOperationVersion==1)
        require(entries.map{it.peerId}.toSet().size==entries.size)
        require(entries.all{it.peerId!=owner&&it.peerId!=after&&id.matches(it.peerId)&&
            (if (available) it.revision>=0 && (it.connectionRevision ?: 0)>0
             else it.revision>0 && (it.connectionRevision==null||it.connectionRevision>0))})
        require(next==null||(entries.size==30&&next==entries.lastOrNull()?.peerId))
        return this
    }
}

@Serializable
data class NativePriorityOperation(val operationId:String,val reviewedRevision:Long,val revision:Long,
    val connectionRevision:Long,val enabled:Boolean,val requestedEnabled:Boolean?=null,val cancelled:Boolean=false) {
    fun valid()=isGlobalSendId(operationId)&&reviewedRevision>=0&&revision>=reviewedRevision&&
        revision-reviewedRevision<=1&&connectionRevision>0&&
        (if(cancelled)requestedEnabled!=null&&revision>reviewedRevision else requestedEnabled==null||requestedEnabled==enabled)
}

@Serializable
data class NativePriorityContact(
    val priorityVersion: Int, val userId: String, val peerId: String, val revision: Long,
    val eligible: Boolean, val enabled: Boolean, val connectionRevision:Long?=null,
    val priorityOperationVersion:Int?=null,val operation:NativePriorityOperation?=null,val priorityRecoveryVersion:Int?=null,
) {
    fun confirmed(owner: String, peer: String): NativePriorityContact {
        require(priorityVersion == 1 && userId == owner && peerId == peer && revision >= 0 && (!enabled || eligible) &&
            (connectionRevision == null || eligible && connectionRevision > 0))
        require(priorityOperationVersion==null||priorityOperationVersion==1)
        require(operation?.let{priorityOperationVersion==1&&eligible&&it.valid()&&it.enabled==enabled&&
            it.revision==revision&&it.connectionRevision==connectionRevision}!=false)
        return this
    }
    fun confirmsOperation(id:String,reviewed:Long,connection:Long,desired:Boolean):Boolean =
        operation?.let{priorityOperationVersion==1&&it.operationId==id&&it.reviewedRevision==reviewed&&
            it.connectionRevision==connection&&(it.requestedEnabled?:it.enabled)==desired}==true
}

@Serializable
data class PriorityRecoveryIntent(val peer:String,val enabled:Boolean,val revision:Long,val connectionRevision:Long,
    val operationId:String,val cancelRequested:Boolean=false) {
    fun valid() = peer.matches(Regex("[A-Za-z0-9_-]{1,128}")) && revision>=0 &&
        connectionRevision>0 && isGlobalSendId(operationId)
    fun matches(state:NativePriorityContact)=state.peerId==peer &&
        state.confirmsOperation(operationId,revision,connectionRevision,enabled)
    fun superseded(state:NativePriorityContact)=state.peerId==peer &&
        (!state.eligible || state.connectionRevision!=connectionRevision || state.revision>revision)
}
enum class PriorityRecoveryOutcome { APPLIED,CANCELLED,SUPERSEDED,PENDING }

@Serializable
data class ProfileAudioUseProof(val version:Int,val viewerId:String,val subjectId:String,val assetId:String,
    val kind:String,val bytes:Int,val sha256:String,val validForMs:Long?=null,val visibilityReceipt:String?=null) {
    fun confirms(viewer:String,subject:String,asset:String,expectedKind:String,size:Int,digest:String)=
        version==1&&viewerId==viewer&&subjectId==subject&&assetId==asset&&kind==expectedKind&&bytes==size&&sha256==digest
}

@Serializable
data class ProfileAudioPublication(val path:String,val key:String,val revision:Long,val visibility:String,val digest:String?=null) {
    fun valid()=path.matches(Regex("(/api/uploads/)?[a-f0-9]{32}[.]wav"))&&isGlobalSendId(key)&&
        revision in 0L until Long.MAX_VALUE&&visibility in setOf("private","connections")&&
        (digest==null||digest.matches(Regex("[a-f0-9]{64}")))
    fun confirmed(owner:String,route:String,actualPath:String?,actualRevision:Long?,actualVisibility:String?):Boolean =
        valid()&&actualRevision==revision+1&&actualVisibility==visibility&&
            actualPath=="/api/uploads/$route/$owner/${path.substringAfterLast('/').removeSuffix(".wav")}"
}

@Serializable
data class ProfileAudioExpiryObservation(val version:Int,val ownerId:String,val state:String,
    val path:String?=null,val uploadKey:String?=null,val sha256:String?=null) {
    fun confirmed(viewer:String,choice:ProfileAudioPublication):Boolean {
        require(version==1&&ownerId==viewer)
        return when(state){
            "notObserved"->{require(path==null&&uploadKey==null&&sha256==null);false}
            "expiredUnused"->{require(choice.digest!=null&&path==choice.path&&uploadKey==choice.key&&sha256==choice.digest);true}
            else->error("Invalid audio expiry observation.")
        }
    }
}
data class AuthorizedProfileAudio(val bytes:ByteArray,val subject:String,val kind:String,val path:String,
    val digest:String,val deadlineElapsedMs:Long,val visibilityReceipt:String?=null) {
    fun validPath()=kind in setOf("voice-bio","profile-soundtrack")&&subject.matches(Regex("[A-Za-z0-9_-]{1,128}"))&&
        path.startsWith("/api/uploads/$kind/$subject/")&&path.substringAfterLast('/').matches(Regex("[A-Za-z0-9_-]{1,128}"))&&
        path=="/api/uploads/$kind/$subject/${path.substringAfterLast('/')}"
}

@Serializable
data class ProfileSoundtrackClip(val path: String, val durationMs: Int, val visibilityReceipt: String? = null) {
    fun validFor(subject: String): Boolean {
        val prefix = "/api/uploads/profile-soundtrack/$subject/"
        return subject.matches(Regex("[A-Za-z0-9_-]{1,128}")) && path.startsWith(prefix) &&
            path.removePrefix(prefix).matches(Regex("[0-9a-f]{32}")) && durationMs in 500..15000 &&
            (visibilityReceipt == null || visibilityReceipt.matches(Regex("[a-f0-9]{64}")))
    }
}

@Serializable
data class ProfileSoundtrackSettings(val revision:Long,val visibility:String,val canUpload:Boolean,val hasRecording:Boolean,
    val sharingVersion:Int?=null,val assetId:String?=null,val sharingOperation:ProfileAudioShareOperation?=null)

@Serializable
data class ProfileSoundtrack(
    val soundtrackVersion: Int, val viewerId: String, val subjectId: String,
    val clip: ProfileSoundtrackClip? = null, val settings: ProfileSoundtrackSettings? = null,
) {
    fun confirmed(viewer: String, subject: String): ProfileSoundtrack {
        require(soundtrackVersion == 1 && viewerId == viewer && subjectId == subject &&
            (clip?.validFor(subject) ?: true))
        require(if (viewer != subject) settings == null && clip != null
            else settings != null && settings.revision >= 0 && settings.visibility in setOf("private", "connections") &&
                (clip == null || (settings.hasRecording && settings.canUpload)) &&
                validAudioSharing(settings.sharingVersion,settings.assetId,settings.sharingOperation,settings.revision,settings.visibility,settings.hasRecording))
        return this
    }
}

@Serializable
data class DiscoveryBoostReceipt(
    val boostVersion:Int,val ownerId:String,val eligible:Boolean,val active:Boolean,val revision:Long,
    val activeUntil:String?,val nextAvailableAt:String?,val serverTime:String,val clientId:String?=null,
    val discoveryRevision:Long?=null,
) {
    fun confirmed(owner:String, operation:String?=null):DiscoveryBoostReceipt {
        val now=java.time.Instant.parse(serverTime)
        val until=activeUntil?.let(java.time.Instant::parse)
        nextAvailableAt?.let(java.time.Instant::parse)
        require(boostVersion==1 && ownerId==owner && revision>=0 && revision<Long.MAX_VALUE && (discoveryRevision ?: 0L) >= 0L && clientId==operation &&
            active==(until!=null) && (until==null || (eligible && until.isAfter(now) && !until.isAfter(now.plusSeconds(1860)))))
        return this
    }
    fun canStart():Boolean = eligible && !active && discoveryRevision != null && nextAvailableAt?.let {
        !java.time.Instant.parse(it).isAfter(java.time.Instant.parse(serverTime))
    } != false
}

@Serializable
data class NativePlayStoreOffer(val productId: String, val basePlanId: String, val tier: String)

@Serializable
data class NativePlayStoreCatalog(
    val catalogVersion: Int, val ownerId: String, val provider: String, val available: Boolean,
    val applicationId: String, val accountBinding: String, val offers: List<NativePlayStoreOffer>,
    val environment: String = "production",
    val checkoutPolicyVersion: String = "",
    val otherPaidStore: String = "",
) {
    val checkoutReady: Boolean get() = available && checkoutPolicyVersion.isNotEmpty() && otherPaidStore.isEmpty()
    fun confirmed(owner: String, application: String): NativePlayStoreCatalog {
        require(catalogVersion == 1 && ownerId == owner && provider == "play" &&
            (environment == "production" || (environment == "review" && !available)))
        require(otherPaidStore.isEmpty() ||
            (otherPaidStore == "apple" && environment == "production" && checkoutPolicyVersion.isEmpty()))
        require(checkoutPolicyVersion.isEmpty() ||
            (available && Regex("[a-f0-9]{64}").matches(checkoutPolicyVersion)))
        require(offers.size <= 16 && offers.map { it.productId to it.basePlanId }.distinct().size == offers.size)
        require(offers.all {
            Regex("[a-z0-9][a-z0-9_.-]{0,148}").matches(it.productId) &&
                Regex("[a-z0-9][a-z0-9-]{0,62}").matches(it.basePlanId) && it.tier in setOf("pro", "elite")
        })
        require(if (available) applicationId == application && Regex("[a-f0-9]{64}").matches(accountBinding) &&
            offers.isNotEmpty() else applicationId.isEmpty() && accountBinding.isEmpty() && offers.isEmpty())
        return this
    }
}

@Serializable
data class NativePlayStoreClaim(
    val claimVersion: Int, val ownerId: String, val provider: String, val nonce: String,
    val tier: String, val eligible: Boolean, val environment: String = "production",
) {
    fun confirmed(owner: String, operation: String): NativePlayStoreClaim {
        require(claimVersion == 1 && ownerId == owner && provider == "play" && nonce == operation &&
            environment == "production")
        require(if (eligible) tier in setOf("pro", "elite") else tier.isEmpty())
        return this
    }
}

@Serializable
data class NativePaidChatTheme(
    val version: Int, val ownerId: String, val theme: String, val revision: Long,
    val canCustomize: Boolean, val displayForMillis: Long,
) {
    fun confirmed(owner: String): NativePaidChatTheme {
        require(version == 1 && ownerId == owner && owner.isNotBlank() && revision in 0L until Long.MAX_VALUE)
        require(theme in setOf("standard", "aurora", "neon", "ember") &&
            (if (canCustomize) displayForMillis in 1L..25_000L else theme == "standard" && displayForMillis == 0L))
        return this
    }
}

@kotlinx.serialization.Serializable
data class ProfileTrackLink(val provider: String, val id: String) {
    val url: String? get() = when {
        provider == "spotify" && id.matches(Regex("[A-Za-z0-9]{22}")) -> "https://open.spotify.com/track/$id"
        provider == "youtube" && id.matches(Regex("[A-Za-z0-9_-]{11}")) -> "https://www.youtube.com/watch?v=$id"
        else -> null
    }
    val serviceName: String get() = if (provider == "spotify") "Spotify" else "YouTube"

    companion object {
        fun normalize(input: String): ProfileTrackLink? = runCatching {
            val raw = input.trim()
            if (raw.isEmpty() || raw.toByteArray(Charsets.UTF_8).size > 2048) return null
            val uri = java.net.URI(raw)
            val host = uri.host?.lowercase(java.util.Locale.ROOT) ?: return null
            if (uri.scheme != "https" || uri.isOpaque || uri.rawUserInfo != null || uri.port != -1 ||
                !uri.rawAuthority.equals(uri.host, ignoreCase = true) || uri.rawPath != uri.path) return null
            val path = uri.path.orEmpty()
            val parts = path.removePrefix("/").split("/")
            val params = uri.rawQuery.orEmpty().split("&").filter { it.isNotEmpty() }.map {
                val pair = it.split("=", limit = 2)
                java.net.URLDecoder.decode(pair[0], "UTF-8") to
                    java.net.URLDecoder.decode(pair.getOrElse(1) { "" }, "UTF-8")
            }
            val result = when (host) {
                "open.spotify.com" -> {
                    val track = if (parts.size == 3 && parts[0].matches(Regex("intl-[a-z]{2}(?:-[A-Za-z]{2})?")))
                        parts.drop(1) else parts
                    if (track.size != 2 || track[0] != "track") return null
                    ProfileTrackLink("spotify", track[1])
                }
                "youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com" -> {
                    val id = params.filter { it.first == "v" }.singleOrNull()?.second ?: return null
                    if (path != "/watch") return null
                    ProfileTrackLink("youtube", id)
                }
                "youtu.be" -> ProfileTrackLink("youtube", parts.singleOrNull() ?: return null)
                else -> return null
            }
            result.takeIf { it.url != null }
        }.getOrNull()
    }
}

@kotlinx.serialization.Serializable
data class ProfileTrackReceipt(
    val trackVersion: Int,
    val viewerId: String,
    val subjectId: String,
    val track: ProfileTrackLink? = null,
    val settings: Settings? = null,
    val operationId: String? = null,
    val visibilityReceipt: String? = null,
    val displayForMillis: Long? = null
) {
    @kotlinx.serialization.Serializable
    data class Settings(val visibility: String, val revision: Long, val canLink: Boolean)

    fun confirmed(viewer: String, subject: String): ProfileTrackReceipt = apply {
        require(trackVersion == 1 && viewerId == viewer && subjectId == subject)
        require(track == null || track.url != null)
        if (viewer == subject) {
            require(visibilityReceipt == null && displayForMillis == null)
            val state = requireNotNull(settings)
            require(state.revision in 0 until (1L shl 62) && state.visibility in setOf("private", "connections"))
            require(track != null || state.visibility == "private")
        } else {
            require(settings == null && track != null && operationId == null)
            require((visibilityReceipt == null && displayForMillis == null) ||
                (visibilityReceipt?.matches(Regex("[a-f0-9]{64}")) == true && displayForMillis != null &&
                    displayForMillis in 1L..25_000L))
        }
    }
}
