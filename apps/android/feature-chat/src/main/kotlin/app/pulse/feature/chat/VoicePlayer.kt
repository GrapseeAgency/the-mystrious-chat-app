package app.pulse.feature.chat

import app.pulse.core.audio.AudioOwnership
import java.util.UUID
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.asSharedFlow
import android.media.AudioAttributes
import android.media.AudioManager
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import androidx.core.content.ContextCompat
import app.pulse.domain.repository.ChatDocumentCopy
import android.media.MediaPlayer
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import android.media.AudioFormat
import android.os.Build
import android.os.SystemClock
import java.nio.ByteOrder
import kotlin.math.sqrt
import app.pulse.domain.model.Message
import app.pulse.domain.repository.PulsePrefsStore
import app.pulse.domain.repository.PulseRepository
import dagger.hilt.android.qualifiers.ApplicationContext
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * The ONE active voice player for the whole app (Wave 2 spec: "Only ONE
 * active player globally"). A process-wide singleton so the room timeline AND
 * thread bubbles share the same state keyed by messageId - starting playback
 * on another row stops the previous one. MediaPlayer only (no media3),
 * playback rate guarded to API 23+ (`setPlaybackParams`), speed persisted via
 * the prefs store (spec §1 row 12 `voiceRate`).
 *
 * Download-first: `message.audioPath` is a wire path - the file is fetched to
 * a private copy through the original room before the player receives it.
 */
@Singleton
class VoicePlayer @Inject constructor(
    @ApplicationContext private val context: android.content.Context,
    private val repo: PulseRepository,
    private val prefs: PulsePrefsStore,
) {
    /** Playback snapshot for the active row (null = nothing loaded). */
    data class Playback(
        val messageId: String,
        val playing: Boolean,
        /** True while the source file is downloading/preparing. */
        val loading: Boolean,
        val positionMs: Long,
        val durationMs: Long,
        val waveform: List<Float>? = null,
    )

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private var player: MediaPlayer? = null
    private var ticker: Job? = null
    private var loading: Job? = null
    private var envelope: Job? = null
    private var generation = 0L
    class Source internal constructor(
        internal val message: Message, internal val api: PulseRepository?, internal val epoch: String?,
    ) {
        fun available(): Boolean = epoch != null && api?.attachmentSessionKey() == epoch &&
            !message.isDeleted && !message.viewOnce &&
            (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
    }
    private var source: Source? = null
    private var foreground: (() -> Boolean)? = null
    private var mediaCopy: ChatDocumentCopy? = null
    private var watch: Job? = null
    private var proofWatch: Job? = null
    private var permittedUntil = 0L
    private var authorityWatch: Job? = null
    private var reviewedRowLive = false
    private val audioManager = context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    private var focusListener: AudioManager.OnAudioFocusChangeListener? = null
    private var receiverActive = false
    private val routeLoss = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (intent.action == AudioManager.ACTION_AUDIO_BECOMING_NOISY) release()
        }
    }

    fun bind(message: Message): Source {
        val bound = repo.boundChatAudio()
        return Source(message, bound, bound?.attachmentSessionKey())
    }

    private fun presentationCurrent() = source?.available() == true && foreground?.invoke() == true
    private fun authorized() = presentationCurrent() && reviewedRowLive

    private fun observeVoiceAuthority(target: Source): kotlinx.coroutines.flow.Flow<Boolean> {
        val api = target.api ?: return flowOf(false)
        val reviewed = target.message
        val room = reviewed.conversationId
        val row = api.observeMessage(room, reviewed.id)
        val rootId = reviewed.threadRootId
        val thread = if (rootId == null) flowOf(true) else combine(
            api.observeMessage(room, rootId), api.observeThreadAccessDenied(rootId)
        ) { root, denied -> !denied && app.pulse.domain.sync.threadRootAvailable(root, room, rootId) }
        val roomAccess = flow {
            // A push can open a valid room before the first local inbox
            // snapshot; a confirmed room disappearing is different.
            var previouslyPresent = false
            api.observeConversations().collect { rows ->
                val present = rows.any { it.id == room }
                if (present) previouslyPresent = true
                emit(present || !previouslyPresent)
            }
        }.distinctUntilChanged()
        return combine(row, thread, roomAccess) { current, threadAllowed, roomAllowed ->
            target.available() && threadAllowed && roomAllowed && current != null &&
                current.id == reviewed.id && current.conversationId == room && current.threadRootId == reviewed.threadRootId &&
                current.kind == Message.Kind.VOICE && current.audioPath == reviewed.audioPath &&
                current.expiresAtEpochMs == reviewed.expiresAtEpochMs && !current.isDeleted && !current.viewOnce &&
                current.expiresAtEpochMs?.let { it > System.currentTimeMillis() } != false
        }.distinctUntilChanged()
    }
    private val audioToken = UUID.randomUUID().toString()
    private val _notices = MutableSharedFlow<String>(extraBufferCapacity = 4)
    val notices = _notices.asSharedFlow()

    private val _playback = MutableStateFlow<Playback?>(null)
    val playback: StateFlow<Playback?> = _playback.asStateFlow()

    /** Persisted speed - 1x/1.5x/2x chip reads this; applied live via [cycleRate]. */
    val rate: StateFlow<Float> = prefs.voiceRate
        .stateIn(scope, SharingStarted.WhileSubscribed(5_000), 1f)

    /** Play/pause for a voice row - switching targets releases the previous player. */
    fun toggle(presentation: Source, visible: () -> Boolean) {
        if (!presentation.available() || !visible()) { if (source === presentation) release(); return }
        val message = presentation.message
        val current = _playback.value
        if (source === presentation && current?.loading == true) { release(); return }
        if (source === presentation && current != null && player != null) {
            val mp = player ?: return
            if (current.playing) {
                if (runCatching { mp.pause() }.isFailure) { failPlayback(); return }
                ticker?.cancel()
                _playback.value = current.copy(playing = false)
                proofWatch?.cancel(); proofWatch = null
                giveUpAudio()
            } else {
                val fetched = mediaCopy ?: return
                val ticket = generation
                _playback.value = current.copy(loading = true)
                loading = scope.launch {
                    try {
                        if (!reviewAgain(presentation, fetched, ticket)) {
                            if (ticket == generation) loseServerAccess()
                            return@launch
                        }
                        if (!claimAudio()) { if (ticket == generation) _playback.value = current; return@launch }
                        if (runCatching {
                            if (current.durationMs in 1..current.positionMs) mp.seekTo(0)
                            applyRate(rate.value)
                            mp.start()
                        }.isFailure) { failPlayback(); return@launch }
                        _playback.value = current.copy(playing = true)
                        startTicker()
                        startProofWatch(presentation, fetched, ticket)
                    } catch (cancelled: kotlinx.coroutines.CancellationException) {
                        throw cancelled
                    } catch (_: Exception) {
                        if (ticket == generation) loseServerAccess()
                    }
                }
            }
            return
        }
        val api = presentation.api ?: return
        if (message.audioPath.isNullOrBlank()) return
        release()
        source = presentation
        foreground = visible
        val ticket = generation
        _playback.value = Playback(message.id, false, true, 0, message.durationMs ?: 0)
        watch = scope.launch {
            while (ticket == generation && isActive) {
                delay(150)
                if (!presentationCurrent()) { release(); break }
                if (_playback.value?.playing == true && SystemClock.elapsedRealtime() >= permittedUntil) {
                    loseServerAccess(); break
                }
            }
        }
        val initialAuthority = MutableStateFlow<Boolean?>(null)
        authorityWatch = scope.launch {
            try {
                observeVoiceAuthority(presentation).collect { allowed ->
                    if (ticket != generation || !isActive) return@collect
                    val initial = initialAuthority.value == null
                    reviewedRowLive = allowed
                    initialAuthority.value = allowed
                    if (!allowed) {
                        release()
                        if (initial) _notices.tryEmit("This voice note is no longer available.")
                    }
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                if (ticket == generation) release()
            }
        }
        loading = scope.launch {
            var copy: ChatDocumentCopy? = null
            try {
                val allowed = initialAuthority.filterNotNull().first()
                if (!allowed || ticket != generation || !authorized()) return@launch
                val fetched = api.openChatAudio(message).getOrThrow()
                copy = fetched
                if (!isActive || ticket != generation || !authorized()) return@launch
                permittedUntil = proofDeadline(fetched.reviewedAtElapsedMs, fetched.expiresAtEpochMs, message)
                if (SystemClock.elapsedRealtime() >= permittedUntil) { loseServerAccess(); return@launch }
                mediaCopy = fetched
                copy = null
                prepareAndPlay(message.id, fetched.path, ticket)
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) { if (ticket == generation && authorized()) failPlayback() }
            finally { copy?.discard() }
        }
    }

    private fun proofDeadline(requestedAt: Long, server: Long?, message: Message): Long {
        val now = SystemClock.elapsedRealtime()
        val expiry = listOfNotNull(server, message.expiresAtEpochMs).minOrNull()
        val explicitEnd = expiry?.let { now + (it - System.currentTimeMillis()).coerceIn(0L, 8_000L) }
        return minOf(requestedAt + 8_000L, explicitEnd ?: Long.MAX_VALUE)
    }

    private suspend fun reviewAgain(presentation: Source, copy: ChatDocumentCopy, ticket: Long): Boolean {
        val api = presentation.api ?: return false
        if (ticket != generation || !authorized() || mediaCopy !== copy) return false
        val requestedAt = SystemClock.elapsedRealtime()
        if (_playback.value?.playing == true && requestedAt >= permittedUntil) return false
        val proof = api.renewChatAudio(presentation.message, copy)
        if (ticket != generation || !authorized() || mediaCopy !== copy || !currentCoroutineContext().isActive ||
            proof.isFailure || (_playback.value?.playing == true && SystemClock.elapsedRealtime() >= permittedUntil)) return false
        val end = proofDeadline(requestedAt, proof.getOrNull(), presentation.message)
        if (end <= SystemClock.elapsedRealtime()) return false
        permittedUntil = end
        return true
    }

    private fun startProofWatch(presentation: Source, copy: ChatDocumentCopy, ticket: Long) {
        proofWatch?.cancel()
        proofWatch = scope.launch {
            try {
                while (ticket == generation && _playback.value?.playing == true) {
                    delay((permittedUntil - SystemClock.elapsedRealtime() - 3_500L).coerceIn(1_000L, 4_500L))
                    if (ticket != generation || _playback.value?.playing != true) return@launch
                    if (!reviewAgain(presentation, copy, ticket)) {
                        if (ticket == generation) loseServerAccess()
                        return@launch
                    }
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                if (ticket == generation) loseServerAccess()
            }
        }
    }

    private fun loseServerAccess() {
        release()
        _notices.tryEmit("Voice note access could not be confirmed.")
    }

    private fun claimAudio(): Boolean {
        if (!authorized() || SystemClock.elapsedRealtime() >= permittedUntil) return false
        val ticket = generation
        if (!AudioOwnership.shared.acquirePlayback(audioToken) { scope.launch { if (ticket == generation) release() } }) {
            _notices.tryEmit("Leave your live room/call or stop recording before playing a voice note.")
            return false
        }
        val listener = object : AudioManager.OnAudioFocusChangeListener {
            override fun onAudioFocusChange(change: Int) {
                val reported = this
                if (change < 0) scope.launch { if (ticket == generation && focusListener === reported) release() }
            }
        }
        focusListener = listener
        @Suppress("DEPRECATION")
        val granted = audioManager.requestAudioFocus(listener, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT)
        if (granted != AudioManager.AUDIOFOCUS_REQUEST_GRANTED) { giveUpAudio(); return false }

        if (!receiverActive) {
            try {
                ContextCompat.registerReceiver(context, routeLoss, IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY), ContextCompat.RECEIVER_NOT_EXPORTED)
                receiverActive = true
            } catch (_: Exception) { giveUpAudio(); return false }
        }
        return true
    }

    private fun giveUpAudio() {
        val listener = focusListener
        focusListener = null
        if (listener != null) {
            @Suppress("DEPRECATION")
            runCatching { audioManager.abandonAudioFocus(listener) }
        }
        AudioOwnership.shared.release(audioToken)
    }

    /** MediaPlayer stays on its owning looper; preparation never blocks the UI. */
    private fun prepareAndPlay(messageId: String, localPath: String, ticket: Long) {
        if (ticket != generation) return
        if (!claimAudio()) { release(); return }
        val mp = try { MediaPlayer() } catch (_: Exception) { failPlayback(); return }
        player = mp // failure/exit can release even a half-prepared player
        fun current() = generation == ticket && player === mp
        try {
            mp.setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
            mp.setOnPreparedListener {
                if (current()) {
                    if (!authorized() || SystemClock.elapsedRealtime() >= permittedUntil) {
                        loseServerAccess(); return@setOnPreparedListener
                    }
                    val duration = runCatching { mp.duration }.getOrDefault(0)
                    val audioOnly = runCatching {
                        mp.trackInfo.none { it.trackType == MediaPlayer.TrackInfo.MEDIA_TRACK_TYPE_VIDEO }
                    }.getOrDefault(false)
                    if (!audioOnly || duration !in 1..600_000) { failPlayback(); return@setOnPreparedListener }
                    if (runCatching { applyRate(rate.value); mp.start() }.isFailure) failPlayback()
                    else {
                        _playback.value = Playback(messageId, true, false, 0, duration.toLong())
                        startTicker()
                        val activeSource = source
                        val activeCopy = mediaCopy
                        if (activeSource != null && activeCopy != null) startProofWatch(activeSource, activeCopy, ticket)
                        envelope?.cancel()
                        envelope = scope.launch {
                            val measured = measureVoiceEnvelope(localPath, duration.toLong())
                            if (measured == null || !isActive || !current() || !authorized()) return@launch
                            val snapshot = _playback.value?.takeIf { it.messageId == messageId } ?: return@launch
                            _playback.value = snapshot.copy(waveform = measured)
                        }
                    }
                }
            }
            mp.setOnSeekCompleteListener {
                if (current() && authorized()) {
                    val position = runCatching { mp.currentPosition.toLong() }.getOrNull()
                    if (position != null) _playback.value = _playback.value?.copy(positionMs = position)
                }
            }
            mp.setOnCompletionListener {
                if (current()) {
                    ticker?.cancel()
                    proofWatch?.cancel(); proofWatch = null
                    _playback.value = _playback.value?.copy(playing = false, positionMs = it.duration.toLong())
                    giveUpAudio()
                }
            }
            mp.setOnErrorListener { _, _, _ -> if (current()) failPlayback(); true }
            mp.setDataSource(localPath)
            mp.prepareAsync()
        } catch (_: Exception) { if (current()) failPlayback() }
    }

    private fun failPlayback() {
        release()
        _notices.tryEmit("Voice note could not play. Try again.")
    }

    /** 100ms position ticker - drives the determinate waveform recoloring. */
    private fun startTicker() {
        ticker?.cancel()
        ticker = scope.launch {
            while (isActive) {
                delay(100)
                val mp = player ?: break
                val snapshot = _playback.value ?: break
                if (snapshot.playing) {
                    val position = runCatching { mp.currentPosition.toLong() }.getOrElse { failPlayback(); return@launch }
                    _playback.value = snapshot.copy(positionMs = position)
                }
            }
        }
    }

    fun canSeek(presentation: Source): Boolean = source === presentation && authorized() && player != null &&
        _playback.value?.let { !it.loading && it.messageId == presentation.message.id && it.durationMs > 0 } == true

    /** Seeking a paused note must not start it, renew focus, or fetch its file. */
    fun seek(presentation: Source, fraction: Float) {
        if (!fraction.isFinite() || !canSeek(presentation)) return
        val mp = player ?: return
        val snapshot = _playback.value ?: return
        val position = (fraction.coerceIn(0f, 1f) * snapshot.durationMs).toLong().coerceIn(0L, snapshot.durationMs)
        val accepted = runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) mp.seekTo(position, MediaPlayer.SEEK_CLOSEST)
            else {
                @Suppress("DEPRECATION")
                mp.seekTo(position.toInt())
            }
        }.isSuccess
        if (accepted && canSeek(presentation)) _playback.value = _playback.value?.copy(positionMs = position)
    }

    /** 1x → 1.5x → 2x → 1x, persisted + applied live on the active player. */
    fun cycleRate() {
        val next = when {
            rate.value <= 1f -> 1.5f
            rate.value <= 1.5f -> 2f
            else -> 1f
        }
        scope.launch { runCatching { prefs.setVoiceRate(next) } }
        // setPlaybackParams can start a paused player; apply only under a live lease.
        if (_playback.value?.playing == true) applyRate(next)
    }

    /** API 23+ `setPlaybackParams` guard - lower APIs hide the chip entirely. */
    private fun applyRate(value: Float) {
        val mp = player ?: return
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return
        runCatching {
            // PlaybackParams.setSpeed (NOT setRate) - fluent builder-style API.
            mp.playbackParams = mp.playbackParams.setSpeed(value)
        }
    }

    /** Row disposal hook - the bubble leaving composition stops its audio. */
    fun releaseIfActive(presentation: Source) {
        if (source === presentation) release()
    }

    /** Stop + release everything (VM clear, room close, target switch). */
    fun release() {
        generation++
        loading?.cancel()
        loading = null
        envelope?.cancel()
        envelope = null
        ticker?.cancel()
        ticker = null
        player?.let { mp ->
            runCatching { mp.stop() }
            runCatching { mp.release() }
        }
        player = null
        giveUpAudio()
        watch?.cancel(); watch = null
        proofWatch?.cancel(); proofWatch = null
        permittedUntil = 0L
        authorityWatch?.cancel(); authorityWatch = null
        reviewedRowLive = false
        if (receiverActive) {
            receiverActive = false
            runCatching { context.unregisterReceiver(routeLoss) }
        }
        mediaCopy?.discard(); mediaCopy = null
        source = null; foreground = null
        _playback.value = null
    }
}


/**
 * Optional 26-window RMS envelope decoded only from the original private
 * playback copy. No playback to an audio sink, permission, extra request,
 * unbounded decode or persisted waveform. Render plain progress if no
 * complete envelope can be produced within a bounded worker time.
 */
private suspend fun measureVoiceEnvelope(path: String, durationMs: Long): List<Float>? = withContext(Dispatchers.IO) {
    if (durationMs !in 1L..600_000L) return@withContext null
    val extractor = MediaExtractor()
    var releaseCodec: MediaCodec? = null
    try {
        val worker = currentCoroutineContext()
        val deadline = SystemClock.elapsedRealtime() + 2_500
        if (!worker.isActive) return@withContext null
        extractor.setDataSource(path)
        if (extractor.trackCount !in 1..8) return@withContext null
        val audioTracks = (0 until extractor.trackCount).mapNotNull { index ->
            val format = extractor.getTrackFormat(index)
            val mime = format.getString(MediaFormat.KEY_MIME) ?: return@mapNotNull null
            if (mime.startsWith("audio/")) Triple(index, format, mime) else null
        }
        val (index, format, mime) = audioTracks.singleOrNull() ?: return@withContext null
        extractor.selectTrack(index)
        val codec = MediaCodec.createDecoderByType(mime)
        releaseCodec = codec
        codec.configure(format, null, null, 0)
        codec.start()
        val bins = 26
        val energy = DoubleArray(bins)
        val seen = IntArray(bins)
        val durationUs = durationMs * 1_000
        var inputEnded = false
        var outputEnded = false
        var sampleRate = format.getInteger(MediaFormat.KEY_SAMPLE_RATE)
        var channels = format.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
        var pcm = AudioFormat.ENCODING_PCM_16BIT
        val info = MediaCodec.BufferInfo()
        while (!outputEnded && worker.isActive && SystemClock.elapsedRealtime() < deadline) {
            if (!inputEnded) {
                val inputIndex = codec.dequeueInputBuffer(2_000)
                if (inputIndex >= 0) {
                    val input = codec.getInputBuffer(inputIndex) ?: return@withContext null
                    input.clear()
                    val size = extractor.readSampleData(input, 0)
                    if (size < 0) {
                        codec.queueInputBuffer(inputIndex, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM)
                        inputEnded = true
                    } else {
                        codec.queueInputBuffer(inputIndex, 0, size, extractor.sampleTime.coerceAtLeast(0), 0)
                        extractor.advance()
                    }
                }
            }
            when (val output = codec.dequeueOutputBuffer(info, 2_000)) {
                MediaCodec.INFO_OUTPUT_FORMAT_CHANGED -> {
                    val pcmFormat = codec.outputFormat
                    sampleRate = pcmFormat.getInteger(MediaFormat.KEY_SAMPLE_RATE)
                    channels = pcmFormat.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
                    pcm = if (pcmFormat.containsKey(MediaFormat.KEY_PCM_ENCODING)) pcmFormat.getInteger(MediaFormat.KEY_PCM_ENCODING)
                        else AudioFormat.ENCODING_PCM_16BIT
                }
                else -> if (output >= 0) {
                    try {
                        if (info.size > 0 && (info.flags and MediaCodec.BUFFER_FLAG_CODEC_CONFIG) == 0) {
                            if (sampleRate !in 8_000..96_000 || channels !in 1..8) return@withContext null
                            val bytes = when (pcm) {
                                AudioFormat.ENCODING_PCM_16BIT -> 2
                                AudioFormat.ENCODING_PCM_FLOAT -> 4
                                else -> return@withContext null
                            }
                            val buffer = codec.getOutputBuffer(output)?.duplicate()?.order(ByteOrder.nativeOrder())
                                ?: return@withContext null
                            if (info.offset < 0 || info.size > buffer.limit() - info.offset) return@withContext null
                            val stride = maxOf(1, sampleRate / 1_400)
                            val frames = info.size / (channels * bytes)
                            if (frames > sampleRate * 2) return@withContext null
                            for (frame in 0 until frames step stride) {
                                val at = info.presentationTimeUs.coerceIn(0, durationUs) + frame * 1_000_000L / sampleRate
                                val bin = ((at.coerceAtMost(durationUs - 1) * bins) / durationUs).toInt()
                                for (channel in 0 until channels) {
                                    val offset = info.offset + (frame * channels + channel) * bytes
                                    val raw = if (bytes == 2) buffer.getShort(offset) / 32768.0
                                        else buffer.getFloat(offset).toDouble()
                                    if (raw.isFinite()) {
                                        val sample = raw.coerceIn(-1.0, 1.0)
                                        energy[bin] += sample * sample
                                        seen[bin]++
                                    }
                                }
                            }
                        }
                        outputEnded = (info.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0
                    } finally {
                        codec.releaseOutputBuffer(output, false)
                    }
                }
            }
        }
        if (!outputEnded || !worker.isActive || seen.any { it == 0 }) return@withContext null
        val levels = energy.indices.map { sqrt(energy[it] / seen[it]) }
        val normalizer = maxOf(0.06, levels.maxOrNull() ?: 0.0)
        levels.map { (it / normalizer).coerceIn(0.0, 1.0).toFloat() }
    } catch (cancelled: kotlinx.coroutines.CancellationException) {
        throw cancelled
    } catch (_: Exception) {
        null
    } finally {
        releaseCodec?.let { codec ->
            runCatching { codec.stop() }
            runCatching { codec.release() }
        }
        runCatching { extractor.release() }
    }
}
