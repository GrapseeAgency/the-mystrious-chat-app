package app.pulse.feature.stories

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioTrack
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import kotlin.math.PI
import kotlin.math.sin

/** Explicit original ambient audio. Video playback can loop the motif without taking a second audio focus lease. */
@Composable
internal fun StoryMusicPreview(track: String?, mixWithVideo: Boolean = false, onAudible: (Boolean) -> Unit = {}) {
    val frequencies = when(track) {
        "dawn" -> doubleArrayOf(130.8128,164.8138,195.9977,261.6256)
        "tide" -> doubleArrayOf(110.0,146.8324,164.8138,220.0)
        "starlight" -> doubleArrayOf(146.8324,185.0,220.0,293.6648)
        else -> return
    }
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var playing by remember(track) { mutableStateOf(false) }
    var failed by remember(track) { mutableStateOf(false) }
    val onPlayback by rememberUpdatedState(onAudible)
    LaunchedEffect(playing, track, lifecycle, mixWithVideo) {
        if (!playing) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            val manager = context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
            var output: AudioTrack? = null
            val attributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build()
            val focus = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
                .setAudioAttributes(attributes).setOnAudioFocusChangeListener { change -> if (change < 0) playing = false }.build()
            var granted = false
            try {
                if (!mixWithVideo) {
                    granted = manager.requestAudioFocus(focus) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED
                    if (!granted) { failed = true; return@repeatOnLifecycle }
                }
                val rate = 24000
                val samples = withContext(Dispatchers.Default) {
                    ShortArray(rate * 5) { i ->
                        val t = i.toDouble() / rate
                        val envelope = minOf(1.0,t/0.6,(5.0-t)/0.8)
                        val signal = frequencies.mapIndexed { n,f -> sin(2*PI*f*t)*(0.5+0.5*sin(2*PI*(0.18+n*0.07)*t)) }.sum()/frequencies.size
                        (signal*envelope*0.16*Short.MAX_VALUE).toInt().toShort()
                    }
                }
                val player = AudioTrack.Builder().setAudioAttributes(attributes).setAudioFormat(AudioFormat.Builder().setSampleRate(rate).setEncoding(AudioFormat.ENCODING_PCM_16BIT).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build()).setBufferSizeInBytes(samples.size*2).setTransferMode(AudioTrack.MODE_STATIC).build()
                output = player
                check(player.write(samples,0,samples.size) == samples.size)
                if (mixWithVideo) check(player.setLoopPoints(0, samples.size, -1) == AudioTrack.SUCCESS)
                player.play()
                check(player.playState == AudioTrack.PLAYSTATE_PLAYING)
                onPlayback(true)
                if (mixWithVideo) kotlinx.coroutines.awaitCancellation() else delay(5_000)
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) { failed = true }
            finally {
                output?.let { runCatching { it.stop() }; it.release() }
                onPlayback(false)
                if (granted) manager.abandonAudioFocusRequest(focus)
                playing = false
            }
        }
    }
    TextButton(onClick = { failed = false; playing = !playing }) { Text(if (playing) "Stop" else if (failed) "Retry sound" else "Play music") }
}
