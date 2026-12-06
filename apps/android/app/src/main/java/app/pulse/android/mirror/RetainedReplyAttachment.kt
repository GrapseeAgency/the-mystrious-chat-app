package app.pulse.android.mirror

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.MediaDataSource
import android.media.MediaPlayer
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import app.pulse.core.audio.AudioOwnership
import app.pulse.domain.repository.PulseRepository
import java.util.UUID
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.withTimeout

@Composable
internal fun RetainedReplyAttachment(
    repository: PulseRepository, room: String, root: String, reply: PulseRepository.RetainedReply, close: () -> Unit,
) {
    val context = LocalContext.current
    var content by remember { mutableStateOf<String?>(null) }
    var status by remember { mutableStateOf("Checking attachment…") }
    var pending by remember { mutableStateOf(true) }
    LaunchedEffect(repository, room, root, reply) {
        val voice = reply.attachmentKind == "voice"
        val epoch = repository.attachmentSessionKey() ?: return@LaunchedEffect
        fun current() = repository.attachmentSessionKey() == epoch
        try {
            val data = withTimeout(15_000L) { repository.loadRetainedAttachment(room, root, reply) }
            suspend fun lease(): Long {
                check(current())
                val until = withTimeout(5_000L) { repository.renewRetainedAttachment(room, root, reply, data) }
                check(current())
                return minOf(5_000L, (until ?: Long.MAX_VALUE) - System.currentTimeMillis()).also { check(it > 0) }
            }
            if (voice) {
                if (android.os.Build.VERSION.SDK_INT < android.os.Build.VERSION_CODES.M) {
                    pending = false
                    status = "Private voice playback is unavailable on this Android version."
                    return@LaunchedEffect
                }
                playRetainedVoice(context, data.bytes, ::current, ::lease) { message ->
                    pending = false; status = message
                }
            } else {
                val text = data.bytes.decodeToString(throwOnInvalidSequence = true)
                while (current()) {
                    val wait = lease()
                    pending = false
                    content = text.ifEmpty { "(Empty document)" }
                    delay(wait)
                    content = null
                }
            }
        } catch (_: TimeoutCancellationException) {
            pending = false; status = "Attachment access could not be confirmed."
        } catch (cancelled: CancellationException) {
            pending = false
            if (voice) status = "Playback stopped."
            throw cancelled
        } catch (_: Exception) {
            pending = false; status = "Attachment unavailable. This view supports plain text, CSV, and voice."
        } finally { content = null }
    }
    Column {
        val text = content
        when {
            text != null -> Text(text, Modifier.heightIn(max = 330.dp).verticalScroll(rememberScrollState()))
            pending -> CircularProgressIndicator()
            else -> Text(status)
        }
        TextButton(onClick = close) { Text("Back to replies") }
    }
}

@androidx.annotation.RequiresApi(android.os.Build.VERSION_CODES.M)
private suspend fun playRetainedVoice(
    context: Context, bytes: ByteArray, current: () -> Boolean, lease: suspend () -> Long, status: (String) -> Unit,
) {
    val token = UUID.randomUUID().toString()
    val job = checkNotNull(currentCoroutineContext()[Job])
    val player = MediaPlayer()
    var registered = false
    val source = object : MediaDataSource() {
        override fun readAt(position: Long, buffer: ByteArray, offset: Int, size: Int): Int {
            if (position < 0 || position >= bytes.size) return -1
            val start = position.toInt()
            val count = minOf(size, bytes.size - start)
            bytes.copyInto(buffer, offset, start, start + count)
            return count
        }
        override fun getSize(): Long = bytes.size.toLong()
        override fun close() = Unit
    }
    fun interrupt() {
        job.cancel(CancellationException("Audio output changed"))
    }
    val receiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) { interrupt() }
    }
    try {
        check(AudioOwnership.shared.acquirePlayback(token, ::interrupt))
        ContextCompat.registerReceiver(context, receiver, IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),
            ContextCompat.RECEIVER_NOT_EXPORTED)
        registered = true
        player.setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
            .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
        player.setDataSource(source)
        withTimeout(6_000L) {
            kotlinx.coroutines.suspendCancellableCoroutine<Unit> { continuation ->
                player.setOnPreparedListener { if (continuation.isActive) continuation.resume(Unit) }
                player.setOnErrorListener { _, _, _ ->
                    if (continuation.isActive) continuation.resumeWithException(IllegalStateException("Voice message unavailable."))
                    true
                }
                player.prepareAsync()
            }
        }
        check(player.duration in 1..600_000)
        var complete = false
        player.setOnCompletionListener { complete = true }
        player.setOnErrorListener { _, _, _ -> interrupt(); true }
        while (current() && !complete) {
            val wait = lease()
            check(current())
            player.start()
            status("Playing voice message…")
            val end = android.os.SystemClock.elapsedRealtime() + wait
            try {
                while (current() && !complete && android.os.SystemClock.elapsedRealtime() < end) delay(60L)
            } finally {
                runCatching { if (player.isPlaying) player.pause() }
            }
        }
        if (complete) status("Playback finished.")
    } finally {
        if (registered) runCatching { context.unregisterReceiver(receiver) }
        runCatching { player.release() }
        source.close()
        AudioOwnership.shared.release(token)
    }
}
