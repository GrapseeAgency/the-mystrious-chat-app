package app.pulse.android.mirror

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.Bitmap
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.MediaDataSource
import android.media.MediaPlayer
import android.os.Build
import android.os.SystemClock
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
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

private fun retainedAttachmentDeadline(requestedAt: Long, server: Long?, message: Long?): Long {
    val now = SystemClock.elapsedRealtime()
    val wall = listOfNotNull(server, message).minOrNull()
    val wallDeadline = wall?.let { now + (it - System.currentTimeMillis()).coerceIn(0L, 5_000L) }
    return minOf(requestedAt + 5_000L, wallDeadline ?: Long.MAX_VALUE)
}

private enum class RetainedVoicePrompt(val detail: String?, val action: String) {
    Paused(null, "Play voice message"),
    Finished("Playback finished.", "Replay voice message"),
    Interrupted("Playback stopped.", "Play voice message again"),
}

private class RetainedVoiceInterrupted : CancellationException("Playback interrupted")

@Composable
internal fun RetainedReplyAttachment(
    repository: PulseRepository, room: String, root: String, reply: PulseRepository.RetainedReply, close: () -> Unit,
) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val lifecycleState by lifecycle.currentStateFlow.collectAsState()
    val foreground = lifecycleState.isAtLeast(Lifecycle.State.RESUMED)
    val voice = reply.attachmentKind == "voice"
    val epoch = repository.attachmentSessionKey()
    var voicePrompt by remember(repository, room, root, reply, epoch) { mutableStateOf<RetainedVoicePrompt?>(null) }
    var content by remember(repository, room, root, reply, epoch, foreground) { mutableStateOf<String?>(null) }
    var contentUntil by remember(repository, room, root, reply, epoch, foreground) { mutableLongStateOf(0L) }
    var status by remember(repository, room, root, reply, epoch, foreground) { mutableStateOf("Checking attachment…") }
    var pending by remember(repository, room, root, reply, epoch, foreground) { mutableStateOf(true) }
    var pdf by remember(repository, room, root, reply, epoch, foreground) { mutableStateOf<PulseRepository.RetainedAttachment?>(null) }
    DisposableEffect(lifecycle, voice, repository, room, root, reply, epoch) {
        val observer = LifecycleEventObserver { _, event ->
            if (voice && Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && event == Lifecycle.Event.ON_PAUSE) {
                voicePrompt = RetainedVoicePrompt.Paused
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(repository, room, root, reply, epoch, foreground, voicePrompt) {
        fun current() = epoch != null && repository.attachmentSessionKey() == epoch &&
            lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && (!voice || voicePrompt == null)
        if (!foreground || !current()) return@LaunchedEffect
        pdf = null
        pending = true
        try {
            val data = withTimeout(15_000L) { repository.loadRetainedAttachment(room, root, reply) }
            suspend fun lease(): Long {
                check(current())
                val requestedAt = SystemClock.elapsedRealtime()
                val until = withTimeout(5_000L) { repository.renewRetainedAttachment(room, root, reply, data) }
                check(current())
                return retainedAttachmentDeadline(requestedAt, until, reply.expiresAtMs)
                    .also { check(it > SystemClock.elapsedRealtime()) }
            }
            if (data.mime == "application/pdf") {
                if (android.os.Build.VERSION.SDK_INT < android.os.Build.VERSION_CODES.P) {
                    pending = false
                    status = "Private PDF preview is unavailable on this Android version."
                    return@LaunchedEffect
                }
                if (current()) pdf = data
            } else if (voice) {
                if (android.os.Build.VERSION.SDK_INT < android.os.Build.VERSION_CODES.M) {
                    pending = false
                    status = "Private voice playback is unavailable on this Android version."
                    return@LaunchedEffect
                }
                val finished = playRetainedVoice(context, data.bytes, ::current, ::lease) { message ->
                    pending = false; status = message
                }
                if (finished && current()) voicePrompt = RetainedVoicePrompt.Finished
            } else {
                val text = data.bytes.decodeToString(throwOnInvalidSequence = true)
                while (current()) {
                    val end = lease()
                    pending = false
                    contentUntil = end
                    content = text.ifEmpty { "(Empty document)" }
                    delay((end - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
                    content = null
                }
            }
        } catch (_: TimeoutCancellationException) {
            pending = false; status = "Attachment access could not be confirmed."
        } catch (cancelled: CancellationException) {
            pending = false
            if (voice) {
                status = "Playback stopped."
                if (cancelled is RetainedVoiceInterrupted && current()) voicePrompt = RetainedVoicePrompt.Interrupted
            }
            throw cancelled
        } catch (_: Exception) {
            pending = false; status = "Attachment unavailable."
        } finally { content = null }
    }
    Column {
        val text = content
        val prompt = voicePrompt
        when {
            !foreground || epoch == null || repository.attachmentSessionKey() != epoch -> Text("Attachment hidden.")
            voice && prompt != null -> {
                prompt.detail?.let { Text(it) }
                TextButton(onClick = {
                    // A fresh explicit play goes through the original load and lease path.
                    if (voicePrompt == prompt && repository.attachmentSessionKey() == epoch &&
                        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) voicePrompt = null
                }) { Text(prompt.action) }
            }
            pdf != null && Build.VERSION.SDK_INT >= Build.VERSION_CODES.P ->
                pdf?.let { RetainedPdfPage(repository, room, root, reply, it) }
            text != null && SystemClock.elapsedRealtime() < contentUntil ->
                Text(text, Modifier.heightIn(max = 330.dp).verticalScroll(rememberScrollState()))
            pending -> CircularProgressIndicator()
            else -> Text(status)
        }
        TextButton(onClick = close) { Text("Back to replies") }
    }
}

@androidx.annotation.RequiresApi(android.os.Build.VERSION_CODES.M)
private suspend fun playRetainedVoice(
    context: Context, bytes: ByteArray, current: () -> Boolean, lease: suspend () -> Long, status: (String) -> Unit,
): Boolean {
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
        job.cancel(RetainedVoiceInterrupted())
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
            val end = lease()
            check(current() && SystemClock.elapsedRealtime() < end)
            player.start()
            status("Playing voice message…")
            try {
                while (current() && !complete && android.os.SystemClock.elapsedRealtime() < end) delay(60L)
            } finally {
                runCatching { if (player.isPlaying) player.pause() }
            }
        }
        return complete
    } finally {
        if (registered) runCatching { context.unregisterReceiver(receiver) }
        runCatching { player.release() }
        source.close()
        AudioOwnership.shared.release(token)
    }
}


@androidx.annotation.RequiresApi(Build.VERSION_CODES.P)
@Composable
private fun RetainedPdfPage(
    repository: PulseRepository, room: String, root: String, reply: PulseRepository.RetainedReply,
    document: PulseRepository.RetainedAttachment,
) {
    val context = LocalContext.current
    var page by remember(document) { mutableStateOf(0) }
    var pageCount by remember(document) { mutableStateOf(0) }
    var raster by remember(document, page) { mutableStateOf<Bitmap?>(null) }
    var rasterUntil by remember(document, page) { mutableLongStateOf(0L) }
    var unavailable by remember(document, page) { mutableStateOf(false) }
    LaunchedEffect(repository, room, root, reply, document, page) {
        val epoch = repository.attachmentSessionKey() ?: return@LaunchedEffect
        fun current() = repository.attachmentSessionKey() == epoch
        suspend fun renew(): Long {
            check(current())
            val requestedAt = SystemClock.elapsedRealtime()
            val expiry = withTimeout(5_000L) { repository.renewRetainedAttachment(room, root, reply, document) }
            check(current())
            return retainedAttachmentDeadline(requestedAt, expiry, reply.expiresAtMs)
                .also { check(it > SystemClock.elapsedRealtime()) }
        }
        try {
            renew()
            val rendered = withTimeout(8_000L) { renderRetainedPdf(context, document.bytes, page) }
            while (current()) {
                val end = renew()
                pageCount = rendered.pages
                rasterUntil = end
                raster = rendered.image
                delay((end - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
                raster = null
            }
        } catch (_: TimeoutCancellationException) {
            unavailable = true
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            unavailable = true
        } finally {
            raster = null
        }
    }
    Column {
        val bitmap = raster?.takeIf { SystemClock.elapsedRealtime() < rasterUntil }
        when {
            unavailable -> Text("PDF preview unavailable or access could not be confirmed.")
            bitmap == null -> CircularProgressIndicator()
            else -> androidx.compose.foundation.Image(
                bitmap = bitmap.asImageBitmap(), contentDescription = "PDF page ${page + 1} of $pageCount",
                modifier = Modifier.heightIn(max = 330.dp),
            )
        }
        if (pageCount > 0 && !unavailable) {
            androidx.compose.foundation.layout.Row {
                TextButton(enabled = raster != null && page > 0, onClick = { page-- }) { Text("Previous") }
                TextButton(enabled = raster != null && page + 1 < pageCount, onClick = { page++ }) { Text("Next") }
            }
        }
    }
}
