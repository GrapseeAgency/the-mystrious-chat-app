package app.pulse.android

import android.content.Context
import android.content.pm.PackageManager
import android.util.AtomicFile
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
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
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import app.pulse.feature.stories.StoryComposerVideoPreview
import app.pulse.feature.stories.StoryMedia
import app.pulse.feature.stories.StoryVideoStickerPositions
import app.pulse.feature.stories.VideoStoryFilterSelector
import app.pulse.feature.stories.storySoundtrackChoices
import app.pulse.protocol.StoryVideoSticker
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

private const val VIDEO_LIMIT = 10 * 1024 * 1024
private const val SHELF_LIMIT = 6
private const val CAPTION_LIMIT = 280
private const val VIDEO_FORMAT = 0x4c565331
private val filters = listOf("original", "warm", "cool", "mono")
private val stickers = listOf("none", "star", "heart", "moon")
private val tracks = storySoundtrackChoices(2)
private val mediaDisk = Mutex()

private data class LocalVideoEdit(
    val caption: String = "", val filter: String = "original", val sticker: String = "none", val track: String = "none",
) {
    fun checked(): LocalVideoEdit = apply {
        require(caption.length <= CAPTION_LIMIT && filter in filters && track in tracks)
        require(sticker == StoryVideoSticker.style(StoryVideoSticker.design(sticker), StoryVideoSticker.placement(sticker)))
    }
}
private data class LocalVideoEntry(val id: String, val createdAt: Long, val edit: LocalVideoEdit)
private class DraftVideo(val bytes: ByteArray, val visit: String = UUID.randomUUID().toString())
private class SavedVideo(val entry: LocalVideoEntry, val bytes: ByteArray)

/** Distinct from both connected upload and the offline photo shelf. The source
 * gallery URI is read once via user selection, never retained or modified. */
private class LocalVideoShelf(context: Context) {
    private val dir = File(context.noBackupFilesDir, "offline-video-stories-v1")
    init {
        check(context.packageName in setOf("app.pulse.chat.demo", "app.pulse.chat.demo.debug"))
        check(context.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET) == PackageManager.PERMISSION_DENIED)
    }

    private suspend fun <T> privateDisk(block: () -> T): T = withContext(Dispatchers.IO) {
        mediaDisk.withLock {
            ensureActive()
            check(dir.isDirectory || dir.mkdirs())
            block()
        }
    }

    private fun canonicalId(id: String): Boolean = runCatching { UUID.fromString(id).toString() == id }.getOrDefault(false)

    private fun mediaPath(id: String): File {
        require(canonicalId(id))
        return File(dir, "$id.clip")
    }

    private fun clipIds(): List<String> = checkNotNull(dir.list()).map { it.removeSuffix(".bak") }
        .filter { it.endsWith(".clip") }.map { it.removeSuffix(".clip") }.filter(::canonicalId).distinct()

    private fun <T> decode(id: String, complete: (LocalVideoEntry, Int, DataInputStream) -> T): T =
        DataInputStream(AtomicFile(mediaPath(id)).openRead().buffered()).use { input ->
            require(input.available() in 20..(VIDEO_LIMIT + 1_024))
            check(input.readInt() == VIDEO_FORMAT)
            val time = input.readLong()
            val edit = LocalVideoEdit(input.readUTF(), input.readUTF(), input.readUTF(), input.readUTF()).checked()
            val size = input.readInt()
            require(size in 1..VIDEO_LIMIT && input.available() == size)
            complete(LocalVideoEntry(id, time, edit), size, input)
        }

    suspend fun load(): List<LocalVideoEntry> = privateDisk {
        clipIds().mapNotNull { id -> runCatching { decode(id) { entry, _, _ -> entry } }.getOrNull() }
            .sortedWith(compareByDescending<LocalVideoEntry> { it.createdAt }.thenBy { it.id })
    }

    suspend fun open(expected: LocalVideoEntry): SavedVideo = privateDisk {
        decode(expected.id) { stored, size, input ->
            check(stored == expected)
            SavedVideo(stored, ByteArray(size).also { input.readFully(it) })
        }
    }

    suspend fun save(clip: DraftVideo, exact: LocalVideoEdit): LocalVideoEntry = privateDisk {
        require(clip.bytes.size in 1..VIDEO_LIMIT)
        check(clipIds().size < SHELF_LIMIT)
        val entry = LocalVideoEntry(UUID.randomUUID().toString(), System.currentTimeMillis(), exact.checked())
        val file = mediaPath(entry.id)
        check(!file.exists() && !File(file.path + ".bak").exists())
        val target = AtomicFile(file)
        val stream = target.startWrite()
        try {
            val encoder = DataOutputStream(stream)
            encoder.writeInt(VIDEO_FORMAT)
            encoder.writeLong(entry.createdAt)
            encoder.writeUTF(entry.edit.caption)
            encoder.writeUTF(entry.edit.filter)
            encoder.writeUTF(entry.edit.sticker)
            encoder.writeUTF(entry.edit.track)
            encoder.writeInt(clip.bytes.size)
            encoder.write(clip.bytes)
            encoder.flush()
            target.finishWrite(stream)
        } catch (failure: Exception) {
            target.failWrite(stream)
            throw failure
        }
        check(decode(entry.id) { stored, length, input ->
            if (stored != entry || length != clip.bytes.size) return@decode false
            val buffer = ByteArray(64 * 1024)
            var offset = 0
            while (offset < length) {
                val count = minOf(buffer.size, length - offset)
                input.readFully(buffer, 0, count)
                for (i in 0 until count) if (buffer[i] != clip.bytes[offset + i]) return@decode false
                offset += count
            }
            true
        })
        entry
    }

    suspend fun remove(reviewed: LocalVideoEntry) = privateDisk {
        check(decode(reviewed.id) { stored, _, _ -> stored == reviewed })
        val file = mediaPath(reviewed.id)
        AtomicFile(file).delete()
        check(!file.exists() && !File(file.path + ".bak").exists() && !File(file.path + ".new").exists())
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun OfflineVideoStoryStudio(back: () -> Unit) {
    val context = LocalContext.current.applicationContext
    val store = remember(context) { LocalVideoShelf(context) }
    val scope = rememberCoroutineScope()
    var shelf by remember { mutableStateOf<List<LocalVideoEntry>?>(null) }
    var draft by remember { mutableStateOf<DraftVideo?>(null) }
    var edit by remember { mutableStateOf(LocalVideoEdit()) }
    var opened by remember { mutableStateOf<SavedVideo?>(null) }
    var busy by remember { mutableStateOf(false) }
    var pickerOpen by remember { mutableStateOf(false) }
    var discardCheck by remember { mutableStateOf<DraftVideo?>(null) }
    var removeCheck by remember { mutableStateOf<SavedVideo?>(null) }
    var notice by remember { mutableStateOf<String?>(null) }

    fun loadShelf() {
        if (busy) return
        busy = true; notice = null
        scope.launch {
            try { shelf = store.load() }
            catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { notice = "Couldn’t read local videos." }
            finally { busy = false }
        }
    }
    LaunchedEffect(store) { loadShelf() }

    val choose = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        val picking = pickerOpen
        pickerOpen = false
        if (!picking || uri == null || busy || opened != null || (shelf?.size ?: SHELF_LIMIT) >= SHELF_LIMIT) return@rememberLauncherForActivityResult
        busy = true; notice = null
        scope.launch {
            try {
                val bytes = StoryMedia.videoBytes(context, uri)
                ensureActive()
                draft = DraftVideo(bytes)
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { notice = "Choose a playable MP4 up to 10 MiB that’s available on this device. Your current draft is unchanged." }
            finally { busy = false }
        }
    }

    fun requestBack() {
        if (busy || pickerOpen) return
        val from = draft
        when {
            from != null -> discardCheck = from
            opened != null -> { opened = null; notice = null }
            else -> back()
        }
    }

    Dialog(onDismissRequest = ::requestBack, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()
                .verticalScroll(rememberScrollState()).padding(horizontal = 20.dp, vertical = 12.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("Local Story videos", style = MaterialTheme.typography.headlineSmall)
                    TextButton(onClick = ::requestBack, enabled = !busy && !pickerOpen) { Text("Back") }
                }
                Text("Only on this device. Edits play here; no posting, syncing, or replacement of the gallery file.")
                if (busy) Text("Working on this device…")
                notice?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
                val available = shelf
                val saved = opened
                val staged = draft
                when {
                    saved != null -> {
                        if (removeCheck == null && !busy) {
                            LocalVideoPreview(saved.entry.id, saved.bytes, saved.entry.edit) {
                                opened === saved && removeCheck == null && !busy
                            }
                        }
                        if (saved.entry.edit.caption.isNotBlank()) Text(saved.entry.edit.caption)
                        Text(localVideoDate(saved.entry), style = MaterialTheme.typography.bodySmall)
                        TextButton(onClick = {
                            if (opened === saved && !busy) removeCheck = saved
                        }, enabled = !busy) { Text("Remove local video", color = MaterialTheme.colorScheme.error) }
                    }
                    available == null -> {
                        if (!busy) TextButton(onClick = ::loadShelf) { Text("Read again") }
                    }
                    else -> {
                        val editing = !busy && !pickerOpen && discardCheck == null && removeCheck == null
                        Button(onClick = {
                            if (!editing || busy || pickerOpen || opened != null || shelf !== available || available.size >= SHELF_LIMIT) return@Button
                            pickerOpen = true
                            try { choose.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.VideoOnly)) }
                            catch (_: Exception) { pickerOpen = false; notice = "Couldn’t open the Android video picker." }
                        }, enabled = editing && available.size < SHELF_LIMIT) {
                            Text(if (staged == null) "Choose an MP4" else "Choose another MP4")
                        }
                        if (available.size >= SHELF_LIMIT) Text("Remove a saved video before adding another. The local shelf holds up to $SHELF_LIMIT videos.")
                        if (staged != null) {
                            val reviewed = edit
                            fun current() = draft === staged && !busy && !pickerOpen && discardCheck == null
                            fun update(value: LocalVideoEdit) { if (current()) edit = value }
                            Text("Video draft", style = MaterialTheme.typography.titleMedium)
                            if (editing) LocalVideoPreview(staged.visit, staged.bytes, reviewed) {
                                current() && edit.filter == reviewed.filter && edit.sticker == reviewed.sticker && edit.track == reviewed.track
                            }
                            Text("Filter", style = MaterialTheme.typography.labelLarge)
                            VideoStoryFilterSelector(reviewed.filter, editing) { update(edit.copy(filter = it)) }
                            Text("Sticker", style = MaterialTheme.typography.labelLarge)
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                stickers.forEach { sticker ->
                                    FilterChip(selected = StoryVideoSticker.design(reviewed.sticker) == sticker,
                                        onClick = {
                                            update(edit.copy(sticker = StoryVideoSticker.style(sticker, StoryVideoSticker.placement(edit.sticker))))
                                        }, enabled = editing, label = { Text(sticker.replaceFirstChar { it.uppercase() }) })
                                }
                            }
                            StoryVideoStickerPositions(reviewed.sticker, supported = true, enabled = editing) { update(edit.copy(sticker = it)) }
                            Text("Original soundtrack", style = MaterialTheme.typography.labelLarge)
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                tracks.forEach { track ->
                                    FilterChip(selected = reviewed.track == track, onClick = { update(edit.copy(track = track)) },
                                        enabled = editing, label = { Text(if (track == "none") "No music" else track.replaceFirstChar { it.uppercase() }) })
                                }
                            }
                            OutlinedTextField(reviewed.caption, { value ->
                                if (value.length <= CAPTION_LIMIT) update(edit.copy(caption = value))
                            }, label = { Text("Caption (optional)") }, minLines = 2, maxLines = 5, enabled = editing, modifier = Modifier.fillMaxWidth())
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                Button(onClick = commit@{
                                    if (!current() || edit !== reviewed || shelf !== available || available.size >= SHELF_LIMIT) return@commit
                                    busy = true; notice = null
                                    scope.launch {
                                        try {
                                            val stored = store.save(staged, reviewed)
                                            shelf = (listOf(stored) + available).distinctBy { it.id }
                                            if (draft === staged) { draft = null; edit = LocalVideoEdit() }
                                            opened = SavedVideo(stored, staged.bytes)
                                            notice = "Saved only on this device."
                                        } catch (cancelled: CancellationException) { throw cancelled }
                                        catch (_: Exception) { notice = "Couldn’t confirm the save. Reopen Local Story videos to check before retrying." }
                                        finally { busy = false }
                                    }
                                }, enabled = editing && available.size < SHELF_LIMIT) { Text("Save video to this device") }
                                TextButton(onClick = { if (current()) discardCheck = staged }, enabled = editing) { Text("Discard draft") }
                            }
                        }
                        Text("Saved videos", style = MaterialTheme.typography.titleMedium)
                        if (available.isEmpty()) Text("No local videos yet.")
                        if (staged != null && available.isNotEmpty()) Text("Save or discard this draft to open a saved video.")
                        available.forEach { entry ->
                            TextButton(onClick = {
                                if (busy || pickerOpen || draft != null || opened != null || shelf !== available) return@TextButton
                                busy = true; notice = null
                                scope.launch {
                                    try { opened = store.open(entry) }
                                    catch (cancelled: CancellationException) { throw cancelled }
                                    catch (_: Exception) { notice = "Couldn’t open this saved video." }
                                    finally { busy = false }
                                }
                            }, enabled = editing && staged == null) {
                                Text(entry.edit.caption.takeIf { it.isNotBlank() }?.take(64) ?: localVideoDate(entry))
                            }
                        }
                    }
                }
            }
        }
    }
    discardCheck?.let { reviewed ->
        fun cancel() { if (discardCheck === reviewed) discardCheck = null }
        AlertDialog(onDismissRequest = ::cancel, title = { Text("Discard this unsaved video?") },
            text = { Text("Your saved videos and original gallery file stay here.") },
            confirmButton = { TextButton(onClick = {
                if (draft === reviewed && discardCheck === reviewed && !busy) {
                    cancel(); draft = null; edit = LocalVideoEdit()
                }
            }) { Text("Discard draft") } }, dismissButton = { TextButton(onClick = ::cancel) { Text("Keep editing") } })
    }
    removeCheck?.let { reviewed ->
        fun cancel() { if (removeCheck === reviewed) removeCheck = null }
        AlertDialog(onDismissRequest = ::cancel, title = { Text("Remove this local video?") },
            text = { Text("Only the saved copy is removed. The original gallery video is not changed.") },
            confirmButton = { TextButton(onClick = confirm@{
                if (removeCheck !== reviewed || opened !== reviewed || busy) return@confirm
                cancel(); busy = true; notice = null
                scope.launch {
                    try {
                        store.remove(reviewed.entry)
                        shelf = shelf.orEmpty().filter { it.id != reviewed.entry.id }
                        if (opened === reviewed) opened = null
                        notice = "The local video copy was removed."
                    } catch (cancelled: CancellationException) { throw cancelled }
                    catch (_: Exception) { notice = "Couldn’t confirm removal." }
                    finally { busy = false }
                }
            }) { Text("Remove copy") } }, dismissButton = { TextButton(onClick = ::cancel) { Text("Keep video") } })
    }
}

@Composable
private fun LocalVideoPreview(visit: String, bytes: ByteArray, edit: LocalVideoEdit, owns: () -> Boolean) {
    key(visit, edit.filter, edit.sticker, edit.track) {
        Surface(color = Color(0xff171923), shape = MaterialTheme.shapes.medium) {
            StoryComposerVideoPreview(
                // This existing API consumes the value only as a playback identity.
                uploadedPath = "offline-clip-$visit", bytes = bytes,
                filter = edit.filter, sticker = edit.sticker, soundtrack = edit.track,
                enabled = true, owns = owns, soundPreviewAllowed = true,
                modifier = Modifier.fillMaxWidth().height(319.dp),
            )
        }
    }
}

private fun localVideoDate(entry: LocalVideoEntry): String =
    DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(entry.createdAt))
