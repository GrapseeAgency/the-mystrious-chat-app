package app.pulse.android.notify

import app.pulse.domain.sync.incomingPreview
import android.content.Context
import android.media.AudioAttributes
import android.media.RingtoneManager
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.Message
import java.util.concurrent.ConcurrentHashMap

/**
 * R6 - M4: incoming-message attention (web 2-note WebAudio ding honoring
 * quiet hours + per-room mute; iOS PulseSession noteIncomingAttention
 * parity). Fires ONLY while the app is foregrounded - backgrounded rooms
 * stay silent until a real push channel exists (honest limitation, same as
 * the reminder loop). Gates, in order:
 *  1. app foregrounded (MainActivity onStart/onStop flips the flag)
 *  2. live main-room arrivals, not the viewer's outgoing action; server-marked
 *     automation is incoming even if it represents that member's senderId
 *  3. LOCAL quiet hours (ReminderAlertPolicy.quietNow - the same window the
 *     reminder notifier honors)
 *  4. per-room mute (the conversation's mutedUntil window is in the future)
 *  then: ding if the DEVICE soundOn master AND the account notifSound pop
 *  are both on (web gate chain pulse-realtime-provider.tsx:602-605 -
 *  !muted && !quiet → playIncomingPing [device soundOn] + haptic [haptics]);
 *  vibration if prefs notifVibrate (the same Wave-8 blob ReminderAlertPolicy
 *  mirrors).
 */
object IncomingAttention {

    /** Process-foreground flag - a single activity means app-level truth. */
    @Volatile
    var foreground: Boolean = false

    @Volatile var activeReadingRoom: String? = null
        private set
    private var readingOwner: Any? = null

    /** A closing obscured room must not clear a newer thread's attention lease. */
    @Synchronized
    fun beginReading(roomId: String): () -> Unit {
        val owner = Any()
        readingOwner = owner
        activeReadingRoom = roomId
        return { endReading(owner) }
    }

    @Synchronized
    private fun endReading(owner: Any) {
        if (readingOwner !== owner) return
        readingOwner = null
        activeReadingRoom = null
    }

    /** conversationId → mutedUntil epoch-ms (only future windows are kept). */
    private val mutedUntilMs = ConcurrentHashMap<String, Long>()

    /** Called on every conversations-list emission (PulseApplication hook). */
    fun syncMutes(conversations: List<Conversation>) {
        val now = System.currentTimeMillis()
        mutedUntilMs.clear()
        conversations.filter { it.mutedUntilEpoch > now }.forEach {
            mutedUntilMs[it.id] = it.mutedUntilEpoch
        }
    }

    // Limit replayed alerts without suppressing message storage or UI updates.
    private val recentAlerts = IncomingAlertHistory()

    /** One PulseEvent.MessageReceived - evaluates the gate chain live. */
    fun onMessageReceived(context: Context, conversationId: String, message: Message, viewerId: String?, alertPrefs: app.pulse.protocol.WirePulsePrefs) {
        if (!foreground || activeReadingRoom == conversationId) return
        val preview = message.incomingPreview(viewerId, conversationId) ?: return
        if (ReminderAlertPolicy.quietNow() || alertPrefs.presenceMode == "dnd") return
        if ((mutedUntilMs[conversationId] ?: 0L) > System.currentTimeMillis()) return
        if (viewerId == null || !recentAlerts.admit(viewerId, conversationId, message.id)) return
        // R7 item 7 - the preview line the settings row promises ("Message
        // text in notification-style toasts."): notification-banner semantics
        // with the notifPreviews gate - body preview when ON, generic "New
        // message" when OFF (PulseWave8Logic.incomingPreviewText, the helper
        // that used to have zero callers). Quiet-hours + mute gates unchanged.
        runCatching {
            android.widget.Toast.makeText(
                context,
                app.pulse.protocol.PulseWave8Logic.incomingPreviewText(alertPrefs.notifPreviews == true, preview.senderName, preview.body),
                android.widget.Toast.LENGTH_SHORT,
            ).show()
        }
        if (ReminderAlertPolicy.deviceSoundOn && alertPrefs.notifSound == true) playPing(context)
        if (alertPrefs.notifVibrate == true) buzz(context)
    }

    /**
     * R14 - Settings → Notifications "Preview alert" (web settings-screen.tsx
     * Test group, :1258-1275): the REAL ding/buzz path honoring the toggles -
     * quiet hours silences honestly, the ding obeys the device soundOn master
     * (playIncomingPing parity) and the buzz obeys the haptics toggle
     * (haptic(30) parity).
     */
    fun previewAlert(context: Context, hapticsOn: Boolean) {
        if (ReminderAlertPolicy.quietNow()) {
            runCatching {
                android.widget.Toast.makeText(
                    context,
                    "Quiet hours active - the alert would be silenced right now.",
                    android.widget.Toast.LENGTH_SHORT,
                ).show()
            }
            return
        }
        if (ReminderAlertPolicy.deviceSoundOn) playPing(context)
        if (hapticsOn) buzz(context)
    }

    /** Default notification sound, played on the NOTIFICATION usage route. */
    private fun playPing(context: Context) {
        runCatching {
            val uri = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION) ?: return
            val ringtone = RingtoneManager.getRingtone(context, uri) ?: return
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
                ringtone.setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_NOTIFICATION)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                        .build(),
                )
            }
            ringtone.play()
        }
    }

    /** Short buzz - VibratorManager on 31+, legacy Vibrator service below. */
    private fun buzz(context: Context) {
        runCatching {
            val vibrator: Vibrator? = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                (context.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager)?.defaultVibrator
            } else {
                @Suppress("DEPRECATION")
                context.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
            }
            if (vibrator?.hasVibrator() != true) return
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                vibrator.vibrate(VibrationEffect.createOneShot(180L, VibrationEffect.DEFAULT_AMPLITUDE))
            } else {
                @Suppress("DEPRECATION")
                vibrator.vibrate(180L)
            }
        }
    }
}

/** Bounded, account-and-room-scoped admission of foreground message alerts. */
internal class IncomingAlertHistory(private val capacity: Int = 512) {
    init { require(capacity > 0) }
    private val recent = LinkedHashSet<Triple<String, String, String>>()

    @Synchronized
    fun admit(viewerId: String, roomId: String, messageId: String): Boolean {
        if (!recent.add(Triple(viewerId, roomId, messageId))) return false
        if (recent.size > capacity) recent.remove(recent.first())
        return true
    }
}
