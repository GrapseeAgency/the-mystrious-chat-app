package app.pulse.android.mirror

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.PrivateScenePackReceipt
import app.pulse.protocol.PrivateScenePackWrite
import java.security.MessageDigest
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlin.math.roundToInt

private const val PackLimit = 1_536
private data class PrivateScenePack(
    val setting: String, val atmosphere: String, val wash: Int, val washOpacity: Int,
    val marks: List<Paint>,
) {
    data class Paint(val stroke: String, val x: Int, val y: Int, val diameter: Int,
                     val color: Int, val opacity: Int, val depth: Int)
}

private class ScenePackFormat(message: String) : Exception(message)

/** A bounded grammar, never a general JSON/ZIP/URL decoder or renderer input. */
private fun parseScenePack(text: String): PrivateScenePack {
    fun reject(message: String): Nothing = throw ScenePackFormat(message)
    fun problem(line: Int): Nothing = reject("Check the format on line $line.")
    if (text.length > PackLimit) reject("A scene pack can be at most 1,536 ASCII characters.")
    val clean = text.replace("\r\n", "\n").removeSuffix("\n")
    if (clean.any { it != '\n' && it !in ' '..'~' }) reject("Use ASCII text and ordinary spaces.")
    val lines = clean.split('\n')
    if (lines.size !in 4..11) reject("Use three header lines followed by one to eight paint lines.")
    if (lines[0] != "ANUXEVE-SCENE/1") problem(1)
    fun fields(index: Int, count: Int): List<String> {
        if (lines[index].length > 80) problem(index + 1)
        val result = lines[index].split(' ')
        if (result.size != count || result.any { it.isEmpty() }) problem(index + 1)
        return result
    }
    fun number(token: String, low: Int, high: Int, line: Int): Int {
        if (token.length !in 1..4 || token.any { it !in '0'..'9' } || (token.length > 1 && token[0] == '0')) problem(line)
        return token.toIntOrNull()?.takeIf { it in low..high } ?: problem(line)
    }
    fun color(token: String, line: Int): Int {
        if (token.length != 6 || token.any { it !in 'a'..'f' && it !in '0'..'9' }) problem(line)
        return token.toIntOrNull(16) ?: problem(line)
    }
    val world = fields(1, 3)
    if (world[0] != "world" || world[1] !in listOf("classic", "forest", "ocean", "city") ||
        world[2] !in listOf("natural", "mist", "honey", "moonlit")) problem(2)
    val wash = fields(2, 3)
    if (wash[0] != "wash") problem(3)
    val washColor = color(wash[1], 3)
    val washOpacity = number(wash[2], 0, 30, 3)
    val decor = (3 until lines.size).map { index ->
        val line = index + 1
        val tokens = fields(index, 8)
        if (tokens[0] != "paint" || tokens[1] !in listOf("halo", "ridge", "ribbon", "stars")) problem(line)
        PrivateScenePack.Paint(tokens[1], number(tokens[2], 0, 1_000, line), number(tokens[3], 0, 1_000, line),
            number(tokens[4], 15, 300, line), color(tokens[5], line), number(tokens[6], 5, 65, line),
            number(tokens[7], 0, 2, line))
    }
    return PrivateScenePack(world[1], world[2], washColor, washOpacity, decor.sortedBy { it.depth })
}

private fun PrivateScenePack.canonicalRecipe(): String = buildString {
    fun rgb(value: Int) = value.toString(16).padStart(6, '0')
    appendLine("ANUXEVE-SCENE/1")
    appendLine("world $setting $atmosphere")
    appendLine("wash " + rgb(wash) + " " + washOpacity)
    marks.sortedBy { it.depth }.forEach { paint ->
        appendLine("paint ${paint.stroke} ${paint.x} ${paint.y} ${paint.diameter} " +
            "${rgb(paint.color)} ${paint.opacity} ${paint.depth}")
    }
}

private fun checkedPackReceipt(receipt: PrivateScenePackReceipt, owner: String): PrivateScenePackReceipt {
    receipt.confirmed(owner)
    receipt.pack?.let { pack ->
        require(parseScenePack(pack.recipe).canonicalRecipe() == pack.recipe)
        val digest = MessageDigest.getInstance("SHA-256").digest(pack.recipe.toByteArray(Charsets.US_ASCII))
            .joinToString("") { (it.toInt() and 255).toString(16).padStart(2, '0') }
        require(digest == pack.sha256)
    }
    return receipt
}

private data class PackLayerUndo(val previous: PrivateScenePack?, val selection: Int)

private val emptyPackComposition = PrivateScenePack("forest", "natural", 0x233446, 0, emptyList())
private val editorSettings = listOf("forest" to "Forest", "ocean" to "Ocean", "city" to "City", "classic" to "Classic")
private val editorAtmospheres = listOf("natural" to "Natural", "mist" to "Mist", "honey" to "Honey", "moonlit" to "Moonlit")
private val editorShapes = listOf("halo" to "Halo", "ridge" to "Ridge", "ribbon" to "Ribbon", "stars" to "Stars")
private val editorDepths = listOf(0 to "Back", 1 to "Middle", 2 to "Front")
private val editorColors = listOf(0xE8C19C to "Gold", 0xB7C8BD to "Sage", 0x355447 to "Pine", 0x93B6DA to "Blue",
    0xD9C3E8 to "Lilac", 0xF2EFDF to "Ivory", 0x233446 to "Ink")

private fun startingPaint(shape: String, index: Int) = PrivateScenePack.Paint(shape,
    listOf(480, 280, 690, 390, 590, 230, 760, 510)[index], if (shape == "ridge") 785 else 430,
    if (shape == "ridge") 270 else 195, editorColors[index % editorColors.size].first, 48, 1)

private fun paintLabel(shape: String) = editorShapes.firstOrNull { it.first == shape }?.second ?: shape

/** Owner storage is independent of the profile's displayed scene and its Save controls. */
@Composable
internal fun ProfileScenePackPreview(
    account: PulseRepository, subject: String, scenePreviewAllowed: Boolean, owns: () -> Boolean, onClose: () -> Unit,
) {
    val current by rememberUpdatedState(owns)
    val scope = rememberCoroutineScope()
    var source by remember { mutableStateOf("") }
    var pack by remember { mutableStateOf<PrivateScenePack?>(null) }
    var problem by remember { mutableStateOf<String?>(null) }
    var pan by remember { mutableFloatStateOf(0f) }
    var compare by remember { mutableStateOf(false) }
    var showExample by remember { mutableStateOf(false) }
    var composing by remember { mutableStateOf(true) }
    var selection by remember { mutableIntStateOf(0) }
    var layerUndo by remember { mutableStateOf<PackLayerUndo?>(null) }
    var stored by remember { mutableStateOf<PrivateScenePackReceipt?>(null) }
    var knownRevision by remember { mutableLongStateOf(0L) }
    var pending by remember { mutableStateOf<PrivateScenePackWrite?>(null) }
    var command by remember { mutableStateOf<Any?>(null) }
    var status by remember { mutableStateOf<String?>(null) }
    var deleteReview by remember { mutableStateOf<Long?>(null) }
    var openReview by remember { mutableStateOf<Long?>(null) }
    var replaceReview by remember { mutableStateOf<Pair<Long, String>?>(null) }
    var closeDraft by remember { mutableStateOf(false) }
    var openedSaved by remember { mutableStateOf(false) }

    fun clearRecipe() {
        source = ""; pack = null; problem = null; pan = 0f; compare = false; openedSaved = false
        selection = 0; layerUndo = null
    }

    fun cannotVerify() {
        stored = null
        if (openedSaved) clearRecipe()
        status = if (pending == null) "Couldn’t verify the current saved pack. Refresh to confirm."
        else "Change not confirmed. Refresh or retry the same request."
    }

    fun observe(next: PrivateScenePackReceipt?, request: PrivateScenePackWrite?) {
        val revisionBeforeRead = knownRevision
        // A vanished or older reply must not rewind an acknowledged owner revision.
        if ((next?.revision ?: 0L) < revisionBeforeRead) {
            cannotVerify()
            return
        }
        if (next != null) knownRevision = next.revision
        stored = next
        if (request != null && next?.confirms(request) == true) {
            pending = null; layerUndo = null
            val confirmedRecipe = request.recipe
            if (confirmedRecipe == null) {
                if (openedSaved) clearRecipe()
                status = "Saved private pack deleted."
            } else {
                source = confirmedRecipe
                openedSaved = true
                status = "Saved to your account only."
            }
        } else if (request != null && next != null && next.revision != request.expectedRevision) {
            pending = null
            status = "No matching receipt. The saved revision changed; refresh or review it before replacing."
        } else if (request != null && next != null && request.recipe != null && !next.canSave) {
            pending = null
            status = "Private saving is unavailable. The earlier request wasn’t confirmed."
        } else if (request != null) {
            status = "Change not confirmed. Refresh or retry the same request."
        } else if (next?.canSave == true) {
            status = if (revisionBeforeRead > 0 && next.revision > revisionBeforeRead)
                "The saved pack changed since your last check." else null
        } else {
            status = if (next?.hasPack == true) "Saved pack inactive. You can still delete it."
            else "Private storage isn’t available; eligible owners can still preview locally."
        }
        if (openedSaved && (next?.canSave != true || next.pack?.recipe != source)) {
            clearRecipe()
        }
    }

    fun runCommand(request: PrivateScenePackWrite? = null) {
        if (!current() || command != null) return
        val id = Any()
        command = id
        if (request != null) pending = request
        scope.launch {
            fun valid() = current() && command === id
            try {
                if (!valid()) return@launch
                if (request != null) {
                    val write = account.writePrivateScenePack(request, ::valid).getOrNull()
                    currentCoroutineContext().ensureActive()
                    if (!valid()) return@launch
                    if (write != null) {
                        val checked = runCatching { checkedPackReceipt(write, subject) }.getOrNull()
                        if (checked?.confirms(request) == true) {
                            observe(checked, request)
                            return@launch
                        }
                    }
                }
                val next = account.privateScenePack().getOrThrow()?.let { checkedPackReceipt(it, subject) }
                currentCoroutineContext().ensureActive()
                if (valid()) observe(next, request ?: pending)
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) {
                if (valid()) cannotVerify()
            } finally { if (command === id) command = null }
        }
    }

    LaunchedEffect(account, subject) { runCommand() }

    val localPreview = scenePreviewAllowed || stored?.canSave == true
    fun canEditNow() = current() && command == null && pending == null
    fun hasLocalDraft() = !openedSaved && (source.isNotEmpty() || pack != null)

    fun openSaved(revision: Long) {
        if (!canEditNow()) return
        val saved = stored?.takeIf { it.revision == revision && it.canSave }?.pack
        if (saved == null) {
            status = "The saved pack changed before it could be opened. Refresh to confirm."
            return
        }
        source = saved.recipe; pack = parseScenePack(saved.recipe)
        composing = true; selection = 0; layerUndo = null
        openedSaved = true; pan = 0f; compare = false; problem = null
    }

    fun saveDraft(revision: Long, canonical: String) {
        if (!canEditNow()) return
        val latest = stored
        if (compare || latest?.canSave != true || latest.revision != revision ||
            latest.pack?.recipe == canonical || pack?.canonicalRecipe() != canonical) {
            status = "The draft or saved pack changed before confirmation. Review it and try again."
            return
        }
        runCommand(PrivateScenePackWrite(UUID.randomUUID().toString(), revision, canonical))
    }

    val editing = canEditNow()
    Text("Private scene pack", style = MaterialTheme.typography.titleMedium)
    Text("Save stores one pack on your account only. It never appears on your profile or to connections.",
        style = MaterialTheme.typography.bodySmall)
    val snapshot = stored
    if (snapshot?.hasPack == true) {
        Text(if (snapshot.canSave) "A private pack is saved on your account." else "A private pack is saved but unavailable to open.",
            style = MaterialTheme.typography.bodySmall)
        if (snapshot.pack != null) {
            TextButton(enabled = editing, onClick = {
                if (canEditNow() && stored == snapshot) {
                    if (hasLocalDraft()) openReview = snapshot.revision else openSaved(snapshot.revision)
                }
            }) { Text("Open saved pack") }
        }
        TextButton(enabled = editing && snapshot.canDelete, onClick = {
            if (canEditNow() && stored == snapshot) deleteReview = snapshot.revision
        }) { Text("Delete saved pack") }
    }
    fun changeMode(visual: Boolean) {
        if (!canEditNow() || !localPreview || composing == visual) return
        if (visual && source.isNotBlank() && pack?.canonicalRecipe() != source) {
            try { pack = parseScenePack(source); selection = 0; layerUndo = null; problem = null }
            catch (invalid: ScenePackFormat) { problem = "Fix the recipe or clear it before opening the visual editor."; return }
        }
        composing = visual
        compare = false; pan = 0f
    }

    // One draft, one renderer and one wire recipe: visual controls do not
    // introduce a second persistence or preview format.
    fun updateComposition(next: PrivateScenePack, layerChange: Boolean = false) {
        if (!canEditNow() || !localPreview || !composing) return
        layerUndo = if (layerChange) PackLayerUndo(pack, selection) else null
        pack = next
        source = if (next.marks.isEmpty()) "" else next.canonicalRecipe()
        problem = null; compare = false; openedSaved = false
    }

    fun changeComposition(change: (PrivateScenePack) -> PrivateScenePack) {
        updateComposition(change(pack ?: emptyPackComposition))
    }

    fun updatePaint(change: (PrivateScenePack.Paint) -> PrivateScenePack.Paint) {
        val latest = pack ?: return
        val at = selection
        if (at !in latest.marks.indices) return
        updateComposition(latest.copy(marks = latest.marks.mapIndexed { index, mark -> if (index == at) change(mark) else mark }))
    }

    if (localPreview) {
        Text("Compose a private draft or paste a v1 recipe. Nothing changes on your profile.", style = MaterialTheme.typography.bodySmall)
        if (hasLocalDraft()) Text("Local draft not saved to your account.", style = MaterialTheme.typography.labelMedium)
        PackChoices("Editing mode", listOf(true to "Compose", false to "Recipe"), composing, editing, ::changeMode)
        if (!composing) {
            Text("Paste a Scene Pack v1 recipe to preview it. Edits stay here until you save.",
                style = MaterialTheme.typography.bodySmall)
            if (pack?.marks?.isEmpty() == true) {
                Text("This draft needs a paint layer before it becomes a recipe. Return to Compose to add one.",
                    style = MaterialTheme.typography.bodySmall)
            }
            OutlinedTextField(
                value = source, onValueChange = { text ->
                    if (canEditNow() && !composing && text != source) {
                        if (text.length <= PackLimit) {
                            source = text; problem = null; pack = null; openedSaved = false
                            selection = 0; layerUndo = null; compare = false; pan = 0f
                        } else problem = "Paste no more than 1,536 ASCII characters."
                    }
                },
                enabled = editing, label = { Text("Scene pack recipe") }, minLines = 4, maxLines = 6,
                modifier = Modifier.fillMaxWidth(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Ascii, autoCorrectEnabled = false),
            )
            TextButton(onClick = { showExample = !showExample }) { Text(if (showExample) "Hide example recipe" else "Recipe format and example") }
            if (showExample) {
                Text("One world, one color wash, and up to eight paint lines: shape, x, y, size, RGB, opacity, depth.",
                    style = MaterialTheme.typography.bodySmall)
                SelectionContainer {
                    Text("""ANUXEVE-SCENE/1
world forest mist
wash 233446 15
paint halo 285 250 240 e8c19c 45 0
paint ribbon 670 535 220 b7c8bd 31 1
paint ridge 765 850 300 355447 60 2""", fontFamily = FontFamily.Monospace, style = MaterialTheme.typography.bodySmall)
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = {
                    if (canEditNow() && !composing && source.isNotBlank()) {
                        try {
                            if (pack?.canonicalRecipe() != source) {
                                pack = parseScenePack(source); selection = 0; layerUndo = null
                            }
                            pan = 0f; compare = false; problem = null
                        } catch (invalid: ScenePackFormat) {
                            pack = null; problem = invalid.message
                        }
                    }
                }, enabled = editing && source.isNotBlank()) { Text("Preview pack") }
                TextButton(onClick = { if (canEditNow()) clearRecipe() },
                    enabled = editing && (source.isNotEmpty() || pack != null || problem != null)) { Text("Clear recipe") }
            }
        }
        problem?.let { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
        (pack ?: if (composing) emptyPackComposition else null)?.let { design ->
            val moving = design.marks.getOrNull(selection)
            val place = rememberUpdatedState<(Float, Float) -> Unit> { fx, fy ->
                if (editing && !compare) {
                    updatePaint { layer ->
                        val offset = (layer.depth + 1) * .026f * pan
                        layer.copy(x = ((fx - offset).coerceIn(0f, 1f) * 1000).roundToInt(),
                            y = (fy.coerceIn(0f, 1f) * 1000).roundToInt())
                    }
                }
            }
            val placement = if (composing && editing && !compare && moving != null) Modifier.pointerInput(selection) {
                detectTapGestures { hit ->
                    if (size.width > 0 && size.height > 0) place.value(hit.x / size.width, hit.y / size.height)
                }
            } else Modifier
            Box(Modifier.fillMaxWidth().height(204.dp).clip(RoundedCornerShape(16.dp)).then(placement)) {
                key(design.setting, design.atmosphere) {
                    AnuxeveProfileScene(theme = design.setting, atmosphere = design.atmosphere)
                }
                if (!compare) ScenePackPaint(design, pan, Modifier.matchParentSize())
            }
            Text(if (compare) "Unchanged base scene" else if (composing && moving != null) "Tap the scene to place the selected layer, or use the position controls."
            else "Live local-time scene", style = MaterialTheme.typography.bodySmall)
            TextButton(onClick = { compare = !compare }) { Text(if (compare) "Show painted draft" else "Compare base scene") }
            if (!compare) {
                Text("Pan pack layers", style = MaterialTheme.typography.labelMedium)
                Slider(pan, onValueChange = { pan = it }, valueRange = -1f..1f,
                    modifier = Modifier.fillMaxWidth().semantics { contentDescription = "Pan pack layers" })
            }
            if (composing) {
                PackCompositionControls(design, selection, editing, update = ::changeComposition,
                    select = { selection = it },
                    add = { shape ->
                        val latest = pack ?: emptyPackComposition
                        if (canEditNow() && composing && latest.marks.size < 8) {
                            updateComposition(latest.copy(marks = latest.marks + startingPaint(shape, latest.marks.size)), layerChange = true)
                            selection = latest.marks.size
                        }
                    },
                    remove = {
                        val latest = pack
                        if (canEditNow() && composing && latest != null && selection in latest.marks.indices) {
                            updateComposition(latest.copy(marks = latest.marks.filterIndexed { index, _ -> index != selection }), layerChange = true)
                            selection = selection.coerceAtMost((latest.marks.size - 2).coerceAtLeast(0))
                        }
                    },
                    changePaint = ::updatePaint)
                layerUndo?.let { prior ->
                    TextButton(enabled = editing, onClick = {
                        if (canEditNow() && composing && layerUndo === prior) {
                            updateComposition(prior.previous ?: emptyPackComposition)
                            selection = prior.selection
                        }
                    }) { Text("Undo layer change") }
                }
                if (design.marks.isEmpty()) Text("Add at least one paint layer to save a pack.", style = MaterialTheme.typography.bodySmall)
                if (hasLocalDraft()) TextButton(onClick = { if (canEditNow()) clearRecipe() }, enabled = editing) { Text("Discard local draft") }
            }
            if (snapshot?.canSave == true && design.marks.isNotEmpty()) {
                val canonical = design.canonicalRecipe()
                Button(onClick = {
                    if (canEditNow() && stored == snapshot && !compare && pack?.canonicalRecipe() == canonical) {
                        if (snapshot.hasPack) replaceReview = snapshot.revision to canonical
                        else saveDraft(snapshot.revision, canonical)
                    }
                }, enabled = editing && !compare && canonical != snapshot.pack?.recipe) {
                    Text(if (snapshot.hasPack) "Replace saved private pack" else "Save private pack")
                }
            }
        }
    }
    status?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
    if (command != null) Text("Checking your private pack…", style = MaterialTheme.typography.bodySmall)
    Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        TextButton(onClick = { runCommand() }, enabled = command == null) { Text("Refresh saved pack") }
        pending?.let { attempt ->
            TextButton(onClick = { runCommand(attempt) }, enabled = command == null) { Text("Retry same request") }
        }
    }
    TextButton(onClick = {
        if (pending != null || hasLocalDraft()) closeDraft = true else onClose()
    }, enabled = command == null) { Text("Close pack editor") }

    if (closeDraft) AlertDialog(
        onDismissRequest = { closeDraft = false },
        title = { Text(if (pending != null) "Close without confirmation?" else "Discard this local draft?") },
        text = { Text(if (pending != null) "A pending request may have completed. Reopen the editor to check your saved pack."
            else "Closing discards these local edits. Your saved private pack stays as it is.") },
        dismissButton = { TextButton(onClick = { closeDraft = false }) { Text("Keep editing") } },
        confirmButton = { TextButton(onClick = { closeDraft = false; onClose() }) { Text("Close editor") } },
    )

    openReview?.let { revision ->
        AlertDialog(onDismissRequest = { openReview = null },
            title = { Text("Discard local edits and open the saved pack?") },
            text = { Text("Your draft has not been saved. Opening the account copy will replace this local draft.") },
            dismissButton = { TextButton(onClick = { openReview = null }) { Text("Keep editing") } },
            confirmButton = {
                TextButton(onClick = { openReview = null; openSaved(revision) }) { Text("Discard and open") }
            })
    }

    replaceReview?.let { (revision, canonical) ->
        AlertDialog(onDismissRequest = { replaceReview = null },
            title = { Text("Replace the saved private pack?") },
            text = { Text("This draft will replace the current saved pack on all your devices. Your profile won’t change.") },
            dismissButton = { TextButton(onClick = { replaceReview = null }) { Text("Keep editing") } },
            confirmButton = {
                TextButton(onClick = { replaceReview = null; saveDraft(revision, canonical) }) { Text("Replace saved pack") }
            })
    }

    deleteReview?.let { reviewed ->
        AlertDialog(onDismissRequest = { deleteReview = null },
            title = { Text("Delete saved private pack?") },
            text = { Text("This removes it from your account across devices. Your displayed profile scene won’t change.") },
            dismissButton = { TextButton(onClick = { deleteReview = null }) { Text("Keep pack") } },
            confirmButton = {
                TextButton(onClick = {
                    deleteReview = null
                    val latest = stored
                    if (canEditNow()) {
                        if (latest != null && latest.revision == reviewed && latest.canDelete) {
                            runCommand(PrivateScenePackWrite(UUID.randomUUID().toString(), reviewed, null))
                        } else status = "The saved pack changed before deletion. Refresh and review it again."
                    }
                }) { Text("Delete saved pack") }
            })
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun PackCompositionControls(design: PrivateScenePack, index: Int, enabled: Boolean,
    update: ((PrivateScenePack) -> PrivateScenePack) -> Unit, select: (Int) -> Unit, add: (String) -> Unit, remove: () -> Unit,
    changePaint: ((PrivateScenePack.Paint) -> PrivateScenePack.Paint) -> Unit) {
    PackChoices("Setting", editorSettings, design.setting, enabled) { value -> update { it.copy(setting = value) } }
    PackChoices("Atmosphere", editorAtmospheres, design.atmosphere, enabled) { value -> update { it.copy(atmosphere = value) } }
    PackColorChoices("Scene wash", design.wash, enabled) { value -> update { it.copy(wash = value) } }
    PackSlider("Wash opacity", design.washOpacity, 0..30, enabled, "${design.washOpacity}%") { value -> update { it.copy(washOpacity = value) } }
    Text("Paint layers · ${design.marks.size} of 8", style = MaterialTheme.typography.labelMedium)
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        editorShapes.forEach { (kind, label) ->
            TextButton(onClick = { add(kind) }, enabled = enabled && design.marks.size < 8) { Text("Add $label") }
        }
    }
    if (design.marks.isNotEmpty()) PackChoices("Select a layer",
        design.marks.mapIndexed { offset, mark -> offset to "${offset + 1} · ${paintLabel(mark.stroke)}" }, index, enabled, select)
    design.marks.getOrNull(index)?.let { mark ->
        PackChoices("Shape", editorShapes, mark.stroke, enabled) { next -> changePaint { it.copy(stroke = next) } }
        PackColorChoices("Paint color", mark.color, enabled) { color -> changePaint { it.copy(color = color) } }
        PackChoices("Depth", editorDepths, mark.depth, enabled) { depth -> changePaint { it.copy(depth = depth) } }
        PackSlider("Horizontal position", mark.x, 0..1000, enabled, "${mark.x / 10}%") { x -> changePaint { it.copy(x = x) } }
        PackSlider("Vertical position", mark.y, 0..1000, enabled, "${mark.y / 10}%") { y -> changePaint { it.copy(y = y) } }
        PackSlider("Size", mark.diameter, 15..300, enabled, "${mark.diameter / 10.0}% of the shorter side") {
            diameter -> changePaint { it.copy(diameter = diameter) }
        }
        PackSlider("Paint opacity", mark.opacity, 5..65, enabled, "${mark.opacity}%") { opacity -> changePaint { it.copy(opacity = opacity) } }
        TextButton(onClick = remove, enabled = enabled) { Text("Remove selected layer") }
    }
}

private fun packPalette(rgb: Int): List<Pair<Int, String>> =
    if (editorColors.any { it.first == rgb }) editorColors
    else editorColors + (rgb to "Current #" + rgb.toString(16).padStart(6, '0'))

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun PackColorChoices(label: String, color: Int, enabled: Boolean, choose: (Int) -> Unit) {
    Text(label, style = MaterialTheme.typography.labelMedium)
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        packPalette(color).forEach { (value, name) ->
            FilterChip(selected = color == value, onClick = { choose(value) }, enabled = enabled,
                label = { Text(name) }, leadingIcon = {
                    Box(Modifier.size(13.dp).background(Color(0xFF000000.toInt() or value), RoundedCornerShape(4.dp)))
                })
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun <T> PackChoices(label: String, choices: List<Pair<T, String>>, selected: T,
                            enabled: Boolean, choose: (T) -> Unit) {
    Text(label, style = MaterialTheme.typography.labelMedium)
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        choices.forEach { (value, name) ->
            FilterChip(selected = selected == value, onClick = { choose(value) },
                enabled = enabled, label = { Text(name) })
        }
    }
}

@Composable
private fun PackSlider(label: String, value: Int, range: IntRange, enabled: Boolean, shown: String, change: (Int) -> Unit) {
    Text("$label · $shown", style = MaterialTheme.typography.labelMedium)
    Slider(value = value.toFloat(), onValueChange = { change(it.roundToInt().coerceIn(range)) },
        valueRange = range.first.toFloat()..range.last.toFloat(), enabled = enabled,
        modifier = Modifier.fillMaxWidth().semantics { contentDescription = label })
}

@Composable
private fun ScenePackPaint(design: PrivateScenePack, pan: Float, modifier: Modifier) {
    Canvas(modifier) {
        if (size.minDimension <= 0f) return@Canvas
        fun pigment(rgb: Int, amount: Float) = Color(0xFF000000.toInt() or rgb).copy(alpha = amount)
        if (design.washOpacity > 0) drawRect(pigment(design.wash, design.washOpacity / 100f))
        design.marks.sortedBy { it.depth }.forEach { mark ->
            val d = size.minDimension * mark.diameter / 1_000f
            val shift = (mark.depth + 1) * size.width * .026f * pan
            val at = Offset(size.width * mark.x / 1_000f + shift, size.height * mark.y / 1_000f)
            val ink = pigment(mark.color, mark.opacity / 100f)
            fun x(dx: Float) = at.x + d * dx
            fun y(dy: Float) = at.y + d * dy
            when (mark.stroke) {
                "halo" -> if (d > 0f) drawCircle(Brush.radialGradient(
                    listOf(ink, ink.copy(alpha = 0f)), at, d * .5f), radius = d * .5f, center = at)
                "ridge" -> {
                    val ridge = Path().apply {
                        moveTo(x(-.72f), y(.47f))
                        cubicTo(x(-.40f), y(.39f), x(-.27f), y(-.59f), x(-.09f), y(-.31f))
                        cubicTo(x(.05f), y(-.12f), x(.18f), y(-.06f), x(.30f), y(-.14f))
                        cubicTo(x(.50f), y(-.27f), x(.63f), y(.12f), x(.77f), y(.39f))
                        lineTo(x(.77f), y(.64f)); lineTo(x(-.72f), y(.64f)); close()
                    }
                    drawPath(ridge, ink)
                }
                "ribbon" -> {
                    val path = Path().apply {
                        moveTo(x(-.61f), y(.30f))
                        cubicTo(x(-.35f), y(.36f), x(-.17f), y(-.50f), x(.11f), y(-.12f))
                        cubicTo(x(.25f), y(.09f), x(.47f), y(.10f), x(.64f), y(-.29f))
                    }
                    drawPath(path, ink.copy(alpha = ink.alpha * .32f), style = Stroke(width = d * .19f, cap = StrokeCap.Round))
                    drawPath(path, ink, style = Stroke(width = d * .034f, cap = StrokeCap.Round))
                }
                "stars" -> {
                    for ((dx, dy, radius) in listOf(Triple(-.29f, .06f, .107f), Triple(.04f, -.17f, .15f), Triple(.29f, .14f, .083f))) {
                        val cx = x(dx); val cy = y(dy); val r = d * radius
                        val diamond = Path().apply {
                            moveTo(cx, cy - r); lineTo(cx + r * .50f, cy)
                            lineTo(cx, cy + r); lineTo(cx - r * .50f, cy); close()
                        }
                        drawPath(diamond, ink)
                    }
                }
            }
        }
    }
}
