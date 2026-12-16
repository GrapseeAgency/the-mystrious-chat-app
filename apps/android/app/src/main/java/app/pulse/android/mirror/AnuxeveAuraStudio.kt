package app.pulse.android.mirror

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Build
import android.os.SystemClock
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.core.audio.AudioOwnership
import kotlinx.coroutines.*
import java.util.UUID
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicLong
import kotlin.math.sqrt

/** A private instrument, not a voice intro, message reaction, or audio upload. */
@Composable
internal fun AnuxeveAuraStudio(reviewKey: Any, idle: Boolean, owns: () -> Boolean, confirm: suspend () -> Boolean) {
    val context = LocalContext.current
    val life = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val current by rememberUpdatedState(owns)
    val review by rememberUpdatedState(confirm)
    var job by remember(reviewKey) { mutableStateOf<Job?>(null) }
    var attempt by remember(reviewKey) { mutableStateOf<AtomicBoolean?>(null) }
    var allowed by remember(reviewKey) { mutableStateOf(false) }
    var listening by remember(reviewKey) { mutableStateOf(false) }
    var reading by remember(reviewKey) { mutableFloatStateOf(0f) }
    var notice by remember(reviewKey) { mutableStateOf<String?>(null) }

    fun canStart() = idle && life.currentState.isAtLeast(Lifecycle.State.RESUMED) && current()
    fun stop(exact: AtomicBoolean? = attempt) {
        exact?.set(false)
        if (exact !== attempt) return
        job?.cancel(); job = null; attempt = null; listening = false; reading = 0f
    }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) {
        if (canStart()) {
            allowed = it
            notice = if (it) "Microphone enabled. Try the preview when you’re ready." else "Microphone access wasn’t granted."
        }
    }
    fun permitted() = ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED

    fun start(): AtomicBoolean? {
        if (!canStart() || attempt != null || !permitted()) return null
        notice = null
        val id = AtomicBoolean(true)
        val until = AtomicLong(0)
        attempt = id
        job = scope.launch {
            try {
                val ok = withTimeoutOrNull(1_500) { review() } == true
                if (!ok || !id.get() || !canStart()) {
                    if (id.get() && current()) notice = "Couldn’t confirm access to this preview."
                    return@launch
                }
                until.set(SystemClock.elapsedRealtime() + 1_600)
                coroutineScope {
                    val renewal = launch {
                        while (id.get() && canStart()) {
                            delay(750)
                            if (!id.get() || !canStart()) break
                            val before = until.get()
                            val renewed = withTimeoutOrNull(750) { review() } == true
                            val now = SystemClock.elapsedRealtime()
                            if (!renewed || before <= now) {
                                id.set(false)
                                if (current()) notice = "Preview stopped because access changed."
                                break
                            }
                            until.set(now + 1_600)
                        }
                    }
                    try {
                        readAuraLevel(context, until, id, owns = {
                            life.currentState.isAtLeast(Lifecycle.State.RESUMED) && current() && permitted()
                        }, onStarted = {
                            if (attempt === id && id.get() && canStart()) listening = true
                        }, onLevel = { scalar ->
                            if (attempt === id && id.get() && canStart()) {
                                reading = reading * .68f + scalar * .32f
                            }
                        })
                    } finally { renewal.cancel() }
                }
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) {
                if (attempt === id && current()) notice = "Microphone unavailable. Finish any other audio session first."
            } finally {
                id.set(false)
                if (attempt === id) { attempt = null; job = null; listening = false; reading = 0f }
            }
        }
        return id
    }

    val begin by rememberUpdatedState<() -> AtomicBoolean?> { start() }
    val end by rememberUpdatedState<(AtomicBoolean) -> Unit> { stop(it) }
    DisposableEffect(reviewKey, life) {
        allowed = permitted()
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) stop()
            if (event == Lifecycle.Event.ON_RESUME) allowed = permitted()
        }
        life.addObserver(observer)
        onDispose { life.removeObserver(observer); stop() }
    }
    LaunchedEffect(idle) { if (!idle) stop() }
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("Voice-reactive aura studio", style = MaterialTheme.typography.titleSmall)
        Text("Only you see this practice ring. It responds to microphone level for up to four seconds. No audio is saved or sent.",
            style = MaterialTheme.typography.bodySmall)
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            val still = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
            Canvas(Modifier.size(64.dp)) {
                val tint = Color(0xFFD1DCFF)
                val measure = reading.coerceIn(0f, 1f)
                val radius = size.minDimension * .27f
                drawCircle(tint.copy(alpha = .30f), radius, style = Stroke(1.3.dp.toPx()))
                if (listening) {
                    val wave = if (still) radius else radius + size.minDimension * .14f * measure
                    drawCircle(tint.copy(alpha = .26f + measure * .58f), wave, style = Stroke(1.7.dp.toPx()))
                    if (!still) drawCircle(tint.copy(alpha = .12f * measure), wave + 3.dp.toPx(),
                        center = center + Offset(0f, 1.dp.toPx()), style = Stroke(4.dp.toPx()))
                }
            }
            Column {
                Text(if (listening) "Microphone active" else if (attempt != null) "Checking access…" else "Microphone off",
                    style = MaterialTheme.typography.bodySmall)
                if (allowed) {
                    Text("Hold to listen", modifier = Modifier.heightIn(min = 48.dp).pointerInput(reviewKey) {
                        detectTapGestures(onPress = {
                            val exact = begin()
                            try { tryAwaitRelease() } finally { if (exact != null) end(exact) }
                        })
                    }.padding(vertical = 12.dp))
                }
            }
        }
        TextButton(enabled = idle, onClick = {
            if (attempt != null) stop()
            else if (canStart()) {
                if (!permitted()) {
                    allowed = false
                    permission.launch(Manifest.permission.RECORD_AUDIO)
                } else if (!allowed) {
                    allowed = true
                    notice = "Microphone enabled. Try the preview when you’re ready."
                } else start()
            }
        }) { Text(if (attempt != null) "Stop microphone" else if (allowed) "Start brief preview" else "Enable microphone for preview") }
        notice?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
    }
}

@SuppressLint("MissingPermission")
private suspend fun readAuraLevel(
    context: Context, until: AtomicLong, active: AtomicBoolean, owns: () -> Boolean,
    onStarted: () -> Unit, onLevel: (Float) -> Unit,
) = withContext(Dispatchers.IO) {
    val audio = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: error("Audio unavailable")
    val token = UUID.randomUUID().toString()
    check(active.get() && owns() && audio.mode == AudioManager.MODE_NORMAL && !audio.isMusicActive &&
        AudioOwnership.shared.acquire(token))
    val rate = 16_000
    val samples = ShortArray(576)
    var recorder: AudioRecord? = null
    try {
        val minimum = AudioRecord.getMinBufferSize(rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
        check(minimum > 0)
        val input = AudioRecord(MediaRecorder.AudioSource.MIC, rate, AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT, maxOf(minimum, 4096))
        recorder = input
        fun eligible() = active.get() && owns() && audio.mode == AudioManager.MODE_NORMAL &&
            SystemClock.elapsedRealtime() < until.get()
        if (!eligible()) return@withContext
        check(input.state == AudioRecord.STATE_INITIALIZED)
        input.startRecording()
        check(input.recordingState == AudioRecord.RECORDSTATE_RECORDING)
        val limit = SystemClock.elapsedRealtime() + 4_000
        withContext(Dispatchers.Main.immediate) { if (eligible()) onStarted() }
        while (eligible() && SystemClock.elapsedRealtime() < limit) {
            currentCoroutineContext().ensureActive()
            val count = if (Build.VERSION.SDK_INT >= 23)
                input.read(samples, 0, samples.size, AudioRecord.READ_NON_BLOCKING)
            else input.read(samples, 0, samples.size)
            check(count >= 0)
            if (count > 0) {
                var sum = 0.0
                for (index in 0 until count) {
                    val value = samples[index] / 32768.0
                    sum += value * value
                }
                samples.fill(0)
                val level = ((sqrt(sum / count) - .009) * 12).toFloat().coerceIn(0f, 1f)
                withContext(Dispatchers.Main.immediate) { if (eligible()) onLevel(level) }
            }
            delay(27)
        }
    } finally {
        samples.fill(0)
        recorder?.let { runCatching { it.stop() }; it.release() }
        AudioOwnership.shared.release(token)
    }
}
