package app.pulse.ui.media

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.MediaPlayer
import android.os.Build
import android.os.Handler
import android.os.Looper
import androidx.annotation.RequiresApi
import androidx.core.content.ContextCompat
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.filled.KeyboardArrowLeft
import androidx.compose.material.icons.filled.KeyboardArrowRight
import androidx.compose.material3.FilterChip
import androidx.compose.material3.IconButton
import androidx.compose.material3.TextButton
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.platform.LocalWindowInfo
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.PulseMotionGate
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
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
import androidx.compose.ui.semantics.ProgressBarRangeInfo
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.progressBarRangeInfo
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.setProgress
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.core.audio.AudioOwnership
import app.pulse.protocol.SoundWord
import java.util.UUID
import kotlinx.coroutines.delay

private data class WordPlaybackRequest(val at: Int, val sequence: Boolean, val from: Float = 0f)

private data class WordPlaybackFailure(val reason: String, val exact: WordPlaybackRequest) {
    fun retryLabel(wordTones: Boolean): String = when {
        !exact.sequence -> "Retry this word"
        wordTones -> "Retry all words"
        else -> "Retry word sounds"
    }
}

/** Main-thread playback. A single explicit score owns audio focus and releases
 * it on stop, interruption or teardown. Word-to-word playback never reacquires focus. */
private class WordPlayer(
    private val app: Context,
    private val score: List<SoundWord.Cue>,
    private val expiresAtMs: Long?,
    private val playbackOwned: () -> Boolean,
) {
    companion object { private var active: WordPlayer? = null }

    var index by mutableIntStateOf(-1)
        private set
    var preparing by mutableStateOf(false)
        private set
    var failure by mutableStateOf<WordPlaybackFailure?>(null)
        private set
    private var request: WordPlaybackRequest? = null
    private var player: MediaPlayer? = null
    private var releaseFocus: (() -> Unit)? = null
    private var focusVersion = 0L
    private var routeListener: BroadcastReceiver? = null
    private var outputTicket: String? = null
    private val main = Handler(Looper.getMainLooper())
    private val attributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()

    fun stop() {
        if (active === this) active = null
        focusVersion++
        val old = player
        player = null
        index = -1
        preparing = false
        request = null
        failure = null
        val relinquish = releaseFocus
        releaseFocus = null
        val listener = routeListener
        routeListener = null
        val token = outputTicket
        outputTicket = null
        try {
            old?.release()
        } finally {
            listener?.let { runCatching { app.unregisterReceiver(it) } }
            runCatching { relinquish?.invoke() }
            token?.let { AudioOwnership.shared.release(it) }
        }
    }

    private fun fail(reason: String) {
        val exact = request
        stop()
        if (exact != null) failure = WordPlaybackFailure(reason, exact)
    }

    fun playhead(at: Int): Float? {
        val source = player ?: return null
        if (active !== this || index != at || preparing) return null
        return runCatching {
            val span = source.duration
            if (source.isPlaying && span > 0) (source.currentPosition.toFloat() / span).coerceIn(0f, 1f) else null
        }.getOrNull()
    }

    fun play(exact: WordPlaybackRequest) {
        if (!playbackOwned() || exact.at !in score.indices || expiresAtMs?.let { it <= System.currentTimeMillis() } == true) return
        active?.stop()
        request = exact
        failure = null
        val manager = app.getSystemService(Context.AUDIO_SERVICE) as? AudioManager
        val version = ++focusVersion
        val token = UUID.randomUUID().toString()
        fun interrupt(reason: String) {
            if (outputTicket == token && focusVersion == version) fail(reason)
        }
        if (!AudioOwnership.shared.acquirePlayback(token) {
                if (Looper.myLooper() == main.looper) interrupt("Playback interrupted")
                else main.post { interrupt("Playback interrupted") }
            }) { fail("Audio is in use"); return }
        outputTicket = token
        val route = object : BroadcastReceiver() {
            override fun onReceive(context: Context, intent: Intent) {
                if (intent.action == AudioManager.ACTION_AUDIO_BECOMING_NOISY) interrupt("Audio output changed")
            }
        }
        try {
            ContextCompat.registerReceiver(app, route, IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),
                ContextCompat.RECEIVER_NOT_EXPORTED)
            routeListener = route
        } catch (_: RuntimeException) {
            fail("Audio output unavailable"); return
        }
        val listener = AudioManager.OnAudioFocusChangeListener { change ->
            if (change < 0) interrupt("Playback interrupted")
        }
        val acquired = try {
            manager?.let { requestSoundWordFocus(it, attributes, listener) }
        } catch (_: RuntimeException) { null }
        if (acquired == null) { fail("Audio is in use"); return }
        releaseFocus = acquired
        active = this
        playCue(exact.at, exact.sequence, exact.from)
    }

    private fun playCue(at: Int, sequence: Boolean, startAt: Float = 0f) {
        if (!playbackOwned() || (expiresAtMs != null && System.currentTimeMillis() >= expiresAtMs)) { stop(); return }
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
            fun startPrepared(source: MediaPlayer) {
                if (player !== source || active !== this) return
                if (!playbackOwned() || (expiresAtMs != null && System.currentTimeMillis() >= expiresAtMs)) { stop(); return }
                try {
                    source.setOnSeekCompleteListener(null)
                    source.start(); index = at; preparing = false
                } catch (_: IllegalStateException) { fail("Sound unavailable") }
            }
            next.setOnPreparedListener {
                if (player === it && active === this) {
                    try {
                        val position = (it.duration * startAt.coerceIn(0f, .95f)).toInt()
                        if (position > 0) {
                            it.setOnSeekCompleteListener { current -> startPrepared(current) }
                            it.seekTo(position)
                        } else startPrepared(it)
                    } catch (_: IllegalStateException) { fail("Sound unavailable") }
                }
            }
            next.setOnCompletionListener {
                if (player === it && active === this) {
                    if (sequence && at < score.lastIndex) playCue(at + 1, true)
                    else stop()
                }
            }
            next.setOnErrorListener { instance, _, _ ->
                if (player === instance) fail("Sound unavailable")
                true
            }
            next.prepareAsync()
        } catch (_: Exception) { fail("Sound unavailable") }
    }
}

@Suppress("DEPRECATION")
private fun requestSoundWordFocus(manager: AudioManager, attributes: AudioAttributes,
                                    listener: AudioManager.OnAudioFocusChangeListener): (() -> Unit)? {
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) return SoundWordFocus26.request(manager, attributes, listener)
    return if (manager.requestAudioFocus(listener, AudioManager.STREAM_MUSIC,
        AudioManager.AUDIOFOCUS_GAIN_TRANSIENT) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED) {
        { manager.abandonAudioFocus(listener); Unit }
    } else null
}

@RequiresApi(Build.VERSION_CODES.O)
private object SoundWordFocus26 {
    fun request(manager: AudioManager, attributes: AudioAttributes,
                listener: AudioManager.OnAudioFocusChangeListener): (() -> Unit)? {
        val intent = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT)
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

/** The ink strip is derived from bundled cue samples and follows the real audio playhead. */
@Composable
fun SoundWordMessage(
    body: String,
    color: Color,
    expiresAtMs: Long?,
    allowWordTones: Boolean = true,
    draftPreview: Boolean = false,
    playbackAllowed: () -> Boolean = { true },
) {
    val app = LocalContext.current.applicationContext
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val window = LocalWindowInfo.current
    val focused = window.isWindowFocused
    val meterMoving = !LocalPulseReducedMotion.current && !PulseMotionGate.quiet
    var wantsWordTones by remember(body, expiresAtMs, allowWordTones) { mutableStateOf(false) }
    val wordTones = allowWordTones && wantsWordTones
    val score = remember(body, wordTones) {
        if (wordTones) SoundWord.score(body) else SoundWord.foleyScore(body)
    }
    val playStillOwned by rememberUpdatedState<() -> Boolean>({
        playbackAllowed() && window.isWindowFocused && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    })
    val player = remember(app, body, expiresAtMs, wordTones) {
        WordPlayer(app, score, expiresAtMs) { playStillOwned() }
    }
    var expired by remember(expiresAtMs) { mutableStateOf(expiresAtMs != null && expiresAtMs <= System.currentTimeMillis()) }
    var chosen by remember(player) { mutableIntStateOf(0) }
    var seek by remember(player) { mutableFloatStateOf(0f) }
    var playhead by remember(player) { mutableStateOf<Float?>(null) }
    DisposableEffect(player, lifecycle) {
        val observer = LifecycleEventObserver { _, _ ->
            if (!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) player.stop()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); player.stop() }
    }
    val permitted = playbackAllowed()
    LaunchedEffect(player, focused, permitted) { if (!focused || !permitted) player.stop() }
    LaunchedEffect(player, expiresAtMs) {
        expiresAtMs ?: return@LaunchedEffect
        delay((expiresAtMs - System.currentTimeMillis()).coerceAtLeast(0))
        expired = true
        player.stop()
    }
    val index = player.index
    LaunchedEffect(player, index, meterMoving, focused) {
        playhead = null
        if (index !in score.indices) return@LaunchedEffect
        chosen = index
        if (!meterMoving || !focused) return@LaunchedEffect
        while (index == player.index && window.isWindowFocused) {
            playhead = player.playhead(index)
            delay(34)
        }
    }
    if (expired) { Text("SoundWord unavailable", color = color); return }
    if (!permitted && !draftPreview) {
        // Covering the chat changes audio ownership, not the text it shows.
        Text(body, color = color, fontSize = 16.sp, lineHeight = 23.sp)
        return
    }
    fun canPlay() = playStillOwned() &&
        (expiresAtMs == null || expiresAtMs > System.currentTimeMillis())
    fun present(exact: WordPlaybackRequest) {
        if (exact.at in score.indices && canPlay()) {
            chosen = exact.at
            seek = exact.from
            player.play(exact)
        }
    }
    fun playWord(i: Int, from: Float = 0f) = present(WordPlaybackRequest(i, false, from))
    fun browse(i: Int) {
        if (i in score.indices && canPlay()) { player.stop(); chosen = i; seek = 0f }
    }
    var layout by remember(body, wordTones) { mutableStateOf<TextLayoutResult?>(null) }
    val playing = index >= 0
    val engaged = playing || player.preparing
    if (draftPreview) {
        // The editor is already showing this body. Keep the keyboard and Send in reach.
        if (score.isEmpty()) {
            Text("No matching sounds yet. Try sea, rain or পাখি.", color = color, fontSize = 12.sp)
        } else {
            val retry = player.failure
            val cue = score.getOrNull(index) ?: score.first()
            val label = when {
                engaged -> "Stop · " + soundWordCueTitle(cue.clip)
                retry != null -> retry.reason + " · Retry"
                score.size == 1 -> "Preview · " + soundWordCueTitle(cue.clip)
                else -> "Preview " + score.size + " sounds"
            }
            Row(Modifier.fillMaxWidth().clickable(enabled = permitted, role = Role.Button,
                onClickLabel = if (engaged) "Stop SoundWord preview" else "Play draft locally") {
                if (engaged) player.stop()
                else if (player.failure == retry) present(retry?.exact ?: WordPlaybackRequest(0, true))
            }.heightIn(min = 48.dp).padding(horizontal = 10.dp), verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Icon(if (engaged) Icons.Filled.Stop else Icons.Filled.PlayArrow, null, tint = color)
                Text(label, color = color, fontSize = 13.sp, modifier = Modifier.weight(1f))
                SoundWordInk(cue.clip, if (playing) playhead else null, 0f, color,
                    Modifier.width(76.dp).height(30.dp), choose = null)
            }
        }
        return
    }
    val border = RoundedCornerShape(12.dp)
    Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
        if (allowWordTones) {
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.horizontalScroll(rememberScrollState())) {
                FilterChip(selected = !wordTones, onClick = {
                    if (wordTones) { player.stop(); wantsWordTones = false }
                }, label = { Text("Word sounds", color = color) })
                FilterChip(selected = wordTones, onClick = {
                    if (!wordTones) { player.stop(); wantsWordTones = true }
                }, label = { Text("Word tones", color = color) })
            }
            Text(if (wordTones) "Original score: other words get a soft tone."
                else "Only words with a matching sound play.", color = color, fontSize = 11.sp)
        }
        if (score.isEmpty()) {
            Text(body, color = color, fontSize = 16.sp, lineHeight = 23.sp)
            Text(if (wordTones) "No words to play." else "No matching sounds. Your words stay readable.",
                color = color, fontSize = 12.sp)
            return@Column
        }
        val selected = (if (playing) index else chosen).coerceIn(0, score.lastIndex)
        val cue = score[selected]
        val token = body.substring(cue.start, cue.end)
        val script = remember(body, wordTones, selected, color) {
            buildAnnotatedString {
                append(body)
                if (!wordTones) score.forEach {
                    addStyle(SpanStyle(textDecoration = androidx.compose.ui.text.style.TextDecoration.Underline), it.start, it.end)
                }
                score.getOrNull(selected)?.let { addStyle(SpanStyle(background = color.copy(alpha = .19f)), it.start, it.end) }
            }
        }
        val tapWord by rememberUpdatedState<(Int) -> Unit> { playWord(it) }
        Text(script, color = color, fontSize = 16.sp, lineHeight = 23.sp, onTextLayout = { layout = it },
            modifier = Modifier.pointerInput(player) {
                detectTapGestures { point ->
                    val result = layout ?: return@detectTapGestures
                    // The nearest caret on the trailing half of a glyph is *after* the glyph.
                    // Verify ink bounds too: a touch on empty line space must not play a sound.
                    val caret = result.getOffsetForPosition(point)
                    val pos = listOf(caret, caret - 1).firstOrNull {
                        it in body.indices && result.getBoundingBox(it).contains(point)
                    } ?: return@detectTapGestures
                    val tapped = score.indexOfFirst { pos >= it.start && pos < it.end }
                    if (tapped >= 0) tapWord(tapped)
                }
            })
        Column(Modifier.fillMaxWidth().background(color.copy(alpha = .047f), border)
            .border(1.dp, color.copy(alpha = .22f), border).padding(horizontal = 9.dp, vertical = 4.dp)) {
            Text("SOUNDWORD · " + soundWordCueTitle(cue.clip).uppercase(), color = color,
                fontSize = 10.sp, letterSpacing = 1.2.sp, fontWeight = FontWeight.SemiBold)
            SoundWordInk(cue.clip, if (playing) playhead else null, seek, color, Modifier.fillMaxWidth().height(46.dp)) { target ->
                if (!canPlay()) false else {
                    if (player.index >= 0 || player.preparing || player.failure != null) player.stop()
                    chosen = selected
                    seek = target.coerceIn(0f, .95f)
                    true
                }
            }
            Text(if (seek > .01f && !playing) "Start at ${(seek * 100).toInt()}% · silent until Play"
                else "Slide the sound strip to choose where this word starts",
                color = color, fontSize = 11.sp)

            Row(verticalAlignment = Alignment.CenterVertically) {
                IconButton(onClick = { browse(selected - 1) }, enabled = selected > 0) {
                    Icon(Icons.Filled.KeyboardArrowLeft, "Select previous word", tint = color.copy(alpha = if (selected > 0) 1f else .36f))
                }
                Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(token, color = color, fontSize = 14.sp, maxLines = 1,
                        overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                    Text("${selected + 1} of ${score.size}" + if (wordTones) " words" else " sounds",
                        color = color, fontSize = 10.sp)
                }
                IconButton(onClick = { browse(selected + 1) }, enabled = selected < score.lastIndex) {
                    Icon(Icons.Filled.KeyboardArrowRight, "Select next word", tint = color.copy(alpha = if (selected < score.lastIndex) 1f else .36f))
                }
            }
            TextButton(onClick = { playWord(selected, if (playing) 0f else seek) }, modifier = Modifier.fillMaxWidth()) {
                Text(if (playing) "Replay this word" else if (seek > .01f) "Play from this point" else "Play selected word", color = color)
            }
        }
        val retry = player.failure
        val playAllLabel = if (wordTones) "Play every word" else "Play word sounds"
        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier
            .clickable(role = Role.Button, onClickLabel = if (engaged) "Stop SoundWord" else retry?.retryLabel(wordTones) ?: playAllLabel) {
                if (engaged) player.stop()
                else if (player.failure == retry && !player.preparing && player.index < 0) {
                    present(retry?.exact ?: WordPlaybackRequest(0, true))
                }
            }.heightIn(min = 48.dp).padding(end = 6.dp)) {
            Icon(if (engaged) Icons.Filled.Stop else Icons.Filled.PlayArrow,
                contentDescription = null, tint = color, modifier = Modifier.size(18.dp))
            Spacer(Modifier.width(6.dp))
            Text(when {
                retry != null -> retry.reason + " · " + retry.retryLabel(wordTones)
                playing -> "Stop playback"
                player.preparing -> "Preparing audio · Tap to stop"
                else -> playAllLabel
            }, fontSize = 12.sp, fontWeight = FontWeight.SemiBold, color = color)
        }
    }
}

private fun soundWordCueTitle(clip: String) = when (clip.removePrefix("foley_")) {
    "sea" -> "Sea"
    "rain" -> "Rain"
    "wind" -> "Wind"
    "bird" -> "Birdsong"
    "heart" -> "Heartbeat"
    "bell" -> "Bell"
    "ember" -> "Fire crackle"
    "thunder" -> "Thunder"
    "steps" -> "Footsteps"
    "glass" -> "Glass chime"
    else -> "Soft tone"
}

@Composable
private fun SoundWordInk(clip: String, progress: Float?, seek: Float, ink: Color, modifier: Modifier, choose: ((Float) -> Boolean)?) {
    val envelope = SoundWordEnvelopes.byClip[clip] ?: return
    val brightness = SoundWordEnvelopes.brightness[clip]
    val setPoint by rememberUpdatedState(choose)
    val track = if (choose == null) Modifier else Modifier
        .semantics {
            contentDescription = "Choose start position for this word"
            progressBarRangeInfo = ProgressBarRangeInfo(seek, 0f..1f)
            stateDescription = if (seek > .01f) "${(seek * 100).toInt()} percent. Silent until play." else "Start of word."
            setProgress { position -> setPoint?.invoke(position) ?: false }
        }
        .pointerInput(clip) {
            awaitEachGesture {
                val down = awaitFirstDown(requireUnconsumed = false)
                val padding = 4.dp.toPx()
                val span = (size.width - 2 * padding).coerceAtLeast(1f)
                var tracking = false
                while (true) {
                    val change = awaitPointerEvent().changes.singleOrNull()?.takeIf { it.id == down.id } ?: break
                    if (change.isConsumed) break
                    val delta = change.position - down.position
                    val x = kotlin.math.abs(delta.x)
                    val y = kotlin.math.abs(delta.y)
                    if (!tracking && y >= viewConfiguration.touchSlop && x <= 1.2f * y) break
                    if (!tracking && x >= viewConfiguration.touchSlop && x > 1.2f * y) tracking = true
                    if (tracking || (!change.pressed && x < viewConfiguration.touchSlop && y < viewConfiguration.touchSlop)) {
                        if (setPoint?.invoke(((change.position.x - padding) / span).coerceIn(0f, 1f)) == true) change.consume()
                    }
                    if (!change.pressed) break
                }
            }
        }
    Canvas(modifier.then(track)) {
        val pad = 4.dp.toPx()
        if (size.width <= 2 * pad || size.height <= 0f) return@Canvas
        val baseline = size.height * .56f
        drawLine(ink.copy(alpha = .21f), Offset(pad, baseline), Offset(size.width - pad, baseline), 1.dp.toPx())
        val step = (size.width - 2 * pad) / envelope.size
        envelope.forEachIndexed { i, level ->
            val x = pad + (i + .5f) * step
            val amount = (i + .5f) / envelope.size
            val amplitude = size.height * (.08f + .31f * level)
            val lit = progress?.let { amount <= it } == true
            val energy = (brightness?.getOrNull(i) ?: 0f).coerceIn(0f, 1f)
            val shade = if (lit) androidx.compose.ui.graphics.lerp(Color(0xFFF0A56D), Color(0xFF89D4E4), energy)
                else ink.copy(alpha = if (progress == null) .64f else .33f)
            drawLine(shade, Offset(x, baseline - amplitude),
                Offset(x, baseline + amplitude * .62f), minOf(2.2.dp.toPx(), step * .58f), StrokeCap.Round)
        }
        if (progress != null) {
            val x = pad + (size.width - 2 * pad) * progress
            drawCircle(Color(0xFFFFD2A1), 2.35.dp.toPx(), Offset(x, baseline))
        } else if (seek > .01f) {
            val x = pad + (size.width - 2 * pad) * seek
            drawLine(ink.copy(alpha = .84f), Offset(x, size.height * .12f), Offset(x, size.height * .87f),
                strokeWidth = 1.4.dp.toPx(), cap = StrokeCap.Round)
        }
    }
}
