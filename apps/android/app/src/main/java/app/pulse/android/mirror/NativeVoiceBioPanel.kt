package app.pulse.android.mirror

import android.Manifest
import android.annotation.SuppressLint
import android.content.pm.PackageManager
import android.media.AudioManager
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.AudioTrack
import android.media.MediaRecorder
import android.os.Build
import android.os.SystemClock
import android.util.Base64
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.core.audio.AudioOwnership
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.NativeVoiceBio
import app.pulse.protocol.NativeVoiceBioClip
import app.pulse.protocol.NativeVoiceBioSettings
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.UUID
import java.util.concurrent.atomic.AtomicBoolean
import kotlinx.coroutines.*
import kotlinx.coroutines.channels.Channel
import kotlin.math.log10

private const val voiceRate = 16000
private const val maximumFrames = 15 * voiceRate
private enum class VoiceBioPlayback { INTRO, DRAFT }
private data class VoiceIntroSignal(val millis: Long, val level: Float)
private data class VoiceIntroPosition(val fraction: Float, val durationMillis: Long)
private data class VoiceIntroRemovalReview(
    val visit: UUID, val revision: Long, val asset: String?, val path: String?, val audience: String,
) {
    fun matches(receipt: NativeVoiceBio?): Boolean {
        val settings = receipt?.settings ?: return false
        return settings.hasRecording && settings.revision == revision && settings.assetId == asset &&
            receipt?.clip?.path == path && settings.visibility == audience
    }
}
private fun voiceIntroRemovalChanged(confirmed: Boolean) = if (confirmed)
    "The saved voice bio changed. Review the current version before removing it."
else "Couldn’t confirm the saved voice bio. No removal was sent."

@SuppressLint("MissingPermission")
private suspend fun recordIntro(stop: AtomicBoolean, owns: () -> Boolean,
                                meter: (VoiceIntroSignal) -> Unit): ByteArray = withContext(Dispatchers.IO) {
    if (!owns()) throw CancellationException("Profile recording scope changed")
    val ownership = UUID.randomUUID().toString()
    check(AudioOwnership.shared.acquireExclusive(ownership)) { "Audio is in use." }
    var input: AudioRecord? = null
    try {
        val minimum = AudioRecord.getMinBufferSize(voiceRate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
        check(minimum > 0)
        val recorder = AudioRecord(MediaRecorder.AudioSource.MIC, voiceRate, AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT, maxOf(minimum, 8192))
        input = recorder
        check(recorder.state == AudioRecord.STATE_INITIALIZED && recorder.sampleRate == voiceRate)
        val frames = ShortArray(maximumFrames)
        var count = 0
        if (!owns()) throw CancellationException("Profile recording scope changed")
        recorder.startRecording()
        check(recorder.recordingState == AudioRecord.RECORDSTATE_RECORDING)
        meter(VoiceIntroSignal(0, 0f))
        var energy = 0.0
        var measured = 0
        val limit = SystemClock.elapsedRealtime() + 15_000
        while (!stop.get() && count < frames.size && SystemClock.elapsedRealtime() < limit) {
            currentCoroutineContext().ensureActive()
            if (!owns()) throw CancellationException("Profile recording scope changed")
            val read = if (Build.VERSION.SDK_INT >= 23)
                recorder.read(frames, count, minOf(1024, frames.size - count), AudioRecord.READ_NON_BLOCKING)
            else recorder.read(frames, count, minOf(256, frames.size - count))
            check(read >= 0) { "Microphone read failed." }
            for (index in count until count + read) {
                val sample = frames[index] / 32768.0
                energy += sample * sample
                measured++
            }
            count += read
            if (measured >= voiceRate / 12) {
                // RMS of real input frames over this short window, never another mic tap.
                val db = 10 * log10((energy / measured).coerceAtLeast(1.0e-12))
                meter(VoiceIntroSignal(count * 1000L / voiceRate, ((db + 56) / 50).toFloat().coerceIn(0f, 1f)))
                energy = 0.0
                measured = 0
            }
            if (read == 0) delay(15)
        }
        if (!owns()) throw CancellationException("Profile recording scope changed")
        check(count >= voiceRate / 2) { "Record at least half a second." }
        val wav = ByteBuffer.allocate(44 + count * 2).order(ByteOrder.LITTLE_ENDIAN)
        wav.put("RIFF".toByteArray()).putInt(36 + count * 2).put("WAVEfmt ".toByteArray())
        wav.putInt(16).putShort(1).putShort(1).putInt(voiceRate).putInt(voiceRate * 2)
        wav.putShort(2).putShort(16).put("data".toByteArray()).putInt(count * 2)
        for (i in 0 until count) wav.putShort(frames[i])
        wav.array()
    } finally {
        input?.let { runCatching { it.stop() }; it.release() }
        AudioOwnership.shared.release(ownership)
    }
}

internal suspend fun playCanonicalProfileAudio(
    outputLease: ProfileAudioOutput, bytes: ByteArray, activitySession: String? = null, owns: () -> Boolean,
    loopClip: Boolean = false, auditionJoin: Boolean = false, onProgress: ((Float) -> Unit)? = null,
) = withContext(Dispatchers.IO) {
    if (!owns()) return@withContext
    check(bytes.size in 16_044..480_044 && bytes.size % 2 == 0)
    val wave = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
    check(String(bytes, 0, 4, Charsets.US_ASCII) == "RIFF" && String(bytes, 36, 4, Charsets.US_ASCII) == "data" &&
        wave.getInt(24) == voiceRate && wave.getShort(22).toInt() == 1 && wave.getShort(34).toInt() == 16 &&
        wave.getInt(40) == bytes.size - 44)
    var output: AudioTrack? = null
    try {
        val frames = ShortArray((bytes.size - 44) / 2) { wave.getShort(44 + 2 * it) }
        @Suppress("DEPRECATION")
        val track = AudioTrack(AudioManager.STREAM_MUSIC, voiceRate, AudioFormat.CHANNEL_OUT_MONO,
            AudioFormat.ENCODING_PCM_16BIT, bytes.size - 44, AudioTrack.MODE_STATIC)
        output = track
        check(track.state == AudioTrack.STATE_INITIALIZED && track.write(frames, 0, frames.size) == frames.size)
        val copies = when {
            auditionJoin -> 2
            loopClip -> minOf(8, 120 * voiceRate / frames.size).coerceAtLeast(1)
            else -> 1
        }
        if (copies > 1) check(track.setLoopPoints(0, frames.size, copies - 1) == AudioTrack.SUCCESS) {
            "This clip couldn’t loop on this device."
        }
        currentCoroutineContext().ensureActive()
        if (!owns()) return@withContext
        outputLease.start(track,activitySession)
        val totalFrames = frames.size.toLong() * copies
        val withDrain = totalFrames * 1000L / voiceRate + 200L
        val end = SystemClock.elapsedRealtime() + if (loopClip) minOf(withDrain, 120_000L) else withDrain
        while (owns() && outputLease.playing) {
            val remaining = end - SystemClock.elapsedRealtime()
            if (remaining <= 0) break
            if (onProgress != null) {
                val played = track.playbackHeadPosition.toLong() and 0xffff_ffffL
                if (played >= totalFrames) break
                val currentCycle = (played % frames.size).toFloat() / frames.size
                withContext(Dispatchers.Main.immediate) {
                    if (owns() && outputLease.playing) onProgress(currentCycle)
                }
            }
            delay(minOf(remaining, 100L))
        }
    } finally {
        outputLease.close()
        output?.let { runCatching { it.stop() }; runCatching { it.release() } }
    }
}

internal suspend fun playRenewableProfileAudio(
    output:ProfileAudioOutput,audio:app.pulse.protocol.AuthorizedProfileAudio,account:PulseRepository,
    activitySession:String?=null,owns:()->Boolean,onProgress:((Float)->Unit)?=null,
    loopClip:Boolean=false,onAccessLost:()->Unit,
)=kotlinx.coroutines.coroutineScope {
    val deadline=java.util.concurrent.atomic.AtomicLong(audio.deadlineElapsedMs)
    fun allows()=owns()&&deadline.get()>SystemClock.elapsedRealtime()
    val renewal=launch {
        while(allows()){
            val before=deadline.get()
            delay(maxOf(50L,(before-SystemClock.elapsedRealtime())/2))
            if(!allows())break
            val renewed=account.renewProfileAudio(audio).getOrNull()
            val now=SystemClock.elapsedRealtime()
            if(renewed==null||before<=now||renewed<=now){
                deadline.set(0L);break
            }
            deadline.set(renewed)
        }
    }
    try{
        playCanonicalProfileAudio(output,audio.bytes,activitySession,::allows,loopClip,onProgress=onProgress)
        if(owns()&&deadline.get()<=SystemClock.elapsedRealtime())onAccessLost()
    }finally{renewal.cancel()}
}

/** One already-staged draft; no recording or credential is stored in this receipt. */
internal typealias PendingProfileAudioSave=app.pulse.protocol.ProfileAudioPublication

internal data class ProfileAudioPublicationObservation(val pending:PendingProfileAudioSave?=null,val message:String?=null)

internal suspend fun observeProfileAudioPublication(
    account:PulseRepository,owner:String,lane:String,path:String?,revision:Long?,visibility:String?,owns:()->Boolean,
):ProfileAudioPublicationObservation? {
    if(!owns())return null
    val found=account.pendingProfileAudioPublication(lane)
    currentCoroutineContext().ensureActive()
    if(!owns())return null
    if(found.isFailure)return ProfileAudioPublicationObservation(message="Couldn’t read the earlier audio save.")
    val choice=found.getOrNull() ?: return ProfileAudioPublicationObservation()
    if(choice.confirmed(owner,lane,path,revision,visibility)){
        account.clearProfileAudioPublication(lane,choice)
        return if(owns())ProfileAudioPublicationObservation(message="Your earlier audio save was confirmed.") else null
    }
    if(revision!=null&&revision>choice.revision){
        account.clearProfileAudioPublication(lane,choice)
        return if(owns())ProfileAudioPublicationObservation(message="The current audio changed after your earlier save. Review what’s saved now.") else null
    }
    if(revision==choice.revision&&choice.digest!=null){
        val expired=account.observeProfileAudioExpiry(choice).getOrNull()==true
        currentCoroutineContext().ensureActive()
        if(!owns())return null
        if(expired){
            account.clearProfileAudioPublication(lane,choice)
            return if(owns())ProfileAudioPublicationObservation(message="The earlier upload expired without publishing.") else null
        }
    }
    return ProfileAudioPublicationObservation(choice,"The earlier audio save isn’t confirmed.")
}

internal suspend fun profileAudioPublicationDigest(bytes:ByteArray?):String?=bytes?.let{
    withContext(Dispatchers.Default){
        java.security.MessageDigest.getInstance("SHA-256").digest(it)
            .joinToString(""){"%02x".format(it.toInt() and 0xff)}
    }
}

@Composable
internal fun AudioPublicationNotice(observation:ProfileAudioPublicationObservation?,canDismiss:Boolean,onDismiss:()->Unit){
    var confirm by remember(observation?.pending){mutableStateOf(false)}
    observation?.message?.let{Text(it,style=MaterialTheme.typography.bodySmall,color=MirrorArt.TextSoft)}
    if(canDismiss&&observation?.pending!=null) {
        TextButton(onClick={confirm=true}){Text("Clear recovery notice")}
        if(confirm)AlertDialog(onDismissRequest={confirm=false},
            title={Text("Clear this notice?")},
            text={Text("This won’t cancel the earlier save or change who can hear your profile audio.")},
            confirmButton={TextButton(onClick={confirm=false;onDismiss()}){Text("Clear notice")}},
            dismissButton={TextButton(onClick={confirm=false}){Text("Keep notice")}})
    }
}


@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun NativeVoiceBioPanel(repository: PulseRepository, viewer: String, subject: String, modifier: Modifier = Modifier) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, viewer, subject, epoch) { repository.boundProfileAudio() } ?: return
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val own = viewer == subject
    fun owns() = epoch != null && repository.attachmentSessionKey() == epoch && bound.attachmentSessionKey() == epoch && bound.viewerId == viewer

    var receipt by remember(bound, subject, epoch) { mutableStateOf<NativeVoiceBio?>(null) }
    var candidate by remember(bound, subject, epoch) { mutableStateOf<ByteArray?>(null) }
    var uploadKey by remember(bound, subject, epoch) { mutableStateOf<String?>(null) }
    var pendingSave by remember(bound, subject, epoch) { mutableStateOf<PendingProfileAudioSave?>(null) }
    var recovery by remember(bound,subject,epoch){mutableStateOf<ProfileAudioPublicationObservation?>(null)}
    var candidateRevision by remember(bound, subject, epoch) { mutableStateOf<Long?>(null) }
    var mutationVersion by remember(bound, subject, epoch) { mutableStateOf(0L) }
    var permissionRequested by remember(bound, subject, epoch) { mutableStateOf(false) }
    var visibility by remember(bound, subject, epoch) { mutableStateOf("private") }
    var error by remember(bound, subject, epoch) { mutableStateOf<String?>(null) }
    var captureCheck by remember(bound, subject, epoch) { mutableStateOf<Job?>(null) }
    var recording by remember(bound, subject, epoch) { mutableStateOf<Job?>(null) }
    var recordingRevision by remember(bound, subject, epoch) { mutableStateOf<Long?>(null) }
    var playback by remember(bound, subject, epoch) { mutableStateOf<Job?>(null) }
    var playbackSource by remember(bound,subject,epoch){mutableStateOf<VoiceBioPlayback?>(null)}
    var audible by remember(bound,subject,epoch){mutableStateOf(false)}
    var position by remember(bound, subject, epoch) { mutableStateOf<VoiceIntroPosition?>(null) }
    var signal by remember(bound, subject, epoch) { mutableStateOf<VoiceIntroSignal?>(null) }
    var inputHistory by remember(bound, subject, epoch) { mutableStateOf(emptyList<Float>()) }
    fun cancelPlayback(){
        playback?.cancel();playback=null;playbackSource=null;audible=false;position=null
    }
    fun resetMeter() { signal = null; inputHistory = emptyList() }
    var mutation by remember(bound, subject, epoch) { mutableStateOf<Job?>(null) }
    var removalVisit by remember(bound, subject, epoch) { mutableStateOf(UUID.randomUUID()) }
    var removal by remember(bound, subject, epoch) { mutableStateOf<VoiceIntroRemovalReview?>(null) }
    val stopRecording = remember(bound, subject, epoch) { AtomicBoolean(false) }

    suspend fun refresh() {
        val version = mutationVersion
        val next = bound.nativeVoiceBio(subject).getOrNull()
        currentCoroutineContext().ensureActive()
        if (!owns() || version != mutationVersion || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
        if (recording != null && (next?.settings?.canRecord != true || next.settings?.revision != recordingRevision)) {
            error = if (next == null) "Couldn’t verify recording access. The new take was not kept."
                else "Recording access or the saved intro changed. The new take was not kept."
            recording?.cancel()
        }
        if(receipt?.clip!=next?.clip&&playbackSource==VoiceBioPlayback.INTRO)cancelPlayback()
        if (candidate == null && receipt?.settings?.revision != next?.settings?.revision) {
            visibility = next?.settings?.visibility ?: "private"
        }
        if (removal?.matches(next) == false) {
            removal = null
            error = voiceIntroRemovalChanged(next?.settings != null)
        }
        receipt=next
        if(own){
            val observed=observeProfileAudioPublication(bound,viewer,"voice-bio",next?.clip?.path,next?.settings?.revision,next?.settings?.visibility){
                owns()&&version==mutationVersion&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            }
            if(observed!=null&&(observed.message!=null||recovery?.pending!=null))recovery=observed
        }
        val pending = pendingSave
        if (pending != null && pending.key == uploadKey &&
            pending.confirmed(viewer, "voice-bio", next?.clip?.path, next?.settings?.revision, next?.settings?.visibility)) {
            pendingSave = null; candidate = null; uploadKey = null
            visibility = pending.visibility; error = null
            candidateRevision = null
        }
    }

    fun startRecording(reviewedRevision: Long) {
        val settings = receipt?.settings ?: return
        if (!owns() || !own || recording != null || mutation != null || !settings.canRecord || settings.revision != reviewedRevision ||
            !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
        if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) return
        cancelPlayback()
        stopRecording.set(false); error = null
        resetMeter()
        val take = scope.launch(start = CoroutineStart.LAZY) {
            val token = currentCoroutineContext()[Job]
            fun canRecordNow() = owns() && recording === token &&
                lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                receipt?.settings?.let { it.canRecord && it.revision == reviewedRevision } == true
            val samples = Channel<VoiceIntroSignal>(Channel.CONFLATED)
            val display = launch {
                for (sample in samples) {
                    if (canRecordNow()) {
                        signal = sample
                        if (sample.millis > 0) inputHistory = (inputHistory + sample.level).takeLast(16)
                    }
                }
            }
            try {
                val result = recordIntro(stopRecording, ::canRecordNow) { samples.trySend(it) }
                if (canRecordNow()) {
                    candidate = result
                    candidateRevision = settings.revision
                    pendingSave = null; uploadKey = UUID.randomUUID().toString()
                }
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (failure: Exception) { if (owns()) error = failure.message ?: "Recording failed." }
            finally {
                samples.cancel(); display.cancel()
                if (recording === token) { recording = null; recordingRevision = null; resetMeter() }
            }
        }
        recordingRevision = reviewedRevision
        recording = take
        take.start()
    }

    val mic = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val wasRequested = permissionRequested
        permissionRequested = false
        if (wasRequested && owns()) error = if (granted) "Tap Record intro to start." else "Allow microphone access to record an intro."
    }

    fun reviewCapture() {
        val seen = receipt?.settings ?: return
        if (!own || !owns() || !seen.canRecord || captureCheck != null || recording != null || mutation != null ||
            !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
        fun stillHere() = owns() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        val request = scope.launch(start = CoroutineStart.LAZY) {
            val token = currentCoroutineContext()[Job]
            try {
                error = null
                val result = try { withTimeoutOrNull(8_000L) { bound.nativeVoiceBio(subject) } }
                catch (cancelled: CancellationException) { throw cancelled }
                catch (_: Exception) { null }
                ensureActive()
                if (!stillHere() || captureCheck !== token) return@launch
                if (result == null || result.isFailure) {
                    error = "Couldn’t verify recording access. Tap Record intro to retry."
                    return@launch
                }
                val fresh = result.getOrNull()
                val confirmed = fresh?.settings
                // Never start a take under a changed or no-longer-authorized review.
                if (confirmed == null || !confirmed.canRecord || confirmed.revision != seen.revision ||
                    receipt?.settings != seen || mutation != null) {
                    if (receipt?.settings == seen && mutation == null) {
                        if (receipt?.clip != fresh?.clip && playbackSource == VoiceBioPlayback.INTRO) cancelPlayback()
                        receipt = fresh
                        if (candidate == null) visibility = confirmed?.visibility ?: "private"
                    }
                    error = if (confirmed?.canRecord == true) "The voice bio changed. Review it and tap Record intro again."
                        else "Recording is no longer available. Nothing was recorded or changed."
                    return@launch
                }
                receipt = fresh
                if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                    startRecording(confirmed.revision)
                } else {
                    permissionRequested = true
                    try { mic.launch(Manifest.permission.RECORD_AUDIO) }
                    catch (_: IllegalStateException) {
                        permissionRequested = false
                        error = "Couldn’t request microphone permission. Tap Record intro to retry."
                    }
                }
            } finally {
                if (captureCheck === token) captureCheck = null
            }
        }
        captureCheck = request
        request.start()
    }

    fun play(clip: NativeVoiceBioClip? = null, local: ByteArray? = null) {
        if (!owns() || playback != null || captureCheck != null || recording != null || mutation != null ||
            !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
        error=null
        playbackSource=if(local==null)VoiceBioPlayback.INTRO else VoiceBioPlayback.DRAFT
        audible=false; position=null
        val listen = scope.launch(start = CoroutineStart.LAZY) {
            val token = currentCoroutineContext()[Job]
            try {
                withProfileAudioOutput(context){output->
                    fun authorized()=owns()&&playback===token&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)&&
                        (if(local==null)receipt?.clip==clip else candidate===local)
                    fun update(bytes: ByteArray, fraction: Float) {
                        if (fraction > 0f && authorized()) {
                            // The canonical WAV player validated the PCM format before this callback.
                            audible = true
                            position = VoiceIntroPosition(fraction, (bytes.size - 44) / 2 * 1000L / voiceRate)
                        }
                    }
                    if(local!=null){
                        if(authorized())playCanonicalProfileAudio(output,local,owns=::authorized){update(local,it)}
                    }else{
                        val downloaded=bound.nativeVoiceBioBytes(subject,checkNotNull(clip)).getOrThrow()
                        if(authorized())playRenewableProfileAudio(output,downloaded,bound,owns=::authorized,
                            onProgress={update(downloaded.bytes,it)},onAccessLost={error="Playback stopped because access couldn’t be confirmed."})
                    }
                }
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (owns() && playback === token) error = "This recording couldn’t be played." }
            finally{if(playback===token){playback=null;playbackSource=null;audible=false;position=null}}
        }
        playback = listen
        listen.start()
    }

    fun save(settings: NativeVoiceBioSettings, remove: Boolean, keep: Boolean, makePrivate: Boolean = false,
             reviewedRemoval: VoiceIntroRemovalReview? = null) {
        if (!owns() || !own || mutation != null || captureCheck != null || recording != null ||
            !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) ||
            receipt?.settings?.revision != settings.revision) return
        fun sameRemovalVisit() = owns() && reviewedRemoval?.visit == removalVisit &&
            lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        if (remove && (!sameRemovalVisit() || reviewedRemoval?.matches(receipt) != true)) return
        if (!remove && !keep && (candidateRevision != settings.revision || !settings.canRecord)) return
        val expected = reviewedRemoval?.revision ?: settings.revision
        val local = if (remove || keep) null else candidate ?: return
        val chosen = if (remove || makePrivate) "private" else visibility
        val key = uploadKey
        val pending = pendingSave?.takeIf { local != null && it.key == key }
        if (pending != null && (pending.revision != settings.revision || pending.visibility != chosen)) {
            error = "Review the previous save or discard this draft before making a different change."
            return
        }
        cancelPlayback(); error = null
        mutationVersion++
        mutation = scope.launch {
            try {
                if (!owns() || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@launch
                if (reviewedRemoval != null) {
                    if (!sameRemovalVisit()) return@launch
                    val fresh = bound.nativeVoiceBio(subject).getOrNull()
                    currentCoroutineContext().ensureActive()
                    if (!sameRemovalVisit() || !reviewedRemoval.matches(receipt)) return@launch
                    if (!reviewedRemoval.matches(fresh)) {
                        receipt = fresh
                        if (candidate == null) visibility = fresh?.settings?.visibility ?: "private"
                        error = voiceIntroRemovalChanged(fresh?.settings != null)
                        return@launch
                    }
                }
                if (pending != null) {
                    refresh()
                    if (!owns() || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) ||
                        pendingSave?.key != key || receipt?.settings?.revision != settings.revision) return@launch
                }
                val path = pending?.path ?: local?.let { bytes ->
                    val dataUrl = withContext(Dispatchers.Default) { "data:audio/wav;base64," + Base64.encodeToString(bytes, Base64.NO_WRAP) }
                    if (!owns() || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@launch
                    bound.stageNativeVoiceBio(dataUrl,checkNotNull(key)).getOrThrow()
                }
                if (!owns() || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@launch
                val publication=pending ?: path?.let{
                    PendingProfileAudioSave(it,checkNotNull(key),settings.revision,chosen,profileAudioPublicationDigest(local))
                }
                if(!owns()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
                if(publication!=null){
                    bound.recordProfileAudioPublication("voice-bio",publication).getOrThrow()
                    pendingSave=publication
                }
                if(!owns()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
                if (reviewedRemoval != null && (!sameRemovalVisit() || !reviewedRemoval.matches(receipt))) return@launch
                val updated=bound.saveNativeVoiceBio(path,keep,chosen,expected,settings.assetId?.takeIf{keep}){
                    owns()&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)&&
                        (reviewedRemoval == null || sameRemovalVisit())
                }.getOrThrow()
                if (!owns() || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) ||
                    (reviewedRemoval != null && !sameRemovalVisit())) return@launch
                if(publication?.confirmed(viewer,"voice-bio",updated.clip?.path,updated.settings?.revision,updated.settings?.visibility)==true){
                    bound.clearProfileAudioPublication("voice-bio",publication)
                    recovery=null
                }
                receipt=updated
                error=null
                if (!remove) {
                    pendingSave=null
                    candidate=null; uploadKey=null; candidateRevision=null
                }
                if (candidate == null) visibility = updated.settings?.visibility ?: "private"
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (failure: Exception) {
                if (owns() && (reviewedRemoval == null || sameRemovalVisit())) {
                    if (failure is app.pulse.core.result.UnusedProfileAudioExpired && local != null && key != null &&
                        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && uploadKey == key &&
                        failure.proof.matches(viewer, key, local, pendingSave?.path)) {
                        pendingSave?.let{bound.clearProfileAudioPublication("voice-bio",it)}
                        recovery=null;pendingSave=null;uploadKey=UUID.randomUUID().toString()
                        error = "The unused upload expired. Tap Save again to upload this recording."
                        return@launch
                    }
                    error = "The change wasn’t confirmed. Refresh before retrying."
                    refresh()
                }
            } finally { if (owns() && mutation === currentCoroutineContext()[Job]) mutation = null }
        }
    }

    LaunchedEffect(bound, subject, epoch, lifecycle, mutation != null) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (owns()) {
                if(mutation==null&&playbackSource!=VoiceBioPlayback.DRAFT)refresh()
                delay(15_000)
            }
        }
    }
    DisposableEffect(bound, subject, epoch, lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                captureCheck?.cancel(); captureCheck = null
                recording?.cancel();resetMeter();cancelPlayback()
                receipt = null; removal = null; removalVisit = UUID.randomUUID()
            }
            if (event == Lifecycle.Event.ON_STOP && pendingSave == null) {
                candidate = null; uploadKey = null; candidateRevision = null
            }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            captureCheck?.cancel(); recording?.cancel(); playback?.cancel(); mutation?.cancel()
        }
    }
    if(own&&owns()&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))AudioPublicationNotice(recovery,recovery?.pending?.key!=pendingSave?.key&&mutation==null){
            val choice=recovery?.pending?:return@AudioPublicationNotice
            scope.launch{
                if(owns()&&bound.clearProfileAudioPublication("voice-bio",choice).isSuccess)recovery=null
            }
        }
    val loaded = receipt
    val settings = loaded?.settings
    if (!owns() || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
    if (loaded == null || (loaded.clip == null && settings?.canRecord != true && settings?.hasRecording != true)) {
        if (own) error?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        return
    }
    Column(modifier.fillMaxWidth().padding(vertical = 8.dp).profileSeasonalPanel().padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text("Voice bio", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text)

        loaded.clip?.let { clip ->
            val intro=playbackSource==VoiceBioPlayback.INTRO
            TextButton(onClick={if(intro)cancelPlayback()else play(clip=clip)},
                enabled=mutation==null&&recording==null&&playbackSource!=VoiceBioPlayback.DRAFT){
                Text(if(!intro){if(own)"Play saved intro" else "Play voice intro"} else if(audible)"Stop intro" else "Cancel loading intro")
            }
            if (intro) position?.let { VoiceIntroPlaybackPosition(if (own) "Saved intro playback" else "Voice intro playback", it) }
        }
        if(own&&settings?.hasRecording==true){
            Text(when {
                !settings.canRecord -> "Saved intro is inactive. It can’t be played."
                settings.visibility == "connections" -> "Saved intro: connections can listen."
                else -> "Saved intro: only you can listen."
            },
                style=MaterialTheme.typography.bodySmall,color=MirrorArt.TextSoft)
        }
        if (own && settings?.canRecord == true) {
            val reviewRevision = settings.revision
            AnuxeveAuraStudio(
                reviewKey = Triple(epoch, subject, reviewRevision),
                idle = captureCheck == null && recording == null && playback == null && mutation == null,
                owns = {
                    own && owns() && receipt?.settings?.canRecord == true &&
                        receipt?.settings?.revision == reviewRevision &&
                        captureCheck == null && recording == null && playback == null && mutation == null
                },
                confirm = {
                    val reviewed = bound.nativeVoiceBio(subject).getOrNull()?.settings
                    own && owns() && reviewed != null && reviewed.canRecord && reviewed.revision == reviewRevision
                },
            )
            Text(if(candidate!=null)"Audience for this draft" else "Voice bio audience",
                style=MaterialTheme.typography.bodySmall,color=MirrorArt.TextSoft)
            FlowRow(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                FilterChip(visibility == "private", { visibility = "private" }, { Text("Only me") }, enabled = mutation == null, colors = profileBotanicalChipColors())
                FilterChip(visibility == "connections", { visibility = "connections" }, { Text("Connections") }, enabled = mutation == null, colors = profileBotanicalChipColors())
            }
            TextButton(onClick = {
                if (recording != null) stopRecording.set(true)
                else reviewCapture()
            }, enabled = mutation == null && captureCheck == null) {
                Text(when {
                    captureCheck != null -> "Checking recording access…"
                    recording != null -> "Finish recording"
                    else -> "Record intro"
                }, color = if (recording == null) BotanicalChrome.accent else SubPageInk.Rose400)
            }
            if (recording != null) {
                val measured = signal
                if (measured != null) VoiceIntroLiveInput(measured, inputHistory)
                else Text("Starting microphone…", style = MaterialTheme.typography.bodySmall)
            }
            if (candidate != null && recording == null) {
                Text(if (pendingSave != null) "Draft on this device · save not yet confirmed." else "Unsaved draft · local preview.",
                    style = MaterialTheme.typography.bodySmall)
                val draft=playbackSource==VoiceBioPlayback.DRAFT
                TextButton(onClick={if(draft)cancelPlayback()else play(local=candidate)},
                    enabled=mutation==null&&recording==null&&playbackSource!=VoiceBioPlayback.INTRO){
                    Text(if(!draft)"Preview draft" else if(audible)"Stop preview" else "Cancel preview")
                }
                if (draft) position?.let { VoiceIntroPlaybackPosition("Draft preview", it) }
                val stale = candidateRevision != settings.revision
                if (stale) Text("The saved voice bio changed. You can preview or discard this draft. Record a new take to publish.",
                    color = MirrorArt.TextSoft, style = MaterialTheme.typography.bodySmall)
                FlowRow(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    Button(onClick={save(settings,false,false)},enabled=mutation==null&&!stale){
                        Text(if(visibility=="connections")"Publish to connections" else "Save private intro")
                    }
                    TextButton(onClick = { if(playbackSource==VoiceBioPlayback.DRAFT)cancelPlayback(); candidate=null; uploadKey = null; candidateRevision = null; pendingSave = null },
                        enabled = mutation == null) { Text("Discard", color = MaterialTheme.colorScheme.error) }
                }
            } else if (candidate == null && recording == null && settings.hasRecording && settings.visibility != visibility) {
                TextButton(onClick = { save(settings, false, true) }, enabled = mutation == null) { Text(if(visibility=="connections")"Share saved intro with connections" else "Make saved intro private") }
            }
            Text("Up to 15 seconds. This intro starts recording only when you tap Record intro.", color = MirrorArt.TextSoft, style = MaterialTheme.typography.bodySmall)
        }
        if (own && settings?.hasRecording == true) {
            if (!settings.canRecord && settings.visibility == "connections") {
                TextButton(onClick = { save(settings, remove = false, keep = true, makePrivate = true) },
                    enabled = mutation == null) { Text("Keep recording, make private") }
            }
            TextButton(onClick = {
                val review = VoiceIntroRemovalReview(removalVisit, settings.revision, settings.assetId, loaded.clip?.path, settings.visibility)
                if (owns() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && review.matches(receipt) &&
                    mutation == null && captureCheck == null && recording == null) removal = review
            }, enabled = mutation == null && captureCheck == null && recording == null) {
                Text("Remove voice bio", color = MaterialTheme.colorScheme.error)
            }
            removal?.let { review ->
                fun close() { if (removal === review) removal = null }
                AlertDialog(
                    onDismissRequest = ::close,
                    title = { Text("Remove the voice bio?") },
                    text = { Text("Only this saved recording is removed from your profile.") },
                    confirmButton = {
                        TextButton(onClick = confirm@{
                            if (removal !== review) return@confirm
                            close()
                            val current = receipt
                            val reviewed = current?.settings
                            if (reviewed == null || !review.matches(current)) {
                                error = voiceIntroRemovalChanged(reviewed != null)
                                return@confirm
                            }
                            save(reviewed, remove = true, keep = false, reviewedRemoval = review)
                        }) { Text("Remove", color = MaterialTheme.colorScheme.error) }
                    },
                    dismissButton = { TextButton(onClick = ::close) { Text("Keep") } },
                )
            }
        }
        error?.let { Text(it, color = MirrorArt.TextSoft, style = MaterialTheme.typography.bodySmall) }
    }
}

private fun voiceIntroTime(millis: Long): String {
    val deciseconds = millis.coerceAtLeast(0) / 100
    val whole = deciseconds / 10
    return "${whole / 60}:${(whole % 60).toString().padStart(2, '0')}.${deciseconds % 10}"
}

@Composable
private fun VoiceIntroLiveInput(sample: VoiceIntroSignal, history: List<Float>) {
    val still = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val ink = MaterialTheme.colorScheme.error
    val rail = MaterialTheme.colorScheme.onSurfaceVariant
    val reading = when {
        sample.level < .13f -> "Quiet"
        sample.level < .33f -> "Low"
        sample.level < .85f -> "Moderate"
        else -> "High"
    }
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("Microphone active", style = MaterialTheme.typography.labelMedium, color = ink)
            Text(voiceIntroTime(sample.millis) + " / 0:15.0", fontFamily = FontFamily.Monospace,
                style = MaterialTheme.typography.labelMedium)
        }
        if (still) {
            LinearProgressIndicator(progress = { sample.level }, modifier = Modifier.fillMaxWidth(), color = ink)
        } else Canvas(Modifier.fillMaxWidth().height(25.dp)) {
            drawLine(rail.copy(alpha = .33f), Offset(0f, center.y), Offset(size.width, center.y), 1.dp.toPx())
            val step = size.width / 16
            val width = minOf(step * .42f, 4.dp.toPx())
            history.forEachIndexed { index, amount ->
                if (amount <= .015f || width <= 0f) return@forEachIndexed
                val x = (16 - history.size + index + .5f) * step
                val rise = amount * size.height * .45f
                drawLine(ink, Offset(x, center.y - rise), Offset(x, center.y + rise), width, cap = StrokeCap.Round)
            }
        }
        Text("Input level: $reading", style = MaterialTheme.typography.bodySmall)
    }
}

@Composable
private fun VoiceIntroPlaybackPosition(label: String, position: VoiceIntroPosition) {
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text(label, style = MaterialTheme.typography.labelMedium)
            Text(voiceIntroTime((position.durationMillis * position.fraction).toLong()) + " / " +
                voiceIntroTime(position.durationMillis), fontFamily = FontFamily.Monospace,
                style = MaterialTheme.typography.labelMedium)
        }
        LinearProgressIndicator(progress = { position.fraction }, modifier = Modifier.fillMaxWidth())
    }
}
