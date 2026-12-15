package app.pulse.ui.media

import android.content.res.AssetManager
import android.media.AudioAttributes
import android.media.MediaPlayer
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

/** Main-thread playback. A new score takes over from the old bubble without mixing clips. */
private class WordPlayer(private val assets: AssetManager, private val score: List<SoundWord.Cue>) {
    companion object { private var active: WordPlayer? = null }

    var index by mutableIntStateOf(-1)
        private set
    var failed by mutableStateOf(false)
        private set
    private var player: MediaPlayer? = null

    fun stop() {
        if (active === this) active = null
        val old = player
        player = null
        index = -1
        old?.release()
    }

    fun play(at: Int, sequence: Boolean) {
        active?.stop()
        val cue = score.getOrNull(at) ?: return
        active = this
        failed = false
        try {
            val next = MediaPlayer()
            player = next
            next.setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build())
            assets.openFd("soundword_" + cue.clip + ".wav").use {
                next.setDataSource(it.fileDescriptor, it.startOffset, it.length)
            }
            next.setOnPreparedListener {
                if (player === it) {
                    index = at
                    try { it.start() } catch (_: IllegalStateException) { stop(); failed = true }
                }
            }
            next.setOnCompletionListener {
                if (player === it) {
                    stop()
                    if (sequence && at < score.lastIndex) play(at + 1, true)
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

@Composable
fun SoundWordMessage(body: String, color: Color, expiresAtMs: Long?) {
    val assets = LocalContext.current.applicationContext.assets
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val score = remember(body) { SoundWord.score(body) }
    val player = remember(assets, body, expiresAtMs) { WordPlayer(assets, score) }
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
            .clickable(role = Role.Button, onClickLabel = if (playing) "Stop SoundWord" else "Play every word") {
                if (playing) player.stop() else if (canPlay()) player.play(0, true)
            }.heightIn(min = 48.dp).padding(end = 6.dp)) {
            Box(Modifier.size(34.dp), contentAlignment = Alignment.Center) {
                if (playing) {
                    CinderFilm(CinderCue.Afterglow, Modifier.matchParentSize())
                    CinderReflection(.30f + .16f * (index % 3), Modifier.matchParentSize(), turn = (index % 7) * 16f)
                }
                Icon(if (playing) Icons.Filled.Stop else Icons.Filled.PlayArrow,
                    contentDescription = null, tint = color, modifier = Modifier.size(20.dp))
            }
            Spacer(Modifier.width(5.dp))
            Text(when {
                player.failed -> "Sound unavailable · Retry"
                playing -> "Stop · " + (index + 1) + " / " + score.size
                else -> "SoundWord · Play or tap a word"
            }, fontSize = 12.sp, fontWeight = FontWeight.SemiBold, color = color)
        }
    }
}
