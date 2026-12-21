package app.pulse.android

import android.content.Context
import android.content.pm.PackageManager
import android.graphics.BitmapFactory
import android.util.AtomicFile
import android.util.Base64
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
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
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import app.pulse.ui.pulseAuthoredChromeDp
import app.pulse.feature.stories.PhotoFilter
import app.pulse.feature.stories.PhotoSticker
import app.pulse.feature.stories.StickerPlacement
import app.pulse.feature.stories.StoryAudioPrivacy
import app.pulse.feature.stories.StoryMedia
import app.pulse.feature.stories.StoryMusicPreview
import app.pulse.feature.stories.rememberStoryAudioPrivacy
import app.pulse.feature.stories.storySoundtrackChoices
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
private const val PHOTO_V1 = 0x4C535431 // Original records without a soundtrack.
private const val PHOTO_V2 = 0x4C535432 // Adds a bounded built-in soundtrack id.
private const val MAX_LOCAL_STARS_IN_LINK = 6
private const val LINK_FORMAT = 0x4C534B31 // Local Starlink format, v1.
private const val SUFFIX = ".photo"
private val storyDisk = Mutex()
private val localStoryTracks = storySoundtrackChoices(2)
private val localTrackSyntax = Regex("[a-z][a-z0-9_]{0,15}")

private data class LocalStory(val id: String, val createdAt: Long, val caption: String, val soundtrack: String)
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
            val format = input.readInt()
            require(format == PHOTO_V1 || format == PHOTO_V2)
            val created = input.readLong()
            val caption = input.readUTF()
            val soundtrack = if (format == PHOTO_V2) input.readUTF() else "none"
            require(localTrackSyntax.matches(soundtrack))
            val entry = LocalStory(file.name.removeSuffix(SUFFIX), created, caption, soundtrack)
            val length = input.readInt()
            require(entry.caption.length <= MAX_CAPTION && length in 4..MAX_JPEG && input.available() == length)
            next(entry, length, input)
        }
    }

    suspend fun list(): List<LocalStory> = onDisk {
        entries().mapNotNull { file -> runCatching { read(file) { entry, _, _ -> entry } }.getOrNull() }
            .sortedWith(compareByDescending<LocalStory> { it.createdAt }.thenBy { it.id })
    }

    private fun constellationFile() = File(directory, "constellation-v1.links")

    private fun readConstellation(): List<String> {
        val path = constellationFile()
        // AtomicFile may still have an old complete .bak after an interrupted write.
        if (!path.exists() && !File(path.path + ".bak").exists()) return emptyList()
        return DataInputStream(AtomicFile(path).openRead().buffered()).use { input ->
            check(input.readInt() == LINK_FORMAT)
            val count = input.readUnsignedByte()
            require(count in 2..MAX_LOCAL_STARS_IN_LINK)
            val ids = List(count) { UUID(input.readLong(), input.readLong()).toString() }
            check(ids.distinct().size == count && input.read() == -1)
            ids
        }
    }

    suspend fun loadConstellation(): List<String> = onDisk { readConstellation() }

    /** Edit the exact reviewed graph, never another capability or the photo files.
     * UUID edges are private references only; opening a photo always rechecks the saved entry. */
    suspend fun replaceConstellation(expected: List<String>, next: List<LocalStory>): List<String> = onDisk {
        check(readConstellation() == expected)
        require(next.isEmpty() || next.size in 2..MAX_LOCAL_STARS_IN_LINK)
        val ids = next.map { it.id }
        require(ids.distinct().size == ids.size)
        for (reviewed in next) {
            check(read(photo(reviewed.id)) { stored, _, _ -> stored == reviewed })
        }

        val path = constellationFile()
        val file = AtomicFile(path)
        if (ids.isEmpty()) {
            file.delete()
            check(!path.exists() && !File(path.path + ".bak").exists() && !File(path.path + ".new").exists())
        } else {
            val stream = file.startWrite()
            try {
                val output = DataOutputStream(stream)
                output.writeInt(LINK_FORMAT)
                output.writeByte(ids.size)
                for (id in ids) {
                    val uuid = UUID.fromString(id)
                    output.writeLong(uuid.mostSignificantBits)
                    output.writeLong(uuid.leastSignificantBits)
                }
                output.flush()
                file.finishWrite(stream)
            } catch (failure: Exception) {
                file.failWrite(stream)
                throw failure
            }
        }
        check(readConstellation() == ids)
        ids
    }

    suspend fun load(expected: LocalStory): ByteArray = onDisk {
        read(photo(expected.id)) { entry, bytes, input ->
            check(entry == expected)
            ByteArray(bytes).also { input.readFully(it) }
        }
    }

    suspend fun save(jpeg: ByteArray, caption: String, soundtrack: String): LocalStory = onDisk {
        require(jpeg.size in 4..MAX_JPEG && caption.length <= MAX_CAPTION && soundtrack in localStoryTracks)
        check(entries().size < MAX_LOCAL_STORIES)
        val entry = LocalStory(UUID.randomUUID().toString(), System.currentTimeMillis(), caption, soundtrack)
        val path = photo(entry.id)
        check(!path.exists())
        val file = AtomicFile(path)
        val stream = file.startWrite()
        try {
            // AtomicFile owns and closes this stream; do not close the wrapper first.
            val writer = DataOutputStream(stream)
            writer.writeInt(PHOTO_V2)
            writer.writeLong(entry.createdAt)
            writer.writeUTF(entry.caption)
            writer.writeUTF(entry.soundtrack)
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
    val audio = rememberStoryAudioPrivacy()
    val scope = rememberCoroutineScope()
    var entries by remember { mutableStateOf<List<LocalStory>?>(null) }
    var draft by remember { mutableStateOf<PhotoDraft?>(null) }
    var print by remember { mutableStateOf<DraftPrint?>(null) }
    var caption by remember { mutableStateOf("") }
    var soundtrack by remember { mutableStateOf("none") }
    var viewing by remember { mutableStateOf<OpenStory?>(null) }
    var removal by remember { mutableStateOf<LocalStory?>(null) }
    var closingDraft by remember { mutableStateOf(false) }
    var starlinkOpen by remember { mutableStateOf(false) }
    var videosOpen by remember { mutableStateOf(false) }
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
        if (uri != null && !working && !starlinkOpen && !videosOpen && viewing == null && (entries?.size ?: MAX_LOCAL_STORIES) < MAX_LOCAL_STORIES) {
            working = true
            feedback = null
            scope.launch {
                try {
                    val source = StoryMedia.imageToDataUrl(context, uri).getOrThrow()
                    ensureActive()
                    audio.stopPreview()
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

    if (videosOpen) {
        OfflineVideoStoryStudio(back = { videosOpen = false })
        return
    }
    if (starlinkOpen) {
        LocalStarlinkStudio(store, entries.orEmpty(), audio, back = { starlinkOpen = false })
        return
    }

    fun requestClose() {
        if (working) return
        audio.stopPreview()
        if (draft == null) close() else closingDraft = true
    }

    Dialog(onDismissRequest = ::requestClose, properties = DialogProperties(usePlatformDefaultWidth = false, decorFitsSystemWindows = false)) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            OfflineStudioViewport {
                FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween,
                    verticalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(4f))) {
                    Text("Local Stories", Modifier.align(Alignment.CenterVertically), style = MaterialTheme.typography.headlineSmall)
                    TextButton(onClick = ::requestClose, enabled = !working, modifier = Modifier.align(Alignment.CenterVertically)) { Text("Close") }
                }
                Text("Only on this device. These photos are not posted, sent, or synced.",
                    style = MaterialTheme.typography.bodyMedium)
                if (working) Text("Working on this device…", style = MaterialTheme.typography.bodySmall)
                feedback?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
                val open = viewing
                if (open != null) {
                    TextButton(onClick = { audio.stopPreview(); viewing = null; feedback = null }, enabled = !working) { Text("Back to local photos") }
                    StoryPhoto(open.image, "Saved local story photo")
                    if (open.entry.caption.isNotBlank()) Text(open.entry.caption)
                    Text(localStoryDate(open.entry), style = MaterialTheme.typography.bodySmall)
                    if (!working && removal == null) LocalSavedStoryMusic(open.entry, audio) {
                        viewing === open && !working && !starlinkOpen && removal == null
                    }
                    TextButton(onClick = {
                        if (viewing === open && !working) { audio.stopPreview(); removal = open.entry }
                    }, enabled = !working) {
                        Text("Remove local photo", color = MaterialTheme.colorScheme.error)
                    }
                } else {
                    val saved = entries
                    if (saved == null) {
                        TextButton(onClick = ::refresh, enabled = !working) { Text("Read local photos") }
                    } else {
                        val exact = draft
                        Button(onClick = {
                            audio.stopPreview()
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
                                        if (!working && draft === exact && exact.filter != filter) {
                                            audio.stopPreview(); draft = exact.copy(filter = filter)
                                        }
                                    }, enabled = !working, label = { Text(filter.label) })
                                }
                            }
                            Text("Sticker", style = MaterialTheme.typography.labelLarge)
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                PhotoSticker.entries.forEach { sticker ->
                                    FilterChip(selected = exact.sticker == sticker, onClick = {
                                        if (!working && draft === exact && exact.sticker != sticker) {
                                            audio.stopPreview(); draft = exact.copy(sticker = sticker)
                                        }
                                    }, enabled = !working, label = { Text(sticker.label) })
                                }
                            }
                            val track = soundtrack
                            Text("Local soundtrack", style = MaterialTheme.typography.labelLarge)
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                localStoryTracks.forEach { candidate ->
                                    FilterChip(selected = track == candidate, onClick = {
                                        if (!working && draft === exact && soundtrack != candidate) {
                                            audio.stopPreview(); soundtrack = candidate
                                        }
                                    }, enabled = !working, label = { Text(localTrackLabel(candidate)) })
                                }
                            }
                            if (reviewed != null && track != "none" && !working && !closingDraft) {
                                StoryMusicPreview(track, audioPrivacy = audio, draftPlaybackAllowed = {
                                    draft === exact && print === reviewed && soundtrack == track && !working && !closingDraft
                                })
                            }
                            OutlinedTextField(caption, { if (!working && it.length <= MAX_CAPTION) caption = it },
                                modifier = Modifier.fillMaxWidth(), enabled = !working, label = { Text("Caption (optional)") },
                                minLines = 2, maxLines = 5, supportingText = { Text("${caption.length} / $MAX_CAPTION") })
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                Button(enabled = reviewed != null && !working && saved.size < MAX_LOCAL_STORIES, onClick = {
                                    if (working || reviewed == null || print !== reviewed || draft !== reviewed.draft || soundtrack != track) return@Button
                                    val chosenCaption = caption
                                    val chosenTrack = track
                                    audio.stopPreview()
                                    working = true; feedback = null
                                    scope.launch {
                                        try {
                                            val entry = store.save(reviewed.jpeg, chosenCaption, chosenTrack)
                                            entries = (listOf(entry) + saved).distinctBy { it.id }
                                            if (draft === reviewed.draft) { draft = null; caption = ""; soundtrack = "none" }
                                            viewing = OpenStory(entry, reviewed.image)
                                            feedback = "Saved only on this device."
                                        } catch (cancelled: CancellationException) { throw cancelled }
                                        catch (_: Exception) { feedback = "Couldn’t confirm the save. Reopen Local Stories to check before retrying." }
                                        finally { working = false }
                                    }
                                }) { Text("Save to this device") }
                                TextButton(onClick = {
                                    if (draft === exact && !working) { audio.stopPreview(); draft = null; caption = ""; soundtrack = "none" }
                                }, enabled = !working) {
                                    Text("Discard draft")
                                }
                            }
                        }
                        TextButton(enabled = !working && exact == null, onClick = {
                            if (!working && draft == null && viewing == null) starlinkOpen = true
                        }) { Text("Open Local Starlink") }
                        TextButton(enabled = !working && exact == null, onClick = {
                            if (!working && draft == null && viewing == null) { audio.stopPreview(); videosOpen = true }
                        }) { Text("Open Local Story videos") }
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

/** All local studios use their real safe area and IME instead of a fixed keyboard spacer. */
@Composable
internal fun OfflineStudioViewport(
    horizontalGutter: Float = 20f,
    verticalGutter: Float = 12f,
    itemGap: Float = 12f,
    content: @Composable ColumnScope.() -> Unit,
) {
    BoxWithConstraints(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime)),
        contentAlignment = Alignment.TopCenter) {
        val side = minOf(pulseAuthoredChromeDp(horizontalGutter), maxWidth / 8)
        Column(Modifier.widthIn(max = pulseAuthoredChromeDp(440f)).fillMaxWidth()
            .verticalScroll(rememberScrollState()).padding(horizontal = side, vertical = pulseAuthoredChromeDp(verticalGutter)),
            verticalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(itemGap)), content = content)
    }
}

@Composable
private fun StoryPhoto(image: ImageBitmap, description: String) {
    Image(image, contentDescription = description, modifier = Modifier.fillMaxWidth().heightIn(max = pulseAuthoredChromeDp(392f)),
        contentScale = ContentScale.Fit)
}

private fun localStoryDate(entry: LocalStory): String =
    DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(entry.createdAt))

private fun localStarLabel(entry: LocalStory) =
    entry.caption.takeIf(String::isNotBlank)?.take(55) ?: localStoryDate(entry)

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun LocalStarlinkStudio(store: LocalStoryStore, photos: List<LocalStory>, audio: StoryAudioPrivacy, back: () -> Unit) {
    val photosById = remember(photos) { photos.associateBy { it.id } }
    val scope = rememberCoroutineScope()
    var saved by remember { mutableStateOf<List<String>?>(null) }
    var draft by remember { mutableStateOf<List<String>?>(null) }
    var selectedId by remember { mutableStateOf<String?>(null) }
    var openPhoto by remember { mutableStateOf<OpenStory?>(null) }
    var photoFailed by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }
    var notice by remember { mutableStateOf<String?>(null) }
    var confirmDiscard by remember { mutableStateOf(false) }
    var confirmRemove by remember { mutableStateOf<List<String>?>(null) }
    val live = saved.orEmpty().mapNotNull(photosById::get)
    val current = selectedId?.let { id -> live.firstOrNull { it.id == id } } ?: live.firstOrNull()

    fun readSaved() {
        if (busy) return
        busy = true; notice = null
        scope.launch {
            try {
                saved = store.loadConstellation()
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { notice = "Couldn’t read your local constellation. No links were changed." }
            finally { busy = false }
        }
    }
    LaunchedEffect(store) { readSaved() }

    LaunchedEffect(current, draft == null) {
        openPhoto = null; photoFailed = null
        val entry = current ?: return@LaunchedEffect
        if (draft != null) return@LaunchedEffect
        try {
            val jpeg = store.load(entry)
            val image = withContext(Dispatchers.Default) { renderJpeg(jpeg) }
            ensureActive()
            openPhoto = OpenStory(entry, image)
        } catch (cancelled: CancellationException) { throw cancelled }
        catch (_: Exception) {
            photoFailed = entry.id
        }
    }

    fun requestBack() {
        if (busy) return
        audio.stopPreview()
        val edit = draft
        if (edit == null) back()
        else if (edit != live.map { it.id }) confirmDiscard = true
        else draft = null
    }

    fun selectStar(id: String) {
        if (busy || draft != null || id == current?.id || live.none { it.id == id }) return
        audio.stopPreview()
        selectedId = id
    }

    fun saveLinks(expected: List<String>, reviewed: List<LocalStory>, removing: Boolean) {
        if (busy || saved !== expected) return
        busy = true; notice = null
        scope.launch {
            try {
                saved = store.replaceConstellation(expected, reviewed)
                selectedId = reviewed.firstOrNull()?.id
                draft = null
                notice = if (removing) "Only the constellation was removed. Your photos are still saved."
                    else "Constellation saved only on this device."
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) {
                notice = "Couldn’t confirm this change. Reopen Local Starlink to check the saved links."
            } finally { busy = false }
        }
    }

    Dialog(onDismissRequest = ::requestBack, properties = DialogProperties(usePlatformDefaultWidth = false, decorFitsSystemWindows = false)) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            OfflineStudioViewport {
                FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween,
                    verticalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(4f))) {
                    Text("Local Starlink", Modifier.align(Alignment.CenterVertically), style = MaterialTheme.typography.headlineSmall)
                    TextButton(onClick = ::requestBack, enabled = !busy, modifier = Modifier.align(Alignment.CenterVertically)) {
                        Text(if (draft == null) "Back" else "Cancel editing")
                    }
                }
                Text("Link photos you saved on this device. This constellation isn’t shared.")
                notice?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
                val committed = saved
                val edit = draft
                if (committed == null) {
                    if (busy) Text("Reading your saved links…")
                    else TextButton(onClick = ::readSaved) { Text("Read again") }
                } else if (edit != null) {
                    val reviewed = edit.mapNotNull(photosById::get)
                    Text("Choose 2–$MAX_LOCAL_STARS_IN_LINK photos.", style = MaterialTheme.typography.bodyMedium)
                    if (reviewed.isNotEmpty()) {
                        ConstellationMap(reviewed, selectedId = null, onSelect = null, enabled = false)
                    }
                    reviewed.forEachIndexed { index, entry ->
                        Text("Star ${index + 1}: ${localStarLabel(entry)}", style = MaterialTheme.typography.titleSmall)
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                            fun shift(to: Int) {
                                if (!busy && draft === edit && to in edit.indices && edit.getOrNull(index) == entry.id) {
                                    draft = edit.toMutableList().apply { add(to, removeAt(index)) }
                                }
                            }
                            TextButton(onClick = { shift(index - 1) }, enabled = !busy && index > 0,
                                modifier = Modifier.semantics { contentDescription = "Move star ${index + 1} earlier" }) { Text("Earlier") }
                            TextButton(onClick = { shift(index + 1) }, enabled = !busy && index < reviewed.lastIndex,
                                modifier = Modifier.semantics { contentDescription = "Move star ${index + 1} later" }) { Text("Later") }
                            TextButton(onClick = {
                                if (!busy && draft === edit) draft = edit.filterNot { it == entry.id }
                            }, enabled = !busy, modifier = Modifier.semantics { contentDescription = "Unlink star ${index + 1}" }) { Text("Unlink") }
                        }
                    }
                    Text("Available photos", style = MaterialTheme.typography.titleMedium)
                    photos.filterNot { it.id in edit }.forEach { entry ->
                        TextButton(onClick = {
                            if (!busy && draft === edit && edit.size < MAX_LOCAL_STARS_IN_LINK) draft = edit + entry.id
                        }, enabled = !busy && edit.size < MAX_LOCAL_STARS_IN_LINK) {
                            Text("Add ${localStarLabel(entry)}")
                        }
                    }
                    Button(onClick = {
                        if (draft === edit && reviewed.size == edit.size && edit.size in 2..MAX_LOCAL_STARS_IN_LINK) {
                            saveLinks(committed, reviewed, removing = false)
                        }
                    }, enabled = !busy && reviewed.size == edit.size && edit.size in 2..MAX_LOCAL_STARS_IN_LINK && edit != committed) {
                        Text("Save links on this device")
                    }
                } else {
                    if (committed.size != live.size) Text("Some linked photos are no longer on this device.")
                    if (current == null) {
                        Text(if (committed.isEmpty()) "No local constellation yet." else "None of these linked photos are available.")
                    } else {
                        val index = live.indexOf(current)
                        ConstellationMap(live, selectedId = current.id, onSelect = ::selectStar, enabled = !busy)
                        Text("Star ${index + 1} of ${live.size}", style = MaterialTheme.typography.labelLarge)
                        val image = openPhoto?.takeIf { it.entry == current }
                        when {
                            image != null -> StoryPhoto(image.image, "Photo at star ${index + 1}")
                            photoFailed == current.id -> Text("This linked photo couldn’t be opened.")
                            else -> Text("Opening this photo…")
                        }
                        if (image != null && current.caption.isNotBlank()) Text(current.caption)
                        if (image != null && !busy && confirmRemove == null) LocalSavedStoryMusic(current, audio) {
                            (selectedId ?: live.firstOrNull()?.id) == current.id && openPhoto === image &&
                                draft == null && !busy && confirmRemove == null
                        }
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            TextButton(onClick = { live.getOrNull(index - 1)?.let { selectStar(it.id) } },
                                enabled = !busy && index > 0) { Text("Previous star") }
                            TextButton(onClick = { live.getOrNull(index + 1)?.let { selectStar(it.id) } },
                                enabled = !busy && index < live.lastIndex) { Text("Next star") }
                        }
                    }
                    if (photos.size < 2) Text("Save at least two local photos to make a constellation.")
                    TextButton(onClick = {
                        if (!busy && saved === committed) { audio.stopPreview(); draft = live.map { it.id }; notice = null }
                    }, enabled = !busy && photos.size >= 2) {
                        Text(if (committed.isEmpty()) "Make a constellation" else "Edit links")
                    }
                    if (committed.isNotEmpty()) {
                        TextButton(onClick = {
                            if (!busy && saved === committed) { audio.stopPreview(); confirmRemove = committed }
                        }, enabled = !busy) {
                            Text("Remove constellation", color = MaterialTheme.colorScheme.error)
                        }
                    }
                }
            }
        }
    }
    if (confirmDiscard) AlertDialog(
        onDismissRequest = { confirmDiscard = false },
        title = { Text("Discard these unsaved links?") },
        text = { Text("Your saved constellation and photos stay as they are.") },
        confirmButton = { TextButton(onClick = { confirmDiscard = false; draft = null }) { Text("Discard links") } },
        dismissButton = { TextButton(onClick = { confirmDiscard = false }) { Text("Keep editing") } },
    )
    confirmRemove?.let { reviewed ->
        fun cancel() { if (confirmRemove === reviewed) confirmRemove = null }
        AlertDialog(onDismissRequest = ::cancel, title = { Text("Remove this local constellation?") },
            text = { Text("Only the links are removed. Every local photo stays saved.") },
            confirmButton = { TextButton(onClick = {
                if (confirmRemove === reviewed && saved === reviewed && !busy) {
                    cancel()
                    saveLinks(reviewed, emptyList(), removing = true)
                }
            }) { Text("Remove links") } },
            dismissButton = { TextButton(onClick = ::cancel) { Text("Keep constellation") } },
        )
    }
}

@Composable
private fun ConstellationMap(
    stories: List<LocalStory>, selectedId: String?, onSelect: ((String) -> Unit)?, enabled: Boolean,
) {
    // Adjacent stars alternate rows so their full 48dp targets remain distinct.
    val heights = remember { listOf(42, 115, 44, 113, 39, 113) }
    val line = MaterialTheme.colorScheme.outline
    val dim = MaterialTheme.colorScheme.secondary
    val accent = MaterialTheme.colorScheme.primary
    val dawn = MaterialTheme.colorScheme.tertiaryContainer
    val night = MaterialTheme.colorScheme.surfaceContainerHigh
    val shape = RoundedCornerShape(pulseAuthoredChromeDp(24f))
    val rtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val diameter = 48.dp
    val minWidth = if (stories.size <= 2) diameter else diameter + diameter * ((stories.size - 1) / 2f)
    // Geometry is logical. The explicitly drawn connector still needs the same RTL transform as the hit boxes.
    BoxWithConstraints(Modifier.fillMaxWidth().clip(shape)) {
        val mapWidth = maxOf(maxWidth, minWidth)
        val span = (mapWidth - diameter).coerceAtLeast(0.dp)
        val mapHeight = maxOf(pulseAuthoredChromeDp(155f), 150.dp)
        fun x(index: Int) = span * (if (stories.size > 1) index.toFloat() / (stories.size - 1) else .5f)
        fun y(index: Int) = mapHeight * (heights[index] / 155f)
        Box(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState())) {
            Box(Modifier.width(mapWidth).height(mapHeight).background(Brush.verticalGradient(listOf(night, dawn)))) {
                Canvas(Modifier.fillMaxSize()) {
                    fun point(index: Int): Offset {
                        val logicalX = (x(index) + diameter / 2).toPx()
                        return Offset(if (rtl) size.width - logicalX else logicalX, y(index).toPx())
                    }
                    for (index in 1..stories.lastIndex) {
                        drawLine(line, point(index - 1), point(index), strokeWidth = 1.dp.toPx())
                    }
                    listOf(.16f to .20f, .33f to .72f, .58f to .24f, .81f to .74f, .89f to .21f).forEachIndexed { i, (hx, hy) ->
                        drawCircle(dim.copy(alpha = if (i % 2 == 0) .58f else .40f), (1 + i % 2).dp.toPx(), Offset(size.width * hx, size.height * hy))
                    }
                }
                stories.forEachIndexed { index, story ->
                    val selected = selectedId == story.id
                    val at = Modifier.offset(x(index), y(index) - diameter / 2).size(diameter)
                    val label = "Star ${index + 1}, ${localStarLabel(story)}"
                    val labelColor = if (selected) MaterialTheme.colorScheme.onPrimary else MaterialTheme.colorScheme.onSurface
                    val fill = if (selected) accent else MaterialTheme.colorScheme.surface
                    if (onSelect == null) {
                        Surface(modifier = at, shape = CircleShape, color = fill) {
                            Box(contentAlignment = Alignment.Center) { Text("${index + 1}", color = labelColor) }
                        }
                    } else {
                        Surface(onClick = { onSelect(story.id) }, enabled = enabled, shape = CircleShape, color = fill,
                            modifier = at.semantics {
                                contentDescription = label
                                this.selected = selected
                            },
                        ) {
                            Box(contentAlignment = Alignment.Center) { Text("${index + 1}", color = labelColor) }
                        }
                    }
                }
            }
        }
    }
}

private fun localTrackLabel(track: String): String =
    if (track == "none") "No music" else track.replaceFirstChar { it.uppercase() }

@Composable
private fun LocalSavedStoryMusic(story: LocalStory, audio: StoryAudioPrivacy, allowed: () -> Boolean) {
    when (story.soundtrack) {
        "none" -> Unit
        in localStoryTracks -> key(story.id, story.soundtrack) {
            Text(localTrackLabel(story.soundtrack), style = MaterialTheme.typography.titleSmall)
            StoryMusicPreview(story.soundtrack, audioPrivacy = audio, playbackAllowed = allowed)
        }
        else -> Text("The saved soundtrack is no longer included. This photo is still available.")
    }
}
