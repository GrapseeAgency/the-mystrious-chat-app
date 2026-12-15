package app.pulse.ui.media

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.MediaPlayer
import android.os.Build
import androidx.annotation.RequiresApi
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.protocol.SoundWord
import kotlinx.coroutines.delay

/** Main-thread playback. A single explicit score owns audio focus and releases
 * it on stop, interruption or teardown. Word-to-word playback never reacquires focus. */
private class WordPlayer(private val app: Context, private val score: List<SoundWord.Cue>) {
    companion object { private var active: WordPlayer? = null }

    var index by mutableIntStateOf(-1)
        private set
    var preparing by mutableStateOf(false)
        private set
    var failed by mutableStateOf(false)
        private set
    private var player: MediaPlayer? = null
    private var releaseFocus: (() -> Unit)? = null
    private var focusVersion = 0L
    private val attributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()

    fun stop() {
        if (active === this) active = null
        focusVersion++
        val old = player
        player = null
        index = -1
        preparing = false
        old?.release()
        val relinquish = releaseFocus
        releaseFocus = null
        relinquish?.invoke()
    }

    fun play(at: Int, sequence: Boolean) {
        if (at !in score.indices) return
        active?.stop()
        failed = false
        val manager = app.getSystemService(Context.AUDIO_SERVICE) as? AudioManager
        val request = ++focusVersion
        val listener = AudioManager.OnAudioFocusChangeListener { change ->
            if (change < 0 && active === this && request == focusVersion) stop()
        }
        val acquired = try {
            manager?.let { requestSoundWordFocus(it, attributes, listener) }
        } catch (_: RuntimeException) { null }
        if (acquired == null) { failed = true; return }
        releaseFocus = acquired
        active = this
        playCue(at, sequence)
    }

    private fun playCue(at: Int, sequence: Boolean) {
        val cue = score.getOrNull(at) ?: run { stop(); return }
        val old = player
        player = null
        old?.release()
        index = -1
        preparing = true
        try {
            val next = MediaPlayer()
            player = next
            next.setAudioAttributes(attributes)
            app.assets.openFd("soundword_" + cue.clip + ".wav").use {
                next.setDataSource(it.fileDescriptor, it.startOffset, it.length)
            }
            next.setOnPreparedListener {
                if (player === it && active === this) {
                    try { it.start(); index = at; preparing = false }
                    catch (_: IllegalStateException) { stop(); failed = true }
                }
            }
            next.setOnCompletionListener {
                if (player === it && active === this) {
                    if (sequence && at < score.lastIndex) playCue(at + 1, true)
                    else stop()
                }
            }
            next.setOnErrorListener { instance, _, _ ->
                if (player === instance) { stop(); failed = true }
                true
            }
            next.prepareAsync()
        } catch (_: Exception) { stop(); failed = true }
    }
}

@Suppress("DEPRECATION")
private fun requestSoundWordFocus(manager: AudioManager, attributes: AudioAttributes,
                                    listener: AudioManager.OnAudioFocusChangeListener): (() -> Unit)? {
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) return SoundWordFocus26.request(manager, attributes, listener)
    return if (manager.requestAudioFocus(listener, AudioManager.STREAM_MUSIC,
        AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED) {
        { manager.abandonAudioFocus(listener); Unit }
    } else null
}

@RequiresApi(Build.VERSION_CODES.O)
private object SoundWordFocus26 {
    fun request(manager: AudioManager, attributes: AudioAttributes,
                listener: AudioManager.OnAudioFocusChangeListener): (() -> Unit)? {
        val intent = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
            .setAudioAttributes(attributes)
            .setAcceptsDelayedFocusGain(false)
            .setWillPauseWhenDucked(true)
            .setOnAudioFocusChangeListener(listener)
            .build()
        return if (manager.requestAudioFocus(intent) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED) {
            { manager.abandonAudioFocusRequest(intent); Unit }
        } else null
    }
}

@Composable
fun SoundWordMessage(body: String, color: Color, expiresAtMs: Long?) {
    val app = LocalContext.current.applicationContext
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val score = remember(body) { SoundWord.score(body) }
    val player = remember(app, body, expiresAtMs) { WordPlayer(app, score) }
    var expired by remember(expiresAtMs) { mutableStateOf(expiresAtMs != null && expiresAtMs <= System.currentTimeMillis()) }
    DisposableEffect(player, lifecycle) {
        val observer = LifecycleEventObserver { _, _ ->
            if (!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) player.stop()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); player.stop() }
    }
    LaunchedEffect(player, expiresAtMs) {
        expiresAtMs ?: return@LaunchedEffect
        delay((expiresAtMs - System.currentTimeMillis()).coerceAtLeast(0))
        expired = true
        player.stop()
    }
    if (expired || score.isEmpty()) { Text("SoundWord unavailable", color = color); return }
    fun canPlay() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
        (expiresAtMs == null || expiresAtMs > System.currentTimeMillis())
    var layout by remember(body) { mutableStateOf<TextLayoutResult?>(null) }
    val index = player.index
    val playing = index >= 0
    val engaged = playing || player.preparing
    Column {
        val script = remember(body, index, color) {
            buildAnnotatedString {
                append(body)
                score.getOrNull(index)?.let {
                    addStyle(SpanStyle(background = color.copy(alpha = .21f)), it.start, it.end)
                }
            }
        }
        Text(script, color = color, fontSize = 16.sp, lineHeight = 23.sp, onTextLayout = { layout = it },
            modifier = Modifier.pointerInput(player, lifecycle) {
                detectTapGestures { point ->
                    val pos = layout?.getOffsetForPosition(point) ?: return@detectTapGestures
                    val tapped = score.indexOfFirst { pos >= it.start && pos < it.end }
                    if (tapped >= 0 && canPlay()) player.play(tapped, false)
                }
            })
        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier
            .clickable(role = Role.Button, onClickLabel = if (engaged) "Stop SoundWord" else "Play every word") {
                if (engaged) player.stop() else if (canPlay()) player.play(0, true)
            }.heightIn(min = 48.dp).padding(end = 6.dp)) {
            Box(Modifier.size(34.dp), contentAlignment = Alignment.Center) {
                if (playing) {
                    CinderFilm(CinderCue.Afterglow, Modifier.matchParentSize())
                    CinderReflection(.30f + .16f * (index % 3), Modifier.matchParentSize(), turn = (index % 7) * 16f)
                }
                Icon(if (engaged) Icons.Filled.Stop else Icons.Filled.PlayArrow,
                    contentDescription = null, tint = color, modifier = Modifier.size(20.dp))
            }
            Spacer(Modifier.width(5.dp))
            Text(when {
                player.failed -> "Sound unavailable · Retry"
                playing -> "Stop · " + (index + 1) + " / " + score.size
                player.preparing -> "Preparing audio · Tap to stop"
                else -> "SoundWord · Play or tap a word"
            }, fontSize = 12.sp, fontWeight = FontWeight.SemiBold, color = color)
        }
    }
}
