package app.pulse.android

import android.content.Context
import android.content.pm.PackageManager
import android.graphics.BitmapFactory
import android.util.AtomicFile
import android.util.Base64
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.android.mirror.mirrorProfileUriToDataUrl
import app.pulse.core.media.PulseMedia
import java.io.DataInputStream
import java.io.DataOutputStream
import java.io.File
import java.security.MessageDigest
import java.util.concurrent.atomic.AtomicInteger
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

private const val COVER_MAGIC = 0x4c434f31 // LCO1
private const val MAX_COVER_BYTES = 3_375_000
private const val JPEG_DATA_URL = "data:image/jpeg;base64,"
private val coverDisk = Mutex()
private data class CoverReceipt(val revision: Long, val digest: String?)
private data class CoverRecord(val receipt: CoverReceipt, val jpeg: ByteArray?)
private data class CoverSnapshot(val receipt: CoverReceipt, val bitmap: ImageBitmap?)
private data class CoverPhoto(val jpeg: ByteArray, val bitmap: ImageBitmap)
private class CoverChanged : Exception()
private class CoverWriteNotStarted : Exception()

/** Single commit point. Leaving first revokes; a write that has already started settles atomically. */
private class CoverWritePermit {
    private val state = AtomicInteger(0)
    fun revoke() { state.compareAndSet(0, 2) }
    fun beginWrite(): Boolean = state.compareAndSet(0, 1)
}

private fun coverDigest(jpeg: ByteArray): String =
    MessageDigest.getInstance("SHA-256").digest(jpeg).joinToString("") { "%02x".format(it) }

private fun decodeCover(jpeg: ByteArray): ImageBitmap {
    require(jpeg.size in 4..MAX_COVER_BYTES)
    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size, bounds)
    require(bounds.outMimeType == "image/jpeg" &&
        bounds.outWidth in 2..PulseMedia.MAX_IMAGE_DIMENSION_PX &&
        bounds.outHeight >= 1 && bounds.outWidth.toLong() == 2L * bounds.outHeight)
    return checkNotNull(BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size)).asImageBitmap()
}

/** One installation-private slot, independent of the compatible v1 name/bio/preferences file. */
private class DeviceCoverStore(context: Context) {
    private val file = File(context.noBackupFilesDir, "offline-profile-cover-v1.media")
    init {
        check(context.packageName in setOf("app.pulse.chat.demo", "app.pulse.chat.demo.debug"))
        check(context.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET) == PackageManager.PERMISSION_DENIED)
    }

    private fun readNow(): CoverRecord {
        if (!file.exists() && !File(file.path + ".bak").exists()) {
            return CoverRecord(CoverReceipt(0, null), null)
        }
        return DataInputStream(AtomicFile(file).openRead().buffered()).use { input ->
            check(input.readInt() == COVER_MAGIC)
            val revision = input.readLong()
            val length = input.readInt()
            check(revision in 1L until Long.MAX_VALUE && (length == 0 || length in 4..MAX_COVER_BYTES))
            val jpeg = if (length == 0) null else ByteArray(length).also { input.readFully(it) }
            check(input.read() == -1)
            CoverRecord(CoverReceipt(revision, jpeg?.let(::coverDigest)), jpeg)
        }
    }

    suspend fun read(): CoverSnapshot = withContext(Dispatchers.IO) {
        coverDisk.withLock {
            ensureActive()
            val record = readNow()
            CoverSnapshot(record.receipt, record.jpeg?.let(::decodeCover))
        }
    }


    suspend fun replace(
        expected: CoverReceipt,
        photo: CoverPhoto?,
        permit: CoverWritePermit,
        stillReviewed: () -> Boolean,
    ): CoverSnapshot = withContext(Dispatchers.IO) {
        coverDisk.withLock {
            ensureActive()
            if (readNow().receipt != expected) throw CoverChanged()
            if (photo == null) check(expected.digest != null)
            check(expected.revision < Long.MAX_VALUE - 1)
            val receipt = CoverReceipt(expected.revision + 1, photo?.jpeg?.let(::coverDigest))
            // The GUI may have lost ownership while this coroutine waited for coverDisk.
            val authorized = withContext(Dispatchers.Main.immediate) { stillReviewed() }
            ensureActive()
            if (!authorized || !permit.beginWrite()) throw CoverWriteNotStarted()
            val target = AtomicFile(file)
            val stream = target.startWrite()
            try {
                val output = DataOutputStream(stream)
                output.writeInt(COVER_MAGIC)
                output.writeLong(receipt.revision)
                // An empty record removes the previous image atomically; it retains no photo bytes.
                output.writeInt(photo?.jpeg?.size ?: 0)
                photo?.jpeg?.let { output.write(it) }
                output.flush()
                target.finishWrite(stream)
            } catch (error: Exception) {
                target.failWrite(stream)
                throw error
            }
            val settled = readNow()
            check(settled.receipt == receipt)
            check(if (photo == null) settled.jpeg == null else settled.jpeg?.contentEquals(photo.jpeg) == true)
            CoverSnapshot(settled.receipt, photo?.bitmap)
        }
    }
}

private sealed interface CoverReview {
    val expected: CoverReceipt
    class Picking(override val expected: CoverReceipt) : CoverReview
    class Photo(override val expected: CoverReceipt, val photo: CoverPhoto) : CoverReview
    class Removal(override val expected: CoverReceipt) : CoverReview
}

internal class OfflineCoverControls(
    val bitmap: ImageBitmap?,
    val preview: Boolean,
    val blocksOtherActions: Boolean,
    val otherActionsAllowed: () -> Boolean,
    val pick: (() -> Unit)?,
    val remove: (() -> Unit)?,
    val feedback: @Composable () -> Unit,
)

/** Uses the platform picker, not an account route, and never retains a URI permission. */
@Composable
internal fun rememberOfflineProfileCover(eligible: Boolean, onEnterCover: () -> Boolean): OfflineCoverControls {
    val context = LocalContext.current.applicationContext
    val store = remember(context) { DeviceCoverStore(context) }
    val scope = rememberCoroutineScope()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val state by lifecycle.currentStateFlow.collectAsState()
    val resumed = state.isAtLeast(Lifecycle.State.RESUMED)
    val allowed by rememberUpdatedState(eligible)
    val beforeCover by rememberUpdatedState(onEnterCover)
    var saved by remember(store) { mutableStateOf<CoverSnapshot?>(null) }
    var pending by remember(store) { mutableStateOf<CoverReview?>(null) }
    // Keep the outstanding picker lease even when invalidated, so its late result cannot attach to a newer pick.
    var systemPicker by remember(store) { mutableStateOf<CoverReview.Picking?>(null) }
    var preparation by remember(store) { mutableStateOf<Job?>(null) }
    var reading by remember(store) { mutableStateOf(true) }
    var committing by remember(store) { mutableStateOf(false) }
    var writePermit by remember(store) { mutableStateOf<CoverWritePermit?>(null) }
    var note by remember(store) { mutableStateOf<String?>(null) }

    suspend fun load() {
        try {
            saved = store.read()
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            saved = null
            note = "Couldn’t read your saved cover."
        } finally {
            reading = false
        }
    }

    LaunchedEffect(store) { load() }
    SideEffect { if (!eligible) writePermit?.revoke() }
    DisposableEffect(store, lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) writePermit?.revoke()
        }
        lifecycle.addObserver(observer)
        onDispose {
            writePermit?.revoke()
            lifecycle.removeObserver(observer)
        }
    }
    LaunchedEffect(eligible) {
        if (!eligible) {
            pending = null
            preparation?.cancel()
            preparation = null
        }
    }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        val issued = systemPicker
        systemPicker = null
        if (issued != null && pending === issued) {
            if (uri == null || !allowed || saved?.receipt != issued.expected) {
                pending = null
            } else {
                preparation = scope.launch {
                    try {
                        val data = mirrorProfileUriToDataUrl(context, uri, cover = true)
                        val photo = withContext(Dispatchers.Default) {
                            require(data.startsWith(JPEG_DATA_URL) &&
                                data.length <= JPEG_DATA_URL.length + ((MAX_COVER_BYTES + 2) / 3) * 4)
                            val jpeg = Base64.decode(data.substring(JPEG_DATA_URL.length), Base64.NO_WRAP)
                            CoverPhoto(jpeg, decodeCover(jpeg))
                        }
                        if (allowed && pending === issued && saved?.receipt == issued.expected) {
                            pending = CoverReview.Photo(issued.expected, photo)
                        }
                    } catch (cancelled: CancellationException) {
                        throw cancelled
                    } catch (_: Exception) {
                        if (allowed && pending === issued) {
                            note = "Couldn’t open that photo. Choose one available on this device."
                        }
                    } finally {
                        if (pending === issued) pending = null
                    }
                }
            }
        }
    }

    fun canAct() = allowed && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && !reading && !committing
    fun choose() {
        if (!canAct() || pending != null || systemPicker != null) return
        val current = saved?.receipt ?: return
        if (!beforeCover()) return
        note = null
        val review = CoverReview.Picking(current)
        pending = review
        systemPicker = review
        try {
            picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
        } catch (_: Exception) {
            systemPicker = null
            pending = null
            note = "The system photo picker is unavailable."
        }
    }
    fun reviewRemoval() {
        if (!canAct() || pending != null) return
        val expected = saved?.receipt?.takeIf { it.digest != null } ?: return
        if (!beforeCover()) return
        note = null
        pending = CoverReview.Removal(expected)
    }
    fun cancel(review: CoverReview) {
        if (pending !== review || committing) return
        pending = null
        preparation?.cancel()
        preparation = null
    }
    fun commit(review: CoverReview, photo: CoverPhoto?) {
        if (!canAct() || pending !== review || saved?.receipt != review.expected) return
        val permit = CoverWritePermit()
        writePermit = permit
        committing = true
        note = null
        scope.launch {
            try {
                saved = store.replace(review.expected, photo, permit) {
                    allowed && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                        pending === review && saved?.receipt == review.expected && writePermit === permit
                }
                note = if (photo == null) "Local cover removed." else "Cover saved on this device."
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: CoverWriteNotStarted) {
                note = "The cover wasn’t changed."
            } catch (_: CoverChanged) {
                load()
                if (saved != null) note = "Your saved cover changed. Review it before trying again."
            } catch (_: Exception) {
                // Do not claim that the older cover is still saved after an uncertain atomic write.
                saved = null
                note = "Couldn’t confirm the cover change. Read your saved cover before trying again."
            } finally {
                permit.revoke()
                if (writePermit === permit) writePermit = null
                if (pending === review) pending = null
                committing = false
            }
        }
    }

    val review = pending.takeIf { eligible }
    val staged = review as? CoverReview.Photo
    val removing = review as? CoverReview.Removal
    BackHandler(enabled = eligible && resumed && review != null && !committing && systemPicker == null) {
        review?.let(::cancel)
    }
    if (removing != null) {
        AlertDialog(
            onDismissRequest = { cancel(removing) },
            title = { Text("Remove your cover photo?") },
            text = { Text("Your profile will show its time-based sky. The original photo stays in your gallery.") },
            confirmButton = {
                TextButton(enabled = !committing && resumed, onClick = { commit(removing, null) }) { Text("Remove cover") }
            },
            dismissButton = {
                TextButton(enabled = !committing, onClick = { cancel(removing) }) { Text("Keep photo") }
            },
        )
    }
    val ready = eligible && resumed && !reading && !committing && review == null && systemPicker == null && saved != null
    return OfflineCoverControls(
        bitmap = staged?.photo?.bitmap ?: saved?.bitmap,
        preview = staged != null,
        blocksOtherActions = review != null || committing,
        otherActionsAllowed = { pending == null && !committing },
        pick = if (ready) ::choose else null,
        remove = if (ready && saved?.bitmap != null) ::reviewRemoval else null,
        feedback = {
            if (eligible && (note != null || staged != null || (review is CoverReview.Picking && systemPicker == null) || reading)) {
                Column(Modifier.padding(top = 8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    if (reading) Text("Reading your cover on this device…", style = MaterialTheme.typography.bodySmall)
                    if (review is CoverReview.Picking && systemPicker == null) {
                        Text("Preparing cover…", style = MaterialTheme.typography.bodySmall)
                        TextButton(onClick = { cancel(review) }) { Text("Cancel") }
                    }
                    if (staged != null) {
                        Text("Cover preview · not saved yet", style = MaterialTheme.typography.labelMedium)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            TextButton(enabled = !committing && resumed, onClick = { commit(staged, staged.photo) }) {
                                Text("Save cover")
                            }
                            TextButton(enabled = !committing, onClick = { cancel(staged) }) { Text("Cancel") }
                        }
                    }
                    note?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
                    if (saved == null && !reading && !committing) {
                        TextButton(enabled = resumed, onClick = {
                            if (canAct() && saved == null) {
                                reading = true
                                note = null
                                scope.launch { load() }
                            }
                        }) { Text("Read saved cover") }
                    }
                }
            }
        },
    )
}
