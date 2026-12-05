package app.pulse.feature.stories

import android.media.AudioAttributes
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
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext
import kotlin.math.PI
import kotlin.math.sin
import kotlin.math.roundToInt

fun storySoundtrackChoices(catalogVersion: Int?): List<String> =
    if (catalogVersion == 2) listOf("none", "dawn", "tide", "starlight", "rainlight", "emberwood")
    else listOf("none", "dawn", "tide", "starlight")

/** Explicit original ambient audio. Video playback can loop the motif without taking a second audio focus lease. */
@Composable
fun StoryMusicPreview(track: String?, mixWithVideo: Boolean = false, audioPrivacy:StoryAudioPrivacy?=null,
                      draftPlaybackAllowed: (() -> Boolean)? = null,
                      onAudible: (Boolean) -> Unit = {}) {
    val frequencies = remember(track) { when(track) {
        "dawn" -> doubleArrayOf(130.8128,164.8138,195.9977,261.6256)
        "tide" -> doubleArrayOf(110.0,146.8324,164.8138,220.0)
        "starlight" -> doubleArrayOf(146.8324,185.0,220.0,293.6648)
        "rainlight" -> doubleArrayOf(174.6141,261.6256,293.6648,349.2282)
        "emberwood" -> doubleArrayOf(98.0,146.8324,196.0,246.9417)
        else -> null
    } } ?: return
    val context = LocalContext.current
    val privacy=audioPrivacy ?: rememberStoryAudioPrivacy()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var playing by remember(track) { mutableStateOf(false) }
    var failed by remember(track) { mutableStateOf(false) }
    val onPlayback by rememberUpdatedState(onAudible)
    val allowed by rememberUpdatedState(draftPlaybackAllowed)
    fun mayPlay() = privacy.watching && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        (allowed?.invoke() ?: true)
    LaunchedEffect(playing, track, lifecycle, mixWithVideo) {
        if (!playing || !mayPlay()) {
            playing = false
            return@LaunchedEffect
        }
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (!playing || !mayPlay()) {
                playing = false
                return@repeatOnLifecycle
            }
            var output: AudioTrack? = null
            val attributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build()
            fun silence(){
                output?.let{player->runCatching{player.setVolume(0f);player.pause()}}
                playing=false
                onPlayback(false)
            }
            val release=privacy.claim(::silence)
            if(release==null){failed=true;playing=false;return@repeatOnLifecycle}
            val handler=android.os.Handler(android.os.Looper.getMainLooper())
            var focusCurrent=true
            val focus = StoryAudioFocus(context, attributes, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK) {
                handler.post{if(focusCurrent)silence()}
            }
            var granted = false
            try {
                if (!mixWithVideo) {
                    granted = focus.acquire()
                    if (!granted) { failed = true; return@repeatOnLifecycle }
                }
                val rate = 24000
                val samples = withContext(Dispatchers.Default) {
                    val work = kotlinx.coroutines.currentCoroutineContext()
                    val pace = when(track) { "rainlight" -> 1.30; "emberwood" -> 0.65; else -> 1.0 }
                    val warmHarmonic = track == "emberwood"
                    ShortArray(rate * 5) { i ->
                        if (i % 2_048 == 0) work.ensureActive()
                        val t = i.toDouble() / rate
                        val envelope = minOf(1.0, t / 0.6, (5.0 - t) / 0.8)
                        var signal = 0.0
                        for (n in frequencies.indices) {
                            val phase = 2 * PI * frequencies[n] * t
                            val voice = if (warmHarmonic) (sin(phase) + 0.10 * sin(2 * phase)) / 1.10 else sin(phase)
                            signal += voice * (0.5 + 0.5 * sin(2 * PI * (0.18 + n * 0.07) * t * pace))
                        }
                        (signal / frequencies.size * (envelope * 0.16) * Short.MAX_VALUE).roundToInt().toShort()
                    }
                }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!playing || !mayPlay()) return@repeatOnLifecycle
                val format = AudioFormat.Builder().setSampleRate(rate).setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                    .setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build()
                val player = AudioTrack(attributes, format, samples.size * 2, AudioTrack.MODE_STATIC,
                    AudioManager.AUDIO_SESSION_ID_GENERATE)
                output = player
                check(player.write(samples,0,samples.size) == samples.size)
                if (mixWithVideo) check(player.setLoopPoints(0, samples.size, -1) == AudioTrack.SUCCESS)
                if (!playing || !mayPlay()) return@repeatOnLifecycle
                player.play()
                check(player.playState == AudioTrack.PLAYSTATE_PLAYING)
                onPlayback(true)
                if (mixWithVideo) kotlinx.coroutines.awaitCancellation() else delay(5_000)
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) { failed = true }
            finally {
                focusCurrent=false
                output?.let { runCatching { it.stop() }; runCatching { it.release() } }
                release()
                onPlayback(false)
                if (granted) focus.release()
                playing = false
            }
        }
    }
    TextButton(
        onClick = {
            if (playing || mayPlay()) { failed = false; playing = !playing }
        },
        enabled = playing || mayPlay(),
    ) {
        Text(when {
            playing -> if (draftPlaybackAllowed != null) "Stop preview" else "Stop"
            failed -> if (draftPlaybackAllowed != null) "Retry preview" else "Retry sound"
            draftPlaybackAllowed != null -> "Preview music"
            else -> "Play music"
        })
    }
}
