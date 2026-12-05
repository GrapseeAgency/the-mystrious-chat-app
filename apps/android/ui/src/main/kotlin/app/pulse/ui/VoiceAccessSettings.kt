package app.pulse.ui

import android.content.Context
import android.content.Intent
import android.provider.Settings

/** Hands off to the device's own accessibility preferences, not a speech listener. */
object VoiceAccessSettings {
    fun open(context: Context): Boolean =
        try {
            context.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            true
        } catch (_: android.content.ActivityNotFoundException) {
            false
        } catch (_: SecurityException) {
            false
        }
}
