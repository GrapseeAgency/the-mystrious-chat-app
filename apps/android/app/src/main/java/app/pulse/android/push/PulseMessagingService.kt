package app.pulse.android.push

import android.app.PendingIntent
import android.content.Intent
import android.net.Uri
import android.util.Log
import androidx.core.app.NotificationCompat
import app.pulse.core.link.PulseDeepLink
import app.pulse.android.notify.PulseReplyPayload
import app.pulse.feature.calls.CallRingNotifier
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import dagger.hilt.android.AndroidEntryPoint
import javax.inject.Inject
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.first

/**
 * R8 Task 3-c - the FCM entry point. The system only ever starts this service
 * when a FirebaseApp is initialized (PulsePush.init with baked credentials) -
 * with no config it stays dormant, which IS the fail-closed behavior.
 *
 * Push envelope (server fanout contract, src/lib/push/transport.ts):
 *   Capability-enabled messages/calls use data-only delivery (including cold starts).
 *   Legacy messages retain notification { title, body } + data { kind, conversationId, messageId?,
 *   callKind?, callerName? } with kind = message | gcall | call.
 *
 *   message → the "Messages" channel (default); tap deep-links into the
 *             conversation (pulse://room/<id>[?jump=<messageId>]).
 *   gcall | call → the "Calls" channel (high priority, sound + vibration)
 *             via the shared CallRingNotifier (full-screen intent when the
 *             system allows it); the tap lands in the conversation where the
 *             ring/ongoing banners + join controls live.
 */
@AndroidEntryPoint
class PulseMessagingService : FirebaseMessagingService() {

    @Inject lateinit var prefs: app.pulse.domain.repository.PulsePrefsStore
    @Inject lateinit var manifestEndpoints:app.pulse.data.remote.ManifestEndpoints
    @Inject lateinit var signedSession: app.pulse.data.local.SessionTokenStore

    @Inject lateinit var repository: app.pulse.domain.repository.PulseRepository
    @Inject lateinit var callEngine:dagger.Lazy<app.pulse.feature.calls.CallEngine>
    @Inject lateinit var groupCallEngine:dagger.Lazy<app.pulse.feature.calls.GroupCallEngine>

    private val io = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    override fun onNewToken(token: String) {
        Log.i(TAG, "FCM token rotated (length=${token.length})")
        PulsePush.onNewToken(repository, token)
    }

    /**
     * FCM collapsed >100 pending messages into this event - the collapsed
     * payloads never reached onMessageReceived. The honest recovery is the
     * same reconciliation the worker performs: resync the inbox from the
     * server instead of trusting a possibly-stale tray.
     */
    override fun onDeletedMessages() {
        Log.i(TAG, "FCM collapsed pending messages - resync")
        val owner = repository.viewerId ?: runCatching { kotlinx.coroutines.runBlocking {
            kotlinx.coroutines.withTimeoutOrNull(2_000) { prefs.viewerId.first() }
        } }.getOrNull()
        if (owner != null) app.pulse.android.OutboxWorker.enqueue(this, owner)
    }

    /** Cross-gateway provenance: a push stamped with a foreign gateway's
     * origin must not render or act here, even if ids collide across
     * deployments. Absent origin = legacy registration (accepted). */
    private fun foreignGateway(origin: String?): Boolean =
        PushOriginGate.isForeign(
            origin,
            app.pulse.core.PulseEndpoints.gatewayHttpUrl.takeIf { app.pulse.core.PulseEndpoints.isConfigured },
        )

    override fun onMessageReceived(message: RemoteMessage) {
        val ticket = PulsePush.attentionTicket()
        val data = message.data
        val nativeSource=app.pulse.domain.model.NativeCallAlert.isNativeSource(data["attentionSource"])
        val recipient = data["recipientUserId"]
        val kind = data["kind"] ?: "message"
        val canonicalMessage = kind == "message" && data["attentionSource"] == "go-snapshot-v1"
        // Canonical cold starts resolve the persisted gateway before comparison.
        if(!nativeSource && !canonicalMessage && foreignGateway(data["origin"])) return
        if (canonicalMessage) {
            val config = app.pulse.core.PulseEndpoints
            val gateway = config.gatewayHttpUrl.takeIf { config.isConfigured && it.isNotBlank() } ?: runCatching {
                kotlinx.coroutines.runBlocking { kotlinx.coroutines.withTimeoutOrNull(1_200) {
                    prefs.serverBase.first()?.takeIf { it.isNotBlank() } ?: manifestEndpoints.readPersistedGateway()
                } }
            }.getOrNull()
            val origin = PushOriginGate.normalize(data["origin"])
            val identity = Regex("[A-Za-z0-9_-]{1,128}")
            val expires = data["expiresAt"]?.let { app.pulse.domain.sync.messageExpiryEpochMs(it) }
            if (origin == null || gateway == null || origin != PushOriginGate.normalize(gateway) ||
                recipient?.matches(identity) != true || data["conversationId"]?.matches(identity) != true ||
                data["messageId"]?.matches(identity) != true ||
                expires == null || expires <= System.currentTimeMillis()) return
        }
        if(nativeSource && kind !in setOf("call","gcall"))return
        // Retraction and read-state are invalidations, not expiring content.
        if (kind != "retract" && kind != "read-state") data["expiresAt"]?.let { expiry ->
            if ((app.pulse.domain.sync.messageExpiryEpochMs(expiry) ?: Long.MIN_VALUE) <= System.currentTimeMillis()) return
        }
        if (kind == "read-state") {
            // Cold FCM delivery can precede repository startup. The durable worker
            // checks the persisted owner; this hint never creates a notification or Seen.
            if (!recipient.isNullOrBlank()) app.pulse.android.OutboxWorker.enqueue(this, recipient, data["conversationId"])
            return
        }
        // Inbox reconciliation is independent of notification permission or a
        // short cold-owner lookup. The worker revalidates the durable recipient.
        if (kind == "message" && !recipient.isNullOrBlank()) {
            app.pulse.android.OutboxWorker.enqueue(this, recipient, data["conversationId"])
        }
        // Modern message pushes are data-only, so cold-process delivery reaches
        // this guard too. Loading the durable owner must not depend on a UI
        // having started the repository. Only a bound call may make a
        // short, optional signed read before presenting its generic alert.
        val owner = repository.viewerId ?: runCatching { kotlinx.coroutines.runBlocking {
            kotlinx.coroutines.withTimeoutOrNull(2_000) { prefs.viewerId.first() }
        } }.getOrNull()
        if (owner.isNullOrBlank() || (recipient != null && recipient != owner)) return
        val conversationId = data["conversationId"]
        val nativeScope = if (nativeSource || canonicalMessage) {
            val origin = PushOriginGate.normalize(data["origin"]) ?: return
            val binding = runCatching { kotlinx.coroutines.runBlocking {
                kotlinx.coroutines.withTimeoutOrNull(1_200) {
                    val credential = signedSession.load()?.takeIf { it.isNotBlank() }
                    if (credential == null) null else credential to prefs.viewerId.first()
                }
            } }.getOrNull() ?: return
            val (credential, storedOwner) = binding
            if (storedOwner != owner || recipient != storedOwner) return
            val liveScope = repository.pushRegistrationScope()
            if (liveScope != null && (liveScope.owner != owner || PushOriginGate.normalize(liveScope.gateway) != origin)) return
            val current: () -> Boolean = {
                val endpoint = app.pulse.core.PulseEndpoints
                PulsePush.isAttentionCurrent(ticket) && !signedSession.invalidated.value &&
                    signedSession.cached == credential && (repository.viewerId == null || repository.viewerId == owner) &&
                    (liveScope == null || repository.pushRegistrationScope() == liveScope) &&
                    (!endpoint.isConfigured || PushOriginGate.normalize(endpoint.gatewayHttpUrl) == origin)
            }
            if (!current()) return
            current
        } else null
        // Provider TTL cannot erase a tray entry that already rendered; the
        // server's retract push is the recall path. Cancel by the per-message
        // tag identity (same math the message notification posted under).
        if (kind == "retract") {
            val messageId = data["messageId"]
            val gateway = app.pulse.domain.sync.NotificationGateway.key(data["origin"])
            if (gateway != null && !conversationId.isNullOrBlank() && !messageId.isNullOrBlank() && !recipient.isNullOrBlank()) {
                val identity = app.pulse.domain.sync.MessageNotificationIdentity(recipient, conversationId, messageId, gateway)
                runCatching {
                    val nm = getSystemService(NOTIFICATION_SERVICE) as android.app.NotificationManager
                    PulseMessageNotifications.postGrouped {
                        nm.cancel(identity.tag, 0)
                        PulseMessageNotifications.clearEmptySummary(nm, recipient, conversationId, gateway)
                    }
                }
            }
            return
        }
        val notification = message.notification
        val title = notification?.title ?: data["title"] ?: "Pulse"
        val body = notification?.body ?: data["body"] ?: ""
        Log.d(TAG, "push received kind=$kind")

        when (kind) {
            "gcall", "call" -> {
                val deadline = data["expiresAt"]?.let { app.pulse.domain.sync.messageExpiryEpochMs(it) }
                if (kind == "gcall" && (data["callId"].isNullOrBlank() || deadline == null)) return
                // Socket/push dedup: a foregrounded app with a live socket already
                // rings in-app from the realtime event; a second OS banner would be
                // duplicate attention on the same device.
                // A cold FCM callback can run before PulseApplication
                // hydrates its in-memory gateway. Read the same persisted
                // precedence without reconfiguring anything from push data.
                val gateway=if(nativeSource){
                    app.pulse.core.PulseEndpoints.gatewayHttpUrl.takeIf{it.isNotBlank()} ?: runCatching{
                        kotlinx.coroutines.runBlocking{ kotlinx.coroutines.withTimeoutOrNull(1_200){
                            prefs.serverBase.first()?.takeIf{it.isNotBlank()} ?: manifestEndpoints.readPersistedGateway()
                        } }
                    }.getOrNull()
                }else null
                val alert=if(nativeSource){
                    val parsed=app.pulse.domain.model.NativeCallAlert.decode(data["attentionSource"],kind,data["callId"],
                        conversationId,recipient,data["origin"],data["expiresAt"]) ?: return
                    if(!parsed.validFor(owner,gateway))return
                    parsed
                }else null
                if (alert!=null) {
                    val quiet = runCatching { kotlinx.coroutines.runBlocking {
                        kotlinx.coroutines.withTimeoutOrNull(1_000) {
                            combine(prefs.quietHoursOn, prefs.quietStart, prefs.quietEnd, repository.pulsePrefs) {
                                    enabled, start, end, accountPrefs ->
                                accountPrefs.presenceMode == "dnd" ||
                                    app.pulse.protocol.PulseWave8Logic.isQuietHoursNow(enabled, start, end)
                            }.first()
                        }
                    } }.getOrNull()
                    if (quiet != false) return
                }
                val handledInApp = app.pulse.android.notify.IncomingAttention.foreground && runCatching {
                    when{
                        alert!=null&&alert.kind=="gcall"->{
                            val snapshot=groupCallEngine.get().snapshot.value
                            val ring=snapshot.ring
                            snapshot.meId==alert.recipient && ring!=null && ring.conversationId==alert.roomId &&
                                ring.callId==alert.callId && ring.expiresAtMs>System.currentTimeMillis()
                        }
                        alert!=null&&alert.kind=="call"->{
                            val snapshot=callEngine.get().snapshot.value
                            repository.viewerId==alert.recipient &&
                                snapshot.state==app.pulse.domain.model.CallState.INCOMING_RINGING &&
                                snapshot.conversationId==alert.roomId && snapshot.callId==alert.callId
                        }
                        else->kotlinx.coroutines.runBlocking{
                            kotlinx.coroutines.withTimeoutOrNull(500){repository.observeConnected().first()}==true
                        }
                    }
                }.getOrDefault(false)
                if (handledInApp) return
                if(alert!=null && !alert.validFor(repository.viewerId ?: owner,
                    app.pulse.core.PulseEndpoints.gatewayHttpUrl.takeIf{it.isNotBlank()} ?: gateway))return
                // A provider can finish delivering after the caller hangs
                // up. If an existing signed gateway is already bound, use its
                // exact ring receipt to avoid posting a known-ended call. A
                // cold or offline client keeps the generic alert; tap still
                // requires a fresh receipt, and never answers the call.
                val confirmedUntil = if (alert != null) {
                    val proofApi = repository.boundNativeCallAlerts()
                    val receipt = if (proofApi != null && proofApi.viewerId == alert.recipient) runCatching {
                        kotlinx.coroutines.runBlocking {
                            kotlinx.coroutines.withTimeoutOrNull(900) { proofApi.nativeCallAlertState(alert) }
                        }
                    }.getOrNull() else null
                    if (receipt?.isSuccess == true && receipt.getOrNull() == null) {
                        CallRingNotifier.retractNative(this, alert) { nativeScope?.invoke() == true }
                        return
                    }
                    receipt?.getOrNull()
                } else null
                val now = System.currentTimeMillis()
                if (alert != null && (nativeScope?.invoke() != true || !alert.validFor(owner, gateway, now) ||
                    (confirmedUntil != null && confirmedUntil <= now))) return
                val callerName = data["callerName"].orEmpty()
                val callKind = data["callKind"] ?: "voice"
                CallRingNotifier.showIncoming(
                    context = this,
                    title = title.ifBlank { callerName.ifBlank { "Pulse" } },
                    body = body.ifBlank {
                        if (kind == "gcall") {
                            "${callerName.ifBlank { "Someone" }} started a ${if (callKind == "video") "video" else "voice"} call"
                        } else {
                            "Incoming ${if (callKind == "video") "video" else "voice"} call"
                        }
                    },
                    conversationId = conversationId,
                    notificationId = CALL_NOTIFICATION_BASE + (conversationId?.hashCode()?.and(0x3FFFFFFF) ?: 0),
                    timeoutMillis = deadline?.let { minOf(it, confirmedUntil ?: it) - now } ?: 45_000,
                    nativeAlert=alert,
                    confirmedNativeUntil = confirmedUntil,
                    canPresentNative = { nativeScope?.invoke() == true },
                )
            }

            "message" -> {
                val handledInApp = app.pulse.android.notify.IncomingAttention.foreground && runCatching {
                    kotlinx.coroutines.runBlocking { kotlinx.coroutines.withTimeoutOrNull(500) {
                        repository.observeConnected().first()
                    } == true }
                }.getOrDefault(false)
                // The socket path already applies mute/quiet-hours/toast/sound policy.
                // This exception must come from the trusted, bound gateway.
                val bound = canonicalMessage && recipient == owner
                val priorityUntil = data["priorityContactUntil"]?.toLongOrNull()?.takeIf {
                    bound && conversationId?.startsWith("g_") == false && data["priorityContact"] == "true"
                }
                val canonical = bound
                // Go live snapshots merge history, not socket arrival events.
                // Suppressing these pushes as socket duplicates loses alerts.
                val attention = app.pulse.android.notify.IncomingAttention
                if (canonical && attention.foreground && conversationId != null &&
                    attention.activeReadingRoom == conversationId) return
                if (canonical || !handledInApp) showMessageNotification(
                    title, body, conversationId, data["messageId"], recipient ?: owner, priorityUntil,
                    if (canonical) data["messageSound"] == "true" else null,
                    canonical && data["messageVibration"] == "true",
                    origin = data["origin"],
                    expiresAt = if (canonical) data["expiresAt"]?.let { app.pulse.domain.sync.messageExpiryEpochMs(it) } else null,
                    canPresentNative = nativeScope,
                )
            }
            else -> Unit // An unknown control event is not an inbound message.
        }
    }

    private data class LocalMessagePolicy(val quiet:Boolean,val sound:Boolean,val owner:String?,val dnd:Boolean)

    /** The default-importance message push with the room deep-link tap. */
    private fun showMessageNotification(
        title: String, body: String, conversationId: String?, messageId: String?,
        recipientUserId: String?, priorityUntil: Long?, accountSound: Boolean?, vibrate: Boolean,
        origin: String?, expiresAt: Long?, canPresentNative: (() -> Boolean)?,
    ) {
        if (!PulsePush.canPostMessageNotification(this)) return
        // A push can start the process before UI preference collectors run.
        // Read the same persisted window and fail quiet if it is unavailable.
        val device = runCatching { kotlinx.coroutines.runBlocking {
            kotlinx.coroutines.withTimeoutOrNull(1_000) {
                val identityAndMode=combine(prefs.viewerId,repository.pulsePrefs){localOwner,accountPrefs->
                    localOwner to (accountPrefs.presenceMode=="dnd")
                }
                val basic = combine(prefs.quietHoursOn, prefs.quietStart, prefs.quietEnd, prefs.soundOn, identityAndMode) {
                    enabled, start, end, sound, identity ->
                    LocalMessagePolicy(app.pulse.protocol.PulseWave8Logic.isQuietHoursNow(enabled, start, end),
                        sound, identity.first, identity.second)
                }
                combine(basic, prefs.hapticsOn, prefs.messageAlertStyle) { gates, haptics, style ->
                    Triple(gates, haptics, style)
                }.first()
            }
        } }.getOrNull() ?: return
        val (local, haptics, style) = device
        // Priority can bypass a quiet-hours schedule, never explicit DND.
        // This local check also catches a queued push after DND was enabled.
        if (recipientUserId.isNullOrBlank() || local.owner != recipientUserId || local.dnd) return
        if (repository.viewerId?.let { it != recipientUserId } == true) return
        val cachedMute = if (origin != null && conversationId != null && repository.viewerId == recipientUserId) {
            val account = repository.boundToCurrentAccount()
            runCatching { kotlinx.coroutines.runBlocking {
                kotlinx.coroutines.withTimeoutOrNull(250) {
                    account.observeConversations().first().firstOrNull { it.id == conversationId }
                }
            } }.getOrNull()
        } else null
        fun canPresent(): Boolean {
            val now = System.currentTimeMillis()
            val nowSeconds = now / 1_000L
            val priority = priorityUntil != null && priorityUntil > nowSeconds && priorityUntil <= nowSeconds + 20L
            val muted = cachedMute?.let { it.mutedUntilEpoch > now || (it.mutedUntilEpoch == 0L && it.isMuted) } == true
            return canPresentNative?.invoke() != false && !muted && (expiresAt == null || expiresAt > now) &&
                (origin == null || !app.pulse.core.PulseEndpoints.isConfigured || !foreignGateway(origin)) &&
                (!local.quiet || priority) &&
                repository.viewerId?.let { it == recipientUserId } != false
        }
        if (!canPresent()) return
        PulsePush.ensureChannels(this)
        val sound = accountSound == true && local.sound
        val allowVibration = vibrate && haptics
        val attention = if (accountSound == null) PulsePush.MessageAttentionChannel(PulsePush.MESSAGES_CHANNEL_ID)
            else PulsePush.messageAttentionChannel(this, sound, allowVibration, style) ?: return
        val channel = attention.id
        val gateway = app.pulse.domain.sync.NotificationGateway.key(origin)
        val identity = if (!conversationId.isNullOrBlank() && !messageId.isNullOrBlank() && !recipientUserId.isNullOrBlank())
            app.pulse.domain.sync.MessageNotificationIdentity(recipientUserId, conversationId, messageId, gateway) else null
        val launch = identity?.takeIf { it.gatewayKey != null }?.let { scoped ->
            val uri = Uri.parse(PulseDeepLink.roomUri(scoped.conversationId, scoped.messageId)).buildUpon()
                .appendQueryParameter("notificationGateway", scoped.gatewayKey)
                .appendQueryParameter("notificationOwner", scoped.ownerId)
                .build()
            Intent(Intent.ACTION_VIEW, uri).apply {
                setPackage(packageName)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
                putExtra("recipientUserId", scoped.ownerId)
                putExtra("pulse.messageNotification", true)
                putExtra("origin", origin)
            }
        } ?: packageManager.getLaunchIntentForPackage(packageName)
        val contentPi = PendingIntent.getActivity(
            this,
            listOf(gateway, recipientUserId, conversationId, messageId).hashCode().and(0x3FFFFFFF),
            launch,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        // R77 - per-conversation tray coalescing (web sw-push.js:69-70
        // tag+renotify parity): each message keeps its own identity tag (retract
        // + read-reconcile still address the exact row) but joins a
        // pulse-<conversationId> group with a per-conversation summary, so a
        // busy room stacks under ONE tray entry instead of N.
        val signedGroup = identity?.gatewayKey != null
        // API 21–22 cannot enumerate delivered children to resolve a signed group.
        // Keep new signed alerts individually actionable on those versions.
        val groupKey = identity?.takeUnless { signedGroup && android.os.Build.VERSION.SDK_INT < 23 }
            ?.let { PulseMessageNotifications.summaryTag(it.ownerId, it.conversationId, it.gatewayKey) }
        val notification = NotificationCompat.Builder(this, channel)
            .setSmallIcon(app.pulse.android.R.drawable.ic_stat_pulse_message)
            .setContentTitle(title)
            .setContentText(body)
            .setPriority(NotificationCompat.PRIORITY_DEFAULT)
            .setContentIntent(contentPi)
            .setAutoCancel(true)
            .apply {
                if (groupKey != null) {
                    setGroup(groupKey)
                    setGroupAlertBehavior(NotificationCompat.GROUP_ALERT_CHILDREN)
                }
                if (attention.requiresSilence) setSilent(true)
                if (accountSound != null && android.os.Build.VERSION.SDK_INT < 26) {
                    if (sound) {
                        val tone = app.pulse.android.notify.MessageToneProvider.address(this@PulseMessagingService, style.sound)
                        if (tone == null) setDefaults(NotificationCompat.DEFAULT_SOUND) else setSound(tone)
                    }
                    if (allowVibration) setVibrate(style.vibration.waveform())
                }
            }
        // R10-a - quick reply (RemoteInput): the action routes through
        // PulseReplyReceiver → SendMessageUseCase - the SAME send path the
        // room composer uses, so offline replies queue in the outbox.
        if (!conversationId.isNullOrBlank() && !recipientUserId.isNullOrBlank() && identity?.gatewayKey != null) {
            val remoteInput = androidx.core.app.RemoteInput.Builder(PulseReplyPayload.KEY_REPLY_TEXT)
                .setLabel(getString(app.pulse.android.R.string.reply_action))
                .build()
            val replyIntent = Intent(this, app.pulse.android.notify.PulseReplyReceiver::class.java).apply {
                putExtra(PulseReplyPayload.EXTRA_CONVERSATION_ID, conversationId)
                putExtra(PulseReplyPayload.EXTRA_RECIPIENT_USER_ID, recipientUserId)
                identity?.let {
                    putExtra(PulseReplyPayload.EXTRA_NOTIFICATION_TAG, it.tag)
                    // PendingIntent identity must not reuse another message's reply extras.
                    data = Uri.parse("pulse://notification-reply/${Uri.encode(it.tag)}")
                }
            }
            val replyPi = PendingIntent.getBroadcast(
                this,
                PulseReplyPayload.notificationId(conversationId),
                replyIntent,
                PulseReplyPayload.replyPendingIntentFlags(),
            )
            notification.addAction(
                NotificationCompat.Action.Builder(
                    android.R.drawable.sym_action_chat,
                    getString(app.pulse.android.R.string.reply_action),
                    replyPi,
                )
                    .addRemoteInput(remoteInput)
                    .setAllowGeneratedReplies(true)
                    .build(),
            )
        }
        val built = notification.build()
        runCatching {
            val nm = getSystemService(NOTIFICATION_SERVICE) as android.app.NotificationManager
            PulseMessageNotifications.postGrouped {
                if (!canPresent()) return@postGrouped
                if (identity != null) nm.notify(identity.tag, 0, built)
                else nm.notify((conversationId ?: "pulse").hashCode().and(0x3FFFFFFF), built)
                if (groupKey != null) {
                    val summaryPi = if (signedGroup) {
                        val scoped = requireNotNull(identity)
                        PulseMessageNotifications.groupTap(this, scoped.ownerId, scoped.conversationId,
                            requireNotNull(origin), requireNotNull(scoped.gatewayKey))
                    } else contentPi
                    // A signed summary has no child's preview or stale jump.
                    // Do not auto-cancel siblings while awaiting signed proof.
                    val summary = NotificationCompat.Builder(this, channel)
                        .setSmallIcon(app.pulse.android.R.drawable.ic_stat_pulse_message)
                        .setContentTitle(if (signedGroup) "Unread chat messages" else title)
                        .setContentText(if (signedGroup) "Open the latest unread alert in this chat" else body)
                        .setPriority(NotificationCompat.PRIORITY_DEFAULT)
                        .setContentIntent(summaryPi)
                        .setAutoCancel(!signedGroup)
                        .setOnlyAlertOnce(signedGroup)
                        .setGroup(groupKey)
                        .setGroupSummary(true)
                        .setGroupAlertBehavior(NotificationCompat.GROUP_ALERT_CHILDREN)
                        .setSilent(signedGroup || attention.requiresSilence)
                        .build()
                    nm.notify(groupKey, 0, summary)
                }
            }
            if (identity?.gatewayKey != null) app.pulse.android.OutboxWorker.enqueue(this, identity.ownerId, identity.conversationId)
        }.onFailure { Log.w(TAG, "message notification failed", it) }
    }

    private companion object {
        const val TAG = "PulseMessaging"
        const val CALL_NOTIFICATION_BASE = 700
        // Group identity is shared with PulseMessageNotifications.
    }
}
