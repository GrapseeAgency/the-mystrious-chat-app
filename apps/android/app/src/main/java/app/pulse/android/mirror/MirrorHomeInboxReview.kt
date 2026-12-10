package app.pulse.android.mirror

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.withTimeoutOrNull

/** UI evidence scoped to the signed home visit. A Room cache emission is useful to display,
 * but an empty cache is never evidence of an empty server inbox. */
internal class MirrorHomeInboxReview {
    enum class Availability { Awaiting, Confirmed, Unavailable }

    var availability by mutableStateOf(Availability.Awaiting)
        private set
    var retryPending by mutableStateOf(false)
        private set
    var waitingForProjection by mutableStateOf(false)
        private set
    var lastRefreshSucceeded: Boolean? by mutableStateOf(null)
        private set
    private var active: Any? = null

    suspend fun read(account: PulseRepository, current: () -> Boolean, hasActiveRows: () -> Boolean,
                     explicit: Boolean = false) {
        if (!current()) return
        if (explicit && availability != Availability.Unavailable) return
        if (explicit) retryPending = true
        if (active != null) return  // The pending canonical read also satisfies a manual retry.
        val ticket = Any()
        active = ticket
        fun owns() = active === ticket && current()
        try {
            val result = try { account.refreshConversations() }
                catch (cancelled: CancellationException) { throw cancelled }
                catch (failure: Exception) { Result.failure(failure) }
            currentCoroutineContext().ensureActive()
            if (!owns()) return
            lastRefreshSucceeded = result.isSuccess  // Existing notifications use the network receipt, not a cache seed.
            if (result.isFailure) {
                waitingForProjection = false
                availability = Availability.Unavailable
                return
            }
            var needsProjection = false
            if (!hasActiveRows() && (availability != Availability.Confirmed || waitingForProjection)) {
                // A committed request can complete before Room's UI collector delivers its first rows.
                // Corroborate that transition from the signed account, not from a guessed empty list.
                val activeInStore = try {
                    withTimeoutOrNull(3_000L) { account.observeConversations().first().any { !it.isArchived && !it.isSelf } }
                } catch (cancelled: CancellationException) { throw cancelled }
                catch (_: Exception) { null }
                currentCoroutineContext().ensureActive()
                if (!owns()) return
                if (activeInStore == null) {
                    waitingForProjection = false
                    availability = Availability.Unavailable
                    return
                }
                needsProjection = activeInStore && !hasActiveRows()
            }
            waitingForProjection = needsProjection
            availability = Availability.Confirmed
        } finally {
            if (active === ticket) { active = null; retryPending = false }
        }
    }

    fun activeProjectionArrived() { if (waitingForProjection) waitingForProjection = false }
}
