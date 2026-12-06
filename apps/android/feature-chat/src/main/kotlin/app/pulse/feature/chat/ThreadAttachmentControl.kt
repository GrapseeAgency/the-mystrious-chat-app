package app.pulse.feature.chat

import android.Manifest
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.media.MediaRecorder
import android.os.SystemClock
import android.net.Uri
import android.util.Base64
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.size
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.DialogProperties
import androidx.compose.ui.window.SecureFlagPolicy
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.core.media.AnuxeveAudioAttachment
import app.pulse.core.audio.AudioOwnership
import app.pulse.domain.model.AttachmentDraft
import app.pulse.domain.repository.PulseRepository
import app.pulse.ui.PulseIcons
import app.pulse.ui.media.ImagePreparation
import app.pulse.ui.media.LocalChatPhotoQuality
import java.io.File
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private data class ThreadPick(val repository: PulseRepository, val epoch: String, val draft: AttachmentDraft,
                              val camera: Boolean, val microphone: Boolean = false)
private data class ThreadAttachment(val selection: ThreadPick, val preview: Bitmap?)
private class ThreadVoiceTake(val selection: ThreadPick, val file: File, val recorder: MediaRecorder,
                              val token: String, val startedAt: Long) {
    fun finish(keep: Boolean): Boolean {
        val stopped = runCatching { recorder.stop() }.isSuccess
        runCatching { recorder.release() }
        AudioOwnership.shared.release(token)
        if (!keep || !stopped) file.delete()
        return stopped
    }
}

@Composable
fun ThreadAttachmentControl(repository: PulseRepository, roomId: String, rootId: String, valid: Boolean, active: Boolean) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val quality = LocalChatPhotoQuality.current
    val canReview by rememberUpdatedState(valid)
    val canSend by rememberUpdatedState(active)
    var menu by remember(repository, roomId, rootId) { mutableStateOf(false) }
    var picker by remember(repository, roomId, rootId) { mutableStateOf<ThreadPick?>(null) }
    var cameraUri by remember(repository, roomId, rootId) { mutableStateOf<Uri?>(null) }
    var voiceTake by remember(repository, roomId, rootId) { mutableStateOf<ThreadVoiceTake?>(null) }
    var voiceElapsed by remember(repository, roomId, rootId) { mutableStateOf(0L) }
    var review by remember(repository, roomId, rootId) { mutableStateOf<ThreadAttachment?>(null) }
    var recoveryChecked by remember(repository, roomId, rootId) { mutableStateOf(false) }
    var parked by remember(repository, roomId, rootId) { mutableStateOf(false) }
    var recoveryTick by remember(repository, roomId, rootId) { mutableStateOf(0) }
    var captionSave by remember(repository, roomId, rootId) { mutableStateOf<Job?>(null) }
    var captionConflict by remember(repository, roomId, rootId) { mutableStateOf(false) }
    var job by remember(repository, roomId, rootId) { mutableStateOf<Job?>(null) }
    var committing by remember(repository, roomId, rootId) { mutableStateOf(false) }
    var error by remember(repository, roomId, rootId) { mutableStateOf<String?>(null) }

    fun foreground() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && canSend
    fun owns(pick: ThreadPick) = canReview && pick.repository.attachmentSessionKey() == pick.epoch &&
        pick.draft.conversationId == roomId && pick.draft.threadRootId == rootId

    fun removeCapture(uri: Uri?) {
        if (uri != null) runCatching { context.contentResolver.delete(uri, null, null) }
    }
    fun cancelVoice() {
        val current = voiceTake ?: return
        voiceTake = null
        voiceElapsed = 0L
        current.finish(keep = false)
    }
    DisposableEffect(repository, roomId, rootId, lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) cancelVoice()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); cancelVoice(); removeCapture(cameraUri) }
    }
    LaunchedEffect(valid, active) { if (!valid || !active) cancelVoice() }
    val currentEpoch = repository.attachmentSessionKey()
    LaunchedEffect(valid, currentEpoch, recoveryTick) {
        if (!valid || currentEpoch == null) {
            menu = false; picker = null; review = null; error = null; recoveryChecked = false; parked = false
            removeCapture(cameraUri); cameraUri = null
            job?.cancel()
        } else {
            if (parked) return@LaunchedEffect
            captionSave?.join()
            captionConflict = false
            if (review?.selection?.let { !owns(it) } == true) review = null
            val signed = repository.boundThreadAttachments() ?: return@LaunchedEffect
            val epoch = signed.attachmentSessionKey() ?: return@LaunchedEffect
            try {
                val saved = signed.loadReviewedThreadAttachment(roomId, rootId, epoch).getOrThrow()
                val pick = saved?.let { ThreadPick(signed, epoch, it, camera = false) }
                if (pick != null) {
                    val bitmap = try { photoPreview(pick.draft) } catch (cancelled: CancellationException) { throw cancelled }
                        catch (_: Exception) { null }
                    val restored = ThreadAttachment(pick, bitmap)
                    ensureActive()
                    if (owns(pick)) review = restored
                }
                if (signed.attachmentSessionKey() == epoch) recoveryChecked = true
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { error = "Couldn't reopen the saved attachment. Reopen the thread to retry." }
        }
    }
    fun prepare(uri: Uri?, kind: String, camera: Boolean = false) {
        val pick = picker?.takeIf { it.draft.kind == kind && it.camera == camera }
        if (pick == null) { if (camera) removeCapture(uri); return }
        picker = null
        if (uri == null || !owns(pick)) { if (camera) removeCapture(uri); return }
        if (uri.scheme != "content") { error = "Choose an attachment through the system picker."; return }
        job = scope.launch {
            try {
                val attachment = if (kind == "image") {
                    val data = ImagePreparation.imageToDataUrl(context, uri, quality).getOrThrow()
                    val draft = pick.draft.copy(dataUrl = data)
                    ThreadAttachment(pick.copy(draft = draft), photoPreview(draft))
                } else if (kind == "audio") {
                    val audio = AnuxeveAudioAttachment.read(context, uri)
                    ThreadAttachment(pick.copy(draft = pick.draft.copy(dataUrl = audio.dataURL,
                        durationMs = audio.durationMs, fileSize = audio.size)), null)
                } else {
                    val file = MediaSupport.documentToDataUrl(context, uri).getOrThrow()
                    require(file.fileName != "." && file.fileName != ".." && '/' !in file.fileName && '\\' !in file.fileName &&
                        file.fileName.none { Character.isISOControl(it) || it in '\u202d'..'\u202e' || it in '\u2066'..'\u2069' })
                    ThreadAttachment(pick.copy(draft = pick.draft.copy(dataUrl = file.dataUrl,
                        fileName = file.fileName, fileSize = file.sizeBytes)), null)
                }
                ensureActive()
                if (!owns(pick)) return@launch
                pick.repository.stageReviewedThreadAttachment(attachment.selection.draft, pick.epoch).getOrThrow()
                ensureActive()
                if (owns(pick)) { review = attachment; error = null }
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (failure: Exception) { if (owns(pick)) error =
                if (failure.message == "Review or discard one of your saved thread attachments first.") failure.message
                else "Couldn't prepare that attachment. Your reply draft is kept." }
            finally { job = null }
        }.also { if (camera) it.invokeOnCompletion { removeCapture(uri) } }
    }
    val photo = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { prepare(it, "image") }
    val document = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { prepare(it, "file") }
    val audio = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { prepare(it, "audio") }
    val camera = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { created ->
        val scratch = cameraUri
        cameraUri = null
        if (created) prepare(scratch, "image", camera = true)
        else {
            removeCapture(scratch)
            if (picker?.camera == true) picker = null
        }
    }
    fun openCamera(pick: ThreadPick) {
        if (!owns(pick) || picker !== pick || !pick.camera) {
            if (picker === pick) picker = null
            return
        }
        try {
            val scratch = MediaSupport.newCameraCaptureUri(context)
            cameraUri = scratch
            camera.launch(scratch)
        } catch (_: Exception) {
            removeCapture(cameraUri); cameraUri = null; picker = null
            error = "No camera is available. You can choose a photo instead."
        }
    }
    val cameraPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val pending = picker?.takeIf { it.camera } ?: return@rememberLauncherForActivityResult
        if (granted) openCamera(pending)
        else { picker = null; error = "Camera access is off. Enable it in Settings or choose a photo instead." }
    }

    fun startVoice(pick: ThreadPick) {
        if (picker !== pick || !pick.microphone || !owns(pick) || !foreground()) {
            if (picker === pick) picker = null
            return
        }
        picker = null
        val token = "thread-microphone:" + pick.draft.selectionId
        if (!AudioOwnership.shared.acquireExclusive(token)) {
            error = "Leave your call or live room before recording a reply."
            return
        }
        val file = File(context.cacheDir, "voice-${pick.draft.selectionId}.m4a")
        var orphan: MediaRecorder? = null
        try {
            val recording = MediaRecorder().also { orphan = it }
            recording.setAudioSource(MediaRecorder.AudioSource.MIC)
            recording.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4)
            recording.setAudioEncoder(MediaRecorder.AudioEncoder.AAC)
            recording.setAudioChannels(1)
            recording.setAudioSamplingRate(44_100)
            recording.setAudioEncodingBitRate(32_000)
            recording.setMaxDuration(600_000)
            recording.setOutputFile(file.absolutePath)
            recording.setOnErrorListener { _, _, _ ->
                if (voiceTake?.token == token) {
                    cancelVoice()
                    if (owns(pick)) error = "The microphone was interrupted. Nothing was sent."
                }
            }
            recording.prepare()
            recording.start()
            voiceTake = ThreadVoiceTake(pick, file, recording, token, SystemClock.elapsedRealtime())
        } catch (_: Exception) {
            runCatching { orphan?.release() }
            AudioOwnership.shared.release(token)
            file.delete()
            error = "Couldn’t start the microphone. Nothing was sent."
        }
    }
    fun stopVoice() {
        val take = voiceTake ?: return
        if (!foreground() || !owns(take.selection)) { cancelVoice(); return }
        voiceTake = null
        voiceElapsed = 0L
        val elapsed = SystemClock.elapsedRealtime() - take.startedAt
        if (!take.finish(keep = elapsed >= 600L) || elapsed < 600L) {
            error = "The recording was too short or interrupted. Nothing was sent."
            return
        }
        job = scope.launch {
            try {
                val bytes = MediaSupport.audioToDataUrl(context, take.file).getOrThrow()
                val pick = take.selection
                val staged = pick.draft.copy(dataUrl = bytes, durationMs = elapsed.coerceIn(600L, 600_000L))
                if (!owns(pick)) return@launch
                pick.repository.stageReviewedThreadAttachment(staged, pick.epoch).getOrThrow()
                if (owns(pick)) review = ThreadAttachment(pick.copy(draft = staged), null)
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (owns(take.selection)) error = "Couldn’t save the recording. Nothing was sent." }
            finally { job = null }
        }.also { it.invokeOnCompletion { take.file.delete() } }
    }
    LaunchedEffect(voiceTake) {
        val current = voiceTake ?: return@LaunchedEffect
        while (voiceTake === current) {
            if (!owns(current.selection) || !foreground()) { cancelVoice(); break }
            voiceElapsed = SystemClock.elapsedRealtime() - current.startedAt
            if (voiceElapsed >= 590_000L) { stopVoice(); break }
            delay(150)
        }
    }
    val microphonePermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val pending = picker?.takeIf { it.microphone } ?: return@rememberLauncherForActivityResult
        if (!granted) { picker = null; error = "Microphone access is off. Nothing was recorded." }
        else scope.launch {
            repeat(12) {
                if (!owns(pending) || picker !== pending) return@launch
                if (foreground()) { startVoice(pending); return@launch }
                delay(50)
            }
            if (picker === pending) picker = null
        }
    }

    fun choose(kind: String, capture: Boolean = false, microphone: Boolean = false) {
        menu = false
        if (!canReview || !recoveryChecked || !foreground() || picker != null || review != null || job != null || voiceTake != null) return
        val signed = repository.boundThreadAttachments() ?: return
        val epoch = signed.attachmentSessionKey() ?: return
        error = null
        val pick = ThreadPick(signed, epoch, AttachmentDraft(UUID.randomUUID().toString(), roomId, kind, "", threadRootId = rootId),
            capture, microphone)
        picker = pick
        try {
            if (microphone) {
                if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) startVoice(pick)
                else microphonePermission.launch(Manifest.permission.RECORD_AUDIO)
            } else if (capture) {
                if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) openCamera(pick)
                else cameraPermission.launch(Manifest.permission.CAMERA)
            } else if (kind == "image") photo.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
            else if (kind == "audio") audio.launch(AnuxeveAudioAttachment.pickerTypes)
            else document.launch(arrayOf("application/pdf", "application/zip", "text/plain", "text/csv"))
        } catch (_: Exception) { picker = null; error = "The system picker is unavailable." }
    }
    Box {
        IconButton(enabled = valid && active && recoveryChecked && picker == null && review == null && job == null && voiceTake == null, onClick = {
            if (parked) { parked = false; recoveryTick++; recoveryChecked = false } else menu = true
        }) {
            if (job != null) CircularProgressIndicator(Modifier.size(18.dp), strokeWidth = 2.dp)
            else Icon(PulseIcons.Paperclip, contentDescription = if (parked) "Review saved thread attachment" else "Attach to thread")
        }
        DropdownMenu(expanded = menu && valid && active, onDismissRequest = { menu = false }) {
            DropdownMenuItem(text = { Text("Photo") }, onClick = { choose("image") })
            DropdownMenuItem(text = { Text("Camera") }, onClick = { choose("image", capture = true) })
            DropdownMenuItem(text = { Text("Document") }, onClick = { choose("file") })
            DropdownMenuItem(text = { Text("Audio file") }, onClick = { choose("audio") })
            DropdownMenuItem(text = { Text("Record voice note") }, onClick = { choose("audio", microphone = true) })
        }
    }
    if (voiceTake != null && valid && active) {
        val seconds = voiceElapsed / 1000L
        AlertDialog(onDismissRequest = ::cancelVoice, properties = DialogProperties(securePolicy = SecureFlagPolicy.SecureOn),
            title = { Text("Recording thread reply") },
            text = { Text(java.lang.String.format(java.util.Locale.getDefault(), "%d:%02d", seconds / 60L, seconds % 60L)) },
            confirmButton = { TextButton(onClick = ::stopVoice) { Text("Stop and review") } },
            dismissButton = { TextButton(onClick = ::cancelVoice) { Text("Discard") } })
    }
    val selected = review
    if (valid && active && selected != null && owns(selected.selection)) {
        val pick = selected.selection
        AlertDialog(
            onDismissRequest = { if (!committing) { parked = true; review = null; error = null } },
            properties = DialogProperties(securePolicy = SecureFlagPolicy.SecureOn),
            title = { Text("Send to this thread?") },
            text = {
                Column {
                    selected.preview?.let { Image(it.asImageBitmap(), "Selected photo", Modifier.heightIn(max = 160.dp)) }
                        ?: Text(pick.draft.fileName ?: when (pick.draft.kind) {
                            "audio" -> "Selected audio file"
                            "image" -> "The saved photo is unavailable."
                            else -> "Selected document"
                        })
                    pick.draft.durationMs?.let { duration ->
                        val seconds = (duration + 999L) / 1000L
                        Text(java.lang.String.format(java.util.Locale.getDefault(), "%d:%02d", seconds / 60L, seconds % 60L))
                    }
                    OutlinedTextField(value = pick.draft.caption, onValueChange = { value ->
                        val current = review?.takeIf { it.selection.draft.selectionId == pick.draft.selectionId }
                        if (current != null && owns(pick) && !committing && !captionConflict && value.length <= 2000) {
                            val draft = current.selection.draft.copy(caption = value, revision = current.selection.draft.revision + 1)
                            review = current.copy(selection = current.selection.copy(draft = draft))
                            val previous = captionSave
                            captionSave = scope.launch {
                                previous?.join()
                                if (!owns(pick) || captionConflict) return@launch
                                val saved = pick.repository.editReviewedThreadAttachment(draft, pick.epoch)
                                if (saved.isFailure && owns(pick)) {
                                    captionConflict = true
                                    error = "The saved caption changed. Close and reopen this draft to continue."
                                }
                            }
                        }
                    }, enabled = !committing && !captionConflict, label = { Text("Caption (optional)") }, maxLines = 3)
                    error?.let { Text(it) }
                }
            },
            confirmButton = {
                TextButton(enabled = !committing && !captionConflict && (pick.draft.kind != "image" || selected.preview != null), onClick = {
                    if (committing || captionConflict || !foreground() || !owns(pick)) return@TextButton
                    committing = true
                    val draft = review?.selection?.draft?.takeIf { it.selectionId == pick.draft.selectionId }
                        ?: run { committing = false; return@TextButton }
                    job = scope.launch {
                        try {
                            captionSave?.join()
                            if (captionConflict) return@launch
                            pick.repository.queuePreparedAttachment(draft, pick.epoch).getOrThrow()
                            if (owns(pick)) { review = null; error = null }
                        } catch (cancelled: CancellationException) { throw cancelled }
                        catch (_: Exception) { if (owns(pick)) error = "The attachment wasn’t queued. Your reply draft is kept." }
                        finally { job = null; committing = false }
                    }
                }) { Text(if (committing) "Saving…" else "Send") }
            },
            dismissButton = {
                TextButton(enabled = !committing && !captionConflict, onClick = {
                    if (!owns(pick) || committing || captionConflict) return@TextButton
                    committing = true
                    job = scope.launch {
                        try {
                            captionSave?.join()
                            if (captionConflict) return@launch
                            val latest = review?.selection?.draft?.takeIf { it.selectionId == pick.draft.selectionId } ?: return@launch
                            pick.repository.discardReviewedThreadAttachment(roomId, rootId, latest.selectionId, latest.revision, pick.epoch).getOrThrow()
                            if (owns(pick)) { review = null; error = null }
                        } catch (cancelled: CancellationException) { throw cancelled }
                        catch (_: Exception) { if (owns(pick)) error = "The attachment couldn’t be discarded." }
                        finally { job = null; committing = false }
                    }
                }) { Text("Discard") }
            },
        )
    } else if (valid && active && selected == null && error != null) {
        AlertDialog(onDismissRequest = { error = null }, title = { Text("Attachment unavailable") },
            text = { Text(error.orEmpty()) }, confirmButton = { TextButton(onClick = { error = null }) { Text("OK") } })
    }
}

private suspend fun photoPreview(draft: AttachmentDraft): Bitmap? {
    if (draft.kind != "image") return null
    return withContext(Dispatchers.Default) {
        val bytes = Base64.decode(draft.dataUrl.substringAfter(','), Base64.DEFAULT)
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
        require(bounds.outWidth in 1..4096 && bounds.outHeight in 1..4096)
        BitmapFactory.decodeByteArray(bytes, 0, bytes.size, BitmapFactory.Options().apply { inSampleSize = 2 })
            ?: throw IllegalArgumentException("Could not preview the selected photo.")
    }
}
