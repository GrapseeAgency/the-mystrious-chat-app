package app.pulse.android.notify

import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.core.app.RemoteInput
import app.pulse.android.OutboxWorker
import app.pulse.core.PulseEndpoints
import app.pulse.data.local.SessionTokenStore
import app.pulse.data.remote.ManifestEndpoints
import app.pulse.domain.model.TEMP_MESSAGE_PREFIX
import app.pulse.domain.repository.PulseRepository
import app.pulse.domain.sync.MessageNotificationIdentity
import app.pulse.domain.sync.NotificationGateway
import app.pulse.domain.sync.NotificationReplyOwner
import dagger.hilt.android.AndroidEntryPoint
import javax.inject.Inject
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull

/** A RemoteInput action is authorized for exactly the original gateway,
 * recipient, conversation and alert. An unstamped legacy alert can still be
 * seen in the tray, but it does not grant authority to send or save a reply. */
@AndroidEntryPoint
class PulseReplyReceiver : BroadcastReceiver() {
    @Inject lateinit var repository: PulseRepository
    @Inject lateinit var prefs: app.pulse.domain.repository.PulsePrefsStore
    @Inject lateinit var tokens: SessionTokenStore
    @Inject lateinit var endpoints: ManifestEndpoints
    @Inject lateinit var appLock: app.pulse.android.security.PulseAppLock

    override fun onReceive(context: Context, intent: Intent) {
        val parsed = PulseReplyPayload.parse(
            intent.getStringExtra(PulseReplyPayload.EXTRA_CONVERSATION_ID),
            RemoteInput.getResultsFromIntent(intent)?.getCharSequence(PulseReplyPayload.KEY_REPLY_TEXT),
        ) ?: return
        val identity = MessageNotificationIdentity.parse(intent.getStringExtra(PulseReplyPayload.EXTRA_NOTIFICATION_TAG))
        val recipient = intent.getStringExtra(PulseReplyPayload.EXTRA_RECIPIENT_USER_ID)
        if (identity == null || identity.gatewayKey == null || identity.ownerId != recipient ||
            identity.conversationId != parsed.conversationId) {
            PulseReplyPayload.toast(context, "Reply not sent. Open the original chat to reply.")
            return
        }

        val pending = goAsync()
        val app = context.applicationContext
        CoroutineScope(SupervisorJob() + Dispatchers.IO).launch {
            try {
                val scope = resolveOriginalAccount(identity)
                if (scope == null) {
                    PulseReplyPayload.toast(app, "Reply not sent. Open the original account to reply.")
                    return@launch
                }
                deliver(app, parsed, identity, scope)
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                PulseReplyPayload.toast(app, "Reply was not confirmed.")
            } finally {
                pending.finish()
            }
        }
    }

    private suspend fun resolveOriginalAccount(identity: MessageNotificationIdentity): NotificationReplyOwner? {
        if (repository.viewerId == null) {
            val owner = withTimeoutOrNull(1_500) { prefs.viewerId.first() } ?: return null
            if (owner != identity.ownerId || tokens.invalidated.value) return null
            val pinned = withTimeoutOrNull(1_000) { prefs.serverBase.first() }?.takeIf { it.isNotBlank() }
            val persisted = pinned ?: withTimeoutOrNull(1_000) { endpoints.readPersistedGateway() }
            if (NotificationGateway.key(persisted) != identity.gatewayKey) return null
            if (withTimeoutOrNull(1_500) { tokens.load() }.isNullOrBlank() || tokens.invalidated.value) return null
            if (pinned != null) PulseEndpoints.applyBase(pinned)
            else endpoints.applyPersisted()
            if (!repository.startBackgroundIfIdle(owner)) return null
        }

        val signed = repository.pushRegistrationScope() ?: return null
        val gateway = NotificationGateway.key(signed.gateway)
        if (signed.owner != identity.ownerId || gateway != identity.gatewayKey) return null
        return NotificationReplyOwner(signed.owner, signed.epoch, gateway)
    }

    private fun current(owner: NotificationReplyOwner): Boolean {
        val signed = repository.pushRegistrationScope() ?: return false
        return owner.matches(signed.owner, signed.epoch, NotificationGateway.key(signed.gateway))
    }

    private suspend fun deliver(context: Context, parsed: PulseReplyPayload.Parsed,
                                identity: MessageNotificationIdentity, owner: NotificationReplyOwner) {
        if (!current(owner)) return
        val bound = repository.boundToCurrentAccount()
        val lockEnabled = withTimeoutOrNull(1_000) { prefs.appLockEnabled.first() }
        val locked = lockEnabled == null || (lockEnabled && appLock.locked.value)
        if (!current(owner)) return
        if (locked || PulseReplyPayload.isOversized(parsed.text)) {
            val reason = if (PulseReplyPayload.isOversized(parsed.text))
                "Notification reply exceeds 2000 characters. Copy and shorten it before sending."
            else "Unlock Pulse and review this notification reply before sending."
            val result = bound.holdNotificationReply(parsed.conversationId, parsed.text, owner, reason)
            if (current(owner)) PulseReplyPayload.toast(context,
                if (result.isSuccess) "Reply saved in Drafts & outbox. Nothing was sent."
                else "Reply was not saved or sent.")
            return
        }
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val presentedAt = if (Build.VERSION.SDK_INT >= 23) runCatching {
            manager.activeNotifications.firstOrNull { it.tag == identity.tag && it.id == 0 }?.postTime
        }.getOrNull() else null
        bound.sendNotificationReply(parsed.conversationId, parsed.text, owner)
            .onSuccess { receipt ->
                if (!current(owner)) return@onSuccess
                if (PulseReplyPayload.isQueued(receipt.message.id)) {
                    OutboxWorker.enqueue(context, owner.userId, parsed.conversationId)
                    PulseReplyPayload.toast(context, "Reply queued for delivery.")
                } else if (presentedAt != null && Build.VERSION.SDK_INT >= 23) {
                    app.pulse.android.push.PulseMessageNotifications.postGrouped {
                        if (!current(owner)) return@postGrouped
                        val latest = runCatching {
                            manager.activeNotifications.firstOrNull { it.tag == identity.tag && it.id == 0 }
                        }.getOrNull()
                        if (latest?.postTime == presentedAt) {
                            manager.cancel(identity.tag, 0)
                            app.pulse.android.push.PulseMessageNotifications.clearEmptySummary(manager, identity.ownerId,
                                identity.conversationId, identity.gatewayKey)
                        }
                    }
                }
            }
            .onFailure { if (current(owner)) PulseReplyPayload.toast(context, "Reply was not confirmed.") }
    }
}

object PulseReplyPayload {
    /** Only the explicit RemoteInput broadcast may be mutable. */
    fun replyPendingIntentFlags(sdk: Int = Build.VERSION.SDK_INT): Int =
        PendingIntent.FLAG_UPDATE_CURRENT or
            if (sdk >= Build.VERSION_CODES.S) PendingIntent.FLAG_MUTABLE else 0


    const val KEY_REPLY_TEXT = "pulse_reply_text"
    const val EXTRA_CONVERSATION_ID = "app.pulse.android.reply.conversationId"

    /** Server cap - SendMessageUseCase.MAX_LENGTH (kept in lockstep). */
    const val MAX_CHARS = 2000
    const val EXTRA_RECIPIENT_USER_ID = "app.pulse.android.reply.recipientUserId"
    const val EXTRA_NOTIFICATION_TAG = "app.pulse.android.reply.notificationTag"

    data class Parsed(val conversationId: String, val text: String)

    /** Trim + validate the receiver intent. Null = nothing usable, never a throw. */
    fun parse(conversationId: String?, text: CharSequence?): Parsed? {
        val conv = conversationId?.trim().orEmpty()
        if (conv.isEmpty()) return null
        val body = text?.toString()?.trim().orEmpty()
        if (body.isEmpty()) return null
        // Keep the exact text. The bound repository rejects overlong input;
        // silently cutting it can send a different message or half a surrogate.
        return Parsed(conversationId = conv, text = body)
    }

    /** `local_<clientId>` temp rows are queued in the outbox, not delivered. */
    fun isQueued(messageId: String): Boolean = messageId.startsWith(TEMP_MESSAGE_PREFIX)

    /** Oversized input is held for explicit review, never queued or reposted. */
    fun isOversized(text: String): Boolean = text.length > MAX_CHARS

    /** Shared notification id scheme with PulseMessagingService. */
    fun notificationId(conversationId: String): Int =
        conversationId.hashCode().and(0x3FFFFFFF)

    /** Toasts must ride the main looper - the receiver finishes on IO. */
    fun toast(context: Context, message: String) {
        runCatching {
            android.os.Handler(android.os.Looper.getMainLooper()).post {
                android.widget.Toast.makeText(context, message, android.widget.Toast.LENGTH_SHORT).show()
            }
        }
    }

}
