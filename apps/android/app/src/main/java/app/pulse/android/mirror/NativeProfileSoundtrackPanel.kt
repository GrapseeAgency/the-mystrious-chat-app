package app.pulse.android.mirror

import android.content.Context
import android.net.Uri
import android.util.Base64
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.ProfileSoundtrack
import java.io.ByteArrayOutputStream
import java.util.UUID
import kotlin.math.roundToInt
import kotlinx.coroutines.*

private data class SavedSoundtrackRemoval(
    val visit: UUID, val owner: String, val revision: Long, val asset: String?,
    val path: String?, val audience: String,
) {
    fun matches(value: ProfileSoundtrack?): Boolean {
        val settings = value?.settings ?: return false
        return settings.hasRecording && settings.revision == revision && settings.assetId == asset &&
            value?.clip?.path == path && settings.visibility == audience
    }
}

private fun soundtrackSeconds(millis: Long): String =
    String.format(java.util.Locale.ROOT, "%.3f s", millis / 1000.0)

private suspend fun readSoundtrack(context: Context, uri: Uri): Pair<ProfileSoundtrackWav.LocalSource, ByteArray> {
    val sourceBytes = withContext(Dispatchers.IO) {
        val result = ByteArrayOutputStream()
        val buffer = ByteArray(8192)
        checkNotNull(context.contentResolver.openInputStream(uri)).use { source ->
            while (true) {
                currentCoroutineContext().ensureActive()
                val n = source.read(buffer)
                if (n < 0) break
                require(n > 0 && result.size() + n <= ProfileSoundtrackWav.MAX_INPUT) { "Choose a WAV no larger than 8 MiB." }
                result.write(buffer, 0, n)
            }
        }
        result.toByteArray()
    }
    return try {
        withContext(Dispatchers.Default) {
            val source = ProfileSoundtrackWav.prepareSource(sourceBytes)
            source to source.excerpt(0)
        }
    } finally { sourceBytes.fill(0) }
}

@Composable
internal fun NativeProfileSoundtrackPanel(
    repository: PulseRepository, viewer: String, subject: String, headerAudio: ProfileHeaderAudio? = null,
) {
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, viewer, subject, epoch) { repository.boundProfileAudio() } ?: return
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val own = viewer == subject
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && bound.attachmentSessionKey() == epoch && bound.viewerId == viewer
    fun foreground() = current() && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    var receipt by remember(bound, subject, epoch) { mutableStateOf<ProfileSoundtrack?>(null) }
    var candidate by remember(bound, subject, epoch) { mutableStateOf<ByteArray?>(null) }
    var excerptSource by remember(bound, subject, epoch) { mutableStateOf<ProfileSoundtrackWav.LocalSource?>(null) }
    var requestedExcerpt by remember(bound, subject, epoch) { mutableIntStateOf(0) }
    var appliedExcerpt by remember(bound, subject, epoch) { mutableIntStateOf(0) }
    var dryDraft by remember(bound, subject, epoch) { mutableStateOf<ByteArray?>(null) }
    var draftEditLocked by remember(bound, subject, epoch) { mutableStateOf(false) }
    var uploadKey by remember(bound, subject, epoch) { mutableStateOf<String?>(null) }
    var pendingSave by remember(bound, subject, epoch) { mutableStateOf<PendingProfileAudioSave?>(null) }
    var recovery by remember(bound,subject,epoch){mutableStateOf<ProfileAudioPublicationObservation?>(null)}
    var visibility by remember(bound, subject, epoch) { mutableStateOf("private") }
    var action by remember(bound, subject, epoch) { mutableStateOf<Job?>(null) }
    var playback by remember(bound, subject, epoch) { mutableStateOf<Job?>(null) }
    var playing by remember(bound, subject, epoch) { mutableStateOf(false) }
    var loopClip by remember(bound, subject, epoch) { mutableStateOf(false) }
    var previewing by remember(bound, subject, epoch) { mutableStateOf(false) }
    var previewAudible by remember(bound,subject,epoch){mutableStateOf(false)}
    var pickerEpoch by remember(bound, subject, epoch) { mutableStateOf<String?>(null) }
    var error by remember(bound, subject, epoch) { mutableStateOf<String?>(null) }
    var removalReview by remember(bound, subject, epoch) { mutableStateOf<SavedSoundtrackRemoval?>(null) }
    var receiptFence by remember(bound, subject, epoch) { mutableStateOf(UUID.randomUUID()) }
    var draftReviewVisit by remember(bound, subject, epoch) { mutableStateOf(UUID.randomUUID()) }
    var draftReview by remember(bound, subject, epoch) { mutableStateOf<Pair<Long, UUID>?>(null) }

    fun requiresDraftReview(saved: ProfileSoundtrack): Boolean {
        val settings = saved.settings ?: return false
        val pending = pendingSave?.takeIf { it.key == uploadKey }
        if (pending?.confirmed(viewer, "profile-soundtrack", saved.clip?.path, settings.revision,
                settings.visibility) == true) return false
        return (pending != null && settings.revision > pending.revision) ||
            draftReview?.let { it.first != settings.revision || it.second != draftReviewVisit } == true
    }

    fun stopPlayback() {
        playback?.cancel(); playback = null; playing=false;previewing=false;previewAudible=false
    }

    fun forgetExcerptSource() {
        excerptSource = null
        requestedExcerpt = 0; appliedExcerpt = 0
    }

    fun mayEditExcerpt() = foreground() && own && receipt?.settings?.canUpload == true &&
        action == null && playback == null && pendingSave == null && !draftEditLocked

    fun applyExcerpt() {
        val source = excerptSource ?: return
        val reviewed = requestedExcerpt
        if (!mayEditExcerpt() || reviewed == appliedExcerpt || reviewed !in 0..source.maximumStep) return
        receiptFence = UUID.randomUUID()
        action = scope.launch(start = CoroutineStart.LAZY) {
            val job = currentCoroutineContext()[Job]
            try {
                val selection = withContext(Dispatchers.Default) { source.excerpt(reviewed) }
                ensureActive()
                if (!foreground() || action !== job || excerptSource !== source || requestedExcerpt != reviewed ||
                    receipt?.settings?.canUpload != true || pendingSave != null || draftEditLocked) return@launch
                candidate = selection; dryDraft = null; appliedExcerpt = reviewed
                uploadKey = UUID.randomUUID().toString()
                error = null
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (foreground()) error = "Couldn’t prepare that excerpt. The current draft is unchanged." }
            finally { if (action === job) action = null }
        }
        action?.start()
    }

    fun changeLoopJoin(soften: Boolean) {
        val exact = candidate ?: return
        if (!foreground() || !own || receipt?.settings?.canUpload != true || action != null ||
            playback != null || pendingSave != null || draftEditLocked || requestedExcerpt != appliedExcerpt ||
            soften == (dryDraft != null)) return
        if (!soften) {
            candidate = dryDraft ?: return
            dryDraft = null
            uploadKey = UUID.randomUUID().toString()
            error = null
            return
        }
        if (ProfileSoundtrackWav.loopBlendFrames(exact) < 320) return
        receiptFence = UUID.randomUUID()
        action = scope.launch {
            try {
                val softened = withContext(Dispatchers.Default) { ProfileSoundtrackWav.softenLoopJoin(exact) }
                if (foreground() && receipt?.settings?.canUpload == true && candidate === exact &&
                    pendingSave == null && !draftEditLocked) {
                    dryDraft = exact
                    candidate = softened
                    uploadKey = UUID.randomUUID().toString()
                    error = null
                }
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (current()) error = "Couldn’t soften this loop. The original is unchanged." }
            finally { if (action === currentCoroutineContext()[Job]) action = null }
        }
    }

    fun audition(repeatJoin: Boolean = false) {
        if (previewing) { stopPlayback(); return }
        val bytes = candidate ?: return
        if (!foreground() || !own || receipt?.settings?.canUpload != true || action != null || playback != null ||
            requestedExcerpt != appliedExcerpt) return
        previewing=true;previewAudible=false;receiptFence=UUID.randomUUID()
        error=null
        playback = scope.launch {
            try{withProfileAudioOutput(context){output->
                playCanonicalProfileAudio(output,bytes,owns={
                    foreground()&&previewing&&candidate===bytes&&receipt?.settings?.canUpload==true
                },auditionJoin=repeatJoin){
                    if(it>0f)previewAudible=true
                }
            }}
            catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (current()) error = "The local preview couldn’t play." }
            finally {
                if (playback === currentCoroutineContext()[Job]) {
                    playback=null;previewing=false;previewAudible=false
                }
            }
        }
    }

    suspend fun refresh(reconciling: Boolean = false) {
        val fence = receiptFence
        val fresh = bound.profileSoundtrack(subject).getOrNull()
        currentCoroutineContext().ensureActive()
        if (!foreground() || (action != null && !reconciling) || receiptFence != fence) return
        removalReview?.let { review ->
            if (!review.matches(fresh)) {
                removalReview = null
                error = if (fresh?.settings != null) "The saved audio changed. Review it again before removing."
                    else "Couldn’t confirm the saved audio. No removal was sent."
            }
        }
        if (receipt?.clip != fresh?.clip) {
            loopClip = false
            if (!previewing) stopPlayback()
        }
        if (candidate == null && receipt?.settings?.revision != fresh?.settings?.revision) {
            visibility = fresh?.settings?.visibility ?: "private"
        }
        receipt=fresh
        if (own && fresh?.settings?.canUpload == false) forgetExcerptSource()
        if(own){
            val observed=observeProfileAudioPublication(bound,viewer,"profile-soundtrack",fresh?.clip?.path,fresh?.settings?.revision,fresh?.settings?.visibility){
                foreground()&&receiptFence==fence
            }
            currentCoroutineContext().ensureActive()
            if (!foreground() || receiptFence != fence) return
            if(observed!=null&&(observed.message!=null||recovery?.pending!=null))recovery=observed
        }
        val pending = pendingSave
        if (pending != null && pending.key == uploadKey &&
            pending.confirmed(viewer, "profile-soundtrack", fresh?.clip?.path, fresh?.settings?.revision, fresh?.settings?.visibility)) {
            pendingSave = null; candidate = null; dryDraft = null; draftEditLocked = false; uploadKey = null
            draftReview = null
            forgetExcerptSource()
            visibility = pending.visibility; error = null
        }
    }

    // A newer signed revision makes the old request inapplicable, but cannot
    // say whether it once landed. Review the saved state without writing it.
    fun reviewDraft(reviewed: ProfileSoundtrack) {
        val bytes = candidate ?: return
        val settings = reviewed.settings ?: return
        if (!foreground() || !own || action != null || receipt != reviewed || !settings.canUpload ||
            !requiresDraftReview(reviewed)) return
        val old = pendingSave
        val key = uploadKey
        val visit = draftReviewVisit
        val audience = visibility
        stopPlayback()
        val fence = UUID.randomUUID()
        receiptFence = fence
        error = null
        fun here() = foreground() && draftReviewVisit == visit && receiptFence == fence
        action = scope.launch {
            try {
                refresh(reconciling = true)
                if (!here() || candidate !== bytes || pendingSave != old || uploadKey != key) return@launch
                val fresh = receipt
                val checked = fresh?.settings
                if (fresh == null || checked == null || !checked.canUpload ||
                    checked.revision != settings.revision || checked.visibility != settings.visibility ||
                    checked.assetId != settings.assetId || fresh.clip != reviewed.clip ||
                    !requiresDraftReview(fresh)) {
                    error = "Review the latest saved audio before preparing this draft."
                    return@launch
                }
                val recorded = bound.pendingProfileAudioPublication("profile-soundtrack").getOrThrow()
                currentCoroutineContext().ensureActive()
                if (!here()) return@launch
                if (recorded != null) {
                    if (recorded != old || recorded.revision >= settings.revision) {
                        error = "Resolve the other audio save before preparing this draft."
                        return@launch
                    }
                    bound.clearProfileAudioPublication("profile-soundtrack", recorded).getOrThrow()
                    currentCoroutineContext().ensureActive()
                }
                if (!here() || receipt != fresh || candidate !== bytes || pendingSave != old ||
                    uploadKey != key || visibility != audience) return@launch
                pendingSave = null
                recovery = null
                uploadKey = UUID.randomUUID().toString()
                draftEditLocked = false
                draftReview = settings.revision to visit
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (here()) error = "Couldn’t prepare a new save. Your draft is unchanged." }
            finally { if (action === currentCoroutineContext()[Job]) action = null }
        }
    }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val launched = pickerEpoch
        pickerEpoch = null
        if (uri != null && launched != null && launched == epoch && current() && own &&
            receipt?.settings?.canUpload == true && action == null && pendingSave == null) {
            stopPlayback()
            receiptFence = UUID.randomUUID()
            action = scope.launch {
                try {
                    val (source, clip) = readSoundtrack(context, uri)
                    ensureActive()
                    if (current() && lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED) &&
                        receipt?.settings?.canUpload == true && pendingSave == null) {
                        candidate = clip; dryDraft = null; draftEditLocked = false
                        forgetExcerptSource()
                        excerptSource = source.takeIf { it.maximumStep > 0 }
                        draftReview = null
                        uploadKey=UUID.randomUUID().toString()
                        visibility = "private"
                        error = null
                    }
                } catch (cancelled: CancellationException) { throw cancelled }
                catch (e: Exception) { if (current()) error = e.message ?: "The file couldn’t be read." }
                finally { if (action === currentCoroutineContext()[Job]) action = null }
            }
        }
    }

    fun save(sharingOnly: Boolean = false, onlyMe: Boolean = false,
        reviewedRemoval: SavedSoundtrackRemoval? = null, approvedDraft: Pair<Long, UUID>? = null,
        approvedBytes: ByteArray? = null, approvedRevision: Long? = null, approvedAudience: String? = null) {
        val remove = reviewedRemoval != null
        val fence = UUID.randomUUID()
        val shown = receipt ?: return
        val settings = shown.settings ?: return
        val bytes = candidate
        val key = uploadKey
        val existing = shown.clip
        val desiredVisibility=if(remove||onlyMe)"private" else visibility
        if (!foreground() || !own || action != null) return
        fun sameRemovalVisit(review: SavedSoundtrackRemoval) = foreground() && own &&
            review.owner == viewer && review.visit == draftReviewVisit && candidate == null && pendingSave == null
        if (reviewedRemoval != null && (!sameRemovalVisit(reviewedRemoval) ||
                !reviewedRemoval.matches(shown) || settings.revision == Long.MAX_VALUE)) return
        if(sharingOnly&&(!settings.hasRecording||(desiredVisibility=="connections"&&!settings.canUpload)))return
        if(!remove&&!sharingOnly&&(!settings.canUpload||bytes==null||key==null||
                requestedExcerpt!=appliedExcerpt||
                bytes.size !in 16_044..480_044 || bytes.size % 2 != 0))return
        val review = draftReview.takeIf { !remove && !sharingOnly }
        if (!remove && !sharingOnly && (requiresDraftReview(shown) || approvedDraft != review ||
            approvedBytes !== bytes || approvedRevision != settings.revision || approvedAudience != desiredVisibility)) return
        fun ownsSave() = foreground() && (reviewedRemoval == null ||
            (receiptFence == fence && sameRemovalVisit(reviewedRemoval) && reviewedRemoval.matches(receipt))) &&
            (review == null || (draftReview == review && review.second == draftReviewVisit &&
                receipt?.settings?.revision == settings.revision && receipt?.settings?.canUpload == true))
        val pending = pendingSave?.takeIf { !remove && !sharingOnly && it.key == key }
        if (pending != null && (pending.revision != settings.revision || pending.visibility != desiredVisibility)) {
            error = "The earlier save isn’t confirmed. Retry only the same choice."
            return
        }
        stopPlayback()
        if (!remove && !sharingOnly) draftEditLocked = true
        receiptFence = fence
        action = scope.launch {
            var removalSent = false
            try {
                if (!ownsSave()) return@launch
                if (reviewedRemoval != null) {
                    val fresh = bound.profileSoundtrack(subject).getOrThrow()
                    ensureActive()
                    if (!ownsSave()) return@launch
                    if (!reviewedRemoval.matches(fresh)) {
                        val actual = fresh?.settings?.takeIf { it.revision >= reviewedRemoval.revision }
                        if (actual != null) {
                            receipt = fresh; visibility = actual.visibility; loopClip = false
                        }
                        error = if (actual != null) "The saved audio changed. Review it again before removing."
                            else "Couldn’t confirm the saved audio. No removal was sent."
                        return@launch
                    }
                    removalSent = true
                    val saved = bound.saveProfileSoundtrack(null, "private", reviewedRemoval.revision).getOrThrow()
                    ensureActive()
                    if (!ownsSave()) return@launch
                    val result = saved.settings
                    require(result != null && !result.hasRecording && result.visibility == "private" &&
                        result.revision == reviewedRemoval.revision + 1 && saved.clip == null)
                    receipt = saved; visibility = result.visibility; loopClip = false; error = null
                    return@launch
                }
                if (pending != null) {
                    refresh(reconciling = true)
                    if (!ownsSave() || pendingSave?.key != key || receipt?.settings?.revision != settings.revision) return@launch
                }
                val saved=if(sharingOnly){
                    bound.updateProfileSoundtrackVisibility(desiredVisibility,settings.revision,settings.assetId){foreground()}.getOrThrow().also{
                        require(existing==null||it.clip?.path==existing.path||it.settings?.canUpload==false)
                    }
                }else{
                    val path: String? = pending?.path ?: run {
                        val encoded=withContext(Dispatchers.Default){
                            "data:audio/wav;base64," + Base64.encodeToString(checkNotNull(bytes),Base64.NO_WRAP)
                        }
                        if (!ownsSave()) return@launch
                        bound.stageNativeVoiceBio(encoded,checkNotNull(key)).getOrThrow()
                    }
                    if(!ownsSave())return@launch
                    if(path!=null){
                        val publication=pending?:PendingProfileAudioSave(path,checkNotNull(key),settings.revision,desiredVisibility,
                            profileAudioPublicationDigest(bytes))
                        if(!ownsSave())return@launch
                        bound.recordProfileAudioPublication("profile-soundtrack",publication).getOrThrow()
                        pendingSave=publication
                    }
                    if(!ownsSave())return@launch
                    bound.saveProfileSoundtrack(path,desiredVisibility,settings.revision).getOrThrow()
                }
                if (!ownsSave()) return@launch
                receipt=saved;visibility=saved.settings?.visibility?:"private"
                pendingSave?.takeIf{it.confirmed(viewer,"profile-soundtrack",saved.clip?.path,saved.settings?.revision,saved.settings?.visibility)}?.let{
                    bound.clearProfileAudioPublication("profile-soundtrack",it);recovery=null
                }
                if(!sharingOnly){
                    candidate=null;dryDraft=null;draftEditLocked=false;uploadKey=null;pendingSave=null
                    draftReview = null
                    forgetExcerptSource()
                }
                error=null
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (e: Exception) {
                if (reviewedRemoval != null) {
                    if (ownsSave()) error = if (removalSent) "Removal wasn’t confirmed. Check the saved audio before trying again."
                        else "Couldn’t confirm the saved audio. No removal was sent."
                    return@launch
                }
                if (current()) {
                    if (e is app.pulse.core.result.UnusedProfileAudioExpired && !remove && !sharingOnly &&
                        foreground() && bytes != null && key != null && uploadKey == key &&
                        e.proof.matches(viewer, key, bytes, pendingSave?.path)) {
                        pendingSave = null; draftEditLocked = false; uploadKey = UUID.randomUUID().toString()
                        error = "The unused upload expired. Tap Save again to upload this recording."
                        return@launch
                    }
                    error = e.message ?: "The change wasn’t confirmed. Try again."
                    if (pendingSave != null) refresh(reconciling = true)
                }
            }
            finally { if (action === currentCoroutineContext()[Job]) action = null }
        }
    }

    LaunchedEffect(bound, subject, epoch, lifecycle) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (current()) {
                if(action==null&&!previewing)refresh()
                delay(15_000)
            }
        }
    }
    DisposableEffect(bound, subject, epoch, lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                draftReviewVisit = UUID.randomUUID()
                removalReview = null
                loopClip = false
                stopPlayback()
            }
            if (event == Lifecycle.Event.ON_STOP) forgetExcerptSource()
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer); removalReview = null; stopPlayback(); action?.cancel()
        }
    }

    if(own&&foreground())AudioPublicationNotice(recovery,recovery?.pending?.key!=pendingSave?.key&&action==null){
            val choice=recovery?.pending?:return@AudioPublicationNotice
            scope.launch{
                if(foreground()&&bound.clearProfileAudioPublication("profile-soundtrack",choice).isSuccess)recovery=null
            }
        }
    NativeProfileTrackPanel(repository, viewer, subject)
    if (!current()) return
    val loaded = receipt
    val clip = loaded?.clip
    val settings = loaded?.settings
    if (loaded == null || (clip == null && settings?.canUpload != true && settings?.hasRecording != true)) {
        if (own && foreground()) error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        return
    }
    Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
        Text("Custom profile audio", style = MaterialTheme.typography.titleMedium, color = BotanicalChrome.text)

        if (clip != null) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text("Loop when I press Play", Modifier.weight(1f),
                    color = MirrorArt.TextSoft, style = MaterialTheme.typography.bodySmall)
                Switch(checked = loopClip, enabled = playback == null && action == null && !previewing,
                    modifier = Modifier.semantics { contentDescription = "Loop when I press Play" },
                    onCheckedChange = { enabled ->
                        if (foreground() && receipt?.clip == clip && playback == null && action == null && !previewing) {
                            loopClip = enabled
                        }
                    })
            }
            if (loopClip) Text("When you press Play, repeats up to two minutes in this visit.",
                style = MaterialTheme.typography.bodySmall, color = MirrorArt.TextSoft)
            TextButton(enabled = action == null && !previewing, onClick = {
                if (playback != null) { stopPlayback(); return@TextButton }
                if (!foreground() || receipt?.clip != clip) return@TextButton
                val wantsLoop = loopClip
                playback = scope.launch {
                    try {
                        withProfileAudioOutput(context){output->
                            val downloaded=bound.profileSoundtrackBytes(subject,clip).getOrThrow()
                            if(foreground() && receipt?.clip==clip){
                                fun authorized() = foreground() && receipt?.clip == clip
                                try {
                                    playRenewableProfileAudio(output,downloaded,bound,activitySession=epoch,owns=::authorized,
                                        onProgress={progress->
                                            if(progress>0f)playing=true
                                            headerAudio?.publish(output,if (wantsLoop) "Custom profile audio · Loop" else "Custom profile audio",progress,::authorized)
                                        },loopClip=wantsLoop,onAccessLost={error="Playback stopped because access couldn’t be confirmed."})
                                } finally { headerAudio?.clear(output) }
                            }
                        }
                    } catch (cancelled: CancellationException) { throw cancelled }
                    catch (e: Exception) { if (current()) error = e.message ?: "This soundtrack couldn’t be played." }
                    finally {
                        if (playback === currentCoroutineContext()[Job]) { playback = null; playing = false }
                    }
                }
            }) { Text(if (playing) "Stop audio" else if (playback != null) "Cancel loading" else "Play custom audio") }
        }
        if (own && settings != null) {
            if(settings.hasRecording)Text(
                if(settings.visibility=="connections")"Saved audio: connections can listen." else "Saved audio: only you can listen.",
                style=MaterialTheme.typography.bodySmall,color=MirrorArt.TextSoft)
            if (settings.canUpload) {
                Text("Choose a mono or stereo 16-bit PCM WAV, 0.5–45 seconds and up to 8 MiB. Pick a 15-second excerpt from a longer file. Only the draft clip can be uploaded.",
                    style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
                Text("Upload only audio you have permission to share.", style = MaterialTheme.typography.bodySmall)
                TextButton(enabled = action == null && pendingSave == null, onClick = {
                    if (foreground() && pendingSave == null) {
                        pickerEpoch = epoch
                        picker.launch(arrayOf("audio/wav", "audio/x-wav", "audio/wave"))
                    }
                }) { Text(if (candidate == null) "Choose WAV" else "Replace selected file") }
                Row {
                    TextButton(enabled = action == null && pendingSave == null, onClick = {
                        if (foreground() && pendingSave == null) visibility = "private"
                    }) {
                        Text(if (visibility == "private") "Only me (selected)" else "Only me")
                    }
                    TextButton(enabled = action == null && pendingSave == null, onClick = {
                        if (foreground() && pendingSave == null) visibility = "connections"
                    }) {
                        Text(if (visibility == "connections") "Connections (selected)" else "Connections")
                    }
                }
                val selectedDraft = candidate
                if (selectedDraft != null) {
                    val excerptReady = requestedExcerpt == appliedExcerpt
                    Column {
                        Text("Draft length: " + soundtrackSeconds(ProfileSoundtrackWav.durationMillis(selectedDraft)),
                            style = MaterialTheme.typography.bodySmall)
                        excerptSource?.let { source ->
                            val start = source.startMillis(requestedExcerpt)
                            val range = soundtrackSeconds(start) + " to " + soundtrackSeconds(start + 15_000L)
                            Text("Source excerpt: " + range, style = MaterialTheme.typography.labelMedium)
                            Slider(value = requestedExcerpt.toFloat(), onValueChange = { value ->
                                if (mayEditExcerpt() && excerptSource === source) {
                                    requestedExcerpt = value.roundToInt().coerceIn(0, source.maximumStep)
                                }
                            }, valueRange = 0f..source.maximumStep.toFloat(), steps = (source.maximumStep - 1).coerceAtLeast(0),
                                enabled = mayEditExcerpt(), modifier = Modifier.semantics {
                                    contentDescription = "Excerpt start time"
                                    stateDescription = range
                                })
                            if (!excerptReady) {
                                Text("Apply this range before previewing or saving. Applying it resets any loop softening.",
                                    style = MaterialTheme.typography.bodySmall)
                                Column {
                                    TextButton(enabled = mayEditExcerpt(), onClick = ::applyExcerpt) { Text("Use excerpt") }
                                    TextButton(enabled = mayEditExcerpt(), onClick = {
                                        if (mayEditExcerpt()) requestedExcerpt = appliedExcerpt
                                    }) { Text("Keep current draft") }
                                }
                            }
                        }
                        if (ProfileSoundtrackWav.loopBlendFrames(dryDraft ?: selectedDraft) >= 320) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Text("Soften loop join", modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodySmall)
                                Switch(checked = dryDraft != null,
                                    enabled = excerptReady && !draftEditLocked && pendingSave == null && action == null && playback == null,
                                    onCheckedChange = ::changeLoopJoin,
                                    modifier = Modifier.semantics { contentDescription = "Soften loop join" })
                            }
                            Text(if (draftEditLocked) "This draft stays unchanged when you retry saving."
                                else "Crossfades the clip’s end into its start and shortens it by up to 75 ms. The original stays here until Save.",
                                style = MaterialTheme.typography.bodySmall)
                        }
                        TextButton(enabled = excerptReady && action == null && (playback == null || previewing), onClick = { audition() }) {
                            Text(if(!previewing)"Preview on this device" else if(previewAudible)"Stop private preview" else "Cancel preview")
                        }
                        TextButton(enabled = excerptReady && action == null && playback == null, onClick = { audition(repeatJoin = true) }) {
                            Text("Preview loop join · two plays")
                        }
                        val reviewNeeded = requiresDraftReview(loaded)
                        val approvedReview = draftReview
                        val approvedAudience = visibility
                        if (reviewNeeded) {
                            if (!settings.hasRecording) Text("No custom audio is currently saved.",
                                style = MaterialTheme.typography.bodySmall)
                            Text("This keeps your selected audio and audience without publishing it.",
                                style = MaterialTheme.typography.bodySmall)
                        } else if (draftReview != null && pendingSave == null) {
                            Text("Draft ready for a new save. Nothing was published by reviewing.",
                                style = MaterialTheme.typography.bodySmall)
                        }
                        Row {
                            if (reviewNeeded) {
                                Button(enabled = action == null, onClick = { reviewDraft(loaded) }) {
                                    Text("Keep draft for a new save")
                                }
                            } else {
                                Button(enabled = excerptReady && action == null, onClick = {
                                    save(approvedDraft = approvedReview, approvedBytes = selectedDraft,
                                        approvedRevision = settings.revision, approvedAudience = approvedAudience)
                                }) {
                                    Text(if (visibility == "connections") "Publish to connections" else "Save private audio")
                                }
                            }
                            TextButton(enabled = action == null, onClick = {
                                stopPlayback()
                                candidate = null; dryDraft = null; draftEditLocked = false
                                forgetExcerptSource()
                                uploadKey = null
                                pendingSave = null
                                draftReview = null
                                visibility = receipt?.settings?.visibility ?: "private"
                            }) { Text("Discard") }
                        }
                    }
                } else if (clip != null && visibility != settings.visibility) {
                    Button(enabled = action == null, onClick = { save(sharingOnly = true) }) { Text("Update sharing") }
                }
            }
            if(settings.hasRecording&&!settings.canUpload){
                Text("Your custom audio is saved but inactive.",color=BotanicalChrome.muted)
                if(settings.visibility=="connections"){
                    TextButton(enabled=action==null,onClick={save(sharingOnly=true,onlyMe=true)}){Text("Keep audio, make private")}
                }
            }
            if (settings.hasRecording && candidate == null) TextButton(enabled = action == null, onClick = {
                val review = SavedSoundtrackRemoval(draftReviewVisit, viewer, settings.revision,
                    settings.assetId, loaded.clip?.path, settings.visibility)
                if (foreground() && own && action == null && candidate == null && pendingSave == null &&
                    review.matches(receipt)) removalReview = review
            }) { Text("Remove custom audio") }
        }
        if (action != null) Text("Working…", color = BotanicalChrome.muted)
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    }
    removalReview?.let { review ->
        fun close() { if (removalReview === review) removalReview = null }
        AlertDialog(
            onDismissRequest = ::close,
            title = { Text("Remove this saved custom audio?") },
            text = { Text("This takes the reviewed audio off your profile and ends its sharing.") },
            confirmButton = {
                TextButton(onClick = confirm@{
                    if (removalReview !== review) return@confirm
                    close()
                    save(reviewedRemoval = review)
                }) { Text("Remove", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = { TextButton(onClick = ::close) { Text("Keep") } },
        )
    }
}
