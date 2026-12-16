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
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.ProfileSoundtrack
import java.io.ByteArrayOutputStream
import java.util.UUID
import kotlinx.coroutines.*

private suspend fun readSoundtrack(context: Context, uri: Uri): ByteArray {
    val sourceBytes = withContext(Dispatchers.IO) {
        val result = ByteArrayOutputStream()
        val buffer = ByteArray(8192)
        checkNotNull(context.contentResolver.openInputStream(uri)).use { source ->
            while (true) {
                currentCoroutineContext().ensureActive()
                val n = source.read(buffer)
                if (n < 0) break
                require(n > 0 && result.size() + n <= ProfileSoundtrackWav.MAX_INPUT) { "Choose a WAV no longer than 15 seconds." }
                result.write(buffer, 0, n)
            }
        }
        result.toByteArray()
    }
    return try { withContext(Dispatchers.Default) { ProfileSoundtrackWav.normalize(sourceBytes) } }
    finally { sourceBytes.fill(0) }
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
    var removalRevision by remember(bound, subject, epoch) { mutableStateOf<Long?>(null) }
    var receiptFence by remember(bound, subject, epoch) { mutableStateOf(UUID.randomUUID()) }

    fun stopPlayback() {
        playback?.cancel(); playback = null; playing=false;previewing=false;previewAudible=false
    }

    fun changeLoopJoin(soften: Boolean) {
        val exact = candidate ?: return
        if (!foreground() || !own || receipt?.settings?.canUpload != true || action != null ||
            playback != null || pendingSave != null || draftEditLocked || soften == (dryDraft != null)) return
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
        if (!foreground() || !own || receipt?.settings?.canUpload != true || action != null || playback != null) return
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
        if (fresh?.settings?.revision != removalRevision) removalRevision = null
        if (receipt?.clip != fresh?.clip) {
            loopClip = false
            if (!previewing) stopPlayback()
        }
        if (candidate == null && receipt?.settings?.revision != fresh?.settings?.revision) {
            visibility = fresh?.settings?.visibility ?: "private"
        }
        receipt=fresh
        if(own){
            val observed=observeProfileAudioPublication(bound,viewer,"profile-soundtrack",fresh?.clip?.path,fresh?.settings?.revision,fresh?.settings?.visibility){
                foreground()&&receiptFence==fence
            }
            if(observed!=null&&(observed.message!=null||recovery?.pending!=null))recovery=observed
        }
        val pending = pendingSave
        if (pending != null && pending.key == uploadKey &&
            pending.confirmed(viewer, "profile-soundtrack", fresh?.clip?.path, fresh?.settings?.revision, fresh?.settings?.visibility)) {
            pendingSave = null; candidate = null; dryDraft = null; draftEditLocked = false; uploadKey = null
            visibility = pending.visibility; error = null
        }
    }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        val launched = pickerEpoch
        pickerEpoch = null
        if (uri != null && launched != null && launched == epoch && current() && own &&
            receipt?.settings?.canUpload == true && action == null) {
            stopPlayback()
            receiptFence = UUID.randomUUID()
            action = scope.launch {
                try {
                    val bytes = readSoundtrack(context, uri)
                    if (current()) {
                        candidate = bytes; dryDraft = null; draftEditLocked = false
                        pendingSave?.let{bound.clearProfileAudioPublication("profile-soundtrack",it)}
                        recovery=null;pendingSave=null;uploadKey=UUID.randomUUID().toString()
                        visibility = "private"
                        error = null
                    }
                } catch (cancelled: CancellationException) { throw cancelled }
                catch (e: Exception) { if (current()) error = e.message ?: "The file couldn’t be read." }
                finally { if (action === currentCoroutineContext()[Job]) action = null }
            }
        }
    }

    fun save(remove:Boolean=false,sharingOnly:Boolean=false,onlyMe:Boolean=false,reviewedRevision:Long?=null) {
        val settings = receipt?.settings ?: return
        val bytes = candidate
        val key = uploadKey
        val existing = receipt?.clip
        val desiredVisibility=if(remove||onlyMe)"private" else visibility
        if (!foreground() || !own || action != null) return
        if (remove && reviewedRevision != settings.revision) return
        if(sharingOnly&&(!settings.hasRecording||(desiredVisibility=="connections"&&!settings.canUpload)))return
        if(!remove&&!sharingOnly&&(!settings.canUpload||bytes==null||key==null))return
        val pending = pendingSave?.takeIf { !remove && !sharingOnly && it.key == key }
        if (pending != null && (pending.revision != settings.revision || pending.visibility != desiredVisibility)) {
            error = "Review the previous save or discard this draft before making a different change."
            return
        }
        stopPlayback()
        if (!remove && !sharingOnly) draftEditLocked = true
        receiptFence = UUID.randomUUID()
        action = scope.launch {
            try {
                if (!foreground()) return@launch
                if (pending != null) {
                    refresh(reconciling = true)
                    if (!foreground() || pendingSave?.key != key || receipt?.settings?.revision != settings.revision) return@launch
                }
                val saved=if(sharingOnly){
                    bound.updateProfileSoundtrackVisibility(desiredVisibility,settings.revision,settings.assetId){foreground()}.getOrThrow().also{
                        require(existing==null||it.clip?.path==existing.path||it.settings?.canUpload==false)
                    }
                }else{
                    val path=if(remove)null else pending?.path ?: run {
                        val encoded=withContext(Dispatchers.Default){
                            "data:audio/wav;base64," + Base64.encodeToString(checkNotNull(bytes),Base64.NO_WRAP)
                        }
                        if (!foreground()) return@launch
                        bound.stageNativeVoiceBio(encoded,checkNotNull(key)).getOrThrow()
                    }
                    if(!foreground())return@launch
                    if(path!=null){
                        val publication=pending?:PendingProfileAudioSave(path,checkNotNull(key),settings.revision,desiredVisibility,
                            profileAudioPublicationDigest(bytes))
                        if(!foreground())return@launch
                        bound.recordProfileAudioPublication("profile-soundtrack",publication).getOrThrow()
                        pendingSave=publication
                    }
                    if(!foreground())return@launch
                    bound.saveProfileSoundtrack(path,desiredVisibility,settings.revision).getOrThrow()
                }
                if (!foreground()) return@launch
                receipt=saved;visibility=saved.settings?.visibility?:"private"
                pendingSave?.takeIf{it.confirmed(viewer,"profile-soundtrack",saved.clip?.path,saved.settings?.revision,saved.settings?.visibility)}?.let{
                    bound.clearProfileAudioPublication("profile-soundtrack",it);recovery=null
                }
                if(!sharingOnly){candidate=null;dryDraft=null;draftEditLocked=false;uploadKey=null;pendingSave=null}
                error=null
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (e: Exception) {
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
                removalRevision = null
                loopClip = false
                stopPlayback()
            }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer); stopPlayback(); action?.cancel()
        }
    }

    if(own&&foreground())AudioPublicationNotice(recovery,recovery?.pending?.key!=pendingSave?.key&&action==null){
            val choice=recovery?.pending?:return@AudioPublicationNotice
            scope.launch{
                if(foreground()&&bound.clearProfileAudioPublication("profile-soundtrack",choice).isSuccess)recovery=null
            }
        }
    NativeProfileTrackPanel(repository, viewer, subject)
    val loaded = receipt ?: return
    val clip = loaded.clip
    val settings = loaded.settings
    if (!current() || (clip == null && settings?.canUpload != true && settings?.hasRecording != true)) return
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
                Text("Choose a mono or stereo 16-bit PCM WAV, 0.5–15 seconds. It’s prepared on this device. Upload only audio you have permission to share.",
                    style = MaterialTheme.typography.bodySmall, color = BotanicalChrome.muted)
                TextButton(enabled = action == null, onClick = {
                    if (foreground()) {
                        pickerEpoch = epoch
                        picker.launch(arrayOf("audio/wav", "audio/x-wav", "audio/wave"))
                    }
                }) { Text(if (candidate == null) "Choose WAV" else "Replace selected file") }
                Row {
                    TextButton(enabled = action == null, onClick = { visibility = "private" }) {
                        Text(if (visibility == "private") "Only me (selected)" else "Only me")
                    }
                    TextButton(enabled = action == null, onClick = { visibility = "connections" }) {
                        Text(if (visibility == "connections") "Connections (selected)" else "Connections")
                    }
                }
                val selectedDraft = candidate
                if (selectedDraft != null) {
                    Column {
                        if (ProfileSoundtrackWav.loopBlendFrames(dryDraft ?: selectedDraft) >= 320) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Text("Soften loop join", modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodySmall)
                                Switch(checked = dryDraft != null,
                                    enabled = !draftEditLocked && pendingSave == null && action == null && playback == null,
                                    onCheckedChange = ::changeLoopJoin,
                                    modifier = Modifier.semantics { contentDescription = "Soften loop join" })
                            }
                            Text(if (draftEditLocked) "This draft stays unchanged when you retry saving."
                                else "Crossfades the clip’s end into its start and shortens it by up to 75 ms. The original stays here until Save.",
                                style = MaterialTheme.typography.bodySmall)
                        }
                        TextButton(enabled = action == null && (playback == null || previewing), onClick = { audition() }) {
                            Text(if(!previewing)"Preview on this device" else if(previewAudible)"Stop private preview" else "Cancel preview")
                        }
                        TextButton(enabled = action == null && playback == null, onClick = { audition(repeatJoin = true) }) {
                            Text("Preview loop join · two plays")
                        }
                        Row {
                            Button(enabled = action == null, onClick = { save() }) {
                                Text(if (visibility == "connections") "Publish to connections" else "Save private audio")
                            }
                            TextButton(enabled = action == null, onClick = {
                                stopPlayback()
                                candidate = null; dryDraft = null; draftEditLocked = false
                                uploadKey = null
                                pendingSave = null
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
                if (foreground() && candidate == null) removalRevision = settings.revision
            }) { Text("Remove custom audio") }
        }
        if (action != null) Text("Working…", color = BotanicalChrome.muted)
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    }
    removalRevision?.let { reviewed -> AlertDialog(
        onDismissRequest = { removalRevision = null },
        title = { Text("Remove custom audio?") },
        text = { Text("This removes the file from your profile.") },
        confirmButton = { TextButton(onClick = { removalRevision = null; save(remove = true, reviewedRevision = reviewed) }) { Text("Remove") } },
        dismissButton = { TextButton(onClick = { removalRevision = null }) { Text("Cancel") } },
    ) }
}
