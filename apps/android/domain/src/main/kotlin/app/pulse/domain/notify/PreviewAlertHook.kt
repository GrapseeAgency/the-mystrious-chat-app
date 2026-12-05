package app.pulse.domain.notify

/** The settings preview uses app-owned notification feedback, not a mock cue. */
object PreviewAlertHook {
    @Volatile var play: ((Boolean, Boolean, MessageAlertStyle) -> Unit)? = null

    fun playPreview(sound: Boolean, vibrate: Boolean, style: MessageAlertStyle) {
        play?.invoke(sound, vibrate, style)
    }
}
