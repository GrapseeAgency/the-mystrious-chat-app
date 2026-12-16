package app.pulse.feature.stories

import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioTrack
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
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
    app.pulse.protocol.StorySoundtrackCatalog.choices(catalogVersion)

/** Explicit original ambient audio. Video playback can loop the motif without taking a second audio focus lease. */
@Composable
fun StoryMusicPreview(track: String?, mixWithVideo: Boolean = false, audioPrivacy:StoryAudioPrivacy?=null,
                      draftPlaybackAllowed: (() -> Boolean)? = null,
                      playbackAllowed: (() -> Boolean)? = null,
                      onListening: (Boolean) -> Unit = {},
                      onAudible: (Boolean) -> Unit = {}) {
    val motif = remember(track) { StoryMotif.named(track) } ?: return
    val draft = draftPlaybackAllowed != null
    val animateInk by rememberUpdatedState(!app.pulse.ui.LocalPulseReducedMotion.current && !app.pulse.ui.PulseMotionGate.quiet)
    val gentleInk by rememberUpdatedState(app.pulse.ui.LocalPulseGentleMotion.current)
    var previewStart by remember(track) { mutableIntStateOf(0) }
    var readAt by remember(track) { mutableFloatStateOf(0f) }
    var sounding by remember(track) { mutableStateOf(false) }
    val context = LocalContext.current
    val privacy=audioPrivacy ?: rememberStoryAudioPrivacy()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var playing by remember(track) { mutableStateOf(false) }
    var failed by remember(track) { mutableStateOf(false) }
    val onPlayback by rememberUpdatedState(onAudible)
    val onEngagement by rememberUpdatedState(onListening)
    val allowed by rememberUpdatedState(draftPlaybackAllowed)
    val ownsPlayback by rememberUpdatedState(playbackAllowed)
    fun mayPlay() = privacy.watching && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        (ownsPlayback?.invoke() ?: true) && (allowed?.invoke() ?: true)
    fun listen(active: Boolean) {
        if (playing == active) return
        playing = active
        onEngagement(active)
    }
    DisposableEffect(track, lifecycle, mixWithVideo) {
        onDispose { listen(false) }
    }
    LaunchedEffect(playing, track, lifecycle, mixWithVideo) {
        if (!playing || !mayPlay()) {
            listen(false)
            return@LaunchedEffect
        }
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (!playing || !mayPlay()) {
                listen(false)
                return@repeatOnLifecycle
            }
            var output: AudioTrack? = null
            val attributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build()
            fun silence(){
                output?.let{player->runCatching{player.setVolume(0f);player.pause()}}
                listen(false)
                sounding=false
                onPlayback(false)
            }
            val release=privacy.claim(::silence)
            if(release==null){failed=true;listen(false);return@repeatOnLifecycle}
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
                val rate = 24_000
                val start = if (draft && !mixWithVideo) previewStart else 0
                val first = start * rate
                val frames = rate * 5 - first
                val samples = withContext(Dispatchers.Default) {
                    val work = kotlinx.coroutines.currentCoroutineContext()
                    ShortArray(frames) { i ->
                        if (i % 2_048 == 0) work.ensureActive()
                        val t = (first + i).toDouble() / rate
                        // An audition may begin mid-cycle. Ease in for 8 ms; full published motifs are untouched.
                        val splice = if (first == 0) 1.0 else minOf(1.0, i / (rate * .008))
                        val envelope = motif.envelope(t)
                        var signal = 0.0
                        for (n in motif.pitches.indices) {
                            val phase = 2 * PI * motif.pitches[n] * t
                            val voice = if (motif.overtone) (sin(phase) + 0.10 * sin(2 * phase)) / 1.10 else sin(phase)
                            signal += voice * motif.voiceWeight(n, t)
                        }
                        (signal / motif.pitches.size * (envelope * 0.16) * splice * Short.MAX_VALUE).roundToInt().toShort()
                    }
                }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!playing || !mayPlay()) return@repeatOnLifecycle
                val format = AudioFormat.Builder().setSampleRate(rate).setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                    .setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build()
                val player = AudioTrack(attributes, format, frames * 2, AudioTrack.MODE_STATIC,
                    AudioManager.AUDIO_SESSION_ID_GENERATE)
                output = player
                check(player.write(samples, 0, frames) == frames)
                if (mixWithVideo) check(player.setLoopPoints(0, samples.size, -1) == AudioTrack.SUCCESS)
                if (!playing || !mayPlay()) return@repeatOnLifecycle
                player.play()
                check(player.playState == AudioTrack.PLAYSTATE_PLAYING)
                onPlayback(true)
                if (mixWithVideo) kotlinx.coroutines.awaitCancellation()
                else if (!draft) delay(5_000)
                else {
                    sounding = true
                    // The cursor comes from the actual audio device counter, never from a UI clock.
                    val deadline = android.os.SystemClock.elapsedRealtime() + (5 - start) * 1_000L + 750L
                    while (playing && mayPlay() && android.os.SystemClock.elapsedRealtime() < deadline) {
                        val heard = player.playbackHeadPosition.toLong() and 0xffff_ffffL
                        if (heard >= frames.toLong()) break
                        if (animateInk) readAt = start + heard.toFloat() / rate
                        delay(if (!animateInk) 180L else if (gentleInk) 120L else 60L)
                    }
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) { failed = true }
            finally {
                focusCurrent=false
                output?.let { runCatching { it.stop() }; runCatching { it.release() } }
                release()
                onPlayback(false)
                if (granted) focus.release()
                sounding = false
                listen(false)
            }
        }
    }
    if (draft) StoryScoreControl(motif, previewStart,
        if (sounding && animateInk) readAt else previewStart.toFloat(), sounding, enabled = !playing && mayPlay()) { cue ->
        if (!playing && mayPlay() && cue in listOf(0,2,4)) { previewStart = cue; readAt = cue.toFloat() }
    }
    TextButton(
        onClick = {
            if (playing || mayPlay()) { failed = false; if (!playing) readAt = previewStart.toFloat(); listen(!playing) }
        },
        enabled = playing || mayPlay(),
    ) {
        Text(when {
            playing -> if (draft && !sounding) stringResource(R.string.story_score_cancel) else if (draft) "Stop preview" else "Stop"
            failed -> if (draftPlaybackAllowed != null) "Retry preview" else "Retry sound"
            draft -> stringResource(R.string.story_score_play_at, previewStart)
            else -> "Play music"
        })
    }
}
