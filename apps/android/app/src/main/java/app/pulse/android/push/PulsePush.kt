package app.pulse.android.push

import android.app.NotificationChannel
import android.app.NotificationManager
import android.media.AudioAttributes
import android.content.Context
import android.os.Build
import android.util.Log
import app.pulse.android.notify.MessageToneProvider
import app.pulse.domain.notify.MessageAlertStyle
import app.pulse.domain.notify.MessageSoundPack
import app.pulse.domain.notify.MessageVibration
import com.google.firebase.FirebaseApp
import com.google.firebase.FirebaseOptions
import com.google.firebase.messaging.FirebaseMessaging
import app.pulse.domain.repository.PulseRepository
import app.pulse.domain.push.PulsePushStatus
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import app.pulse.domain.push.PushQuietHours
import app.pulse.domain.push.PushRegistrationScope

/**
 * R8 Task 3-c - the FCM remote-push wiring, FAIL-CLOSED by design.
 *
 * The repo ships with EMPTY `pulse_fcm_*` string credentials and NO
 * google-services.json / google-services plugin, so the build stays green
 * with zero Firebase config. [init] only builds a [FirebaseApp] when all
 * credential strings exist (a CI/release overlay bakes them); otherwise the
 * whole feature is honestly DISABLED - no token is fetched, nothing is
 * registered, no crash, no fake "push enabled" state anywhere.
 *
 * Registration rides the app's own repository (POST /api/push/register
 * { userId, platform: 'android', token }), retried whenever a viewer identity
 * becomes available - the shell calls [syncRegistration] on login.
 */
object PulsePush {

    private const val TAG = "PulsePush"

    /** Notification channel for message pushes (default importance). */
    const val MESSAGES_CHANNEL_ID = "pulse_messages"

    internal data class MessageAttentionChannel(val id: String, val requiresSilence: Boolean = false)

    // Selection never bypasses a disabled main Messages channel. Android
    // owns the final sound/vibration decision for all of these channels.
    internal fun messageAttentionChannel(context: Context, sound: Boolean, vibrate: Boolean, style: MessageAlertStyle): MessageAttentionChannel? {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return MessageAttentionChannel(MESSAGES_CHANNEL_ID)
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val base = manager.getNotificationChannel(MESSAGES_CHANNEL_ID) ?: return null
        if (base.importance == NotificationManager.IMPORTANCE_NONE) return null
        val systemSound = Build.VERSION.SDK_INT >= Build.VERSION_CODES.R && base.hasUserSetSound()
        val allowSound = sound && base.sound != null
        val selectedPack = if (allowSound && !systemSound) style.sound else MessageSoundPack.SYSTEM
        if (allowSound && !vibrate && selectedPack == MessageSoundPack.SYSTEM && !base.shouldVibrate()) {
            return MessageAttentionChannel(MESSAGES_CHANNEL_ID)
        }
        val baseVariant = when {
            allowSound -> MESSAGES_CHANNEL_ID + "_sound_vibration"
            vibrate -> MESSAGES_CHANNEL_ID + "_vibration"
            else -> MESSAGES_CHANNEL_ID + "_silent"
        }
        val selectedPattern = if (vibrate) style.vibration else MessageVibration.SINGLE
        // Preserve existing channel IDs for unchanged combinations. The finite
        // named variants are created lazily and never delete OS customizations.
        val variant = baseVariant + (if (selectedPack == MessageSoundPack.SYSTEM) "" else "_" + selectedPack.id) +
            (if (selectedPattern == MessageVibration.SINGLE) "" else "_" + selectedPattern.id)
        val id = if (allowSound && !vibrate)
            MESSAGES_CHANNEL_ID + "_sound_" + selectedPack.id else variant
        val inheritsQuietBase = base.importance < NotificationManager.IMPORTANCE_DEFAULT
        if (manager.getNotificationChannel(id) == null) {
            val label = listOfNotNull("Messages", selectedPack.title.takeIf { allowSound },
                selectedPattern.title.takeIf { vibrate }, "Silent".takeIf { !allowSound && !vibrate }).joinToString(" · ")
            manager.createNotificationChannel(NotificationChannel(id, label,
                minOf(base.importance, NotificationManager.IMPORTANCE_DEFAULT)).apply {
                setSound(if (allowSound && !inheritsQuietBase) MessageToneProvider.address(context, selectedPack) ?: base.sound
                    else null, AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION).build())
                if (vibrate && !inheritsQuietBase) vibrationPattern = selectedPattern.waveform()
                enableVibration(vibrate && !inheritsQuietBase)
            })
        }
        val actual = manager.getNotificationChannel(id) ?: return null
        // If Messages was subsequently quieted, an old high-importance
        // variant must not bypass that change.
        if (actual.importance == NotificationManager.IMPORTANCE_NONE || actual.importance > base.importance) return null
        // An OS edit to a variant must not turn a disabled app alert component
        // back on. Preserve the notification itself, without sound or vibration.
        val conflicts = (!allowSound && actual.sound != null) || (!vibrate && actual.shouldVibrate())
        return MessageAttentionChannel(actual.id, requiresSilence = conflicts)
    }

    /** Armed = a real FirebaseApp exists and tokens may be fetched. */
    @Volatile
    var armed: Boolean = false
        private set

    /** The FCM token once handed over (pending until a viewer identity exists). */
    @Volatile
    var token: String? = null
        private set

    // Null means the preference store has not emitted yet, not "disabled".
    private data class QuietWindow(val enabled: Boolean, val start: Int?, val end: Int?) {
        val editing: Boolean get() = enabled && (start == null || end == null)
        fun policy(): PushQuietHours? = if (enabled && start != null && end != null && start != end)
            PushQuietHours(start, end, java.util.TimeZone.getDefault().id) else null
    }
    private val completeTime = Regex("^(?:[01]?[0-9]|2[0-3]):[0-5][0-9]$")
    private fun quietMinutes(value: String): Int? = value.trim().takeIf(completeTime::matches)
        ?.let { app.pulse.protocol.PulseWave8Logic.minutesOf(it) }
    private data class Registration(val scope: PushRegistrationScope, val token: String, val policy: PushQuietHours?)
    @Volatile private var window: QuietWindow? = null
    @Volatile private var lastRegistration: Registration? = null
    private val registrations = Mutex()

    fun updateQuietWindow(repository: PulseRepository, enabled: Boolean, start: String, end: String) {
        window = QuietWindow(enabled, quietMinutes(start), quietMinutes(end))
        refreshDevicePolicy(repository)
    }

    // Foreground, timezone and preference updates never enroll a new device.
    fun refreshDevicePolicy(repository: PulseRepository) {
        if (!armed) return
        val scope = repository.pushRegistrationScope() ?: return
        val captured = token ?: return
        register(repository, scope, captured)
    }

    /**
     * R9 - publish the honest device state for the Settings → Notifications
     * "Remote push" row. Called at every state transition below; never faked
     * (an unarmed build publishes armed=false, period).
     */
    private fun publishStatus(
        viewerBound: Boolean,
        scope: PushRegistrationScope? = null,
        registrationUnconfirmed: Boolean = false,
    ) {
        val currentToken = token
        val confirmed = !registrationUnconfirmed && scope != null && currentToken != null &&
            lastRegistration?.let { it.scope == scope && it.token == currentToken } == true
        PulsePushStatus.publish(
            PulsePushStatus.Snapshot(
                armed = armed,
                hasToken = !currentToken.isNullOrBlank(),
                viewerBound = viewerBound,
                checkedAtMs = System.currentTimeMillis(),
                registrationConfirmed = viewerBound && confirmed,
                registrationUnconfirmed = viewerBound && registrationUnconfirmed && scope != null,
            ),
        )
    }

    private val io = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    /**
     * Fail-closed Firebase init. Reads the credential strings; every value
     * missing → disabled, logged once, zero crash. Called from
     * PulseApplication.onCreate BEFORE any Firebase API use.
     */
    fun init(context: Context) {
        if (FirebaseApp.getApps(context).isNotEmpty()) {
            armed = true
            Log.i(TAG, "Firebase already initialized - push armed")
            publishStatus(viewerBound = false)
            return
        }
        val res = context.resources
        fun credential(name: String): String =
            res.getString(res.getIdentifier(name, "string", context.packageName))

        val appId = credential("pulse_fcm_google_app_id")
        val apiKey = credential("pulse_fcm_api_key")
        val projectId = credential("pulse_fcm_project_id")
        val senderId = credential("pulse_fcm_gcm_sender_id")
        if (appId.isBlank() || apiKey.isBlank() || projectId.isBlank() || senderId.isBlank()) {
            Log.i(
                TAG,
                "Remote push DISABLED - pulse_fcm_* credentials are empty " +
                    "(fail-closed: no google-services config shipped)",
            )
            publishStatus(viewerBound = false)
            return
        }
        runCatching {
            val options = FirebaseOptions.Builder()
                .setApplicationId(appId)
                .setApiKey(apiKey)
                .setProjectId(projectId)
                .setGcmSenderId(senderId)
                .build()
            FirebaseApp.initializeApp(context, options)
            armed = true
            Log.i(TAG, "Firebase initialized from baked credentials - push armed")
            publishStatus(viewerBound = false)
        }.onFailure {
            Log.w(TAG, "Firebase init failed - push stays disabled (honest)", it)
            publishStatus(viewerBound = false)
        }
    }

    /** Message pushes get their channel here; the calls channel lives in CallRingNotifier. */
    fun ensureChannels(context: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (nm.getNotificationChannel(MESSAGES_CHANNEL_ID) == null) {
            nm.createNotificationChannel(
                NotificationChannel(
                    MESSAGES_CHANNEL_ID,
                    "Messages",
                    NotificationManager.IMPORTANCE_DEFAULT,
                ).apply {
                    description = "New Pulse messages"
                },
            )
        }
        // The calls channel (high priority, sound + vibration) is owned by
        // CallRingNotifier and created on demand.
        app.pulse.feature.calls.CallRingNotifier.ensureChannel(context)
    }

    /**
     * Full display gate for message pushes: the runtime permission AND the
     * master notifications toggle AND (O+) the Messages channel not being
     * disabled/none-importance. A silently-disabled channel must not count
     * as a delivered alert - the caller drops the banner instead.
     */
    fun canPostMessageNotification(context: Context): Boolean {
        if (Build.VERSION.SDK_INT >= 33 &&
            androidx.core.content.ContextCompat.checkSelfPermission(
                context, android.Manifest.permission.POST_NOTIFICATIONS,
            ) != android.content.pm.PackageManager.PERMISSION_GRANTED
        ) {
            return false
        }
        val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (!androidx.core.app.NotificationManagerCompat.from(context).areNotificationsEnabled()) return false
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = nm.getNotificationChannel(MESSAGES_CHANNEL_ID) ?: return true
            if (channel.importance == android.app.NotificationManager.IMPORTANCE_NONE) return false
        }
        return true
    }

    /**
     * Fetch (or reuse) the FCM token and upsert it for the viewer. Safe to
     * call repeatedly; no-ops while the feature is unarmed or no viewer
     * identity exists.
     */
    fun syncRegistration(repository: PulseRepository, force: Boolean = false) {
        if (!armed) {
            publishStatus(viewerBound = false)
            return
        }
        val viewer = repository.viewerId
        val scope = repository.pushRegistrationScope()
        publishStatus(viewerBound = viewer != null, scope = scope)
        if (viewer == null || scope == null) return
        val tokenNow = token
        if (tokenNow != null) {
            register(repository, scope, tokenNow, force)
            return
        }
        runCatching {
            FirebaseMessaging.getInstance().token
                .addOnCompleteListener { task ->
                    if (repository.pushRegistrationScope() != scope) return@addOnCompleteListener
                    val fetched = if (task.isSuccessful) task.result else null
                    if (!fetched.isNullOrBlank()) {
                        val current = token ?: fetched.also { token = it }
                        publishStatus(viewerBound = true, scope = scope)
                        register(repository, scope, current, force)
                    } else {
                        Log.w(TAG, "token fetch failed: ${task.exception?.message}")
                    }
                }
        }.onFailure { Log.w(TAG, "token fetch not possible", it) }
    }

    /** A new token arrived (rotation) - persist + upsert when a viewer exists. */
    fun onNewToken(repository: PulseRepository, fresh: String) {
        token = fresh
        val viewer = repository.viewerId
        publishStatus(viewerBound = viewer != null, scope = repository.pushRegistrationScope())
        if (!armed || viewer == null) {
            Log.i(TAG, "token stored pending identity (armed=$armed, viewer=${viewer != null})")
            return
        }
        refreshDevicePolicy(repository)
    }

    /**
     * Sign-out / identity teardown (Task 5-d - the privacy wire): the
     * registry row (token → THAT viewer) must die with the identity, or the
     * device keeps receiving the signed-out account's pushes. Fires
     * DELETE /api/push/register { token } - token-only body, no identity
     * needed - FIRE-AND-FORGET on the IO scope: sign-out NEVER blocks on it
     * and NEVER fails because of it (failures are logged, honestly). The
     * stored token is cleared SYNCHRONOUSLY first so a stale token cannot be
     * re-registered after a re-login before a fresh one arrives - the next
     * [syncRegistration] fetches from Firebase instead.
     *
     * Honest residue: DELETE removes OUR registry row only. If the call
     * fails (offline, server down) the row lingers server-side and FCM may
     * still deliver until the next successful register rebinds it - logged,
     * never faked as success.
     */
    fun signOut(repository: PulseRepository, unregisterRemote: Boolean = true) {
        val stored = token
        token = null
        lastRegistration = null
        publishStatus(viewerBound = false)
        if (!unregisterRemote) return
        if (!armed || stored.isNullOrBlank()) {
            Log.i(
                TAG,
                "sign-out: nothing to unregister (armed=$armed, hadToken=${!stored.isNullOrBlank()})",
            )
            return
        }
        io.launch {
            runCatching { repository.unregisterPushToken(stored) }
                .onSuccess { Log.i(TAG, "push token unregistered on sign-out") }
                .onFailure {
                    Log.w(TAG, "push unregister failed - server row may linger until the next register", it)
                }
        }
    }

    /** Best-effort upsert - failures are logged, never surfaced as success. */
    private fun register(repository: PulseRepository, scope: PushRegistrationScope, captured: String, force: Boolean = false) {
        io.launch {
            registrations.withLock {
                fun current() = token == captured && repository.pushRegistrationScope() == scope
                if (!current()) return@withLock
                val saved = window?.takeUnless { it.editing } ?: return@withLock
                val requested = Registration(scope, captured, saved.policy())
                if (!force && lastRegistration == requested) {
                    publishStatus(viewerBound = true, scope = scope)
                    return@withLock
                }
                val result = try {
                    repository.registerDevicePush(scope, captured, requested.policy)
                } catch (cancelled: kotlinx.coroutines.CancellationException) {
                    throw cancelled
                } catch (failed: Exception) {
                    Result.failure(failed)
                }
                if (!current()) return@withLock
                if (result.isSuccess) {
                    // Remember what the gateway accepted, not the preferences
                    // now on screen. A queued change always sends the newer values.
                    lastRegistration = requested
                } else {
                    // A failed re-check must not keep advertising an older
                    // confirmation or prevent a real retry for this binding.
                    if (lastRegistration?.scope == scope) lastRegistration = null
                    Log.w(TAG, "Push registration deferred until the next sync")
                }
                publishStatus(viewerBound = true, scope = scope, registrationUnconfirmed = result.isFailure)
            }
        }
    }
}
