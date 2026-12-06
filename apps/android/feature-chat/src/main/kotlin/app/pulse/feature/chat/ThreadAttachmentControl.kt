package app.pulse.feature.chat

import android.Manifest
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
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
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.core.media.AnuxeveAudioAttachment
import app.pulse.domain.model.AttachmentDraft
import app.pulse.domain.repository.PulseRepository
import app.pulse.ui.PulseIcons
import app.pulse.ui.media.ImagePreparation
import app.pulse.ui.media.LocalChatPhotoQuality
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private data class ThreadPick(val repository: PulseRepository, val epoch: String, val draft: AttachmentDraft, val camera: Boolean)
private data class ThreadAttachment(val selection: ThreadPick, val preview: Bitmap?)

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
    var review by remember(repository, roomId, rootId) { mutableStateOf<ThreadAttachment?>(null) }
    var caption by remember(repository, roomId, rootId) { mutableStateOf("") }
    var job by remember(repository, roomId, rootId) { mutableStateOf<Job?>(null) }
    var committing by remember(repository, roomId, rootId) { mutableStateOf(false) }
    var error by remember(repository, roomId, rootId) { mutableStateOf<String?>(null) }

    fun foreground() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && canSend
    fun owns(pick: ThreadPick) = canReview && pick.repository.attachmentSessionKey() == pick.epoch &&
        pick.draft.conversationId == roomId && pick.draft.threadRootId == rootId

    fun removeCapture(uri: Uri?) {
        if (uri != null) runCatching { context.contentResolver.delete(uri, null, null) }
    }
    DisposableEffect(repository, roomId, rootId) {
        onDispose { removeCapture(cameraUri) }
    }
    LaunchedEffect(valid) {
        if (!valid) {
            menu = false; picker = null; review = null; caption = ""; error = null
            removeCapture(cameraUri); cameraUri = null
            job?.cancel()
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
                    val bitmap = withContext(Dispatchers.Default) {
                        val bytes = Base64.decode(data.substringAfter(','), Base64.DEFAULT)
                        BitmapFactory.decodeByteArray(bytes, 0, bytes.size,
                            BitmapFactory.Options().apply { inSampleSize = 2 })
                    } ?: throw IllegalArgumentException("Could not preview the selected photo.")
                    ThreadAttachment(pick.copy(draft = pick.draft.copy(dataUrl = data)), bitmap)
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
                if (owns(pick)) { caption = ""; review = attachment; error = null }
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { if (owns(pick)) error = "Couldn't prepare that attachment. Your reply draft is kept." }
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

    fun choose(kind: String, capture: Boolean = false) {
        menu = false
        if (!canReview || !foreground() || picker != null || review != null || job != null) return
        val signed = repository.boundThreadAttachments() ?: return
        val epoch = signed.attachmentSessionKey() ?: return
        error = null
        val pick = ThreadPick(signed, epoch, AttachmentDraft(UUID.randomUUID().toString(), roomId, kind, "", threadRootId = rootId), capture)
        picker = pick
        try {
            if (capture) {
                if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) openCamera(pick)
                else cameraPermission.launch(Manifest.permission.CAMERA)
            } else if (kind == "image") photo.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
            else if (kind == "audio") audio.launch(AnuxeveAudioAttachment.pickerTypes)
            else document.launch(arrayOf("application/pdf", "application/zip", "text/plain", "text/csv"))
        } catch (_: Exception) { picker = null; error = "The system picker is unavailable." }
    }
    Box {
        IconButton(enabled = valid && active && picker == null && review == null && job == null, onClick = { menu = true }) {
            if (job != null) CircularProgressIndicator(Modifier.size(18.dp), strokeWidth = 2.dp)
            else Icon(PulseIcons.Paperclip, contentDescription = "Attach to thread")
        }
        DropdownMenu(expanded = menu && valid && active, onDismissRequest = { menu = false }) {
            DropdownMenuItem(text = { Text("Photo") }, onClick = { choose("image") })
            DropdownMenuItem(text = { Text("Camera") }, onClick = { choose("image", capture = true) })
            DropdownMenuItem(text = { Text("Document") }, onClick = { choose("file") })
            DropdownMenuItem(text = { Text("Audio file") }, onClick = { choose("audio") })
        }
    }
    val selected = review
    if (valid && active && selected != null && owns(selected.selection)) {
        val pick = selected.selection
        AlertDialog(
            onDismissRequest = { if (!committing) { review = null; error = null } },
            properties = DialogProperties(securePolicy = SecureFlagPolicy.SecureOn),
            title = { Text("Send to this thread?") },
            text = {
                Column {
                    selected.preview?.let { Image(it.asImageBitmap(), "Selected photo", Modifier.heightIn(max = 160.dp)) }
                        ?: Text(pick.draft.fileName ?: if (pick.draft.kind == "audio") "Selected audio file" else "Selected document")
                    pick.draft.durationMs?.let { duration ->
                        val seconds = (duration + 999L) / 1000L
                        Text(java.lang.String.format(java.util.Locale.getDefault(), "%d:%02d", seconds / 60L, seconds % 60L))
                    }
                    OutlinedTextField(value = caption, onValueChange = { if (it.length <= 2000) caption = it },
                        enabled = !committing, label = { Text("Caption (optional)") }, maxLines = 3)
                    error?.let { Text(it) }
                }
            },
            confirmButton = {
                TextButton(enabled = !committing, onClick = {
                    if (committing || !foreground() || !owns(pick)) return@TextButton
                    committing = true
                    val draft = pick.draft.copy(caption = caption)
                    job = scope.launch {
                        try {
                            pick.repository.queuePreparedAttachment(draft, pick.epoch).getOrThrow()
                            if (owns(pick)) { review = null; caption = ""; error = null }
                        } catch (cancelled: CancellationException) { throw cancelled }
                        catch (_: Exception) { if (owns(pick)) error = "The attachment wasn’t queued. Your reply draft is kept." }
                        finally { job = null; committing = false }
                    }
                }) { Text(if (committing) "Saving…" else "Send") }
            },
            dismissButton = { TextButton(enabled = !committing, onClick = { review = null; error = null }) { Text("Cancel") } },
        )
    } else if (valid && active && selected == null && error != null) {
        AlertDialog(onDismissRequest = { error = null }, title = { Text("Attachment unavailable") },
            text = { Text(error.orEmpty()) }, confirmButton = { TextButton(onClick = { error = null }) { Text("OK") } })
    }
}
