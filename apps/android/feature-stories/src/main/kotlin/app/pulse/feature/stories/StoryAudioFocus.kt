package app.pulse.feature.stories

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.os.Build
import androidx.annotation.RequiresApi

/** The app supports devices where AudioFocusRequest does not yet exist. */
internal class StoryAudioFocus(context: Context, attributes: AudioAttributes, gain: Int, onLoss: () -> Unit) {
    private val manager = context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    private val listener = AudioManager.OnAudioFocusChangeListener { change -> if (change < 0) onLoss() }
    private val request: FocusLease = if (Build.VERSION.SDK_INT >= 26) {
        ModernFocus(manager, attributes, gain, listener)
    } else {
        LegacyFocus(manager, gain, listener)
    }

    fun acquire(): Boolean = request.acquire()
    fun release() = request.release()

    private interface FocusLease {
        fun acquire(): Boolean
        fun release()
    }

    @RequiresApi(26)
    private class ModernFocus(
        private val manager: AudioManager, attributes: AudioAttributes, gain: Int, listener: AudioManager.OnAudioFocusChangeListener,
    ) : FocusLease {
        private val request = AudioFocusRequest.Builder(gain).setAudioAttributes(attributes)
            .setOnAudioFocusChangeListener(listener).build()

        override fun acquire() = manager.requestAudioFocus(request) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED
        override fun release() { manager.abandonAudioFocusRequest(request) }
    }

    @Suppress("DEPRECATION")
    private class LegacyFocus(
        private val manager: AudioManager, private val gain: Int, private val listener: AudioManager.OnAudioFocusChangeListener,
    ) : FocusLease {
        override fun acquire() = manager.requestAudioFocus(listener, AudioManager.STREAM_MUSIC, gain) ==
            AudioManager.AUDIOFOCUS_REQUEST_GRANTED

        override fun release() { manager.abandonAudioFocus(listener) }
    }
}
