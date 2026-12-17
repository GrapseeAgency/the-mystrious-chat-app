package app.pulse.android

import android.content.Context
import android.content.pm.PackageManager
import android.graphics.BitmapFactory
import android.util.AtomicFile
import android.util.Base64
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import app.pulse.feature.stories.PhotoFilter
import app.pulse.feature.stories.PhotoSticker
import app.pulse.feature.stories.StickerPlacement
import app.pulse.feature.stories.StoryMedia
import app.pulse.feature.stories.renderStoryFilter
import java.io.DataInputStream
import java.io.DataOutputStream
import java.io.File
import java.text.DateFormat
import java.util.Date
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

private const val MAX_LOCAL_STORIES = 12
private const val MAX_CAPTION = 280
private const val MAX_JPEG = 3 * 1024 * 1024
private const val FORMAT = 0x4C535431 // Local Story photo format, v1.
private const val SUFFIX = ".photo"
private val storyDisk = Mutex()

private data class LocalStory(val id: String, val createdAt: Long, val caption: String)
private data class PhotoDraft(
    val original: String,
    val filter: PhotoFilter = PhotoFilter.ORIGINAL,
    val sticker: PhotoSticker = PhotoSticker.NONE,
)
private data class DraftPrint(val draft: PhotoDraft, val jpeg: ByteArray, val image: ImageBitmap)
private data class OpenStory(val entry: LocalStory, val image: ImageBitmap)

/** Only the demo package uses this bounded, device-private folder. The selected
 * copy is committed atomically without modifying the gallery or any Room schema. */
private class LocalStoryStore(context: Context) {
    private val directory = File(context.noBackupFilesDir, "offline-photo-stories-v1")

    init {
        check(context.packageName in setOf("app.pulse.chat.demo", "app.pulse.chat.demo.debug"))
        check(context.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET) == PackageManager.PERMISSION_DENIED)
    }

    private suspend fun <T> onDisk(operation: () -> T): T = withContext(Dispatchers.IO) {
        storyDisk.withLock {
            ensureActive()
            check(directory.isDirectory || directory.mkdirs()) { "Local photo storage unavailable." }
            operation()
        }
    }

    private fun validId(id: String) = runCatching { UUID.fromString(id).toString() == id }.getOrDefault(false)

    private fun photo(id: String): File {
        require(validId(id))
        return File(directory, id + SUFFIX)
    }

    private fun entries(): List<File> = checkNotNull(directory.listFiles()).filter {
        it.isFile && it.name.endsWith(SUFFIX) && validId(it.name.removeSuffix(SUFFIX))
    }

    private fun <T> read(file: File, next: (LocalStory, Int, DataInputStream) -> T): T {
        require(file.length() in 18L..(MAX_JPEG + 1_024L))
        return DataInputStream(AtomicFile(file).openRead().buffered()).use { input ->
            check(input.readInt() == FORMAT)
            val entry = LocalStory(file.name.removeSuffix(SUFFIX), input.readLong(), input.readUTF())
            val length = input.readInt()
            require(entry.caption.length <= MAX_CAPTION && length in 4..MAX_JPEG && input.available() == length)
            next(entry, length, input)
        }
    }

    suspend fun list(): List<LocalStory> = onDisk {
        entries().mapNotNull { file -> runCatching { read(file) { entry, _, _ -> entry } }.getOrNull() }
            .sortedWith(compareByDescending<LocalStory> { it.createdAt }.thenBy { it.id })
    }

    suspend fun load(expected: LocalStory): ByteArray = onDisk {
        read(photo(expected.id)) { entry, bytes, input ->
            check(entry == expected)
            ByteArray(bytes).also { input.readFully(it) }
        }
    }

    suspend fun save(jpeg: ByteArray, caption: String): LocalStory = onDisk {
        require(jpeg.size in 4..MAX_JPEG && caption.length <= MAX_CAPTION)
        check(entries().size < MAX_LOCAL_STORIES)
        val entry = LocalStory(UUID.randomUUID().toString(), System.currentTimeMillis(), caption)
        val path = photo(entry.id)
        check(!path.exists())
        val file = AtomicFile(path)
        val stream = file.startWrite()
        try {
            // AtomicFile owns and closes this stream; do not close the wrapper first.
            val writer = DataOutputStream(stream)
            writer.writeInt(FORMAT)
            writer.writeLong(entry.createdAt)
            writer.writeUTF(entry.caption)
            writer.writeInt(jpeg.size)
            writer.write(jpeg)
            writer.flush()
            file.finishWrite(stream)
        } catch (failure: Exception) {
            file.failWrite(stream)
            throw failure
        }
        check(read(path) { stored, size, _ -> stored == entry && size == jpeg.size })
        entry
    }

    suspend fun delete(expected: LocalStory) = onDisk {
        val path = photo(expected.id)
        check(read(path) { entry, _, _ -> entry == expected })
        AtomicFile(path).delete()
        check(!path.exists())
    }
}

private fun renderJpeg(jpeg: ByteArray): ImageBitmap {
    require(jpeg.size in 4..MAX_JPEG)
    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size, bounds)
    require(bounds.outMimeType == "image/jpeg" && bounds.outWidth in 1..1280 && bounds.outHeight in 1..1280)
    return checkNotNull(BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size)).asImageBitmap()
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun OfflineStoryStudio(close: () -> Unit) {
    val context = LocalContext.current.applicationContext
    val store = remember(context) { LocalStoryStore(context) }
    val scope = rememberCoroutineScope()
    var entries by remember { mutableStateOf<List<LocalStory>?>(null) }
    var draft by remember { mutableStateOf<PhotoDraft?>(null) }
    var print by remember { mutableStateOf<DraftPrint?>(null) }
    var caption by remember { mutableStateOf("") }
    var viewing by remember { mutableStateOf<OpenStory?>(null) }
    var removal by remember { mutableStateOf<LocalStory?>(null) }
    var closingDraft by remember { mutableStateOf(false) }
    var working by remember { mutableStateOf(false) }
    var feedback by remember { mutableStateOf<String?>(null) }
    var renderError by remember { mutableStateOf<String?>(null) }

    fun refresh() {
        if (working) return
        working = true
        scope.launch {
            try {
                entries = store.list()
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { feedback = "Couldn’t open local photo storage." }
            finally { working = false }
        }
    }
    LaunchedEffect(store) { refresh() }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null && !working && viewing == null && (entries?.size ?: MAX_LOCAL_STORIES) < MAX_LOCAL_STORIES) {
            working = true
            feedback = null
            scope.launch {
                try {
                    val source = StoryMedia.imageToDataUrl(context, uri).getOrThrow()
                    ensureActive()
                    draft = PhotoDraft(source)
                } catch (cancelled: CancellationException) { throw cancelled }
                catch (_: Exception) { feedback = "Couldn’t open that photo. Your current draft is unchanged." }
                finally { working = false }
            }
        }
    }

    LaunchedEffect(draft) {
        val exact = draft
        print = null
        renderError = null
        if (exact == null) return@LaunchedEffect
        try {
            val composed = renderStoryFilter(exact.original, exact.filter, exact.sticker, StickerPlacement())
            val finished = withContext(Dispatchers.Default) {
                val prefix = "data:image/jpeg;base64,"
                require(composed.startsWith(prefix) && composed.length <= prefix.length + 4 * ((MAX_JPEG + 2) / 3))
                val jpeg = Base64.decode(composed.removePrefix(prefix), Base64.DEFAULT)
                DraftPrint(exact, jpeg, renderJpeg(jpeg))
            }
            ensureActive()
            if (draft === exact) print = finished
        } catch (cancelled: CancellationException) { throw cancelled }
        catch (_: Exception) {
            if (draft === exact) renderError = "Couldn’t preview this edit. Choose another filter or photo."
        }
    }

    fun requestClose() {
        if (working) return
        if (draft == null) close() else closingDraft = true
    }

    Dialog(onDismissRequest = ::requestClose, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()
                .verticalScroll(rememberScrollState()).padding(horizontal = 20.dp, vertical = 12.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                    Text("Local Stories", style = MaterialTheme.typography.headlineSmall)
                    TextButton(onClick = ::requestClose, enabled = !working) { Text("Close") }
                }
                Text("Only on this device. These photos are not posted, sent, or synced.",
                    style = MaterialTheme.typography.bodyMedium)
                if (working) Text("Working on this device…", style = MaterialTheme.typography.bodySmall)
                feedback?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
                val open = viewing
                if (open != null) {
                    TextButton(onClick = { viewing = null; feedback = null }, enabled = !working) { Text("Back to local photos") }
                    StoryPhoto(open.image, "Saved local story photo")
                    if (open.entry.caption.isNotBlank()) Text(open.entry.caption)
                    Text(localStoryDate(open.entry), style = MaterialTheme.typography.bodySmall)
                    TextButton(onClick = { if (viewing === open) removal = open.entry }, enabled = !working) {
                        Text("Remove local photo", color = MaterialTheme.colorScheme.error)
                    }
                } else {
                    val saved = entries
                    if (saved == null) {
                        TextButton(onClick = ::refresh, enabled = !working) { Text("Read local photos") }
                    } else {
                        val exact = draft
                        Button(onClick = {
                            picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
                        }, enabled = !working && saved.size < MAX_LOCAL_STORIES) {
                            Text(if (exact == null) "Choose a photo" else "Choose another photo")
                        }
                        if (saved.size >= MAX_LOCAL_STORIES) Text("Your $MAX_LOCAL_STORIES-photo local shelf is full. Remove a saved photo first.")
                        if (exact != null) {
                            val reviewed = print?.takeIf { it.draft === exact }
                            Text("Photo draft", style = MaterialTheme.typography.titleMedium)
                            if (reviewed != null) StoryPhoto(reviewed.image, "Actual local photo preview")
                            else Text(renderError ?: "Preparing the photo preview…")
                            Text("Filter", style = MaterialTheme.typography.labelLarge)
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                PhotoFilter.entries.forEach { filter ->
                                    FilterChip(selected = exact.filter == filter, onClick = {
                                        if (!working && draft === exact) draft = exact.copy(filter = filter)
                                    }, enabled = !working, label = { Text(filter.label) })
                                }
                            }
                            Text("Sticker", style = MaterialTheme.typography.labelLarge)
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                PhotoSticker.entries.forEach { sticker ->
                                    FilterChip(selected = exact.sticker == sticker, onClick = {
                                        if (!working && draft === exact) draft = exact.copy(sticker = sticker)
                                    }, enabled = !working, label = { Text(sticker.label) })
                                }
                            }
                            OutlinedTextField(caption, { if (!working && it.length <= MAX_CAPTION) caption = it },
                                modifier = Modifier.fillMaxWidth(), enabled = !working, label = { Text("Caption (optional)") },
                                minLines = 2, maxLines = 5, supportingText = { Text("${caption.length} / $MAX_CAPTION") })
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                Button(enabled = reviewed != null && !working && saved.size < MAX_LOCAL_STORIES, onClick = {
                                    if (working || reviewed == null || print !== reviewed || draft !== reviewed.draft) return@Button
                                    val chosenCaption = caption
                                    working = true; feedback = null
                                    scope.launch {
                                        try {
                                            val entry = store.save(reviewed.jpeg, chosenCaption)
                                            entries = (listOf(entry) + saved).distinctBy { it.id }
                                            if (draft === reviewed.draft) { draft = null; caption = "" }
                                            viewing = OpenStory(entry, reviewed.image)
                                            feedback = "Saved only on this device."
                                        } catch (cancelled: CancellationException) { throw cancelled }
                                        catch (_: Exception) { feedback = "Couldn’t confirm the save. Reopen Local Stories to check before retrying." }
                                        finally { working = false }
                                    }
                                }) { Text("Save to this device") }
                                TextButton(onClick = { if (draft === exact) { draft = null; caption = "" } }, enabled = !working) {
                                    Text("Discard draft")
                                }
                            }
                        }
                        Text("Saved photos", style = MaterialTheme.typography.titleMedium)
                        if (saved.isEmpty()) Text("No local photos yet.")
                        if (draft != null && saved.isNotEmpty()) Text("Save or discard this draft to open a saved photo.")
                        saved.forEach { entry ->
                            TextButton(enabled = !working && draft == null, onClick = {
                                if (working || draft != null) return@TextButton
                                working = true; feedback = null
                                scope.launch {
                                    try {
                                        val stored = store.load(entry)
                                        val bitmap = withContext(Dispatchers.Default) { renderJpeg(stored) }
                                        ensureActive()
                                        viewing = OpenStory(entry, bitmap)
                                    } catch (cancelled: CancellationException) { throw cancelled }
                                    catch (_: Exception) { feedback = "Couldn’t open this saved local photo." }
                                    finally { working = false }
                                }
                            }) { Text(entry.caption.takeIf(String::isNotBlank)?.take(64) ?: localStoryDate(entry)) }
                        }
                    }
                }
            }
        }
    }
    if (closingDraft) AlertDialog(
        onDismissRequest = { closingDraft = false },
        title = { Text("Discard this unsaved photo?") },
        text = { Text("The draft is not saved. Photos already saved on this device stay here.") },
        confirmButton = { TextButton(onClick = { closingDraft = false; close() }) { Text("Discard and close") } },
        dismissButton = { TextButton(onClick = { closingDraft = false }) { Text("Keep editing") } },
    )
    removal?.let { reviewed ->
        fun cancel() { if (removal === reviewed) removal = null }
        AlertDialog(onDismissRequest = ::cancel, title = { Text("Remove this local photo?") },
            text = { Text("Only the copy saved in Local Stories is removed. The original gallery photo is not changed.") },
            confirmButton = { TextButton(onClick = confirm@{
                if (removal !== reviewed || working || viewing?.entry != reviewed) return@confirm
                cancel()
                working = true; feedback = null
                scope.launch {
                    try {
                        store.delete(reviewed)
                        entries = entries.orEmpty().filterNot { it.id == reviewed.id }
                        if (viewing?.entry == reviewed) viewing = null
                        feedback = "The local copy was removed."
                    } catch (cancelled: CancellationException) { throw cancelled }
                    catch (_: Exception) { feedback = "Couldn’t confirm removal of the local copy." }
                    finally { working = false }
                }
            }) { Text("Remove") } },
            dismissButton = { TextButton(onClick = ::cancel) { Text("Keep photo") } },
        )
    }
}

@Composable
private fun StoryPhoto(image: ImageBitmap, description: String) {
    Image(image, contentDescription = description, modifier = Modifier.fillMaxWidth().heightIn(max = 392.dp),
        contentScale = ContentScale.Fit)
}

private fun localStoryDate(entry: LocalStory): String =
    DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(entry.createdAt))
