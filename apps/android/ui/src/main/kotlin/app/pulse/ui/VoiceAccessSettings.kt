package app.pulse.ui

import android.accessibilityservice.AccessibilityServiceInfo
import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.provider.Settings
import android.view.accessibility.AccessibilityManager

/** Hands off to the device's own accessibility preferences, not a speech listener. */
object VoiceAccessSettings {
    private const val VOICE_ACCESS_PACKAGE = "com.google.android.apps.accessibility.voiceaccess"

    enum class Status { ENABLED, AVAILABLE, NOT_LISTED, UNKNOWN }

    /**
     * This is whether Android lists Google's Voice Access service and whether
     * it is enabled. Neither result tells us whether it is currently listening.
     */
    fun status(context: Context): Status {
        val manager = context.getSystemService(Context.ACCESSIBILITY_SERVICE) as? AccessibilityManager
            ?: return Status.UNKNOWN
        fun AccessibilityServiceInfo.isVoiceAccess() =
            resolveInfo?.serviceInfo?.packageName == VOICE_ACCESS_PACKAGE
        return try {
            when {
                manager.getEnabledAccessibilityServiceList(AccessibilityServiceInfo.FEEDBACK_ALL_MASK)
                    .orEmpty().any { it.isVoiceAccess() } -> Status.ENABLED
                manager.installedAccessibilityServiceList.orEmpty().any { it.isVoiceAccess() } -> Status.AVAILABLE
                else -> Status.NOT_LISTED
            }
        } catch (_: SecurityException) {
            Status.UNKNOWN
        }
    }

    fun open(context: Context): Boolean =
        try {
            context.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            true
        } catch (_: ActivityNotFoundException) {
            false
        } catch (_: SecurityException) {
            false
        }
}
