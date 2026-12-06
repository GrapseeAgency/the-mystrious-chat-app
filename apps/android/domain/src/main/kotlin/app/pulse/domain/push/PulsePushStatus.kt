package app.pulse.domain.push

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * R9 - device-level remote-push status, rendered honestly by the Settings →
 * Notifications row (feature-settings). Lives in DOMAIN because the push
 * wiring itself ([app.pulse.android.push.PulsePush]) is app-module code that
 * feature modules cannot see; :app publishes snapshots here at every state
 * transition and sets [resyncHook] so the row's "Re-check" can re-run the
 * FCM registration sync through the same domain seam.
 *
 * This is DEVICE state, never a user preference: nothing here is persisted,
 * nothing is faked - an unarmed build reports Off even though the toggle
 * rows above it stay fully functional (they are local + server prefs).
 */
object PulsePushStatus {

    data class Snapshot(
        /** Real FirebaseApp exists (baked pulse_fcm_* credentials). */
        val armed: Boolean,
        /** An FCM token has been handed over (pending bind until sign-in). */
        val hasToken: Boolean,
        /** A viewer identity exists to bind the token to. */
        val viewerBound: Boolean,
        /** Wall clock of the last publish - lets the UI show staleness. */
        val checkedAtMs: Long = 0L,
        /** The current token and signed-in gateway binding were acknowledged. */
        val registrationConfirmed: Boolean = false,
        /** The latest matching registration attempt could not be confirmed. */
        val registrationUnconfirmed: Boolean = false,
        val quietPolicy: PushQuietPolicyReceipt? = null,
    )

    /** Both settings layouts compare the proof with the exact preference currently on screen. */
    fun quietPolicyNote(status: Snapshot, enabled: Boolean, start: String, end: String): String {
        val from = quietMinute(start)
        val until = quietMinute(end)
        if (enabled && (from == null || until == null || from == until)) {
            return "Choose two different times to set a quiet window."
        }
        val expected = if (enabled && from != null && until != null)
            PushQuietHours(from, until, java.util.TimeZone.getDefault().id) else null
        return when {
            !status.armed -> "Remote push is off. Quiet hours only apply on this device."
            status.quietPolicy == PushQuietPolicyReceipt.Confirmed(expected) ->
                if (expected == null) "Quiet hours are cleared on the server for this device."
                else "The server confirmed this quiet window for background pushes."
            status.quietPolicy == PushQuietPolicyReceipt.Unconfirmed ->
                "The server registered this device but did not confirm its current quiet-hours setting."
            else -> "The server has not confirmed this device’s current quiet-hours setting."
        }
    }

    private val time = Regex("^(?:[01]?[0-9]|2[0-3]):[0-5][0-9]$")
    fun quietMinute(value: String): Int? = value.trim().takeIf(time::matches)
        ?.let { it.substringBefore(':').toInt() * 60 + it.substringAfter(':').toInt() }

    private val current = MutableStateFlow(Snapshot(armed = false, hasToken = false, viewerBound = false))
    val changes = current.asStateFlow()

    /** Set by :app at startup - re-runs the FCM registration sync. */
    @Volatile
    var resyncHook: (() -> Unit)? = null

    fun publish(snapshot: Snapshot) {
        current.value = snapshot
    }

    fun snapshot(): Snapshot = current.value

    /** Fire the :app-side resync (no-op when the hook was never set). */
    fun requestResync() {
        resyncHook?.invoke()
    }
}
