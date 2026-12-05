package app.pulse.android

import android.content.Context
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.async
import kotlinx.coroutines.CancellationException
import dagger.hilt.EntryPoint
import dagger.hilt.InstallIn
import dagger.hilt.android.EntryPointAccessors
import dagger.hilt.components.SingletonComponent
import app.pulse.domain.repository.PulseRepository

/**
 * Wave 0 offline core - the persistent outbox flusher. The repository drains
 * on its own triggers (start / socket reconnect / foreground / self-heal);
 * this worker guarantees the queue ALSO drains when only the OS knows the
 * network is back (app process dead, WorkManager wakes us up).
 *
 * Dependencies come through an @EntryPoint over the repository - no
 * hilt-work artifact needed (plan §6: "no hilt-work").
 */
class OutboxWorker(
    context: Context,
    params: WorkerParameters,
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val graph = EntryPointAccessors.fromApplication(applicationContext, OutboxWorkerEntryPoint::class.java)
        return try {
            val prefs = graph.prefs()
            val repo = graph.pulseRepository()
            val tokens = graph.tokens()
            // Ending this wake never drains the durable queues. A fresh
            // credential re-arms them through the session observer.
            if (tokens.invalidated.value) return Result.success()
            // Capture one account repository for this entire wake. An
            // asynchronous lane must never bind to the replacement account.
            var bound: PulseRepository? = null
            var boundEpoch: String? = null
            fun currentTarget(): PulseRepository? {
                val target = bound ?: return null
                val epoch = boundEpoch ?: return null
                return target.takeIf {
                    !tokens.invalidated.value &&
                        repo.boundToCurrentAccount() === target &&
                        target.attachmentSessionKey() == epoch &&
                        target.viewerId != null
                }
            }
            fun requireTarget(): PulseRepository = currentTarget()
                ?: throw CancellationException("Outbox account binding changed")
            // Section 14 item 5 - the cold-worker contract lives in
            // OutboxColdFlush (JVM-testable, fault-injectable); this shell
            // only adapts the @EntryPoint graph and maps the verdict.
            val verdict = OutboxColdFlush(object : OutboxColdFlush.Deps {
                override suspend fun viewerId(): String? = prefs.viewerId.first()
                override suspend fun serverBase(): String? = prefs.serverBase.first()
                override fun recipientUserId(): String? = inputData.getString("recipientUserId")
                override fun readStateRoom(): String? = inputData.getString("readStateRoom")
                override suspend fun loadToken(): String? =
                    if (tokens.invalidated.value) null else tokens.load()
                override fun cachedToken(): String? =
                    tokens.cached.takeUnless { tokens.invalidated.value }
                override suspend fun applyPersistedBase() { graph.endpoints().applyPersisted() }
                override fun applyBase(base: String) = app.pulse.core.PulseEndpoints.applyBase(base)
                override suspend fun startBackgroundIfIdle(owner: String): Boolean {
                    if (tokens.invalidated.value || !repo.startBackgroundIfIdle(owner)) return false
                    val target = repo.boundToCurrentAccount()
                    if (target.viewerId != owner) return false
                    boundEpoch = target.attachmentSessionKey() ?: return false
                    bound = target
                    return currentTarget() != null
                }
                override fun boundViewerId(): String? = currentTarget()?.viewerId
                override fun invalidateReadProjections(room: String) =
                    requireTarget().invalidateReadProjections(room)
                override suspend fun flushSavedIntents(): kotlin.Result<Int> = requireTarget().flushSavedIntents()
                override suspend fun flushComposerIntents(): kotlin.Result<Int> = requireTarget().flushComposerIntents()
                override suspend fun flushOutbox(): app.pulse.domain.model.FlushReport = requireTarget().flushOutbox()
                override suspend fun flushReadReceipts(): kotlin.Result<Int> = requireTarget().flushReadReceipts()
                override suspend fun refreshConversations(): kotlin.Result<Unit> = requireTarget().refreshConversations()
                override suspend fun reconcileNotifications(stillOwner: suspend () -> Boolean): Boolean =
                    app.pulse.android.push.PulseMessageNotifications.reconcile(
                        applicationContext, requireTarget(),
                    ) { currentTarget() != null && stillOwner() }
            }).run()
            when {
                tokens.invalidated.value || verdict == OutboxColdFlush.Verdict.Success -> Result.success()
                else -> Result.retry()
            }
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            Result.retry()
        }
    }

    @EntryPoint
    @InstallIn(SingletonComponent::class)
    interface OutboxWorkerEntryPoint {
        fun pulseRepository(): PulseRepository
        fun prefs(): app.pulse.domain.repository.PulsePrefsStore
        fun tokens(): app.pulse.data.local.SessionTokenStore
        fun endpoints(): app.pulse.data.remote.ManifestEndpoints
    }

    companion object {
        private const val UNIQUE_NAME = "pulse-outbox-flush"

        fun cancel(context: Context) {
            WorkManager.getInstance(context).cancelUniqueWork(UNIQUE_NAME)
        }

        /**
         * Enqueued on empty → pending transitions. Append never cancels a
         * running delivery and cannot lose an observation enqueued as that
         * worker completes. Failed/cancelled chains are replaced safely.
         */
        fun enqueue(context: Context, recipientUserId: String? = null, readStateRoom: String? = null) {
            val request = OneTimeWorkRequestBuilder<OutboxWorker>()
                .setInputData(androidx.work.workDataOf("recipientUserId" to recipientUserId, "readStateRoom" to readStateRoom))
                .setConstraints(
                    Constraints.Builder()
                        .setRequiredNetworkType(NetworkType.CONNECTED)
                        .build(),
                )
                .build()
            WorkManager.getInstance(context)
                .enqueueUniqueWork(UNIQUE_NAME, ExistingWorkPolicy.APPEND_OR_REPLACE, request)
        }
    }
}
