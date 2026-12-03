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

    @Inject lateinit var repository: app.pulse.domain.repository.PulseRepository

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
        val data = message.data
        if (foreignGateway(data["origin"])) return
        val recipient = data["recipientUserId"]
        val kind = data["kind"] ?: "message"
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
        // having started the repository. No network work blocks the FCM callback.
        val owner = repository.viewerId ?: runCatching { kotlinx.coroutines.runBlocking {
            kotlinx.coroutines.withTimeoutOrNull(2_000) { prefs.viewerId.first() }
        } }.getOrNull()
        if (owner.isNullOrBlank() || (recipient != null && recipient != owner)) return
        val conversationId = data["conversationId"]
        // Provider TTL cannot erase a tray entry that already rendered; the
        // server's retract push is the recall path. Cancel by the per-message
        // tag identity (same math the message notification posted under).
        if (kind == "retract") {
            val messageId = data["messageId"]
            if (!conversationId.isNullOrBlank() && !messageId.isNullOrBlank() && !recipient.isNullOrBlank()) {
                val identity = app.pulse.domain.sync.MessageNotificationIdentity(recipient, conversationId, messageId)
                runCatching {
                    val nm = getSystemService(NOTIFICATION_SERVICE) as android.app.NotificationManager
                    nm.cancel(identity.tag, 0)
                    PulseMessageNotifications.clearEmptySummary(nm, recipient, conversationId)
                }
            }
            return
        }
        val notification = message.notification
        val title = notification?.title ?: data["title"] ?: "Pulse"
        val body = notification?.body ?: data["body"] ?: ""
        Log.d(TAG, "push received kind=$kind conv=$conversationId")

        when (kind) {
            "gcall", "call" -> {
                val deadline = data["expiresAt"]?.let { app.pulse.domain.sync.messageExpiryEpochMs(it) }
                if (kind == "gcall" && (data["callId"].isNullOrBlank() || deadline == null)) return
                // Socket/push dedup: a foregrounded app with a live socket already
                // rings in-app from the realtime event; a second OS banner would be
                // duplicate attention on the same device.
                val goGroup = kind == "gcall" && data["attentionSource"] == "go-group-v1"
                val goDirect = kind == "call" && data["attentionSource"] == "go-direct-v1"
                if (goGroup || goDirect) {
                    if (data["callId"].isNullOrBlank() || deadline == null) return
                    val stamp = PushOriginGate.normalize(data["origin"])
                    if (recipient != owner || stamp == null ||
                        stamp != PushOriginGate.normalize(app.pulse.core.PulseEndpoints.gatewayHttpUrl)) return
                    val quiet = runCatching { kotlinx.coroutines.runBlocking {
                        kotlinx.coroutines.withTimeoutOrNull(1_000) {
                            combine(prefs.quietHoursOn, prefs.quietStart, prefs.quietEnd) { enabled, start, end ->
                                app.pulse.protocol.PulseWave8Logic.isQuietHoursNow(enabled, start, end)
                            }.first()
                        }
                    } }.getOrNull()
                    if (quiet != false) return
                }
                val handledInApp = app.pulse.android.notify.IncomingAttention.foreground && runCatching {
                    kotlinx.coroutines.runBlocking { kotlinx.coroutines.withTimeoutOrNull(500) {
                        (when {
                            goGroup -> repository.observeGroupCallConnected()
                            goDirect -> repository.observeCallConnected()
                            else -> repository.observeConnected()
                        }).first()
                    } == true }
                }.getOrDefault(false)
                if (handledInApp) return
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
                    timeoutMillis = deadline?.let { it - System.currentTimeMillis() } ?: 45_000,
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
                val stamp = PushOriginGate.normalize(data["origin"])
                val bound = recipient == owner && stamp != null &&
                    stamp == PushOriginGate.normalize(app.pulse.core.PulseEndpoints.gatewayHttpUrl)
                val priority = bound && data["priorityContact"] == "true"
                val canonical = bound && data["attentionSource"] == "go-snapshot-v1"
                // Go live snapshots merge history, not socket arrival events.
                // Suppressing these pushes as socket duplicates loses alerts.
                val attention = app.pulse.android.notify.IncomingAttention
                if (canonical && attention.foreground && conversationId != null &&
                    attention.activeReadingRoom == conversationId) return
                if (canonical || !handledInApp) showMessageNotification(
                    title, body, conversationId, data["messageId"], recipient ?: owner, priority,
                    if (canonical) data["messageSound"] == "true" else null,
                    canonical && data["messageVibration"] == "true",
                )
            }
            else -> Unit // An unknown control event is not an inbound message.
        }
    }

    /** The default-importance message push with the room deep-link tap. */
    private fun showMessageNotification(
        title: String, body: String, conversationId: String?, messageId: String?,
        recipientUserId: String?, priority: Boolean, accountSound: Boolean?, vibrate: Boolean,
    ) {
        if (!PulsePush.canPostMessageNotification(this)) return
        // A push can start the process before UI preference collectors run.
        // Read the same persisted window and fail quiet if it is unavailable.
        val device = runCatching { kotlinx.coroutines.runBlocking {
            kotlinx.coroutines.withTimeoutOrNull(1_000) {
                combine(prefs.quietHoursOn, prefs.quietStart, prefs.quietEnd, prefs.soundOn, prefs.viewerId) {
                    enabled, start, end, sound, localOwner ->
                    Triple(app.pulse.protocol.PulseWave8Logic.isQuietHoursNow(enabled, start, end), sound, localOwner)
                }.first()
            }
        } }.getOrNull()
        if (!priority && device?.first != false) return
        if (accountSound != null && device?.third != recipientUserId) return
        if (repository.viewerId?.let { it != recipientUserId } == true) return
        PulsePush.ensureChannels(this)
        val sound = accountSound == true && device?.second == true
        val channel = if (accountSound == null) PulsePush.MESSAGES_CHANNEL_ID
            else PulsePush.messageAttentionChannel(this, sound, vibrate) ?: return
        val deepLink = conversationId?.takeIf { it.isNotBlank() }?.let { conv ->
            PulseDeepLink.roomUri(conv, messageId)
        }
        val launch = deepLink?.let { uri ->
            Intent(Intent.ACTION_VIEW, Uri.parse(uri)).apply {
                setPackage(packageName)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
                putExtra("recipientUserId", recipientUserId)
                putExtra("origin", app.pulse.core.PulseEndpoints.gatewayHttpUrl)
            }
        } ?: packageManager.getLaunchIntentForPackage(packageName)
        val contentPi = PendingIntent.getActivity(
            this,
            listOf(recipientUserId, conversationId, messageId).hashCode().and(0x3FFFFFFF),
            launch,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        val identity = if (!conversationId.isNullOrBlank() && !messageId.isNullOrBlank() && !recipientUserId.isNullOrBlank())
            app.pulse.domain.sync.MessageNotificationIdentity(recipientUserId, conversationId, messageId) else null
        // R77 - per-conversation tray coalescing (web sw-push.js:69-70
        // tag+renotify parity): each message keeps its own identity tag (retract
        // + read-reconcile still address the exact row) but joins a
        // pulse-<conversationId> group with a per-conversation summary, so a
        // busy room stacks under ONE tray entry instead of N.
        val groupKey = if (identity != null) PulseMessageNotifications.summaryTag(identity.ownerId, identity.conversationId) else null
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
                if (accountSound != null && android.os.Build.VERSION.SDK_INT < 26) {
                    setDefaults((if (sound) NotificationCompat.DEFAULT_SOUND else 0) or
                        (if (vibrate) NotificationCompat.DEFAULT_VIBRATE else 0))
                }
            }
        // R10-a - quick reply (RemoteInput): the action routes through
        // PulseReplyReceiver → SendMessageUseCase - the SAME send path the
        // room composer uses, so offline replies queue in the outbox.
        if (!conversationId.isNullOrBlank() && !recipientUserId.isNullOrBlank()) {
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
                if (identity != null) nm.notify(identity.tag, 0, built)
                else nm.notify((conversationId ?: "pulse").hashCode().and(0x3FFFFFFF), built)
                if (groupKey != null) {
                // R77 - the per-conversation summary the children collapse
                // under. Same channel, same deep link, GROUP_ALERT_CHILDREN so
                // only the newest child dings (web renotify cadence).
                val summary = NotificationCompat.Builder(this, channel)
                    .setSmallIcon(app.pulse.android.R.drawable.ic_stat_pulse_message)
                    .setContentTitle(title)
                    .setContentText(body)
                    .setPriority(NotificationCompat.PRIORITY_DEFAULT)
                    .setContentIntent(contentPi)
                    .setAutoCancel(true)
                    .setGroup(groupKey)
                    .setGroupSummary(true)
                    .setGroupAlertBehavior(NotificationCompat.GROUP_ALERT_CHILDREN)
                    .build()
                    nm.notify(groupKey, 0, summary)
                }
            }
            if (identity != null) app.pulse.android.OutboxWorker.enqueue(this, identity.ownerId, identity.conversationId)
        }.onFailure { Log.w(TAG, "message notification failed", it) }
    }

    private companion object {
        const val TAG = "PulseMessaging"
        const val CALL_NOTIFICATION_BASE = 700
        // Group identity is shared with PulseMessageNotifications.
    }
}
