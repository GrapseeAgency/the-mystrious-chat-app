package app.pulse.android.push

import android.app.NotificationManager
import android.content.Context
import android.os.Build
import app.pulse.domain.repository.PulseRepository
import app.pulse.domain.sync.MessageNotificationIdentity
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive

/** Reconcile only positively identified message alerts. Never infer read from
 * an empty cache, watermark, manual reminder, or an unrelated notification. */
object PulseMessageNotifications {
    private const val SUMMARY_TAG_PREFIX = "pulse-group-"
    fun summaryTag(owner: String, room: String): String =
        "pulse-group-v2/" + android.net.Uri.encode(owner) + "/" + android.net.Uri.encode(room)

    /** A failed tray query is not proof that the last child disappeared. */
    @Synchronized
    fun clearEmptySummary(manager: NotificationManager, owner: String, room: String): Boolean {
        if (Build.VERSION.SDK_INT < 23) return true
        val remaining = runCatching { manager.activeNotifications.toList() }.getOrElse { return false }
        val children = remaining.mapNotNull { MessageNotificationIdentity.parse(it.tag) }
        if (children.none { it.ownerId == owner && it.conversationId == room }) {
            manager.cancel(summaryTag(owner, room), 0)
        }
        // Older releases grouped by conversation only. Do not remove a legacy
        // summary if any account still has a child for that conversation.
        if (children.none { it.conversationId == room }) {
            manager.cancel(SUMMARY_TAG_PREFIX + room, 0)
        }
        return true
    }

    @Synchronized
    fun postGrouped(action: () -> Unit) = action()

    suspend fun reconcile(context: Context, repository: PulseRepository, isCurrent: suspend () -> Boolean): Boolean {
        if (Build.VERSION.SDK_INT < 23) return true // No supported active-notification query on API 21/22.
        val proofApi = repository.boundMessageNotificationProofs() ?: return false
        val owner = proofApi.viewerId ?: return false
        val epoch = proofApi.attachmentSessionKey() ?: return false
        fun proofIsCurrent() = proofApi.attachmentSessionKey() == epoch &&
            repository.viewerId == owner && repository.attachmentSessionKey() == epoch
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        // A failed system-service query is not evidence of an empty tray.
        // Keep the durable worker pending just as for an unknown server proof.
        val alerts = runCatching { manager.activeNotifications.toList() }.getOrElse { return false }
        var complete = true
        val clearedConversations = mutableSetOf<String>()
        for (alert in alerts) {
            currentCoroutineContext().ensureActive()
            if (!isCurrent() || !proofIsCurrent()) return false
            val identity = MessageNotificationIdentity.parse(alert.tag) ?: continue
            if (identity.ownerId != owner) continue
            val unread = proofApi.notificationMessageUnread(identity.conversationId, identity.messageId).getOrNull()
            if (unread == null) complete = false
            if (unread == false) {
                currentCoroutineContext().ensureActive()
                if (!isCurrent() || !proofIsCurrent()) return false
                // A same-tag replacement is a new delivery, even if it is
                // for the same message. Check and cancel under our posting lock.
                val cleared = synchronized(this) {
                    if (!proofIsCurrent()) return@synchronized false
                    val latest = runCatching { manager.activeNotifications.toList() }.getOrNull()
                        ?: return@synchronized false
                    val candidate = latest.firstOrNull { it.tag == alert.tag && it.id == alert.id }
                    if (candidate != null && candidate.postTime != alert.postTime) return@synchronized false
                    if (candidate != null) manager.cancel(alert.tag, alert.id)
                    true
                }
                if (cleared) clearedConversations.add(identity.conversationId) else complete = false
            }
        }
        // R77 - the per-conversation group summaries die once their LAST unread
        // member is cancelled - never before (an orphan summary that still hides
        // unread children would be a silent attention loss).
        for (conversationId in clearedConversations) {
            currentCoroutineContext().ensureActive()
            if (!isCurrent() || !proofIsCurrent()) return false
            if (!runCatching { clearEmptySummary(manager, owner, conversationId) }.getOrDefault(false)) complete = false
        }
        return complete
    }
}
