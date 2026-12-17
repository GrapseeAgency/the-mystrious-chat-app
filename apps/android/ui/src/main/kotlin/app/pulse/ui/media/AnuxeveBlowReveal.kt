package app.pulse.ui.media

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioRecord
import android.media.MediaRecorder
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.core.audio.AudioOwnership
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.job
import kotlinx.coroutines.withContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlin.math.sqrt

/** UI-only DSP: samples live in one reused buffer, with no file or network path. */
private val magicBlowRecorder = Mutex()
private enum class BlowResult { Detected, Quiet, InputChanged, Unavailable }

@Composable
internal fun AnuxeveBlowReveal(messageId: String, content: String, color: Color, reveal: () -> Unit,
                               reportProgress: ((Float?) -> Unit)? = null,
                               readerAllowsInput: (() -> Boolean)? = null) {
    val app = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val window = LocalWindowInfo.current
    val focused = window.isWindowFocused
    val latestReveal by rememberUpdatedState(reveal)
    val report by rememberUpdatedState(reportProgress)
    val readerAllows by rememberUpdatedState(readerAllowsInput)
    fun readerCurrent() = readerAllows?.invoke() != false
    // The nonblocking stream read is necessary for prompt foreground teardown.
    if (android.os.Build.VERSION.SDK_INT < 23 || !app.packageManager.hasSystemFeature(PackageManager.FEATURE_MICROPHONE)) return
    var armed by remember(messageId, content) { mutableStateOf(false) }
    var feedback by remember(messageId, content) { mutableStateOf<String?>(null) }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        // The OS result grants access, not an enduring intent to listen.
        // Never auto-arm a recycled row or a resumed activity.
        if (!readerCurrent()) return@rememberLauncherForActivityResult
        feedback = if (granted) "Microphone allowed. Tap again to listen briefly."
        else "Microphone unavailable. You can still tap to reveal."
    }
    DisposableEffect(lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_DESTROY) armed = false
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(focused) { if (!focused) armed = false }
    LaunchedEffect(armed, lifecycle, messageId, content) {
        if (!armed) return@LaunchedEffect
        if (!readerCurrent() || !window.isWindowFocused || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
            armed = false
            return@LaunchedEffect
        }
        val audioTicket = java.util.UUID.randomUUID().toString()
        val activeJob = currentCoroutineContext().job
        val displace: () -> Unit = { report?.invoke(null); armed = false; activeJob.cancel() }
        MagicInputLease.take(displace)
        try {
            lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
                if (!readerCurrent() || !armed || !window.isWindowFocused || !MagicInputLease.owns(displace)) return@repeatOnLifecycle
                val manager = app.getSystemService(Context.AUDIO_SERVICE) as AudioManager
                if (manager.mode != AudioManager.MODE_NORMAL ||
                    (android.os.Build.VERSION.SDK_INT >= 24 && manager.activeRecordingConfigurations.isNotEmpty())) {
                    feedback = "Microphone busy. You can still tap to reveal."
                    armed = false
                    return@repeatOnLifecycle
                }
                val ownership = AudioOwnership.shared
                // Passive detection never preempts another audio operation in the app.
                if (!ownership.acquire(audioTicket)) {
                    feedback = "Microphone busy. You can still tap to reveal."
                    armed = false
                    return@repeatOnLifecycle
                }
                val result = try {
                    report?.invoke(0f)
                    magicBlowRecorder.withLock {
                        val guardRecorder: (suspend () -> Boolean)? = if (readerAllows == null) null else ({
                            withContext(Dispatchers.Main.immediate) {
                                readerCurrent() && armed && MagicInputLease.owns(displace)
                            }
                        })
                        listenForBlow(app, manager, guardRecorder) { amount ->
                            withContext(Dispatchers.Main.immediate) {
                                if (readerCurrent() && armed && window.isWindowFocused && MagicInputLease.owns(displace) && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                                    report?.invoke(amount)
                                }
                            }
                        }
                    }
                } finally {
                    ownership.release(audioTicket)
                }
                if (!readerCurrent() || !armed || !window.isWindowFocused || !MagicInputLease.owns(displace) || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                    return@repeatOnLifecycle
                }
                armed = false
                when (result) {
                    BlowResult.Detected -> { report?.invoke(1f); latestReveal() }
                    BlowResult.Quiet -> feedback = "No clear blow detected. Try again or tap to reveal."
                    BlowResult.InputChanged -> feedback = "Microphone changed. Tap again to listen or tap to reveal."
                    BlowResult.Unavailable -> feedback = "Microphone unavailable. You can still tap to reveal."
                }
            }
        } finally {
            if (MagicInputLease.owns(displace)) report?.invoke(null)
            MagicInputLease.release(displace)
        }
    }
    Text(if (armed) "Blow now · Cancel" else "Enable blow reveal", color = color, fontSize = 12.sp,
        modifier = Modifier.clickable(enabled = focused && readerCurrent(), role = Role.Button) {
            if (!readerCurrent()) return@clickable
            feedback = null
            if (armed) armed = false
            else if (lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                if (ContextCompat.checkSelfPermission(app, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                    armed = true
                } else permission.launch(Manifest.permission.RECORD_AUDIO)
            }
        }.padding(vertical = 16.dp))
    feedback?.let { Text(it, color = color, fontSize = 11.sp) }
}

private suspend fun listenForBlow(context: Context, audio: AudioManager, readerAllowed: (suspend () -> Boolean)?,
                                  pulse: suspend (Float) -> Unit): BlowResult = withContext(Dispatchers.IO) {
    if (android.os.Build.VERSION.SDK_INT < 23 || readerAllowed?.invoke() == false) return@withContext BlowResult.Unavailable
    val rate = 16_000
    val minSize = AudioRecord.getMinBufferSize(rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
    if (minSize <= 0 || ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
        return@withContext BlowResult.Unavailable
    }
    var recorder: AudioRecord? = null
    try {
        val active = AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, rate, AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT, maxOf(minSize, 3_200))
        recorder = active
        if (active.state != AudioRecord.STATE_INITIALIZED || readerAllowed?.invoke() == false)
            return@withContext BlowResult.Unavailable
        active.startRecording()
        if (active.recordingState != AudioRecord.RECORDSTATE_RECORDING) return@withContext BlowResult.Unavailable
        val samples = ShortArray(320)
        val began = android.os.SystemClock.elapsedRealtime()
        var inputDevice: Int? = null
        var nextInputCheck = began
        fun sameInput(): Boolean = inputDevice != null && active.routedDevice?.id == inputDevice &&
            audio.mode == AudioManager.MODE_NORMAL && !audio.isMicrophoneMute &&
            active.recordingState == AudioRecord.RECORDSTATE_RECORDING &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        var floor = 0.012
        var sustained = 0
        var nextPulse = began
        while (android.os.SystemClock.elapsedRealtime() - began < 7_000) {
            currentCoroutineContext().ensureActive()
            val now = android.os.SystemClock.elapsedRealtime()
            if (now >= nextInputCheck) {
                if (readerAllowed?.invoke() == false) return@withContext BlowResult.Unavailable
                nextInputCheck = now + 75
                if (inputDevice == null) {
                    inputDevice = active.routedDevice?.id
                    if (inputDevice == null) {
                        if (now - began >= 350) return@withContext BlowResult.Unavailable
                        nextInputCheck = now
                        delay(8)
                        continue
                    }
                }
                if (!sameInput()) return@withContext BlowResult.InputChanged
            }
            val count = active.read(samples, 0, samples.size, AudioRecord.READ_NON_BLOCKING)
            if (count < 0) return@withContext BlowResult.Unavailable
            if (count <= 1) { delay(8); continue }
            var squares = 0.0
            var crossings = 0
            for (i in 0 until count) {
                val sample = samples[i] / 32768.0
                squares += sample * sample
                if (i > 0 && (samples[i] < 0) != (samples[i - 1] < 0)) crossings++
            }
            val rms = sqrt(squares / count)
            val noiseRate = crossings.toDouble() / count
            val settled = android.os.SystemClock.elapsedRealtime() - began >= 350
            if (!settled) {
                floor = (floor * 0.82 + rms * 0.18).coerceIn(0.006, 0.08)
            } else {
                sustained = if (rms > maxOf(0.055, floor * 2.8) && noiseRate > 0.16) sustained + count else 0
                if (sustained >= rate / 10) {
                    return@withContext if (sameInput()) BlowResult.Detected else BlowResult.InputChanged
                }
                // No samples or absolute audio levels cross this boundary.
                if (now >= nextPulse) {
                    nextPulse = now + 48
                    pulse((sustained.toFloat() / (rate / 10)).coerceIn(0f, .96f))
                }
            }
        }
        BlowResult.Quiet
    } catch (canceled: CancellationException) {
        throw canceled
    } catch (_: Exception) {
        BlowResult.Unavailable
    } finally {
        recorder?.let { runCatching { it.stop() }; it.release() }
    }
}
