package app.pulse.android.push

import android.app.NotificationManager
import android.content.Context
import android.os.Build
import app.pulse.domain.repository.PulseRepository
import app.pulse.domain.sync.MessageNotificationIdentity
import app.pulse.domain.sync.MessageNotificationTarget
import app.pulse.domain.sync.NotificationGateway
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive

/** Reconcile only positively identified message alerts. Never infer read from
 * an empty cache, watermark, manual reminder, or an unrelated notification. */
object PulseMessageNotifications {
    private const val SUMMARY_TAG_PREFIX = "pulse-group-"
    fun summaryTag(owner: String, room: String, gatewayKey: String? = null): String =
        (gatewayKey?.let { "pulse-group-v3/$it/" } ?: "pulse-group-v2/") +
            android.net.Uri.encode(owner) + "/" + android.net.Uri.encode(room)

    /** A failed tray query is not proof that the last child disappeared. */
    @Synchronized
    fun clearEmptySummary(manager: NotificationManager, owner: String, room: String, gatewayKey: String? = null): Boolean {
        if (Build.VERSION.SDK_INT < 23) return true
        val remaining = runCatching { manager.activeNotifications.toList() }.getOrElse { return false }
        val children = remaining.mapNotNull { MessageNotificationIdentity.parse(it.tag) }
        if (children.none { it.ownerId == owner && it.conversationId == room && it.gatewayKey == gatewayKey }) {
            manager.cancel(summaryTag(owner, room, gatewayKey), 0)
        }
        // Older releases grouped by conversation only. Do not remove a legacy
        // summary if any account still has a child for that conversation.
        if (gatewayKey == null && children.none { it.conversationId == room }) {
            manager.cancel(SUMMARY_TAG_PREFIX + room, 0)
        }
        return true
    }

    /** Local retirement is not a read receipt. Retire only scoped tray entries. */
    @Synchronized
    fun retireDelivered(context: Context, owner: String, origin: String, cutoff: Long) {
        if (owner.isBlank() || Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return
        val gateway = NotificationGateway.key(origin) ?: return
        val summaryPrefix = "pulse-group-v3/$gateway/" + android.net.Uri.encode(owner) + "/"
        runCatching {
            val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            for (alert in manager.activeNotifications) {
                val tag = alert.tag ?: continue
                if (alert.postTime > cutoff) continue
                val message = MessageNotificationIdentity.parse(tag)
                val isSummary = alert.id == 0 && tag.startsWith(summaryPrefix) &&
                    tag.removePrefix(summaryPrefix).let { it.isNotEmpty() && '/' !in it } &&
                    (alert.notification.flags and android.app.Notification.FLAG_GROUP_SUMMARY) != 0
                if (isSummary || (message != null && message.ownerId == owner && message.gatewayKey == gateway)) {
                    manager.cancel(tag, alert.id)
                }
            }
        }
    }

    @Synchronized
    fun postGrouped(action: () -> Unit) = action()

    suspend fun reconcile(context: Context, repository: PulseRepository, isCurrent: suspend () -> Boolean): Boolean {
        if (Build.VERSION.SDK_INT < 23) return true // No supported active-notification query on API 21/22.
        val proofApi = repository.boundMessageNotificationProofs() ?: return false
        val owner = proofApi.viewerId ?: return false
        val epoch = proofApi.attachmentSessionKey() ?: return false
        val gateway = app.pulse.domain.sync.NotificationGateway.key(proofApi.pushRegistrationScope()?.gateway)
            ?: return false
        fun proofIsCurrent() = proofApi.attachmentSessionKey() == epoch &&
            repository.viewerId == owner && repository.attachmentSessionKey() == epoch &&
            app.pulse.domain.sync.NotificationGateway.key(repository.pushRegistrationScope()?.gateway) == gateway
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        // A failed system-service query is not evidence of an empty tray.
        // Keep the durable worker pending just as for an unknown server proof.
        val alerts = runCatching { manager.activeNotifications.toList() }.getOrElse { return false }
        var complete = true
        val clearedConversations = mutableSetOf<String>()
        val scoped = alerts.mapNotNull { alert ->
            val identity = MessageNotificationIdentity.parse(alert.tag) ?: return@mapNotNull null
            if (identity.ownerId != owner || identity.gatewayKey != gateway) return@mapNotNull null
            MessageNotificationTarget(identity.conversationId, identity.messageId) to alert
        }.groupBy({ it.first }, { it.second })
        for (targets in scoped.keys.chunked(32)) {
            currentCoroutineContext().ensureActive()
            if (!isCurrent() || !proofIsCurrent()) return false
            val proofs = proofApi.notificationMessagesUnread(targets).getOrNull()
            if (proofs == null || proofs.size != targets.size) {
                complete = false
                continue
            }
            currentCoroutineContext().ensureActive()
            if (!isCurrent() || !proofIsCurrent()) return false
            val read = targets.zip(proofs).filterNot { it.second }.map { it.first }
            if (read.isEmpty()) continue
            val cleared = synchronized(this) {
                if (!proofIsCurrent()) return@synchronized false
                val latest = runCatching { manager.activeNotifications.associateBy { it.tag to it.id } }
                    .getOrNull() ?: return@synchronized false
                var unchanged = true
                for (target in read) {
                    for (alert in scoped.getValue(target)) {
                        val candidate = latest[alert.tag to alert.id]
                        if (candidate != null && candidate.postTime != alert.postTime) {
                            unchanged = false
                            continue
                        }
                        if (candidate != null) manager.cancel(alert.tag, alert.id)
                        clearedConversations.add(target.conversationId)
                    }
                }
                unchanged
            }
            if (!cleared) complete = false
        }
        // R77 - the per-conversation group summaries die once their LAST unread
        // member is cancelled - never before (an orphan summary that still hides
        // unread children would be a silent attention loss).
        for (conversationId in clearedConversations) {
            currentCoroutineContext().ensureActive()
            if (!isCurrent() || !proofIsCurrent()) return false
            if (!runCatching { clearEmptySummary(manager, owner, conversationId, gateway) }.getOrDefault(false)) complete = false
        }
        return complete
    }
}
